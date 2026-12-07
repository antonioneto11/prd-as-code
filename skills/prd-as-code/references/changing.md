# Changing an existing spec

Use this when a spec already exists and the PM wants to add, change or remove
something.

## 1. Understand the current state

Read `product.yaml`, then the files it lists. Run the checker first so you know
whether the spec was already passing:

```bash
python scripts/validators/validate.py <spec-folder>
```

If it was failing before your change, tell the PM and fix those findings
separately from the change they asked for.

## 2. Find what the change touches

Identify the IDs involved and list what depends on them:

```bash
python scripts/validators/impact.py <spec-folder> REQ-004
python scripts/validators/impact.py <spec-folder> REQ-004 --transitive   # follow the chain
python scripts/validators/impact.py <spec-folder> SC-009 --upstream      # what this depends on
```

Tell the PM what you found in plain language before editing: "Changing the
expiry from 30 to 60 minutes affects one requirement, two acceptance examples
and the data contract for reset links."

## 3. Make the change

- **Adding:** take the next free number for the prefix. Link the new entity
  upward to a goal, and add acceptance examples for new behavior.
- **Editing a detail** (a threshold, a wording fix): edit in place, and update
  every acceptance example, contract and policy that repeats the old value.
- **Changing a commitment substantially:** add a new entity with a new ID,
  set the old one to `status: superseded`, and move the links. This keeps
  history readable.
- **Removing:** set `status: deprecated`. Do not delete, and never reuse the
  ID. Remove or retire the acceptance examples that only served it.
- **A bet was tested:** add the evidence, update the hypothesis status, and
  if a requirement depended on a refuted hypothesis, raise that with the PM.
- **Two commitments now conflict:** do not pick a winner yourself. Show both,
  ask, and record the answer as a decision (`decisions.yaml`, with both IDs in
  `resolves`) or as policy `precedence`. At the minimal and standard profiles,
  where there is no decisions file, change one of the two commitments instead
  and note the choice in `prd.md`.

Bump `product.version` in `product.yaml`: the minor number for additions, the
major number when a commitment is removed or changed.

## 4. Validate

For the advanced profile, regenerate the traceability file, then validate:

```bash
python scripts/validators/validate_traceability.py --write <spec-folder>
python scripts/validators/validate.py <spec-folder>
```

## 5. Summarize the change

Give the PM a summary they can paste into a pull request or a message to
engineering:

- what changed and why
- IDs added, changed, superseded or deprecated
- what else was updated as a consequence
- anything that now needs a human decision
- the validation result
