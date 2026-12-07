# Delegated agent purchasing

> Advanced-profile example. This narrative carries the reasoning; every
> normative statement lives in a structured artifact and is cited by ID.

## 1. Product intent

People already ask AI assistants to *find* things to buy. Very few let them
*buy*, because handing an agent a payment card is all-or-nothing (PROB-001,
EVD-001). Merchants, for their part, see agent-initiated checkouts as a fraud
signal (PROB-002, EVD-003).

We want people to delegate routine purchases with confidence (OBJ-001), with a
hard guarantee that nothing is bought outside what they authorized (OBJ-002),
and with merchants accepting those orders (OBJ-003).

Actors: the delegating person (PER-001), the purchasing agent (PER-002), the
merchant (PER-003) and risk operations (PER-004).

## 2. Discovery

| Hypothesis | Status | How we test it |
| --- | --- | --- |
| HYP-001 — people delegate if they control caps and approvals | testing | EXP-003 |
| HYP-002 — approval escalations stay rare enough to be useful | validated | EXP-001 (concierge pilot) |
| HYP-003 — merchants accept orders carrying a signed mandate proof | testing | EXP-002 (shadow mode) |

## 3. Definition

The central object is the **spending mandate** (REQ-001, CTR-001): caps per
purchase and per month, an approval threshold, allowed categories and merchants,
and an expiry. The agent may only act inside it.

Use cases: set up a mandate (UC-001), complete a routine purchase (UC-002),
approve an escalated purchase (UC-003), revoke a mandate (UC-004).

## 4. Constraints

The safety model rests on one decision (DEC-001): **mandate enforcement is
deterministic and runs outside the model.** The agent proposes; a policy engine
disposes. Policies POL-001…POL-005 and rules RULE-001…RULE-003 define that
engine's behavior, including precedence between overlapping policies.

A real conflict surfaced during design: re-confirming purchases whose price
rose (REQ-008) contradicts uninterrupted subscription renewals (POL-005).
DEC-002 resolves it, and the validator checks that resolution exists (VAL-007).

## 5. Behavior

Deterministic behavior is specified in [features/](features/). The purchase
lifecycle is a state machine (SM-001); mandates have their own (SM-002).

What the agent *chooses* to buy is not deterministic, so it is specified by
evaluation rather than by scenarios: REQ-012 is verified by EVAL-001 against a
golden dataset. Adversarial attempts to escape the mandate are covered by
EVAL-002, which must show zero violations before release.

## 6. Interfaces

Data contracts in [schemas/](schemas/) (mandate, purchase request, purchase
decision event, approval request) and the HTTP surface in
[openapi.yaml](openapi.yaml).

## 7. Validation

North star: delegated purchase completion rate (MET-001). The release-blocking
guardrail is out-of-mandate execution rate (MET-002), which must be zero.

## 8. Evolution

Decisions are logged in [decisions.yaml](decisions.yaml); open risks in
[risk_register.yaml](risk_register.yaml). The traceability matrix is generated
(`validate_traceability.py --write`) and CI fails if it is stale.

## Out of scope (this release)

Refunds and returns, purchases in more than one currency per mandate, and
agents negotiating prices.
