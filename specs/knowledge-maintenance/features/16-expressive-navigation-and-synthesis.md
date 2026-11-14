---
type: implementation-spec
status: complete
priority: could
created: 2026-11-13
depends_on:
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
  - specs/knowledge-maintenance/features/11d-lifecycle-metadata-and-human-gates.md
---

# Feature 16: Expressive Navigation and Synthesis

## Status and Authority

This documentation-only specification was proposed from a read-only review
of the Personal Obsidian vault's `Obsidian/` notes. The user authorized its
implementation on 2026-11-13. It covers only the two authored guidance
changes named below; it does not authorize helper, page-generation template,
test, generated-package, or generated-wiki changes.

## Problem

Wikilinks and the curated index provide durable navigation, but a reader may
remember a concept by an acronym or alternate name, miss a useful connection
while browsing, or need a compact visual explanation of a workflow or
architecture. These needs can be addressed through optional authoring guidance
without introducing a link-discovery runtime or changing the query contract.

## Objective

Document three optional author practices for generated concept, entity, and
synthesis pages:

1. Add useful aliases to selected concept and entity pages.
2. Review possible connections surfaced by ordinary search or note browsing,
   then add only contextually valid links.
3. Use Mermaid code blocks for small diagrams when they make an explanation
   clearer, while retaining important relationships in ordinary Markdown.

The guidance supplements the existing folders, index, wikilinks, quality
metadata, and relation conventions. It does not change any runtime behavior.

## Scope

Modify only these authored files:

- `skills/project-wiki/SKILL.md` — guidance for agents authoring or maintaining
  repo-local wiki pages.
- `skills/project-wiki/assets/templates/obsidian-wiki/README.md` — guidance
  copied into a newly initialized wiki for its maintainers.

Do not edit generated router projections or existing generated wikis. No
existing wiki requires migration.

## Requirements

### Optional aliases

- **EN-001 [MUST]:** Explain that aliases are optional alternate names for a
  specific concept or entity, such as a commonly used acronym or spelling.
  Use Obsidian's `aliases` frontmatter property only when it improves human
  lookup; do not add generic or incidental terms.
- **EN-002 [MUST]:** Include a concise YAML example with one or more aliases.
  State that the canonical note title remains the page identity and aliases
  do not establish provenance, evidence, or a typed relation.
- **EN-003 [MUST]:** State that `aliases` is author-maintained and currently
  has no Project Wiki helper validation, normalization, or synchronization.
  Do not imply that aliases are required or that the helper resolves links
  through them.
- **EN-004 [MUST]:** Preserve Feature 07's relation restriction: relation
  targets remain plain target-note wikilinks and cannot use alias, heading,
  block, or embed forms.

### Manual connection review

- **EN-005 [MUST]:** Explain that ordinary repository-local text search and
  manual note browsing may surface candidate connections, but a word match or
  alias match alone is not a meaningful relationship.
- **EN-006 [MUST]:** Direct authors to inspect the matched context and add a
  normal wikilink only when it improves navigation or records an actual
  conceptual relationship. Add a typed relation only when it meets Feature
  07's existing authoring contract.
- **EN-007 [MUST]:** Do not require an exhaustive link from every page, a
  minimum link count, automatic link conversion, a global mention scanner, or
  a link-discovery lint rule.

### Mermaid diagrams

- **EN-008 [MUST]:** Document Mermaid as an optional fenced code block for a
  small workflow, architecture, or state explanation in a concept or
  synthesis page. Include one compact example that Obsidian's bundled Mermaid
  renderer supports.
- **EN-009 [MUST]:** State that Mermaid rendering is a presentation aid and
  diagram edges are not guaranteed to behave as ordinary Obsidian backlinks
  or Graph-view links. Important page relationships must also appear as
  ordinary wikilinks in prose or in a supported `## Relations` section.
- **EN-010 [MUST]:** Advise splitting diagrams that become hard to read and
  keeping diagrams consistent with the accompanying prose when pages are
  revised. Do not require a plugin or renderer dependency.

### Existing contracts

- **EN-011 [MUST]:** Do not add a generic `status` property. Feature 11D's
  `lifecycle` field already owns lifecycle semantics; `confidence`,
  `human_reviewed`, and `lifecycle` remain distinct.
- **EN-012 [MUST]:** Do not add semantic search, embeddings, vector indexes,
  reranking, or automatic link creation. Follow the deferral recommendation
  in `analysis/haystack-local-wiki-search.md`; reconsider retrieval only in a
  separately approved investigation after observed recall or scale needs.
