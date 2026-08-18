---
type: supporting-analysis
status: current
created: 2026-08-17
---

# Haystack-Supported Local Wiki Search Analysis

## Question

Would a Haystack-supported tool improve search of the repo-local generated
LLM-wiki enough to justify adding it to this package?

## Current Baseline

The query helper is deliberately index-first: it reads `index.md`, returns the
pages linked there as candidates, and requires the answering agent to inspect
relevant pages and cite direct claims. It does not scan every wiki file for a
normal query. The optional evidence packet records the exact identity of pages
that the agent explicitly consulted; it is not a retrieval engine.

This makes the curated index both the navigation point and an auditable
coverage boundary. It also keeps the deterministic helper standard-library
only and free of a retrieval runtime.

## What an Indexed Search Tool Would Change

An indexed Haystack integration would read the corpus while building or
refreshing an index, then search that index on later queries. Therefore, its
main potential advantage is not eliminating all reads; it shifts work from
query time to an indexing lifecycle and introduces index freshness and update
semantics.

Potential retrieval benefits are:

- lexical retrieval for exact names, terms, and phrases not surfaced by the
  curated index;
- semantic or hybrid retrieval for materially different wording of related
  concepts;
- metadata filtering by page type, source kind, or freshness fields; and
- reranking to propose a small set of pages for an agent to read.

Those results would remain candidates, not evidence. An answering agent must
still inspect selected pages, distinguish inference from direct claims, and
cite the consulted wiki pages.

## Fit With the Current Package

The present specification explicitly excludes RAG, embeddings, vector
databases, rerankers, and retrieval-stack work. A Haystack integration would
also conflict with the current standard-library-only helper boundary unless it
were isolated as a separate optional component.

For a modest, well-maintained wiki, the curated index-first workflow is
simpler, dependency-free, and easier to audit. Adding indexed retrieval now
would create operational work—index creation, invalidation, refresh policy,
dependency management, and evaluation—before there is evidence that index
navigation has insufficient recall.

## Recommendation

Do not add a Haystack-supported tool at this time. Treat it as a deferred,
opt-in retrieval experiment only if observed query failures show that relevant
pages are routinely missed, the wiki grows beyond practical index navigation,
or users need repeated semantic or metadata-filtered discovery.

Any future proposal should preserve the current index-first and citation
contracts, keep the tool read-only with respect to wiki content, make index
freshness observable, and evaluate recall, precision, grounding, and stale
index behavior against a local corpus before adoption. It must be specified
and approved separately; this analysis authorizes no implementation.

## Related Specifications

- [Knowledge-Maintenance Overview](../overview.md) — retrieval stacks remain
  outside the current scope.
- [Feature 08: Evidence-Backed Query Packets and Offline Evaluation](../features/08-evidence-backed-query-packets-and-evals.md)
  — query evidence and human answer review remain distinct from retrieval.
