---
type: implementation-spec
status: proposed
priority: should
created: 2026-11-29
depends_on:
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/03-read-only-ingest-analysis.md
  - specs/knowledge-maintenance/features/04-approved-apply.md
  - specs/knowledge-maintenance/features/06b-read-only-health-signals.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
  - specs/knowledge-maintenance/features/10-agentmemory-compatible-quality-enhancements.md
  - specs/knowledge-maintenance/features/11c-deterministic-review-artifact-report.md
  - specs/knowledge-maintenance/features/11d-lifecycle-metadata-and-human-gates.md
  - specs/knowledge-maintenance/features/13-optional-evidence-ledger-investigation.md
  - specs/knowledge-maintenance/features/15-ingest-trust-boundary-and-log-semantics.md
  - specs/knowledge-maintenance/features/16-expressive-navigation-and-synthesis.md
  - specs/knowledge-maintenance/features/17-source-note-citations-and-author-entities.md
  - specs/knowledge-maintenance/evidence/feature-17-skill-adoption-review.md
---

# Evidence Verification and Wiki Sync

Status: Draft proposal

This document specifies proposed behavior. It authorizes no implementation,
release, plugin installation, source mutation, or wiki migration. Commands and
fields labeled proposed below do not exist in the current helper.

## Objective and users

Give maintainers a bounded way to discover when repository evidence has changed,
review its effect on wiki claims, and record what was actually verified. Keep
the wiki a concise synthesis layer over authoritative repository documentation
and source material, with explicit gaps and traceable evidence.

Use a wiki when recurring questions require synthesis across sources or when
ordinary repository documentation and retrieval repeatedly fail to preserve
useful conclusions. Prefer improving those documents or retrieval when that
solves the problem. Initialization remains an explicit user choice; neither
query nor status creates a wiki. Initial seeding is `init` followed by curated
`ingest`, with no separate seed command.

## Current capabilities and evidence

The sources below are repository-relative to this checkout. Files under
`specs/knowledge-maintenance/` record feature status and design decisions; use
completed feature specs for shipped contracts and the current skill/helper for
runtime behavior.

**Current repo-local contract and authoring guidance**

- Repo-local wiki ownership, immutable outside sources, index-first routing,
  and index/log mutation rules: `AGENTS.md`, `AGENTS.local.md`, and
  `skills/project-wiki/SKILL.md`.
- Source-note citations, associated entity cards and reverse links, optional
  `tldr`/`source_kind`, and source-summary boundaries:
  `skills/project-wiki/references/source-summary-authoring.md` and the main
  skill.
- Typed `derived_from`/`supersedes` relations and opt-in
  `quality_contract: v1`/`v2`, including `evidence_basis`:
  `skills/project-wiki/SKILL.md`,
  `specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md`,
  and `specs/knowledge-maintenance/features/10-agentmemory-compatible-quality-enhancements.md`.
- Read-only lifecycle validation; `accepted` and `superseded` remain
  human-authorized and no setter exists:
  `specs/knowledge-maintenance/features/11d-lifecycle-metadata-and-human-gates.md`.
- Structural lint, broken links, index coverage, orphans, duplicates, path
  drift, freshness, and review-plan output:
  `skills/project-wiki/scripts/obsidian_wiki.py`,
  `skills/project-wiki/references/command-surface.md`,
  `specs/knowledge-maintenance/features/06b-read-only-health-signals.md`, and
  `specs/knowledge-maintenance/features/10-agentmemory-compatible-quality-enhancements.md`.
- Index-first query guidance and optional consulted-page byte hashes:
  `skills/project-wiki-query/SKILL.md`, the helper's `build_query_packet` and
  `build_evidence_packet`, and
  `specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md`.
- Safe ingest analysis/apply, content receipts, matching-content no-op,
  `--concept-review`, 15-touched-page cap, and journaled rollback recovery:
  the helper's `plan_ingest_analysis` and `run_ingest_apply`, and Features 02,
  03, 04, and 15 under `specs/knowledge-maintenance/features/`.
