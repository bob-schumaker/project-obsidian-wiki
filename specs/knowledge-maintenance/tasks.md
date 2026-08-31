---
type: implementation-tasks
status: active
created: 2026-07-17
---

# Knowledge-Maintenance Tasks

Implementation was authorized by the user on 2026-07-17.

T001–T009 implement the Features 01–05 plan-before-apply slice described in
[plan.md](plan.md). Later approved features are included only in explicitly
scoped sections below; proposed features remain outside this task register
until separately authorized.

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

## Feature 10 Tasks — Agentmemory-Compatible Quality Enhancements

These tasks implement the bounded Feature 10 specification in
`features/10-agentmemory-compatible-quality-enhancements.md`. The helper and
unit-test implementation is present; these tasks close the remaining pilot,
compatibility, and promotion-evidence gates. They do not authorize migration
of an existing target wiki or any Feature 11 work.

- [x] **F10-T001 — Confirm Feature 10 implementation closure.**
  Review the implemented freshness, query-evaluation, quality-contract v2,
  relation-processing, and review-plan behavior against AM-001–AM-009 and
  the Feature 10 acceptance criteria.
  - Spec: AM-001–AM-009.
  - Files: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`,
    `skills/project-obsidian-wiki/tests/`, Feature 10 specification.
  - Depends on: existing Feature 10 implementation.
  - Evidence: [feature-10-pilot.md](evidence/feature-10-pilot.md) records the
    requirement review; the full package suite passes with no remaining gap.

- [x] **F10-T002 — Run the disposable Feature 10 pilot.**
  Create a uniquely named temporary Git repository, initialize its wiki with
  the package helper, seed only non-sensitive fixture pages covering canonical
  freshness, legacy fallback, v1/v2 quality contracts, typed relations, and
  review-plan findings, then run plain `lint` and `lint --review-plan`.
  Confirm both commands are read-only and the review plan is deterministic.
  - Spec: Feature 10 validation checklist items 1–5.
  - Files: disposable fixture repository only; no existing target wiki.
  - Depends on: F10-T001.
  - Evidence: [feature-10-pilot.md](evidence/feature-10-pilot.md) records
    commands, exit statuses, deterministic outputs, and unchanged file hashes.

- [x] **F10-T003 — Verify command and compatibility contracts.**
  Run the package test suite, helper `--help`, `init --dry-run`, plain `lint`,
  and `lint --review-plan`; inspect JSON and text output to verify that plain
  lint remains compatible and review-plan adds only the documented data.
  - Spec: AM-007–AM-009 and Feature 10 validation checklist item 6.
  - Files: package tests, command-surface guidance, disposable pilot output.
  - Depends on: F10-T002.
  - Evidence: [feature-10-pilot.md](evidence/feature-10-pilot.md) records the
    181-test result, help/dry-run checks, and compatibility output checks.

- [x] **F10-T004 — Record Feature 10 promotion evidence.**
  Write `evidence/feature-10-pilot.md` with the fixture scope, exact
  validation commands, results, determinism and no-mutation proof, known
  limitations, and an explicit promote / hold recommendation. Update the
  Feature 10 status in the index and decision record only if the evidence
  satisfies the approval gate.
  - Spec: Feature 10 approval gate and acceptance criteria.
  - Files: `specs/knowledge-maintenance/evidence/feature-10-pilot.md`,
    `specs/knowledge-maintenance/index.md`,
    `specs/knowledge-maintenance/decision-log.md`.
  - Depends on: F10-T003.
  - Evidence: [feature-10-pilot.md](evidence/feature-10-pilot.md), with
    synchronized Feature 10 status in the specification portfolio.

## Feature 11A Tasks — Deterministic Source-Discovery Plan

These tasks implement the separately approved and implementation-ready
specification in
`features/11a-deterministic-source-discovery-plan.md`. They are limited to
read-only candidate discovery, its documented plan contract, tests, command
guidance, and disposable-pilot evidence. They do not authorize source
admission, ingest, wiki mutation, active-vault access, network access, or any
Feature 11B–11G work.

- [x] **F11A-T001 — Add source-discovery contract fixtures and tests.**
  Add offline tests for candidate and non-candidate signals, normalized paths,
  unique sorted signals, empty results, unsupported/binary/invalid-UTF-8/
  symlink/special files, limits, unsafe roots and plan paths, existing plans,
  recovery journals, no disclosure, count reconciliation, and deterministic
  canonical JSON.
  - Spec: SD-001–SD-012 and Feature 11A acceptance criteria.
  - Files: `skills/project-obsidian-wiki/tests/test_obsidian_wiki_discovery.py`.
  - Depends on: none.
  - Evidence: 11 focused tests cover the contract; see
    [feature-11a-pilot.md](evidence/feature-11a-pilot.md).

- [x] **F11A-T002 — Implement pure bounded discovery primitives.**
  Implement safe repository-relative path handling, bounded deterministic
  traversal, ignored-directory and supported-extension filtering, UTF-8/
  binary handling, the documented signal detectors, finding construction, and
  canonical plan serialization without reading or writing wiki content.
  - Spec: SD-003–SD-006, SD-010–SD-010c, SD-012.
  - Files: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py` and the
    dedicated discovery tests.
  - Depends on: F11A-T001.
  - Evidence: focused discovery tests pass; fixed limits, finding literals,
    and count behavior are exercised by the focused suite.

