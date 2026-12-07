# The PRD as Code framework

Version 0.1 · Status: draft

## 1. Purpose

PRD as Code represents product intent as a set of version-controlled,
interlinked and machine-checkable artifacts. It aims to make a product
specification something that can be **reviewed in a pull request, validated in
CI, and used directly by AI agents**, without losing the narrative that humans
need.

## 2. Architecture

A specification has eight layers. Each layer answers one question and has a
preferred format.

| # | Layer | Question it answers | Entities | Format |
| --- | --- | --- | --- | --- |
| 01 | Product intent | Why does this exist, and for whom? | PROD, PROB, OBJ, PER | YAML (`product.yaml`) + Markdown |
| 02 | Product discovery | What do we believe, and how do we know? | HYP, EVD | YAML |
| 03 | Product definition | What will the product do? | UC, REQ | YAML |
| 04 | Product constraints | What must always or never happen? | RULE, POL, non-functional REQ | YAML (+ optional policy language) |
| 05 | Behavioral contracts | How does it behave, concretely? | SC, SM | Gherkin, YAML |
| 06 | Interface contracts | What data and interfaces does it expose? | CTR | JSON Schema, OpenAPI |
| 07 | Validation | How do we know it works and creates value? | MET, EXP, EVAL | YAML, JSONL |
| 08 | Product evolution | What did we decide, and what could go wrong? | DEC, RISK | YAML, generated matrix |

## 3. The product graph

A specification is a graph, not a document. Entities are nodes; references
are directed edges from the dependent entity to what it depends on.

```
PROB ◄── OBJ ◄── HYP ◄── EVD
          ▲       ▲        
          │       │        
          UC ◄── REQ ◄──── SC   (scenarios verify requirements)
                  ▲  ▲
         RULE/POL ┘  └── CTR    (constraints and contracts attach to requirements)
                  ▲
        MET ──────┘  EVAL ──► REQ/POL     (metrics measure; evaluations assess)
        EXP ──► HYP              RISK ──► affected entities, mitigations
        DEC ──► affected entities, resolved conflicts, evidence
```

Because every edge is explicit, tools can answer questions such as:

- *Impact analysis.* REQ-004 is changing: which scenarios, contracts, policies,
  state machines and risks need review? (`validators/impact.py`)
- *Coverage.* Which requirements have no acceptance scenario?
- *Rationale.* Which evidence justifies this decision?

## 4. Format rules

Each format is used for the job it is good at. The framework does not accept
substitutes. For example, acceptance criteria in prose do not count as scenarios.

| Artifact | Format | Why |
| --- | --- | --- |
| Vision, rationale, narrative | Markdown (`prd.md`) | Humans need a story. It cites IDs rather than restating them. |
| Intent, hypotheses, requirements, use cases, rules, policies, metrics, experiments, risks, decisions | YAML | Structured, diffable, schema-checked. |
| Acceptance criteria | Gherkin | Executable by BDD runners, readable by everyone. |
| Data contracts | JSON Schema 2020-12 | Checkable, with examples that are themselves checked. |
| HTTP interfaces | OpenAPI 3.1 | Industry standard; operations cite requirements via `x-prd-requirements`. |
| State transitions | YAML (`state_machines.yaml`) | Reachability and determinism can be checked. |
| Evaluation cases | JSONL | One case per line; easy to append and to stream. |
| Policy conditions | Any declared language (`cel`, `rego`, `pseudo`, …) | The framework records the expression; your policy engine runs it. |

**Gherkin is not the framework.** It is the language for one layer: behavior.

### 4.1 Gherkin conventions

- Every scenario has exactly one `@SC-NNN` tag.
- Every scenario references at least one requirement with `@REQ-NNN`. Tags on
  `Feature:` or `Rule:` are inherited by the scenarios beneath them.
- Scenarios may also cite policies, rules or decisions (`@POL-005`, `@DEC-002`)
  to make the link explicit.
- Tags on an `Examples:` block are ignored for traceability.

### 4.2 Contract conventions

Each JSON Schema in the contracts directory carries an `x-prd` annotation:

```json
"x-prd": {
  "id": "CTR-002",
  "kind": "request",
  "implements": ["REQ-002", "RULE-001"],
  "invalid_examples": [ { "…": "a payload that must be rejected" } ]
}
```

Its standard `examples` must validate against the schema, and its
`invalid_examples` must not. This keeps the contract and its documentation
honest.

### 4.3 Extensions

Any key beginning with `x-` is allowed on entities, on the manifest and in
`artifacts`. Validators ignore extension keys but still check references found
inside them.

## 5. Profiles

| Profile | For | Required artifacts |
| --- | --- | --- |
| `minimal` | Bug fixes, small features, simple workflows | `context`, `requirements`, `behaviors` |
| `standard` | New products and substantial features | minimal + `hypotheses`, `use_cases`, `policies`, `contracts`, `metrics` |
| `advanced` | Agentic, regulated or mission-critical systems | standard + `experiments`, `state_machines`, `evaluations`, `golden_datasets`, `risks`, `decisions`, `traceability` (`openapi` optional) |

A product may declare artifacts beyond its profile. Optional artifacts are
validated the same way as required ones.

## 6. The manifest

`product.yaml` is the entry point for people and agents. It declares:

- `spec_version`: the framework version the spec targets.
- `product`: ID, name, version, status, owner.
- `profile`.
- `intent`: problems, objectives and personas (optional at `minimal`).
- `artifacts`: a map from artifact kind to a relative path.
- `validation`: per rule family, `required` (errors block), `recommended`
  (errors become warnings) or `off`.

See [`schemas/product.schema.json`](../schemas/product.schema.json).

## 7. Validation

The rules are listed in [validation.md](validation.md). The reference validators
in `validators/` implement them. Other implementations are welcome. Conformance
means producing the same pass/fail outcome on the examples and templates in
this repository.

## 8. Human approval

The `human_approval` setting records that consequential changes to the spec
need human sign-off. The validators do not enforce it. Enforce it in your
repository with branch protection and `CODEOWNERS` on the spec directory, so
that an agent can propose a change but cannot merge one.
