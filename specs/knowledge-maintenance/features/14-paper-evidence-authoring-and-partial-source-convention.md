---
type: feature-spec
status: proposed
priority: should
created: 2026-09-07
depends_on:
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/09-llm-wikid-compatible-enhancements.md
---

# Feature 14: Paper Evidence Authoring and Partial-Source Convention

## Status and Authority

This proposed feature is documentation-only. It defines an optional authoring
profile for `source_kind: paper` and an honest convention for curated sources
that cannot be read completely. It does not authorize changes to the helper,
CLI, templates, runtime package, existing generated wikis, or source-admission
receipt schema.

Documentation-delivery approval is required before changing the named guidance
files. The feature is complete only when that approved documentation change is
reviewed against these constraints; no code delivery or migration follows from
this specification.

## Objective

Make paper summaries easier to use as evidence without turning Project Wiki
into a PDF-reading pipeline. A paper source summary should make its factual
coverage, research question, method, reported findings, and stated limitations
easy to locate. When the available source is partial, the summary must reveal
the gap rather than presenting a complete-looking account.

## Existing Baseline

`source_kind: paper` currently asks authors to state the research question,
method, findings, and stated limitations. Source summaries must remain factual;
interpretation, contradictions, recommendations, and cross-source reasoning
belong in concepts or synthesis pages. Admission receipts establish curated
content identity and safe locator identity, not the completeness or authority
of a source summary.

This feature refines that authoring guidance. It does not change those existing
contracts or add a second evidence system.

## Scope

The approved documentation change may:

1. Add an optional paper-source checklist to the source-summary authoring
   guide: paper identity, research question, method or study design, reported
   results, and source-stated limitations.
2. Add an optional, manual `source_coverage` frontmatter convention with the
   exact values `complete` and `partial` on source-summary pages.
3. Define one factual `## Source coverage` section for a partial summary. It
   states only what curated material was reviewed and what material or range
   was unavailable; it must not contain raw source text, local absolute paths,
   credentials, or speculative reconstruction.
4. Define one optional `## Evidence boundaries` section for paper summaries.
   It distinguishes the paper's reported scope from an agent's later
   interpretation. It may state source-grounded limits such as an unreported
   external validation, but it must not adjudicate whether a claim is true.
5. Add a concise cross-reference in the main skill so an authorized author can
   find the convention.

## Non-Goals

- PDF, OCR, image, figure, formula, DOI, Zotero, web-fetch, or bibliographic
  extraction.
- A `raw/` or `.raw/` scaffold, captured PDF, copied paper text, transcript,
  corpus bundle, cache, index, queue, plugin, hook, or background task.
- A new command, CLI flag, helper parser, lint finding, auto-fill behavior,
  frontmatter validator, migration, dashboard, or template added by default.
- Claim scoring, support/acceptance status, authority ranking, freshness
  calculation, semantic comparison, contradiction resolution, or a quality
  gate that rejects a paper note.
- Making `source_coverage`, `## Source coverage`, or `## Evidence boundaries`
  mandatory for existing or new source pages.
- Altering `derived_from`, `supersedes`, confidence, human-review state,
  query behavior, receipt semantics, index coverage, or log requirements.

## Resolved Authoring Contract

### Paper checklist

For `source_kind: paper`, the guide should recommend the following factual
sections when the curated source supports them. Omit inapplicable sections;
do not invent content merely to fill the shape.

```markdown
## Research question

## Method or study design

## Reported findings

## Stated limitations
```

The sections describe what the paper says. `Reported findings` includes the
relevant measurement, comparison, or result only when it is present in the
curated material. `Stated limitations` records limitations named by the source
or a precise factual absence in the reviewed material, such as “the curated
excerpt does not report an external-validation result.” It does not convert
that absence into a conclusion about real-world validity.

### Coverage convention

`source_coverage` is optional manual frontmatter on a source-summary page:

```yaml
source_coverage: complete
```

Use `complete` only when the author read the complete curated material within
the authorized scope. It does not assert that the material is complete relative
to an inaccessible original PDF, a remote URL, or an outside-vault source.

```yaml
source_coverage: partial
```

When `source_coverage: partial` is present, add exactly one `## Source coverage`
section in ordinary Markdown. State the readable scope and the missing scope in
concise factual prose. For example:

```markdown
## Source coverage

Reviewed: the supplied abstract, methods excerpt, and results table.
Not reviewed: the paper's appendices were not included in the curated material.
```

