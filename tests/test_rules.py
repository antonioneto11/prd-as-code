"""Each validation rule fires on a minimal broken spec, and stays quiet when fixed."""

MIN = "templates/minimal"
STD = "templates/standard"
ADV = "templates/advanced"
AGENT = "examples/autonomous-agent-purchase"


def test_val001_duplicate_ids(product):
    p = product(STD).replace("use_cases.yaml", "id: UC-001", "id: REQ-001")
    assert p.errors("VAL-001")


def test_val001_duplicate_scenario_ids(product):
    p = product(MIN).replace("features/feature.feature", "@SC-002", "@SC-001")
    assert p.errors("VAL-001")


def test_val002_unknown_reference(product):
    p = product(STD).replace("requirements.yaml", "use_cases: [UC-001]", "use_cases: [UC-999]")
    assert any("UC-999" in f.message for f in p.errors("VAL-002"))


def test_val002_missing_artifact_path(product):
    p = product(MIN).replace("product.yaml", "requirements: requirements.yaml", "requirements: nope.yaml")
    assert p.errors("VAL-002")


def test_val002_unknown_reference_in_openapi(product):
    p = product(ADV).replace("openapi.yaml", "x-prd-requirements: [REQ-001]", "x-prd-requirements: [REQ-404]")
    assert any("REQ-404" in f.message for f in p.errors("VAL-002"))


def test_val003_uncovered_behavioral_requirement(product):
    p = product(MIN).append("requirements.yaml", """
  - id: REQ-002
    title: Uncovered capability
    statement: The system shall do something nobody specified behavior for.
    type: functional
    priority: must
    status: approved
""")
    assert [f.entity for f in p.errors("VAL-003")] == ["REQ-002"]


def test_val003_draft_requirement_only_warns(product):
    p = product(MIN).append("requirements.yaml", """
  - id: REQ-002
    title: Draft capability
    statement: The system shall do something still being shaped.
    type: functional
    priority: must
    status: draft
""")
    assert not p.errors("VAL-003")
    assert any(f.rule == "VAL-003" and f.severity == "warning" for f in p.findings())


def test_val003_non_functional_needs_no_scenario(product):
    assert not product(STD).errors("VAL-003")


def test_val004_scenario_without_requirement(product):
    p = product(MIN).replace("features/feature.feature", "@REQ-001\nFeature", "Feature")
    assert len(p.errors("VAL-004")) == 2


def test_val004_scenario_without_id(product):
    p = product(MIN).replace("features/feature.feature", "  @SC-002\n", "")
    assert any("no @SC" in f.message for f in p.errors("VAL-004"))


def test_val005_missing_falsification(product):
    p = product(STD).replace("hypotheses.yaml", "    falsification_criteria:", "    x-old:")
    assert p.errors("VAL-005")


def test_val005_validated_without_evidence(product):
    p = (product(STD)
         .replace("hypotheses.yaml", "status: untested", "status: validated")
         .replace("hypotheses.yaml", "    evidence: [EVD-001]\n", "")
         .replace("hypotheses.yaml", "    supports: [HYP-001]\n", ""))
    assert any("cites no evidence" in f.message for f in p.errors("VAL-005"))


def test_val006_example_violates_contract(product):
    p = product(STD).replace("schemas/example-entity.schema.json", '"created_at": "2026-01-01T12:00:00Z"', '"created_at": 42')
    assert p.errors("VAL-006")


def test_val006_invalid_example_accepted(product):
    p = product(STD).replace("schemas/example-entity.schema.json", '{ "id": "", "created_at": "not-a-date" }', '{ "id": "x", "created_at": "2026-01-01T00:00:00Z" }')
    assert any("should be rejected" in f.message for f in p.errors("VAL-006"))


def test_val007_opposite_policies_without_precedence(product):
    p = product(STD).append("policies.yaml", """
  - id: POL-002
    title: Opposite policy
    statement: Allows the very thing POL-001 denies.
    status: approved
    subject: <stable.subject.key>
    effect: allow
    enforcement: hard
    on_violation: block
""")
    assert p.errors("VAL-007")


def test_val007_declared_conflict_resolved_only_by_accepted_decision(product):
    p = product(AGENT)
    assert not p.errors("VAL-007")
    p.replace("decisions.yaml", "    resolves: [REQ-008, POL-005]\n", "")
    assert any("REQ-008" in f.message for f in p.errors("VAL-007"))


def test_val008_schema_violation(product):
    p = product(MIN).replace("requirements.yaml", "priority: must", "priority: urgent")
    assert any("urgent" in f.message for f in p.errors("VAL-008"))


