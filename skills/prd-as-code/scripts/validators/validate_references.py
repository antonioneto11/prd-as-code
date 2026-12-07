#!/usr/bin/env python3
"""Reference integrity: unique IDs (VAL-001) and resolvable references (VAL-002).

    python validators/validate_references.py examples/shopping-cart
"""

from __future__ import annotations

import re

from spec import PREFIXES, Finding, Spec

MENTION_RE = re.compile(r"\b(?:" + "|".join(PREFIXES) + r")-[0-9]{3,}\b")


def check(spec: Spec) -> list[Finding]:
    if not spec.manifest:
        return []
    findings: list[Finding] = []

    # VAL-001 — uniqueness
    for entity_id, first, second in spec.duplicates:
        where = first if first == second else f"{first} and {second}"
        findings.append(Finding("VAL-001", "error", second, f"ID {entity_id} is defined more than once ({where})", entity_id))
    for scenario in spec.scenarios:
        if len(scenario.scenario_ids) > 1:
            findings.append(Finding("VAL-001", "error", scenario.file,
                                    f"line {scenario.line}: scenario '{scenario.name}' has several SC IDs {scenario.scenario_ids}"))

    # VAL-002 — every reference resolves
    for entity in spec.entities.values():
        for ref in sorted(entity.references()):
            target = spec.entities.get(ref)
            if target is None:
                findings.append(Finding("VAL-002", "error", entity.file, f"references unknown entity {ref}", entity.id))
            elif entity.active and not target.active and not _is_historical(entity, ref):
                findings.append(Finding("VAL-002", "warning", entity.file,
                                        f"references {ref}, which is {target.status}", entity.id))
    for scenario in spec.scenarios:
        if scenario.scenario_ids:
            continue  # already covered as an entity
        for ref in scenario.ids:
            if ref not in spec.entities:
                findings.append(Finding("VAL-002", "error", scenario.file,
                                        f"line {scenario.line}: scenario '{scenario.name}' references unknown entity {ref}"))
    for source, refs in spec.extra_reference_sources:
        for ref in sorted(refs - spec.entities.keys()):
            findings.append(Finding("VAL-002", "error", source, f"references unknown entity {ref}"))

    # VAL-002 — IDs mentioned in prose (narrative, step text, statements) should exist
    findings += _prose_mentions(spec)

    # VAL-002 — referenced files
    for evaluation in spec.of_kind("EVAL"):
        dataset = evaluation.data.get("dataset")
        if isinstance(dataset, str) and not (spec.root / dataset).exists():
            findings.append(Finding("VAL-002", "error", evaluation.file, f"dataset '{dataset}' does not exist", evaluation.id))
    return findings


def _prose_mentions(spec: Spec) -> list[Finding]:
    texts: list[tuple[str, str]] = []
    context = spec.artifacts.get("context")
    if isinstance(context, str) and (spec.root / context).is_file():
        texts.append((context, (spec.root / context).read_text(encoding="utf-8")))
    for file in sorted({s.file for s in spec.scenarios}):
        lines = (spec.root / file).read_text(encoding="utf-8").splitlines()
        texts.append((file, "\n".join(l for l in lines if not l.strip().startswith("@"))))
    for entity in spec.entities.values():
        if entity.prefix == "SC":
            continue
        prose = " ".join(v for v in _strings(entity.data) if not MENTION_RE.fullmatch(v))
        texts.append((entity.file, prose))
    findings, seen = [], set()
    for file, text in texts:
        for mention in MENTION_RE.findall(text):
            if mention not in spec.entities and (file, mention) not in seen:
                seen.add((file, mention))
                findings.append(Finding("VAL-002", "warning", file, f"text mentions {mention}, which is not defined"))
    return findings


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _is_historical(entity, ref: str) -> bool:
    """Supersession and conflict-resolution links legitimately point at inactive entities."""
    data = entity.data
    return ref in (data.get("supersedes") or []) or ref in (data.get("resolves") or [])


if __name__ == "__main__":
    from cli import main
    main([check], "Check that IDs are unique and every reference resolves.")
