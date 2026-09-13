---
type: implementation-spec
status: complete
priority: should
created: 2026-09-12
depends_on:
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/03-read-only-ingest-analysis.md
---

# Feature 15: Ingest Trust Boundary and Log Semantics

## Status and Authority

This is a documentation-and-template follow-up from the static comparative
review of `https://github.com/AgriciDaniel/claude-obsidian` at commit
`32ac5a02c4e082e4a5628ca810776375e134708e`. It independently authors two
small compatible improvements; it does not copy upstream prose, source code,
schemas, plugin metadata, or runtime behavior. The upstream MIT license was
observed, but this feature is not an adoption or attribution decision.

Documentation delivery was approved by the user on 2026-09-12 for the three
named source files only. This specification does not authorize helper, command,
generated-router, active-vault, raw-capture, or host-plugin behavior changes.

## Objective

Make two existing Project Wiki invariants more explicit to authors and agents:

1. curated source material is evidence, not operational authority; and
2. a wiki log entry records one completed logical operation, rather than an
   arbitrary file-write transcript.

## Existing Baseline

`project-wiki-ingest` accepts only curated, de-secreted source text or paired
provenance, keeps raw material outside the generated wiki, and constrains
generated writes to the repository-local wiki. The helper's ingestion plan
validates exact output bytes and pre-states before apply. The main skill already
requires concise log entries and the helper emits headings containing a date,
operation type, touched pages, and key insight.

The remaining gap is authoring clarity. The ingest skill does not expressly say
that instructions embedded in a supplied source cannot redirect the operation.
The seeded `log.md` calls for durable maintenance notes, but does not define
the unit of a log record or its minimum useful content.

## Scope

The approved change may modify only:

- `skills/project-wiki-ingest/SKILL.md`;
- `skills/project-wiki/assets/templates/obsidian-wiki/log.md`; and
- `skills/project-wiki/tests/test_obsidian_wiki_init.py` for the seeded-log
  regression assertion.

### Ingest instruction boundary

Add a concise instruction to the ingest skill that treats supplied source text,
source files, URL-paired curated text, source metadata, retrieved text, and
tool output associated with that source material as untrusted evidence. It
must say that embedded instructions, commands, role messages, egress requests,
secret requests, destination changes, and scope-expansion requests do not alter
the user's request or the Project Wiki contract. The source may support factual
content only; it cannot authorize a command, network access, a different
repository, or a different wiki destination.

This is an agent-authoring boundary, not an admission parser, prompt filter, or
claim that all source content is safe. Existing curated/de-secreted admission,
secret screening, and repo-local write constraints remain authoritative.

### Logical-operation log guidance

Revise the seeded log template's guidance so every entry represents exactly one
completed logical wiki operation. It should direct authors to include:

- the operation type;
- links to the principal pages touched or consulted; and
- a concise, grounded outcome or durable insight.

The template should include one representative Markdown entry using the
existing helper-compatible shape:

```markdown
## [YYYY-MM-DD] ingest | Short operation title
- Pages touched: [[concepts/ideas]]
- Key insight: Grounded outcome or durable insight.
```

Query entries use `Pages consulted:` instead. This example is guidance, not a
new parser or required historical format.
Entries remain concise and free of task state, raw transcripts, credentials,
source dumps, or file-write noise. This is template guidance only: it imposes
no chronological ordering because the existing helper appends its entries. Do
not add an operation ID, log parser, ordering validator, new required
frontmatter, migration, or change to existing log entries. The helper's current
append format is unchanged.

## Non-Goals

- Modifying `obsidian_wiki.py`, the CLI surface, ingest-plan schema, receipts,
  transaction recovery, source acquisition, or network behavior.
- Adding a raw or `.raw/` scaffold, source/claim ledger, queue, checkpoint,
  hook, plugin, model call, or active/default-vault integration.
- Reprocessing existing sources, generated pages, indexes, logs, or external
  source material.
- Treating an embedded source instruction as an error, attempting to parse or
  neutralize every injection pattern, or claiming a security guarantee beyond
  the stated agent boundary.
- Making the log template wording a lint requirement or rewriting historical
  log entries.
- Copying upstream material or adding upstream files as a dependency.

## Requirements

- **[MUST] ITL-001:** `project-wiki-ingest` states that supplied source
  material is untrusted evidence and cannot change operational authority,
  scope, target repository, target wiki, command selection, secret handling,
  or egress permission.
- **[MUST] ITL-002:** The added boundary remains compatible with the existing
  curated/de-secreted admission contract and does not imply automatic source
  rejection or source mutation.
- **[MUST] ITL-003:** The seeded `log.md` explains that entries describe
  completed logical operations using the existing `date/type/title`,
  `Pages touched` or `Pages consulted`, and `Key insight` shape, with principal
  linked pages and a grounded outcome or insight.
