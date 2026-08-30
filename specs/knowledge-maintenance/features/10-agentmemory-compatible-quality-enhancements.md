---
type: implementation-spec
status: complete
priority: should
created: 2026-08-16
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
---

# Feature 10: Agentmemory-Compatible Quality Enhancements

## Objective

Adopt four compatible lessons from the local `agentmemory` comparative review:

1. make freshness detection use the package's canonical `date_updated`
   metadata;
2. measure index-first query-packet quality with a small, offline regression
   corpus;
3. provide an opt-in, source-grounded `quality_contract: v2` for interpretive
   pages; and
4. produce a deterministic, read-only review queue from existing structural
   health signals.

The result improves review prioritization and regression confidence without
turning the generated wiki into runtime agent memory.

## Comparative Finding

`agentmemory` maintains runtime memories with source identifiers, confidence,
reinforcement/access tracking, retention scores, automatic consolidation, and
benchmark corpora. Its evaluation discipline and source linkage are useful
here. Its daemon, SQLite state, hooks, automatic capture, embeddings, and
retention eviction are not: Project Obsidian Wiki intentionally stores curated,
repo-local knowledge pages rather than an agent's live session state.

The review found a concrete inconsistency in the current package: generated
templates and the public skill contract require `date_updated`, while stale-page
lint reads only legacy `updated` metadata. Consequently, the normal scaffold
does not participate in stale-page detection.

## Scope

### 1. Canonical freshness metadata

Make `date_updated: YYYY-MM-DD` the canonical freshness input. Extend the
existing stale-date parser to inspect only the closed top-of-file frontmatter
block. A canonical key attempt matches
`^[ \t]*date_updated(?:[ \t]*(?::|=|$))`; a valid canonical scalar matches
`^date_updated:[ \t]*YYYY-MM-DD[ \t]*$` and its value must be a valid
calendar date. Thus indentation, whitespace before the colon, `=`, a bare key,
quotes, comments, and extra value text are invalid attempts. If there is
exactly one valid canonical scalar, use it and ignore every `updated` field.
If no canonical key attempt exists, fall back to exactly one valid legacy
`updated` scalar under the analogous rules. If any canonical attempt is blank,
malformed, calendar-invalid, or duplicated, produce no freshness date and do
not fall back to `updated`; an invalid or duplicate sole legacy field likewise
produces no freshness date. Other frontmatter lines are ignored. This retains
the current non-blocking behavior; no migration diagnostic, new metadata
schema, or frontmatter language is introduced.

Feature 08 evidence receipts remain unchanged: they continue to expose their
literal singleton `date_updated` value or `null` under their existing narrow
rule. Freshness lint does not change that evidence-packet JSON schema.

The stale-page remediation text must name `date_updated`, and the checker must
remain read-only. Updating a date remains an authorized wiki mutation only
after a human or agent has actually reviewed the page against its evidence and
the repository.

### 2. Offline query-packet evaluation corpus

Extend the existing query unit tests and the existing disposable fixture page
with a compact table of regression cases. Cover index-link order and duplicate
suppression, the unchanged not-covered template, evidence descriptor identity,
invalid evidence targets, and byte-identical read-only behavior. Keep expected
values in test code, as Feature 08 already requires.

This is a regression suite, not an LLM evaluator or a coverage classifier. It
does not invoke `--not-covered`, add a helper command, add a fixture schema or
runner, persist reports, call a model, or write a target wiki.

### 3. Opt-in source-grounded quality contract v2

Keep all existing `quality_contract: v1` pages valid and unchanged. Define an
additive `quality_contract: v2` for `concepts/` and `synthesis/` pages:

- Retain `confidence`, `human_reviewed`, exactly one `## Counter-arguments`,
  and exactly one `## Data gaps` section from v1.
- Add exactly one `evidence_basis` scalar: `direct`, `inference`, or
  `hypothesis`.
- For `direct` and `inference`, require one or more valid
  `derived_from::[[sources/...]]` relations in the existing canonical
  `## Relations` section. Each relation must resolve under Feature 07's
  existing rules and point directly to a source-summary page; indirect links
  through a concept or synthesis page do not satisfy v2 source grounding.
- For `hypothesis`, forbid a claim of direct support: no `derived_from`
  relation is required, `human_reviewed` must be `false`, and `confidence` may
  be only `low` or `uncertain`. A hypothesis may include valid
  `derived_from` relations as provenance context, but they do not alter its
  evidence basis or permit a higher confidence/review state.

