---
type: feature-spec
status: draft
priority: must
---

# Feature 01: Foundation Contracts

## Objective

Define versioned, backward-compatible generated-wiki artifacts that later
analysis and apply commands can consume consistently.

## Requirements

- [MUST] FC-001: `init` creates an index-linked `purpose.md` with a generic
  default. Query and analysis packets surface the purpose page; they do not
  claim to prove an agent consulted it.
- [MUST] FC-002: A source-card payload, when included in a reviewed plan,
  records safe provenance and bounded opaque proposed content without copying
  raw source material. The deterministic helper does not label that prose
  factual or semantically correct.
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

## Open Questions

- NEEDS CLARIFICATION: Is the first source-card payload included in the
  transaction core, or deferred until after the core pilot?
