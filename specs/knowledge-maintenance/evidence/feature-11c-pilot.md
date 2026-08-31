---
type: pilot-evidence
feature: 11C
status: passed
date: 2026-08-30
---

# Feature 11C Pilot Evidence

## Scope

The pilot used disposable Git repository
`/private/tmp/feature-11c-pilot.fIt1R7` with the package helper. It contained
one low-confidence concept page with a stale `date_updated` value, one clean
synthesis page, and index links for both pages. The pilot did not use a live
Obsidian vault, model, network service, or existing project wiki.

## Commands and results

```text
git init
python3 .../obsidian_wiki.py init
python3 .../obsidian_wiki.py review-artifact concepts/ideas.md --report reports/ideas.json --as-of 2026-08-30
  review-artifact: wrote report (findings=1, review_plan_items=1)
python3 .../obsidian_wiki.py review-artifact synthesis/summary.md --report reports/summary.json --as-of 2026-08-30
  review-artifact: wrote report (findings=0, review_plan_items=0)
python3 .../obsidian_wiki.py review-artifact concepts/ideas.md --report reports/ideas-repeat.json --as-of 2026-08-30
  review-artifact: wrote report (findings=1, review_plan_items=1)
cmp reports/ideas.json reports/ideas-repeat.json
  pass
python3 .../obsidian_wiki.py review-artifact sources/missing.md --report reports/rejected.json --as-of 2026-08-30
  review-artifact: no report written (code=subject_invalid)
test ! -e reports/rejected.json
  pass
```

The concept report contained the explicit `stale_page` finding and the
existing Feature 10 `low_confidence` review-plan component. The synthesis
report was empty and had no review-plan item. Both reports contained the
explicit `as_of` date and subject SHA-256 descriptor.

## No-mutation and compatibility evidence

SHA-256 snapshots of every file under the generated wiki were identical before
and after report generation. The subject pages, `index.md`, `log.md`, and
receipts were not changed. Existing report paths were also exercised by the
focused contract tests and were refused without replacement.

Validation passed:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_review_artifact.py'
  Ran 4 tests in 15.948s — OK
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_lint.py'
  Ran 68 tests in 94.671s — OK
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -q
  Ran 199 tests in 56.515s — OK
```

## Limitations and disposition

This pilot validates the single-page external report boundary only. Bulk
reporting, in-wiki metadata, semantic contradiction/data-gap interpretation,
model enrichment, and report consumption remain deferred as specified.

Recommendation: promote Feature 11C implementation and pilot evidence. The
four F11C tasks are complete under the child specification’s stated gates.
