---
type: decision-log
status: active
created: 2026-07-17
---

# Knowledge-Maintenance Decision Log

## Decisions

- 2026-07-17 — Technical planning approved by the user.
- 2026-07-17 — Apply validates only the canonical plan and bounded target
  pre-states; it does not reread source content. Source changes after analysis
  do not invalidate an approved exact-output plan — user selected option 1.
- 2026-07-17 — Recovery is rollback-only through `ingest --recover --rollback`.
- 2026-07-17 — Plan digests exclude their own `plan_digest` field; external
  plan leaves are new files under existing non-symlinked directories; locators
  are explicitly normalized/redacted — independent pre-commit review finding.

## Rejected Options

- Requiring source input again during apply — rejected because the user chose a
  plan-only apply boundary.
- Regenerating output during apply — rejected because it would change the
  reviewed authorization artifact.

## Gate History

- Discovery: completed from current helper, tests, package references, and a
  current CodeGraph index.
- Spec: approved for technical planning on 2026-07-17.
- Plan and tasks: approved for implementation on 2026-07-17.
- Validation: foundation-slice tests are in progress; full validation is pending.
