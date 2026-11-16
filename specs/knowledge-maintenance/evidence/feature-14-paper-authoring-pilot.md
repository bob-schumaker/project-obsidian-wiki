---
type: pilot-evidence
feature: 14
status: passed
date: 2026-11-16
---

# Feature 14 Paper-Authoring Pilot Evidence

## Scope

The pilot used disposable Git repository
`/private/tmp/feature-14-template-pilot.FCwmKy` and the package helper. Its
source summaries used synthetic curated text: one complete-coverage paper, one
partial-coverage paper, and one existing-style paper without coverage
metadata. The wiki index and log were updated as part of authoring. No live
vault, model, network service, original source document, or package runtime
change was used.

Before copying either paper starter, the pilot confirmed that
`project-wiki init` did not place them in the generated wiki. It then copied
`paper-complete.md` and `paper-partial.md` from the package assets into
`sources/`, replaced their placeholders with fictional facts, and retained the
legacy-style note without a `source_coverage` field.

## Compatibility checks

From the disposable repository, the pilot ran:

```text
git init -q
helper=/Users/roschuma/Personal/project-obsidian-wiki/skills/project-wiki/scripts/obsidian_wiki.py
python3 "$helper" init --quiet
python3 "$helper" lint --json
python3 "$helper" query \
  'What did the synthetic paper report?' --json \
  --consulted sources/synthetic-paper-complete
python3 "$helper" ingest \
  --text 'Synthetic curated input for a read-only Feature 14 compatibility check.' \
  --title 'Synthetic analysis input' \
  --key-idea 'The existing analysis command accepts curated text without paper coverage behavior.' \
  --concept-review none-warranted \
  --new-page concepts/synthetic-analysis.md \
  --new-page-title 'Synthetic Analysis' \
  --new-page-reason 'Use a synthetic target to check the existing analysis contract.' \
  --analyze --plan /private/tmp/feature-14-template-pilot.FCwmKy/ingest-plan.json \
  --effective-date 2026-11-16 --json
```

- Lint reported the same five findings before and after read-only checks: four
  stale scaffold-page warnings and `concept_induction_needed` from the three
  synthetic source summaries. No coverage-specific finding appeared.
- Both optional starter files were absent after init and used only after
  manually copying them into the disposable wiki's `sources/` directory.
- Query returned the normal candidate-page packet, with no coverage-specific
  mode or helper-authored paper prose.
- The analysis plan retained its existing envelope fields
  (`admitted_content_sha256`, `effective_date`, `findings`, `format_version`,
  `locator`, `outputs`, `page_cap`, `plan_digest`, `receipt_status`, and
  `title`). It contained no `source_coverage` field.
- SHA-256 manifests of the generated wiki and of the legacy-style note were
  identical before and after lint, query, and analysis.

## Package Validation and User-Authorized Fix

The required package suite was first run after the template additions:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
Ran 206 tests in 78.258s
FAILED (failures=20)
```

All 20 failures were lint assertions that expect initialized wikis to be
clean. The helper's default init assets contained fixed `date_updated` values
more than 90 days old. In response to the user's request to fix the failures,
the approved scope was amended to stamp existing scaffold frontmatter dates
with the init date. This does not alter body text, optional paper-summary
assets, or existing wikis. A regression test checks generated dates.

After the fix, the targeted init and lint suites passed 99 tests. The full
package suite passed:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
Ran 207 tests in 73.822s
OK
```

## Disposition

The paper authoring guide, main-skill cross-reference, optional complete and
partial starters, package README guidance, and user-authorized init freshness
fix are implemented. The disposable compatibility pilot passed, and the full
package suite passes.

No source text or code was copied from the comparative DeepPaperNote reference.
