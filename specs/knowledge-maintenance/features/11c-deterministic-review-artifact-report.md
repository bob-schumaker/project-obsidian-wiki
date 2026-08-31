---
type: implementation-spec
status: implementation-ready
priority: should
created: 2026-08-30
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/10-agentmemory-compatible-quality-enhancements.md
  - specs/knowledge-maintenance/features/11-corbell-transferable-knowledge-workflows.md
---

# Feature 11C: Deterministic External Review Artifact Report

## Objective

Provide a deterministic, model-free snapshot of existing review evidence for
one authored interpretive page. The command writes one new external JSON
report; it never rewrites the page, frontmatter, generated-wiki index or log,
receipts, or any other wiki file.

This child narrows the parent’s “review sidecar” idea to an external report in
v1. The report is non-authoritative, is not source evidence, and is not an
input to ingest or query. In-wiki review metadata, report registries, bulk
review, semantic contradiction analysis, and model/network enrichment are
deferred.

## Command contract

```text
obsidian-wiki review-artifact PAGE --report REPORT.json --as-of YYYY-MM-DD
```

`PAGE` is exactly one wiki-relative Markdown path below the generated wiki’s
`concepts/` or `synthesis/` directory, such as
`concepts/authentication.md`. It must resolve to an existing regular,
non-symlink UTF-8 file. Absolute paths, traversal, sources, entities,
overview.md, index.md, log.md, directories, and other wiki areas are rejected.
The page need not be indexed; applicable existing lint findings may appear in
the report.

`REPORT.json` must be a new repository-local path outside the generated wiki
and `.git`. Its parent must already exist and have no symlink component. The
report leaf must not exist or be a symlink. Use the existing safe containment,
recovery, canonical-serialization, and exclusive no-replace mechanisms.

`--as-of` is required and must be a valid ISO calendar date. It is both the
declared report date and the effective date for Feature 10 freshness checks;
the command must not read the wall clock. Ordinary `lint` and
`lint --review-plan` retain their current behavior and clock semantics.

The command refuses to write while ingest recovery is incomplete or the wiki
inventory contains an unreadable file or directory. It performs no model,
network, active-vault, or recursive external-source operation.

## Report contract

The report is canonical compact UTF-8 JSON with sorted keys and one final
newline:

```json
{
  "artifact_kind": "review_artifact",
  "as_of": "2026-08-30",
  "findings": [],
  "format_version": 1,
  "profile": "feature10_review_plan_v1",
  "review_plan": {"items": []},
  "subject": {
    "bytes": 1234,
    "kind": "concept",
    "path": "project-obsidian-wiki-llm-wki/concepts/authentication.md",
    "sha256": "sha256:<digest>"
  },
  "summary": {"findings": 0, "review_plan_items": 0}
}
```

`findings` are exactly the existing deterministic lint findings whose path
equals the subject path, with existing finding shape and stable ordering.
`review_plan.items` is the subject’s zero-or-one existing Feature 10 review
plan item, including its existing component shape, score, ordering, and action
text. It is not a second scoring system. Whole-wiki relation analysis may be
used when required to preserve existing inbound `supersedes` behavior, but
unrelated findings must not enter the report.

The report contains no excerpts, generated prose, inferred claims,
contradiction interpretation, acceptance assertion, model output, or
generation timestamp beyond `as_of`.

Exit behavior is:

- `0`: report written and analysis completed, regardless of subject findings.
- `2`: report written but analysis is partial or incomplete, with a bounded
  diagnostic; findings themselves do not make a complete report partial.
- `1`: no report written because validation, repository containment, recovery,
  inventory, or date checks failed.

Stable stdout is:

```text
review-artifact: wrote report (findings=N, review_plan_items=N)
review-artifact: no report written (code=CODE)
```

Failure codes are stable and limited to `subject_invalid`, `report_invalid`,
`as_of_invalid`, and `recovery_incomplete` (with an explicit bounded
inventory/analysis code if the implementation needs one). Diagnostics must
not disclose source excerpts, secret values, or absolute paths.

## Implementation route

Use the existing standard-library-only helper architecture:

1. Extract the current lint analysis assembly into one small shared internal
   function without changing its output.
2. Allow stale-page analysis to receive an optional effective date; ordinary
   lint continues to default to today.
3. Add the bounded subject validator and subject-only finding/review-plan
   projection.
4. Reuse relation analysis, `build_review_plan`, finding ordering,
   `canonical_json_bytes`, recovery gates, safe report containment, and the
   no-replace writer.
5. Register the command and add one authored command-reference entry.

Implementation is limited to the helper, focused tests, and authored command
guidance. Do not add a reviewer framework, report registry, metadata block,
template, alias-skill behavior, YAML dependency, model adapter, network
integration, or apply path.

## Validation and pilot

Focused tests and the package suite must cover:

- valid concept and synthesis subjects, clean and finding-bearing reports;
- v1/v2 quality findings, required sections, provenance, relation resolution,
  freshness, path drift, and all existing review-plan components;
- fixed-date behavior and byte-identical repeated reports;
- subject filtering without unrelated-page findings;
- missing, outside-scope, traversal, symlinked, invalid-UTF-8, and directory
  subjects;
- existing, in-wiki, outside-root, unsafe-parent, and symlinked report paths;
- recovery and unreadable-inventory refusal;
- unchanged subject, wiki, index, log, receipt, and whole-wiki hashes;
- byte-compatible plain `lint`, `lint --json`, `lint --review-plan`, and
  `lint --review-plan --json` when this command is unused.

The disposable pilot must use a temporary Git repository with concept and
synthesis pages covering clean, stale, quality, provenance, relation, and path
drift cases. Record command statuses, report schema and subject hashes,
deterministic reruns, rejection cases, no-replacement behavior, unchanged
wiki hashes, and no model/network invocation in
`evidence/feature-11c-pilot.md`.

## Delivery handoff

Use `core-development:development-router` and hand the child to
`deliver-ready-item` after the four F11C tasks below are executed. The
implementation must preserve Feature 10 output compatibility before pilot
promotion. No existing target wiki is migrated by this feature.

This plan is ready to execute under its stated gates.
