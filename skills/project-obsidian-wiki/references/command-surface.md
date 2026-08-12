# Command Surface

## Current Contract

The package exposes one main `project-obsidian-wiki` skill, thin alias skills for common modes, and one packaged bootstrap installer skill. The deterministic helper is:

```bash
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py
```

Operational commands are repo-local. The helper resolves the current Git root and targets only `<git-root>/<project-name>-llm-wki`; it does not use Obsidian's active/default vault and does not accept a vault-path override.

## Modes

### obsidian-wiki install

Copies package-owned Codex skill directories into `${CODEX_HOME:-~/.codex}/skills` or an explicit `--target`.

When run from a repo checkout, install copies the repo-local skill directories. When run from the packaged `obsidian-wiki-install` bootstrap skill, install copies bundled runtime skills from `assets/packaged-skills/`; it does not require a project repo clone.

```bash
obsidian-wiki install
obsidian-wiki install --dry-run
obsidian-wiki install --target PATH
obsidian-wiki install --force
obsidian-wiki install --uninstall
```

Install manages only marker-owned skill directories. It does not initialize a repository or patch `AGENTS.md`.

### obsidian-wiki package

Builds the single-skill bootstrap package used for clone-free installs.

```bash
obsidian-wiki package
obsidian-wiki package --dry-run
obsidian-wiki package --output dist/obsidian-wiki-install
obsidian-wiki package --force
obsidian-wiki package --archive
```

The package command writes an `obsidian-wiki-install` skill directory containing:

- `SKILL.md`
- `scripts/obsidian_wiki.py`
- `assets/packaged-skills/` with the runtime Project Obsidian Wiki skills
- `assets/package-manifest.json`

The packaged installer skill is a bootstrap surface only. Running `$obsidian-wiki-install` installs or updates the runtime skills and does not initialize, lint, query, ingest, or mutate a target repository.

### obsidian-wiki plugin-plan and plugin-build

These source-management commands render the repository-local Codex plugin
marketplace from `plugin-packaging.json`. They must run from the canonical
package repository; generated or installed plugin copies refuse them.

```bash
obsidian-wiki plugin-plan
obsidian-wiki plugin-plan --json
obsidian-wiki plugin-build
obsidian-wiki plugin-build --dry-run
```

`plugin-plan` is read-only. `plugin-build` creates or updates only the
receipt-verified `plugins/project-obsidian-wiki/` tree and its one owned entry
in `.agents/plugins/marketplace.json`; unrelated marketplace entries remain
semantically unchanged. It never registers or installs a Codex plugin.

### Direct-skill cleanup migration

`plugin-direct-skill-cleanup-plan` is the read-only entry point for an explicit
host migration. It requires an explicit target, archive, configured plugin ID,
and absolute Codex launcher. Cleanup requires both `--apply` and the plan
digest through `--confirm`; restore and recovery have their own plans and
confirmations. These commands never run from plugin installation, normal wiki
operations, or bootstrap installation. There is no force/adopt mode.

### obsidian-wiki-init

Creates the focused Obsidian wiki scaffold:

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

Commands:

```bash
obsidian-wiki init
obsidian-wiki init --dry-run
```

Init does not edit `AGENTS.md` or `AGENTS.local.md`. After reviewing the
scaffold, use the `agents-local-guidance` skill with
`assets/templates/AGENTS.local.project-obsidian-wiki.md` to add the package's
marker-bounded guidance block. The manager preserves unrelated instruction
content, updates only the selected block, and ensures `AGENTS.md` reads
`AGENTS.local.md`.

### obsidian-wiki-lint

Read-only checks for:

- broken wikilinks
- missing index entries
- `concept_induction_needed` when at least three source summaries exist but no durable concept page exists beyond `concepts/ideas.md`; this is advisory and requires an LLM review of recurring themes
- secret-looking content
- oversized raw-like files if a user-created `<git-root>/<project-name>-llm-wki/raw/` exists
- stale `updated:` frontmatter
- conservative missing repo path references
- v1 quality metadata and required interpretive-page sections
- deterministic orphan-page and normalized duplicate-filename candidates

Commands:

```bash
obsidian-wiki lint
obsidian-wiki lint --json
```

Broken wikilinks are `error` findings and exit `1`. Warning-only runs exit `0`.
Quality, orphan, and duplicate findings are warnings: they are advisory and do
not change helper mutation behavior or legacy pages.

JSON output:

```json
{
  "findings": [
    {
      "code": "broken_wikilink",
      "message": "Human-readable problem statement.",
      "path": "<project-name>-llm-wki/concepts/agent-memory.md",
      "remediation": "Actionable repair guidance.",
      "severity": "error"
    }
  ]
}
```

### obsidian-wiki-query

Prepares an index-first support packet and can append bounded query history after the agent answers.

```bash
obsidian-wiki query QUESTION
obsidian-wiki query QUESTION --json
obsidian-wiki query QUESTION --consulted PAGE --key-insight TEXT
obsidian-wiki query QUESTION --not-covered --suggest-source TEXT
```

The helper does not generate final semantic answers. Agents still read the returned candidate pages, answer with direct claims cited by `[[wikilink]]`, put synthesis under `Inference`, and use a not-covered response when the current wiki lacks evidence.

### obsidian-wiki-ingest

Updates existing wiki pages from curated, de-secreted source notes before creating new pages.

```bash
obsidian-wiki ingest --text TEXT --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --analyze --plan PATH --effective-date YYYY-MM-DD --text TEXT --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --apply --plan PATH
obsidian-wiki ingest --recover --rollback
obsidian-wiki ingest --file PATH --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --url URL --text CURATED_TEXT --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --text TEXT --title TITLE --new-page PAGE --new-page-reason TEXT --key-idea TEXT
```

`--analyze` writes a canonical external plan and does not mutate the wiki. `--apply` accepts no source or destination fields: it validates the plan digest, declared exact bytes, path safety, and target pre-states before writing only the declared bytes. It does not reread sources or regenerate content. Interrupted applies leave a repo-local transaction journal; `--recover --rollback` restores its declared pre-states. `--effective-date` controls the date rendered into planned page and log bytes; when omitted it defaults to the current date.

Video sources require transcript, summary, or curated notes before core ingest.

`--preserve-raw` is a compatibility flag that returns an error. Raw captures remain immutable outside `<git-root>/<project-name>-llm-wki/`.

## Alias Skills

- `$obsidian-wiki-init`
- `$obsidian-wiki-lint`
- `$obsidian-wiki-query`
- `$obsidian-wiki-ingest`
- `$obsidian-wiki-install`

The mode aliases read the main `project-obsidian-wiki` skill and follow their matching modes.

`$obsidian-wiki-install` follows the installer skill. It uses the local packaged helper when present, or the sibling `project-obsidian-wiki` helper when installed from a full repo layout.
