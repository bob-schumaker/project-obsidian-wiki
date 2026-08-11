---
type: feature-spec
status: ready-for-implementation
priority: should
created: 2026-08-11
---

# Feature 05: MVP Lint and Pilot

## Objective

Validate the transaction core conservatively and use a small pilot to decide
whether deferred enrichment features justify further specifications.

## Requirements

- [MUST] LP-001: Lint remains read-only and reports stable code, severity,
  remediation, schema-version behavior, and fixture coverage for every new MVP
  finding.
- [MUST] LP-002: Lint detects an incomplete transaction recovery record and
  reports a stable blocking finding; analyze and apply refuse until idempotent
  rollback recovery completes.
- [MUST] LP-003: The pilot proves repeatable analysis, secret rejection,
  successful apply, stale-target rejection, hostile-plan rejection, and
  injected replacement failure recovery using a small, non-sensitive Markdown
  source plus an unchanged-repeat case.
- [SHOULD] LP-004: Pilot evidence identifies whether a separate specification
  is warranted for relations, profiles, richer lint, packet sizing, or
  evidence-navigation evaluation.

## Acceptance Criteria

- Given an incomplete recovery record, when lint runs, then it returns a stable
  blocking finding and remediation.
- Given each core pilot scenario, when its fixture runs, then the documented
  transaction outcome is observed.
- Given a completed pilot, when outcomes are reviewed, then deferred work is
  either declined or captured in a separately approved specification.
- Given the pilot runs, when its fixtures complete, then their commands and
  non-sensitive results are recorded with the package test evidence.

## Evidence Preconditions

Evidence collection starts only after Tasks T001–T008 in `tasks.md` are
implemented and the complete package suite passes. The pilot runs in a newly
created disposable Git repository with a small, non-sensitive Markdown fixture.
It must never use a real Obsidian vault, production repository, Git remote,
credential, private source, or network access.

The implementation under test must provide all three contract modes:

```text
obsidian-wiki ingest --analyze --plan FILE ...
obsidian-wiki ingest --apply --plan FILE
obsidian-wiki ingest --recover --rollback
```

Before each scenario, record a recursive byte snapshot of every regular file
under the generated wiki. After every expected refusal, compare it byte-for-byte with
the corresponding pre-command snapshot. After every expected successful apply,
compare the declared plan output hashes with the resulting files.

## Required Evidence Scenarios

| ID | Scenario | Required result |
| --- | --- | --- |
| F05-E01 | Repeat `--analyze` with the same non-sensitive source, inputs, and fixed effective date. | Both plans are canonical and have the same digest and declared outputs; neither run changes the wiki. |
| F05-E02 | Analyze the same admitted content at the same locator after an applied receipt exists. | The result is a zero-write no-op plan; it does not add a duplicate receipt, index entry, or log entry. |
| F05-E03 | Analyze secret-looking input and oversized/raw-like rejected input. | Each exits with the documented refusal, produces no plan, and leaves the wiki unchanged. |
| F05-E04 | Apply an approved, untampered plan. | Apply writes all and only declared bytes, records the receipt, updates the declared index/log bytes, and removes all transaction state. |
| F05-E05 | Modify one declared target after analysis, then apply the old plan. | Apply detects pre-state drift before staging, exits with refusal, and leaves every wiki file unchanged. |
| F05-E06 | Tamper with a plan's digest, encoded bytes, output path, duplicate target list, or schema version. | Each plan is rejected before staging; no target, receipt, log, or transaction artifact changes. |
| F05-E07 | Inject a failure after journal creation at each replacement boundary. | Analyze/apply refuse while the journal exists; lint emits `incomplete_ingest_transaction` as a blocking finding; rollback restores the exact pre-state and removes the journal. |
| F05-E08 | Repeat `ingest --recover --rollback` after successful recovery. | The repeat is an idempotent no-write success or the documented clean-state result; no pre-existing wiki content changes. |
| F05-E09 | Run normal ingest on the same fixture used by existing compatibility tests. | Existing normal-ingest behavior and its flags remain compatible; no analyze/apply-only parsing rule leaks into normal mode. |

Failure injection is test-only. The production command surface must not expose a
fault-injection option. The test mechanism may fail only at named journal,
staging, replacement, receipt-promotion, and cleanup boundaries, and each name
must map to one deterministic assertion in the ingest test suite.

## Evidence Record

Record the compact pilot result in
`specs/knowledge-maintenance/evidence/feature-05-pilot.md`. The record contains
only scenario identifiers, command forms, exit codes, plan/output hashes,
changed-path lists, test-suite result, and pass/fail decisions. Do not store
source text, secrets, full command transcripts, raw plans, database exports,
or transaction backups in the evidence record.

Each scenario record must state:

1. Test fixture identity and the command mode exercised.
2. Expected and observed exit code.
3. Whether the wiki snapshot was unchanged, or the exact declared paths/hashes
   that changed on a successful apply.
4. Journal/recovery state when relevant.
5. Link or reference to the focused unit test that proves the same contract.

## Completion Gate

Feature 05 is complete only when F05-E01 through F05-E09 pass, focused
init/ingest/lint suites and the full package suite pass, and the evidence record
is reviewed. A failed, skipped, or inconclusive scenario leaves Feature 05 in
progress and prevents default-guidance promotion for Feature 06.
