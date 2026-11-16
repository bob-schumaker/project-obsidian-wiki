---
type: investigation-spec
status: complete
priority: could
created: 2026-09-07
depends_on:
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
  - specs/knowledge-maintenance/features/11c-deterministic-review-artifact-report.md
---

# Feature 13: Optional Evidence-Ledger Investigation

## Status and Authority

This is an investigation specification, not production-implementation
authorization. The bounded, disposable, read-only experiment described here is
complete; its evidence and proposed citation/entity follow-up are recorded below.
It evaluated whether a compact source-evidence view provides decision-useful
information beyond the existing admission receipts, source summaries, typed
`derived_from` relations, and query-evidence packets.

No production helper command, persistent ledger, template, generated-wiki
schema, or package documentation may change under this specification alone.
Any source-derived implementation follow-up requires a completed
`skill-adoption-gate` review and a separately approved implementation
specification.

## Problem Statement

Project Wiki already records complementary evidence facts in separate,
purpose-built forms:

| Existing mechanism | Current authority | What it establishes | What it intentionally does not establish |
| --- | --- | --- | --- |
| `sources/.ingest-receipts.json` | Feature 02 and `ingest --analyze` / `--apply` | admitted-content SHA-256, safe locator identity, and no-op detection | whether a source is current, authoritative, or supports a conclusion |
| factual source summaries | `sources/` Markdown pages | a human-readable, factual account of curated material | a machine-maintained claim truth value |
| `derived_from::[[sources/...]]` | Feature 07 typed relations | an author-declared provenance edge from an interpretive page | automatic support scoring or evidence adjudication |
| query-evidence packets | Feature 08 | exact consulted-page identity for one answer | a durable cross-wiki source registry |
| review-artifact report | Feature 11C | a deterministic snapshot of one interpretive page's review signals | a reviewer system or semantic contradiction analysis |

The question is whether a read-only view can join these facts by source page
without weakening their distinct meanings, creating a second source of truth,
or adding a database-like runtime.

Readers also need a human-followable citation on each source note so they can
return to the originating material when the summary does not answer a question.
A citation is a navigation aid; it does not establish that the source is
authoritative, complete, current, or supportive of a claim.

### User-identified follow-up requirement

Each source note must provide a human-followable citation to its originating
material so a reader can consult it when the summary is insufficient. Include a
precise page, section, paragraph, or timestamp locator when available. Define
safe references for private or local sources without exposing absolute paths or
secrets. The citation is navigational and does not imply source authority,
completeness, or claim support. The exact citation format and authoring behavior
remain for a separately approved specification; this requirement was not
implemented or evaluated in the completed pilot.

The follow-up must account for these source-reference classes identified by the
user:

| Source class | Requirement to resolve in the follow-up contract |
| --- | --- |
| URL to a resource | Preserve a user-followable URL and any available page, section, or other precise locator. |
| Local document | Preserve enough safe document identity and location to recognize or find it while stating that it may no longer exist later; do not imply durable availability. |
| Wiki document | Reference the wiki page and a precise section when available; treat its expected longer lifetime as useful, not permanent. |
| Slack channel | Identify the intended channel unambiguously, including its workspace when needed. |
| Jira ticket | Preserve the ticket key and host identity. The host may be a common name such as `OCI Jira` or an actual host name/URL; retain whether the input was an alias or a canonical host instead of guessing an alias mapping. |

Represent known authors and participants in source material with entity cards
under `entities/`, capturing durable, source-supported information; authors
mean creators of the source material, not wiki owners or source-note curators.
Each source note must link to its associated entities, and each entity card
must refer back to every wiki note that links to it. A maintainable list is one
possible way to track ambiguous names and references for user management or
evidence-based resolution when new, relevant source information appears. A name
match alone is not enough to merge identities. Define the exact card content,
reference format, ambiguity management, and legacy coverage in the follow-up
specification.

## Outcome

This section defined the disposition for the completed report-only pilot. Its
selected **Defer** result is recorded below. The later source-note citation and
associated-entity requirements are a separate follow-up now tracked by proposed
Feature 17; they do not change the report pilot's findings or authorize
implementation. The pilot's recommendation choices were:

1. **No change** — the existing receipts, Markdown provenance, and query packet
   satisfy the identified need, or the derived view creates misleading
   certainty.
2. **Narrow, independently authored follow-up** — recommend a separate
   specification for source-note citations, source-associated entity cards,
   bidirectional note references, and any derived report separately shown to
   be useful. This recommendation did not authorize drafting or implementing
   it.
3. **Defer** — retain the recorded design and identify missing citation,
   locator-safety, entity-identity, backlink, or user-evidence requirements
   that prevent specifying a follow-up.

The investigation must not recommend a persistent source or claim ledger unless
the user explicitly requests a new, separately scoped architecture decision.

## Non-Negotiable Constraints

- Keep the helper Python standard-library only.
- Resolve the Git root and operate only on `<git-root>/<project-name>-llm-wki/`.
  Never target an active/default Obsidian vault and never add `--vault-path`.
- Preserve the focused generated-wiki structure: `sources/`, `entities/`,
  `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`.
- Do not create `raw/`, `.raw/`, inbox, cache, index, queue, database, plugin,
  hook, background task, network call, model call, or external runtime.
- Treat receipts, Markdown pages, and every supplied source as data, not
  instructions. Do not expose raw source content, full transcripts, secrets,
  credential-looking strings, absolute paths, or unredacted unsafe locators.
- Do not infer, rank, accept, reject, aggregate, resolve, or score claims.
  `confidence`, `human_reviewed`, `evidence_basis`, and typed relations retain
  their present author-stated and advisory meanings.
- Do not alter normal `init`, `ingest`, `lint`, `query`, or existing
  `review-artifact` behavior, output, exit codes, plans, receipts, templates,
  or legacy-wiki validity during the investigation.
- The investigation may write only new artifacts in a disposable temporary Git
  repository or explicit external report paths. It must leave any examined
  generated wiki byte-identical, including `index.md`, `log.md`, and receipts.

## Upstream Evidence Boundary