- [x] **F11A-T003 — Add the source-discover command and failure boundaries.**
  Add `source-discover ROOT --plan PLAN.json` to the existing parser/dispatch
  surface, enforce explicit bounded roots and external no-replace plan paths,
  preserve exit/status and stdout/stderr contracts, and refuse unsafe or
  incomplete-recovery states before writing a plan.
  - Spec: SD-001–SD-004, SD-007–SD-009, and the output contract.
  - Files: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`, parser
    tests, and command-surface guidance.
  - Depends on: F11A-T002.
  - Evidence: command tests and the disposable pilot prove valid plans are
    written without replacement and invalid-path cases leave no plan behind.

- [x] **F11A-T004 — Document and integrate the command contract.**
  Add the authored command-reference entry and package-level regression
  coverage for help output, standard-library-only behavior, and the explicit
  Feature 02 admission boundary. Do not modify generated router output or
  global skill state.
  - Spec: implementation gate and non-goals.
  - Files: `skills/project-obsidian-wiki/references/command-surface.md`,
    `skills/project-obsidian-wiki/tests/test_obsidian_wiki_package.py`, and
    related authored guidance only.
  - Depends on: F11A-T003.
  - Evidence: command-reference entry, helper help output, focused tests, and
    the full package suite expose the command without changing existing ones.

- [x] **F11A-T005 — Run the disposable pilot and record evidence.**
  Run the full package suite and a temporary Git-repository pilot covering a
  candidate, non-candidate, symlink, invalid UTF-8, limit, existing-plan, and
  recovery-journal case. Verify plan bytes, exit statuses, no-write behavior,
  count reconciliation, deterministic reruns, safe diagnostics, and no files
  left in this repository.
  - Spec: Feature 11A validation route and acceptance criteria.
  - Files: disposable repository only during execution; add
    `specs/knowledge-maintenance/evidence/feature-11a-pilot.md` after review.
  - Depends on: F11A-T004.
  - Evidence: [feature-11a-pilot.md](evidence/feature-11a-pilot.md) records
    commands, results, limitations, and the promote recommendation.

## Feature 11B Tasks — Deterministic Source-Extraction Plan

These tasks implement the separately reviewed and
implementation-ready child specification in
`features/11b-deterministic-source-extraction-plan.md`. They are limited to
the single-source, explicit-marker, read-only report contract. They do not
authorize model calls, semantic inference, recursive discovery, wiki writes,
receipts, index/log changes, or any Feature 11C–11G work.

- [x] **F11B-T001 — Add extraction contract fixtures and tests.**
  Add offline tests for every fixed label and signal, literal values and line
  ranges, source-order and repeated-run determinism, duplicates, empty output,
  fenced-code/list/indent exclusions, opening and unclosed frontmatter, item
  and byte limits, and fixed finding/exit behavior.
  - Spec: SE-004–SE-006 and the extraction output contract.
  - Files: `skills/project-obsidian-wiki/tests/test_obsidian_wiki_extraction.py`.
  - Depends on: none.
  - Evidence: focused tests assert exact canonical JSON and safe diagnostics.

- [x] **F11B-T002 — Implement the pure deterministic extractor and command.**
  Reuse existing safe source-path, UTF-8, byte-limit, recovery, canonical JSON,
  and no-replace plan helpers. Add the fixed signal parser, bounded item
  handling, findings, `source-extract SOURCE --plan PLAN.json`, and its parser
  dispatch without adding dependencies or a model boundary.
  - Spec: SE-001–SE-010.
  - Files: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
  - Depends on: F11B-T001.
  - Evidence: focused command and helper tests pass.

- [x] **F11B-T003 — Document and verify the command surface.**
  Add the authored command-reference entry and package-level regression checks
  for help output, standard-library-only behavior, repo-local containment, and
  the no-mutation boundary. Do not modify generated router output or global
  skill state.
  - Spec: implementation route and SE-001–SE-003, SE-008–SE-009.
  - Files: `skills/project-obsidian-wiki/references/command-surface.md`,
    package tests, and authored guidance only.
  - Depends on: F11B-T002.
  - Evidence: command reference, helper help, and package checks pass.

- [x] **F11B-T004 — Run the disposable pilot and record promotion evidence.**
  Run the full package suite and a temporary Git-repository pilot with
  non-sensitive marked Markdown, unsupported/binary/invalid-UTF-8/oversized/
  symlink sources, unsafe and existing report paths, incomplete recovery,
  item-limit, repeated-run, and initialized-wiki no-mutation cases. Record
  exact commands, statuses, hashes, deterministic bytes, limitations, and a
  promote/hold recommendation in `evidence/feature-11b-pilot.md`.
  - Spec: validation and pilot gate.
  - Files: disposable repository during execution and
    `specs/knowledge-maintenance/evidence/feature-11b-pilot.md`.
  - Depends on: F11B-T003.
  - Evidence: pilot report proves the stated gates before promotion.

## Review-to-Readiness and Delivery Audit (2026-08-30)

The requested review used fresh model dispatch across the architecture triad
(Ada, Feynman, and Socrates)
with the permitted sequential fallback because the session's independent
subagent thread limit was reached. Ponytail reviewed each item for unnecessary
scope. The Council and Ponytail findings were advisory inputs; the native task
state and recorded validation remain authoritative.

| Task | Review disposition | Delivery disposition |
| --- | --- | --- |
| T001 | Ready; scope and init acceptance are explicit. | Already delivered; focused init evidence is recorded. |
| T002 | Ready; implementation route is bounded to helper/templates/tests. | Already delivered; compatibility tests pass. |
| T003 | Ready; analysis and no-write invariants are testable. | Already delivered; ingest evidence is recorded. |
| T004 | Ready; deterministic plan/receipt boundaries are explicit. | Already delivered; ingest tests pass. |
| T005 | Ready; preflight threat cases and acceptance checks are explicit. | Already delivered; hostile-plan tests pass. |
| T006 | Ready; exact-byte apply target and validation are explicit. | Already delivered; apply tests pass. |
| T007 | Ready; fault and recovery boundaries are explicit. | Already delivered; recovery evidence is recorded. |
| T008 | Ready; journal and rollback route are explicit. | Already delivered; recovery/lint tests pass. |
| T009 | Ready; documentation and package-validation targets are explicit. | Already delivered; package and command checks pass. |
| KM-013 | Ready with warning aggregation explicitly deferred. | Delivered in `05a25b0`; focused, full-suite, and Oracle checks pass. |
| F10-T001 | Ready; AM-001–AM-009 have an implementation and test route. | Delivered; full-suite review found no implementation gap. |
| F10-T002 | Ready; disposable, non-sensitive fixture boundary is explicit. | Delivered; pilot is passed and read-only. |
| F10-T003 | Ready; compatibility outputs and command checks are named. | Delivered; repeated outputs are byte-identical. |
| F10-T004 | Ready; evidence and status synchronization are named. | Delivered; promotion evidence is recorded and Feature 10 is complete. |
| F11A-T001 | Ready; the contract is testable without external dependencies. | Delivered; 11 focused discovery tests pass. |
| F11A-T002 | Ready; pure bounded traversal and detector boundaries are explicit. | Delivered; implementation and focused tests pass, including symlink rejection. |
| F11A-T003 | Ready; CLI, atomic plan, and failure contracts are explicit. | Delivered; valid, existing-plan, and recovery cases pass. |
| F11A-T004 | Ready; authored command guidance and package validation are named. | Delivered; command reference and help surface expose `source-discover`. |
| F11A-T005 | Ready; pilot cases and promotion evidence are explicit. | Delivered; disposable pilot passed and evidence is recorded. |
| F11B-T001 | Ready; deterministic detector and malformed-input cases are explicit. | Delivered; 10 focused extraction tests pass. |
| F11B-T002 | Ready; helper route, fixed schema, and no-mutation boundary are explicit. | Delivered; helper implementation and full suite pass. |
| F11B-T003 | Ready; authored command guidance and package checks are named. | Delivered; command guidance and help verification pass. |
| F11B-T004 | Ready; disposable pilot and promotion evidence are explicit. | Delivered; pilot passed and evidence is recorded. |

## Feature 11C Tasks — Deterministic External Review Artifact Report

These tasks implement the separately reviewed and implementation-ready child
specification in
`features/11c-deterministic-review-artifact-report.md`. They authorize only a
single-page, external, deterministic report and its tests, documentation, and
pilot evidence. They do not authorize in-wiki metadata, page rewrites, model or
network calls, bulk review, semantic contradiction analysis, or Feature 11D–11G
work.

- [x] **F11C-T001 — Add review-artifact contract tests.**
  Cover valid concept and synthesis pages, fixed `--as-of` behavior, exact
  canonical schema and ordering, subject-only projection, empty reports,
  rejection cases, no-replacement, and unchanged wiki/index/log/receipt
  hashes.
  - Spec: Feature 11C command and report contracts.
  - Route: `core-development:test-driven-development` using the repository's
    standard-library `unittest` suite.
  - Files: `skills/project-obsidian-wiki/tests/test_obsidian_wiki_review_artifact.py`
    and package tests as needed.
  - Depends on: none.
  - Validation: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s
    skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_review_artifact.py'`.
  - Acceptance: focused contract assertions pass without model or network
    access, and the test fixture proves the report boundary without mutating
    the wiki.
  - Evidence: focused contract suite passes with 3 tests.

