---
type: implementation-spec
status: ready-for-implementation
priority: should
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/05-mvp-lint-and-pilot.md
implements:
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/06b-read-only-health-signals.md
  - specs/knowledge-maintenance/features/06c-optional-workflow-assets.md
  - specs/knowledge-maintenance/features/06d-pilot-and-rollout.md
---

# Feature 06: Wiki Quality Workflows

## Outcome

Add an additive quality contract and read-only health signals to the generated
repo-local wiki. The release makes uncertainty, human review, interpretive
gaps, disconnected pages, and exact-name collisions visible without granting
the helper semantic authority or expanding its filesystem/network authority.

This specification is ready for implementation. It is intentionally one
bounded release composed of the four child work packages; the decisions in this
document are authoritative where a child document still lists a decision as
open.

## Scope

The implementation includes:

1. Additive `confidence`, `human_reviewed`, and `quality_contract` metadata for
   generated concept and synthesis pages.
2. `Counter-arguments` and `Data gaps` conventions plus a stable contradiction
   callout format for those interpretive pages.
3. Read-only lint findings for metadata shape, missing quality sections,
   orphan pages, and exact normalized-name collision candidates.
4. An optional, inert Obsidian Bases dashboard template.
5. Manual conversation-filing and research-policy guidance only; no new helper
   command, external tool use, or automated workflow.
6. Focused tests, a full package-suite run, and a small non-sensitive pilot.

## Non-Goals

- Mutating, moving, resolving, downloading, or owning raw sources.
- New CLI subcommands, `init` flags, external integrations, scheduled jobs,
  background work, dependency installation, Git operations, or web research.
- RAG, embeddings, qmd integration, automatic source scoring, helper-generated
  summaries, contradiction resolution, synonym detection, or page merging.
- Transcript-derived caches, active task state, or automatic conversation
  capture.
- Changes to path-aware wikilink normalization, existing broken-link severity,
  or existing lint exit-code behavior.

## Invariants

- Operations resolve the Git root and remain within `<git-root>/<project-name>-llm-wki/`.
- Raw sources outside the generated wiki remain immutable.
- Lint is read-only: it writes no pages, index, log, receipt, cache, or
  temporary file.
- Every existing initialized or legacy wiki remains valid without metadata
  migration.
- Generated source summaries remain factual; interpretation and cross-source
  reasoning remain limited to concepts and synthesis pages.
- Human review is never asserted, promoted, or inferred by the helper.
- Existing mutations continue to keep `index.md` and `log.md` consistent and
  use the current persisted-content safety validation.

## Resolved Contract

### Metadata

The quality contract applies only to newly created or materially revised
`concepts/` and `synthesis/` pages. Their frontmatter uses:

```yaml
quality_contract: v1
confidence: high | medium | low | uncertain
human_reviewed: false
```

- `confidence` represents the page author's stated support level. It is not a
  machine-generated score or claim of verification.
- `human_reviewed: true` is reserved for a human. Agents and the deterministic
  helper may create or revise pages with `false`, but must never change it to
  `true`.
- Pages without `quality_contract: v1` are legacy or out of scope for this
  release. Lint does not require new fields or sections on them.
- A `quality_contract: v1` page must use all three fields. `quality_contract`,
  `confidence`, and `human_reviewed` values are unquoted scalar values on their
  own frontmatter lines; malformed YAML outside this narrow supported shape is
  reported, not repaired.

### Interpretive Sections

Each `quality_contract: v1` concept or synthesis page includes these H2
headings, exactly once each:

```markdown
## Counter-arguments

## Data gaps
```

The sections may say that no counter-evidence or gap is currently known, but
must not imply an unperformed search. Source summaries, entities, overview,
purpose, index, log, and agent/readme pages are exempt.

An explicit disagreement uses this callout shape:

```markdown
> [!contradiction] Short description
> Evidence: [[page-a]] conflicts with [[page-b]] on the stated claim.
> Status: unresolved
```

`Status` is `unresolved` or `reviewed`. The callout is agent-authored prose;
the helper does not parse, create, validate, resolve, or edit it in this
release.

### Lint Findings

All new findings are warnings, preserve the current finding schema, and exit
zero when they are the only findings.

| Code | Applies when | Remediation |
| --- | --- | --- |
| `invalid_quality_metadata` | A page declares `quality_contract: v1` but omits a required field or uses a value outside the resolved vocabulary. | Correct the frontmatter manually. |
| `missing_counter_arguments` | A v1 concept/synthesis page lacks exactly one `## Counter-arguments` heading. | Add the required section with supported evidence or an explicit absence statement. |
| `missing_data_gaps` | A v1 concept/synthesis page lacks exactly one `## Data gaps` heading. | Add the required section with known limitations or an explicit absence statement. |
| `orphan_wiki_page` | An eligible generated page has no inbound resolved wikilink from another eligible generated Markdown page. | Add a meaningful inbound link or document an exemption in a later specification. |
| `possible_duplicate_page_name` | Two eligible pages have the same normalized pathless basename after Unicode casefolding, whitespace collapsing, and removal of the `.md` suffix. | Review the pages; keep both, rename one, or merge only through a separately authorized change. |

