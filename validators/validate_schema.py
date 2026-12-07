#!/usr/bin/env python3
"""Structural validation: framework schemas (VAL-008), profile conformance (VAL-009)
and data-contract examples (VAL-006).

    python validators/validate_schema.py examples/shopping-cart
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

from spec import (FRAMEWORK_SCHEMAS, PROFILE_ARTIFACTS, SUPPORTED_SPEC_VERSION,
                  YAML_ARTIFACT_SCHEMAS, Finding, Spec)


@lru_cache(maxsize=1)
def _registry() -> Registry:  # framework schemas
    resources = []
    for path in FRAMEWORK_SCHEMAS.glob("*.schema.json"):
        schema = json.loads(path.read_text(encoding="utf-8"))
        resources.append((schema["$id"], Resource.from_contents(schema)))
    return Registry().with_resources(resources)


def framework_validator(schema_file: str) -> Draft202012Validator:
    schema = json.loads((FRAMEWORK_SCHEMAS / schema_file).read_text(encoding="utf-8"))
    return Draft202012Validator(schema, registry=_registry())


def _path(error) -> str:
    parts = "".join(f"[{p}]" if isinstance(p, int) else f".{p}" for p in error.absolute_path)
    return parts.lstrip(".") or "<root>"


def _entity_of(document, error) -> str | None:
    """Best-effort: the id of the list item the error sits in."""
    node = document
    found = None
    for part in error.absolute_path:
        try:
            node = node[part]
        except (KeyError, IndexError, TypeError):
            break
        if isinstance(node, dict) and isinstance(node.get("id"), str):
            found = node["id"]
    return found


def _schema_errors(validator, document, file: str) -> list[Finding]:
    findings = []
    for error in sorted(validator.iter_errors(document), key=lambda e: list(map(str, e.absolute_path))):
        findings.append(Finding("VAL-008", "error", file, f"{_path(error)}: {error.message}", _entity_of(document, error)))
    return findings


def check(spec: Spec) -> list[Finding]:
    if not spec.manifest:
        return []
    findings: list[Finding] = []

    # VAL-008 — manifest
    findings += _schema_errors(framework_validator("product.schema.json"), spec.manifest, "product.yaml")
    version = str(spec.manifest.get("spec_version", ""))
    try:
        major, minor = (int(x) for x in version.split(".")[:2])
        if (major, minor) != SUPPORTED_SPEC_VERSION:
            findings.append(Finding("VAL-008", "warning", "product.yaml",
                                    f"spec_version {version} differs from the validator's {SUPPORTED_SPEC_VERSION[0]}.{SUPPORTED_SPEC_VERSION[1]}.x"))
    except ValueError:
        pass  # already reported by the schema

    # VAL-008 — YAML artifacts
    for key, schema_file in {**YAML_ARTIFACT_SCHEMAS, "evaluations": "evaluation.schema.json"}.items():
        validator = framework_validator(schema_file)
        for file, document in spec.documents.get(key, []):
            findings += _schema_errors(validator, document, file)

    # VAL-008 — golden datasets
    for file, rows in spec.datasets.items():
        seen: set[str] = set()
        for line, row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or "input" not in row or "expected" not in row:
                findings.append(Finding("VAL-008", "error", file, f"line {line}: each case needs a string 'id', 'input' and 'expected'"))
                continue
            if row["id"] in seen:
                findings.append(Finding("VAL-008", "error", file, f"line {line}: duplicate case id '{row['id']}'"))
            seen.add(row["id"])
        if not rows:
            findings.append(Finding("VAL-008", "warning", file, "golden dataset is empty"))

    # VAL-009 — profile conformance
    declared = {k for k, v in spec.artifacts.items() if isinstance(v, str)}
    for missing in sorted(PROFILE_ARTIFACTS.get(spec.profile, set()) - declared):
        findings.append(Finding("VAL-009", "error", "product.yaml",
                                f"profile '{spec.profile}' requires artifact '{missing}'"))

    # VAL-013 — unfilled template placeholders
    findings += _placeholders(spec)

    # VAL-008 / VAL-006 — data contracts
    annotation_validator = framework_validator("contract-annotation.schema.json")
    registry = _contract_registry(spec)
    for contract in spec.contracts:
        findings += _check_contract(contract, annotation_validator, registry)
    return findings


PLACEHOLDER_RE = re.compile(r"<[A-Za-z][^<>\n]*[A-Za-z0-9.)]>")
_HTML_TAG_RE = re.compile(r"^/?(a|b|i|u|em|strong|br|hr|p|div|span|code|pre|kbd|sub|sup|img|details|summary|table|thead|tbody|tr|td|th|ul|ol|li|h[1-6])(\s[^>]*)?/?$")


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _placeholders(spec: Spec) -> list[Finding]:
    """Text still carrying a template placeholder, e.g. 'The system shall <observable capability>.'"""
    hits: dict[tuple[str, str | None], list[str]] = {}

    def record(file: str, entity: str | None, text: str, ignore: set[str] = frozenset()) -> None:
        for match in PLACEHOLDER_RE.findall(text):
            inner = match[1:-1]
            if inner in ignore or "://" in inner or _HTML_TAG_RE.match(inner):
                continue
            hits.setdefault((file, entity), []).append(match)

    for value in _strings({k: v for k, v in spec.manifest.items() if k != "intent"}):
        record("product.yaml", None, value)
    for entity in spec.entities.values():
        if entity.prefix not in {"SC", "PROD"}:
            record(entity.file, entity.id, " ".join(_strings(entity.data)))
    for contract in spec.contracts:
        if isinstance(contract.schema, dict):
            entity = (contract.annotation or {}).get("id")
            record(contract.file, entity, " ".join(str(contract.schema.get(k, "")) for k in ("title", "description")))
    context = spec.artifacts.get("context")
    if isinstance(context, str) and (spec.root / context).is_file():
        record(context, None, (spec.root / context).read_text(encoding="utf-8"))
    for file in sorted({s.file for s in spec.scenarios}):
        text = (spec.root / file).read_text(encoding="utf-8")
        parameters: set[str] = set()
        lines = text.splitlines()
        for index, line in enumerate(lines):
            if re.match(r"\s*(Examples|Scenarios):", line):
                header = next((l for l in lines[index + 1:] if l.strip()), "")
                parameters |= {cell.strip() for cell in header.strip().strip("|").split("|")}
        record(file, None, text, parameters)

    findings = []
    for (file, entity), found in hits.items():
        shown = ", ".join(dict.fromkeys(found[:3])) + (" …" if len(set(found)) > 3 else "")
        findings.append(Finding("VAL-013", "error", file, f"unfilled template placeholder: {shown}", entity))
    return findings


def _contract_registry(spec: Spec) -> Registry:
    """Let contracts $ref each other by $id or by path relative to the contracts directory."""
    contracts_dir = spec.root / spec.artifacts.get("contracts", "")
    resources = []
    for contract in spec.contracts:
        if not isinstance(contract.schema, dict):
            continue
        resource = Resource.from_contents(contract.schema, default_specification=DRAFT202012)
        keys = {Path(spec.root / contract.file).relative_to(contracts_dir).as_posix()} if contracts_dir.is_dir() else set()
        if isinstance(contract.schema.get("$id"), str):
            keys.add(contract.schema["$id"])
        resources += [(key, resource) for key in keys]
    return Registry().with_resources(resources)


def _check_contract(contract, annotation_validator, registry: Registry) -> list[Finding]:
    findings: list[Finding] = []
    schema, file = contract.schema, contract.file
    if not isinstance(schema, dict):
        return [Finding("VAL-008", "error", file, "contract must be a JSON Schema object")]
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        return [Finding("VAL-008", "error", file, f"not a valid JSON Schema: {exc.message}")]
    annotation = contract.annotation
    if annotation is None:
        findings.append(Finding("VAL-008", "error", file, "contract is missing its 'x-prd' annotation (id, implements)"))
        entity = None
    else:
        entity = annotation.get("id")
        for error in annotation_validator.iter_errors(annotation):
            findings.append(Finding("VAL-008", "error", file, f"x-prd.{_path(error)}: {error.message}", entity))

    validator = Draft202012Validator(schema, registry=registry, format_checker=Draft202012Validator.FORMAT_CHECKER)
    examples = schema.get("examples") or []
    if not examples:
        findings.append(Finding("VAL-006", "warning", file, "contract has no 'examples' to verify it against", entity))
    for index, example in enumerate(examples):
        for error in validator.iter_errors(example):
            findings.append(Finding("VAL-006", "error", file,
                                    f"examples[{index}] violates the schema at {_path(error)}: {error.message}", entity))
    for index, example in enumerate((annotation or {}).get("invalid_examples") or []):
        if validator.is_valid(example):
            findings.append(Finding("VAL-006", "error", file,
                                    f"x-prd.invalid_examples[{index}] is accepted by the schema but should be rejected", entity))
    return findings


if __name__ == "__main__":
    from cli import main
    main([check], "Validate artifacts against the PRD as Code schemas and data-contract examples.")