V2 is valid only in `concepts/` and `synthesis/`. An explicit v2 declaration
elsewhere receives the advisory `quality_contract_v2_out_of_scope` finding;
unmarked pages remain unaffected.

A page is a v2 candidate when its initial top-of-file frontmatter region
(from the opening `---` through its closing delimiter, or through EOF when
unclosed) contains an exact unquoted `quality_contract: v2` scalar line. This
bounded candidate scan is used solely to surface v2 diagnostics; it never
interprets body text as frontmatter. A candidate must contain exactly one
`quality_contract` field and that field must be `quality_contract: v2`.
Duplicate v2 fields or any mixed v1/v2 declaration are invalid v2 metadata;
they run v2 checks only and never silently fall back to v1. Pages with no exact
v2 value retain their existing v1 or legacy behavior.

V2 findings are warnings and cumulative but deduplicated: each listed code can
occur at most once per page, while independent invalid rules produce separate
findings. Existing `missing_counter_arguments` and `missing_data_gaps` codes
continue to apply to v2 pages. The additional v2 codes are:

| Code | Applies when | Remediation |
| --- | --- | --- |
| `quality_contract_v2_out_of_scope` | A v2 declaration is outside `concepts/` or `synthesis/`. | Move the declaration to an interpretive page or remove it. |
| `invalid_quality_contract_v2` | A v2 candidate has an unclosed frontmatter block, duplicate/mixed `quality_contract` values, or a missing, duplicate, or invalid `confidence`, `human_reviewed`, or `evidence_basis` scalar. | Provide exactly one `quality_contract: v2` and one valid scalar for each required v2 field. |
| `missing_v2_source_provenance` | A direct/inference page has no resolved `derived_from` relation directly targeting `sources/`. | Add one or more canonical source-summary relations. |
| `invalid_v2_hypothesis_state` | A hypothesis is human reviewed or has confidence other than `low`/`uncertain`. | Keep it unreviewed and low/uncertain, or select the evidence basis that matches its support. |

Validation first emits `quality_contract_v2_out_of_scope` and
`invalid_quality_contract_v2` whenever their conditions apply. The
source-provenance and hypothesis-state checks run only for in-scope candidates
with exactly one valid scalar for every required v2 field. Thus an out-of-scope
or metadata-invalid page receives no secondary provenance/state finding, and
the checker never invents an evidence basis, confidence, or review state.

Feature 10 narrowly supersedes Feature 07's relation noninterference statement
only for this opt-in v2 advisory check. Relations on v1 or unmarked pages
retain every Feature 07 behavior and no relation changes query results, ranking,
visibility, lifecycle state, or prose.

V2 validation is advisory lint only. It must not calculate numeric confidence,
raise or lower confidence from reuse, alter query ranking, resolve
contradictions, create relations, or rewrite pages. Existing v1 creation and
ingest behavior remains the compatibility default; authors opt into v2 during
an otherwise authorized wiki mutation.

### 4. Read-only review plan

Add `obsidian-wiki lint --review-plan`, with equivalent JSON support through
the existing `--json` output mode. It uses the same current-day staleness
calculation as ordinary lint; tests control that existing clock dependency
locally rather than adding a public clock flag.

Plain `lint --json` remains exactly `{ "findings": [...] }`. With both
`--review-plan --json`, output is
`{ "findings": [...], "review_plan": { "items": [...] } }`.
Each item is `{ "path": "Wiki/...", "score": N, "components": [...] }`,
where each component is `{ "code": "...", "score": N, "action": "..." }`.
Text output keeps ordinary findings and then prints a `Review plan:` section;
`--quiet` suppresses only the no-issues banner, never an explicitly requested
plan. Each queue item includes a canonical wiki path, stable reason codes, a
fixed score, component score explanations, and a concise recommended action.
After ordinary text findings (or, when there are none, after the ordinary
no-issues banner unless `--quiet` is set), print one blank line and then:

```text
Review plan:
- Wiki/path.md | score: N
  - reason_code (+N): Literal table action.
```

Items and components use their required ordering. An empty plan instead prints
`- (no pages require review)`. There is no trailing prose; `--quiet` changes
only whether the ordinary no-issues banner appears before this section.

The first scoring policy uses only already deterministic structural signals:

