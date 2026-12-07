# <Product name>

> Standard PRD. This narrative explains intent and rationale. Every claim that
> must be checked lives in a structured file and is referenced here by ID.

## 1. Product intent

**Problem.** <PROB-001 in prose. Who, what friction, how often, at what cost.>

**Objectives.** <OBJ-001 — the outcome we want and why it matters now.>

**Users.** <PER-001 and the context they work in.>

## 2. Discovery

What we believe but have not yet proven is in [hypotheses.yaml](hypotheses.yaml).
What we have observed is recorded there as evidence (EVD-…).

## 3. Definition

- Scope: <in / out>
- Use cases: [use_cases.yaml](use_cases.yaml)
- Requirements: [requirements.yaml](requirements.yaml)

## 4. Constraints

Business rules and policies: [policies.yaml](policies.yaml). Non-functional
requirements are in `requirements.yaml` with `type: non_functional`.

## 5. Behavior

Acceptance scenarios: [features/](features/). Each scenario is tagged with its
own `@SC-…` ID and the `@REQ-…` it verifies.

## 6. Interfaces

Data contracts: [schemas/](schemas/). Each schema carries an `x-prd` annotation
and examples that are validated in CI.

## 7. Validation

Success metrics: [metrics.yaml](metrics.yaml).

## 8. Evolution

Record significant changes in the product's changelog and, at the advanced
profile, in `decisions.yaml`.

## Open questions

- <Question> — owner, due date
