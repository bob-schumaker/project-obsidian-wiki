---
type: implementation-spec
status: complete
priority: could
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
---

# Feature 07: Typed Relations and Provenance Roadmap

## Outcome

Add opt-in, Markdown-native provenance and supersession relations to the
repo-local wiki. The helper recognizes a deliberately small relation language
and emits advisory lint findings without changing generic wikilink behavior,
page content, query results, or helper authority.

## Evidence and Interpretation

The LLM Wiki v2 proposal identifies lifecycle, provenance, supersession, and
typed graph traversal as useful scale-oriented extensions. Its linked
agentmemory project demonstrates a substantially broader server/MCP product,
including hybrid retrieval, automatic capture, lifecycle management, and audit
operations. Those are useful design references, not dependencies or evidence
that this package should add infrastructure.

The named-edges reference provides the relevant lightweight mechanism: retain
ordinary `[[wikilinks]]` and annotate selected directional relationships in
plain Markdown. This preserves human readability and Git history while making
provenance and supersession machine-discoverable. It complements Feature 06's
author-stated confidence and human-review fields; it does not turn them into
computed truth scores.

## Scope

The implementation:

1. Supports only `derived_from` and `supersedes` relations on Markdown pages
   in `concepts/` and `synthesis/`, including legacy pages there.
2. Recognizes one canonical form on an eligible page: one
   optional, exact-case `## Relations` H2 section, with one Markdown-list line
   per relation, exactly one permitted predicate, and exactly one target-note
   wikilink. A relations section ends at the next H2 or end of file. A second
   `## Relations` H2 is malformed; nested headings, blank lines, and unrelated
   prose within the section do not declare relations. The parser recognizes no
   relation syntax outside that section and ignores code fences, blockquotes,
   embeds, prose continuations, and every other Markdown context. This avoids
   introducing a database, new source format, or mandatory frontmatter.

   ```markdown
   ## Relations

   - derived_from::[[Source Note]]
   ```

   The implementation accepts target-note links only: no alias, heading, block, or
   embed syntax. It reuses the helper's existing path-aware, repo-local
   wikilink normalization and containment rules; relation parsing must not
   broaden link traversal or resolve outside the generated wiki.
3. Treats every valid relation as a directed edge from the current page to its
   resolved target. Declarers remain limited to `concepts/` and `synthesis/`,
   including legacy pages there; `sources/` pages never declare relations.
   `derived_from` may target a generated `sources/`, `concepts/`, or
   `synthesis/` page. `supersedes` may target a generated `concepts/` or
   `synthesis/` page only. Adds read-only advisory lint for malformed relation
   syntax, unsupported or missing targets, and structurally
   ambiguous `supersedes` relationships (self-links, cycles, and multiple
   superseders). Existing plain wikilinks and legacy pages remain valid. A
   relation-bearing legacy page does not acquire Feature 06 metadata or section
   requirements merely by declaring a relation.
4. Documents a manual supersession convention: the newer page links to the older
   page, states the scope of replacement, and preserves the older page and its
   history. The helper never rewrites, deletes, ranks, or resolves either page.
5. Documents a provenance convention that distinguishes a factual source-page link
   from an interpretive `derived_from` relationship. Source summaries remain
   factual under the current contract.

## Non-Goals

- Additional predicates, including `supports` or `contradicts`.
- Alias, heading, block, or embedded relation targets; basename fallback or
  fuzzy/semantic target resolution.
- Confidence calculation, time decay, automatic forgetting, or relevance
  ranking.
- Vector/BM25 search, embeddings, RRF, a graph database, MCP server, hooks,
  scheduled work, or automatic session capture.
- Automatic entity extraction, contradiction resolution, page merging, or
  writes performed by lint/query.
- Dataview, an Obsidian plugin, or its inline-field semantics as a dependency.
- Any effect from a relation on confidence, `human_reviewed`, quality-contract
  status, query results or ranking, page validity, visibility, or lifecycle
  state. Feature 10 later proposes one explicit exception: a relation may
  support its opt-in, advisory `quality_contract: v2` lint check. That proposal
  has no effect on Feature 07's completed behavior unless separately approved
  and implemented.
- Team synchronization, access-control design, or importing agentmemory,
  iii, or another external runtime.

## Resolved Contract

### Parsing and Resolution

- The parser runs only for readable Markdown pages under `concepts/` and
  `synthesis/`. It ignores relation-like text in every other page class.
- It scans the first exact-case `## Relations` section. The section ends at the
  next H2 or EOF; a second exact heading is malformed.
- Valid relation lines are `- predicate::[[target]]`, with no leading
  indentation and exactly one target. Blank lines, nested headings, and prose
  inside the section are ignored; other nonblank lines are malformed.
- The parser skips fenced code blocks and blockquotes in the section. It does
  not reinterpret generic wikilinks elsewhere in the file.
- A relation target reuses `normalize_wikilink_target` and
  `wikilink_target_error`. Its existing normalized wiki-relative path must
  resolve to exactly one regular Markdown page under the permitted target
  directory. The current resolver performs no basename fallback, so this slice
  has no `ambiguous_relation_target` finding.

