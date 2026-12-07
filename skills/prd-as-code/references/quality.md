# What good looks like

The checker confirms a spec is well-formed and linked. It cannot tell whether
the content is any good. Use this file when writing and when reviewing.

## Requirements

A good requirement is one commitment, observable from outside, with its numbers
stated, and free of implementation.

| Weak | Why | Better |
| --- | --- | --- |
| The system should be fast. | Not measurable. | Non-functional, `fit_criterion`: "p95 page load under 2 seconds on a 4G connection." |
| Users can manage their cart. | Several capabilities in one. | Split: add an item; change a quantity; remove an item. |
| Store reset tokens in Redis with a 30-minute TTL. | Implementation. | "The system shall accept a reset link only within 30 minutes of issuing it." |
| The system shall handle errors gracefully. | No observable behavior. | "When payment is declined, the system shall keep the cart intact and show the decline reason." |
| Users will love one-click reorder. | A belief, not a commitment. | A hypothesis, plus the requirement "The system shall let a user reorder a past order in one action." |

Check: could two engineers read it and build different things? If so, it needs
a number, a condition or a split.

## Hypotheses

A good hypothesis names the change, the people, the expected result, and two
thresholds with a gap between them.

- **Statement:** "We believe that showing delivery dates on the cart page will
  reduce abandonment for first-time buyers."
- **Confirms:** "Cart-to-checkout rate for first-time buyers rises by at least
  3 percentage points over 4 weeks."
- **Refutes:** "The rate rises by less than 1 point, or support contacts about
  delivery dates increase."

Warning signs: the refuting result is just the opposite of the confirming one
with no threshold; no time window; a result nobody could measure; or a
hypothesis marked validated because the team agrees with it.

## Evidence

Evidence records what was observed, not what was concluded. "14 of 18
interviewees named spending limits as a precondition" is evidence. "Users want
control" is an interpretation. Include the source, the date and the sample
size when known. If the PM has none, that is a legitimate state: record the
hypothesis as `untested` with `confidence: low`.

## Acceptance examples

- Cover the main path, each failure the PM described, and each boundary
  ("exactly at the limit", "one over").
- One behavior per scenario. If the title needs "and", split it.
- Concrete values: "a total of 50.01", not "an amount above the threshold".
- Written from the user's side. No table names, endpoints or status codes
  unless the product *is* an API.
- A `Then` that someone could actually observe.
- Do not invent interface wording. If the PM gave no copy, describe what the
  user learns ("I am told a pause must be between 1 and 6 weeks") rather than
  quoting a made-up message.

A spec with only happy-path examples is the most common weakness. For every
requirement, ask "what should happen when this goes wrong?"

## Policies and rules

- A **rule** is true about the domain whether or not this product exists
  ("an order total includes tax and shipping").
- A **policy** is something the product enforces, with a consequence
  ("purchases above the cap are blocked").
- A **requirement** is a capability the product provides. When a limit is the
  point ("at most 2 pauses in 12 months"), state the number once, in the
  policy, and let the requirement refer to it: "The system shall enforce the
  pause limit (POL-002)." Two copies of a number drift apart.
- Every policy should have an acceptance example or an evaluation showing it
  holding, especially the denial case.
- When two policies cover the same subject, the spec must say which wins.

## Metrics

A good metric has a formula with numerator, denominator and population, a
window, and a direction. "Engagement" is not a metric. "Weekly active users
who complete at least one upload / weekly active users, rolling 28 days" is.
Every objective needs one, and at least one guardrail should say what must not
get worse.

## The narrative (`prd.md`)

Good narratives are short, explain the *why* and the trade-offs, name what is
out of scope, and list open questions with an owner. They cite IDs instead of
repeating content. If a statement in `prd.md` is a commitment and has no ID,
it belongs in a structured file.

## Review checklist

When asked to review a spec, run the checker, then report on:

1. Beliefs written as requirements, or requirements that rest on an untested
   hypothesis without saying so.
2. Requirements that are vague, compound or implementation-bound.
3. Requirements whose only examples are happy paths.
4. Hypotheses with no real refuting threshold.
5. Objectives with no metric, or metrics with no formula.
6. Policies with no example of the boundary being enforced.
7. Contradictions in prose that the checker cannot see.
8. Entities that add nothing: duplicates, or filler added for completeness.

Lead with the two or three findings that matter most, each with a suggested
fix. Then list the rest briefly.
