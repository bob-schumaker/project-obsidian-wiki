---
type: feature-spec
status: approved
priority: must
---

# Feature 01: Foundation Contracts

## Objective

Define versioned, backward-compatible generated-wiki artifacts that later
analysis and apply commands can consume consistently.

## Requirements

- [MUST] FC-001: `init` creates an index-linked `purpose.md` with a generic,
  inert default. It is not an analysis or apply input, and no command claims an
  agent consulted it.
- [MUST] FC-002: The transaction MVP defers source-card prose and opaque
  payloads. It may include an existing mechanically generated provenance-only
  card, but must neither copy raw source material nor label prose factual or
  semantically correct.
- [MUST] FC-003: Plan and payload schemas have an explicit version. Read-only
  commands never migrate or rewrite legacy content.
- [MUST] FC-004: Legacy wikis continue to receive non-mutating compatibility
  behavior and remediation guidance. Generalized migration is deferred until
  the core transaction loop has pilot evidence.

## Acceptance Criteria

- Given a new wiki, when `init` succeeds, then `purpose.md` exists and is
  linked from `index.md`.
- Given a legacy wiki, when a read-only command runs, then no generated file is
  changed and documented migration guidance is available.
- Given a legacy wiki, when an MVP command encounters missing new artifacts,
  then it reports the documented compatibility behavior without rewriting them.
