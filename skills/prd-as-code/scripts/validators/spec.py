"""Load a PRD as Code product directory into an in-memory product graph.

The loader is deliberately forgiving: it records problems as findings instead
of raising, so a single run reports everything that is wrong with a spec.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator

import yaml

FRAMEWORK_ROOT = Path(__file__).resolve().parent.parent
FRAMEWORK_SCHEMAS = FRAMEWORK_ROOT / "schemas"
SUPPORTED_SPEC_VERSION = (0, 1)

PREFIXES: dict[str, str] = {
    "PROD": "product",
    "PROB": "problem",
    "OBJ": "objective",
    "HYP": "hypothesis",
    "EVD": "evidence",
    "PER": "persona",
    "UC": "use_case",
    "REQ": "requirement",
    "RULE": "business_rule",
    "POL": "policy",
    "SC": "scenario",
    "CTR": "contract",
    "MET": "metric",
    "EXP": "experiment",
    "RISK": "risk",
    "DEC": "decision",
    "EVAL": "evaluation",
    "SM": "state_machine",
}
ID_RE = re.compile(r"^(" + "|".join(PREFIXES) + r")-[0-9]{3,}$")

# Artifact key in product.yaml -> framework schema validating that YAML file.
YAML_ARTIFACT_SCHEMAS: dict[str, str] = {
    "hypotheses": "hypothesis.schema.json",
    "requirements": "requirement.schema.json",
    "use_cases": "use-case.schema.json",
    "policies": "policy.schema.json",
    "metrics": "metric.schema.json",
    "experiments": "experiment.schema.json",
    "state_machines": "state-machine.schema.json",
    "risks": "risk.schema.json",
    "decisions": "decision.schema.json",
}
DIRECTORY_ARTIFACTS = {"behaviors", "contracts", "evaluations", "golden_datasets"}

PROFILE_ARTIFACTS: dict[str, set[str]] = {
    "minimal": {"context", "requirements", "behaviors"},
}
PROFILE_ARTIFACTS["standard"] = PROFILE_ARTIFACTS["minimal"] | {
    "hypotheses", "use_cases", "policies", "contracts", "metrics",
}
PROFILE_ARTIFACTS["advanced"] = PROFILE_ARTIFACTS["standard"] | {
    "experiments", "state_machines", "evaluations", "golden_datasets",
    "risks", "decisions", "traceability",
}

INACTIVE_STATUSES = {"deprecated", "superseded", "rejected", "retired", "cancelled", "closed"}


@dataclass
class Finding:
    rule: str
    severity: str  # "error" | "warning"
    file: str
    message: str
    entity: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items() if v is not None}

    def __str__(self) -> str:
        where = self.file + (f" [{self.entity}]" if self.entity else "")
        return f"{self.severity.upper():7} {self.rule}  {where}: {self.message}"


@dataclass
class Entity:
    id: str
    file: str
    data: dict[str, Any]
    line: int | None = None

    @property
    def prefix(self) -> str:
        return self.id.split("-", 1)[0]

    @property
    def kind(self) -> str:
        return PREFIXES[self.prefix]

    @property
    def status(self) -> str | None:
        return self.data.get("status")

    @property
    def active(self) -> bool:
        return self.status not in INACTIVE_STATUSES

    @property
    def title(self) -> str:
        return str(self.data.get("title") or self.data.get("name") or "")

    def references(self) -> set[str]:
        """Every ID this entity points at (any string value that is an ID, except its own id)."""
        refs = set(_iter_ids(self.data, skip_top_level_id=True))
        refs.discard(self.id)
        return refs


@dataclass
class Scenario:
    name: str
    file: str
    line: int
    tags: list[str]

    @property
    def ids(self) -> list[str]:
        return [t for t in self.tags if ID_RE.match(t)]

    @property
    def scenario_ids(self) -> list[str]:
        return [t for t in self.ids if t.startswith("SC-")]

    @property
    def requirement_ids(self) -> list[str]:
        return [t for t in self.ids if t.startswith("REQ-")]


@dataclass
class Contract:
    file: str
    schema: dict[str, Any]

    @property
    def annotation(self) -> dict[str, Any] | None:
        value = self.schema.get("x-prd") if isinstance(self.schema, dict) else None
        return value if isinstance(value, dict) else None


@dataclass
class Spec:
    root: Path
    manifest: dict[str, Any] = field(default_factory=dict)
    documents: dict[str, list[tuple[str, Any]]] = field(default_factory=dict)
    entities: dict[str, Entity] = field(default_factory=dict)
    duplicates: list[tuple[str, str, str]] = field(default_factory=list)
    scenarios: list[Scenario] = field(default_factory=list)
    contracts: list[Contract] = field(default_factory=list)
    datasets: dict[str, list[tuple[int, Any]]] = field(default_factory=dict)
    extra_reference_sources: list[tuple[str, set[str]]] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    # ---- convenience -------------------------------------------------
    @property
    def name(self) -> str:
        return str(self.root)

    @property
    def profile(self) -> str:
        return str(self.manifest.get("profile", "minimal"))

    @property
    def artifacts(self) -> dict[str, str]:
        value = self.manifest.get("artifacts")
        return value if isinstance(value, dict) else {}

    def rel(self, path: Path) -> str:
        try:
            return str(path.relative_to(self.root))
        except ValueError:
            return str(path)

    def of_kind(self, prefix: str) -> list[Entity]:
        return [e for e in self.entities.values() if e.prefix == prefix]

    def add_entity(self, entity_id: str, file: str, data: dict[str, Any], line: int | None = None) -> None:
        if entity_id in self.entities:
            self.duplicates.append((entity_id, self.entities[entity_id].file, file))
            return
        self.entities[entity_id] = Entity(entity_id, file, data, line)

    def error(self, rule: str, file: str, message: str, entity: str | None = None) -> None:
        self.findings.append(Finding(rule, "error", file, message, entity))


def _iter_ids(value: Any, skip_top_level_id: bool = False) -> Iterator[str]:
    if isinstance(value, str):
        if ID_RE.match(value):
            yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if skip_top_level_id and key == "id":
                continue
            yield from _iter_ids(item)
    elif isinstance(value, list):
        for item in value:
            yield from _iter_ids(item)


def _load_structured(path: Path) -> Any:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        return json.loads(text)
    return yaml.safe_load(text)


# ---- Gherkin ---------------------------------------------------------------

_SCENARIO_RE = re.compile(r"^\s*(Scenario Outline|Scenario Template|Scenario|Example):\s*(.*)$")
_BLOCK_RE = re.compile(r"^\s*(Feature|Rule|Background|Examples|Scenarios):")


def parse_feature(text: str) -> tuple[list[str], list[tuple[str, int, list[str]]]]:
    """Return (feature_tags, [(scenario_name, line, effective_tags)]).

    Tags on Feature and Rule are inherited by the scenarios beneath them, as in
    Cucumber. Tags on an Examples block apply to rows, not to the scenario.
    """
    feature_tags: list[str] = []
    rule_tags: list[str] = []
    pending: list[str] = []
    scenarios: list[tuple[str, int, list[str]]] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            pending.extend(tok.lstrip("@") for tok in line.split() if tok.startswith("@"))
            continue
        block = _BLOCK_RE.match(line)
        scenario = _SCENARIO_RE.match(line)
        if block:
            keyword = block.group(1)
            if keyword == "Feature":
                feature_tags = pending
            elif keyword == "Rule":
                rule_tags = pending
            pending = []
        elif scenario:
            tags = list(dict.fromkeys(feature_tags + rule_tags + pending))
            scenarios.append((scenario.group(2).strip(), number, tags))
            pending = []
        else:
            pending = []
    return feature_tags, scenarios


# ---- loader ----------------------------------------------------------------

def load(root: Path | str) -> Spec:
    root = Path(root).resolve()
    if root.is_file():
        root = root.parent
    spec = Spec(root=root)
    manifest_path = root / "product.yaml"
    if not manifest_path.exists():
        spec.error("VAL-008", "product.yaml", "product.yaml manifest not found")
        return spec
    try:
        manifest = _load_structured(manifest_path)
    except yaml.YAMLError as exc:
        spec.error("VAL-008", "product.yaml", f"invalid YAML: {exc}")
        return spec
    if not isinstance(manifest, dict):
        spec.error("VAL-008", "product.yaml", "manifest must be a mapping")
        return spec
    spec.manifest = manifest
    spec.documents["product"] = [("product.yaml", manifest)]

    product = manifest.get("product")
    if isinstance(product, dict) and isinstance(product.get("id"), str):
        spec.add_entity(product["id"], "product.yaml", product)
    intent = manifest.get("intent") or {}
    if isinstance(intent, dict):
        for key in ("problems", "objectives", "personas"):
            for item in intent.get(key) or []:
                if isinstance(item, dict) and isinstance(item.get("id"), str):
                    spec.add_entity(item["id"], "product.yaml", item)

    for key, rel_path in spec.artifacts.items():
        if not isinstance(rel_path, str) or key.startswith("x-"):
            continue
        path = root / rel_path
        if not path.exists():
            spec.error("VAL-002", "product.yaml", f"artifact '{key}' points to missing path '{rel_path}'")
            continue
        if key in YAML_ARTIFACT_SCHEMAS:
            _load_yaml_artifact(spec, key, path)
        elif key == "evaluations":
            for file in _files(path, (".yaml", ".yml")):
                _load_yaml_artifact(spec, key, file)
        elif key == "behaviors":
            for file in _files(path, (".feature",)):
                _load_feature(spec, file)
        elif key == "contracts":
            for file in _files(path, (".json", ".yaml", ".yml")):
                _load_contract(spec, file)
        elif key == "golden_datasets":
            for file in _files(path, (".jsonl",)):
                _load_dataset(spec, file)
        elif key == "openapi":
            _load_openapi(spec, path)
        # context (Markdown) and traceability (generated) need no loading here.
    return spec


def _files(path: Path, suffixes: tuple[str, ...]) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix in suffixes else []
    return sorted(p for p in path.rglob("*") if p.is_file() and p.suffix in suffixes)


def _load_yaml_artifact(spec: Spec, key: str, path: Path) -> None:
    rel = spec.rel(path)
    try:
        data = _load_structured(path)
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        spec.error("VAL-008", rel, f"cannot parse: {exc}")
        return
    spec.documents.setdefault(key, []).append((rel, data))
    if not isinstance(data, dict):
        return
    for collection in data.values():
        if not isinstance(collection, list):
            continue
        for item in collection:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                spec.add_entity(item["id"], rel, item)


def _load_feature(spec: Spec, path: Path) -> None:
    rel = spec.rel(path)
    _, scenarios = parse_feature(path.read_text(encoding="utf-8"))
    if not scenarios:
        spec.findings.append(Finding("VAL-004", "warning", rel, "feature file contains no scenarios"))
    for name, line, tags in scenarios:
        scenario = Scenario(name, rel, line, tags)
        spec.scenarios.append(scenario)
        for sc_id in scenario.scenario_ids:
            data = {"title": name, "line": line, "references": [t for t in scenario.ids if t != sc_id]}
            spec.add_entity(sc_id, rel, data, line)


def _load_contract(spec: Spec, path: Path) -> None:
    rel = spec.rel(path)
    try:
        schema = _load_structured(path)
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        spec.error("VAL-008", rel, f"cannot parse contract: {exc}")
        return
    contract = Contract(rel, schema)
    spec.contracts.append(contract)
    annotation = contract.annotation
    if annotation and isinstance(annotation.get("id"), str):
        data = dict(annotation)
        data.setdefault("title", schema.get("title", ""))
        data.pop("invalid_examples", None)
        spec.add_entity(annotation["id"], rel, data)


def _load_dataset(spec: Spec, path: Path) -> None:
    rel = spec.rel(path)
    rows: list[tuple[int, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            rows.append((number, json.loads(line)))
        except json.JSONDecodeError as exc:
            spec.error("VAL-008", rel, f"line {number}: invalid JSON ({exc.msg})")
    spec.datasets[rel] = rows


def _load_openapi(spec: Spec, path: Path) -> None:
    rel = spec.rel(path)
    try:
        document = _load_structured(path)
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        spec.error("VAL-008", rel, f"cannot parse OpenAPI document: {exc}")
        return
    spec.documents["openapi"] = [(rel, document)]
    spec.extra_reference_sources.append((rel, set(_iter_ids(document))))


def discover(paths: list[str]) -> list[Path]:
    """Expand each path into product directories (folders containing product.yaml)."""
    found: list[Path] = []
    skip = {".venv", "venv", "node_modules", ".git", "__pycache__"}
    for raw in paths:
        path = Path(raw).resolve()
        if (path / "product.yaml").exists() or path.name == "product.yaml":
            found.append(path if path.is_dir() else path.parent)
            continue
        for manifest in sorted(path.rglob("product.yaml")):
            if not skip.intersection(manifest.parts):
                found.append(manifest.parent)
    return list(dict.fromkeys(found))
