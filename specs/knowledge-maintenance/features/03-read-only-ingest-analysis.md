---
type: feature-spec
status: draft
priority: must
---

# Feature 03: Read-Only Ingest Analysis

## Objective

Give users an inspectable plan before any generated wiki state changes.

## Requirements

- [MUST] IA-001: `ingest --analyze --plan FILE` writes a canonical,
  stable-order JSON plan only to the explicitly named external plan file. It
  writes no wiki page, receipt, index, log, or timestamp.
- [MUST] IA-002: The plan includes format version, admitted-content hash, safe
  locator, receipt/no-op status, target-state hashes, exact declared write-set
  bytes or hashes, blocking findings, and the same 15-page cap calculation
  used by apply. Optional source-card prose is opaque payload.
- [MUST] IA-003: A plan that exceeds the cap reports a blocking finding rather
  than producing an applyable plan.
- [MUST] IA-004: The plan digest binds its format version, admitted source,
  relevant target-page state, and declared write set. Profiles and semantic
  interpretation are outside the MVP identity.

## Acceptance Criteria

- Given valid curated input and a named plan file outside the wiki, when
  analysis runs, then canonical plan bytes are produced and a byte-for-byte
  vault comparison reports no changes.
- Given more than 15 proposed pages, when analysis runs, then the plan reports
  a blocking cap finding.
- Given the same admitted input and unchanged wiki state, when analysis runs
  twice, then the machine-readable plans are identical.

## Open Questions

- NEEDS CLARIFICATION: What expiry or drift rule determines that an otherwise
  hash-valid plan is too old to apply?
