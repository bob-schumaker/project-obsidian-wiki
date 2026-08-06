# System Patterns

## Repository-local boundary

The helper resolves the current Git root and operates only within `<git-root>/<project-name>-llm-wki/`. Operational modes must not target a global/default Obsidian vault or accept a vault-path override.

## Generated wiki shape

The generated layer contains `sources/`, `entities/`, `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`, plus its local README and AGENTS guidance. A `raw/` scaffold is intentionally not owned.

## Mutation rules

- Raw captures stay outside the generated layer and remain immutable.
- Generated wiki changes update `index.md` when coverage changes and append `log.md`.
- Repository guidance blocks are managed through `agents-local-guidance`; the
  Project Obsidian Wiki helper does not edit `AGENTS.md` or `AGENTS.local.md`.
- The installer manages only marker-owned skill directories and is distinct from project wiki operations.

## Evidence and safety

Source summaries are factual; interpretation belongs in concepts or synthesis. Contradictions are explicit. Ingest rejects unsafe persisted material such as secrets, private data, full transcripts/logs, and active task state.

## Project knowledge routing

`AGENTS.local.md` routes documented rationale and plans to Graphify, source and
call-path questions to CodeGraph, and code-impact questions to GitNexus. The
Graphify corpus is default-deny and admits reviewed project guidance, memory,
skills, work items, and specifications; generated graph artifacts remain
excluded. Do not refresh graph indexes during ordinary work.

## Proposed maintenance transaction

The council-resolved specification proposes a future plan-before-apply ingest
loop. An external canonical plan carries exact approved output bytes and only
the bounded target pre-states that influence the mutation. Apply must never
regenerate reviewed content. Interrupted replacement is to use a repo-local,
rollback-only transaction journal under `synthesis/.ingest-transaction/`; this
is a specification, not current package behavior.
