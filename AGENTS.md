# Agent Instructions

## Project

Project Obsidian Wiki is a reusable Codex skill package for creating and maintaining an LLM-generated, repo-local `Wiki/` layer.

The package adapts the Obsidian LLM-wiki pattern: raw sources outside `Wiki/` are immutable, Codex owns generated wiki pages, and every wiki mutation updates `<git-root>/Wiki/index.md` and `<git-root>/Wiki/log.md`.

## Scope

- Package source lives under `skills/project-obsidian-wiki/`.
- Alias skills live under `skills/obsidian-wiki-*`.
- The helper is `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
- Templates live under `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/`.

## Development Rules

- Preserve the focused `Wiki/` structure: `sources/`, `entities/`, `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`.
- Enforce repo-local operations. Do not add back `--vault-path` or active/default Obsidian vault targeting for `init`, `lint`, `query`, or `ingest`.
- Do not reintroduce an owned `Wiki/raw/` scaffold. Raw sources stay immutable outside `Wiki/`.
- Use marker-bounded `AGENTS.md` patches only.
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
