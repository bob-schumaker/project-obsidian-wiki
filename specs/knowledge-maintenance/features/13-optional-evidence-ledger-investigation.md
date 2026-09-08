---
type: investigation-spec
status: proposed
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

This is an investigation specification, not implementation authorization. It
authorizes a bounded, disposable, read-only experiment that answers whether a
compact source-evidence view provides decision-useful information beyond the
existing admission receipts, source summaries, typed `derived_from` relations,
and query-evidence packets.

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

## Outcome

Deliver a recommendation backed by a disposable pilot. The recommendation must
choose exactly one disposition:

1. **No change** — the existing receipts, Markdown provenance, and query packet
   are sufficient or the derived view creates misleading certainty.
2. **Narrow, independently authored follow-up** — authorize one separate
   implementation specification for a read-only external evidence-ledger
   report.
3. **Defer** — retain the recorded design and name the missing scale, recall, or
   audit evidence that would justify revisiting it.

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
unless a later implementation specification is approved.

Inputs are limited to:

- generated `sources/*.md` regular UTF-8 files;
- `sources/.ingest-receipts.json`, when present and valid;
- valid existing `derived_from` relations from `concepts/` and `synthesis/`;
- existing source-page frontmatter only when it has already been authored;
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

No report field may use terms such as `accepted`, `supported`, `authority`,
`review_state`, `risk`, `fresh`, `trust`, or `confidence`.

### Receipt association rule

The prototype must not invent a relationship between a source page and a
receipt. A receipt is associated only when all of the following hold:

1. the source page contains exactly one existing, helper-rendered provenance
   marker whose safe locator value exactly equals one receipt locator;
2. that receipt has one valid lowercase SHA-256 content digest; and
3. no other source page resolves to that locator in the same report.

If the current source-page rendering does not contain a stable, parseable
locator marker, Candidate A must report every record as `absent` or `unmatched`
and treat that outcome as evidence against implementing a ledger. It must not
broaden source-page parsing, scrape prose heuristically, use title matching, or
modify source summaries to force an association.

Legacy source pages without receipts remain valid. They receive
`admission.status: "absent"`; this is information, not a lint finding or
compatibility failure.

### Report-path and exit contract

Reuse the bounded external-report safety model from Feature 11C:

- `REPORT.json` must be a new path inside the Git root but outside the generated
  wiki and `.git`; the parent must already exist, be a real directory, and have
  no symlink component.
- Refuse existing targets, symlink leaves, symlink parents, paths outside the
  repository, directories, traversal, non-JSON suffixes, and any target below
  the generated wiki.
- Validate all inputs, inventory, receipt syntax, relation analysis, report
  path, and `--as-of` before creating a file.
- Exit `0` only for a complete report, `2` for a safely written but partial
  report caused by bounded unreadable/invalid optional inputs, and `1` when no
  report is written because validation or containment failed. The later
  implementation specification must freeze exact diagnostic codes and stdout.

The report is not indexable, queryable, discoverable by normal `query`, or
referenced from generated `index.md` or `log.md`.

## Prototype Implementation Route

The prototype belongs in a disposable branch or temporary copy of the helper,
not the released command surface. It must reuse rather than fork current
primitives:

| Need | Existing implementation seam to inspect/reuse | Prototype rule |
| --- | --- | --- |
| generated-wiki root and containment | `derive_wiki_root`, `path_is_under`, wiki file readers | resolve from the Git root; reject symlinks and every non-regular input |
| canonical bytes and digests | `canonical_json_bytes`, SHA-256 helpers | serialize one schema version; do not introduce a JSON dependency |
| receipt parsing and no-op identity | current Feature 02 receipt reader/validator | preserve existing receipt semantics; invalid or absent receipts are report state, never repaired |
| provenance edges | `analyze_typed_relations` and existing relation records | consume only valid resolved `derived_from` edges whose target is a source page |
| incomplete-transaction gate | `check_incomplete_ingest_transaction` | refuse before inventory/report creation when recovery is required |
| safe external artifact creation | Feature 11C report containment/no-replace writer | create one new report atomically; never overwrite or stage inside the wiki |

The prototype may add private functions only. It must not change existing
function output or reimplement generic wikilink resolution, typed-relation
parsing, receipt validation, canonical JSON serialization, or path safety.

## Required Test Matrix

Use a disposable Git repository and non-sensitive fixture text. Every test
must snapshot all generated-wiki file bytes before and after execution.

