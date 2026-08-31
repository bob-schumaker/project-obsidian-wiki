---
type: implementation-spec
status: complete
priority: should
created: 2026-08-30
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/11-corbell-transferable-knowledge-workflows.md
---

# Feature 11D: Additive Lifecycle Metadata and Human Gates

## Objective

Add one optional, inspectable lifecycle marker to authored interpretive pages
without changing the behavior of pages that do not use it. The marker makes
the page’s declared maintenance state visible while preserving the existing
separation between deterministic findings, confidence, human review, and
human-authorized acceptance or supersession.

This child is intentionally validation-only. It does not provide a lifecycle
mutation command, infer transitions, accept pages, supersede pages, delete
pages, change ranking or retention, or create a lifecycle database. Authors or
an explicitly authorized human workflow may edit the field through existing
repo-local mutation controls; this helper only reads and validates it.

## Scope and metadata contract

The optional frontmatter field is a single scalar on pages under the generated
wiki’s `concepts/` or `synthesis/` directory:

```yaml
lifecycle: draft
```

Allowed values are exactly:

| Value | Meaning | Authority to advance |
| --- | --- | --- |
| `draft` | Incomplete or being prepared. | Authorized agent or human |
| `review-needed` | Created or materially changed and awaiting review. | Deterministic review may identify it; human or authorized workflow changes it |
| `accepted` | Human accepted for durable use. | Human only |
| `superseded` | Human-authorized replacement exists for an explicit scope. | Human only |

The field is absent by default and absence preserves current behavior. The
field is not a substitute for `confidence`, `human_reviewed`, `quality_contract`,
or relation metadata. A scalar value must appear exactly once; duplicate,
empty, list-valued, or unknown values are invalid. A lifecycle field on a
source, entity, overview, index, log, or other out-of-scope page produces a
bounded warning and does not alter that page.

The helper must not write, normalize, remove, or transition the field. In
particular, no automated path may set `accepted` or `superseded`, and the
presence of either value is not machine proof that a human performed the
action. The field remains author-declared metadata.

## Analysis and output contract

Extend existing read-only `lint` analysis to validate lifecycle metadata. No
new command is required for v1. Findings use the existing finding shape and
ordering. Define only these new codes:

- `invalid_lifecycle_metadata`: an interpretive page has zero, multiple, or
  invalid scalar lifecycle values;
- `lifecycle_out_of_scope`: a non-concept/non-synthesis page declares
  lifecycle metadata.

The finding must identify the page, use warning severity, avoid source
excerpts, and provide a manual remediation that does not claim automated
acceptance. Pages without the field produce no lifecycle finding. Existing
lint, JSON lint, review-plan, query, ingest, extraction, discovery, relation,
and review-artifact behavior remains unchanged when the field is absent.

The lifecycle value is not included in Feature 11C review artifacts in v1,
because 11C snapshots existing review evidence and does not add metadata
semantics. A later feature may explicitly authorize lifecycle-aware reporting.

## Implementation route and boundaries

Use the existing standard-library-only helper and development-router route:

1. Add a pure frontmatter lifecycle validator using the repository’s existing
   scalar parsing conventions.
2. Add the validator to the existing lint analysis without changing analysis
   ordering for pages without lifecycle metadata.
3. Reuse existing finding rendering, canonical JSON, path safety, recovery
   boundaries, and read-only behavior.
4. Add focused tests and one authored command-surface note explaining that
   lifecycle is lint-validated metadata, not a setter command.

Implementation is limited to the helper, focused/package tests, and authored
guidance. Do not add a setter, transition engine, state store, migration of
existing pages, automatic human-review claim, scheduled job, model/network
integration, or retention/ranking behavior.

## Validation and pilot

Focused tests must cover:

- absent lifecycle metadata on concepts, synthesis pages, and legacy pages;
- each allowed state on concept and synthesis pages;
- duplicate, empty, list-valued, and unknown values;
- lifecycle metadata on source/entity/index/log/out-of-scope pages;
- exact finding code, severity, path, message/remediation shape, and ordering;
- unchanged page/frontmatter/index/log/receipt hashes after lint;
- unchanged plain lint and JSON output for pages without the field;
- no command or helper path that writes or transitions lifecycle state.

The disposable pilot must use a temporary Git repository with clean legacy
pages, each valid state, malformed metadata, and an out-of-scope declaration.
Run plain lint, JSON lint, and review-plan modes; record exit statuses,
findings, unchanged hashes, and the absence of any lifecycle mutation in
`evidence/feature-11d-pilot.md`.

The required package validation commands are:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_lifecycle.py'
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_lint.py'
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
```

Acceptance requires the focused lifecycle suite and full package suite to pass,
with the existing lint suite still green and no generated-wiki file hash
changed by the pilot.

## Delivery handoff

Use `core-development:development-router` with the existing Python
`unittest` validation route. Deliver the four F11D tasks in order. Promotion
requires the full package suite, the disposable pilot, and evidence that
accepted/superseded remain human-authorized and are never set by automation.

This plan is ready to execute under its stated gates.
