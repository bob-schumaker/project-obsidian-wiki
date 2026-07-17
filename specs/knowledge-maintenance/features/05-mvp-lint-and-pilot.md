---
type: feature-spec
status: draft
priority: should
---

# Feature 05: MVP Lint and Pilot

## Objective

Validate the transaction core conservatively and use a small pilot to decide
whether deferred enrichment features justify further specifications.

## Requirements

- [MUST] LP-001: Lint remains read-only and reports stable code, severity,
  remediation, schema-version behavior, and fixture coverage for every new MVP
  finding.
- [MUST] LP-002: Lint detects an incomplete transaction recovery record and
  reports a stable blocking finding; analyze and apply refuse until idempotent
  rollback recovery completes.
- [MUST] LP-003: The pilot proves repeatable analysis, secret rejection,
  successful apply, stale source/target rejection, hostile-plan rejection, and
  injected replacement failure recovery using a small, non-sensitive Markdown
  source plus an unchanged-repeat case.
- [SHOULD] LP-004: Pilot evidence identifies whether a separate specification
  is warranted for relations, profiles, richer lint, packet sizing, or
  evidence-navigation evaluation.

## Acceptance Criteria

- Given an incomplete recovery record, when lint runs, then it returns a stable
  blocking finding and remediation.
- Given each core pilot scenario, when its fixture runs, then the documented
  transaction outcome is observed.
- Given a completed pilot, when outcomes are reviewed, then deferred work is
  either declined or captured in a separately approved specification.
- Given the pilot runs, when its fixtures complete, then their commands and
  non-sensitive results are recorded with the package test evidence.