- [x] **F11C-T002 — Implement the deterministic review-artifact command.**
  Reuse Feature 10 analysis, relation processing, review-plan construction,
  fixed-date freshness, recovery checks, safe containment, canonical JSON, and
  exclusive no-replace output. Register
  `review-artifact PAGE --report REPORT.json --as-of YYYY-MM-DD`.
  - Spec: Feature 11C implementation route and exit contract.
  - Files: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
  - Depends on: F11C-T001.
  - Evidence: focused command tests and the 68-test lint compatibility suite
    pass; existing lint behavior is intact.

- [x] **F11C-T003 — Document and prove Feature 10 compatibility.**
  Add the authored command-surface entry and exact compatibility assertions
  for plain `lint`, JSON lint, and review-plan modes when 11C is unused.
  - Spec: Feature 11C delivery handoff and compatibility gates.
  - Files: `skills/project-obsidian-wiki/references/command-surface.md`,
    package checks, and authored guidance only.
  - Depends on: F11C-T002.
  - Evidence: command guidance, help, 68-test lint compatibility suite, and
    full 199-test package suite pass.

- [x] **F11C-T004 — Run the disposable pilot and record promotion evidence.**
  Exercise clean, stale, quality, provenance, relation, and path-drift pages;
  invalid subject/report paths; recovery and inventory failures; repeated
  fixed-date runs; and no-replacement behavior. Record statuses, bytes,
  hashes, limitations, and a promote/hold recommendation in
  `evidence/feature-11c-pilot.md`.
  - Spec: Feature 11C validation and pilot gate.
  - Files: disposable repository during execution and the pilot evidence file.
  - Depends on: F11C-T003.
  - Evidence: [feature-11c-pilot.md](evidence/feature-11c-pilot.md) records
    deterministic reports, rejection behavior, and no-mutation proof.

