---
type: pilot-evidence
status: passed
feature: 07
date: 2026-08-12
spec: specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
---

# Feature 07 Pilot Evidence

## Scope

This disposable, non-sensitive repository pilot exercised the bounded typed
relation language implemented by Feature 07. The fixture contained a factual
source summary, an older concept, and a current concept whose sole
`## Relations` section declared:

```markdown
- derived_from::[[sources/pilot-evidence]]
- supersedes::[[concepts/older-approach]]
```

The current concept explains that its replacement scope is the pilot workflow;
the older concept remains intact.

## Results

| Check | Evidence | Result |
| --- | --- | --- |
| Provenance trace | `concepts/current-approach.md` points to `sources/pilot-evidence.md` through `derived_from`. | Passed: the target resolves as an ordinary wiki link and remains a factual source summary. |
| Supersession decision | `concepts/current-approach.md` points to `concepts/older-approach.md` through `supersedes`, with scope stated in prose. | Passed: both pages remain present; lint neither rewrote nor adjudicated either page. |
| Core Markdown/Obsidian form | The pilot uses an H2, Markdown list items, and ordinary `[[wikilinks]]`; no plugin, Dataview query, or custom format is involved. | Passed by source inspection. The package has no supported renderer/exporter runtime to test; ordinary Markdown remains the compatibility boundary. |
| Backlink compatibility | Existing generic wikilink extraction resolved both targets, and Feature 07 tests prove a valid relation target supplies ordinary inbound/orphan coverage. | Passed. |
| Read-only safety | SHA-256 hashes of all pilot wiki files, including `index.md` and `log.md`, were identical immediately before and after `lint --json`. | Passed: lint returned only the expected `missing_index_entry` warning for the intentionally unindexed older page. |
| Error/severity compatibility | Focused tests prove a missing relation target emits both `broken_wikilink` (error) and `missing_relation_target` (warning); warning-only topology checks exit zero. | Passed. |

## Regression Evidence

All package test modules passed on 2026-08-12:

```text
test_obsidian_wiki_lint.py: 66 tests
test_obsidian_wiki_init.py: 27 tests
test_obsidian_wiki_ingest.py: 55 tests
test_obsidian_wiki_query.py: 16 tests
```

The helper smoke checks also passed:

```text
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run
```

## Decision

The Feature 07 implementation and pilot pass their defined promotion evidence.
The relation language remains optional and advisory; it does not authorize
confidence scoring, retrieval changes, automatic lifecycle actions, or any
other deferred capability.
