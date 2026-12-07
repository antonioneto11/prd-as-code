# Terminology

## Entities

Every product artifact is an instance of one entity type. Each entity has an
ID of the form `PREFIX-NNN`, with at least three digits. IDs are unique within a
product and are never reused, even after the entity is deprecated.

| Entity | Prefix | Definition | Lives in |
| --- | --- | --- | --- |
| Product | `PROD` | The product or feature being specified. | `product.yaml` |
| Problem | `PROB` | A customer friction worth solving, described from the customer's side. | `product.yaml` → `intent` |
| Objective | `OBJ` | A desired outcome. Addresses one or more problems. | `product.yaml` → `intent` |
| Persona | `PER` | An actor: a human, an agent, a system or an organization. | `product.yaml` → `intent` |
| Hypothesis | `HYP` | A falsifiable belief, with validation and falsification criteria. | `hypotheses.yaml` |
| Evidence | `EVD` | An observation that supports or refutes hypotheses. | `hypotheses.yaml` |
| Use case | `UC` | An interaction through which an actor obtains value. | `use_cases.yaml` |
| Requirement | `REQ` | A capability (functional) or quality (non-functional) the product must have. | `requirements.yaml` |
| Business rule | `RULE` | A fact or constraint of the domain. | `policies.yaml` |
| Policy | `POL` | An enforceable boundary with a declared consequence when violated. | `policies.yaml` |
| Scenario | `SC` | An example of expected behavior, written in Gherkin. | `features/*.feature` |
| Contract | `CTR` | A data or interface definition (JSON Schema with an `x-prd` annotation). | `schemas/` |
| Metric | `MET` | A quantifiable outcome with a precise definition. | `metrics.yaml` |
| Experiment | `EXP` | A planned or completed test of hypotheses. | `experiments.yaml` |
| State machine | `SM` | The allowed states and transitions of a domain entity. | `state_machines.yaml` |
| Evaluation | `EVAL` | A repeatable assessment, with thresholds, of behavior that scenarios cannot pin down. | `evaluations/` |
| Risk | `RISK` | A potential adverse outcome and its mitigations. | `risk_register.yaml` |
| Decision | `DEC` | An approved product decision with context, alternatives and evidence. | `decisions.yaml` |

## Other terms

**Artifact.** A file or directory declared in `product.yaml` under `artifacts`.

**Profile.** The declared depth of a specification: `minimal`, `standard` or
`advanced`. A profile defines which artifacts must be present.

**Reference.** Any field value that is an entity ID. References are directional
(the referencing entity depends on the referenced one), and every reference
must resolve.

**Behavioral requirement.** A requirement that describes observable behavior
and therefore needs at least one scenario. Functional requirements are
behavioral by default. Set `behavioral: false` when behavior is
non-deterministic and verified by an evaluation instead.

**Normative conflict.** Two active entities that cannot both be satisfied. A
conflict is either declared (`conflicts_with`) or detected: two policies on the
same `subject` with opposite `effect` and no differing `precedence`. A conflict
is resolved by an accepted decision that lists both entities in `resolves`.

**Active.** An entity whose status is not `deprecated`, `superseded`,
`rejected`, `retired`, `cancelled` or `closed`.

**Traceability matrix.** A generated view, per requirement, of what it traces
to and what references it. At the advanced profile the matrix is committed, and
CI fails if it is out of date.

## Normative language

In this specification, **must**, **must not**, **should** and **may** are used
in the sense of RFC 2119. In product requirements, the `priority` field uses
MoSCoW (`must`, `should`, `could`, `wont`) instead.