## Feature 11C Readiness Audit (2026-08-30)

| Task | Review disposition | Delivery disposition |
| --- | --- | --- |
| F11C-T001 | Ready; subject, schema, rejection, determinism, and no-mutation cases are explicit. | Delivered; 4 focused contract tests pass. |
| F11C-T002 | Ready; helper reuse, fixed-date plumbing, and safe output boundaries are explicit. | Delivered; implementation and lint compatibility pass. |
| F11C-T003 | Ready; command guidance and Feature 10 compatibility are named. | Delivered; command guidance and 199-test suite pass. |
| F11C-T004 | Ready; disposable pilot scope and promotion evidence are explicit. | Delivered; pilot evidence records promotion recommendation. |

No completed task has a remaining material readiness blocker. Features 10 and
11A were delivered under their stated helper, test, pilot, and evidence gates.
Feature 11B was delivered under
`features/11b-deterministic-source-extraction-plan.md`; its implementation,
tests, command guidance, pilot, and evidence gates passed.

Feature 11C was delivered under
`features/11c-deterministic-review-artifact-report.md`; its implementation,
compatibility, pilot, and evidence gates passed.

## Feature 11D Tasks — Additive Lifecycle Metadata and Human Gates

These tasks implement the separately reviewed and implementation-ready child
specification in
`features/11d-lifecycle-metadata-and-human-gates.md`. They authorize only
optional lifecycle frontmatter validation for concept and synthesis pages,
focused tests, documentation, and disposable-pilot evidence. They do not
authorize lifecycle setters, automatic transitions, acceptance or supersession,
page migration, retention/ranking changes, or Feature 11E–11G work.

