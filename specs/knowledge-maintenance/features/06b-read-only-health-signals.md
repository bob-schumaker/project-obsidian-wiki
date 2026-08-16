---
type: implementation-spec
status: complete
priority: should
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/05-mvp-lint-and-pilot.md
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
---

# Feature 06b: Read-Only Health Signals

## Objective

Extend lint with deterministic structural signals that improve wiki navigation
and maintenance without adding semantic inference or mutation.

## Requirements

- [MUST] HS-001: Report orphan coverage-candidate pages with no inbound
  resolved wikilinks. Explicitly exempt `index.md`, `log.md`, `overview.md`,
  and other documented roots.
- [MUST] HS-002: Validate the shape and allowed values of any Feature 06a
  metadata using bounded standard-library parsing. Malformed frontmatter must
  not crash lint or produce an unsafe write.
- [MUST] HS-003: Give every finding a stable code, severity, path, explanation,
  and actionable remediation consistent with the existing lint JSON contract.
- [SHOULD] HS-004: Report possible duplicate concepts only for deterministic
  signals such as normalized title or filename collision. Describe each signal
  as a candidate; never infer synonyms, merge pages, or rewrite links.
- [MUST] HS-005: Preserve lint's read-only behavior, symlink protections,
  existing broken-link semantics, and exit-code compatibility.

## Acceptance Criteria

1. Fixtures cover true orphans, every exempt root, inbound links with normalized
   paths, missing pages, and symlinked paths.
2. Metadata fixtures cover absent, valid, malformed, and unknown values without
   requiring a YAML dependency.
3. Duplicate-candidate fixtures prove stable ordering and no false claim of a
   semantic duplicate.
4. A pre/post filesystem snapshot proves lint writes no page, index, log,
   receipt, or cache content.

## Resolved Decisions

- Orphan and duplicate checks cover `purpose.md` and pages under `sources/`,
  `entities/`, `concepts/`, and `synthesis/`. `index.md`, `log.md`,
  `overview.md`, README/agent/meta pages, and all other non-eligible roots are
  exempt. Inbound links are collected from eligible pages and `index.md`.
- The implemented finding codes use warning severity for additive health
  signals. Absent Feature 06 metadata on legacy or exempt pages produces no
  finding; malformed or invalid v1 metadata is an advisory warning.