### Diagnostic and Noninterference Contract

Relation recognition is a second, advisory interpretation over ordinary
wikilink processing. A missing relation target retains the existing
`broken_wikilink` error and additionally produces the relevant relation
warning; relation parsing never suppresses, replaces, downgrades, or changes
the sort, severity, or exit behavior of an existing finding. A successfully
resolved canonical relation target continues to count as its embedded ordinary
wikilink for Feature 06 inbound-link/orphan coverage. Malformed or unresolved
relation text does not provide inbound coverage.

All relation findings are warnings using the existing five finding fields:
`severity`, `code`, `path`, `message`, and `remediation`. Messages identify the
one-based relation line when relevant. The implementation does not alter
`sort_findings`, the finding schema, or lint exit behavior. The codes are:

| Code | Applies when | Remediation |
| --- | --- | --- |
| `malformed_typed_relation` | A line in the canonical section is not one permitted predicate followed by exactly one target-note wikilink, or the page has a second `## Relations` H2. | Use one canonical list line in the sole section. |
| `unsupported_relation_target` | A syntactically valid relation targets a disallowed page class or uses an alias, heading, block, or embed target form. | Use a contained target-note link in the permitted endpoint class. |
| `missing_relation_target` | A canonical target has no existing normalized resolution. | Create the intended page or correct the target note. |
| `supersedes_self_link` | A valid resolved `supersedes` edge targets its declaring page. | Link to the earlier distinct page or remove the relation. |
| `supersedes_cycle` | Valid resolved `supersedes` edges form a directed cycle. | Remove or revise the circular assertion manually. |
| `multiple_superseders` | More than one distinct valid resolved `supersedes` edge targets one page. | Review the manual replacement scopes; lint does not adjudicate them. |

Topology checks consider only valid, resolved, contained `supersedes` edges.
`multiple_superseders` is structurally exact, while any practical replacement
ambiguity remains a human judgment because scope is required prose and is never
parsed.

## Implementation Plan

1. Add a bounded relation-section parser and immutable relation record to
   `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`; reuse the existing
   wikilink normalizer and safety checks rather than adding a second resolver.
2. Add one relation lint check after `check_broken_wikilinks` and before orphan
   analysis in `run_lint`. Generic broken-link findings run unchanged first;
   successfully resolved relation links remain visible to existing orphan
   analysis through ordinary wikilink extraction.
3. Add directed `supersedes` self-link, cycle, and inbound-cardinality checks
   over the valid parsed relation records only.
4. Add the relation authoring convention to the main skill and the template
   README. Do not change base templates, init behavior, CLI arguments, query
   output, or source-summary rules.
5. Add focused lint tests, run the full package suite, then record the pilot
   evidence in a new Feature 07 evidence record.

## Expected File Changes

- `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_lint.py`
- `skills/project-obsidian-wiki/SKILL.md`
- `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/README.md`
- `specs/knowledge-maintenance/evidence/feature-07-pilot.md`

## Test and Pilot Matrix

| Area | Required evidence |
| --- | --- |
| Canonical parsing | One valid `derived_from`; one valid `supersedes`; section termination; duplicate heading; indented, prose, fenced, and blockquoted non-relations. |
| Target handling | Permitted target directories; source-page declarer ignored; aliases/headings/blocks rejected; missing target emits both `broken_wikilink` error and `missing_relation_target` warning. |
| Topology | Self-link, two-page cycle, longer cycle, duplicate same edge, and two distinct incoming superseders. |
| Compatibility | Legacy relation-bearing page has no Feature 06 metadata requirement; valid relation link supplies existing orphan coverage; generic alias/heading wikilinks outside relations remain valid. |
| Safety | Byte-identical wiki snapshot before/after lint; unchanged raw source; no cache, temporary, receipt, index, or log write; unchanged finding schema and warning-only exit code. |
| Regression | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests` passes. |

## Pilot and Authorization Gate

Use a disposable Git repository with non-sensitive source and interpretive
pages. Record two qualitative checks: a provenance trace and a supersession
decision, each with a citation path. Confirm core Obsidian reading/editing and
backlinks plus the supported Markdown renderer/exporter; record any Dataview
interpretation only when it is already available, without installing or using
it. Implementation and pilot evidence passed on 2026-08-12 in
`../evidence/feature-07-pilot.md`. Default guidance remains gated on the full
suite and passed pilot evidence.

## Sources Consulted

- [LLM Wiki v2](https://gist.github.com/rohitg00/2067ab416f7bbe447c1977edaaa681e2)
  — roadmap concepts only; its broad automation claims are not adopted.
- [agentmemory](https://github.com/rohitg00/agentmemory) — implementation
  reference for provenance and supersession ideas; not a dependency.
- [Wikilinks and Named Edges](https://gist.github.com/ChristopherA/151aefa6a6bde1ce4fa6b1182656cebe)
  — proposed Markdown relation mechanism.
- [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
  — baseline immutable-source, generated-wiki, and schema model.
