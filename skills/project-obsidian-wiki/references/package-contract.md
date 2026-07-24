# Project Obsidian Wiki Package Contract

## Source Of Truth

This repository is the working source of truth for the reusable Project Obsidian Wiki Codex skill package.

The installer copies marker-owned skill directories into a Codex skills directory. It does not initialize a repository, patch `AGENTS.md`, or mutate project wiki content.

The packaged bootstrap path builds a single `obsidian-wiki-install` skill that carries bundled runtime skills. Running install from that packaged skill does not require a project repo clone.

## Package Boundary

The package owns `skills/project-obsidian-wiki/` and all descendants.

Alias skills are package-owned:

- `skills/obsidian-wiki-init/`
- `skills/obsidian-wiki-lint/`
- `skills/obsidian-wiki-query/`
- `skills/obsidian-wiki-ingest/`

The bootstrap installer skill is package-owned:

- `skills/obsidian-wiki-install/`

Package-owned files include skill instructions, deterministic helper scripts, wiki templates, reference documents, and tests.

Package build output is generated under `dist/obsidian-wiki-install/` by default and is not source of truth.

## Plugin Marketplace Boundary

`plugin-packaging.json` is the canonical catalog for the generated local Codex
plugin marketplace. `obsidian-wiki plugin-plan` reads it without writing;
`obsidian-wiki plugin-build` renders the receipt-owned plugin tree under
`plugins/project-obsidian-wiki/` and one entry-scoped marketplace record under
`.agents/plugins/marketplace.json`.

The generated plugin contains the five runtime skills, their complete support
trees, and no `obsidian-wiki-install` bootstrap skill. Plugin build does not
register, install, update, or remove host-side Codex plugins or direct skills.

Verified direct-skill cleanup is a separate, operator-authorized archival
migration. It is never triggered by plugin generation, registration,
installation, or repository use. Only a complete integrity-proven runtime
cohort may be moved, and restoration remains a supported receipt-backed action.

## Repo Boundary

Project Obsidian Wiki mutation happens only through `obsidian-wiki init`, `lint`, `query`, or `ingest` modes run from inside the intended Git repository. The helper resolves the Git root and operates only under `<git-root>/<project-name>-llm-wki`.

Operational commands must not target Obsidian's active/default vault or accept a vault-path override.

The generated wiki structure is:

- `<git-root>/<project-name>-llm-wki/sources/`
- `<git-root>/<project-name>-llm-wki/entities/`
- `<git-root>/<project-name>-llm-wki/concepts/`
- `<git-root>/<project-name>-llm-wki/synthesis/`
- `<git-root>/<project-name>-llm-wki/overview.md`
- `<git-root>/<project-name>-llm-wki/index.md`
- `<git-root>/<project-name>-llm-wki/log.md`

Raw captures stay outside `<git-root>/<project-name>-llm-wki/` and remain immutable.

## Non-Goals

- Do not create or manage a `<git-root>/<project-name>-llm-wki/raw/` scaffold.
- Do not install Obsidian plugins.
- Do not write generated wiki pages to global or default Obsidian vaults.
- Do not configure global Codex state except through explicit install.
- Do not require a repo checkout for packaged bootstrap installs.
- Do not store active task state, full transcripts, full logs, secrets, private data, or execution checkpoints in `<git-root>/<project-name>-llm-wki/`.
