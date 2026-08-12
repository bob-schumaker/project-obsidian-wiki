# Project Obsidian Wiki

Project Obsidian Wiki is a Codex skill package for maintaining an LLM-generated, repo-local `<git-root>/<project-name>-llm-wki/` layer for Obsidian-oriented project knowledge.

It adapts the LLM-wiki pattern from the Obsidian setup guide at <https://gist.githubusercontent.com/kennyg/6c45cace2e1c4e424a28fcd51dd6c25b/raw/da1c0e5843a92f2b4d18e579714ecbd06c7f7dc9/llm-wiki-obsidian-setup.md>: raw sources stay immutable, generated wiki pages are heavily interlinked, and every change updates the index and log.

## Status

This repo is the reusable Codex package source. It includes:

- `project-obsidian-wiki` main skill.
- Thin alias skills: `obsidian-wiki-init`, `obsidian-wiki-lint`, `obsidian-wiki-query`, `obsidian-wiki-ingest`.
- `obsidian-wiki-install`, a bootstrap installer skill for packaged installs.
- A Python standard-library helper for deterministic init, lint, query support packets, bounded ingest logging, install, and package builds.

Main skill source: `skills/project-obsidian-wiki/SKILL.md`.

## Install

Recommended install:

```bash
curl -fsSL https://raw.githubusercontent.com/huangc28/project-obsidian-wiki/main/install.sh | bash
```

Restart Codex after install so it reloads the installed skills.

Preview without writing:

```bash
curl -fsSL https://raw.githubusercontent.com/huangc28/project-obsidian-wiki/main/install.sh | bash -s -- --dry-run
```

Packaged bootstrap build:

```bash
./package.sh --force --archive
```

This turns the runtime skills into one packaged installer skill:

- packaged skill directory: `dist/obsidian-wiki-install/`
- packaged skill entry: `dist/obsidian-wiki-install/SKILL.md`
- bundled runtime skills: `dist/obsidian-wiki-install/assets/packaged-skills/`
- optional archive: `dist/obsidian-wiki-install.zip`

Install that single bootstrap skill, restart Codex, then run:

```text
$obsidian-wiki-install
```

The packaged installer installs the runtime Codex skills. Then run `$obsidian-wiki-init` inside a target Git repository to create or update that repo's `<git-root>/<project-name>-llm-wki/` layer.

To also copy the packaged installer skill into Codex's skills directory:

```bash
./package.sh --force --archive --install
```

The default copy destination is `${CODEX_HOME:-~/.codex}/skills/obsidian-wiki-install`. Use `--target PATH` to choose another Codex skills directory.

## Local Codex Plugin Marketplace

The repository can also render its five runtime skills as one local Codex
plugin. The source catalog is `plugin-packaging.json`; generated marketplace
files under `.agents/` and `plugins/` are ignored build output.

```bash
python3 ./skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-plan
python3 ./skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-build
```

`plugin-plan` is read-only. `plugin-build` never changes Codex host state; it
only renders the repository-local marketplace. After reviewing the generated
artifact, register the repository root and install the plugin with the target
Codex CLI in a fresh, isolated test home:

```bash
codex plugin marketplace add <repository-root>
codex plugin add project-obsidian-wiki@project-obsidian-wiki-local
```

The legacy bootstrap installer remains supported. Plugin registration,
installation, cache-update behavior, and any direct-skill cleanup are separate
operator actions.

### Router plugin package

The router package is a separate generated artifact. It projects the canonical
runtime skills without their `tests/` subtree, then renders one router whose
visible description advertises the optional dashboard and research-policy
assets.

```bash
python3 scripts/build_router_plugin_source.py
uv run --script <plugin-distribution-launcher> router-packager plan \
  --repo-root . --invocation router-plugin-invocation.json --format json
uv run --script <plugin-distribution-launcher> router-packager apply \
  --repo-root . --invocation router-plugin-invocation.json --format json
```

The projection and rendered router package are ignored under
`.router-plugin-source/` and `.router-plugin/`. The catalog and invocation
files are the reviewed source of truth; publication and installation remain
separate operator actions.

### Optional verified direct-skill migration

Plugin installation and repository use never remove direct-installed skills. An
operator may instead create a read-only cleanup plan for an explicit skills
target, then archive the complete verified runtime cohort only with `--apply`
and that exact plan digest. Marker-only, changed, foreign, or symlinked copies
are preserved; the bootstrap skill is preserved unless explicitly included.

```bash
python3 ./skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-cleanup-plan \
  --target /absolute/direct-skills --plugin project-obsidian-wiki@project-obsidian-wiki-local \
  --archive /absolute/direct-skills-archive --codex-bin /absolute/codex --json
```

Maintainer install from a repo checkout:

```bash
python3 ./skills/project-obsidian-wiki/scripts/obsidian_wiki.py install
```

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
./package.sh --force --archive
python3 "$SKILL/scripts/obsidian_wiki.py" package --force --archive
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
