# Feature 12 — Project-Wiki Skill Namespace Evidence

Date: 2026-08-30

## Scope and migration boundary

The source package now exposes exactly `project-wiki`, `project-wiki-init`,
`project-wiki-lint`, `project-wiki-query`, and `project-wiki-ingest`. The
source manifest and invocation both specify version `0.2.0`.

Install `project-wiki` through the packaged-plugin manager. An older installed
Project Obsidian Wiki package remains untouched and may be removed only by a
separately confirmed manager action. This delivery did not publish, install,
update, or remove a global Codex plugin.

## Generated-package disposition

Preflight found existing ignored `.router-plugin-source/` and `.router-plugin/`
roots. The user separately approved their removal; they were then replaced by
fresh generated output. The source builder emitted a 24-entry projection
receipt. The rendered output is `.router-plugin/project-wiki`; it is ignored
and was generated, not hand-edited.

## Validation

The following commands succeeded:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_router_plugin_retirement.py'
# Ran 3 tests: OK

PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
# Ran 205 tests: OK

python3 skills/project-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-wiki/scripts/obsidian_wiki.py init --dry-run
git diff --check
```

The help output identifies `project-wiki`. The dry run made no changes and
reported the existing untracked `project-obsidian-wiki-llm-wki/` test/workspace
wiki as skipped; that generated wiki name is deliberately outside this feature.

Using the resolved packaged-tool launcher:

```bash
python3 /Users/roschuma/.codex/plugins/cache/bob-schumaker-codex-support/plugin-distribution/0.1.0+corpus.dd6503838d60/skills/plugin-distribution/scripts/toolchain/codex_packaging_toolchain_launcher.py router-packager plan --repo-root . --invocation router-plugin-invocation.json --format json
python3 /Users/roschuma/.codex/plugins/cache/bob-schumaker-codex-support/plugin-distribution/0.1.0+corpus.dd6503838d60/skills/plugin-distribution/scripts/toolchain/codex_packaging_toolchain_launcher.py router-packager apply --repo-root . --invocation router-plugin-invocation.json --format json
```

Both commands reported surface `project-wiki`, plugin ID
`local/project-wiki/project-wiki`, output `.router-plugin/project-wiki`, version
`0.2.0`, and the exact five-skill roster above. The plan verified the 24-entry
source projection receipt. No package publication or installation was run.

## Retired-name scan

The bounded active-surface scan found no retired runtime/package identifiers.
The only retained legacy text is the established `PROJECT-OBSIDIAN-WIKI` managed
guidance delimiter, which intentionally remains unchanged to avoid an unrelated
target-repository marker migration. Format-describing paths under
`assets/templates/obsidian-wiki/` and historical specifications/evidence are
also out of scope for the clean package-identity rename.
