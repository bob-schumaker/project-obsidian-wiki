---
type: pilot-evidence
feature: 11D
status: passed
date: 2026-08-30
---

# Feature 11D Pilot Evidence

## Scope

The pilot used disposable Git repository
`/private/tmp/feature-11d-pilot.u0trDy` with the package helper. It contained
concept pages using `draft`, `review-needed`, and `accepted`, a synthesis page
using `superseded`, one malformed `unknown` value, and one out-of-scope source
declaration. It used no live vault, model, network service, or existing target
wiki.

## Commands and results

```text
git init
python3 .../obsidian_wiki.py init
python3 .../obsidian_wiki.py lint
  warning: invalid_lifecycle_metadata for concepts/bad.md
  warning: lifecycle_out_of_scope for sources/source.md
  exit 0
python3 .../obsidian_wiki.py lint --json
  lifecycle findings present with warning severity; exit 0
python3 .../obsidian_wiki.py lint --review-plan --json
  lifecycle findings present; exit 0
```

All four allowed lifecycle states produced no lifecycle validation finding.
The malformed interpretive declaration produced exactly
`invalid_lifecycle_metadata`; the source declaration produced exactly
`lifecycle_out_of_scope`. Diagnostics contained no source excerpts or secret
values.

## No-mutation and compatibility evidence

SHA-256 snapshots of every file under the generated wiki were identical before
and after all lint modes. The authored pages, frontmatter, `index.md`,
`log.md`, and receipts were unchanged. No setter or transition command exists;
the helper only reads lifecycle metadata.

Validation passed:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_lifecycle.py'
  Ran 4 tests in 1.066s — OK
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_lint.py'
  Ran 68 tests in 21.612s — OK
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -q
  Ran 203 tests in 55.477s — OK
```

## Limitations and disposition

The pilot validates author-declared metadata only. It cannot prove which actor
performed a human acceptance or supersession; the contract explicitly treats
those values as author-declared and keeps automation from setting them.
Lifecycle-aware review artifacts, transition history, setters, migration, and
retention/ranking behavior remain deferred.

Recommendation: promote Feature 11D implementation and pilot evidence.