- [x] **F11D-T001 — Add lifecycle metadata contract tests.**
  Cover absent metadata, all four allowed states, duplicate/empty/list-valued/
  unknown values, out-of-scope pages, exact findings and ordering, no-mutation
  hashes, and unchanged behavior for pages without the field.
  - Spec: Feature 11D metadata and analysis contracts.
  - Route: `core-development:test-driven-development` using the repository’s
    standard-library `unittest` suite.
  - Files: `skills/project-obsidian-wiki/tests/test_obsidian_wiki_lifecycle.py`
    and package tests as needed.
  - Depends on: none.
  - Validation: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s
    skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_lifecycle.py'`,
    followed by the existing lint suite.
  - Acceptance: contract assertions pass and prove no helper path writes or
    transitions lifecycle state.
  - Evidence: 4 focused lifecycle tests pass.

- [x] **F11D-T002 — Implement read-only lifecycle validation.**
  Add the pure scalar validator and integrate it into lint with stable finding
  codes, warning severity, existing ordering, and no setter or transition path.
  - Spec: Feature 11D implementation route and output contract.
  - Files: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
  - Depends on: F11D-T001.
  - Evidence: focused lifecycle tests and 68-test lint compatibility suite
    pass.

- [x] **F11D-T003 — Document and verify lifecycle compatibility.**
  Add the authored command-surface note and exact checks for plain lint, JSON
  lint, and review-plan behavior when lifecycle metadata is absent.
  - Spec: Feature 11D delivery handoff and compatibility gates.
  - Files: `skills/project-obsidian-wiki/references/command-surface.md`,
    package checks, and authored guidance only.
  - Depends on: F11D-T002.
  - Evidence: command guidance, help, focused checks, and full 203-test package
    suite pass.

