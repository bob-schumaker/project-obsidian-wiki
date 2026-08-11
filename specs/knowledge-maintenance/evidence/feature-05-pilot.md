---
type: pilot-evidence-record
status: passed
created: 2026-08-11
spec: specs/knowledge-maintenance/features/05-mvp-lint-and-pilot.md
---

# Feature 05 Pilot Evidence

## Recording Rules

Complete this record only after the Feature 05 implementation is available.
Use a disposable repository and synthetic non-sensitive Markdown input. Record
hashes and concise outcomes, not source text, secrets, raw plan contents, full
transcripts, or transaction backups.

## Environment

- Helper version: 0.1.0-foundation
- Package commit: 4bb463a
- Platform and Python version: Darwin 25.5.0 arm64; Python 3.14.6
- Fixture identifier: synthetic-inline-source-2026-08-11
- Evidence date: 2026-08-11

## Scenario Results

| Scenario | Unit-test reference | Command form | Exit code | Snapshot/result hash evidence | Outcome |
| --- | --- | --- | --- | --- | --- |
| F05-E01 repeat analysis | test_analyze_writes_canonical_external_plan_without_wiki_mutation | ingest --analyze --plan FILE | 0 | Canonical repeated-plan bytes asserted | passed |
| F05-E02 unchanged no-op | test_analyze_matching_receipt_is_zero_write_no_op | ingest --analyze --plan FILE | 0 | Empty outputs and unchanged wiki asserted | passed |
| F05-E03 rejected unsafe input | test_analyze_rejects_unavailable_or_secret_sources_without_plan_or_wiki_write | ingest --analyze --plan FILE | 2 | No plan and unchanged wiki asserted | passed |
| F05-E04 approved apply | test_apply_writes_exact_reviewed_plan_bytes | ingest --apply --plan FILE | 0 | Declared output bytes equal resulting files; synthetic pilot passed | passed |
| F05-E05 target drift refusal | test_apply_rejects_target_drift_without_writing | ingest --apply --plan FILE | 2 | Pre/post snapshots equal | passed |
| F05-E06 hostile-plan refusal | test_apply_rejects_tampered_plan_without_writing; test_apply_rejects_rehashed_duplicate_and_bad_content_outputs | ingest --apply --plan FILE | 2 | Pre/post snapshots equal | passed |
| F05-E07 injected-failure rollback | test_apply_failure_injection_recovers_every_boundary | test-only failure injection plus recovery | 2 then 0 | Every boundary restores original byte snapshot | passed |
| F05-E08 repeated recovery | test_recover_rolls_back_journaled_pre_state_idempotently | ingest --recover --rollback | 0 | Second recovery is a no-write clean-state success | passed |
| F05-E09 normal-ingest compatibility | test_ingest_accepts_curated_text_source and existing ingest suite | normal ingest | 0 | Focused suite passed after mode parser change | passed |

## Suite Results

- Focused init suite: 26 tests passed.
- Focused ingest suite: 54 tests passed.
- Focused lint suite: 57 tests passed.
- Focused install suite: 10 tests passed.
- Focused query suite: 16 tests passed.
- Package suite: 33 tests passed.
- Direct-skill cleanup suite: 2 tests passed.
- Plugin-packager suite: 16 tests passed.
- Full package suite: all eight focused modules passed individually; aggregate
  discovery exceeded the terminal's 30-second execution window.

## Review Decision

- Reviewer: Codex implementation completion audit
- Decision: passed
- Feature 05 complete: yes
- Feature 06 default-guidance promotion: eligible for its separate approval
- Notes: The synthetic disposable pilot at /private/tmp/feature05-pilot.fT8Q1a
  exercised analyze, apply, receipt-matched no-op analysis, and lint with no
  external service or Git remote. Remaining hostile-plan and interruption
  scenarios were verified by isolated unit fixtures.
