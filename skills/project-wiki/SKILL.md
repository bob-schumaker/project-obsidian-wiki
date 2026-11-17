---
name: project-wiki
description: Create and maintain a Codex-managed repo-local <project-name>-llm-wki/ layer for Obsidian, including optional dashboard, research-policy, and query-evidence assets.
---

# project-wiki

Use this skill when the user asks to initialize, query, lint, ingest, or maintain the Obsidian LLM-wiki pattern from Codex inside the current repository.

Recognized trigger phrases:

- `project-wiki-init`
- `project-wiki-lint`
- `project-wiki-query`
- `project-wiki-ingest`

## Protocol

Use the global Obsidian skills only for live Obsidian reads or source discovery:

- `obsidian-vault` for vault discovery and shared `obsidian-cli` mechanics.
- `obsidian-note` for note reads, searches, creates, appends, moves, and opens.
- `obsidian-vault-health` for read-only structural health reports before repairs.

All Project Wiki operations are repo-local. The helper always resolves the current Git root and reads or writes only `<git-root>/<project-name>-llm-wki`. It must not target the active/default Obsidian vault or an arbitrary vault path.

Raw sources outside `<git-root>/<project-name>-llm-wki/` are immutable. Read them completely when ingesting, but do not modify them as part of wiki maintenance.

Codex owns generated files under `<git-root>/<project-name>-llm-wki/`: `sources/`, `entities/`, `concepts/`, `synthesis/`, `overview.md`, `index.md`, and `log.md`.

Use `<git-root>/<project-name>-llm-wki/index.md` as the entry point for wiki lookups, then read only task-relevant linked pages.

Every wiki mutation must update `<git-root>/<project-name>-llm-wki/index.md` when page coverage changes and append a concise entry to `<git-root>/<project-name>-llm-wki/log.md`.

Every generated wiki page should include `type:`, `tags:`, and `date_updated:` frontmatter. Entity and concept pages should include `source_count:` when support can be counted.
`date_updated: YYYY-MM-DD` is the canonical freshness field; `updated` is read
only as a legacy lint fallback.

Generated source, entity, concept, and synthesis pages may also use the
optional `tldr` convention for concise index-selection context. See
[`references/source-summary-authoring.md`](references/source-summary-authoring.md)
before authoring one; a TLDR is optional and never implies human review.

Keep source summaries factual. Put interpretation, contradictions, and cross-source reasoning in concept or synthesis pages.
When a newer source changes a recorded fact, preserve the dated source summaries
and explain any replacement interpretation in a concept or synthesis page; see
the [source-summary authoring guide](references/source-summary-authoring.md)
for the supersession convention.

Source summaries may additionally use the optional `source_kind` convention.
Use the same [source-summary authoring guide](references/source-summary-authoring.md)
for its documented vocabulary, factual-summary boundary, and distinction from
acquisition `kind` and page `type`. For `source_kind: paper`, the guide also
defines an optional factual checklist, a manual partial-source coverage
convention, and evidence-boundary guidance. These conventions are not
generated or validated by the helper. Add either optional field only during an
authorized wiki mutation: append the existing concise `log.md` entry, and
update `index.md` only when page coverage changes or you manually reproduce an
already-authored TLDR there.

Optional complete and partial paper-summary starters are packaged under
`assets/templates/obsidian-wiki/source-summaries/`; `project-wiki init` does
not copy them. When using a starter, copy only the selected file into the
repo-local wiki's `sources/`, replace its placeholders with source-supported
facts, and update `index.md` and `log.md` for the added page.

Every source note also needs a human-followable `## Source references` section
and links to known source authors and participants. Keep explicit reverse links
to referring knowledge pages on each entity card. These citations are
navigational references, not claims of source authority or support. Follow the
[source-summary authoring guide](references/source-summary-authoring.md) for
safe URL, local-document, wiki, Slack, and Jira references; entity identity;
ambiguity handling; and legacy-note backfill. The helper does not generate or
validate these conventions.

New or materially revised concept and synthesis pages use the v1 quality
contract: `quality_contract: v1`, one `confidence` value from `high`,
`medium`, `low`, or `uncertain`, and `human_reviewed: false`. Only a human may
set `human_reviewed: true`. Include exactly one `## Counter-arguments` and one
`## Data gaps` section. Record explicit disagreements as agent-authored prose:

