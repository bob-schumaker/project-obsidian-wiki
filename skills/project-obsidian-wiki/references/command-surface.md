# Command Surface

## Current Contract

The package exposes one main `project-obsidian-wiki` skill plus thin alias skills for common modes. The deterministic helper is:

```bash
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py
```

Operational commands are repo-local. The helper resolves the current Git root and targets only `<git-root>/Wiki`; it does not use Obsidian's active/default vault and does not accept a vault-path override.

## Modes

### obsidian-wiki install

Copies package-owned Codex skill directories into `${CODEX_HOME:-~/.codex}/skills` or an explicit `--target`.

```bash
obsidian-wiki install
obsidian-wiki install --dry-run
obsidian-wiki install --target PATH
obsidian-wiki install --force
obsidian-wiki install --uninstall
```

Install manages only marker-owned skill directories. It does not initialize a repository or patch `AGENTS.md`.

### obsidian-wiki-init

Creates the focused Obsidian wiki scaffold:

```text
Wiki/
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
obsidian-wiki init --no-patch-agents
```

By default, init patches root `AGENTS.md` with a marker-bounded Project Obsidian Wiki section. Invalid UTF-8, unmatched markers, multiple marker pairs, symlinks, or path escapes are conflicts.

`--no-patch-agents` skips root AGENTS.md patching.

### obsidian-wiki-lint

Read-only checks for:

- broken wikilinks
- missing index entries
- secret-looking content
- oversized raw-like files if a user-created `Wiki/raw/` exists
- stale `updated:` frontmatter
- conservative missing repo path references

Commands:

```bash
obsidian-wiki lint
obsidian-wiki lint --json
```

Broken wikilinks are `error` findings and exit `1`. Warning-only runs exit `0`.

JSON output:

```json
{
  "findings": [
    {
      "code": "broken_wikilink",
      "message": "Human-readable problem statement.",
      "path": "Wiki/concepts/agent-memory.md",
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
obsidian-wiki ingest --file PATH --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --url URL --text CURATED_TEXT --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --text TEXT --title TITLE --new-page PAGE --new-page-reason TEXT --key-idea TEXT
```

Video sources require transcript, summary, or curated notes before core ingest.

`--preserve-raw` is a compatibility flag that returns an error. Raw captures remain immutable outside `Wiki/`.

## Alias Skills

- `$obsidian-wiki-init`
- `$obsidian-wiki-lint`
- `$obsidian-wiki-query`
- `$obsidian-wiki-ingest`

Each alias reads the main `project-obsidian-wiki` skill and follows its matching mode.
