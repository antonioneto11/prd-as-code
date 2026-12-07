# Artifacts, links and validation rules

The templates in `assets/templates/` show every field in context, and the
schemas in `scripts/schemas/` are the authority on allowed fields and values.
This file explains what each artifact is for, how the pieces link, and what
each validation rule means.

## Contents

1. Entity types and where they live
2. How entities link
3. File-by-file notes
4. Acceptance examples (Gherkin)
5. Data contracts
6. Validation rules in plain language

## 1. Entity types and where they live

| Prefix | What it is | File |
| --- | --- | --- |
| `PROD` | The product or feature | `product.yaml` |
| `PROB` | A customer problem | `product.yaml` under `intent.problems` |
| `OBJ` | A desired outcome | `product.yaml` under `intent.objectives` |
| `PER` | An actor: human, agent, system or organization | `product.yaml` under `intent.personas` |
| `HYP` | A belief that could be wrong | `hypotheses.yaml` |
| `EVD` | An observation | `hypotheses.yaml` under `evidence` |
| `UC` | A use case: an actor getting value | `use_cases.yaml` |
| `REQ` | A requirement | `requirements.yaml` |
| `RULE` | A business rule: a fact of the domain | `policies.yaml` under `rules` |
| `POL` | A policy: an enforced boundary with a consequence | `policies.yaml` under `policies` |
| `SC` | An acceptance example | `features/*.feature` |
| `CTR` | A data contract | `schemas/*.schema.json` |
| `MET` | A metric | `metrics.yaml` |
| `EXP` | An experiment | `experiments.yaml` |
| `SM` | A state machine | `state_machines.yaml` |
| `EVAL` | An evaluation of non-deterministic behavior | `evaluations/*.yaml` |
| `RISK` | A risk | `risk_register.yaml` |
| `DEC` | A decision | `decisions.yaml` |

## 2. How entities link

A link is a field whose value is another entity's ID. Links point from the
thing that depends to the thing it depends on.

| From | Field | To |
| --- | --- | --- |
| Objective | `addresses` | Problems |
| Problem | `personas`, `evidence` | Personas, Evidence |
| Hypothesis | `problems`, `objectives`, `personas`, `evidence`, `metrics` | as named |
| Evidence | `supports`, `refutes` | Hypotheses |
| Use case | `actors` (required), `objectives` | Personas, Objectives |
| Requirement | `objectives`, `problems`, `hypotheses`, `use_cases`, `depends_on`, `conflicts_with` | as named |
| Rule | `applies_to` | Requirements, Use cases, Contracts, State machines |
| Policy | `rules`, `applies_to`, `conflicts_with` | as named |
| Acceptance example | tags `@REQ-NNN` (required), optionally `@POL-NNN`, `@UC-NNN`, `@DEC-NNN` | as named |
| Contract | `x-prd.implements` | Requirements, Use cases, Rules, Policies |
| Metric | `measures` (required) | Objectives, Hypotheses, Requirements, Use cases |
| Experiment | `hypotheses` (required), `metrics`, `guardrail_metrics` | as named |
| Evaluation | `evaluates` (required), `metrics`, `dataset` (a file path) | Requirements, Policies, Use cases, Rules |
| State machine | transition `requirements`, `policies` | as named |
| Risk | `affects`, `mitigations` | any; mitigations are Requirements, Rules, Policies, Evaluations, Scenarios |
| Decision | `affects`, `evidence`, `resolves`, `supersedes` | as named |

Every requirement should link upward to at least one objective, problem,
hypothesis or use case. Every objective should have a metric that measures it.

## 3. File-by-file notes

**Fields common to every entity.** `id` and `title` are required. `description`,
`owner`, `tags` and `notes` are optional everywhere. Use `notes` for
assumptions (`notes: "Assumption: the 12 months is a rolling window."`). Keys
starting with `x-` are free-form extensions. Omit any optional field you have
no real value for; only a metric's `baseline` and `target` take `null`.

**`product.yaml`**: the manifest. `artifacts` maps each artifact kind to its
path; list only files that exist. `validation` sets each rule family to
`required`, `recommended` or `off`. Leave the template's settings unless the PM
has a reason to relax one. `human_approval` is a statement of process, not a
check: it records that a person must approve the spec, which the team enforces
through review.

