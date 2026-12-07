# Lifecycle

How a PRD as Code specification moves from an idea to a maintained product, and
who does what.

## 1. Stages

| Stage | `product.status` | What happens | Artifacts that change |
| --- | --- | --- | --- |
| Frame | `idea` | Write the problem, objective and personas. Choose a profile. | `product.yaml`, `prd.md` |
| Discover | `discovery` | Record what you believe and what you have observed. Plan experiments. | `hypotheses.yaml`, `experiments.yaml` |
| Define | `proposed` | Write use cases, requirements, rules and policies. Draft scenarios and contracts. | `use_cases.yaml`, `requirements.yaml`, `policies.yaml`, `features/`, `schemas/` |
| Approve | `approved` | Validation passes; a human approves the pull request. | — |
| Build | `in_development` | Engineers and agents implement against scenarios and contracts. Requirement statuses move to `in_progress` and `implemented`. | statuses, `traceability.yaml` |
| Validate | `released` | Scenarios run in CI; evaluations and metrics are monitored; experiments conclude. | `experiments.yaml` results, hypothesis statuses, `decisions.yaml` |
| Evolve | `released` | Changes arrive as pull requests against the spec, then the code. | any |
| Retire | `sunset` | Entities are deprecated, never deleted, so history stays traceable. | statuses |

## 2. Entity status

Requirements, use cases, rules, policies, metrics and contracts share one
lifecycle:

```
draft → proposed → approved → in_progress → implemented → validated
                         └──────────────→ deprecated | superseded | rejected
```

- `draft` entities are work in progress. A missing scenario is a warning, not
  an error.
- Inactive entities (`deprecated`, `superseded`, `rejected`) are excluded from
  coverage checks. An active entity that references an inactive one gets a
  warning.

Hypotheses have their own lifecycle: `untested → testing → validated |
invalidated | inconclusive`. Marking a hypothesis `validated` or `invalidated`
requires evidence or a completed experiment (VAL-005).

## 3. Change management

1. **Spec first.** A behavior change starts as a pull request to the spec, not
   to the code.
2. **Impact analysis.** Run `validators/impact.py <product> <changed IDs>` and
   include the output in the pull request description.
3. **Validate.** CI runs `validators/validate.py`. Errors block the merge.
4. **Approve.** A human owner approves. Agents may author spec changes but must
   not approve them.
5. **Implement.** Code changes reference the IDs they implement, for example in
   commit messages or test names.
6. **Record decisions.** Any change that resolves a conflict, reverses an
   earlier choice or accepts a risk gets a `DEC` entry.

## 4. Versioning

- `spec_version` follows the framework's semantic version. Validators warn when
  the major or minor version differs from their own.
- `product.version` is the version of the *specification* of the product. Bump
  the minor version for added entities and the major version for removed or
  changed commitments.
- IDs are permanent. To change a commitment substantially, supersede the entity
  with a new ID rather than editing it in place.

## 5. Roles

| Role | Typical responsibilities |
| --- | --- |
| Product manager | Owns intent, discovery and requirements. Approves spec changes. |
| Engineer | Owns contracts, state machines and non-functional fit criteria. Reviews feasibility. |
| Designer / researcher | Contributes evidence, personas and use cases. |
| AI agent | Drafts artifacts, implements against scenarios, runs validation and impact analysis, proposes changes. Never approves its own changes. |