def test_val008_contract_without_annotation(product):
    p = product(STD).replace("schemas/example-entity.schema.json", '"x-prd"', '"x-other"')
    assert any("x-prd" in f.message for f in p.errors("VAL-008"))


def test_val008_bad_golden_dataset_row(product):
    p = product(ADV).append("golden_datasets/core.jsonl", '{"input": {}}\n')
    assert p.errors("VAL-008")


def test_val009_profile_requires_artifacts(product):
    p = product(MIN).replace("product.yaml", "profile: minimal", "profile: standard")
    missing = {f.message.rsplit("'", 2)[-2] for f in p.errors("VAL-009")}
    assert missing == {"hypotheses", "use_cases", "policies", "contracts", "metrics"}


def test_val010_stale_traceability_matrix(product):
    p = product(ADV).replace("requirements.yaml", "title: <Core capability>", "title: Renamed capability")
    assert p.errors("VAL-010")
    from spec import load
    from validate_traceability import write_matrix
    write_matrix(load(p.root))
    assert not p.errors("VAL-010")


def test_val011_unreachable_and_dead_end_states(product):
    p = product(ADV).replace("state_machines.yaml", "      - name: completed\n        terminal: true\n",
                             "      - name: completed\n        terminal: true\n      - name: limbo\n")
    messages = [f.message for f in p.errors("VAL-011")]
    assert any("unreachable" in m for m in messages)
    assert any("no outgoing" in m for m in messages)


def test_val011_nondeterministic_transition(product):
    p = product(ADV).replace("state_machines.yaml", "      - from: created\n        to: cancelled\n        event: cancel\n",
                             "      - from: created\n        to: cancelled\n        event: activate\n")
    assert any("non-deterministic" in f.message for f in p.errors("VAL-011"))


def test_val012_orphan_requirement_is_warning_by_default(product):
    p = product(STD).replace("requirements.yaml", "    objectives: [OBJ-001]\n    hypotheses: [HYP-001]\n    use_cases: [UC-001]\n", "")
    assert not p.errors("VAL-012")
    assert any(f.rule == "VAL-012" and f.entity == "REQ-001" for f in p.findings())


def test_enforcement_off_silences_rule(product):
    p = (product(MIN)
         .replace("requirements.yaml", "priority: must", "priority: urgent")
         .replace("product.yaml", "schema_validation: required", "schema_validation: off"))
    assert not p.errors("VAL-008")


def test_impact_lists_direct_dependents():
    from conftest import ROOT
    from impact import impact
    from spec import load
    result = impact(load(ROOT / AGENT), ["REQ-004"])
    assert {"SC-009", "RISK-002", "CTR-002", "SM-001"} <= result.keys()
    assert all(info["depth"] == 1 for info in result.values())


def test_val002_prose_mention_of_unknown_id_warns(product):
    p = product(MIN).append("prd.md", "\nSee also REQ-321.\n")
    assert not p.errors("VAL-002")
    assert any(f.rule == "VAL-002" and "REQ-321" in f.message for f in p.findings())


def test_val006_contracts_can_reference_each_other(product):
    p = product(STD)
    p.path("schemas/ref.schema.json").write_text('''{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "x-prd": {"id": "CTR-002", "implements": ["REQ-001"]},
  "type": "object",
  "properties": {"entity": {"$ref": "example-entity.schema.json"}},
  "examples": [{"entity": {"id": "a", "created_at": "2026-01-01T00:00:00Z"}}],
  "x-check": null
}''')
    assert not p.errors()
    p.replace("schemas/ref.schema.json", '"id": "a"', '"id": 5')
    assert p.errors("VAL-006")


def test_val013_unfilled_template_fails(product):
    p = product(STD)
    p.allow_placeholders = False
    files = {f.file for f in p.errors("VAL-013")}
    assert {"product.yaml", "prd.md", "requirements.yaml", "features/core.feature"} <= files


def test_val013_ignores_outline_parameters_and_comparisons(product):
    p = product(AGENT)
    p.allow_placeholders = False
    assert not p.errors("VAL-013")


def test_val005_tbd_criteria_warn_while_untested(product):
    p = product(STD).replace("hypotheses.yaml", "falsification_criteria: <", "falsification_criteria: TBD <")
    assert not p.errors("VAL-005")
    assert any(f.rule == "VAL-005" and f.severity == "warning" for f in p.findings())
    p.replace("hypotheses.yaml", "status: untested", "status: testing")
    assert p.errors("VAL-005")
