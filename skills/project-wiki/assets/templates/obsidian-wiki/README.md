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
