"""The framework's own artifacts: schemas are valid, and every template and example passes."""

import json

import pytest
from jsonschema import Draft202012Validator

from conftest import ROOT

SCHEMAS = sorted((ROOT / "schemas").glob("*.schema.json"))


@pytest.mark.parametrize("schema_path", SCHEMAS, ids=lambda p: p.name)
def test_framework_schema_is_valid_json_schema(schema_path):
    Draft202012Validator.check_schema(json.loads(schema_path.read_text()))


def _products():
    from spec import discover
    return discover([str(ROOT / "templates"), str(ROOT / "examples")])


@pytest.mark.parametrize("root", _products(), ids=lambda p: f"{p.parent.name}/{p.name}")
def test_templates_and_examples_pass_strict(root):
    from cli import run
    from validate import CHECKS
    findings = run([str(root)], CHECKS, allow_placeholders=root.parent.name == "templates")[str(root)]
    assert findings == [], "\n".join(map(str, findings))


def test_every_rule_is_documented():
    from rules import RULES
    doc = (ROOT / "specification" / "validation.md").read_text()
    for rule in RULES:
        assert rule in doc, f"{rule} missing from specification/validation.md"
