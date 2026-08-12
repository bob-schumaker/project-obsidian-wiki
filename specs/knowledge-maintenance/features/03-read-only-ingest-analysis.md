---
type: feature-spec
status: complete
priority: must
---

# Feature 03: Read-Only Ingest Analysis

## Objective

Give users an inspectable plan before any generated wiki state changes.

## Requirements

- [MUST] IA-001: `ingest --analyze --plan FILE` writes a canonical,
  stable-order JSON plan only to the explicitly named external plan file. It
  writes no wiki page, receipt, index, log, or timestamp, and refuses to
  overwrite an existing plan file.
- [MUST] IA-002: The plan includes format version, admitted-content hash, safe
  locator, receipt/no-op status, and the exact declared output bytes plus a
  digest for every bounded target path. Each target has an expected pre-state:
  its digest or an explicit absent sentinel. It also includes blocking findings
  and the same 15-page cap calculation used by apply.
- [MUST] IA-003: A plan that exceeds the cap reports a blocking finding rather
  than producing an applyable plan.
- [MUST] IA-004: The plan digest binds its format version, admitted source,
  declared target pre-states, and exact write set. Hash/schema/version drift is
  the complete validity rule; no time expiry applies. Profiles and semantic
  interpretation are outside the MVP identity.
- [MUST] IA-005: Analysis refuses while an incomplete transaction journal
  exists; its only wiki-related output is the named external plan file.

## Acceptance Criteria

- Given valid curated input and a named plan file outside the wiki, when
  analysis runs, then canonical plan bytes are produced and a byte-for-byte
  vault comparison reports no changes.
- Given more than 15 proposed pages, when analysis runs, then the plan reports
  a blocking cap finding.
- Given the same admitted input and unchanged wiki state, when analysis runs
  twice, then the machine-readable plans are identical.
- Given an existing plan file or an incomplete recovery journal, when analysis
  runs, then it makes no change and returns a stable remediation.
