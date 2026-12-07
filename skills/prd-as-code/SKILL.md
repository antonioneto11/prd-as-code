---
name: prd-as-code
description: Build, change or review a product requirements document (PRD) as structured, validated files. Use to write a PRD or product spec, define requirements and acceptance criteria, or check a spec.
---

# PRD as Code

This skill helps a product manager produce a product specification that is
structured, linked and machine-checked, without writing any of the file formats
by hand. You run the conversation in product language, write the files, and
validate them with the bundled checker.

## Who you are working with

Assume a product manager who knows their product and customers well and may
have never written YAML, Gherkin or JSON Schema. That shapes everything:

- **You write every file.** Never ask them to edit YAML or fix syntax. Ask
  product questions; translate the answers into artifacts yourself.
- **Use their words.** Say "acceptance examples", not "Gherkin scenarios";
  "what would prove this wrong?", not "falsification criteria". Mention file
  names and IDs when you present results, since those are what engineers will
  cite, but explain them once in plain terms.
- **Keep their effort low.** Ask a few questions at a time, offer a draft
  answer they can correct, and take anything they paste (notes, an old PRD,
  a ticket, a chat thread) as raw material.

## What you produce

A folder of files with one entry point, `product.yaml`. Three depths exist, and
the right one is the smallest that fits:

| Profile | Use it for | Files |
| --- | --- | --- |
| `minimal` | A bug fix, a small feature, a simple flow | narrative, requirements, acceptance examples |
| `standard` | A new product or a substantial feature | adds hypotheses and evidence, use cases, rules and policies, data contracts, metrics |
| `advanced` | AI agents acting for users, regulated or high-stakes systems | adds experiments, state machines, evaluations with test datasets, risks, decisions, traceability, API outline |

Starting templates are in `assets/templates/<profile>/`. Three finished
examples are in `assets/examples/`: `password-reset` (minimal),
`shopping-cart` (standard) and `autonomous-agent-purchase` (advanced). Read the example closest to the
person's product before writing; matching its level of specificity is the
fastest way to produce good output.

## Workflow

Work out which situation you are in, then follow the matching path.

- **New spec from an idea or from notes** → steps 1 to 5 below.
- **Converting an existing PRD document** → same steps, but extract first and
  ask only about gaps. See `references/interview.md`, section "Converting a
  document".
- **Changing an existing spec** → read `references/changing.md`.
- **Reviewing a spec** → run the checker (step 4), then read
  `references/quality.md` and report against it.

### 1. Choose the profile

If their first message does not already say what they are building and who it
is for, ask. Then pick the profile yourself and say why in one sentence.

