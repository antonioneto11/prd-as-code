# Document Upload

> Standard PRD. This narrative explains intent and rationale. Every claim that
> must be checked lives in a structured file and is referenced here by ID.

## 1. Product intent

**Problem.** Applicants (PER-001) are asked to upload identity and supporting
documents to move their case forward, mostly from phones. Large uploads over
cellular fail about a third of the time and restart from zero, and applicants
only learn a file is the wrong format after waiting for it to transfer
(PROB-001). Behind the scenes, files reach case reviewers (PER-002) without any
malware check and are never deleted, which a recent incident made concrete
(PROB-002, EVD-004).

**Objectives.** Applicants should finish uploading on the first attempt
(OBJ-001). Nobody should open a document that has not been verified safe, and
every document should be gone when it is no longer needed (OBJ-002). The two pull
against each other: scanning adds a wait, and retention removes documents users
may want to see again. This spec is about holding both at once.

**Users.** Applicants upload; reviewers open what applicants upload; workspace
administrators (PER-003) set retention and place legal holds, and must be able to
show their data-protection officer that deletion happens.

## 2. Discovery

Beliefs not yet proven are in [hypotheses.yaml](hypotheses.yaml):

- Resumable uploads are the biggest lever on mobile completion (HYP-001, backed by
  funnel data in EVD-001).
- Checking type and size before transfer removes most rejections and the support
  contacts they cause (HYP-002; EVD-002, EVD-003).
- A visible scanning state is acceptable *if* it is short (HYP-003). This is the
  riskiest belief: if it is wrong, OBJ-002 costs us OBJ-001. MET-004 is the
  guardrail that tells us.

## 3. Definition

**In scope:** choosing and uploading files (UC-001), resuming (UC-002),
reviewer access to scanned documents (UC-003), deletion by the owner and by the
retention job, and legal holds (UC-004). Use cases are in
[use_cases.yaml](use_cases.yaml); requirements in
[requirements.yaml](requirements.yaml).

**Out of scope:** extracting data from documents (OCR, identity verification),
document editing or annotation, uploads by reviewers, and file types other than
PDF, JPEG, PNG and HEIC. Office documents and archives are deliberately excluded
because they are the most common malware carriers and applicants rarely need them.

**Lifecycle.** Every document moves `uploaded → scanning → available |
quarantined | rejected` (REQ-003). A file whose content does not match its
declared type is rejected straight from `uploaded`. A file that *cannot* be
scanned is rejected, not released: absence of a detection is not proof of safety.
During a scanner outage documents wait in `scanning` rather than failing open.

## 4. Constraints

Rules and policies are in [policies.yaml](policies.yaml).

- RULE-002 (unverified files never reach a person) is enforced by POL-001, a hard
  deny on reading content for any status other than `available`.
- Deletion shows how the framework resolves policy conflicts: POL-002 *allows* an
  owner to delete their document; POL-003 *denies* deletion under legal hold.
  Both govern `document.delete`, so they would conflict; POL-003's higher
  `precedence` (100 vs 10) makes the specific deny win, as RULE-003 requires.
- Non-functional requirements: security (REQ-007), privacy (REQ-008 —
  filenames are personal data and stay out of logs and events), accessibility
  (REQ-009) and performance (REQ-010, which sets the 60-second verdict budget
  HYP-003 depends on).

## 5. Behavior

Acceptance scenarios are in [features/](features/):
[upload.feature](features/upload.feature) covers type and size checks (as a
Scenario Outline per file type) and resumable transfer;
[processing.feature](features/processing.feature) covers scanning outcomes,
reviewer access and status announcements;
[retention.feature](features/retention.feature) covers deletion and legal hold.
Each scenario carries its own `@SC-…` ID and the `@REQ-…` it verifies.

## 6. Interfaces

Data contracts are in [schemas/](schemas/):

- CTR-001 — the request that opens a resumable upload session. It carries a
  checksum so a resumed file can be matched to its session, and has no field for
  the original filename.
- CTR-002 — the document record, which encodes the lifecycle and requires a
  reason exactly when a document is quarantined or rejected.
- CTR-003 — the `document.status_changed` event. Its schema permits only the five
  legal transitions, so an illegal one (for example `available → scanning`) fails
  validation.

Each schema has valid `examples` and `x-prd.invalid_examples` that CI checks.

## 7. Validation

Metrics are in [metrics.yaml](metrics.yaml). OBJ-001 is judged by first-session
completion (MET-001). OBJ-002 is judged by content served without a clean verdict
(MET-002, which must stay at zero) and on-schedule deletion (MET-003). MET-004
guards the scanning wait; MET-005 diagnoses HYP-002.

Launch plan: ship type/size checks and scanning to all workspaces; roll out
resumable uploads as a 50/50 split to test HYP-001 against its criteria.

## 8. Evolution

Material changes are recorded in the product changelog. Likely next steps, each
of which would need its own requirements: additional file types on request from
customers, reviewer-side upload, and moving to the advanced profile to model the
document lifecycle as a state machine and record decisions.

## Open questions

- Should quarantined files be kept for security analysis, and for how long? —
  security lead, before approval
- Is 180 days the right default retention, or should it differ by document slot? —
  workspace administrator advisory group, before approval
- Can HEIC be converted to JPEG on upload so reviewers on older browsers can
  preview it? — documents engineering lead, during build
