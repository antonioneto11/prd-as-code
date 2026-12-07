# Self-service password reset

## Problem

Users who forget their password can only regain access by contacting support.
Password issues are a large share of support contacts and the wait locks people
out of the product for hours.

## Outcome

A user who remembers the email address on their account can set a new password
in under two minutes, without human help, and without making account takeover
easier.

## Scope

- **In:** requesting a reset link by email, setting a new password, invalidating
  existing sessions, rate limiting.
- **Out:** account recovery when the user has lost access to their email
  (handled by support), multi-factor reset flows.

## Key decisions

- The request screen responds identically whether or not the email exists
  (REQ-002), to avoid revealing which addresses have accounts.
- Links are single-use and expire after 30 minutes (REQ-003).
- A successful reset signs the user out everywhere (REQ-005).

Requirements: [requirements.yaml](requirements.yaml) · Acceptance:
[features/password_reset.feature](features/password_reset.feature)
