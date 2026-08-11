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
6. [MVP Lint and Pilot](features/05-mvp-lint-and-pilot.md) — implementation-
   ready recovery-aware lint and pilot evidence protocol for the MVP.
7. [Wiki Quality Workflows](features/06-wiki-quality-workflows.md) —
   implementation-ready contract integrating the child work packages below.
8. [Quality Metadata and Interpretive Pages](features/06a-quality-metadata-and-interpretive-pages.md)
   — proposed additive metadata and quality conventions.
9. [Read-Only Health Signals](features/06b-read-only-health-signals.md) —
   proposed deterministic lint enhancements.
10. [Optional Workflow Assets](features/06c-optional-workflow-assets.md) —
    proposed optional dashboard and agent-guidance assets.
11. [Pilot and Rollout](features/06d-pilot-and-rollout.md) — proposed
    approval, compatibility, and promotion gates for the Feature 06 children.

## Status and Gates

- Mode: guided.
- Spec status: approved for technical planning on 2026-07-17.
- Plan and task status: approved for implementation on 2026-07-17.
- Implementation status: Feature 05 complete; Feature 06 remains separately
  gated.
- Feature 05 pilot evidence is recorded and passed; Feature 06 remains a
  separately approved follow-on.
- Deferred work remains explicitly out of the MVP until pilot evidence supports
  a separate feature specification.
- Feature 06 is implementation-ready, but its child work packages retain their
  individual completion gates and the Feature 05 pilot remains required before
  default-guidance promotion.