```markdown
> [!contradiction] Short description
> Evidence: [[page-a]] conflicts with [[page-b]] on the stated claim.
> Status: unresolved
```

The helper does not parse or resolve those callouts.

Interpretive `concepts/` and `synthesis/` pages may optionally declare
provenance or manual supersession in one exact `## Relations` section. Use
only plain target-note wikilinks and the two supported predicates:

```markdown
## Relations

- derived_from::[[sources/evidence-note]]
- supersedes::[[concepts/older-interpretation]]
```

Every relation points from the current page to its target. `derived_from` may
target a source, concept, or synthesis page; `supersedes` points from the newer
interpretive page to an older concept or synthesis page. State the scope of a
supersession in normal page prose and preserve the older page. These relations
are optional, advisory lint input only: they do not change confidence, review
state, query results, page validity, or helper write behavior. Do not use
aliases, headings, blocks, embeds, or additional predicates in relations.

### Optional Navigation and Diagrams

Use aliases only when a concept or entity has a useful alternate name, such as
a common acronym or spelling. Keep the note title canonical and add aliases as
an optional Obsidian frontmatter property:

```yaml
aliases:
  - LLM wiki
  - language-model wiki
```

Aliases are author-maintained lookup aids. They are not provenance or evidence,
and the Project Wiki helper does not validate, normalize, synchronize, or
resolve the `aliases` property. Keep the list specific; do not add generic
terms.

Repository-local search and note browsing may surface possible connections.
Inspect the matched context before adding a wikilink: a shared word or alias
does not by itself establish a meaningful relationship. Add a typed relation
only when it meets the `## Relations` contract above. Do not force every page
to link elsewhere or convert matches automatically.

For a workflow, architecture, or state transition that is clearer visually,
an optional small Mermaid code block can supplement the explanation:

```mermaid
flowchart LR
    Source --> Summary --> Concept
```

Keep the diagram consistent with the page prose and split it when it becomes
hard to read. Mermaid is a presentation aid: diagram edges are not ordinary
wikilinks and may not appear as backlinks or graph connections. Record
important page relationships as ordinary wikilinks in prose or in a supported
`## Relations` section. Do not rely on diagram edges for citations or
provenance. No plugin or renderer dependency is required by this guidance.

## Modes

`project-wiki-init` creates the initial `<git-root>/<project-name>-llm-wki/` skeleton. After the scaffold is ready, use the `agents-local-guidance` skill to add or update this package's guidance block in `AGENTS.local.md`; that skill also ensures `AGENTS.md` reads the local file.

Optional features are discoverable after initialization in the wiki README:
an Obsidian Bases dashboard, a research-policy template, and a query-evidence
record template. They stay opt-in;
when the user asks for a specific optional asset, resolve this main skill
directory and copy its corresponding asset from
`assets/templates/obsidian-wiki/meta/` into the repo-local wiki's `meta/`
directory. When the user asks for **all optional components**, **all optional
assets**, or equivalent wording, copy this complete bundle:

- `dashboard.base`
- `research-policy.md`
- `query-evidence-packet.md`

Update the repo-local wiki's `index.md` and `log.md` for every optional-asset
copy. Do not add an optional asset by default.

Use `project-wiki init --dry-run` to preview the repo-local scaffold without writing.

Use the bundled `assets/templates/AGENTS.local.project-wiki.md` as the guidance block input to `agents-local-guidance`. Preview its manager operation, inspect the plan, and then apply it.

```bash
block=<project-wiki-skill-dir>/assets/templates/AGENTS.local.project-wiki.md
python3 <agents-local-guidance-skill-dir>/scripts/manage_agents_local_guidance.py \
  --repo <git-root> --block "$block"
python3 <agents-local-guidance-skill-dir>/scripts/manage_agents_local_guidance.py \
  --repo <git-root> --block "$block" --apply
```

For LLM tool calls, pass `--quiet` to `init`, `lint`, and `ingest` unless the user needs a human-readable progress report. Quiet mode suppresses repeated inputs and routine success messages, while preserving errors, conflicts, lint findings, and query evidence. Query accepts `--quiet`, but its index-first packet remains visible because it is decision-relevant.

