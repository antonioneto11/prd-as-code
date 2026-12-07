# Principles

PRD as Code rests on seven principles. Each one constrains how the framework is
built and how a specification written with it should look.

## 1. Product intent is independent of implementation

A specification says *what* must be true and *why*, never *how* it is built.
Technology, language, infrastructure and AI provider are implementation choices.
They belong in design documents and code, not in requirements.

*In practice:* a requirement such as "The system shall end all existing sessions
after a password reset" is valid. "Use Redis to store session revocations" is
not a requirement.

## 2. Hypotheses are distinct from requirements

A hypothesis is a belief that could turn out to be false. A requirement is a
commitment. Mixing the two hides risk: teams build guesses as if they were
facts. Every hypothesis states what would confirm it *and what would refute it*.

*In practice:* `hypotheses.yaml` and `requirements.yaml` are separate files. A
requirement can cite the hypothesis it serves (`hypotheses: [HYP-001]`), which
makes it clear the requirement may change once the evidence is in.

## 3. Constraints are explicit and enforceable

Business rules and policies are written as standalone entities with a declared
enforcement level and consequence. When two policies cover the same subject,
the spec says which one wins, through `precedence` or a recorded decision.

## 4. Observable behavior is specified through testable contracts

Behavior is specified in Gherkin, data in JSON Schema, interfaces in OpenAPI.
Each format can be executed or checked. Prose explains; it does not specify.
Behavior that is not deterministic, such as an AI agent's choices, is specified
by evaluations with thresholds.

## 5. Decisions are traceable to evidence

Every entity has a stable ID, and references between entities are explicit. You
can follow a path from a customer problem to the scenario that proves it is
addressed, and from a decision to the evidence behind it.

## 6. Humans and agents share one source of truth

The same files serve a product manager reading the narrative, an engineer
implementing a scenario, and an agent planning work or running impact analysis.
There is no separate "agent version" of the spec.

## 7. Specification effort scales with product complexity

A bug fix needs three files. A regulated agentic system needs fifteen. Profiles
(`minimal`, `standard`, `advanced`) make the expected depth explicit, and
validation enforces only what the declared profile requires.
