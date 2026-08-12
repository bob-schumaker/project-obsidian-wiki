---
type: feature-spec
status: complete
priority: must
---

# Feature 02: Source Admission and Receipts

## Objective

Extend existing secret and provenance validation so unsafe input is rejected
before analysis or persistence, while safely identifying unchanged admitted
input.

## Requirements

- [MUST] SR-001: Admission runs before plan generation, receipt persistence,
  or any generated write for `--text`, `--file`, and URL provenance.
- [MUST] SR-002: A rejected source emits only a safe location/category finding;
  it never emits matched text, excerpts, hashes, cards, queue items, log
  entries, or receipts.
- [MUST] SR-003: An admitted receipt records normalized content SHA-256, a safe
  stable locator, and schema/tool version. It excludes credentials, private URL
  query parameters, and machine-specific absolute paths. Informational times
  are excluded from plan identity and no-op comparison.
- [MUST] SR-004: Identical admitted input follows a documented no-op policy:
  when the safe locator and normalized content hash match an existing receipt,
  the generated vault remains byte-for-byte unchanged and returns a
  deterministic skip reason.
- [MUST] SR-005: Source move, source change, and source unavailable have
  defined behavior and fixture coverage. Identical normalized content at a new
  safe locator creates a distinct provenance receipt using the shared content
  hash; it is not a no-op. Source-unavailable findings create no receipt.
- [MUST] SR-006: Imported content is data only; it cannot supply command-line
  options, templates, or authoritative frontmatter instructions.

## Acceptance Criteria

- Given secret-bearing input, when admission runs, then no generated artifact
  or log entry is created and the output contains no secret value.
- Given unchanged admitted input, when processing is requested again, then all
  generated-wiki bytes are unchanged.
- Given a renamed source with identical admitted content, when receipt matching
  runs, then it creates a distinct receipt without exposing either unsafe
  locator detail or source content.