`project-wiki-lint` checks wiki structure, broken wikilinks, missing index entries, source-heavy vaults lacking durable concepts, secret-looking content, stale pages, and conservative repo-path drift. Keep lint read-only.

`project-wiki-query` prepares an index-first query support packet and can append bounded query history after the agent answers.

Query protocol:

1. Read `<git-root>/<project-name>-llm-wki/index.md` first.
2. Inspect the relevant linked wiki pages before answering.
3. Cite direct claims with repo-local `[[wikilink]]` citations.
4. Put synthesis or cross-page reasoning under an `Inference` section.
5. If `<git-root>/<project-name>-llm-wki/` does not currently cover the topic, say that clearly, list pages consulted, and suggest the source type to ingest next.
6. Append only concise query learnings to `<git-root>/<project-name>-llm-wki/log.md`; never store full chat transcripts.

For an auditable receipt, add `--evidence` and explicitly repeat every consulted
page with `--consulted`. The helper then emits each page's canonical wiki path,
wikilink, exact UTF-8-byte SHA-256 digest, and literal `date_updated` metadata.
It does not generate claims, determine coverage, or author known gaps. When a
durable answer record is useful, manually copy
`assets/templates/obsidian-wiki/meta/query-evidence-packet.md` into the
repo-local wiki and author its claims, evidence, inference, gaps, and as-of
sections yourself.

`project-wiki-ingest` updates durable wiki pages from curated, de-secreted source notes or provenance.

Ingest protocol:

1. Accept curated text, curated file content, or URL provenance paired with curated text.
2. Video sources require transcript, summary, or curated notes before core ingest.
3. Read raw sources using the global Obsidian skills when they live in an Obsidian vault, but write generated wiki updates only to `<git-root>/<project-name>-llm-wki`.
4. Create a factual source summary in `<git-root>/<project-name>-llm-wki/sources/` when a source is newly processed.
5. Review the batch for repeated themes before deciding that source summaries are complete.
6. Create or update a durable concept when a pattern is recurring, cross-source, durable, and supported by the available evidence; include or revise `source_count:` when it can be counted.
7. Pass `--concept-review updated` only when a `concepts/` page was updated or created. Otherwise pass `--concept-review none-warranted` after explicitly deciding that no durable concept is yet supported; the helper records that decision in the wiki log.
8. Create a new page only with an explicit reason. Record contradictions explicitly; do not silently overwrite prior claims.
9. Update `<git-root>/<project-name>-llm-wki/index.md`, update `<git-root>/<project-name>-llm-wki/overview.md` if the big picture changed, and append `<git-root>/<project-name>-llm-wki/log.md`.

When the user explicitly asks to preserve a conversation outcome, file only a
concise durable conclusion: choose a factual source summary, a reusable
concept, or a cross-source synthesis; never copy the transcript. Link the
existing related pages, update index coverage when a page is added, and use the
existing safe workflow to append the concise log entry. Do not file a
conversation by default.

Raw preservation inside `<git-root>/<project-name>-llm-wki/` is intentionally unsupported. Keep raw captures in their original vault location and ingest generated summaries or notes.

## Safety Boundaries

Do not store full source documents, raw captures, secrets, credentials, private customer data, auth tokens, full logs, database exports, generated dumps, full transcripts, private data, active task state, execution checkpoints, or unvalidated raw material in `<git-root>/<project-name>-llm-wki/`. Keep original source documents outside the wiki; author concise factual summaries and put interpretation in concepts or synthesis pages.

The ingest blast-radius hard cap is 15 touched pages.

Do not install or modify global skill directories or host plugin state. Plugin
lifecycle actions belong to the packaged plugin manager and require an explicit
operator request.

## Helper

Resolve this skill's directory first, then run the deterministic helper from
that directory. Do not assume the target repository contains a checkout-relative
`skills/` path. From this main skill directory, the helper is:

```bash
python3 scripts/obsidian_wiki.py --help
```

Run tests after helper changes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
```

To rebuild the distributable router package from the canonical source, use the
tracked `router-plugin-*.yaml` catalogs and `router-plugin-invocation.json`
through the documented router-packager flow. That build does not install,
update, remove, or otherwise mutate host plugin state.

## Related

- `references/command-surface.md`
- `references/package-contract.md`
