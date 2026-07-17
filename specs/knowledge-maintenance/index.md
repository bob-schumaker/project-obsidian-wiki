---
type: feature-spec-index
status: draft
created: 2026-07-16
---

# Knowledge-Maintenance Specifications

## Purpose

This folder is the specification authority for the Project Obsidian Wiki
plan-before-apply ingest initiative. It replaces the former standalone work
item and separates shared constraints from independently reviewable features.

## Reading Order

1. [Overview](overview.md) — shared outcome, constraints, and scope.
2. [Foundation Contracts](features/01-foundation-contracts.md) — versioned,
   inert purpose and legacy-compatibility contracts.
3. [Source Admission and Receipts](features/02-source-admission-receipts.md)
   — safe input handling and unchanged-source behavior.
4. [Read-Only Ingest Analysis](features/03-read-only-ingest-analysis.md) —
   inspectable exact-output plan generation.
5. [Approved Apply](features/04-approved-apply.md) — stale-plan rejection,
   path-safe staging, and rollback recovery.
6. [MVP Lint and Pilot](features/05-mvp-lint-and-pilot.md) — recovery-aware
   lint and evidence needed to evaluate the MVP.

## Status and Gates

- Mode: guided.
- Spec status: draft; council blocking questions are resolved, but user
  approval is still required before technical `plan.md` and `tasks.md`
  artifacts are created.
- Implementation status: not started.
- Deferred work remains explicitly out of the MVP until pilot evidence supports
  a separate feature specification.