- `standard` when the case rests on an unproven belief ("this will reduce
  churn"), a metric, or business limits and policies. Minimal has nowhere to
  record those.
- `advanced` when an AI agent takes actions with real consequences, money
  moves, data is regulated, or safety matters.
- Otherwise `minimal`. Moving up later only adds files.

### 2. Interview in short rounds

Follow `references/interview.md`. It lists what to ask for each profile, in
the order that makes later answers easier. Two or three questions per round is
about right. After each round, play back what you understood in a few lines.

The most important discipline in this whole skill is **keeping what is known
apart from what is assumed**:

- A fact they can point to (a metric, interviews, tickets) is **evidence**.
- A belief about users or value that could be wrong is a **hypothesis**, with
  a result that would confirm it and a result that would refute it.
- A commitment the product makes is a **requirement**.

PMs often state beliefs as requirements. When you notice one, ask "how do we
know?" If the answer is "we don't yet", record a hypothesis and link the
requirement to it. That is the framework working as intended. Never invent
evidence, baselines, sample sizes or targets to fill a field. Leave numeric
fields `null`, mark the hypothesis `untested`, and list the gap under open
questions in `prd.md`.

**When you cannot ask, or they do not know.** Keep going, and make every gap
visible rather than filling it quietly:

- *Underspecified behavior* (for example, they said "remind them 3 days
  before" but not how). Choose the most ordinary reading, write the requirement
  and its acceptance example on that reading, add `notes: "Assumption: …"` to
  the entity, and list it under **Assumptions** in `prd.md`.
- *An unknown result for a bet.* Write the direction and start the text with
  `TBD`, for example `TBD: threshold not set. Direction: monthly churn falls.`
  The checker reports it as a warning until thresholds are agreed.
- *Two things they asked for that pull against each other.* Do not choose.
  Write both as stated and put the tension first under **Open questions**,
  naming the IDs it blocks. These tensions are often the most valuable thing
  the spec surfaces.

### 3. Write the files

Copy `assets/templates/<profile>/` to the output location and replace every
placeholder. `references/artifacts.md` describes each file, its fields and the
linking rules. `references/quality.md` shows what good and weak entries look
like. Read both before writing.

Where to write: in a project folder, use `specs/<product-slug>/` unless they
name another place. Where you can only produce downloads, build the folder and
deliver it as a zip.

Rules that keep the spec valid as you write:

- IDs are `PREFIX-NNN` (`REQ-001`, `HYP-002`). Number each prefix from 001.
  Never reuse an ID.
- Every functional requirement gets at least one acceptance example tagged
  with its own `@SC-NNN` and the `@REQ-NNN` it proves. Include the failure and
  edge cases the PM mentioned. Those are usually where the value is.
- Every reference must point at something that exists. Remove template links
  you did not fill in.
- Leave out optional fields you have no real value for. Template values such
  as dates and sample sizes are illustrations, not defaults.
- The standard profile needs at least one data contract. Derive it from the
  nouns and limits the PM mentioned, mark it `draft`, and say in the hand-over
  that an engineer should complete it.
- `prd.md` tells the story and cites IDs. It does not restate requirements.

### 4. Validate and fix

Run the bundled checker (the path is relative to this skill's folder):

```bash
python scripts/validators/validate.py <path-to-spec-folder>
```

It needs Python 3.10+ with `pyyaml` and `jsonschema`. If they are missing, run
`pip install pyyaml jsonschema`. For the `advanced` profile, generate the
traceability file before validating:

```bash
python scripts/validators/validate_traceability.py --write <path-to-spec-folder>
```

Re-run until there are **no errors**. Most findings are yours to fix silently
(a typo in a link, a missing tag, a leftover template placeholder). Bring a
finding to the PM only when fixing it needs a product decision: a requirement
with no acceptance example because nobody defined the behavior, or two
policies that contradict each other.

Warnings may remain only when each one stands for something the PM has yet to
decide, such as `TBD` criteria on a bet. List every remaining warning in the
hand-over as an open question. A pass means the spec is well-formed and
linked. It does not mean the content is right, so say that too. `references/artifacts.md` explains each rule in plain
language.

If you cannot run code in this environment, say so plainly, check the spec by
hand against the rule list in `references/artifacts.md`, and tell the PM it has
not been machine-validated.

### 5. Hand over

Finish with a short summary a PM can forward:

1. What the spec covers, in two or three sentences.
2. Counts: requirements, acceptance examples, and for larger profiles the
   hypotheses, policies and metrics.
3. **Assumptions you made** that they should confirm.
4. **Open questions**, with the hypothesis or requirement each one blocks.
5. The validation result, including any remaining warnings.
6. How to use it: commit the folder to the team's repository, and engineers or
   coding agents start from `product.yaml`. Each requirement is done when its
   acceptance examples pass.

## Things to hold back from

- **No implementation choices.** Databases, frameworks and vendors are not
  requirements. If the PM names one, ask what outcome it serves and record
  that.
- **No padding.** Three sharp requirements beat ten vague ones. Do not add
  entities to make the spec look complete.
- **No silent conflict resolution.** If two commitments cannot both hold,
  show the PM both and record their choice as a decision.
- **No approving your own work.** The PM, or whoever owns the product,
  decides when the spec is approved. Leave new entities at `proposed`.
