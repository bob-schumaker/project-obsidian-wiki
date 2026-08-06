# Agent Instructions

## Project

Project Obsidian Wiki is a reusable Codex skill package for creating and maintaining an LLM-generated, repo-local `<project-name>-llm-wki/` vault.

The package adapts the Obsidian LLM-wiki pattern: raw sources outside the project vault are immutable, Codex owns generated wiki pages, and every wiki mutation updates `<git-root>/<project-name>-llm-wki/index.md` and `<git-root>/<project-name>-llm-wki/log.md`.

## Scope

- Package source lives under `skills/project-obsidian-wiki/`.
- Alias skills live under `skills/obsidian-wiki-*`.
- The helper is `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
- Templates live under `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/`.

## Development Rules

- Preserve the focused `<project-name>-llm-wki/` structure: `sources/`, `entities/`, `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`.
- Enforce repo-local operations. Do not add back `--vault-path` or active/default Obsidian vault targeting for `init`, `lint`, `query`, or `ingest`.
- Do not reintroduce an owned `<project-name>-llm-wki/raw/` scaffold. Raw sources stay immutable outside the vault.
- Use `agents-local-guidance` for marker-managed `AGENTS.md` and `AGENTS.local.md` updates.
- Keep the helper Python standard-library only.
- Keep install separate from target-repo mutation.
- Use the global Obsidian skills in skill instructions only for live source-vault reads, searches, and read-only health checks.

## Validation

Run the package tests after behavior changes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
```

For targeted script checks:

```bash
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run
```

<!-- BEGIN MANAGED AGENTS.LOCAL INSTRUCTION -->
Also read `AGENTS.local.md` before every task when it exists; it contains
repository-local instructions that supplement this file.
<!-- END MANAGED AGENTS.LOCAL INSTRUCTION -->
