---
type: implementation-spec
status: complete
priority: should
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/05-mvp-lint-and-pilot.md
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
---

# Feature 06a: Quality Metadata and Interpretive Pages

## Objective

Add an additive, human-legible quality contract for generated wiki pages while
preserving the distinction between factual source summaries and interpretive
concept/synthesis pages.

## Requirements

- [MUST] QM-001: Define a documented finite confidence vocabulary. It expresses
  support available to the page author; it is not a helper-generated truth or
  factual-verification claim.
- [MUST] QM-002: Define a human-only review field. The deterministic helper
  must never set or promote that field.
- [MUST] QM-003: Apply the fields additively. Existing pages without them stay
  valid; malformed or unknown values receive stable advisory findings.
- [MUST] QM-004: Keep source summaries factual. Cross-source reasoning,
  contradictions, counter-arguments, and data gaps belong in concept or
  synthesis pages.
- [MUST] QM-005: Define `## Counter-arguments` and `## Data gaps` conventions
  for new or materially revised concepts and syntheses. Content may say that no
  evidence is currently known, but may not imply research that did not happen.
- [SHOULD] QM-006: Define a reviewed contradiction callout containing linked
  competing pages, the disagreement, and a pending/resolved status. It must not
  automatically resolve or overwrite either position.

## Acceptance Criteria

1. Template and skill guidance use one documented confidence vocabulary and
   one human-only review-field contract.
2. Legacy pages lint without forced migration; malformed optional metadata is
   reported without mutation.
3. New concept and synthesis fixtures show the two quality sections, while
   source-summary fixtures are not required to contain interpretive analysis.
4. The helper has no code path that sets human-review status or derives a
   confidence score from page content.

## Resolved Decisions

- `quality_contract: v1`, `confidence`, and `human_reviewed` apply only to
  newly created or materially revised concept and synthesis pages. The
  confidence vocabulary is `high`, `medium`, `low`, or `uncertain`; only a
  human may set `human_reviewed: true`.
- The contradiction callout uses the Feature 06 `> [!contradiction]` shape.
  Missing or malformed v1 metadata and required sections are advisory lint
  warnings; legacy and exempt pages remain valid without migration.