- Read-only source discovery/extraction and deterministic external review
  artifact: `skills/project-wiki/references/command-surface.md` and Features
  11A, 11B, and 11C under `specs/knowledge-maintenance/features/`.
- Contextual links and aliases are author guidance; there is no automatic
  semantic link selection or retrieval index: `skills/project-wiki/SKILL.md`
  and `specs/knowledge-maintenance/features/16-expressive-navigation-and-synthesis.md`.

Freshness lint prefers one valid canonical `date_updated` value. It falls back
to one valid legacy `updated` value only when there was no `date_updated` key
attempt; malformed or duplicate canonical attempts block that fallback. Pages
without a parseable date are skipped by stale-page checks. The query evidence
packet is narrower: when requested, it records the literal singleton
`date_updated` value or `null`, plus SHA-256 digests of exact consulted-page
bytes; it does not apply the lint fallback. Ingest receipts identify admitted
curated content and support matching-content no-op behavior, not a reviewed
repository revision.
Source citations and `derived_from` relations are author-declared navigation or
provenance; they do not establish source authority, claim support, or truth.
Feature 11C's report is a deterministic snapshot of existing lint/review-plan
signals, not an authored semantic review, source evidence, or ingest/query
input. Ingest plan apply writes only the outputs represented in that reviewed
plan; direct ingest remains available and retains its existing behavior.
Neither path discovers every affected claim or rewrites conflicting prose.

Feature 13 deferred its optional evidence-ledger report, and Feature 17 rejected
adopting the upstream source/claim ledger schema and claim-assessment mechanics.
This proposal is scoped to explicit per-page reviews of declared repository
files. Its proposed record binds page bytes, source identities, and an authored
review outcome; it does not aggregate admission receipts, citations, or query
packets into a cross-source ledger, assign source authority, or score claim
truth. The prior decisions remain in force, and this proposal still requires
separate implementation approval. See
`specs/knowledge-maintenance/features/13-optional-evidence-ledger-investigation.md`,
`specs/knowledge-maintenance/features/17-source-note-citations-and-author-entities.md`,
and `specs/knowledge-maintenance/evidence/feature-17-skill-adoption-review.md`.

The current helper and shipped guidance do not implement `source_paths`,
`verified_date`, `verified_source_commit`, revision-aware `sync`, `verify`, or
`status`. They also do not enforce the proposed line budgets, query-page limits,
or ingest `impact_review`; these remain proposed scope here.

## Goals and non-goals

### Goals

- Distinguish page editing, structural health, evidence change, evidence review,
  and human acceptance.
- Compare declared repository sources with a recorded verified revision, then
  require explicit evidence review before advancing verification metadata.
- Make affected-page selection during ingest visible and reviewable.
- Add deterministic size warnings and scoped manual review of contradictions and
  negative claims without claiming semantic automation.
- Keep query reading bounded and make coverage limitations visible.
- Preserve existing commands, safety boundaries, and old wikis.

### Non-goals

- Automatically prove claims, resolve contradictions, infer all dependencies,
  or certify that an entire repository contains no matching behavior.
- Execute commands embedded in wiki pages, arbitrary test recipes, or evidence
  supplied by untrusted sources.
- Fetch remote sources, update Git remotes, traverse submodules, modify original
  sources, or verify external URLs from a repository SHA.
- Introduce a new seed command, background sync, vector database, lifecycle
  transition command, or global Obsidian/plugin state changes.
- Promote `human_reviewed`, lifecycle acceptance, or confidence automatically.

## Required behavior

### FR-01: revision-aware source declarations

Pages may opt into verification by declaring explicit repository-relative source
files. Initial support is regular, tracked, non-symlink files in the current
Git repository, outside the generated wiki and `.git`. Reject absolute paths,
traversal, globs, directory declarations, and cross-repository paths. Missing
previously declared paths remain visible as deleted evidence; never drop them
silently. URL references remain useful provenance but are outside Git verification.