For this release, orphan eligibility includes generated Markdown pages under
`sources/`, `entities/`, `concepts/`, and `synthesis/`, plus `purpose.md`.
`index.md`, `log.md`, `overview.md`, `README.md`, `AGENTS.md`, hidden files,
and any page outside those paths are exempt. Inbound links are calculated from
valid normalized wikilinks in eligible generated Markdown pages, including
`index.md` solely as an inbound-link source. A link to a missing page remains
the existing `broken_wikilink` error and is not counted as inbound coverage.

Duplicate candidates are deliberately exact, deterministic name collisions.
They do not inspect page body text, infer synonyms, or claim that either page is
wrong. Findings are sorted using the existing stable finding sort order.

### Optional Assets and Guidance

- Add `assets/templates/obsidian-wiki/meta/dashboard.base` as a static optional
  asset. Do not add it to `TEMPLATE_FILES`, copy it during `init`, or add an
  init flag. Document manual opt-in copying in the template README.
- The dashboard may query `confidence`, `human_reviewed`, and `date_updated`.
  Unsupported Obsidian versions simply ignore the optional file; helper
  behavior is unchanged.
- Extend the main skill with a manual conversation-filing protocol: classify
  durable content as concept, synthesis, or source summary only when the user
  asks to preserve it; create concise prose rather than a transcript; link
  existing pages; and update index/log through the existing safe workflow.
- Add an optional `research-policy.md` template outside the base init file list.
  It defines source preference and stop conditions for a user-authorized agent,
  but contains no executable command, browsing instruction, scheduler, or raw
  source write path.

## Implementation Plan

1. In `obsidian_wiki.py`, add bounded frontmatter helpers that read the first
   YAML-delimited block and recognize only the v1 scalar keys above. Preserve
   the standard-library-only requirement and treat unreadable files through the
   existing lint error path.
2. Add quality lint checks after Markdown discovery and before rendering.
   Reuse `extract_wikilinks`, `normalize_wikilink_target`, path containment,
   read-only file collection, and stable finding rendering. Do not alter query
   packet behavior or any mutation path.
3. Add templates/guidance for v1 concepts and synthesis, optional dashboard,
   and optional research policy. Do not alter source-summary content rules.
4. Add tests before or alongside each behavior. Extend lint and init fixtures;
   add query coverage only for the conversation-filing guidance contract if it
   changes helper-visible output. No helper command is added for filing.
5. Update the package skill, command-surface reference, and template README to
   distinguish v1 pages from legacy pages and make optional assets discoverable.
6. Run the focused suites, full package suite, and the non-sensitive pilot
   described below. Record results before marking the child specifications
   complete.

## Expected File Changes

- `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_lint.py`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_init.py`
- `skills/project-obsidian-wiki/SKILL.md`
- `skills/project-obsidian-wiki/references/command-surface.md`
- `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/README.md`
- New optional assets beneath
  `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/meta/`

No files outside the package source tree and target-repository pilot fixture
are expected to change.

## Test and Pilot Matrix

| Area | Required evidence |
| --- | --- |
| Metadata | Valid v1 values; each missing field; invalid enum; malformed frontmatter; and legacy no-metadata pages. |
| Sections | One missing section, duplicate heading, valid headings, and exempt source/entity/meta pages. |
| Orphans | Inbound index link, inbound nested-page link, no inbound link, root exemptions, invalid links, and symlinked paths. |
| Duplicates | Same basename in separate directories, case-only collision, distinct basenames, stable sorted output, and no file mutation. |
| Init/assets | Base scaffold excludes optional assets; optional asset contents are documented and remain inert. |
| Safety | Lint snapshot is byte-identical before/after; raw source is unchanged; no new subprocess, network, install, Git-write, or background behavior. |
| Regression | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests`. |

The pilot uses a disposable Git repository with a small non-sensitive source
note. It confirms repo-local containment, raw-source immutability, warning-only
lint exit behavior, preserved broken-link error behavior, and safe bounded
query logging. No real vault, external service, or Git remote is involved.

## Acceptance Criteria

1. A v1 concept or synthesis page with valid metadata and both required
   sections produces no Feature 06 warning.
2. Each invalid v1 contract condition emits exactly the documented stable
   warning with path and remediation; legacy and exempt pages do not produce a
   false positive.
3. Orphan and duplicate findings are deterministic, path-safe, non-semantic,
   and read-only; broken links remain errors with their existing behavior.
4. `init` retains its focused scaffold and does not create an owned raw
   directory or copy optional assets by default.
5. Optional dashboard and policy assets do not add a dependency, init option,
   helper command, subprocess, or external side effect.
6. The full package suite and the pilot pass with no raw-source mutation,
   transcript persistence, external write, or authority expansion.
