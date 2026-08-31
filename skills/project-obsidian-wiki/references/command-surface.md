# Command Surface

## Current Contract

The package exposes one main `project-obsidian-wiki` skill and thin aliases for
the four repo-local modes. The deterministic helper is:

```bash
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py
```

All operations resolve the current Git root and target only
`<git-root>/<project-name>-llm-wki`. The helper does not use an active/default
Obsidian vault, accept a vault-path override, install skills, or change host
plugin state.

## Distribution

The router package is built from `router-plugin-cohorts.yaml`,
`router-plugin-routers.yaml`, `router-plugin-invocation.json`, and
`scripts/build_router_plugin_source.py`. The builder excludes all `tests/`
subtrees and emits generated input under `.router-plugin-source/`; the router
packager writes generated output under `.router-plugin/`.

Codex's packaged plugin manager performs registration, installation, updates,
and removal as explicit operator actions. The helper has no distribution,
bootstrap, direct-skill migration, cleanup, restore, or recovery command.

## Modes

### obsidian-wiki-init

Creates the focused wiki scaffold and reports only repo-local changes.

```bash
obsidian-wiki init
obsidian-wiki init --dry-run
```

Init does not edit `AGENTS.md` or `AGENTS.local.md`. Use
`agents-local-guidance` with the supplied marker template when explicitly
requested.

### obsidian-wiki-lint

Runs read-only structural, freshness, safety, quality-metadata, orphan-page,
and duplicate-name checks.

```bash
obsidian-wiki lint
obsidian-wiki lint --json
obsidian-wiki lint --review-plan
obsidian-wiki lint --json --review-plan
```

Broken wikilinks are errors; warning-only findings exit zero. `--review-plan`
adds a read-only, deterministic queue from stale pages, repository-path drift,
supersession, and valid quality metadata; JSON adds only `review_plan`.

### obsidian-wiki-query

Prepares an index-first support packet and can append bounded query history
after the agent answers.

```bash
obsidian-wiki query QUESTION
obsidian-wiki query QUESTION --json
obsidian-wiki query QUESTION --json --evidence --consulted concepts/ideas
obsidian-wiki query QUESTION --consulted PAGE --key-insight TEXT
obsidian-wiki query QUESTION --not-covered --suggest-source TEXT
```

`--evidence` is read-only unless combined with an existing explicit query-history
option. It emits canonical page paths, wiki links, exact UTF-8-byte SHA-256
digests, and literal `date_updated` metadata only for explicitly supplied,
valid `--consulted` pages. It does not generate or verify answer claims. The
optional `assets/templates/obsidian-wiki/meta/query-evidence-packet.md` is a
manual authoring aid and is never copied by init or read by the helper.

### obsidian-wiki-ingest

Updates curated wiki content from de-secreted source notes.

```bash
obsidian-wiki ingest --text TEXT --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --analyze --plan PATH --effective-date YYYY-MM-DD --text TEXT --title TITLE --target-page PAGE --key-idea TEXT
obsidian-wiki ingest --apply --plan PATH
obsidian-wiki ingest --recover --rollback
```

`--analyze` writes an external plan without mutating the wiki. `--apply`
validates the plan digest, bytes, paths, and target pre-states before writing.
Raw sources remain immutable outside the generated wiki.

### obsidian-wiki-source-discover

Produces a deterministic, read-only candidate report without creating wiki
pages, receipts, index entries, or log entries.

```bash
obsidian-wiki source-discover ROOT --plan PLAN.json
```

`ROOT` must be a bounded directory inside the current Git repository. `PLAN`
must be a new external path. The report is not an ingest plan and must be
handled separately through the existing Feature 02 admission workflow.

### obsidian-wiki-source-extract

Produces a deterministic, read-only evidence-marker plan for one explicitly
selected Markdown source.

```bash
obsidian-wiki source-extract SOURCE --plan PLAN.json
```

`SOURCE` must be one repository-local, non-symlink `.md` or `.markdown` file
outside the generated wiki, no larger than 262144 bytes, valid UTF-8, and free
of high-confidence secret-looking content. `PLAN` must be a new external path.
The report contains only fixed explicit-marker kinds, literal values, source
line locations, stable findings, and a source digest. It never writes the
source, wiki, receipts, `index.md`, or `log.md`; it performs no model call,
network access, semantic inference, or recursive scan. A later model-enrichment
workflow requires a separately approved contract.

### obsidian-wiki-review-artifact

Writes one deterministic, external review artifact for an existing authored
concept or synthesis page.

```bash
obsidian-wiki review-artifact PAGE --report REPORT.json --as-of YYYY-MM-DD
```

`PAGE` must be one existing, regular, non-symlink Markdown file below
`concepts/` or `synthesis/`. `REPORT` must be a new repository-local path
outside the generated wiki and `.git`; existing reports are never replaced.
`--as-of` is required and controls freshness checks without reading the wall
clock. The canonical report contains only the subject digest, subject-scoped
existing lint findings, and the existing Feature 10 review-plan item. It never
rewrites the page, frontmatter, `index.md`, `log.md`, receipts, or any other
wiki file, and performs no model, network, or semantic inference.

### Lifecycle metadata

Concept and synthesis pages may optionally declare one author-managed
frontmatter state: `draft`, `review-needed`, `accepted`, or `superseded`.
`obsidian-wiki lint` validates the scalar and reports malformed or out-of-scope
declarations. There is intentionally no lifecycle setter or transition command:
automation never sets `accepted` or `superseded`, and the field remains separate
from confidence, human review, and typed relations.

## Alias Skills

- `$obsidian-wiki-init`
- `$obsidian-wiki-lint`
- `$obsidian-wiki-query`
- `$obsidian-wiki-ingest`

Each alias reads the main skill and follows its matching repo-local mode.
