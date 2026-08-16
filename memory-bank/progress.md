# Progress

## Working

- The repository contains the reusable Project Obsidian Wiki skill package, helper, templates, references, and unit tests.
- A durable memory bank now records observed project context.
- Curated Graphify routing includes reviewed work items and excludes generated
  graph state; it also includes `specs/`. Local instructions define GitNexus
  impact guardrails.
- Features 01–05 implement the plan-before-apply ingest transaction: exact
  approved bytes, bounded drift checks, and rollback-only recovery. Source
  changes after analysis do not invalidate an approved plan.
- Feature 06 supplies quality metadata, health signals, optional workflow
  assets, and pilot evidence; Feature 07 adds minimal advisory typed relations.
- Feature 08 adds opt-in query evidence packets, offline fixtures, a
  non-sensitive pilot, and human-reviewed sample records.
- Feature 09 adds optional `tldr` and `source_kind` authoring guidance without
  changing helper behavior.
- Feature 10 is committed as a proposed specification only. Its potential
  freshness, quality-v2, query-regression, and read-only review-plan work has
  no implementation approval.
- Legacy bootstrap/local-marketplace distribution was retired in favor of the
  router package and operator-managed packaged plugin lifecycle.

## In Flight

- No runtime implementation work is currently in flight.

## Remaining

- Maintain the memory bank as package behavior or conventions change.
- RAG, publishing, and UI work remain out of scope.
- Feature 10 requires explicit implementation approval before any helper work.
- Deferred ideas require their own approved specifications, including
  claim-level evidence IDs, context-size reporting, profiles/calibration,
  freshness evaluation, generated semantic summaries, and review-queue
  automation.

## Risks or Follow-ups

- Use a separate task-control or handoff artifact if future work needs execution planning or restart state.