**`prd.md`**: the narrative. Why this matters, for whom, the key trade-offs,
what is out of scope, open questions. It cites IDs ("links expire after 30
minutes (REQ-003)") and does not restate the structured files.

**`requirements.yaml`**: `type` is `functional` or `non_functional`.
Non-functional requirements take a `category` (performance, security, privacy,
accessibility, …) and a measurable `fit_criterion`. `priority` is `must`,
`should`, `could` or `wont`. New entries start at `status: proposed`.
Set `behavioral: false` on a functional requirement only when its behavior is
judged by an evaluation rather than a fixed example, as with an AI agent's
choices.

**`hypotheses.yaml`**: each hypothesis needs `statement`,
`validation_criteria` and `falsification_criteria`. Status starts `untested`.
Moving to `validated` or `invalidated` requires linked evidence or a completed
experiment. If the PM cannot yet name a confirming or refuting result, start
the text with `TBD` and state the direction; the checker warns until it is
replaced. Evidence `type` includes `stakeholder_report` for things relayed by a
team without counts ("support says this is the top reason"); pair it with
`strength: anecdotal`. Evidence need not support a hypothesis: a baseline
figure can attach only to a problem.

**`policies.yaml`**: a policy has `enforcement` (`hard`, `soft`, `advisory`)
and `on_violation` (`block`, `escalate`, `warn`, `log`). Give policies that
govern the same thing the same `subject` key and an `effect` (`allow`, `deny`,
`require`). If one allows what another denies, set different `precedence`
values (higher wins) so the spec says which prevails.

**`metrics.yaml`**: `definition` is the exact formula. `kind` is `north_star`,
`primary`, `secondary`, `guardrail` or `diagnostic`. `baseline` and `target`
may be `null`. For an approximate figure ("about 6%"), record the number and
say it is approximate in `notes`.

**`state_machines.yaml`**: every state must be reachable from `initial`, and
every state that is not `terminal: true` needs a way out. If one event can lead
to different states, every branch needs a `guard`.

**`evaluations/` and `golden_datasets/`**: an evaluation names what it
`evaluates`, a `method`, a `dataset` path and `thresholds`. A dataset is a
`.jsonl` file with one case per line, each with `id`, `input` and `expected`.

**`traceability.yaml`** (advanced profile only) is generated. Never write it by hand; run
`validate_traceability.py --write`.

## 4. Acceptance examples (Gherkin)

```gherkin
@REQ-003
Feature: Reset links expire

  @SC-004
  Scenario: A link expires after 30 minutes
    Given I requested a reset link 31 minutes ago
    When I open the link
    Then I see "This link has expired"
```

- Exactly one `@SC-NNN` tag per scenario.
- At least one `@REQ-NNN`, on the scenario or inherited from the `Feature:` or
  `Rule:` above it.
- `Given` sets up, `When` is one action, `Then` is what can be observed.
- Use `Scenario Outline` with an `Examples:` table for the same behavior across
  several values, such as boundary amounts.
- One feature file per capability area, named for it (`pause_limits.feature`).
  Tag requirements per scenario. A `@REQ` tag on `Feature:` is inherited by
  every scenario in the file, which overstates coverage once the file covers
  more than one requirement.

## 5. Data contracts

A contract is a JSON Schema file with an `x-prd` block and examples:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Reset request",
  "x-prd": {
    "id": "CTR-001",
    "kind": "request",
    "implements": ["REQ-001"],
    "invalid_examples": [{ "email": "" }]
  },
  "type": "object",
  "required": ["email"],
  "properties": { "email": { "type": "string", "minLength": 3 } },
  "examples": [{ "email": "ana@example.com" }]
}
```

`examples` must pass the schema and `invalid_examples` must fail it. When the
PM cannot describe fields in detail, write the contract from the nouns and
limits they did mention, mark it `"status": "draft"`, and flag it for an
engineer to complete.

## 6. Validation rules in plain language

| Rule | Meaning | Who usually fixes it |
| --- | --- | --- |
| VAL-001 | Two things share an ID. | You |
| VAL-002 | A link points at something that does not exist, or a declared file is missing. An unknown ID mentioned in prose is a warning. | You |
| VAL-003 | A requirement describes behavior but no acceptance example proves it. | Ask the PM how it should behave, then write the example |
| VAL-004 | An acceptance example has no ID or proves no requirement. | You |
| VAL-005 | A hypothesis lacks a confirming or refuting result, or is marked settled without evidence. `TBD` criteria on an untested hypothesis are a warning. | Ask the PM |
| VAL-006 | A contract's example does not match its own schema. | You |
| VAL-007 | Two commitments contradict each other with nothing saying which wins. | Ask the PM; record precedence or a decision |
| VAL-008 | A file has a wrong field, value or structure. | You |
| VAL-009 | The chosen profile requires a file that is not there. | You, or step down a profile |
| VAL-010 | The generated traceability file is stale. | You: re-run `--write` |
| VAL-011 | A state machine has an unreachable state, a dead end, or an ambiguous transition. | You, or ask the PM what should happen |
| VAL-013 | Template placeholder text such as `<Short capability name>` was left in. | You |
| VAL-012 | A requirement links to no goal, or an objective has no metric (warning). | Ask the PM why the requirement exists or how the goal is measured |