| Signal | Score | Recommended action |
| --- | ---: | --- |
| `stale_date` — stale canonical or sole valid legacy date | 3 | Revalidate against current repository files and cited evidence. |
| `missing_repo_path` — one or more existing drift findings | 3 | Verify, update, or remove the stale path reference. |
| `superseded_by_relation` — one or more resolved inbound `supersedes` edges | 2 | Review the old page's replacement scope; preserve history. |
| `hypothesis_basis` — valid v2 hypothesis | 1 | Seek direct evidence or retain it explicitly as a low-confidence hypothesis. |
| `low_confidence` — valid v1/v2 low or uncertain confidence | 1 | Recheck evidence, counter-arguments, and data gaps. |

Each component is boolean per page: it appears and contributes at most once
regardless of duplicate paths, findings, or inbound relations. Components sort
by the table order; items sort by descending score then canonical path. A
resolved inbound relation remains eligible even when the existing relation
checker separately reports a cycle or multiple superseders. The helper must
share one validated typed-relation analysis between relation findings and review
planning, rather than inferring edges from findings alone.

The planner considers every readable generated Markdown page supplied to lint.
`low_confidence` requires valid v1 scalar metadata, or an in-scope v2 candidate
with valid required scalars and, for direct/inference, required resolved
direct-source provenance. `hypothesis_basis` requires that same valid in-scope
v2 state with `evidence_basis: hypothesis`. Missing `Counter-arguments` or
`Data gaps` sections do not suppress these metadata-derived components; their
findings remain independent. Out-of-scope or metadata-invalid v2 candidates
receive neither metadata-derived component. Freshness-derived components use
only the date-selection rule above.

Each item has a nonempty `components` array; `score` values are non-negative
JSON integers. Every component's `code`, `score`, and `action` must equal its
scoring-table row exactly, including the literal action text.

Scores add; ties sort by canonical wiki-relative path. The queue is a suggested
review order, not a retention score or truth judgement. It must not update
`date_updated`, write a review timestamp, alter `index.md` or `log.md`, hide
superseded pages, or delete/archive any page. Missing or malformed metadata
must not receive invented values or a review-plan component.

## Requirements

- [MUST] AM-001: Freshness lint reads canonical `date_updated` metadata from
  the existing frontmatter shape, uses the existing canonical calendar-date
  pattern, and detects dates older than the existing stale threshold.
- [MUST] AM-002: A sole valid legacy `updated` date remains readable as a
  compatibility fallback. Canonical `date_updated` wins when valid.
- [MUST] AM-003: All initialized templates continue to use `date_updated`;
  stale-lint remediation uses that same field name.
- [MUST] AM-004: Existing query unit tests gain compact non-sensitive regression
  cases for the declared packet/evidence behavior. They use no model, network,
  plugin, or target-repository writes and never evaluate coverage truth.
- [MUST] AM-005: V1 pages retain their current validity and helper behavior
  except for the Feature 10 freshness selection and stale detection defined in
  section 1. V2 checks apply only when a page explicitly declares
  `quality_contract: v2` as specified above.
- [MUST] AM-006: V2 validates `evidence_basis`, direct source-summary targets,
  scope, and its relationship to confidence, review status, and existing
  `derived_from` relations exactly as specified above. It remains advisory and
  does not infer semantic truth.
- [MUST] AM-007: `lint --review-plan` is read-only and opt-in. Plain `lint`
  preserves its JSON finding schema,
  rendering conventions, and exit semantics when the flag is absent, except
  for the new Feature 10 advisory findings on pages that trigger them.
- [MUST] AM-007a: Refactoring relation processing yields a pure immutable
  analysis result containing ordinary Feature 07 findings, a deduplicated
  collection of fully valid normalized `(source_path, predicate, target_path)`
  relations, and a deduplicated collection of fully resolved, non-self
  `(source_path, target_path)` `supersedes` edges. A relation with a parsing,
  containment, endpoint, missing-target, or self-link failure is absent from
  both valid collections. Resolved edges that receive only Feature 07 topology
  findings (`multiple_superseders` or `supersedes_cycle`) remain in the
  supersedes collection for review planning. Plain lint rendering and
  review-plan construction consume this same result;
  on fixtures that do not trigger Feature 10 rules, codes, messages,
  severities, multiplicity, sorted order, and exit behavior remain unchanged.
- [MUST] AM-008: Review-plan score components and JSON/text wire contract use
  only the declared table and ordering rules. They never consume query history,
  access counts, personal data, or raw source material.
- [MUST] AM-009: The helper remains Python standard-library only. Every
  operation remains repo-local and respects existing symlink, secret,
  transaction-recovery, index, and log boundaries.

## Acceptance Criteria

1. A newly initialized page bearing an old `date_updated` produces
   `stale_page`; a sole legacy `updated` date produces the same stale behavior.
   Evidence receipts keep their Feature 08 literal-date behavior.