Use resolved full commit object IDs from the repository's own object format;
do not assume every repository uses a 40-character SHA. Accept an explicit
`--to` revision and resolve it once. Default to current `HEAD` without fetching.
The baseline must be an ancestor of the target. Unavailable history and diverged
history produce actionable `baseline-unavailable` or `history-diverged` results,
not an empty diff or a new verification stamp.

### FR-02: read-only sync and explicit verification

Sync produces a bounded report for explicitly selected pages. Compare each
declared file's bytes at its recorded baseline with its bytes at the target;
report additions, modifications, and deletions in stable path order. Do not
automatically follow a rename and change declarations: show the missing path
and let a reviewer explicitly declare its replacement. Unchanged source bytes
mean only `evidence-unchanged`, never that page claims are true.

An agent or human reads the relevant page, original sources, and changed
evidence before authoring one page review outcome:

| Outcome | Meaning | Verification update |
| --- | --- | --- |
| `unchanged` | Reviewed claims remain supported at the target revision | Eligible |
| `corrected` | Reviewer revised affected claims and reviewed the resulting page | Eligible after final bytes are bound |
| `uncovered` | A claim or material change lacks sufficient support | Blocked; preserve the old stamp; record the gap through a separate authorized wiki edit |

Each outcome includes claim anchors, evidence locators and a concise rationale.
An unchanged diff still requires explicit review to establish an initial
baseline or advance a stamp. `corrected` requires a changed content digest from
the prior verification, or a stated initial-baseline correction when none exists.
Verification binds the final page content and source declarations, not an old
pre-correction snapshot. New source declarations require review of the complete
new scope, not just the old source diff. A separate authorized wiki edit that
records an uncovered gap follows the normal `index.md` and `log.md` mutation
rules; `verify --apply` with an uncovered outcome itself writes nothing.

`verify` validates structure and consistency of an authored review; it cannot
determine whether the reviewer actually understood the evidence. Agent-authored
verification remains agent-authored and does not imply human review.

Dirty declared sources or a changed Git `HEAD` between analysis and apply block
verification apply. Unrelated dirty files do not block it. A declared source
modified only in the working tree is reported separately and cannot be claimed
as verified at a committed revision. A working-tree wiki correction is allowed
when its exact final content digest is bound by the review. A successful wiki
mutation also updates `index.md` and appends `log.md` under the repo's existing
mutation rules; a page without an existing index entry must be reconciled before
verification apply rather than receiving an invented summary.

### FR-03: observable status

Status is read-only. Report counts and bounded page details for untracked legacy
pages, valid verification records, changed sources, edited pages, uncovered
reviews, invalid records, unavailable baselines, and unsupported source scopes.
Use `record-current` to mean page and source bytes still match a recorded review;
do not label it factually correct, accepted, or human reviewed.

Show age since `verified_date` separately from lint freshness based on
`date_updated` (or the valid legacy `updated` fallback). An old stamp with
unchanged evidence can be `record-current` and overdue for periodic review.
An edited page or changed source can need review immediately despite a recent
date. Status must not update the index, log, metadata, or review records. If a
verification transaction is incomplete, report `recovery-required` and do not
report any affected page as `record-current`.

### FR-04: explicit ingest impact review

Extend the existing ingest analysis plan with `impact_review`: consulted page
paths and byte digests, selected target pages, excluded candidates with reasons,
intended claim/link changes, and coverage gaps. Candidates come from the index,
existing citations, or explicitly bounded repository search; selection remains
authored. Record an explicit no-related-page decision when appropriate.

`impact_review` applies to versioned `--analyze`/`--apply` plans. Direct one-call
`ingest` retains its current behavior and is not represented as an
impact-reviewed plan or as proof that every affected page was found.

Plan apply checks consulted-page preconditions as well as target preconditions.
It cannot assert that every affected page was found. The deterministic helper
continues applying only the writes represented in its plan; it does not repair
prose or add semantic links automatically. Existing `--concept-review` remains
required under its current conditions and is not replaced by impact review.
The existing 15 touched-page cap remains in force; larger work is split into
explicit batches whose deferred gaps are recorded. Index and concise append-only
log updates retain their current rules.

