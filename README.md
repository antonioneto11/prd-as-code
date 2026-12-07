# PRD as Code

**An open, agent-native framework for turning product intent into structured,
version-controlled and testable specifications.**

> If software implementation is increasingly delegated to autonomous agents,
> product intent must become a first-class, machine-readable, version-controlled
> artifact.

## Why

Traditional product requirements documents were written for people to read.
AI agents now take part in discovery, implementation, testing and evaluation,
and they need specifications that are structured, traceable and checkable. So
do the people who review what those agents produce.

PRD as Code is a domain-agnostic method for writing product intent as a graph
of linked artifacts. You review it in pull requests, validate it in CI, and
read the same files whether you are a product manager, an engineer or an agent.

It is a framework, not a template pack. It includes:

- a **specification** covering principles, terminology, lifecycle and validation rules
- **JSON Schemas** for every artifact type
- **templates** at three levels of depth
- **worked examples**
- **reference validators** that run in CI
- a **skill** that lets a product manager build a spec by conversation

## For product managers: use the skill

You do not need to learn the file formats. The `prd-as-code` skill lets Claude
interview you in plain product language, write every file, and check the
result. You describe the feature; you get back a validated spec that engineers
and coding agents can build from.

**Claude (web or desktop app)**

1. Download [`prd-as-code.zip`](https://github.com/antonioneto11/prd-as-code/releases/latest/download/prd-as-code.zip).
2. In Claude, open **Customize → Skills**, choose **Upload a skill**, and select
   the zip. Code execution must be enabled in your settings.
3. Start a chat: *"Help me write a PRD for …"* and paste any notes you have.

**Claude Code**

```text
/plugin marketplace add antonioneto11/prd-as-code
/plugin install prd-as-code@prd-as-code
```

Or unzip the download into `~/.claude/skills/`.

**What to ask it**

- "Help me write a PRD for a pause-subscription feature." (new spec)
- "Turn this PRD document into PRD as Code." (paste or attach the document)
- "Change the pause limit from 6 to 8 weeks and show me what that affects."
- "Review this spec and tell me what is weak."

The skill is self-contained: it bundles the templates, schemas and validators
from this repository. It follows the open
[Agent Skills](https://agentskills.io) format, so other agents that support
that format can use it too.

## A specification at a glance

```
my-feature/
├── product.yaml          # manifest: identity, profile, intent, where everything lives
├── prd.md                # the narrative: why, for whom, key trade-offs
├── requirements.yaml     # REQ-001 … what the product must do
└── features/
    └── reset.feature     # @SC-001 @REQ-001 Scenario: …
```

```yaml
# requirements.yaml
requirements:
  - id: REQ-003
    title: Single-use, expiring links
    statement: The system shall accept a reset link only once and only within 30 minutes of issuing it.
    type: functional
    priority: must
    status: implemented
```

```gherkin
@SC-004 @REQ-003
Scenario: A link expires after 30 minutes
  Given I requested a reset link 31 minutes ago
  When I open the link
  Then I see "This link has expired"
```

```console
$ python validators/validate.py examples/password-reset
PASS  examples/password-reset  (0 errors, 0 warnings)
```

Delete that scenario and CI fails with `VAL-003 requirements.yaml [REQ-003]:
behavioral requirement has no acceptance scenario`.

## Core principles

1. Product intent is independent of implementation.
2. Hypotheses are distinct from requirements.
3. Business constraints are explicit and enforceable.
4. Observable behavior is specified through testable contracts.
5. Product decisions are traceable to evidence.
6. Humans and AI agents share a common source of truth.
7. Specification complexity scales with product complexity.

Details: [specification/principles.md](specification/principles.md).

## Architecture

| # | Layer | Entities | Format |
| --- | --- | --- | --- |
| 01 | Product intent | Product, Problem, Objective, Persona | YAML + Markdown |
| 02 | Product discovery | Hypothesis, Evidence | YAML |
| 03 | Product definition | Use case, Requirement | YAML |
| 04 | Product constraints | Business rule, Policy, non-functional Requirement | YAML |
| 05 | Behavioral contracts | Scenario, State machine | Gherkin, YAML |
| 06 | Interface contracts | Contract | JSON Schema, OpenAPI |
| 07 | Validation | Metric, Experiment, Evaluation | YAML, JSONL |
| 08 | Product evolution | Decision, Risk | YAML, generated traceability |

Every entity has a stable ID (`REQ-001`, `HYP-002`, `POL-004`, …), and every
link between entities is explicit. That turns the spec into a graph you can
query. For example, here is what needs review if REQ-008 changes:

```console
$ python validators/impact.py examples/autonomous-agent-purchase REQ-008
7 entities are affected by a change to REQ-008

Business Rule
  RULE-001   Caps apply to the total landed cost  — policies.yaml
Policy
  POL-005    Renew pre-approved subscriptions without interruption  — policies.yaml
Scenario
  SC-008     A price increase above 2% requires re-confirmation  — features/purchase.feature
  …
```

Full specification: [specification/framework.md](specification/framework.md).

## Three profiles

| Profile | Use for | Artifacts |
| --- | --- | --- |
| [`minimal`](templates/minimal) | Bug fixes, small features | `prd.md`, `requirements.yaml`, `features/` |
| [`standard`](templates/standard) | New products, substantial features | + hypotheses, use cases, policies, contracts, metrics |
| [`advanced`](templates/advanced) | Agentic, regulated, mission-critical | + experiments, state machines, evaluations, golden datasets, risks, decisions, traceability, OpenAPI |

## Examples

All examples are synthetic.

| Example | Profile | Shows |
| --- | --- | --- |
| [password-reset](examples/password-reset) | minimal | The smallest useful spec |
| [shopping-cart](examples/shopping-cart) | standard | Hypotheses with evidence, policy precedence, event contracts |
| [document-upload](examples/document-upload) | standard | Security, privacy and accessibility NFRs; a lifecycle encoded in a contract |
| [autonomous-agent-purchase](examples/autonomous-agent-purchase) | advanced | An AI agent spending money within a mandate: state machines, evaluations for non-deterministic behavior, a resolved conflict, risks |

## Validation

| Rule | Checks |
| --- | --- |
| VAL-001 | IDs are unique |
| VAL-002 | Every reference resolves |
| VAL-003 | Behavioral requirements have acceptance scenarios |
| VAL-004 | Every scenario has an ID and references a requirement |
| VAL-005 | Hypotheses have validation *and* falsification criteria |
| VAL-006 | Data contract examples satisfy their schemas |
| VAL-007 | Normative conflicts are resolved before approval |
| VAL-008 | Artifacts conform to the framework schemas |
| VAL-009 | The declared profile's artifacts are present |
| VAL-010 | The committed traceability matrix is current |
| VAL-011 | State machines are well-formed |
| VAL-012 | Requirements trace to intent; objectives are measured |
| VAL-013 | No template placeholders are left unfilled |

See [specification/validation.md](specification/validation.md), including what
the validators deliberately do **not** check.

## Quick start

```bash
git clone <this repository> && cd prd-as-code
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp -R templates/standard ../my-product/spec       # start a new spec
python validators/validate.py ../my-product/spec  # fails until you replace the <placeholders>
pytest -q                                         # test the validators
```

To validate specs in your own repository's CI, copy
[.github/workflows/validate.yml](.github/workflows/validate.yml) and point it at
your spec directory. A reusable action is on the roadmap.

## Working with AI agents

[AGENTS.md](AGENTS.md) tells coding and product agents how to read, change and
validate a PRD as Code specification. Point your agent at it, or copy it into
your product repository.

## Roadmap

| Release | Focus |
| --- | --- |
| **v0.1** (this) | Specification, schemas, templates, examples, reference validators, CI, traceability and impact analysis, downloadable skill |
| v0.2 | Installable CLI (`prd validate`, `prd impact`, `prd new`), reusable GitHub Action, pre-commit hook |
| v0.3 | Execution bridges: run Gherkin with common BDD runners, run evaluations against thresholds, report coverage per requirement |
| v0.4 | Agent integration: an MCP server exposing the product graph, plus LLM-assisted detection of contradictions in prose (advisory, human-confirmed) |
| v0.5 | Policy-language bridges (CEL, Rego) and specification diffs in pull requests |
| v1.0 | Stable specification with a conformance suite for alternative validators |

## Status

Early-stage open specification. It does not claim to be a standard. It is a
coherent, practical proposal meant to be adopted, challenged and improved.
Contributions, alternative approaches and real-world reports are welcome; see
[CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
