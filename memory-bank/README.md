# Memory Bank

This directory holds durable context for maintaining the Project Obsidian Wiki package. It is separate from generated `<project-name>-llm-wki/` vaults created by the package.

## Core Files

- `projectbrief.md` — project purpose, scope, and success criteria.
- `productContext.md` — users, value, and operating model.
- `systemPatterns.md` — package boundaries and behavioral invariants.
- `techContext.md` — implementation layout, tooling, and validation.
- `activeContext.md` — current maintenance focus only.
- `progress.md` — stable completion state and follow-ups.

## Conventions

- Keep these notes concise and grounded in repository sources.
- Do not store task plans, transcripts, secrets, or restart checkpoints here; use an appropriate task-control artifact when needed.
- Update `activeContext.md` and `progress.md` after meaningful work; update the other files only when durable project facts change.
- Keep draft feature specifications under `specs/` and execution plans or
  restart state in the appropriate task-control artifact; record only their
  current relevance here.
- `AGENTS.local.md` owns local knowledge-graph routing and index-use guardrails.
- `AGENTS.local.md` also routes project-local memory requests to
  `memory-bank-maintenance`; Obsidian-vault memory is separate and explicit.
