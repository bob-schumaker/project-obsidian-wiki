# Project Obsidian Wiki Package Contract

## Source Of Truth

This repository is the working source of truth for the reusable Project Obsidian Wiki Codex skill package.

The installer copies marker-owned skill directories into a Codex skills directory. It does not initialize a repository, patch `AGENTS.md`, or mutate project wiki content.

## Package Boundary

The package owns `skills/project-obsidian-wiki/` and all descendants.

Alias skills are package-owned:

- `skills/obsidian-wiki-init/`
- `skills/obsidian-wiki-lint/`
- `skills/obsidian-wiki-query/`
- `skills/obsidian-wiki-ingest/`

Package-owned files include skill instructions, deterministic helper scripts, wiki templates, reference documents, and tests.

## Repo Boundary

Project Obsidian Wiki mutation happens only through `obsidian-wiki init`, `lint`, `query`, or `ingest` modes run from inside the intended Git repository. The helper resolves the Git root and operates only under `<git-root>/Wiki`.

Operational commands must not target Obsidian's active/default vault or accept a vault-path override.

The generated wiki structure is:

- `Wiki/sources/`
- `Wiki/entities/`
- `Wiki/concepts/`
- `Wiki/synthesis/`
- `Wiki/overview.md`
- `Wiki/index.md`
- `Wiki/log.md`

Raw captures stay outside `Wiki/` and remain immutable.

## Non-Goals

- Do not create or manage a `Wiki/raw/` scaffold.
- Do not install Obsidian plugins.
- Do not write generated wiki pages to global or default Obsidian vaults.
- Do not configure global Codex state except through explicit install.
- Do not store active task state, full transcripts, full logs, secrets, private data, or execution checkpoints in `Wiki/`.
