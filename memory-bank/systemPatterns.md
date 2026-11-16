# System Patterns

## Repository-local boundary

The helper resolves the current Git root and operates only within `<git-root>/<project-name>-llm-wki/`. Operational modes must not target a global/default Obsidian vault or accept a vault-path override.

## Generated wiki shape

The generated layer contains `sources/`, `entities/`, `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`, plus its local README and AGENTS guidance. A `raw/` scaffold is intentionally not owned.

## Optional navigation and diagrams

- Authors may add specific, useful `aliases` frontmatter to concept or entity
  pages. The helper does not validate or resolve that property; relation
  targets keep Feature 07's plain target-note syntax.
- Search and browsing matches are candidates. Inspect context before adding a
  wikilink or typed relation; no minimum-link rule or automatic link conversion
  is used.
- Mermaid diagrams are optional explanations. Important page relationships
  remain ordinary wikilinks in prose or supported relation metadata because
  diagram edges do not provide ordinary backlink or citation behavior.

## Mutation rules

- Raw captures stay outside the generated layer and remain immutable.
- Generated wiki changes update `index.md` when coverage changes and append `log.md`.
- Repository guidance blocks are managed through `agents-local-guidance`; the
  Project Wiki helper does not edit `AGENTS.md` or `AGENTS.local.md`.
- The installer manages only marker-owned skill directories and is distinct from project wiki operations.
- `init` stamps an existing `date_updated` field in each copied scaffold
  template's frontmatter with the init date. It leaves template body text and
  already-existing wiki pages unchanged.

## Evidence and safety

Source summaries are factual; interpretation belongs in concepts or synthesis. Contradictions are explicit. Ingest rejects unsafe persisted material such as secrets, private data, full transcripts/logs, and active task state.

`query --evidence` is an opt-in, read-only identity receipt for explicitly
declared consulted pages. It preserves the legacy query packet without the
flag and emits a canonical path/wikilink, exact UTF-8-byte SHA-256 digest, and
literal `date_updated` value only after strict containment, regular-file, and
non-symlink checks. It never verifies claims, authority, freshness, or coverage.

## Project knowledge routing

`AGENTS.local.md` routes documented rationale and plans to Graphify, source and
call-path questions to CodeGraph, and code-impact questions to GitNexus. The
Graphify corpus is default-deny and admits reviewed project guidance, memory,
skills, work items, and specifications; generated graph artifacts remain
excluded. Do not refresh graph indexes during ordinary work.

## Maintenance transaction

Ingest implements a plan-before-apply loop. An external canonical plan carries
exact approved output bytes and only the bounded target pre-states that
influence the mutation. Apply never regenerates reviewed content. Interrupted
replacement uses a repo-local, rollback-only transaction journal under
`synthesis/.ingest-transaction/`.
