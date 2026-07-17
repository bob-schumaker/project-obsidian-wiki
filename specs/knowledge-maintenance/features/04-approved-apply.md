---
type: feature-spec
status: draft
priority: must
---

# Feature 04: Approved Apply

## Objective

Apply only a user-reviewed analysis result, rejecting drift before generated
wiki state is changed.

## Requirements

- [MUST] AA-001: Apply is explicitly user-invoked as `ingest --apply --plan
  FILE` and preserves compatibility with the existing ingest command surface.
- [MUST] AA-002: Apply validates the canonical plan digest against current
  source content, plan/schema version, affected-page state, declared write-set
  hashes, and the 15-page cap.
- [MUST] AA-003: Stale input or state fails safely with a remediation to
  re-analyze; apply never silently reinterprets a reviewed plan.
- [MUST] AA-004: Apply stages and validates the full declared write set before
  replacement. On an interrupted replacement, it leaves a durable detectable
  recovery record, refuses ordinary ingest until recovery completes, and offers
  an idempotent recovery command.
- [MUST] AA-005: Apply respects the 15-page cap. Review-queue ownership is
  outside the MVP.

## Acceptance Criteria

- Given a reviewed, current plan, when apply succeeds, then every changed page
  is reflected in the index and log according to existing mutation rules.
- Given a changed source or target page, when apply runs, then it makes no
  write and directs the user to re-analyze.
- Given a write-set validation failure, when apply exits, then the generated
  vault has no partial page, index, or log changes.
- Given an injected replacement failure, when apply exits, then a recovery
  record is detectable and the next ordinary ingest refuses to proceed.

## Open Questions

- NEEDS CLARIFICATION: What recovery-record location and command syntax best
  preserve repo-local boundaries without creating an owned raw-source area?
