---
type: implementation-spec
status: complete
priority: could
created: 2026-08-16
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
---

# Feature 09: LLM Wikid Comparative Review and Compatible Enhancements

## Objective

Evaluate [LLM Wikid](https://github.com/shannhk/llm-wikid) as a design
reference, then adopt only the conventions that improve index-first use or
source-summary quality without widening Project Obsidian Wiki's helper
authority, changing its focused vault structure, or introducing external
runtime dependencies.

## Evaluation Summary

LLM Wikid is a guidance- and template-driven Obsidian vault starter. Its
schema prioritizes short page summaries, source typing, explicit confidence,
human review, counter-arguments, data gaps, a dashboard, filed query outputs,
and agent session memory. Its workflow also assumes an owned `raw/` tree,
source fetching and media downloads, optional search tooling, background hooks,
autonomous research, and automatic Git commits and pushes.

For its v1 concept and synthesis pages, Project Obsidian Wiki provides
deterministic equivalents for confidence, human review, counter-arguments,
data gaps, typed relations, evidence-backed query support, and a Bases
dashboard. Source summaries intentionally remain factual and outside that
quality contract. The comparison identifies two compatible additions and
records the remaining patterns as out of scope.

## Scope

1. Define an optional, author-provided, deliberate-prose `tldr` metadata
   convention for generated source, concept, entity, and synthesis pages. A
   TLDR is a concise, single-line YAML frontmatter value that helps a reader
   select pages from `index.md` before loading the full note. It does not imply
   human review.
2. Define an optional `source_kind` convention for source summaries. The
   initial vocabulary is `transcript`, `paper`, `report`, `article`, and
   `notes`. This document-form field is independent of the helper ingestion
   result's `kind` (`text`, `file`, or `url`) and of the required page `type`;
   for example, a URL-acquired source may have `source_kind: paper`. The field
   name intentionally differs from LLM Wikid's `source_type`: it is a local
   convention, not an interoperability field. This is the package's initially
   documented vocabulary, not an allow-list for stored data: expanding package
   guidance requires a separately documented compatible change, while absent
   or unrecognized values already in a wiki remain accepted as inert prose.
3. Add source-kind-specific authoring guidance for the initial vocabulary. It
   must help authors preserve the factual source-summary boundary, for example
   by calling out speaker attribution and decisions for transcripts, methods
   and limitations for papers, and thesis versus evidence for articles.

## Resolved v1 Contract

Feature 09's first implementation is documentation and template guidance
only. It adds neither parser nor validator behavior. `tldr` and `source_kind`
remain optional authoring conventions: absent or unknown values preserve legacy
compatibility. In particular, this feature does not change helper, lint, query,
or ingest semantics and does not add a synchronization/write path.

No helper command rejects, truncates, parses, or normalizes a TLDR.
“Author-provided” includes Codex during an authorized wiki mutation and never
implies human review.

During an otherwise authorized wiki mutation, an author may manually reproduce
an already authored TLDR verbatim in the corresponding `index.md` entry. A
TLDR-only revision to an existing page does not change index coverage: follow
the existing concise `log.md` mutation rule, and update `index.md` only when
the author elects to reproduce the TLDR there or another coverage change
requires it. Any automatic TLDR-to-index projection, TLDR normalization, TLDR
parsing, or TLDR/index reconciliation is a separately specified future
capability.

## Requirements

- [MUST] CE-001: Package guidance defines `tldr` as optional and additive.
  Existing generated and legacy pages remain valid without it. It is
  author-provided deliberate prose, not a review signal.
- [MUST] CE-002: Package guidance states that, when a page has a `tldr`, its
  index entry may reproduce it verbatim as concise, human-readable selection
  context during an authorized manual wiki mutation. A TLDR-only revision does
  not itself require an index coverage update; the existing concise `log.md`
  mutation rule still applies. The deterministic helper must not generate,
  score, infer, parse, synchronize, or write TLDR text.
- [MUST] CE-003: Package guidance defines `source_kind` as optional and
  applicable only to source summaries. It classifies the shape of a supplied
  curated source; it does not assert source authority, factual quality,
  freshness, or confidence. It is independent of acquisition `kind` and
  required page `type`; this feature adds no mapping, parser, lint rule, query
  behavior, or validity semantics. Unknown and absent values remain
  legacy-compatible until a later approved validation specification.
- [MUST] CE-004: Source-kind-specific guidance preserves raw-source
  immutability. On source pages, both summaries and TLDRs must be factual and
  source-bounded. Interpretation, recommendations, contradictions, and
  cross-source reasoning remain in concepts or synthesis pages.
- [MUST] CE-005: Neither convention changes query evidence descriptors,
  typed-relation semantics, quality-contract requirements, lint exit behavior,
  or ingest plan/apply authority.
- [MUST] CE-006: All additions remain Python-standard-library compatible and
  require no plugin, global installation, background process, network request,
  or active/default-vault access.

## Acceptance Criteria

1. Package guidance documents the optional `tldr` and `source_kind`
   conventions, their scope, their non-authoritative meaning, and the
   distinction from acquisition `kind` and page `type`. The main skill links
   to the canonical guide for both the all-page TLDR convention and the
   source-summary-specific `source_kind` guidance.
2. Template or guidance examples demonstrate both conventions and provide
   a five-row factual-extraction table with an example for each initial source
   kind, without making either field required for initialized or legacy wikis.
   The initialized README remains self-contained: it states the optional,
   non-generated nature of the fields and may name the packaged guide as plain
   text, but does not link to package-private reference content.
3. The existing package unit suite passes, and code review confirms that
   `scripts/obsidian_wiki.py`, `TEMPLATE_FILES`, and the documented init, lint,
   query, and ingest command surface retain existing semantics.
4. A documentation example shows a manually reproduced index TLDR and a
   factual source summary with a source kind.

## Explicit Non-Goals

- An owned `raw/` tree, source rewrites, URL scraping, media downloads,
  transcript extraction, or third-party ingestion dependencies.
- Session hot caches, hooks, scheduled work, autonomous research loops,
  automatic Git commits or pushes, telemetry, or background processes.
- RAG, embeddings, vector search, qmd integration, databases, rerankers, or
  an MCP server.
- New `outputs/` or `sops/` directories. Durable answers continue to use the
  existing synthesis and optional query-evidence patterns.
- Automatic stub-page creation, automatic concept creation, semantic
  contradiction resolution, source-authority scoring, or human-review
  promotion.
- Any `source_kind` parser, validator, lint warning, query filter, or
  automatic TLDR index synchronization.
- A repeated-unlinked-term advisory; its false-positive rate and terminology
  boundary require a separate approved specification.
- Copying LLM Wikid's dashboard configuration. Its internal-`wiki/` path
  filter and obsolete frontmatter field syntax are incompatible with this
  package's standalone-vault Bases dashboard.

## Source Reference

The comparison source is [shannhk/llm-wikid](https://github.com/shannhk/llm-wikid),
reviewed from [commit `c01485f`](https://github.com/shannhk/llm-wikid/tree/c01485f096d0b62644fdf165d5221c20f2b615f7)
in the local checkout at `~/Repos/github/llm-wikid/` on 2026-08-16. Relevant
reference artifacts include its `CLAUDE.md`, page templates,
`.claude/commands/`, `wiki/meta/dashboard.base`, and `wiki/meta/program.md`.

## Implementation Plan

1. Create `skills/project-obsidian-wiki/references/source-summary-authoring.md`
   as the canonical guide. It must state the optional `tldr` and `source_kind`
   conventions, their non-enforcement boundary, and the distinction between
   `source_kind`, acquisition `kind`, and page `type`. Its TLDR section covers
   source, entity, concept, and synthesis pages; it distinguishes factual,
   source-bounded source TLDRs from concise selection context on the other
   page kinds.
2. In that guide, add one five-row table for `transcript`, `paper`, `report`,
   `article`, and `notes`. Each row must name the factual extraction focus and
   show a minimal complete source-summary frontmatter example with `type:
   source`, `tags:`, and `date_updated:` alongside the optional `source_kind`.
   Add one separate example of a factual `tldr` manually reproduced in an
   `index.md` entry.
3. In `skills/project-obsidian-wiki/SKILL.md`, link to the canonical guide from
   the generic generated-page-frontmatter instruction for TLDRs and from the
   factual-source-summary instruction for `source_kind`. State that Codex may
   add either optional field only during an authorized wiki mutation and that
   the existing index/log mutation rules still apply.
4. In `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/README.md`,
   add a self-contained reminder that both fields are optional and neither is
   generated by `obsidian-wiki init`. It may use a plain-text package-artifact
   pointer such as “consult the packaged wiki skill's source-summary authoring
   guide.” Do not link to or spell a relative path for that package-private
   artifact: the README is copied into a target repository where such a path
   does not exist.
5. Do not change helper code, template asset lists, test modules, or command
   arguments. Run the required validation and inspect the helper diff.
6. After validation passes, mark this feature complete and update the
   knowledge-maintenance specification index to reflect the completed
   documentation-only slice.

## Expected File Boundaries

Expected changes are limited to:

- `skills/project-obsidian-wiki/references/source-summary-authoring.md` (new)
- `skills/project-obsidian-wiki/SKILL.md`
- `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/README.md`
- this feature specification and its index entry

This feature must not change `scripts/obsidian_wiki.py`, its `TEMPLATE_FILES`
list, the initialized required structure, test modules, or the init/lint/query/
ingest command surface.

## Validation Checklist

1. Run `git diff --check`.
2. Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s
   skills/project-obsidian-wiki/tests`.
3. Confirm the helper diff is empty with `git diff --exit-code --
   skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
4. Create a uniquely named temporary directory, initialize Git inside it, then
   change directory to that temporary Git root and invoke `init` through the
   absolute path to this package's `scripts/obsidian_wiki.py`. Confirm `init`
   succeeds and inspect `./<temporary-git-root-basename>-llm-wki/README.md`.
   It must describe both fields as optional, contain no link to package-private
   guidance (a plain-text package-artifact pointer is permitted), and not
   promise generated fields or automatic TLDR index projection. The package
   repository must remain outside this smoke-test Git root. Remove only the
   exact temporary directory created for the check.

## Implementation Record

Completed on 2026-08-16 as one documentation-only slice. It adds the canonical
source-summary authoring guide, links it from package guidance, and adds a
self-contained initialized-wiki README reminder. The full package suite, an
empty helper diff, and a fresh temporary-repository init/lint smoke test passed.

A separate approved specification is still required before adding parsing,
validation, lint/query behavior, automatic TLDR index synchronization, or the
repeated-unlinked-term advisory.
