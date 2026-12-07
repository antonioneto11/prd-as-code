# Validation rules

Every rule has a stable ID. A finding is an **error** (blocks CI) or a
**warning**. Each rule belongs to a family that `product.yaml` can set to
`required`, `recommended` (errors become warnings) or `off`.

| Rule | Family (`validation.*`) | Default | Rule |
| --- | --- | --- | --- |
| VAL-001 | `reference_integrity` | required | All artifact IDs must be unique, including scenario tags and contract IDs. A scenario carries at most one `@SC` ID. |
| VAL-002 | `reference_integrity` | required | Every referenced entity must exist; artifact paths and evaluation datasets must exist. Referencing an inactive entity is a warning, and so is an ID mentioned in prose (`prd.md`, Gherkin step text, statements) that is not defined. |
| VAL-003 | `behavioral_coverage` | required | Every active behavioral requirement (functional by default, unless `behavioral: false` or `priority: wont`) must be referenced by at least one scenario. `draft` requirements only warn. |
| VAL-004 | `behavioral_coverage` | required | Every scenario must have one `@SC` ID and reference at least one requirement, directly or through Feature/Rule tags. |
| VAL-005 | `hypothesis_criteria` | required | Hypotheses must define validation and falsification criteria, and the two must differ. A `validated` or `invalidated` hypothesis must cite evidence or a completed experiment. Criteria beginning with `TBD` are a warning while the hypothesis is `untested`, and an error after. |
| VAL-006 | `contract_examples` | required | Each contract's `examples` must validate against its schema, and its `x-prd.invalid_examples` must not. A contract with no examples warns. |
| VAL-007 | `conflict_detection` | required | Unresolved normative conflicts block approval. Conflicts are declared (`conflicts_with`) or detected (opposite-effect policies on the same `subject` without differing `precedence`). An accepted decision listing both IDs in `resolves` resolves a conflict. |
| VAL-008 | `schema_validation` | required | The manifest and every artifact must conform to the framework schemas. Contracts must be valid JSON Schema with a valid `x-prd` annotation. Golden dataset rows need `id`, `input` and `expected`. |
| VAL-009 | `schema_validation` | required | Every artifact required by the declared profile must be declared. |
| VAL-010 | `traceability` | required | If a `traceability` artifact is declared, it must equal the generated matrix. Regenerate it with `validate_traceability.py --write`. |
| VAL-011 | `state_machines` | required | State machines must be well-formed: declared states, reachable from the initial state, no dead-end non-terminal states, no unguarded non-deterministic transitions. |
| VAL-013 | `placeholders` | required | Template placeholders such as `<Short capability name>` must be replaced. `--allow-placeholders` skips this rule when checking the templates themselves. |
| VAL-012 | `intent_traceability` | recommended | When intent entities exist, every active requirement should trace to an objective, problem, hypothesis or use case. Every objective should be measured by a metric. |

## What the validators do not check

Being clear about the limits matters as much as the checks.

- **Semantic contradictions in prose.** Two requirements whose *statements*
  contradict each other are not detected unless the conflict is declared or
  modeled as policies with `subject` and `effect`. An LLM-based reviewer can
  flag candidates; a human decides.
- **Conflict detection is structural.** Only `allow` vs `deny` on the same
  `subject` is detected; `require` policies are not compared. Any difference in
  `precedence` is treated as a resolution, even when the two conditions are
  identical. Review precedence choices in pull requests.
- **Policy expressions.** `condition.expression` is recorded, not executed.
- **Scenario execution.** The validators check that scenarios exist and are
  linked. Running them is the job of your BDD runner (Cucumber, Behave,
  Godog, …).
- **Evaluation thresholds.** The validators check that evaluations and datasets
  are well-formed. Running them and comparing against thresholds belongs in
  your evaluation pipeline.
- **Human approval.** Enforce it with branch protection and `CODEOWNERS`.

## Format checking

Contract examples are checked against JSON Schema `format` keywords
(`date-time`, `email`, `uri`, …) only when the optional format validators are
installed. `requirements.txt` installs them (`jsonschema[format-nongpl]`).
Without them, formats are silently accepted, so do not rely on format alone in
`invalid_examples`.

## Running

```bash
pip install -r requirements.txt

python validators/validate.py examples/                 # all rules, every product found
python validators/validate.py path/to/product --strict  # warnings also fail
python validators/validate.py path/to/product --format json   # for agents and tools

python validators/validate_schema.py path/to/product        # VAL-006, 008, 009
python validators/validate_references.py path/to/product    # VAL-001, 002
python validators/validate_traceability.py path/to/product  # VAL-003–005, 007, 010–012
python validators/validate_traceability.py --write path/to/product  # regenerate matrix

python validators/impact.py path/to/product REQ-004 [--transitive] [--upstream]
```

Exit codes: `0` pass, `1` findings that fail the run, `2` no `product.yaml` found.