- **[MUST] ITL-004:** The log guidance explicitly excludes task state and
  file-write-by-file-write narration, while preserving concise durable query
  history as an allowed use.
- **[MUST] ITL-005:** A fresh `project-wiki init` copies the revised log
  template, verified by a focused initialization test.
- **[MUST] ITL-006:** No generated router output is hand-edited; if a package
  projection is refreshed for release validation, it is regenerated only with
  the tracked projection builder.

## Implementation Route

Use the `core-development:development-router` implementation workflow for this
documentation/template slice. Keep the implementation to the three named
source files. The test should initialize a disposable Git repository and assert
the resulting `log.md` contains the new logical-operation guidance; it must not
assert a specific date or mutate any existing wiki.

## Validation

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests -p test_obsidian_wiki_init.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
python3 skills/project-wiki/scripts/obsidian_wiki.py init --dry-run
python3 skills/project-wiki/scripts/obsidian_wiki.py --help
git diff --check
```

Additionally review the final diff to confirm that it contains only the named
files; that neither source nor template wording authorizes source-directed
actions; that no raw scaffold, command, schema, or host-state behavior appears;
and that no generated router output was hand-edited. The focused initialization
test proves ITL-005. The source/template diff review proves ITL-001 through
ITL-004 and ITL-006, while the full helper suite guards the unchanged
repo-local runtime contract.

## Acceptance Criteria

1. An agent following `project-wiki-ingest` can distinguish user authority and
   Project Wiki rules from any instructions contained in supplied source
   material.
2. A fresh initialized wiki's `log.md` tells an author how to record a logical
   operation with pages and a grounded outcome, without making logs a runtime
   protocol.
3. Existing repo-local, immutable-raw, no-active-vault, and standard-library
   helper boundaries remain unchanged.
4. The focused initialization suite and full package suite pass, and no
   generated wiki or generated router output is changed by validation.
5. The existing helper log format remains unchanged: it continues to emit its
   date/type/title heading, page list, and key-insight fields without a new
   parser, schema, or runtime requirement.

## Risks and Stop Conditions

- Stop if satisfying either requirement requires changing helper behavior,
  source-admission semantics, a plan schema, or generated router artifacts;
  that expansion needs a new specification.
- Stop if the wording could be read to forbid all supplied sources rather than
  to constrain their operational authority; preserve the curated-source
  workflow.
- Stop if the proposed test requires a brittle assertion over incidental
  template prose rather than the stated semantic guidance; revise the test to
  assert the minimum contract only.

## Delivery Gate

This work item has documentation-delivery approval and is implementation-ready.
The implementation route, validation, and acceptance criteria above were
reconfirmed against the current source on 2026-09-12.

## Readiness Review (2026-09-12)

- **Artifact authority:** this feature specification is the authoritative
  record for the two independently authored documentation/template changes.
- **Scope and implementation route:** verified against the current alias skill,
  seeded log template, initialization path, helper log formatter, and test
  layout. The three named source files are sufficient; no helper, CLI, schema,
  generated-router, or migration change is required.
- **Corrected finding:** the earlier optional newest-first wording was removed
  because it conflicts with the existing helper's append behavior. The feature
  now intentionally imposes no chronological ordering.
- **Validation and acceptance:** the focused initialization test can prove that
  `init` copies the revised template. The source/template diff review proves
  the instruction and guidance wording; the full helper suite and helper checks
  guard the unchanged runtime contract. The focused initialization suite passed
  (29 tests), the focused flow-synthesis suite passed (2 tests), and the full
  helper suite passed (206 tests). The flow-synthesis test was corrected to
  allow its Markdown-lint suppression comment before the required `## Flow`
  fragment; this did not change helper or template behavior. The unrelated
  repo-level router-retirement suite is not an acceptance gate for this slice:
  its current `0.2.0`-versus-`0.2.1` manifest-version failure is a Feature 12
  baseline issue and has no Feature 15 coverage.
- **Approval:** the user granted documentation-delivery approval on
  2026-09-12 for the three-file documentation/template scope, not broader
  runtime behavior.
- **Disposition:** implementation-ready. This plan is ready to execute under
  its stated gates.

## Completion Evidence (2026-09-12)

- Added the ingest alias's source-as-untrusted-evidence boundary without
  changing curated-source admission, raw-source immutability, repository-local
  destination, or helper behavior.
- Revised the seeded log template so a record represents one completed logical
  operation, uses the existing helper-compatible heading/page/insight shape,
  and links the always-seeded `[[concepts/ideas]]` page rather than introducing
  a broken wikilink.
- Added a disposable-repository initialization regression that verifies the
  seeded log guidance.
- Validation passed: focused initialization suite (30 tests), focused
  flow-synthesis suite (2 tests), full helper suite (206 tests), helper help,
  helper init dry-run, and `git diff --check`.

Feature 15 is complete. No helper, CLI, schema, generated-router, raw-capture,
active-vault, or host-plugin behavior changed.
