# Project Wiki

Project Wiki is a Codex skill package for maintaining an LLM-generated, repo-local `<git-root>/<project-name>-llm-wki/` layer for Obsidian-oriented project knowledge.

It adapts the LLM-wiki pattern from the Obsidian setup guide at <https://gist.githubusercontent.com/kennyg/6c45cace2e1c4e424a28fcd51dd6c25b/raw/da1c0e5843a92f2b4d18e579714ecbd06c7f7dc9/llm-wiki-obsidian-setup.md>: raw sources stay immutable, generated wiki pages are heavily interlinked, and every change updates the index and log.

## Status

This repo is the reusable Codex package source. It includes:

- `project-wiki` main skill.
- Thin alias skills: `project-wiki-init`, `project-wiki-lint`, `project-wiki-query`, `project-wiki-ingest`.
- A Python standard-library helper for deterministic init, lint, query support packets, and bounded ingest logging.

Main skill source: `skills/project-wiki/SKILL.md`.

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

### Namespace migration

Install `project-wiki` through the packaged-plugin manager. Leave any older
installed Project Obsidian Wiki package untouched; remove it only through a
separately confirmed manager action. This source package does not install,
update, or remove global Codex plugins.

## Quick Start

Inside the intended Git repository:

```text
$project-wiki-init
```

CLI equivalent:

```bash
python3 ./skills/project-wiki/scripts/obsidian_wiki.py init
```

After initialization:

```text
$project-wiki-lint
$project-wiki-query: What does this repo wiki know about agent memory?
$project-wiki-ingest: Add this curated source note to <project-name>-llm-wki/concepts/...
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
`skills/project-wiki/assets/templates/AGENTS.local.project-wiki.md`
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

## User Lifecycle Guide

Project Wiki is a durable knowledge layer for a Git repository, not a
second place to keep task notes, raw captures, or private operational data. The
useful rhythm is: establish the layer once, add only curated knowledge as it
becomes durable, use it index-first, and review it before it becomes stale.

### 1. Establish the wiki

Install the `Project Wiki` plugin in Codex, then open a terminal or
Codex session rooted in the Git repository that should own the knowledge. Run
the initialization preview first:

```bash
python3 <project-wiki-skill-dir>/scripts/obsidian_wiki.py init --dry-run
python3 <project-wiki-skill-dir>/scripts/obsidian_wiki.py init
```

This creates `<project-name>-llm-wki/` at the Git root. It is safe to rerun:
existing pages are preserved and only missing scaffold files are added. Review
the generated `README.md`, `index.md`, and `log.md` before adding content.

For a team that wants agents to follow the wiki protocol automatically, use
`agents-local-guidance` with the supplied marker template to add the managed
Project Wiki block to the repository's `AGENTS.local.md`. Review the
manager's plan before applying it. This is the one-time automation that makes
the index-first and mutation-log rules available to future agent sessions;
initialization itself never edits repository instructions.

Open the repository as an Obsidian vault only if people want the graph and
editor experience. Codex operations do not depend on an active Obsidian vault
and never write to one by default.

### 2. Use it during normal work

Start every knowledge lookup at `index.md`, then follow only the links relevant
to the question. The query helper prepares that index-first packet; the agent
still reads the cited pages and writes the answer.

```bash
python3 <project-wiki-skill-dir>/scripts/obsidian_wiki.py \
  query "What does the wiki cover?"
```

For an answer that needs an auditable evidence record, pass `--evidence` and
repeat each actually consulted page with `--consulted`. Cite direct claims with
repo-local `[[wikilinks]]`, and label cross-page reasoning as an inference. If
the topic is absent, say so and identify the kind of source that should be
curated next rather than guessing.

Add knowledge when it is likely to matter again: an approved design decision,
a stable interface contract, a recurring incident lesson, an important source
summary, or a repeated pattern across sources. Do not add full chat
transcripts, raw logs, unvalidated clippings, secrets, tokens, private customer
data, or active task state.

Before ingesting, make sure the source is curated and de-secreted. Raw source
files remain immutable outside the wiki. A small direct update can use:

```bash
python3 <project-wiki-skill-dir>/scripts/obsidian_wiki.py ingest \
  --text "Curated source note." \
  --title "Source note" \
  --target-page concepts/agent-memory \
  --key-idea "A durable, supported conclusion." \
  --concept-review updated
