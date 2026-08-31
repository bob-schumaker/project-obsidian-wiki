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
- 2026-08-11 — Typed Markdown relations and manual provenance/supersession are
  prepared as Feature 07's bounded implementation specification. No confidence
  scoring, decay, retrieval stack, automation, or external runtime is approved.
- 2026-08-12 — Feature 07 implemented the bounded `derived_from` and
  `supersedes` relation language as advisory lint only. Generic wikilink
  behavior, authority boundaries, and Feature 06 quality signals remain
  unchanged.
- 2026-08-12 — Feature 08 was approved as the next slice: evidence-backed query
  packets and an offline evaluation corpus. It records page identity and
  author-declared context without generating or verifying claims; deterministic
  checks and human answer review remain separate.
- 2026-08-12 — Feature 08 implemented its opt-in, read-only query evidence
  packet and offline fixture corpus. Its non-sensitive pilot and human review
  are recorded separately; neither makes page identity a claim-verification
  mechanism.
- 2026-08-16 — Feature 09 implemented optional `tldr` and `source_kind`
  authoring guidance only. It adds no helper parsing, validation, query/lint
  behavior, or automatic TLDR index synchronization.
- 2026-08-16 — Feature 10 is approved for bounded implementation: canonical
  stale-date handling, compact query regressions, opt-in quality v2 provenance
  checks, and a read-only review plan. Its helper/test implementation is now
  present. It does not
  authorize a runtime memory system, automatic retention, semantic evaluation,
  or target-wiki migration.
- 2026-08-30 — Features 11A–11E were approved and delivered as separately
  bounded child slices with focused validation and disposable-pilot evidence.
  Feature 11F was rejected because no corpus improvement case was identified;
  Feature 11G remains deferred.

## Rejected Options

- Requiring source input again during apply — rejected because the user chose a
  plan-only apply boundary.
- Regenerating output during apply — rejected because it would change the
  reviewed authorization artifact.

## Gate History

- Discovery, plan, and tasks: completed for the Features 01–05 ingest release.
- Feature 05 pilot: passed on 2026-08-11.
- Feature 06 and children 06a–06d: completed with passed pilot evidence on
  2026-08-11.
- Feature 07: complete with passed full-suite and disposable-pilot evidence
  on 2026-08-12; relations remain optional and advisory.
- Feature 08: completed with passed full-suite, non-sensitive pilot, and
  human-review evidence on 2026-08-12.
- Feature 09: completed with passed package regression and disposable-init
  smoke checks on 2026-08-16; its remaining automation ideas are deferred.
- Feature 10: implementation approved on 2026-08-16; helper/test implementation
  and disposable pilot/promotion evidence passed on 2026-08-30.
- Feature 11A: bounded implementation, focused tests, command guidance, and
  disposable pilot evidence passed on 2026-08-30. It remains read-only and
  separate from Feature 02 admission and Feature 03 ingest planning.
- Feature 11B: bounded implementation, focused tests, command guidance, and
  disposable pilot evidence passed on 2026-08-30. It remains model-free and
  read-only.
- Feature 11C: bounded implementation, focused tests, command guidance, and
  disposable pilot evidence passed on 2026-08-30. It remains an external,
  read-only review artifact.
- Feature 11D: bounded implementation, focused tests, command guidance, and
  disposable pilot evidence passed on 2026-08-30. It remains validation-only
  with human lifecycle gates.
- Feature 11E: bounded template, guidance, focused tests, and disposable pilot
  evidence passed on 2026-08-30. It remains optional, static, and human-authored.
- Feature 11F: rejected on 2026-08-30 because no corpus improvement case was
  identified; no child specification or implementation is authorized.
