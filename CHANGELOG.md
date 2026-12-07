# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/). Until 1.0, minor versions may
change the specification incompatibly.

## [0.1.0] — Unreleased

### Added
- Framework specification: architecture, principles, terminology, lifecycle and validation rules.
- JSON Schemas (2020-12) for the manifest and every artifact type, with an 18-type entity ontology.
- Templates for the `minimal`, `standard` and `advanced` profiles.
- Examples: password reset (minimal), shopping cart and document upload (standard), delegated agent purchasing (advanced).
- Reference validators for VAL-001 … VAL-013, with text and JSON output.
- Traceability matrix generation and impact analysis (`validators/impact.py`).
- `prd-as-code` skill for product managers (`skills/prd-as-code`), installable as a Claude Code plugin or as a zip built by `tools/build_skill.py` and attached to each release.
- GitHub Actions workflow validating templates and examples on every pull request.