- **EN-013 [MUST]:** Preserve index-first query behavior, direct page
  citations, immutable external raw sources, repo-local operations, and the
  standard-library-only helper boundary.

## Implementation Plan

1. Add a short `Optional Navigation and Diagrams` section to the main skill
   covering EN-001–EN-013 at the authoring level. Avoid repeating the full
   relation contract; point to the existing `## Relations` guidance.
2. Add the corresponding maintainer-facing section to the seeded wiki README.
   Keep examples consistent between the two files and clearly mark all three
   practices optional.
3. Review the diff against Feature 07, Feature 11D, and the local-search
   analysis. Confirm no alias parsing or runtime capability is implied and no
   generated router or wiki file changed.

## Validation

This slice changes author guidance only. Do not add or run package tests solely
for this feature. Validate with:

```text
git diff --check
```

Then inspect the final diff to verify:

- only the two files in Scope changed;
- aliases are optional and are not described as helper-resolved;
- typed-relation target restrictions remain unchanged;
- candidate matches require contextual human review;
- Mermaid relationships are not presented as indexed backlinks;
- lifecycle, query, source ownership, repository-local, and dependency
  boundaries remain unchanged.

## Acceptance Criteria

1. Both authored guidance files give consistent, optional instructions for
   aliases, contextual link review, and Mermaid diagrams.
2. Each practice is accompanied by its relevant limitation: aliases are not
   parsed by the helper, candidate matches are not evidence, and diagram edges
   are not ordinary backlink relationships.
3. No helper, page-generation template, test, generated projection, generated
   wiki, or runtime behavior changes.
4. `git diff --check` passes and the manual scope review above passes.

## Stop Conditions

- Stop if the implementation requires a helper parser, linter, query change,
  page-generation template change, seeded-wiki migration, generated output
  update, or new dependency. Draft a
  separate implementation specification for that behavior instead.
- Stop if the proposed wording implies aliases resolve typed relations,
  search matches prove relationships, or diagram links satisfy citation or
  provenance requirements.
- Stop if indexed or semantic retrieval is proposed without a separately
  approved investigation and evidence of a current recall or scale problem.

## Sources Consulted

- Personal vault note `Obsidian/MOCs Let Obsidian Notes Belong to Multiple Topics.md`
  — curated navigation can give a note multiple topic entry points.
- Personal vault note `Obsidian/Obsidian Unlinked Mentions Improve Backlink Discovery.md`
  — alternate names can improve discovery; incidental matches require review.
- Personal vault note `Obsidian/Mermaid Diagrams Keep Obsidian Architecture Notes Current.md`
  — editable text diagrams and their separate backlink behavior.
- Personal vault note `Obsidian/Obsidian Properties Standardize Frontmatter Across Vault Notes.md`
  — keep metadata conventions small and consistent.
- `specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md`
  — confidence, human review, and interpretation boundaries.
- `specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md`
  — typed-relation syntax and provenance constraints.
- `specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md`
  — index-first query evidence and citation constraints.
- `specs/knowledge-maintenance/features/11d-lifecycle-metadata-and-human-gates.md`
  — lifecycle metadata and human authority boundaries.
- `specs/knowledge-maintenance/analysis/haystack-local-wiki-search.md`
  — indexed retrieval is deferred until measured need justifies evaluation.

## Readiness Review (2026-11-13)

- **Disposition:** documentation-only feature; implementation-ready. The user
  authorized this scope on 2026-11-13.
- **Scope:** the main skill and seeded wiki README are sufficient to express
  authoring conventions. No helper, page-generation template, migration, or
  generated output change is needed.
- **Compatibility:** aliases remain optional and outside helper semantics;
  relation target syntax remains as specified by Feature 07; lifecycle remains
  governed by Feature 11D; semantic retrieval remains deferred by the local
  search analysis.
- **Validation:** documentation-only. The delivery must pass `git diff
  --check` and the manual scope review in Validation; package behavior tests
  are not applicable unless implementation scope expands.

## Completion Evidence (2026-11-13)

- Added optional alias, contextual connection-review, and Mermaid guidance to
  `skills/project-wiki/SKILL.md` and the seeded wiki README at
  `skills/project-wiki/assets/templates/obsidian-wiki/README.md`.
- Confirmed the guidance preserves Feature 07's relation target limits, treats
  candidate matches as suggestions, and keeps diagram edges separate from
  ordinary wikilinks and citations.
- The implementation diff contains only the two scoped files. No helper,
  page-generation template, test, generated projection, generated wiki, or
  runtime behavior changed.
- `git diff --check` passed. Package behavior tests were not run because this
  documentation-only feature explicitly does not require them.
