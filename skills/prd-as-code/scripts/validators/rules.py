"""Validation rule catalogue and enforcement settings."""

from __future__ import annotations

from spec import Finding, Spec

RULES: dict[str, tuple[str, str]] = {
    # rule id: (manifest validation key, description)
    "VAL-001": ("reference_integrity", "All artifact IDs must be unique."),
    "VAL-002": ("reference_integrity", "All referenced entities and files must exist."),
    "VAL-003": ("behavioral_coverage", "Behavioral requirements must have acceptance scenarios."),
    "VAL-004": ("behavioral_coverage", "Every scenario must have one SC ID and reference at least one requirement."),
    "VAL-005": ("hypothesis_criteria", "Hypotheses must define validation and falsification criteria; settled hypotheses must cite evidence."),
    "VAL-006": ("contract_examples", "Data contract examples must satisfy the declared schema."),
    "VAL-007": ("conflict_detection", "Normative specification conflicts must block approval."),
    "VAL-008": ("schema_validation", "Artifacts must conform to the framework schemas."),
    "VAL-009": ("schema_validation", "Artifacts required by the declared profile must be present."),
    "VAL-010": ("traceability", "The committed traceability matrix must match the specification."),
    "VAL-011": ("state_machines", "State machines must be well-formed."),
    "VAL-013": ("placeholders", "Template placeholders such as <Short capability name> must be replaced."),
    "VAL-012": ("intent_traceability", "Requirements should trace to intent; objectives should be measured."),
}

DEFAULT_ENFORCEMENT = {key: "required" for key, _ in RULES.values()}
DEFAULT_ENFORCEMENT["intent_traceability"] = "recommended"


def enforce(spec: Spec, findings: list[Finding]) -> list[Finding]:
    """Apply the manifest's `validation:` settings: 'recommended' downgrades errors to warnings, 'off' drops them."""
    settings = dict(DEFAULT_ENFORCEMENT)
    configured = spec.manifest.get("validation")
    if isinstance(configured, dict):
        settings.update({k: ("off" if v is False else v) for k, v in configured.items() if isinstance(v, str) or v is False})
    result = []
    for finding in findings:
        key = RULES.get(finding.rule, ("", ""))[0]
        level = settings.get(key, "required")
        if level == "off":
            continue
        if level == "recommended" and finding.severity == "error":
            finding = Finding(finding.rule, "warning", finding.file, finding.message, finding.entity)
        result.append(finding)
    return result