### FR-05: bounded lint and scoped manual reviews

Add warning-only physical-line budgets: 200 lines for `index.md`, 400 for other
generated knowledge pages. Count UTF-8 text using `splitlines()`, including
frontmatter, blank lines, and fences. Exclude the append-only log, README, agent
guidance, optional templates, and machine records. Print measured and allowed
counts. These initial fixed defaults require no new configuration system.

Continue existing structural lint unchanged. Missing verification metadata is a
warning for opted-in pages and informational legacy coverage for other pages.
Validate new records and warn about source/page drift; do not silently repair them.

Provide a manual review checklist in sync/verify guidance: inspect contradiction
callouts, Counter-arguments, Data gaps, unresolved competing claims, and negative
claims affected by the declared source changes. The reviewer enumerates reviewed
items or explicitly states none were found in the scoped pages. This is an
authored assertion, not automated semantic detection. Existing unreviewed
contradiction callouts remain valid and visible.

A negative claim such as “this handler never writes a file” must state its
scope, revision, evidence and limitations. Where repeatable, include a previously
run bounded search/test receipt with tool/arguments, repository-relative scope,
exit status, result summary and source revision. The helper validates receipt
shape and revision binding only; it neither runs the command nor treats no
matches as universal proof. If suitable evidence is unavailable, qualify the
claim or classify the review as `uncovered`.

### FR-06: bounded query selection and evidence caveats

Keep index-first lookup and existing citations/inference rules. Guidance starts
with at most five relevant linked knowledge pages, explaining each selection.
The agent may expand in batches of at most five, with a recorded reason and
coverage gap, to a default maximum of fifteen consulted knowledge pages. Index
reading does not count. Further reading requires explicitly widening scope;
otherwise return a partial answer with consulted pages and known gaps.

The helper does not choose relevance. Proposed optional `--selected PAGE`
arguments identify the first batch and validate paths and its five-page limit;
without them existing query output remains compatible. `--consulted` still
records actual reads. Record later batches and expansion reasons in the optional
authored query evidence packet; existing query history without such a packet
remains supported and is not represented as budget-audited.

When new verification metadata exists, query evidence includes its status and
as-of revision, clearly separate from page-byte hashes and `date_updated`.
Missing metadata remains `untracked`, never implied verified. Direct claims
still require reading the cited page; a current record does not replace it.

## Proposed command surface

All commands resolve the current Git root and existing repo-local wiki. Report
paths are new repository-local files outside the wiki and `.git`, with no
replacement or symlink traversal. Read-only means no wiki mutation; explicit
report/plan output is the only allowed filesystem write for those invocations.

```text
project-wiki sync --page PAGE [--page PAGE ...] [--to REV] --report REPORT.json
project-wiki verify PAGE --review REVIEW.json --analyze --plan PLAN.json
project-wiki verify --apply --plan PLAN.json
project-wiki verify --recover --rollback
project-wiki status [--page PAGE ...] [--json]
project-wiki query QUESTION [--selected PAGE ...] [existing options]
```

- Sync selects at most fifteen pages per invocation; omitted selection is an
  error rather than a whole-wiki semantic review. It accepts `--json` for stdout
  reporting as well as the explicit report file.
- Verify analysis writes a reviewable plan only. Apply rechecks digests, source
  scope, target revision and page/index preconditions, then applies a staged,
  journaled write set for the page verification fields, corresponding record,
  updated index entry, and concise log entry. Do not describe this as an
  uninterrupted atomic filesystem operation: an interrupted write enters
  `recovery-required` and must not report a current stamp. No source file is
  written. Metadata-only verification does not change `date_updated`.
- Preserve the index entry's link and authored summary while adding a compact
  `verified_date` marker. The machine record and full commit ID remain
  authoritative for verification currentness.
- Extend the existing Feature 04 journal-before-replacement and rollback model
  to verify transactions. Add an explicit recovery route (for example,
  `verify --recover --rollback`), refuse later writes while recovery is
  required, and remove the journal only after rollback verification. No blanket
  “verify all” operation.
