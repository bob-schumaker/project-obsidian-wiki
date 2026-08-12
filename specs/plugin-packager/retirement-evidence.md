---
type: validation-evidence
status: passed
created: 2026-08-11
spec: specs/plugin-packager/retirement-work-item.md
---

# Legacy Distribution Retirement Evidence

## Scope

This evidence validates hard removal of the internal marketplace exporter,
bootstrap installer, and direct-skill migration surface. The supported
distribution artifact is now the catalog-driven router package.

## Source Audit

| Check | Result |
| --- | --- |
| Legacy source files | `install.sh`, `package.sh`, `plugin-packaging.json`, installer alias, exporter/cleanup scripts, and dedicated legacy tests are absent. |
| Helper command surface | `obsidian_wiki.py --help` lists only `version`, `init`, `lint`, `query`, and `ingest`; all ten retired commands are absent. |
| Active docs | README, main skill, command surface, package contract, and testing reference describe only the router package and operator-managed plugin lifecycle. |
| Historical records | `specs/plugin-packager/work-item.md` and `validation-evidence.md` remain unchanged and are not linked from active distribution documentation. |
| Generated-output policy | `.agents/`, `plugins/`, and `dist/` are no longer ignored; router output and packager state remain ignored. The inspected legacy generated directories were removed. |
| Repo-local safety | `init --dry-run` reported no creation and did not modify the pre-existing `project-obsidian-wiki-llm-wki/` generated wiki. |

## Test Results

| Command | Result |
| --- | --- |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests` | 2 passed. |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests` | 160 passed. |
| `test_obsidian_wiki_init.py` | 27 passed. |
| `test_obsidian_wiki_lint.py` | 62 passed. |
| `test_obsidian_wiki_query.py` | 16 passed. |
| `test_obsidian_wiki_ingest.py` | 55 passed. |
| `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run` | Passed without a wiki mutation. |
| `git diff --check` | Passed. |

The focused helper runs cover every remaining file discovered in
`skills/project-obsidian-wiki/tests/`: init, lint, query, and ingest.

## Router Package Results

The reviewed router-packager `plan` and `apply` commands ran with
`router-plugin-invocation.json` after rebuilding the source projection.

- Plugin ID: `local/project-obsidian-wiki-router/project-obsidian-wiki-router`
- Router members: `project-obsidian-wiki`, `obsidian-wiki-init`,
  `obsidian-wiki-lint`, `obsidian-wiki-query`, and `obsidian-wiki-ingest`
- Router description includes “optional dashboard and research-policy assets”.
- Generated input and rendered output contain neither a `tests/` subtree nor
  an `obsidian-wiki-install` module.
- The rendered payload includes the optional dashboard and research-policy
  template assets.

## Completion Decision

All requirements in the retirement work item are satisfied. Existing external
legacy installs and caches were not modified; package-manager registration,
installation, updates, and removal remain explicit operator actions outside
this implementation.
