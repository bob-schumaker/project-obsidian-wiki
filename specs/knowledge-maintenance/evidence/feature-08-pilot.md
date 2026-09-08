---
type: feature-pilot-evidence
status: human-reviewed
spec: specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
date_updated: 2026-08-12
---

# Feature 08 Pilot Evidence

## Deterministic Validation

- Full package suite: passed — 170 tests in 40.779 seconds.
- Focused query/init suites: passed — 49 tests.
- Helper help and `init --dry-run`: passed.
- The package remains standard-library-only; the tests and pilot used no model,
  network, background job, or external evaluator.

## Disposable-Repository Pilot

The pilot used an initialized temporary Git repository with one local
`concepts/grounded.md` page containing `date_updated: 2026-08-12`.

| Scenario | Result |
| --- | --- |
| Grounded query | `query --json --evidence --consulted '[[concepts/grounded#Grounded Query Evidence\|Pilot evidence]]'` returned one descriptor with canonical path, `[[concepts/grounded]]`, the exact on-disk SHA-256 `b1cb7dadadb91c53cbef141a55a121d238f0fc1ac5bf1f985383d89e6e59006e`, and literal `date_updated`. |
| Not-covered query | `query --json --evidence` for billing returned `"pages": []`, retained the existing not-covered guidance, and made no coverage, answer, freshness, or gap claim. |
| Refusal safety | Focused tests cover malformed syntax, traversal, a raw `.txt` target despite an existing `.txt.md` file, missing pages, and leaf/parent symlinks. Each exits 2 with no packet and no history write. |

## Sample Answer Records for Review

### Grounded sample

#### Claims

The pilot can identify an explicitly consulted local page by canonical path and
exact file bytes.

#### Evidence

- [[concepts/grounded]] — SHA-256:
  `b1cb7dadadb91c53cbef141a55a121d238f0fc1ac5bf1f985383d89e6e59006e`.

#### Inference

The page digest makes a later byte-for-byte comparison possible; it does not
verify the page's claim or authority.

#### Known gaps

This pilot does not establish source quality, completeness, or factual truth.

### Not-covered sample

#### Claims

No page was declared consulted for the pilot billing query.

#### Evidence

- No page was declared consulted for this query.

#### Inference

None.

#### Known gaps

This empty evidence packet does not establish whether the temporary wiki covers
billing. Consult relevant pages or ingest a non-sensitive billing architecture
source before making any factual billing claim.

## Human Review Gate

The grounded and not-covered samples were reviewed by the project owner on
2026-08-12 for citation coverage, explicit inference separation, and stated
gaps. No approval outcome or findings were stated with either review. This
record records human review only; it does not represent an automated approval.
