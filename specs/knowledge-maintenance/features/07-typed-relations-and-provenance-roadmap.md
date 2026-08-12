---
type: roadmap-addendum
status: proposed
priority: could
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
---

# Feature 07: Typed Relations and Provenance Roadmap

## Purpose

Investigate a small, Markdown-native next step for the repo-local wiki after
Feature 06: opt-in typed relations and explicit provenance/supersession
records. This is a roadmap item, not implementation authorization.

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

## Proposed Narrow Slice

If separately approved, the first implementation slice should:

1. Define an opt-in, finite relation vocabulary for interpretive `concepts/`
   and `synthesis/` pages only: `derived_from` and `supersedes`. Defer any
   additional predicate until a pilot shows a distinct use case.
2. Use the following pilot-only canonical form on an eligible page: one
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

   The first pilot accepts target-note links only: no alias, heading, block, or
   embed syntax. It reuses the helper's existing path-aware, repo-local
   wikilink normalization and containment rules; relation parsing must not
   broaden link traversal or resolve outside the generated wiki.
3. Treat every valid relation as a directed edge from the current page to its
   resolved target. Declarers remain limited to `concepts/` and `synthesis/`,
   including legacy pages there; `sources/` pages never declare relations.
   `derived_from` may target a generated `sources/`, `concepts/`, or
   `synthesis/` page. `supersedes` may target a generated `concepts/` or
   `synthesis/` page only. Add read-only advisory lint for malformed relation
   syntax, unsupported, ambiguous, or missing targets, and structurally
   ambiguous `supersedes` relationships (self-links, cycles, and multiple
   superseders). Existing plain wikilinks and legacy pages remain valid. A
   relation-bearing legacy page does not acquire Feature 06 metadata or section
   requirements merely by declaring a relation.
4. Define a manual supersession convention: the newer page links to the older
   page, states the scope of replacement, and preserves the older page and its
   history. The compatibility pilot evaluates whether an older-page notice is
   needed for discoverability; the helper never rewrites, deletes, ranks, or
   resolves either page.
5. Add a provenance convention that distinguishes a factual source-page link
   from an interpretive `derived_from` relationship. Source summaries remain
   factual under the current contract.

### Diagnostic and Noninterference Contract to Validate

Relation recognition is a second, advisory interpretation over ordinary
wikilink processing. A missing relation target retains the existing
`broken_wikilink` error and additionally produces the relevant relation
warning; relation parsing never suppresses, replaces, downgrades, or changes
the sort, severity, or exit behavior of an existing finding. A successfully
resolved canonical relation target continues to count as its embedded ordinary
wikilink for Feature 06 inbound-link/orphan coverage. Malformed or unresolved
relation text does not provide inbound coverage.

All relation findings are warnings with path, line, explanation, remediation,
and the existing stable finding order; relation findings with the same existing
sort keys break ties by predicate then target path. The proposed codes are:

| Code | Applies when | Remediation |
| --- | --- | --- |
| `malformed_typed_relation` | A line in the canonical section is not one permitted predicate followed by exactly one target-note wikilink, or the page has a second `## Relations` H2. | Use one canonical list line in the sole section. |
| `unsupported_relation_target` | A syntactically valid relation targets a disallowed page class or uses an alias, heading, block, or embed target form. | Use a contained target-note link in the permitted endpoint class. |
| `missing_relation_target` | A canonical target has no existing normalized resolution. | Create the intended page or correct the target note. |
| `ambiguous_relation_target` | A canonical target has more than one existing normalized resolution. | Use a path-qualified unambiguous target note. |
| `supersedes_self_link` | A valid resolved `supersedes` edge targets its declaring page. | Link to the earlier distinct page or remove the relation. |
| `supersedes_cycle` | Valid resolved `supersedes` edges form a directed cycle. | Remove or revise the circular assertion manually. |
| `multiple_superseders` | More than one distinct valid resolved `supersedes` edge targets one page. | Review the manual replacement scopes; lint does not adjudicate them. |

Topology checks consider only valid, resolved, contained `supersedes` edges.
`multiple_superseders` is structurally exact, while any practical replacement
ambiguity remains a human judgment because scope is required prose and is never
parsed.

## Explicit Non-Goals

- Confidence calculation, time decay, automatic forgetting, or relevance
  ranking.
- Vector/BM25 search, embeddings, RRF, a graph database, MCP server, hooks,
  scheduled work, or automatic session capture.
- Automatic entity extraction, contradiction resolution, page merging, or
  writes performed by lint/query.
- Dataview, an Obsidian plugin, or its inline-field semantics as a dependency.
- Any effect from a relation on confidence, `human_reviewed`, quality-contract
  status, query results or ranking, page validity, visibility, or lifecycle
  state.
- Team synchronization, access-control design, or importing agentmemory,
  iii, or another external runtime.

## Questions to Resolve Before a Feature Specification

| Question | Required evidence |
| --- | --- |
| Is the pilot syntax compatible with target tooling? | A disposable-wiki pilot covering core Obsidian reading, editing, and backlinks plus the supported Markdown renderer/exporter. Record whether `predicate::` has a harmless Dataview interpretation when Dataview is present; no Dataview installation, query, index, or dependency is allowed. |
| Which relation vocabulary produces useful, unambiguous authoring? | A human-reviewed, annotated, non-sensitive sample that exercises every predicate; reject unused predicates and record any conflation before setting a final vocabulary. |
| Can lint parse relations without changing existing wikilink behavior? | Focused parser fixtures for canonical lines, invalid contexts, unsupported aliases/fragments, missing/ambiguous targets, self-links, cycles, and multiple superseders, plus the full package suite. |
| Does the convention improve a real query or maintenance task? | At least two preselected qualitative tasks: one provenance trace and one supersession decision. Record a baseline and relation-assisted result with citations; make no retrieval-quality claim. |
| Are richer lifecycle ideas justified? | Separate design and evaluation proposal with metrics, threat model, provenance, rollback, and human-review controls. |

## Promotion Gate

Do not create helper behavior from this document alone. Promote it to an
implementation feature only after the compatibility pilot, vocabulary review,
read-only safety evidence, and explicit user approval. Read-only safety
evidence must prove byte-identical wiki state before and after lint; unchanged
raw sources; no cache, temporary, receipt, index, or log writes; and preserved
plain-wikilink, error-severity, and exit-code behavior. All relation findings
remain advisory. Keep Feature 06's quality contract independent: a relation
can provide context for an author's confidence statement but must not
automatically alter it.

## Sources Consulted

- [LLM Wiki v2](https://gist.github.com/rohitg00/2067ab416f7bbe447c1977edaaa681e2)
  — roadmap concepts only; its broad automation claims are not adopted.
- [agentmemory](https://github.com/rohitg00/agentmemory) — implementation
  reference for provenance and supersession ideas; not a dependency.
- [Wikilinks and Named Edges](https://gist.github.com/ChristopherA/151aefa6a6bde1ce4fa6b1182656cebe)
  — proposed Markdown relation mechanism.
- [LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)
  — baseline immutable-source, generated-wiki, and schema model.