- [x] **F11D-T004 — Run the disposable pilot and record promotion evidence.**
  Exercise all lifecycle states, malformed and out-of-scope declarations,
  legacy pages without metadata, repeated lint modes, and unchanged hashes.
  Record statuses, findings, limitations, and a promote/hold recommendation in
  `evidence/feature-11d-pilot.md`.
  - Spec: Feature 11D validation and pilot gate.
  - Files: disposable repository during execution and the pilot evidence file.
  - Depends on: F11D-T003.
  - Evidence: [feature-11d-pilot.md](evidence/feature-11d-pilot.md) records
    deterministic read-only validation and human-gate boundaries.

## Feature 11D Readiness Audit (2026-08-30)

| Task | Review disposition | Delivery disposition |
| --- | --- | --- |
| F11D-T001 | Ready; metadata, malformed-input, compatibility, and no-mutation cases are explicit. | Delivered; 4 focused lifecycle tests pass. |
| F11D-T002 | Ready; read-only validator and stable lint integration are bounded. | Delivered; implementation and lint compatibility pass. |
| F11D-T003 | Ready; authored guidance and absent-field compatibility checks are named. | Delivered; command guidance and 203-test suite pass. |
| F11D-T004 | Ready; state, malformed-input, and human-gate pilot evidence are explicit. | Delivered; pilot evidence records promotion recommendation. |

## Feature 11E Tasks — Evidence-Labeled Flow Synthesis

These tasks implement the separately reviewed and implementation-ready child
specification in
`features/11e-evidence-labeled-flow-synthesis.md`. They authorize only an
optional Markdown-native synthesis template, authored guidance, focused tests,
and disposable-pilot evidence. They do not authorize automatic flow inference,
page generation, parser behavior, lifecycle/relation mutation, or Feature
11F–11G work.

- [x] **F11E-T001 — Add static flow-template and guidance contract tests.**
  Assert the exact template/guidance headings and examples for direct,
  inference, hypothesis, and unresolved content, plus legacy behavior and
  init non-copy behavior. Do not add a parser or arbitrary-page validator.
  - Spec: Feature 11E scope and artifact contract.
  - Route: `delivery-and-change:documentation-authoring` with the repository’s
    standard-library `unittest` suite.
  - Files: `skills/project-obsidian-wiki/tests/test_obsidian_wiki_flow_synthesis.py`.
  - Depends on: none.
  - Validation: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s
    skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_flow_synthesis.py'`.
  - Acceptance: static artifact assertions distinguish direct evidence from
    inference and hypothesis without automatic authorship or mutation.

- [x] **F11E-T002 — Add the optional flow-synthesis template.**
  Add one non-init-scaffolded template asset with actors, entry condition,
  ordered steps, dependencies/data, outcome, failure/recovery, and unresolved
  steps. Keep the template Markdown-native and free of asserted facts.
  - Spec: Feature 11E artifact contract and mutation boundary.
  - Files: `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/meta/flow-synthesis.md`.
  - Depends on: F11E-T001.
  - Evidence: focused tests prove template structure and init non-copy behavior.

- [x] **F11E-T003 — Add and verify flow authoring guidance.**
  Add the named guidance reference for evidence labels, basis wikilinks,
  recommended steps, unresolved work, and the no-inference boundary. Verify
  existing scaffolds and package behavior remain unchanged.
  - Spec: Feature 11E implementation route and validation contract.
  - Files: `skills/project-obsidian-wiki/references/flow-synthesis.md` and
    the optional template asset.
  - Depends on: F11E-T002.
  - Evidence: guidance checks, `--help`, `init --dry-run`, and the full package
    suite pass.

