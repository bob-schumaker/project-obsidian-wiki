---
type: feature-spec
status: complete
priority: must
---

# Feature 04: Approved Apply

## Objective

Apply only a user-reviewed analysis result, rejecting drift before generated
wiki state is changed.

## Requirements

- [MUST] AA-001: Apply is explicitly user-invoked as `ingest --apply --plan
  FILE` and preserves compatibility with the existing ingest command surface.
- [MUST] AA-002: Apply validates the canonical plan digest, plan/schema
  version, each declared target pre-state, exact output bytes/digests, and the
  15-page cap. It does not reread source content; source changes after analysis
  do not invalidate an approved exact-output plan. The plan is untrusted input:
  malformed or unknown schema versions, oversized plans, duplicate/colliding
  paths, absolute/traversal/symlink escapes, and paths outside the repo-local
  wiki are rejected before staging.
- [MUST] AA-003: Stale input or state fails safely with a remediation to
  re-analyze; apply writes only the reviewed plan bytes and never rereads the
  source or regenerates content.
- [MUST] AA-004: Apply stages and validates the full declared write set before
  replacement. It stores staged bytes, backups, and a journal under
  `synthesis/.ingest-transaction/`; creates the journal before the first
  replacement; and records replacement progress. An interruption enters
  `recovery-required`, refuses analyze/apply, and is repaired only through
  idempotent `ingest --recover --rollback`, which restores every recorded
  pre-state and removes the journal after verification.
- [MUST] AA-005: Apply respects the 15-page cap. Review-queue ownership is
  outside the MVP.

## Acceptance Criteria

- Given a reviewed, current plan, when apply succeeds, then every changed page
  is reflected in the index and log according to existing mutation rules.
- Given a changed target page, when apply runs, then it makes no write and
  directs the user to re-analyze.
- Given a write-set validation failure, when apply exits, then the generated
  vault has no partial page, index, or log changes.
- Given an injected replacement failure, when apply exits, then a recovery
  record is detectable and the next analyze or apply refuses to proceed.
- Given a tampered, malformed, path-escaping, or duplicate-target plan, when
  apply runs, then it performs no staging or generated-wiki write.
- Given each replacement boundary fails, when `ingest --recover --rollback`
  runs twice, then the pre-state is restored and the journal is absent.
