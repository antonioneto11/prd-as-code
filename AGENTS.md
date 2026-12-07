# Instructions for AI agents

This file tells AI agents how to work with PRD as Code specifications, both in
this repository and in any product repository that uses the framework. Humans
are welcome to read it too.

## Orientation

1. Find `product.yaml`. It is the entry point. Read `profile`, `intent` and
   `artifacts` to learn which files exist and where they are.
2. Read `prd.md` for rationale. Treat it as context, not as specification. If
   prose and a structured artifact disagree, the structured artifact wins.
   Report the discrepancy.
3. Entity IDs (`REQ-001`, `POL-004`, …) are the vocabulary. Cite them in plans,
   commits, test names and pull request descriptions.

## Implementing from a spec

- Implement against **scenarios** (`features/`) and **contracts** (`schemas/`,
  `openapi.yaml`). A requirement is done when its scenarios pass and its
  contracts hold.
- Respect **policies** and **rules** as hard constraints. Where a policy has a
  `condition.expression`, implement that logic exactly. Do not reinterpret it.
- For requirements with `behavioral: false`, look for the **evaluation**
  (`EVAL-…`) that verifies them and its thresholds.
- Do not implement entities whose status is `draft`, `deprecated`,
  `superseded` or `rejected`, or whose priority is `wont`.
- Never treat a **hypothesis** as a requirement. If code depends on an untested
  hypothesis, say so.

## Changing a spec

1. Before editing, run impact analysis on what you will change:
   `python validators/impact.py <product-dir> <IDs>`.
2. Never reuse or renumber IDs. New entities take the next free number for
   their prefix. To change a commitment substantially, add a new entity and
   mark the old one `superseded`.
3. Keep links explicit. Every new functional requirement needs a scenario
   tagged `@SC-NNN @REQ-NNN`. Every scenario needs exactly one `@SC` ID.
4. Separate what you know from what you assume. New beliefs go in
   `hypotheses.yaml` with validation and falsification criteria. Do not raise a
   hypothesis to `validated` without citing evidence.
5. If two commitments cannot both hold, declare it with `conflicts_with`. Do not
   resolve the conflict silently. A human records the resolution as a decision.
6. At the advanced profile, regenerate the matrix:
   `python validators/validate_traceability.py --write <product-dir>`.
7. Validate: `python validators/validate.py <product-dir> --format json`. Fix
   every error. Report remaining warnings.
8. Open a pull request with the impact analysis and validation output. **Do not
   approve or merge spec changes yourself.** Human approval is part of the
   framework.

## Working on this repository

- Framework schemas: `schemas/`. Validators: `validators/`. Normative text:
  `specification/`.
- Changing a schema or validator means updating `specification/validation.md`,
  adding or adjusting tests in `tests/`, and checking that every template and
  example still passes:

  ```bash
  python validators/validate.py examples --strict
python validators/validate.py templates --strict --allow-placeholders && pytest -q
  ```
- `skills/prd-as-code/assets` and `skills/prd-as-code/scripts` are generated copies.
  Never edit them directly. Change the source, then run
  `python tools/build_skill.py`.
- Examples must be synthetic and generic. Never add real companies, people,
  brands or proprietary product details.
