# System Patterns

## Repository-local boundary

The helper resolves the current Git root and operates only within `<git-root>/<project-name>-llm-wki/`. Operational modes must not target a global/default Obsidian vault or accept a vault-path override.

## Generated wiki shape

The generated layer contains `sources/`, `entities/`, `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`, plus its local README and AGENTS guidance. A `raw/` scaffold is intentionally not owned.

## Mutation rules

- Raw captures stay outside the generated layer and remain immutable.
- Generated wiki changes update `index.md` when coverage changes and append `log.md`.
- Root `AGENTS.md` changes are limited to the package's marker-bounded section.
- The installer manages only marker-owned skill directories and is distinct from project wiki operations.

## Evidence and safety

Source summaries are factual; interpretation belongs in concepts or synthesis. Contradictions are explicit. Ingest rejects unsafe persisted material such as secrets, private data, full transcripts/logs, and active task state.

## Project knowledge routing

`AGENTS.local.md` routes documented rationale and plans to Graphify, source and
call-path questions to CodeGraph, and code-impact questions to GitNexus. The
Graphify corpus is default-deny and admits reviewed project guidance, memory,
skills, and work items; generated graph artifacts remain excluded. Do not
refresh graph indexes during ordinary work.
