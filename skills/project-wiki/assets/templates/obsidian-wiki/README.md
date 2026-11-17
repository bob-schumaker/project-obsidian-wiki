---
type: wiki-readme
tags:
  - wiki/meta
date_updated: 2026-08-16
---

# Project Wiki

## Purpose

This wiki stores an LLM-maintained, interlinked knowledge layer inside an Obsidian vault.

Raw sources outside `Wiki/` are authoritative when they disagree with generated wiki pages.

## What Belongs Here

- Source summaries derived from immutable raw notes, clippings, or files.
- Entity pages for people, organizations, tools, repos, and projects.
- Concept pages for patterns, techniques, claims, and reusable ideas.
- Synthesis pages that answer substantial questions and file the answer back into the wiki.

## Quality Contract for New Interpretive Pages

New or materially revised concept and synthesis pages use this frontmatter:

```yaml
quality_contract: v1
confidence: high | medium | low | uncertain
human_reviewed: false
```

The helper never promotes `human_reviewed`; a human may set it to `true` after
review. These v1 pages contain exactly one `## Counter-arguments` section and
one `## Data gaps` section. State supported contrary evidence and known limits,
or explicitly record that none are known yet.

## What Does Not Belong Here

- Full source documents or raw captures. Keep original source documents outside `Wiki/` immutable; author concise factual summaries instead.
- Active task status, execution checkpoints, temporary todos, or chat transcripts.
- Secrets, credentials, auth tokens, private customer data, full logs, database exports, generated dumps, or unreviewed raw material.

## Optional Authoring Metadata

Generated pages may use an optional `tldr` for concise selection context.
Source-summary pages may also use an optional `source_kind` describing the
source form. Neither field is generated or interpreted by `project-wiki init`.
When operating through the packaged wiki skill, consult its source-summary
authoring guide; it is part of the skill package, not this initialized wiki.

## Optional Paper Summary Starters

The package includes `paper-complete.md` and `paper-partial.md` under
`assets/templates/obsidian-wiki/source-summaries/`. They are optional authoring
starters and are not copied by `project-wiki init`. Copy only the selected
starter into `sources/` when it fits the curated material. Replace the title,
date, and bracketed prompts; keep only source-supported sections. The complete
starter is for all curated material reviewed within the authorized scope. The
partial starter includes a factual `## Source coverage` section; state what was
reviewed and what was unavailable without adding raw text, credentials, or
absolute local paths. Update `index.md` when the new page changes coverage and
append a concise `log.md` entry.

## Optional Citations and Entity Cards

The package includes optional starters named
`source-with-citations.md`, `entity.md`, and `ambiguous-identities.md`. They
are authoring aids and are not copied by `project-wiki init`.

Copy only the starters you need into the corresponding `sources/` or
`entities/` folder. Give each source note a safe `## Source references` entry
for each originating resource. Link known source authors and participants to
entity cards; keep each card's `## Referencing notes` list aligned with
explicit wikilinks from source, entity, concept, and synthesis pages. Review
legacy notes manually and update both sides of entity links in the same wiki
mutation. Follow the packaged source-summary authoring guide for safe locator,
identity, ambiguity, and privacy rules. Update `index.md` when page coverage
changes and append a concise `log.md` entry for the mutation.

## Example Links

- [[index]]
- [[overview]]

## Optional Typed Relations

Concept and synthesis pages may contain one `## Relations` section for optional
provenance and manual supersession. Each relation is a plain list line from the
current page to a target note:

```markdown
## Relations

- derived_from::[[concepts/ideas]]
- supersedes::[[concepts/ideas]]
```

`derived_from` may target `sources/`, `concepts/`, or `synthesis/`.
`supersedes` links a newer concept or synthesis page to an older concept or
synthesis page; state the replacement scope in page prose and retain the older
page. Relations are optional lint annotations only. Use no aliases, heading or
block fragments, embeds, or other predicates.

## Optional Navigation and Diagrams

Use aliases only when a concept or entity has a useful alternate name, such as
a common acronym or spelling. Keep the note title canonical and add aliases as
an optional Obsidian frontmatter property:

```yaml
aliases:
  - LLM wiki
  - language-model wiki
```

Aliases are author-maintained lookup aids. They are not provenance or evidence,
and the Project Wiki helper does not validate, normalize, synchronize, or
resolve the `aliases` property. Keep the list specific; do not add generic
terms. Relation targets still use only plain target-note wikilinks, as
described above.

Repository-local search and note browsing may surface possible connections.
Inspect the matched context before adding a wikilink: a shared word or alias
does not by itself establish a meaningful relationship. Add a typed relation
only when it meets the `## Optional Typed Relations` contract above. Do not
force every page to link elsewhere or convert matches automatically.

For a workflow, architecture, or state transition that is clearer visually,
an optional small Mermaid code block can supplement the explanation:

```mermaid
flowchart LR
    Source --> Summary --> Concept
```

Keep the diagram consistent with the page prose and split it when it becomes
hard to read. Mermaid is a presentation aid: diagram edges are not ordinary
wikilinks and may not appear as backlinks or graph connections. Record
important page relationships as ordinary wikilinks in prose or in a supported
`## Optional Typed Relations` section. Do not rely on diagram edges for
citations or provenance. No plugin or renderer dependency is required by this
guidance.

## Optional Assets

The packaged `dashboard.base`, `research-policy.md`, and
`query-evidence-packet.md` templates are optional. They are not copied by
`project-wiki init`.

When adding all optional components or assets, copy all three files from the
package's meta template directory into this wiki's `meta/` directory. For a
specific request, copy only the named asset. The query-evidence packet can also
be copied individually when an authored answer needs a durable
claims/evidence/inference record.

After copying any optional asset, update `index.md` and `log.md`. The helper
never reads or executes the dashboard or research-policy templates, and
`project-wiki query --evidence` neither writes nor parses the evidence packet.
