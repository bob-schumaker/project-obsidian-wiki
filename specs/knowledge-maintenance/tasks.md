---
type: implementation-tasks
status: complete
created: 2026-07-17
---

# Knowledge-Maintenance Tasks

Implementation was authorized by the user on 2026-07-17.

These tasks implement the Features 01–05 plan-before-apply slice described in
[plan.md](plan.md). Later approved or proposed feature specifications maintain
their own implementation plans and task boundaries; they are not implicitly
included here.

- [x] T001 Add failing init and compatibility tests for an inert, index-linked
  `purpose.md` and legacy no-rewrite behavior.
  - Spec: FC-001, FC-003, FC-004.
  - Files: `tests/test_obsidian_wiki_init.py`, templates, helper init paths.
  - Depends on: none.
  - Evidence: focused init tests pass.

- [x] T002 Implement `purpose.md` template/init support and stable legacy
  remediation without changing read-only commands.
  - Spec: FC-001–004.
  - Files: helper, `assets/templates/obsidian-wiki/`, init tests.
  - Depends on: T001.
  - Evidence: new and legacy fixture assertions pass.

- [x] T003 Add failing ingest tests for canonical external plan creation,
  source admission, safe locator/receipt identity, no-op plans, secret
  rejection, plan digest recomputation, external-plan path safety, and
  byte-for-byte no wiki mutation during analysis.
  - Spec: SR-001–006, IA-001–005.
  - Files: `tests/test_obsidian_wiki_ingest.py`.
  - Depends on: T002.
  - Evidence: tests describe exact plan JSON and unchanged wiki snapshots.

- [x] T004 Implement mode-aware ingest parsing plus canonical plan, receipt,
  and deterministic render helpers.
  - Spec: SR-001–006, IA-001–005.
  - Files: `scripts/obsidian_wiki.py`, ingest tests.
  - Depends on: T003.
  - Evidence: analyze tests pass; existing normal ingest tests remain green.

- [x] T005 Add failing tests for apply preflight: plan digest/version, encoded
  bytes, absent/present target drift, duplicate targets, cap, and absolute,
  traversal, or symlink path attacks.
  - Spec: AA-001–003.
  - Files: `tests/test_obsidian_wiki_ingest.py`.
  - Depends on: T004.
  - Evidence: every invalid plan leaves the wiki unchanged.

- [x] T006 Implement `--apply --plan FILE` preflight and exact-byte staging
  without source rereading or content regeneration.
  - Spec: AA-001–003, AA-005.
  - Files: helper, ingest tests.
  - Depends on: T005.
  - Evidence: approved plan succeeds; target drift and hostile plans refuse.

- [x] T007 Add fault-injection and repeat-recovery tests for each replacement
  boundary, plus lint assertions for an incomplete transaction journal.
  - Spec: AA-004, LP-001–003.
  - Files: ingest and lint tests.
  - Depends on: T006.
  - Evidence: recovery tests prove exact rollback and post-recovery cleanup.

- [x] T008 Implement journaled staging and `ingest --recover --rollback`, then
  add lint’s stable blocking finding and analyze/apply refusal behavior.
  - Spec: AA-004, LP-001–003.
  - Files: helper, ingest tests, lint tests.
  - Depends on: T007.
  - Evidence: full suite passes with recovery fixtures.

- [x] T009 Update command-surface documentation, alias-skill guidance, package
  tests, and final validation evidence for the additive command modes.
  - Spec: FC-003, IA-001, AA-001, LP-003.
  - Files: `references/command-surface.md`, relevant alias `SKILL.md` files,
  `tests/test_obsidian_wiki_package.py`, and
  `specs/knowledge-maintenance/evidence/feature-05-pilot.md`.
  - Depends on: T008.
  - Evidence: package tests, helper help, dry-run init, and full suite pass.

## Checkpoints

- After T004: analysis produces a deterministic external plan and never mutates
  a wiki.
- After T006: a reviewed plan applies exactly or refuses before mutation.
- After T008: interrupted replacement is detectable and rollback is repeatable.

## Validation

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests`
- `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help`
- `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run`

## Follow-up Tasks

- [x] **KM-013 — Reduce unsupported-file warning noise in source discovery.**
  This task is defined in [plan.md](plan.md). Use the Oracle vault pilot as
  the baseline, add `.graphify-snapshots/` to the existing ignored-directory
  policy, preserve per-path unsupported findings and the fixed supported-text
  list, add fixture coverage, and rerun the Oracle vault pilot. Warning
  aggregation is explicitly deferred as a separate contract decision. The
  Oracle rerun found no live snapshot directory, so the fixture is the direct
  exclusion proof and the pilot confirms no mutation and deterministic output.