| Area | Required cases |
| --- | --- |
| Empty and legacy wiki | zero source pages; one legacy source page with no receipts; report remains valid and the wiki is unchanged |
| Happy path | one source page with one unambiguous receipt and one valid inbound `derived_from` declarer; stable normalized ordering |
| Relation boundaries | missing, malformed, alias, heading, block, embed, disallowed-directory, and invalid relations do not appear in `derived_from`; ordinary existing lint behavior is unchanged |
| Receipt boundaries | missing receipt file, malformed JSON, duplicate locator, invalid digest, unmatched locator, and one receipt shared by two candidate source pages; no guessed association |
| Determinism | fixed `--as-of`, same inputs, separate report paths, byte-identical output and identical source/report digests |
| Containment | existing report, report inside wiki, `.git`, traversal, outside-root, symlinked parent/leaf, directory target, bad suffix, and unreadable input all fail without a report or wiki mutation |
| Compatibility | exact existing output and exit behavior for `init`, normal `ingest`, `ingest --analyze`, `ingest --apply`, `lint`, `lint --json`, `lint --review-plan`, `query`, and `review-artifact` |
| Security | source text and secret-looking input never appear in diagnostics beyond existing safe locator/digest formats; no network, model, subprocess, cache, or active-vault access |

The later implementation spec must map these cases to focused tests in
`test_obsidian_wiki_ingest.py`, `test_obsidian_wiki_lint.py`, and a new
`test_obsidian_wiki_evidence_ledger.py` only if Candidate A is approved.

## Pilot Protocol and Success Measures

1. Initialize a temporary Git repository and Project Wiki.
2. Create two source summaries through the existing reviewed ingest flow; one
   must have a valid, unique provenance-to-receipt association and one must be
   an intentionally legacy/no-receipt page.
3. Create one valid `derived_from` relation and one invalid relation form.
4. Run the prototype with a fixed `--as-of` date to two new external paths.
5. Compare report bytes, report schema, source page digests, full wiki snapshot,
   `index.md`, `log.md`, receipt bytes, and Git status before and after.
6. Run the full package suite and record the exact command result.
7. Have the investigator answer these reader questions from the report alone:
   - Which source pages have an exact admission association?
   - Which interpretive pages declare that they derive from each source?
   - Does the report avoid asserting that either source proves a claim?
   - Can a reader identify a legacy evidence gap without treating it as an
     error or an instruction to mutate the wiki?

Candidate A passes only when all four questions are answerable without reading
the prototype code, every report claim has a direct existing source, no
generated-wiki byte changes, all security and containment cases pass, and the
report reveals at least one useful distinction not already just as quickly
available from the receipt plus Markdown pages. If it merely restates existing
data, the required recommendation is **no change**.

## Decision Gate

After the pilot, present the report, test evidence, timing/complexity notes,
and one of the three required dispositions to the user. A narrow implementation
specification may be proposed only if the user explicitly approves it and it
contains:

- the final report schema and frozen diagnostic/exit contract;
- exact CLI help and command-surface wording;
- migration and legacy behavior (default: none);
- explicit confirmation that the report remains external and read-only;
- concrete test IDs, full-suite command, and disposable-pilot evidence path;
- an adoption-gate disposition for the cited upstream repository; and
- a statement that no persisted ledger or claim model is included.

Absent that explicit approval, discard the disposable prototype and retain only
this investigation specification and its recorded recommendation.

## Sources Consulted

- `specs/knowledge-maintenance/features/02-source-admission-receipts.md`
  — current receipt identity and reviewed-plan boundary.
- `specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md`
  — current advisory provenance relation contract.
- `specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md`
  — current query evidence boundary.
- `specs/knowledge-maintenance/features/11c-deterministic-review-artifact-report.md`
  — safe external-report and deterministic-artifact model.
- [claude-obsidian vault schema](https://github.com/AgriciDaniel/claude-obsidian/blob/ad67087cad22ad84cc3288f915588ae42c0c2b44/WIKI.md#L132-L152)
  — comparative design input only; not copied or adopted.
- [DeepPaperNote evidence-first guidance](https://github.com/917Dhj/DeepPaperNote/blob/b6210e4551da254c594e66fd7b83532baefd1934/skills/deeppapernote/references/evidence-first.md)
  — confirms the value of explicit evidence boundaries, but its raw-paper and
  model-facing workflow is excluded from this feature.
