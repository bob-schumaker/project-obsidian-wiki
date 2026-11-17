---
type: adoption-review
feature: 17
status: complete
date: 2026-11-17
---

# Feature 17 Upstream Adoption Review

## Candidate

- Canonical source: [`AgriciDaniel/claude-obsidian`](https://github.com/AgriciDaniel/claude-obsidian)
- Immutable revision: `ad67087cad22ad84cc3288f915588ae42c0c2b44`
- Retrieved: 2026-11-17 UTC
- Upstream author: Agrici.Daniel; repository license copyright identifies
  AgriciDaniel (AI Marketing Hub).
- Reviewed material: `WIKI.md` lines 132–152 (source and claim ledger design),
  the root `LICENSE`, and commit metadata and changed-file list. The commit
  changes `CHANGELOG.md`, `claude_obsidian/checkpoint.py`,
  `claude_obsidian/hook_adapter.py`, `scripts/contextual-prefix.py`, and three
  tests. Those executable files are outside the candidate material proposed
  for this feature and were not executed or imported.

## Intended Local Use

- Capability gap: human-followable citations on source notes and explicit
  links between source notes and source-associated entity cards.
- Expected users: Project Wiki authors maintaining a repo-local wiki.
- Existing overlap: Feature 02 defines receipt identity, Feature 07 defines
  advisory provenance links, and the current authoring guide has no citation
  or associated-entity contract. Feature 17 keeps those systems distinct.
- Candidate boundary: review only the cited ledger section as context for the
  separately specified user requirement. No ledger, claim assessment, source
  scoring, raw capture, transaction schema, command, script, or dependency is
  proposed for local use.

## Provenance and License

- License identifier: MIT.
- License evidence: root [`LICENSE` at the reviewed revision](https://github.com/AgriciDaniel/claude-obsidian/blob/ad67087cad22ad84cc3288f915588ae42c0c2b44/LICENSE).
- Applicability: the root license covers software and associated
  documentation at the frozen revision and permits copying subject to its
  notice conditions.
- Attribution: no text, schema, code, or other expressive material is copied.
  Feature 13 retains a descriptive link to the cited section and commit; this
  review records the provenance and disposition.

## Execution Surface

| Surface | Purpose | Required permissions | Evidence reviewed |
| --- | --- | --- | --- |
| `WIKI.md` lines 132–152 | Describes source and claim ledgers and their assessment semantics | Read-only | [Frozen section](https://github.com/AgriciDaniel/claude-obsidian/blob/ad67087cad22ad84cc3288f915588ae42c0c2b44/WIKI.md#L132-L152) |
| Root `LICENSE` | License terms for repository material | Read-only | [Frozen license](https://github.com/AgriciDaniel/claude-obsidian/blob/ad67087cad22ad84cc3288f915588ae42c0c2b44/LICENSE) |
| Changed Python files and tests in the commit | Upstream runtime changes unrelated to the proposed local capability | None; not imported or executed | [Commit file list](https://github.com/AgriciDaniel/claude-obsidian/commit/ad67087cad22ad84cc3288f915588ae42c0c2b44) |

## Findings

| Severity | Finding | Evidence | Disposition |
| --- | --- | --- | --- |
| Note | The reviewed section separates source identity from prose but also defines claim ledgers, authority/review states, and claim assessments. | `WIKI.md` lines 132–152 | Reject these mechanics; they exceed and conflict with Feature 13's boundaries. |
| Note | The local feature's source references and entity links come from explicit user requirements; no upstream schema is needed. | Approved Feature 17 spec | Implement the user-defined authoring contract independently. |
| Note | No prompt-injection instruction, credential handling, executable code, external service, dependency, or permission request occurs in the reviewed section. | Static review of the cited section | No security blocker for the independent local work. |

## Adaptation Map

| Upstream element | Treatment | Local destination | Attribution or validation |
| --- | --- | --- | --- |
| Source/claim ledger schema and claim assessment | Reject; not copied or reimplemented | None | Feature 13's exact source link remains descriptive only. |
| User-defined source citations, associated entities, and bidirectional note links | Independently author | Feature 17 guide and optional templates | Validate with a disposable synthetic authoring pilot and package checks. |

## Decision

- Result: `reject` adoption of the upstream ledger design.
- Rationale: the proposed source/claim ledgers introduce authority, freshness,
  review-state, and claim-assessment semantics that Feature 13 explicitly
  excludes. They are unnecessary for navigational citations and user-requested
  author/entity links.
- Blocking conditions: none for the independently specified Feature 17 work;
  this decision prohibits importing the reviewed ledger mechanics.
- Required validation after implementation: synthetic examples for every
  citation class; safe-locator and identity-ambiguity cases; matching explicit
  note/entity links; full Project Wiki package suite; and Markdown lint.
