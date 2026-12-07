# Interview guide

Questions to ask, in order, for each profile. Ask two or three at a time. Offer
a draft answer whenever you can infer one, because correcting a draft is easier
than answering from scratch. Skip anything already answered by what they
pasted.

## Round 0: orientation (all profiles)

1. What are you building, in a sentence or two?
2. Who is it for, and what is hard for them today?
3. Is anything already written: notes, an old PRD, a ticket, research?

Use the answers to choose the profile (see SKILL.md, step 1).

## Minimal profile

**Round 1: problem and outcome**
- What happens today that should not, or cannot happen that should?
- When this ships, what will be true for the user?
- What is explicitly out of scope?

**Round 2: behavior**
- Walk me through the main path, step by step, as the user sees it.
- What can go wrong, and what should the user see in each case?
- Are there limits: time, size, count, rate, who is allowed?

Each distinct "the system must…" becomes a requirement. Each path and each
failure case becomes an acceptance example. Numbers matter: "expires after 30
minutes" is testable, "expires after a while" is not. Ask for the number.

## Standard profile

Do the minimal rounds first, then:

**Round 3: people and goals**
- Who are the distinct actors: end users, admins, other systems, partners?
- What does success look like for the business? For the user?

**Round 4: beliefs and evidence**
- What are you betting on that might not be true?
- For each bet: what have you actually observed that supports it? Where did it
  come from and how many people or data points?
- What result would convince you the bet was right? What result would convince
  you it was wrong?

The last question is the one PMs find hardest and the one that matters most. If
they cannot name a refuting result, help them with a threshold: "if fewer than
X% do Y within Z weeks, would you drop this?"

**Round 5: rules and boundaries**
- What does the business or the domain require regardless of this feature
  (legal, contractual, pricing, eligibility)? These are business rules.
- What must the product always block, always require, or always allow? What
  happens on violation: block, escalate to a human, warn, or just log? These
  are policies.
- Do any two of these pull against each other? Which wins?

**Round 6: data and measurement**
- What are the main things the product stores or exchanges (an order, a
  document, an event)? What fields are required and what values are legal?
- How will you measure the objectives? What is the exact formula? Do you know
  the current baseline? What must not get worse (a guardrail)?

Leave baselines and targets `null` if unknown and list them as open questions.

## Advanced profile

Do the standard rounds first, then:

**Round 7: lifecycle**
- What states does the central thing go through (for example proposed,
  approved, completed, cancelled)? What moves it from one to the next? Which
  states are final?

**Round 8: non-deterministic behavior** (AI and agent products)
- Where does the system use judgment rather than a fixed rule?
- What does a good decision look like there? Can you give five to ten example
  inputs with the expected outcome? Those become the first test dataset.
- What pass rate is acceptable? Which failures must never happen?

**Round 9: risk and human oversight**
- What is the worst thing this could do to a user, to the business, to a third
  party? How likely is it? What stops it?
- Where must a human approve before the system acts?
- What should happen when someone tries to manipulate the system?

**Round 10: decisions and tests**
- Which significant choices have already been made, and why? What alternatives
  were rejected?
- How will each untested bet be tested: an A/B test, a pilot, a prototype?

## Converting a document

When the PM gives you an existing PRD:

1. Read it all, then sort every statement into: problem, objective, persona,
   belief (hypothesis), observation (evidence), commitment (requirement),
   constraint (rule or policy), behavior (acceptance example), measure
   (metric), choice (decision), or implementation detail (leave out, and say
   so).
2. Draft the spec from what is there. Do not ask about things the document
   already answers.
3. Report the gaps, which are usually the same ones:
   - requirements with no stated failure behavior
   - beliefs written as facts, with no evidence
   - no refuting result for any bet
   - metrics with no formula or baseline
   - vague quantities ("fast", "secure", "a few")
4. Ask about the gaps in priority order, a few at a time. Anything they cannot
   answer becomes an open question, not an invented value.

## When the PM is short on time

Offer this: "Give me ten minutes of answers and I'll draft the rest for you to
correct." Then follow "When you cannot ask, or they do not know" in SKILL.md:
record each assumption in the entity's `notes` and under **Assumptions** in
`prd.md`, keep every entity at `proposed`, and repeat the assumptions in the
hand-over summary.