2. The helper's stale tests use `date_updated` as the normal fixture form and
   retain a legacy `updated` fallback case without rewriting any test wiki.
3. Query unit tests cover the listed regression cases under the normal package
   unit-test command without introducing a fixture schema, evaluator, or
   coverage classification.
4. Valid v2 pages lint cleanly; each invalid v2 combination produces a stable
   advisory finding from the declared cumulative/deduplicated table. Equivalent
   v1 and legacy pages preserve their present lint result except for the
   Feature 10 freshness selection and stale detection defined in section 1.
5. A review-plan fixture demonstrates additive scoring, stable component/path
   ordering, all five signal reason codes, shared relation analysis, and
   byte-for-byte unchanged wiki files.
6. Plain `lint`, `query`, `ingest`, `init`, evidence receipts, typed
   relations, and incomplete-transaction behavior retain their existing test
   coverage and pass unchanged. An exact expected `lint --json` assertion for
   the existing Feature 07 topology fixture proves that the shared analysis
   refactor preserves ordinary findings and exit behavior.

## Explicit Non-Goals

- Numeric confidence, automatic reinforcement, access tracking, decay,
  retention scoring, eviction, archive/deletion, or automatic promotion of a
  hypothesis.
- Runtime memory servers, SQLite state, MCP tools, hooks, background jobs,
  cron, telemetry, session capture, or conversation-transcript storage.
- RAG, embeddings, vector databases, rerankers, semantic clustering,
  auto-generated concept candidates, LLM judging, or claim-truth evaluation.
- Automatic changes to a page's `date_updated`, confidence, review state,
  relations, index entry, log, or prose from lint or review planning.
- Required migration of existing `updated` or v1 pages, or an owned `raw/`
  directory in the generated wiki.

## Implementation Plan

1. Extend the existing stale-date parser to prefer `date_updated` and fall back
   to `updated`, using the existing date validation. Apply it to
   stale findings without changing Feature 08 evidence-packet parsing or schema.
2. Extend quality-contract lint dispatch to recognize v2 alongside v1 and emit
   the declared cumulative/deduplicated diagnostics. Reuse the Feature 07
   relation parser rather than introducing a second wikilink or provenance
   grammar.
3. Add `--review-plan` parser support, score
   assembly, text rendering, and the exact additive JSON data shape. Refactor
   typed-relation validation to yield one shared validated-relation analysis for
   ordinary findings and review planning; preserve all existing findings.
4. Extend the existing query tests and fixture page with the declared compact
   regression cases. Do not create a fixture format, runner, public helper
   subcommand, or reports in target wikis.
5. Update main and alias skill guidance plus the command-surface reference for
   canonical freshness, v2's opt-in boundary, and read-only review plans.
6. Add focused unit tests first, then run the full package suite and disposable
   repository smoke checks before proposing implementation completion.

## Expected File Boundaries

- `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`
- `skills/project-obsidian-wiki/SKILL.md`
- `skills/project-obsidian-wiki/references/command-surface.md`
- `skills/obsidian-wiki-lint/SKILL.md`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_lint.py`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_query.py`
- the existing query-evaluation fixture page when a regression needs it
- `specs/knowledge-maintenance/index.md` and this feature specification

## Validation Checklist

1. `git diff --check`
2. `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests`
3. `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help`
4. `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run`
5. Create a uniquely named temporary Git repository, initialize its wiki using
   the package helper, seed only non-sensitive fixture pages, and verify that
   `lint --review-plan` leaves every wiki file byte-identical.
6. Inspect the JSON output of plain `lint` and `lint --review-plan` to confirm
   that the former remains compatible and the latter adds only the documented
   review-plan data.

## Source Reference

The comparison source is the local checkout
`/Users/roschuma/Repos/github/agentmemory`, reviewed at commit `2973e4e` on
2026-08-16. Relevant reference artifacts are its offline evaluation guidance
(`eval/README.md`), source-linked lesson model (`src/functions/lessons.ts`),
retention scoring (`src/functions/retention.ts`), and completion digest flow
(`src/functions/crystallize.ts`). This feature adopts only the compatible
evaluation, provenance, and review-prioritization lessons described above.

## Approval Gate

The user approved this bounded implementation specification on 2026-08-16.
It authorizes only the helper, tests, guidance, and disposable-fixture work
defined above. It does not authorize migration of existing target wikis or any
work outside the stated scope and non-goals. Completion still requires the
defined validation, smoke checks, and a separate promotion-evidence update.
