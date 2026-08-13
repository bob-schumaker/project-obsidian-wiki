# Project Obsidian Wiki

Project Obsidian Wiki is a Codex skill package for maintaining an LLM-generated, repo-local `<git-root>/<project-name>-llm-wki/` layer for Obsidian-oriented project knowledge.

It adapts the LLM-wiki pattern from the Obsidian setup guide at <https://gist.githubusercontent.com/kennyg/6c45cace2e1c4e424a28fcd51dd6c25b/raw/da1c0e5843a92f2b4d18e579714ecbd06c7f7dc9/llm-wiki-obsidian-setup.md>: raw sources stay immutable, generated wiki pages are heavily interlinked, and every change updates the index and log.

## Status

This repo is the reusable Codex package source. It includes:

- `project-obsidian-wiki` main skill.
- Thin alias skills: `obsidian-wiki-init`, `obsidian-wiki-lint`, `obsidian-wiki-query`, `obsidian-wiki-ingest`.
- A Python standard-library helper for deterministic init, lint, query support packets, and bounded ingest logging.

Main skill source: `skills/project-obsidian-wiki/SKILL.md`.

## Plugin Distribution

The router package is the only supported distribution artifact. It projects the
canonical runtime skills without their `tests/` subtree, then renders one router whose
visible description advertises the optional dashboard, research-policy, and
query-evidence assets.

```bash
python3 scripts/build_router_plugin_source.py
uv run --script <plugin-distribution-launcher> router-packager plan \
  --repo-root . --invocation router-plugin-invocation.json --format json
uv run --script <plugin-distribution-launcher> router-packager apply \
  --repo-root . --invocation router-plugin-invocation.json --format json
```

The projection and rendered router package are generated and ignored under
`.router-plugin-source/` and `.router-plugin/`. The catalog and invocation
files are the reviewed source of truth. An operator uses Codex's packaged
plugin manager to register, install, update, or remove the rendered package;
these lifecycle actions remain separate from normal wiki operations.

## Quick Start

Inside the intended Git repository:

```text
$obsidian-wiki-init
```

CLI equivalent:

```bash
python3 ./skills/project-obsidian-wiki/scripts/obsidian_wiki.py init
```

After initialization:

```text
$obsidian-wiki-lint
$obsidian-wiki-query: What does this repo wiki know about agent memory?
$obsidian-wiki-ingest: Add this curated source note to <project-name>-llm-wki/concepts/...
```

## What Init Produces

```text
<project-name>-llm-wki/
├── README.md
├── AGENTS.md
├── index.md
├── log.md
├── overview.md
├── sources/
├── entities/
├── concepts/
└── synthesis/
```

Init does not edit repository instruction files. After reviewing the scaffold,
use the `agents-local-guidance` skill with
`skills/project-obsidian-wiki/assets/templates/AGENTS.local.project-obsidian-wiki.md`
to add the package's managed guidance block:

```text
<!-- BEGIN MANAGED PROJECT OBSIDIAN WIKI GUIDANCE -->
...
<!-- END MANAGED PROJECT OBSIDIAN WIKI GUIDANCE -->
```

Re-running init is idempotent: existing `<git-root>/<project-name>-llm-wki/` pages are preserved and missing skeleton files are added. The guidance manager separately updates only its selected `AGENTS.local.md` block and preserves unrelated instruction content.

The helper always resolves the current Git root and reads or writes only `<git-root>/<project-name>-llm-wki`. It does not use Obsidian's active/default vault, and operational commands do not accept a vault-path override.

## Operating Model

- Raw sources outside `<git-root>/<project-name>-llm-wki/` are immutable.
- Codex owns generated pages under `<git-root>/<project-name>-llm-wki/`.
- Read `<git-root>/<project-name>-llm-wki/index.md` first for wiki work.
- Use `[[wikilinks]]` heavily for Obsidian graph view.
- Every generated page gets `type:`, `tags:`, and `date_updated:` frontmatter.
- Source summaries stay factual; interpretation goes in `concepts/` or `synthesis/`.
- Contradictions are recorded explicitly instead of silently overwritten.
- Every wiki mutation updates `<git-root>/<project-name>-llm-wki/index.md` when coverage changes and appends `<git-root>/<project-name>-llm-wki/log.md`.

## Obsidian Integration

This package uses the global Obsidian skills only for live Obsidian source reads or discovery:

- `obsidian-vault` for vault discovery and shared `obsidian-cli` mechanics.
- `obsidian-note` for note reads, searches, creates, appends, moves, and opens.
- `obsidian-vault-health` for read-only structural health reports before repairs.

For image durability in source vaults, configure the source vault's attachment folder to `assets/` and use Obsidian's built-in download attachments command for clipped notes with remote images.

## CLI

```bash
SKILL=./skills/project-obsidian-wiki

python3 "$SKILL/scripts/obsidian_wiki.py" init --dry-run
python3 "$SKILL/scripts/obsidian_wiki.py" init
python3 "$SKILL/scripts/obsidian_wiki.py" lint
python3 "$SKILL/scripts/obsidian_wiki.py" query "What does the wiki cover?"
python3 "$SKILL/scripts/obsidian_wiki.py" ingest \
  --text "Curated source note." \
  --title "Source note" \
  --target-page concepts/agent-memory \
  --key-idea "Agent memory patterns should be linked to durable source summaries." \
  --concept-review updated
```

Key flags:

- `install`: `--target`, `--dry-run`, `--force`, `--uninstall`
- `package`: `--output`, `--dry-run`, `--force`, `--archive`
- `init`: `--dry-run`
- `lint`: `--json`
- `query`: `--consulted PAGE`, `--key-insight TEXT`, `--not-covered`, `--json`
- `ingest`: `--text` / `--file` / `--url`, `--title`, `--target-page`, `--new-page`, `--new-page-reason`, `--key-idea`, and the required `--concept-review updated|none-warranted`; use `--quiet` for LLM tool calls to suppress routine acknowledgements.

`--preserve-raw` is intentionally unsupported. Keep raw captures in their original vault location.

## Development

The helper is Python standard library only.

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
```
