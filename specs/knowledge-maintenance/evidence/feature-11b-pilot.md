---
type: validation-evidence
status: passed
feature: 11B
date: 2026-08-30
---

# Feature 11B Pilot Evidence

## Scope

The pilot used a uniquely named disposable Git repository under
`/private/tmp/feature11b-pilot/repo` with one non-sensitive Markdown source,
an initialized repo-local wiki, and an external `out/` report directory. No
pilot files were added to this repository.

## Commands and results

- `git init`: passed.
- `obsidian_wiki.py init --quiet`: passed; the disposable wiki was created.
- `source-extract docs/design.md --plan out/one.json`: passed with exit `0`,
  `items=4`, and `findings=0`.
- A second report at `out/three.json` was generated from the unchanged source:
  passed with exit `0` and identical bytes to `out/one.json`.
- `cmp out/one.json out/three.json`: passed.
- Source SHA-256:
  `b4e489e0f5807fc1ffd32ccba62136e906fc08be3871a531302dc629dcd81921`.
- Both report SHA-256 values:
  `90ba86ffe0cde6ce75e02fa84b6bfd1ab43452beba41f2ad5761d5d9bec7e7d3`.
- Reusing an existing report path: passed; exit `1`,
  `source-extract: no plan written (code=report_invalid)`, and the original
  report bytes were preserved.
- Focused extraction suite: passed, 10 tests.
- Full package suite: passed, 195 tests.
- Helper `--help`: passed; `source-extract` is exposed.

## Contract coverage

The focused suite covers explicit labels and aliases, canonical signal
normalization, literal values and locations, duplicate locations, empty and
malformed frontmatter, fenced/indented/list exclusions, mixed fence safety,
item limits, byte/UTF-8/binary/secret rejection, outside and inside repository
boundaries, symlinks, recovery state, existing reports, and initialized-wiki
no-mutation behavior.

## Disposition

Promote. The bounded deterministic source-extraction command is implemented
and validated. Model enrichment, network access, recursive discovery, and wiki
mutation remain explicitly out of scope.
