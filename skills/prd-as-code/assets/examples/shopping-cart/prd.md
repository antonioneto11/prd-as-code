# Shopping Cart

> Standard PRD. This narrative explains intent and rationale. Every claim that
> must be checked lives in a structured file and is referenced here by ID.

## 1. Product intent

**Problem.** The cart is where purchase intent is stored, and today it lies.
Prices, promotions and stock move underneath a cart that may be days old, but we
only revalidate on the payment page — so 6.8% of checkout starts meet a changed
price, a missing item or a rejected quantity at the worst possible moment
(PROB-001). Separately, most carts start anonymous and are thrown away when the
shopper signs in or changes device (PROB-002). Both show up in the funnel
(EVD-001, EVD-003) and in support volume (EVD-002).

**Objectives.** Make the cart the shopper sees the cart they pay for (OBJ-001),
and make it follow them across sign-in, devices and a reasonable amount of time
(OBJ-002).

**Users.** Guest shoppers (PER-001) and returning account holders (PER-002) are
the same people at different moments; the merge in UC-003 is the bridge between
them. Merchandising (PER-003) shapes the cart indirectly through purchase limits.

## 2. Discovery

Three beliefs drive the design, each with explicit confirm/refute thresholds in
[hypotheses.yaml](hypotheses.yaml):

- **HYP-001** — revalidating on every view, not just at payment, removes most
  surprises without hurting conversion. Currently in A/B test; this is the
  riskiest bet because it puts pricing and inventory on the hot path (REQ-008).
- **HYP-002** — merging, not replacing, the guest cart recovers abandoned
  purchases. EVD-004 is a small usability sample; the quantitative case rests on
  EVD-003.
- **HYP-003** — enforcing limits at add-to-cart is strictly better than at
  payment. MET-004 is the guardrail that would tell us we were wrong.

## 3. Definition

**In scope:** add, update and remove (UC-001); server-side repricing and stock
checks with per-line change flags (UC-002); guest-to-account merge (UC-003);
per-SKU purchase limits (UC-004); expiry of idle carts.

**Out of scope:** saved-for-later lists, shared carts, stock reservation
(explicitly ruled out by RULE-002), tax and shipping estimation, and checkout
itself.

Key decisions encoded in [requirements.yaml](requirements.yaml):

- One line per SKU, at most 50 lines (REQ-001). Quantity 0 is a removal
  (REQ-002), so clients need one code path for "decrement to nothing".
- Changes are *flagged, not hidden* (REQ-004, REQ-005). An out-of-stock line
  stays visible at zero value so the shopper understands what happened.
- Merge sums quantities for the same SKU (REQ-006). Users in EVD-004 split
  between "sum" and "take the larger"; summing then capping is predictable and
  never silently drops what the shopper chose most recently.
- Guest carts expire after 30 days, account carts after 90, measured from the
  last *change* (REQ-007). Viewing does not extend a cart's life, otherwise a
  cart left open in a background tab would never expire.

## 4. Constraints

[policies.yaml](policies.yaml) holds three rules and three policies. Worth
calling out:

- **RULE-001** is why REQ-004 exists: the charged price is the price at order
  time, so any difference must be shown *before* payment.
- **POL-001 vs POL-002.** Both govern `cart.line.quantity` with opposite effects:
  merges are *allowed* to sum quantities, but nothing may exceed the purchase
  limit. Precedence (100 over 50) resolves it — the limit wins — and SC-015
  demonstrates it.
- **POL-003** gates checkout on an acknowledged cart, which is what turns
  "flagged" into "no surprises".

Non-functional requirements: latency budget for revalidation on every view
(REQ-008), no lost updates across tabs and devices (REQ-009), and guest-cart
privacy (REQ-010).

## 5. Behavior

Acceptance scenarios in [features/](features/), grouped by journey:
`cart-items.feature` (building the cart, including the limit table in SC-003),
`cart-pricing-inventory.feature` (repricing, stock and the checkout gate) and
`cart-lifecycle.feature` (merge and expiry). Each scenario carries its own
`@SC-…` ID and the `@REQ-…` it verifies; Rule-level tags apply to every scenario
beneath them.

## 6. Interfaces

Data contracts in [schemas/](schemas/):

- **CTR-001** `cart.schema.json` — the cart returned by every read and write,
  including `version` for optimistic concurrency and `checkout_allowed` for
  POL-003.
- **CTR-002** `cart-item.schema.json` — a line, with `price_at_add_minor` next
  to the current price so clients can render "was / now" without extra calls.
- **CTR-003** `cart-updated.event.schema.json` — one event per committed
  change, including system-initiated ones, feeding MET-001 and MET-002.

Money is always integer minor units with an ISO 4217 currency. CTR-001 references
CTR-002 for its lines (`$ref: cart-item.schema.json`), so the line shape is defined once.

## 7. Validation

[metrics.yaml](metrics.yaml): MET-001 (checkout surprise rate) measures OBJ-001;
MET-002 (sign-in carry-over) measures OBJ-002; MET-003 (cart-to-order
conversion) is the business outcome both should move; MET-004 (add-to-cart
success) is the guardrail against over-enforcement and latency regressions.

Launch criteria: HYP-001's A/B result meets its validation criteria and MET-004
holds at or above 99.5% for 14 consecutive days at 100% rollout.

## 8. Evolution

- 0.1.0 — Initial problem framing and hypotheses.
- 0.2.0 — Added guest merge after EVD-003; cart expiry split by cart type.
- 0.3.0 — Purchase limits moved from checkout to add-to-cart (HYP-003);
  POL-001/POL-002 precedence made explicit.

At the advanced profile these changes would be recorded as decisions in
`decisions.yaml`.

## Open questions

- Should a price *decrease* require acknowledgement, or only be shown? Today
  REQ-004 flags both. — Product, before UC-002 is implemented
- Do we notify account holders before their cart expires (e.g. at day 83)? —
  Lifecycle marketing, Q1 planning
- Does a lowered purchase limit (UC-004) need to reach carts immediately, or is
  "on next view" acceptable for launch-day drops? — Merchandising
