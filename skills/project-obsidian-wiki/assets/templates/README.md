# Project Obsidian Wiki Templates

## Inventory

This directory contains the inspectable default template assets used by `obsidian-wiki init`.

- `obsidian-wiki/README.md` - wiki purpose and durable knowledge boundaries.
- `obsidian-wiki/AGENTS.md` - agent-facing rules for reading and trusting the wiki.
- `obsidian-wiki/index.md` - default navigation across wiki categories.
- `obsidian-wiki/log.md` - durable query and update log guidance.
- `obsidian-wiki/concepts/ideas.md` - starter durable ideas concept page.
- `AGENTS.local.project-obsidian-wiki.md` - marker-bounded repository guidance for the `agents-local-guidance` skill.

## Ownership

The Project Obsidian Wiki package owns these default `<git-root>/<project-name>-llm-wki/` skeleton templates and idempotent init behavior.

Template changes must stay inside the Project Obsidian Wiki package boundary unless a later plan explicitly adds target-vault initialization behavior.

## Template Safety Rules

Templates must not contain secrets, customer data, logs, database exports, or generated dumps.

Templates must preserve the rule that immutable raw sources outside `<git-root>/<project-name>-llm-wki/` win over generated wiki notes.

Templates must keep durable project knowledge separate from `.planning/`, Linear, OMX, workflow files, pull requests, and other volatile task state.