- Status supports a whole-wiki structural inventory, with bounded output (first
  fifty page details in stable order plus total counts); `--page` narrows scope.
- Reports return exit 0 on a completed report even when review is needed; invalid
  invocation/input or failed safety checks return nonzero. Verification apply
  with unresolved `uncovered` outcomes returns nonzero and writes nothing.
- Register sync/verify/status in router/module guidance when implemented. Keep
  `init`, `ingest`, `lint`, `query`, discovery, extraction and review-artifact.
  Do not advertise proposed commands in shipped runtime guidance beforehand.

## Proposed data model

Keep existing `type`, `tags`, `date_updated`, `quality_contract`,
`evidence_basis`, confidence, `human_reviewed`, and optional `lifecycle`
semantics. Verification must not set or reinterpret those author-managed
signals. Do not overload lifecycle as verification state.

Opted-in source, entity, concept and synthesis pages declare a simple frontmatter
`source_paths` list of repository-relative file paths. Interpretive pages must
list original tracked evidence, not only generated summary pages. Additional
ordinary citations and typed relations remain available.

Successful verify apply adds `verified_date: YYYY-MM-DD` and
`verified_source_commit: <full-object-id>`. These fields are summaries of a
matching machine record, not independently sufficient proof of verification.
No new general-purpose `status` field is introduced: report-derived verification
state and existing optional lifecycle cover different questions.

Store proposed versioned per-page verification records in
`meta/verification.json`, keyed by canonical wiki-relative page path. These
records hold the explicit review outcome and revision-bound identities described
above; they do not adopt the upstream ledger or claim-assessment mechanics
rejected by Feature 17. Implementation remains separately approval-gated. Each
record contains:

- Schema version, reviewer kind (`agent` or `human`), verification date and target
  commit; no inferred human identity or acceptance.
- Sorted declared source paths and per-file Git blob IDs/digests, including
  explicitly reviewed deleted sources where relevant.
- Reviewed page SHA-256 excluding only the two generated verification
  frontmatter lines. All authored content and source declarations remain bound.
  Define one canonical exclusion algorithm and reject duplicate verification
  fields rather than accepting ambiguous YAML.
- Outcome (`unchanged` or `corrected`), concise rationale, claim anchors, source
  locators, scoped contradiction/negative-claim review items, remaining limitations,
  and the validated review artifact digest.

Sync reports use an explicit schema version and bind the page digest, baseline
record digest if present, target revision, source paths, and per-source
before/after identities. Review artifacts use their own schema version and
additionally bind the reviewed outcome and evidence locators. Initial reviews
use a null baseline and require complete scoped evidence review.
`uncovered` reviews are external artifacts referenced by a concise manual log
entry when an authorized wiki mutation records the gap; they do not replace the
last successful verification record. Status can report such an artifact only
when durably referenced by a log entry, and must not imply knowledge of
arbitrary external files.

All metadata and artifacts follow existing de-secreted-content restrictions;
store locators, digests and concise findings, not copied documents, raw diffs,
full transcripts or command output. Unsupported schema versions fail closed
for apply and remain readable as explicit status findings.

## Migration and compatibility

- No automatic backfill or wiki-wide writes. Existing pages remain usable and
  untracked; `date_updated` is never reinterpreted as verified evidence.
- Source declarations and first verification are explicit per-page operations.
  Adding declarations alone creates no successful verification record.
- Preserve existing ingest receipt format and no-op behavior. Old ingest plans
  retain their documented behavior; label impact review absent rather than
  inventing one. New `--analyze` plan versions require impact review and fail
  safely on unsupported versions. Direct one-call `ingest` retains its current
  behavior and does not claim impact-review coverage. Do not rewrite previously
  issued plans.
- Existing query JSON fields and command exits remain stable. Add verification
  fields only when requested through existing evidence output or a documented
  versioned extension. Existing aliases remain valid.