```

Use `--concept-review none-warranted` only after deciding that the batch does
not yet support a reusable concept. For a larger or consequential batch, first
write a non-mutating external plan with `ingest --analyze --plan <path>`, review
it, then run `ingest --apply --plan <path>`. This prevents a later source change
from silently changing the approved mutation. Use the documented recovery
operation only to roll back an interrupted ingest transaction.

When authoring or revising pages, keep source pages factual and put
interpretation in `concepts/` or `synthesis/`. Give generated pages `type:`,
`tags:`, and `date_updated:` frontmatter. New or materially revised concept and
synthesis pages also need the quality contract fields, counter-arguments, and
data-gaps sections described in the main skill. Record contradictions instead
of overwriting them. Every mutation updates `index.md` when coverage changes
and appends a concise entry to `log.md`.

### 3. Automate the guardrails, not the judgment

The recommended automation is intentionally small:

- Add the managed `AGENTS.local.md` guidance block once so Codex sessions read
  the index first, keep raw sources immutable, and update the index and log.
- Run the read-only linter in a scheduled CI job or repository health check.
  It needs no Obsidian process or network access:

  ```bash
  python3 <project-wiki-skill-dir>/scripts/obsidian_wiki.py lint --json
  ```

- Treat lint errors as repair work before relying on the wiki. Warning-only
  freshness or review findings are a prioritized maintenance queue, not an
  instruction to fabricate content.
- Keep the wiki in the repository and review its diffs with normal code review.
  This gives the knowledge layer the same backup, history, and change-control
  behavior as the project it describes.

Do not automate ingestion directly from chat history, ticket feeds, log
exports, or web clippings. Those inputs need a person or agent to curate,
de-secret, summarize, and decide whether the material supports a durable page.
Likewise, do not automatically mark pages human reviewed; only a human may set
`human_reviewed: true`.

### 4. Maintenance cadence

Use this cadence as a starting point and adjust it to the repository's rate of
change.

| When | Action | Outcome |
| --- | --- | --- |
| After each meaningful knowledge mutation | Check that `index.md` and `log.md` changed appropriately; run lint when links or page structure changed. | Navigation and history remain trustworthy. |
| Before answering a consequential question | Read `index.md`, inspect the relevant linked pages, and use query evidence when the answer must be auditable. | Answers distinguish evidence from inference. |
| Weekly for active repositories | Run `lint --review-plan`; repair broken links and safety findings first, then work through the deterministic review queue. | Small drift does not accumulate. |
| Monthly, or after a major release/migration | Review stale pages, repository-path drift, low-confidence concepts, supersessions, and data gaps. Refresh pages from current curated sources. | The wiki tracks the current system rather than its past state. |
| After recurring incidents or repeated source themes | Ingest factual summaries, then create or update a concept only when the pattern is recurring, durable, and supported. | Lessons become reusable knowledge instead of one-off notes. |
| Before a major architectural decision | Add or refresh the factual evidence and record the resulting interpretation, alternatives, counter-arguments, and gaps in a concept or synthesis page. | Decision context can be revisited later. |

`lint --review-plan` is read-only. It helps select what to inspect; it does not
make the review decision or mutate content. If lint reports a secret-looking
item, do not copy it elsewhere in the wiki: remove or redact the generated
content through the normal reviewed change process and preserve the raw source
boundary.

### 5. Evolve, update, or retire it safely

Keep plugin lifecycle separate from wiki lifecycle. Updating or reinstalling
the Codex plugin changes the available skill package; it does not rewrite any
repository wiki. Use Codex's plugin manager to update the plugin, then run the
read-only linter in representative repositories to identify any content that
needs a normal reviewed maintenance change.

When a page is replaced by a newer interpretation, preserve the earlier page,
explain the scope of the replacement in normal prose, and use the optional
`supersedes::[[...]]` relation only when it is accurate. Do not delete history
just because it is old. Retire the wiki only when the repository itself no
longer needs the knowledge layer; keep or archive it according to the
repository's normal retention policy rather than treating the plugin uninstall
as deletion.

### Operating checklist

1. Initialize once at the intended Git root and review the scaffold.
2. Install the managed guidance block when repeated agent use is expected.
3. Query index-first; cite wiki pages and label inference.
4. Ingest only curated, de-secreted, durable knowledge.
5. Update `index.md` and `log.md` with every wiki mutation.
6. Lint weekly for active repositories and before consequential use.
7. Perform a deeper monthly or release-driven review.
8. Keep plugin updates, raw-source retention, and repository wiki maintenance
   as separate operations.

## CLI

```bash
SKILL=./skills/project-wiki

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
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
```