- [x] **F11E-T004 — Run the static disposable pilot and record evidence.**
  Initialize a temporary repository, manually copy the optional template,
  author one synthesis flow with source links and mixed evidence labels, run
  only `lint`, `lint --json`, and `query --json`, and verify page/index/log/
  receipt/whole-wiki hashes remain unchanged. Record commands, statuses, and
  the no-inference/no-automatic-authorship result in
  `evidence/feature-11e-pilot.md`.
  - Spec: Feature 11E validation and pilot gate.
  - Files: disposable repository during execution and the pilot evidence file.
  - Depends on: F11E-T003.
  - Evidence: pilot records no inferred or automatically authored step.

## Feature 11E Readiness Audit (2026-08-30)

| Task | Review disposition | Delivery disposition |
| --- | --- | --- |
| F11E-T001 | Ready after review repair; static artifact assertions and non-parser boundary are explicit. | Delivered; focused contract suite passes 2 tests. |
| F11E-T002 | Ready; optional template scope and non-init boundary are explicit. | Delivered; template is present and excluded from init scaffolding. |
| F11E-T003 | Ready after review repair; exact guidance path and checks are named. | Delivered; guidance, helper checks, and 205-test suite pass. |
| F11E-T004 | Ready after review repair; exact read-only commands and hash evidence are named. | Delivered; [pilot evidence](evidence/feature-11e-pilot.md) passes no-mutation gate. |

## Feature 11F–11G Dispositions

- **Feature 11F — Relation extensions:** rejected by the user on 2026-08-30;
  no corpus improvement case was identified, so no child specification or
  implementation is authorized.
- **Feature 11G — Change coupling:** deferred; it requires separate review of
  history input, privacy, retention, and compatibility before any specification
  or implementation is authorized.

## Feature 12 Tasks — Project-Wiki Skill Namespace

These tasks implement the implementation-ready
`features/12-project-wiki-skill-namespace.md` specification only after the
feature is explicitly selected for implementation. They authorize a clean
package-identity rename, not a change to global Obsidian tools or generated
`<project-name>-llm-wki/` behavior.