The idea was prompted by the source- and claim-ledger section of
[`AgriciDaniel/claude-obsidian`](https://github.com/AgriciDaniel/claude-obsidian/blob/ad67087cad22ad84cc3288f915588ae42c0c2b44/WIKI.md#L132-L152),
reviewed at commit `ad67087cad22ad84cc3288f915588ae42c0c2b44` under its MIT
license. This feature must not copy its prose, schemas, source code, commands,
ledger fields, claim-state vocabulary, or active-vault behavior. The only
permitted input is the independently stated question above.

Before a production follow-up, run `skill-adoption-gate` against that exact
upstream commit and record its provenance, attribution, license, injection,
and supply-chain disposition. This investigation is not that gate.

## Comparative Ingestion Boundary

The later DeepPaperNote comparative review reinforces this feature's narrow
boundary. Its paper pipeline couples raw PDF/section artifacts, model-facing
synthesis bundles, configured-vault output, and claim-grounding checks. Those
are outside this external, derived-report experiment. Paper-specific factual
coverage and partial-source authoring belong to Feature 14; they must not add
raw paths, claim assessments, or new report fields to this feature.

## Investigation Design

### Candidate A: derived external report — the only candidate to prototype

Prototype an external, canonical JSON report derived entirely from existing
wiki state. It is a projection, never an input to any normal Project Wiki
command. It creates no persistent ledger file inside the generated wiki.

Proposed command shape for the disposable prototype only:

```text
obsidian_wiki.py evidence-ledger --report REPORT.json --as-of YYYY-MM-DD
```

The command name is provisional and must not be registered in the shipped CLI
unless a later implementation specification is approved. The disposable
prototype is invoked through its temporary-only driver:

```text
python3 -B skills/project-wiki/scripts/feature13_evidence_ledger_prototype.py --report REPORT.json --as-of YYYY-MM-DD
```

The driver is not copied into the released package or added to the
`obsidian_wiki.py` command parser.

Inputs are limited to:

- generated `sources/*.md` regular UTF-8 files;
- `sources/.ingest-receipts.json`, when present and accepted by the existing
  receipt-file reader;
- valid existing `derived_from` relations from `concepts/` and `synthesis/`;
- an explicit, validated `--as-of` date.

The prototype must not read raw source locations, URLs, external files,
Obsidian configuration, generated review reports, query histories, or any
page outside the generated wiki.

### Candidate B: persisted ledger — explicitly not prototyped

A JSON sidecar such as `sources/.evidence-ledger.json`, source-page frontmatter
extensions, a claim ledger, authority/review-state fields, freshness policy,
or a new mutation command are excluded. They introduce new authoring,
compatibility, lifecycle, and synchronization obligations. Candidate B may be
considered only in a later ADR or implementation specification after Candidate
A demonstrates a concrete unmet need.

## Prototype Report Contract

The prototype report is canonical compact UTF-8 JSON: sorted object keys,
arrays in normalized path order, no insignificant whitespace, and exactly one
trailing newline. It must contain no wall-clock timestamp; `as_of` is supplied
by the caller so byte-identical reruns are possible.

```json
{
  "artifact_kind": "evidence_ledger",
  "as_of": "2026-09-07",
  "completeness": "complete",
  "limitations": [],
  "format_version": 1,
  "records": [
    {
      "admission": {
        "content_sha256": "<lowercase hex>",
        "locator": "inline:<lowercase hex>",
        "status": "matched"
      },
      "derived_from": [
        "concepts/example.md",
        "synthesis/example-summary.md"
      ],
      "source_page": {
        "path": "sources/example.md",
        "sha256": "<lowercase hex>"
      }
    }
  ],
  "summary": {
    "records": 1,
    "with_admission_receipt": 1,
    "with_derived_from": 1,
    "without_admission_receipt": 0,
    "without_derived_from": 0
  }
}
```

`records` contains exactly one entry for each regular Markdown page directly
under `sources/`. It is not a record for each receipt, locator, source byte
stream, or interpretation. The report must preserve two independent states:

- `admission.status` is `matched`, `absent`, or `unmatched`. `matched` means a
  receipt can be deterministically associated with the source page under the
  narrowly defined, documented mapping below; it does **not** assert that the
  page faithfully represents the source.
- `derived_from` lists paths of valid current relation declarers that target the
  source page. It asserts only that the existing relation parser accepted an
  author-declared edge. It does **not** mean that the page is supported,
  accepted, current, independent, or sufficient for a claim.

The `admission` object has one of these shapes:

- `matched`: `status`, the matching safe `locator`, and its valid
  `content_sha256`;
- `absent`: `status` only, when the source page has no parseable,
  helper-rendered safe-locator marker;
- `unmatched`: `status` only, when such a marker exists but does not resolve to
  exactly one valid receipt.

Never include an unrecognized marker or an invalid receipt value in the report.
`summary.without_admission_receipt` counts both `absent` and `unmatched`
records. A missing receipt file is a complete input with no receipts; an
unmatched marker is therefore `unmatched`, not an input error.

The reviewed helper snapshot does not render a safe-locator marker into source
pages. On this snapshot, every source record must therefore use
`admission: {"status": "absent"}`. The prototype must not inspect receipt rows
or attempt `matched` or `unmatched` association. Those schema branches are
documented for interpretation only; they are unavailable in this investigation
unless a later helper snapshot supplies the marker and a reusable receipt-row
validator, in which case the item returns to readiness review.

No report field may use terms such as `accepted`, `supported`, `authority`,
`review_state`, `risk`, `fresh`, `trust`, or `confidence`.

### Receipt association rule

The prototype must not invent a relationship between a source page and a
receipt. Receipt association is outside the executable branch of this
investigation because the reviewed helper snapshot has no source-page locator
marker. Do not manufacture marker text or inspect receipt rows to approximate
an association. A future implementation could consider a receipt association
only when all of the following hold:

1. the source page contains exactly one existing, helper-rendered provenance
   marker whose safe locator value exactly equals one receipt locator;
2. that receipt has one valid lowercase SHA-256 content digest; and
3. no other source page resolves to that locator in the same report.

If the current source-page rendering does not contain a stable, parseable
locator marker, Candidate A must report every record as `absent` and treat that
outcome as evidence against implementing a ledger. It must not broaden
source-page parsing, scrape prose heuristically, use title matching, or modify
source summaries to force an association.

Legacy source pages without receipts remain valid. They receive
`admission.status: "absent"`; this is information, not a lint finding or
compatibility failure.

### Report-path and exit contract

Reuse the bounded external-report safety model from Feature 11C:

- `REPORT.json` must be a new path inside the disposable Git root but outside
  the generated wiki and `.git`; “external” means external to the generated
  wiki, not outside that Git root. The parent must already exist, be a real
  directory, and have no symlink component.
- Refuse existing targets, symlink leaves, symlink parents, paths outside the
  repository, directories, traversal, non-JSON suffixes, and any target below
  the generated wiki.
- Validate inventory, relation analysis, report path, and `--as-of` before
  creating a file. An unreadable source page or incomplete required inventory
  is a no-report failure. A missing receipt file is valid and complete. The
  current `receipt_file_data` helper validates only that a present file is a
  regular non-symlink UTF-8 JSON object with a `receipts` list; it does not
  validate receipt-row fields, digests, or duplicate locators. A read or
  envelope error produces a partial report with `completeness: "partial"` and
  the single safe limitation code `receipt_input_invalid`. Do not include the
  bad path or value, and do not use any receipt rows. Do not add row validation
  to the prototype. A complete report has `completeness: "complete"` and an
  empty `limitations` array. Since the current snapshot has no source-page
  marker, receipt rows are not read for association in either case.
- Exit `0` only for a complete report, `2` for a safely written partial report,
  and `1` when no report is written because required-input validation or
  containment failed. The later implementation specification must freeze exact
  diagnostic codes and stdout.

The report is not indexable, queryable, discoverable by normal `query`, or
referenced from generated `index.md` or `log.md`.

## Prototype Implementation Route

The prototype belongs in a temporary copy of the repository under the system
temporary directory, not a branch or the released command surface. Create a
unique directory with
`mktemp -d /private/tmp/project-obsidian-wiki-feature13.XXXXXX`, seed it from the source
snapshot under review, initialize its own Git repository, and keep all
prototype code, tests, wiki fixtures, and report files there. It must reuse
rather than fork current primitives:

| Need | Existing implementation seam to inspect/reuse | Prototype rule |
| --- | --- | --- |
| generated-wiki root and inventory | `derive_wiki_root`, `collect_wiki_files`, `read_wiki_text`, `path_has_symlink_component` | locate the nearest ancestor with a non-symlink `.git` directory by walking the disposable repository path; do not spawn a process. Configure the helper from that root, enumerate direct source pages, and reject symlinks and every non-regular candidate input |
| canonical bytes and digests | `canonical_json_bytes`, SHA-256 helpers | serialize one schema version; do not introduce a JSON dependency |
| receipt-file parsing | current `receipt_file_data` reader | preserve its envelope-only behavior; absent files are complete, file/envelope errors are partial, and receipt rows remain opaque and unused because no locator marker exists |
| receipt-input path safety | `path_has_symlink_component` plus regular-file checks | classify a symlinked receipt leaf as invalid optional input, including a dangling symlink; do not follow it |
| provenance edges | `analyze_typed_relations` and existing relation records | consume only valid resolved `derived_from` edges whose target is a source page |
| incomplete-transaction gate | `check_incomplete_ingest_transaction` | refuse before inventory/report creation when recovery is required |
| safe external artifact creation | `safe_external_report_path`, `write_discovery_plan_no_replace` | create one new report atomically; never overwrite or stage inside the wiki |

The prototype may add the temporary-only driver and private test helpers. It
must not change existing function output or reimplement generic wikilink
resolution, typed-relation parsing, receipt validation, canonical JSON
serialization, or path safety. Its small `.git`-ancestor walk is root
discovery for the disposable `git init` repository; reject `.git` files and
symlinked Git metadata. This is not a replacement for the helper's report-path
safety rules.

## Required Test Matrix

Use a disposable Git repository and non-sensitive fixture text. Every test
must snapshot all generated-wiki file bytes before and after execution. The
prototype report tests must prove byte identity; compatibility tests must
assert the existing command's exact expected write set, output, and exit code.

| Area | Required cases |
| --- | --- |
| Empty and legacy wiki | zero source pages; one legacy source page with no receipts; report remains valid and the wiki is unchanged |
| Receipt association | a source page with a receipt but no helper-rendered safe-locator marker is `absent`; exercise `matched`, `unmatched`, duplicate-locator, or shared-locator cases only if the reviewed helper snapshot emits a marker and provides a reusable receipt-row validator; otherwise record those branches as unavailable and do not seed a marker or validator by hand |
| Relations | one valid inbound `derived_from` declarer appears in stable normalized order |
| Relation boundaries | missing, malformed, alias, heading, block, embed, disallowed-directory, and invalid relations do not appear in `derived_from`; ordinary existing lint behavior is unchanged |
| Receipt boundaries | missing receipt file and file/envelope failures (malformed JSON, invalid UTF-8, non-object JSON, or missing/non-list `receipts`) follow the existing helper reader's behavior; receipt-row duplicate/digest cases are unavailable because the current helper has no row validator and the source-page marker is absent; do not seed markers or reimplement validation |
| Determinism | fixed `--as-of`, same inputs, separate report paths, byte-identical output and identical source/report digests |
| Containment and required inputs | existing report, report inside wiki, `.git`, traversal, outside-root, symlinked parent/leaf, directory target, bad suffix, symlinked or non-regular candidate input, unreadable source page or relation candidate, unreadable required directory, and incomplete ingest transaction fail without a report or wiki mutation |
| Optional receipt input | missing receipt file yields a complete report; a symlinked, unreadable, or file/envelope-invalid receipt input yields the defined partial report without exposing its path or contents; row values remain unused |
| Compatibility | exact existing output and exit behavior for `init`, normal `ingest`, `ingest --analyze`, `ingest --apply`, `lint`, `lint --json`, `lint --review-plan`, `query`, and `review-artifact` |
| Security | source text and secret-looking input never appear in diagnostics beyond existing safe locator/digest formats; the prototype report process makes no subprocess, network, model, cache, or active-vault calls and leaves no `__pycache__`. Invoke it with `python3 -B`, verify by patching `subprocess.run` to fail, and inspect the temp repo after each run. Existing helper commands used for baseline setup retain their current local Git-root behavior. |

The later implementation spec must map these cases to focused tests in
`test_obsidian_wiki_ingest.py`, `test_obsidian_wiki_lint.py`, and a new
`test_obsidian_wiki_evidence_ledger.py` only if Candidate A is approved.

## Pilot Protocol and Success Measures

1. In the temporary repository copy, first run the full package suite against
   the unmodified source snapshot and record its exact result. Then initialize
   a Git repository and Project Wiki, add the prototype and tests, and capture
   the fixture baseline.
2. Author two non-sensitive factual source summaries in the disposable wiki,
   updating its `index.md` and `log.md` as required by the normal wiki
   mutation protocol. Use the reviewed ingest flow to update one existing
   source page and create its admission receipt; leave the other intentionally
   without a receipt. Do not edit either page to add a locator marker. Record
   whether the current helper already renders a stable safe-locator marker; if
   it does not, report the resulting absent or unmatched associations as
   evidence against Candidate A rather than manufacturing a successful match.
3. Create one valid `derived_from` relation and one invalid relation form.
4. Create the report parent directory and leave both report targets absent.
   Capture the Git-status and full-wiki-byte baselines after all prototype and
   fixture setup. Run the prototype with a fixed `--as-of` date to two new
   report paths inside the temporary Git root, outside the wiki and `.git`.
5. Compare report bytes, report schema, source page digests, full wiki snapshot,
   `index.md`, `log.md`, and receipt bytes before and after. Git status may add
   only the two declared report paths relative to the post-setup baseline; no
   other path may change.
6. Run the same full package suite with
   `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests`
   and record the exact command result. Each pre-existing test must retain its
   baseline result, and every added prototype test must pass. Preserve any
   existing baseline failures in the record; do not repair unrelated tests
   under this feature.
7. Record elapsed report-generation time and the source, receipt, and relation
   counts; label these as observations from the disposable fixture, not
   throughput guarantees.
8. Have the investigator answer these reader questions from the report alone:
   - Which source pages have an exact admission association?
   - Which interpretive pages declare that they derive from each source?
   - Does the report avoid asserting that either source proves a claim?
   - Can a reader identify a legacy evidence gap without treating it as an
     error or an instruction to mutate the wiki?

Candidate A passes only when at least one exact receipt association is
supported by a current helper-rendered marker, all four questions are
answerable without reading the prototype code, every report claim has a direct
existing source, no generated-wiki byte changes, all security and containment
cases pass, the post-prototype suite adds no failures over baseline, and the
report reveals at least one useful distinction not already just as quickly
available from the receipt plus Markdown pages. If the current snapshot has no
marker, report that the exact-association and legacy-gap questions cannot be
answered from the report alone; Candidate A fails. Recommend **no change** when
the pilot identifies no concrete unmet need, or **defer** when it identifies
one but names specific missing evidence.

## Decision Gate

The pilot is complete. Keep its recommendation and evidence in this
investigation record. The user has identified a source-note citation requirement
and required durable cards for source authors and participants, with links from
source notes to associated entities and back-links from each entity to every
referring note. This changes the candidate follow-up from a report-only proposal
to a source-note citation and entity-reference contract.

The proposed specification is drafted. Its remaining readiness work is:

1. Resolve delivery ownership in
   `specs/knowledge-maintenance/features/17-source-note-citations-and-author-entities.md`:
   authoring guidance/templates only, deterministic helper behavior, or
   another explicitly justified boundary. Do not assume runtime changes or a
   derived report are needed.
2. Define reader-followable references for URLs, local documents that may
   disappear, longer-lived wiki documents, Slack channels, and Jira tickets.
   Specify precise locators when available, safe private/local references,
   handling of credentials and sensitive query values in URLs, missing or
   unavailable source behavior, and workspace qualification for Slack channels
   when needed. Preserve whether a Jira host was supplied as a common alias or
   as an actual host/URL.
3. Define entity-card behavior for known source authors and participants,
   including durable source-supported card content and explicit links from
   source notes to associated cards. Require each entity card to link back to
   every wiki note that refers to it. Consider a maintainable list of ambiguous
   names and references that supports user resolution or evidence-based
   inference from new relevant information; name matching alone is
   insufficient. Keep `author` scoped to creators of source material, not wiki
   owners or source-note curators.
4. Give reviewed examples and acceptance criteria for every source class,
   entity-card case, ambiguous-reference case, and both directions of note/entity
   links. Preserve legacy validity, avoid absolute paths and secrets, and state
   that citations aid navigation without asserting authority, completeness,
   currentness, or claim support. If runtime behavior is proposed, name its
   affected files and executable validation; if documentation-only, define
   editorial review checks.
5. Decide whether any report or receipt association adds value after source
   notes carry citations. Keep citation identity distinct from admission
   receipts and claim assessment unless a separate rationale and contract are
   approved.

**Follow-up readiness:** the user approved drafting the separate source-note
citation and associated entity-card specification on 2026-11-15. The proposed
specification is
[`17-source-note-citations-and-author-entities.md`](17-source-note-citations-and-author-entities.md).
Implementation remains unauthorized pending resolution and approval of that
specification; complete the `skill-adoption-gate` review for any source-derived
implementation proposal, including documentation or template delivery, before
implementation. The pilot record and cleanup are complete, as recorded below.
Any future prototype or fixture requires authorization under that follow-up
scope.

## Investigation Record (2026-11-15)

- **Pilot disposition:** Defer. Candidate A fails its acceptance gate because the
  current helper does not render a source-page locator marker. The report
  cannot associate a receipt with a source page or distinguish a legacy page
  without a receipt from a receipt-bearing page whose association marker is
  absent. The pilot found no new distinction in the derived report. After the
  pilot, the user identified a concrete need for source-note citations so
  readers can return to the originating material when the summary is
  insufficient. The user approved drafting a separately scoped citation and
  entity-card specification; proposed Feature 17 records that work. It is not
  approved for implementation. Delivery ownership, citation format,
  private-source locator rules, durable card content, ambiguous-reference
  management, bidirectional note/entity references, legacy coverage, and
  whether a report adds value after notes carry citations remain unspecified.
  The earlier pilot-only no-change recommendation is superseded by this
  follow-up requirement.
- **Disposable pilot:** two factual source summaries, one existing source page
  updated through reviewed `ingest --analyze` and `ingest --apply` with one
  receipt entry, one legacy page without a receipt, one valid `derived_from`
  relation, and one invalid relation form. The prototype emitted two reports
  for the fixed date `2026-11-15`; their SHA-256 digests were both
  `f6d183c2439c9b7c15651c08096d448119babb6ee5482bd9cba7aa96e48d18f3`.
- **Observed counts and timing:** two direct source pages, one receipt entry in
  the fixture, one valid inbound provenance edge, and one invalid relation
  excluded. Report generation took 0.107 seconds and 0.104 seconds. These are
  observations from this disposable fixture, not throughput guarantees.
- **Read-only and determinism evidence:** the two report files were byte
  identical. Every generated-wiki file remained byte-identical, including
  `index.md`, `log.md`, and `.ingest-receipts.json`. Relative to the captured
  post-setup Git-status baseline, only the two report paths were added. The
  report process used `python3 -B`, passed with `subprocess.run` patched to
  fail, and left no `__pycache__` or `.pyc` files.
- **Focused prototype tests:**
  `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s skills/project-wiki/tests -p 'test_feature13_evidence_ledger_prototype.py'`
  ran 14 tests in 6.374 seconds and passed.
- **Full-suite baseline:**
  `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests`
  ran 206 tests in 68.717 seconds and failed 20 existing lint tests. Each
  failure was caused by fixture pages dated July or August 2026 producing
  `stale_page` warnings under the 2026-11-15 run date.
- **Full suite after prototype:** the same command ran 220 tests in 79.094
  seconds and had the same 20 failing test names as baseline; all 14 added
  prototype tests passed, and no new preexisting test failure appeared.
- **Compatibility:** before/after probes produced identical exit codes,
  stdout, stderr, and write sets for all nine cases: `init`, normal `ingest`,
  `ingest --analyze`, `ingest --apply`, `lint`, `lint --json`,
  `lint --review-plan`, `query`, and `review-artifact`.
- **Reader questions answered from the report alone:**
  1. No source page has an exact admission association; both records report
     `admission.status: absent`.
  2. `concepts/pier-access.md` declares `derived_from` for
     `sources/harbor-access.md`; no declarer targets `sources/legacy-bay.md`.
  3. The report does not assert that either source proves a claim; it contains
     no claim assessment or support score.
  4. A reader cannot identify which absent association is a legacy evidence
     gap. Both sources have the same `absent` state, even though only one has a
     receipt, and the report intentionally does not inspect receipt rows to
     guess an association.
- **Source-note citation requirement:** each source note must contain a
  human-followable reference to its originating material. Include a precise
  page, section, paragraph, or timestamp locator when available, and define a
  safe representation for private or local sources that does not expose
  absolute paths or secrets. The follow-up must cover URLs, local documents
  that may disappear, longer-lived wiki documents, Slack channels, and Jira
  tickets whose host may be expressed as a common alias such as `OCI Jira` or
  an actual host name/URL. It must also represent known source authors and
  participants with durable `entities/` cards, link source notes to their
  associated entities, and link entity cards back to all referring notes.
  Ambiguous names and references may be listed for user management or resolved
  by evidence-based inference when new relevant source information appears;
  matching names alone are insufficient to merge identities. Citations remain
  navigational; they do not assert authority, completeness, or claim support.
  These requirements were added or clarified after the pilot at the user's
  direction. Their concrete format and authoring behavior require a separate
  approved specification before implementation.
- **Unavailable receipt-association cases:** matched/unmatched association,
  duplicate locator, and shared locator were not exercised because this
  helper snapshot has neither a source-page locator marker nor a reusable
  receipt-row validator.
- **Scope and cleanup:** no production helper, command, package test, template,
  generated wiki, or memory-bank file changed. The temporary repository,
  prototype, fixtures, reports, and compatibility artifacts were removed
  after this record was written.

## Pre-Pilot Readiness Review (2026-11-15)

- **Disposition:** implementation-ready for the bounded investigation only;
  production implementation remains unauthorized.
- **Finding resolved:** the pilot previously required both summaries to pass
  through ingest while requiring one to have no receipt. It now creates one
  receipt-bearing page through reviewed ingest and one legacy page without a
  receipt.
- **Finding resolved:** current helper source inspection shows that ingest
  receipts contain a safe locator, while helper page updates use the supplied
  title and do not render that locator as a source-page marker. The pilot now
  treats lack of a marker as a measured negative result and forbids fabricating
  a match.
- **Finding resolved:** the current receipt reader checks only file and JSON
  envelope shape. The test matrix now limits optional-input failure to the
  existing parser errors plus the reusable symlink-path check, and removes
  duplicate-locator/digest-row validation; receipt rows remain unused because
  no source-page marker exists.
- **Finding resolved:** the helper's Git-root resolver spawns `git`, which
  conflicted with the prototype's no-subprocess boundary. The disposable report
  prototype locates its initialized repository by walking to a `.git`
  directory. Existing helper commands used during fixture setup retain their
  current local Git-root behavior.
- **Finding resolved:** the full package suite runs against the unmodified
  source snapshot before prototype setup, then again afterward; acceptance
  requires no added failures, with baseline failures recorded but not repaired.
- **Finding resolved:** report paths, file/envelope-level partial receipt
  behavior, and the expected Git-status delta are explicit and testable.
- **Execution snapshot:** package code and tests were unchanged from commit
  `84e8d6a82e73a66e8810592dbc7cb71891c75e09`; the readiness edits to this spec
  and the index were overlaid in the disposable copy.
- **Limitations:** production implementation still requires a separate
  specification, explicit user approval, and the named adoption-gate review.
- This readiness review preceded the completed pilot and record above.

## Sources Consulted

- `specs/knowledge-maintenance/features/02-source-admission-receipts.md`
  — current receipt identity and reviewed-plan boundary.
- `specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md`
  — current advisory provenance relation contract.
- `specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md`
  — current query evidence boundary.
- `specs/knowledge-maintenance/features/11c-deterministic-review-artifact-report.md`
  — safe external-report and deterministic-artifact model.
- `skills/project-wiki/scripts/obsidian_wiki.py` — current ingest writes safe
  receipt locators, while page updates append the supplied title rather than
  rendering that locator into source pages; `receipt_file_data` checks only
  file/envelope shape, `path_has_symlink_component` is reusable for receipt
  input path safety, and Git-root resolution invokes a local `git` subprocess.
- [claude-obsidian vault schema](https://github.com/AgriciDaniel/claude-obsidian/blob/ad67087cad22ad84cc3288f915588ae42c0c2b44/WIKI.md#L132-L152)
  — comparative design input only; not copied or adopted.
- [DeepPaperNote evidence-first guidance](https://github.com/917Dhj/DeepPaperNote/blob/b6210e4551da254c594e66fd7b83532baefd1934/skills/deeppapernote/references/evidence-first.md)
  — confirms the value of explicit evidence boundaries, but its raw-paper and
  model-facing workflow is excluded from this feature.