Do not use a coverage declaration when the author cannot state the scope
honestly. An absent declaration remains fully compatible and has no implied
coverage level. A partial page remains a valid source page; it is not a lint
failure, query exclusion, receipt error, or prompt to mutate the source.

### Evidence boundaries

`## Evidence boundaries` is optional prose for a paper source summary. It may
state what the reviewed paper reports and the conditions or omissions that
limit that report. It must stay source-grounded and factual. Use a concept or
synthesis page for any interpretation of the implications, comparison with
another source, recommendation, or contradiction.

An author must never write “accepted,” “proven,” “unsupported,” or a computed
confidence value in this section. Those words would imply a claim-assessment
system that Project Wiki does not provide.

## Integration with Existing Workflows

| Workflow | Required behavior |
| --- | --- |
| Normal ingest | Retains current required arguments and rendering. It does not synthesize the checklist, coverage metadata, or sections. |
| `ingest --analyze` / `--apply` | Retains canonical-plan bytes and receipt semantics. No new plan field or receipt property is introduced. |
| Lint | Treats all new guidance as inert prose/frontmatter. No warnings, errors, or parser requirements are added. |
| Query | Uses the author-provided page as ordinary evidence. The convention does not change query selection, output, or evidence semantics. |
| Typed relations | Remain available only under their existing Feature 07 rules. A source page does not declare relation syntax. |
| Feature 13 / 17 | Feature 13's completed Candidate A report may inspect neither `source_coverage` nor `## Evidence boundaries`; it remains limited to receipt identity and valid inbound provenance edges. Source-note citations and associated entity cards are separately proposed in Feature 17 and do not change Feature 14's paper-summary contract or authorize runtime behavior. |

## Expected Documentation Changes

- `skills/project-wiki/references/source-summary-authoring.md` — add the paper
  checklist, coverage convention, and evidence-boundary rules after the current
  `source_kind` vocabulary.
- `skills/project-wiki/SKILL.md` — state that the source-summary authoring guide
  owns these optional paper conventions; do not repeat the full contract.
- `specs/knowledge-maintenance/evidence/feature-14-paper-authoring-pilot.md`
  — record the disposable authoring pilot and verification receipt.

## Validation and Pilot

The implementation is documentation-only, so no helper behavior change or new
unit test is required. Validate the authored contract with a disposable Git
repository and non-sensitive curated text:

1. Initialize a Project Wiki through the existing helper.
2. Author one `source_kind: paper`, `source_coverage: complete` summary using
   only factual checklist sections.
3. Author one `source_kind: paper`, `source_coverage: partial` summary with
   one concise coverage section and a source-grounded evidence boundary.
4. Confirm that an absent `source_coverage` page remains valid and unchanged.
5. Run `lint`, `query`, and `ingest --analyze` only as read-only compatibility
   checks; record that no new finding, plan field, receipt field, query mode,
   or helper-generated prose appears.
6. Compare generated-wiki bytes before and after those read-only commands and
   confirm that they make no mutation. The only wiki mutation in this pilot is
   the deliberate, normal authoring update, with its ordinary index and log
   updates.
7. Run the full package suite:

   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
   ```

The pilot passes only if the partial source is visibly qualified to a reader,
the complete source does not overclaim, existing pages remain compatible, and
all helper behavior is byte-compatible when the convention is unused.

## Adoption and Decision Gate

Before implementation, confirm that this is still a documentation-only change.
If a future request asks for parser, lint, CLI, receipt, extraction, template,
or automatic paper-processing behavior, stop and create a new implementation
specification rather than widening Feature 14.

The DeepPaperNote review is comparative evidence only. Do not copy upstream
prose, templates, scripts, schemas, or dependencies. If any source-derived
material is proposed, run `skill-adoption-gate` first.

## Sources Consulted

- `skills/project-wiki/references/source-summary-authoring.md` — current
  `source_kind: paper` and factual-summary boundary.
- `skills/project-wiki/SKILL.md` — current ingest, mutation, and source
  ownership constraints.
- `specs/knowledge-maintenance/features/02-source-admission-receipts.md` —
  receipt identity and curated-source boundary.
- `specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md`
  — source-page and advisory provenance constraints.
- [DeepPaperNote evidence-first guidance](https://github.com/917Dhj/DeepPaperNote/blob/b6210e4551da254c594e66fd7b83532baefd1934/skills/deeppapernote/references/evidence-first.md)
  — comparative prompt for explicit evidence limits; no content is adopted.
