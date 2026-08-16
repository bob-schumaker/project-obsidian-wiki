---
type: implementation-spec
status: complete
priority: must
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/05-mvp-lint-and-pilot.md
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/06b-read-only-health-signals.md
  - specs/knowledge-maintenance/features/06c-optional-workflow-assets.md
---

# Feature 06d: Pilot and Rollout

## Objective

Establish the evidence gate required before quality-workflow changes become
approved defaults or are represented as ready for implementation.

## Requirements

- [MUST] PR-001: Review Feature 05 pilot evidence before approving any Feature
  06 child. Record the decision and the applicable child scope.
- [MUST] PR-002: Run focused compatibility tests for initialized and legacy
  wikis, including absent metadata and unsupported optional assets.
- [MUST] PR-003: Run the complete package test suite after each approved child
  implementation and retain non-sensitive validation evidence.
- [MUST] PR-004: Conduct a small non-sensitive target-repository pilot proving
  lint's read-only behavior, raw-source immutability, repo-local containment,
  and index/log consistency for any conversation-filing path.
- [MUST] PR-005: Do not change default templates or guidance until the relevant
  child specification has passed its evidence gate and received explicit user
  approval.

## Acceptance Criteria

1. Each promoted child has a documented approval decision, focused test result,
   full-suite result, and pilot evidence where applicable.
2. The pilot proves no external side effects, raw mutation, transcript storage,
   background work, dependency installation, or Git operation.
3. A failed check leaves the relevant child proposed and prevents default
   guidance changes.

## Implementation Record

Feature 06a, 06b, and 06c were each approved, implemented, and promoted after
their scoped checks passed. Feature 06d completed the shared pilot/rollout
gate; the passed record is [Feature 06 Pilot Evidence](../evidence/feature-06-pilot.md).
No child was promoted solely because another child passed.