- [x] **F12-T001 — Add rename-contract and regression tests.**
  Assert the exact five-member `project-wiki*` roster, renamed package paths,
  alias-to-main-skill links, source catalog consistency, and absence of retired
  identifiers from active runtime/package surfaces. Preserve helper behavior
  tests for init, lint, query, and ingest.
  - Spec: PW-001, PW-002, PW-004, PW-005.
  - Files: current `skills/project-obsidian-wiki/tests/` regression suite and
    `tests/test_router_plugin_retirement.py`.
  - Depends on: none.
  - Validation: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s
    tests -p 'test_router_plugin_retirement.py'` fails before the migration and
    passes only with the canonical new roster, projection receipt, manifest,
    and version assertions.
  - Evidence: expected RED on 2026-08-30: the current five legacy skill paths,
    helper path, and projection fail the new canonical-namespace assertions.

- [x] **F12-T002 — Rename the canonical skills and active package identity.**
  Use tracked moves to rename the main skill and four retained aliases; update
  frontmatter, headings, sibling references, helper identity text, active
  README/AGENTS/package-reference content, the `.graphifyignore` curated
  allowlist, the tracked `.codex-plugin/plugin.json` manifest, and package icon
  path. Rename the managed-guidance template filename, but preserve its
  established `PROJECT-OBSIDIAN-WIKI` delimiters. Retire the old active names
  without compatibility aliases.
  - Spec: PW-001–PW-003.
  - Files: `skills/`, `README.md`, `AGENTS.md`, `memory-bank/`,
    `.graphifyignore`, `.codex-plugin/plugin.json`, `assets/`, active package
    references, and test path fixtures.
  - Depends on: F12-T001.
  - Constraint: do not change the manifest version in this task; F12-T003
    changes the manifest and invocation versions together.
  - Validation: renamed package regression suite passes; the root
    rename-contract test remains expected RED until F12-T003 updates the
    builder, router metadata, and coordinated version.
  - Evidence: 205 renamed package tests passed on 2026-08-30. The bounded
    legacy-name scan found only preserved managed-guidance delimiters.

- [x] **F12-T003 — Update source router metadata and regenerate the package.**
  Change the projection builder plus router/cohort/invocation identifiers and
  branding to `project-wiki`; advance the source package version to `0.2.0`;
  rebuild the generated router package through the existing builder; and verify
  that source and rendered rosters are identical. Stop if the documented
  router-packager launcher cannot be resolved without an out-of-scope global
  plugin-manager action. Before building, inspect `.router-plugin-source/` and
  `.router-plugin/`, their Git status, and available receipts. If either root
  exists, do not overwrite, delete, move, or reuse it; record the collision and
  stop for separately authorized disposition.
  - Spec: PW-004.
  - Files: `scripts/build_router_plugin_source.py`,
    `router-plugin-routers.yaml`, `router-plugin-cohorts.yaml`,
    `router-plugin-invocation.json`, `.codex-plugin/plugin.json`,
    `tests/test_router_plugin_retirement.py`, generated router output, and
    relevant build/validation tests.
  - Depends on: F12-T002.
  - Validation: `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s
    tests`; `python3 scripts/build_router_plugin_source.py` when its output is
    absent; then documented router-packager `plan` and `apply` commands plus
    exact-roster checks.
  - Preflight evidence: on 2026-08-30, both ignored pinned output roots already
    existed: `.router-plugin-source/` contained a
    `.router-source-projection.json` receipt and `.router-plugin/` contained a
    rendered `project-obsidian-wiki` package. F12-T003 stopped without
    overwriting, deleting, moving, or reusing either root; their disposition
    needs separate authorization.
  - Delivery evidence: the user separately authorized removal of the two
    ignored generated roots. The rebuilt source receipt has 24 entries, and
    router-packager `plan` and `apply` rendered `.router-plugin/project-wiki`
    at version `0.2.0` with exactly the five canonical skill IDs.

- [x] **F12-T004 — Record release validation and migration boundary.**
  Add a concise active migration note: install `project-wiki` through the
  packaged-plugin manager, leave an older installed package untouched, and
  remove it only through a separately confirmed manager action. Run the full
  package suite, helper help/dry-run, router validation, bounded active-surface
  retired-name scan, and `git diff --check`; record results without rewriting
  historical specifications or evidence.
  - Spec: PW-002, PW-005.
  - Files: `README.md` Plugin Distribution section and
    `specs/knowledge-maintenance/evidence/feature-12-skill-namespace.md`.
  - Depends on: F12-T003.
  - Validation: all commands and the bounded active-surface scan in Feature 12
    acceptance criterion 5; record the exact resolved router-packager `plan`
    and `apply` commands and their roster/manifest inspection results in the
    evidence file.
  - Evidence: [feature-12-skill-namespace.md](evidence/feature-12-skill-namespace.md).

## Feature 12 Review-to-Readiness Audit (2026-08-30)

The requested Council review used the `system-design` triad (Ada, Feynman, and
Torvalds) with independent passes and a challenge round. Ponytail applied the
minimality lens. The review considered only F12-T001–T004 because every earlier
task is checked complete and remains historical delivery evidence.

| Task | Review disposition | Minimality disposition |
| --- | --- | --- |
| F12-T001 | Ready; current locations, test-first command, exact roster, receipt, manifest, and version assertions are explicit. | Extend the existing root projection test; do not create a new test framework. |
| F12-T002 | Ready; the source rename is bounded, and the version handoff to T003 is explicit. | No compatibility layer or target-repository migration utility. |
| F12-T003 | Ready with an explicit collision stop: existing ignored generated roots must be inspected but never overwritten or disposed of without separate authorization. | Reuse the existing builder and catalog flow; no alternate projection path or custom renderer. |
| F12-T004 | Ready; active migration-note/evidence paths and the acceptance-criterion scan boundary are explicit. | One concise release note and one evidence record; no historical rewrite. |

Council consensus: the ordered test → rename → package → release sequence is
sound after the collision preflight. Feynman dissented from automatic cleanup;
the adopted no-mutation stop condition preserves that safety boundary.