- Existing optional lifecycle and quality contracts remain independent.
  Broken-link lint errors remain errors; new budget and freshness findings
  are warning-only unless metadata is being used for verify apply.
- Templates and runtime guidance change only in implementation stages. This
  specification must not be copied into installed runtime plugin payloads.

## Staged implementation proposal

Each stage requires separate implementation authorization and appropriate tests.

1. **Bounded reading and review guidance:** adoption criterion, query batches,
   manual review checklist, deterministic line warnings, and corresponding
   template/module documentation. Existing queries continue working.
2. **Read-only revision visibility:** source declarations, schema validation,
   sync reports and status, including legacy, missing history, source deletion,
   dirty-source and divergent-history cases. No verification stamps yet.
3. **Reviewed verification mutation:** authored review artifacts, initial
   baselines, unchanged/corrected/uncovered handling, transactional verify
   analyze/apply/recovery and query evidence metadata.
4. **Ingest impact review:** versioned plan fields, consulted-page preconditions,
   explicit exclusions/gaps and backward compatibility. Keep append semantics
   until a separately specified authored-content replacement is needed.

## Acceptance criteria and future validation

- [ ] AC-01: An old wiki can init/query/lint/ingest as before; status reports
  untracked coverage without assigning verified dates or touching files.
- [ ] AC-02: Changing declared source bytes yields a sync change at the selected
  revision; editing an unrelated source does not. Read-only invocations never
  advance a stamp or append a log entry; explicit query-history options retain
  their existing log behavior.
- [ ] AC-03: Identical source bytes at a newer commit report evidence unchanged;
  only an explicit authored successful review can advance verification.
- [ ] AC-04: A corrected page can be verified only when final content and sources
  match the review. An uncovered claim blocks apply and preserves the previous
  record. Source-set changes require full new-scope review.
- [ ] AC-05: Dirty declared sources, missing objects, diverged history, stale page
  preconditions, malformed declarations, tampered artifacts, and unsafe paths
  produce explicit findings or errors with no partial wiki mutation.
- [ ] AC-06: Fault injection at each verification replacement boundary enters
  recovery-required; idempotent rollback restores the full pre-state and removes
  the journal only after verification. No current verification is reported
  until page, record, index, log, and transaction state agree.
- [ ] AC-07: Ingest plans expose consulted pages, selections, exclusions and gaps;
  changing a consulted page invalidates the plan. Legacy receipts/plans remain
  distinguishable from reviewed-impact plans; the fifteen-page write cap holds.
- [ ] AC-08: Budgets warn at 201 index lines and 401 knowledge-page lines, not at
  their exact limits. Log growth alone never triggers a knowledge-page warning.
- [ ] AC-09: Review artifacts distinguish authored contradiction/negative-claim
  analysis from structural findings. Embedded command text is never executed;
  no-match receipts never become unrestricted absence proofs.
- [ ] AC-10: A query starts with at most five selected knowledge pages; expansion
  records a reason and preserves gaps when the default fifteen-page scope is
  insufficient. Existing evidence calls remain compatible.
- [ ] AC-11: Verification never sets lifecycle, confidence, `evidence_basis`, or
  `human_reviewed`; status separates record currency, periodic review age and
  human acceptance.
- [ ] AC-12: Runtime help, router modules, command contract, templates, package
  documentation and relevant helper tests agree for every implemented stage.

Future validation should use temporary Git repositories with controlled commits
and dates, targeted helper tests, transaction fault injection and package checks.
Helper tests live under `skills/project-wiki/tests/`; implementation validation
must also follow the checks in `AGENTS.md`. The packaged payload excludes tests.
This specification update changed documentation only; it did not run helper
tests or claim runtime validation.

## Decisions and remaining limits

The first version verifies explicit local tracked file scopes only. Remote source
refresh, directory/glob sources, claim-level dependency graphs and execution of
negative-claim checks require separate specifications if demonstrated needs
justify them. The five/fifteen query limits and 200/400 line budgets are initial
fixed product defaults, not established performance measurements. The integrity
of a structured review receipt does not establish the truth of its conclusions.
