---
type: feature-spec
status: complete
priority: should
created: 2026-09-07
depends_on:
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/09-llm-wikid-compatible-enhancements.md
---

# Feature 14: Paper Evidence Authoring and Partial-Source Convention

## Status and Authority

This feature defines an optional authoring profile for `source_kind: paper`
and an honest convention for curated sources that cannot be read completely.
The approved guide and skill changes are implemented. The user also approved
optional complete and partial paper-summary starters; they are package assets
and are not part of the default `project-wiki init` scaffold. After the user
requested fixing the package test failures, the init helper was amended to
stamp scaffold frontmatter with the current date, fixing stale-date lint
failures on fresh wikis. The amendment does not change existing generated
wikis, CLI commands, or source-admission receipt schema.

The user approved the guide and skill delivery on 2026-11-15 and the optional
package-template extension on 2026-11-16; both are recorded below. The feature
is complete only when the approved changes are reviewed against these
constraints; no code delivery or migration follows from this specification.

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
6. Add optional complete and partial paper-summary starter templates under
   `assets/templates/obsidian-wiki/source-summaries/`, with README guidance on
   choosing and copying a starter into a repo-local wiki. Do not include these
   optional assets in the default `project-wiki init` scaffold.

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
sections when the curated source supports them. Identify the paper using its
title and available bibliographic details; omit inapplicable sections and do
not invent content merely to fill the shape.

```markdown
## Paper identity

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
| Feature 13 / 17 | Feature 13's completed Candidate A report may inspect neither `source_coverage` nor `## Evidence boundaries`; it remains limited to receipt identity and valid inbound provenance edges. Feature 17 separately delivered source-note citations and associated entity cards as authoring guidance and optional templates. This does not change Feature 14's paper-summary contract or add runtime behavior. |

## Expected Documentation Changes

- `skills/project-wiki/references/source-summary-authoring.md` — add the paper
  checklist, coverage convention, and evidence-boundary rules after the current
  `source_kind` vocabulary.
- `skills/project-wiki/SKILL.md` — state that the source-summary authoring guide
  owns these optional paper conventions; do not repeat the full contract.
- `skills/project-wiki/assets/templates/obsidian-wiki/source-summaries/paper-complete.md`
  and `paper-partial.md` — optional starters that init does not copy.
- `skills/project-wiki/assets/templates/obsidian-wiki/README.md` — document
  selecting, copying, and completing the optional paper starter.
- `specs/knowledge-maintenance/evidence/feature-14-paper-authoring-pilot.md`
  — record the disposable authoring pilot and verification receipt.

## Validation and Pilot

The paper-authoring implementation is documentation-only and introduces no
paper-specific helper behavior. The user-authorized init freshness amendment
is documented separately below and has a regression test. Validate the
authored contract with a disposable Git repository and non-sensitive curated
text:

1. Initialize a Project Wiki through the existing helper.
2. Confirm `project-wiki init` does not copy the optional paper starters into
   the generated wiki.
3. Copy the complete and partial starters into the disposable wiki's
   `sources/`, replace their placeholders with synthetic curated text, and
   update the index and log as an ordinary authoring mutation.
4. Confirm that an existing-style paper page without `source_coverage` remains
   valid and unchanged.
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
the complete source does not overclaim, the optional starters stay out of the
default scaffold, existing pages remain compatible, and helper behavior stays
byte-compatible when the convention is unused.

## Adoption and Decision Gate

The original paper-authoring implementation was documentation-only. The
approved paper-summary starters remain opt-in. Any further parser, paper
linting, CLI, receipt, extraction, or automatic paper-processing behavior
requires a separate implementation specification rather than widening
Feature 14.

The DeepPaperNote review is comparative evidence only. Do not copy upstream
prose, templates, scripts, schemas, or dependencies. If any source-derived
material is proposed, run `skill-adoption-gate` first.

## Readiness Review (2026-11-15)

- **Finding resolved:** the scope required paper identity, but the resolved
  checklist omitted it. The guide must identify the paper by title and
  available bibliographic details; a separate extraction or bibliographic
  lookup is not introduced.
- **Scope and handoff:** the delivery remains limited to
  `skills/project-wiki/references/source-summary-authoring.md`,
  `skills/project-wiki/SKILL.md`, and the named disposable pilot record. Use
  this feature specification as the SDD implementation contract; preserve its
  documentation-only boundary and run its listed pilot and package-suite
  validation.
- **Source boundary:** DeepPaperNote is cited as comparative input only. No
  upstream prose, template, script, schema, dependency, or other source-derived
  material is proposed for delivery, so the conditional `skill-adoption-gate`
  does not apply to this independent authoring contract.
- **Approval:** the user approved documentation delivery on 2026-11-15. This
  approval is limited to the named documentation and pilot scope; it does not
  authorize helper, CLI, parser, lint, template, or migration changes.
- **Disposition:** implementation-ready. This plan is ready to execute under
  its stated gates. If source-derived material is added, first run the adoption
  gate and revise this contract as needed.

## Implementation Outcome (2026-11-16)

- Implemented the paper checklist, optional coverage convention, and evidence
  boundaries in `skills/project-wiki/references/source-summary-authoring.md`,
  with a concise cross-reference in `skills/project-wiki/SKILL.md`.
- Added optional complete and partial source-summary starters and described
  their use in the packaged README. The pilot confirmed they are not copied by
  `project-wiki init`.
- The disposable compatibility pilot passed: complete and partial examples
  remained factual; an existing-style note without coverage metadata remained
  valid and unchanged; lint, query, and analyze behavior did not gain
  coverage-specific behavior or mutate the generated wiki.
- The first required package-suite run ran 206 tests and failed 20 lint
  assertions because init templates contained fixed dates more than 90 days
  old. The user then requested fixing the failures, authorizing the init
  freshness correction recorded below. See [Feature 14 pilot evidence](../evidence/feature-14-paper-authoring-pilot.md).

## Optional Template Scope Amendment (2026-11-16)

The user expanded Feature 14 to include optional complete and partial
paper-summary starter templates and package README guidance. The templates
remain opt-in and are not copied by `project-wiki init`. This is a documentation
and package-asset extension of the same authoring feature, with no helper
behavior change. The existing package-suite stale-date failures remain
separate; these paper-summary templates do not modify the default init assets.
The user approved this scope amendment on 2026-11-16.

## Init Freshness Scope Amendment (2026-11-16)

The user requested fixing the 20 package-suite lint failures caused by stale
dates in freshly initialized wikis. The helper now stamps only an existing
`date_updated` field within each copied scaffold page's YAML frontmatter with
the init date. Body content, templates without that field, optional package
assets, and existing wikis are unchanged. A regression test checks the
frontmatter date on initialized pages; the existing clean-init lint tests
cover the original failure. This narrowly scoped helper change is authorized
by the user's test-fix request and supersedes the earlier helper-change
exclusion only for scaffold freshness stamping.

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
