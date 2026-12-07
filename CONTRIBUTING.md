# Contributing

Thank you for your interest. PRD as Code is an early-stage open specification.
Its value depends on people trying it on real products and reporting what
breaks.

## Ways to contribute

- **Report friction.** Open an issue describing where the framework made a
  real spec harder to write, or failed to catch something it should have. Real
  cases matter more than hypothetical ones. Anonymize them.
- **Propose specification changes.** Open an issue first for anything that
  changes an entity, a field, a profile or a validation rule. Explain the
  problem before the solution.
- **Add examples.** New domains are welcome, for example healthcare scheduling,
  B2B onboarding or a marketplace dispute flow. Examples must be synthetic and
  must pass `--strict`.
- **Improve validators.** Bug fixes, clearer messages and performance work.
  Alternative implementations in other languages are encouraged. Conformance
  means producing the same results on `templates/` and `examples/`.

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python validators/validate.py examples --strict
python validators/validate.py templates --strict --allow-placeholders
pytest -q
python tools/build_skill.py      # after changing templates, schemas, validators or bundled examples
```

## Pull request checklist

- [ ] Templates and examples pass `validators/validate.py --strict`.
- [ ] `pytest` passes. New rules or behaviors have a test that shows them firing.
- [ ] `specification/` is updated for any normative change, and `CHANGELOG.md`
      has an entry.
- [ ] No proprietary, confidential or personal information. Examples are
      synthetic.

## Design guidelines

- **Small core, explicit extension.** Prefer `x-` extension fields and optional
  artifacts over new required fields.
- **Each format for its job.** Do not add a second way to express something the
  framework already expresses.
- **Honest validation.** A rule should be precise enough to implement
  deterministically. Anything heuristic belongs in an advisory tool, not a
  blocking rule, and the documentation should say what is *not* checked.

## Code of conduct

Be respectful and assume good faith. Critique ideas, not people.
