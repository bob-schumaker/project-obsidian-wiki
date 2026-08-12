---
type: implementation-work-item
status: implementation-ready
priority: must
created: 2026-08-11
supersedes:
  - specs/plugin-packager/work-item.md
---

# Retire Legacy Plugin Export and Bootstrap Distribution

## Outcome

Make the catalog-driven router package the only supported Project Obsidian Wiki
distribution surface. Remove the repository-local marketplace exporter and the
direct-skill/bootstrap installer paths now replaced by the packaged plugin
manager.

The replacement already exists and is the reviewed source of truth:

- `router-plugin-cohorts.yaml`
- `router-plugin-routers.yaml`
- `router-plugin-invocation.json`
- `scripts/build_router_plugin_source.py`

It produces the ignored router plugin artifact at
`.router-plugin/project-obsidian-wiki/`. The artifact exposes one router
surface, includes the canonical skill cohort without its test subtree, and
advertises the optional dashboard and research-policy assets.

## Decision

Use hard removal, with no compatibility shim.

The legacy implementation creates a second, incompatible distribution model:
it renders `plugins/project-obsidian-wiki/` and an entry in
`.agents/plugins/marketplace.json`, then asks operators to register that local
marketplace. The bootstrap path separately copies skill directories into a
global Codex skills directory. The packaged plugin manager replaces both
models, so retaining them would leave three competing installation stories.

This is an approved source-package breaking change. Existing legacy installs
remain on disk and are not modified, deleted, disabled, or migrated by this
work item. Operators who need those installations must keep their existing
copy or perform a separately authorized manual migration before upgrading.

## Scope

### Remove

Delete these legacy source files and their runtime entry points:

- `install.sh`
- `package.sh`
- `plugin-packaging.json`
- `skills/obsidian-wiki-install/SKILL.md` and its now-empty directory
- `skills/project-obsidian-wiki/scripts/plugin_packager.py`
- `skills/project-obsidian-wiki/scripts/direct_skill_cleanup.py`
- `skills/project-obsidian-wiki/tests/test_plugin_packager.py`
- `skills/project-obsidian-wiki/tests/test_direct_skill_cleanup.py`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_package.py`

From `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`, remove only the
legacy distribution code:

- `install` and `package` command implementations and parser registrations;
- `plugin-plan` and `plugin-build` command implementations and parser
  registrations;
- all direct-skill cleanup, restore, and recovery command implementations and
  parser registrations;
- installer/package constants, packaged-skill discovery, marker/integrity
  records, ledgers, archive generation, and helper functions reachable only
  from those removed commands.

Do not remove or alter the repo-local `init`, `lint`, `query`, or `ingest`
contracts, their aliases, their safety checks, or their target-repository
behavior.

### Rewrite active documentation

Update these active documents to name the router package and Codex plugin
manager as the only supported distribution route:

- `README.md`
- `skills/project-obsidian-wiki/SKILL.md`
- `skills/project-obsidian-wiki/references/command-surface.md`
- `skills/project-obsidian-wiki/references/package-contract.md`
- `skills/project-obsidian-wiki/references/testing.md`

The revised documentation must:

1. show how to build the test-free router projection and render the router
   package using the reviewed invocation catalog;
2. state that package-manager registration, installation, updates, and removal
   are explicit operator actions, outside normal wiki operations;
3. omit all direct-skill, bootstrap, local-marketplace exporter, receipt,
   archive, cleanup, restore, and recovery instructions; and
4. preserve the requirement that normal wiki operations never install or
   modify global Codex state.

`package-contract.md` remains useful as a package/source boundary document and
is rewritten rather than deleted. It must identify the six router-cohort
skills, the generated router artifact as non-source output, and the absence of
direct installation support.

### Keep as historical evidence

Keep the prior [Plugin Packager Work Item](work-item.md) and
[validation evidence](validation-evidence.md) unchanged. They document a
completed historical release; they must not remain linked from active
distribution documentation. This work item is the authoritative replacement
decision.

## Required Contract

### Supported distribution

- Canonical hand-edited sources remain `skills/` plus the tracked router
  cohort/router/invocation catalogs and projection builder.
- `scripts/build_router_plugin_source.py` is the sole in-repository projection
  step. It continues to exclude every `tests/` subtree from router input.
- The externally provided router packager consumes
  `router-plugin-invocation.json` and writes only ignored output under
  `.router-plugin-source/` and `.router-plugin/`.
- The generated router continues to advertise the optional dashboard and
  research-policy assets in its visible description.
- Installing, upgrading, removing, publishing, or registering the package is
  performed through the packaged plugin manager by an operator. The helper
  does not invoke host plugin commands or mutate global Codex directories.

### Removed command surface

After implementation, `obsidian_wiki.py --help` must not expose:

```text
install
package
plugin-plan
plugin-build
plugin-direct-skill-cleanup-plan
plugin-direct-skill-cleanup
plugin-direct-skill-restore-plan
plugin-direct-skill-restore
plugin-direct-skill-recovery-plan
plugin-direct-skill-recover
```

The installer alias `obsidian-wiki-install` must not be present in canonical
source or the rendered router cohort.

### Compatibility and safety

- The removal does not touch `~/.codex`, installed plugin caches, a target
  repository, a wiki, or a legacy direct-skill directory.
- No automatic migration, cleanup, uninstall, archive, or recovery mechanism
  replaces the deleted paths.
- Commands that remain continue to use only repository-local wiki paths and
  retain their existing raw-source immutability guarantees.
- Remove only obsolete generated-output ignore entries:
  `.agents/`, `plugins/`, and `dist/`. Retain `.router-plugin/`,
  `.router-plugin-source/`, and `.codex-plugin/router-plugin-packager/`.

## Implementation Tasks

- [ ] R001 Add focused regression assertions that the four repo-local helper
  modes remain in `--help`, the nine legacy commands are absent, and no
  installer alias is packaged by the router projection.
- [ ] R002 Remove the bootstrap installer alias, shell entry points, legacy
  catalog, exporter, cleanup module, legacy package tests, and all
  now-unreachable helper code/imports/constants.
- [ ] R003 Rewrite active README, main skill, command-surface, package
  contract, and testing documentation around the router package and operator
  plugin-manager lifecycle.
- [ ] R004 Remove stale ignored legacy output paths, while preserving ignores
  for the router projection, rendered router package, and packager working
  state.
- [ ] R005 Rebuild the router package from the tracked catalogs and verify its
  router description, six-member cohort, support assets, and lack of every
  `tests/` subtree and `obsidian-wiki-install` module.
- [ ] R006 Run focused and full validation, inspect the final tree for stale
  legacy names, and record the command outputs in a new retirement evidence
  note before declaring the work complete.

## Expected File Changes

| Action | Paths |
| --- | --- |
| Delete | `install.sh`, `package.sh`, `plugin-packaging.json`, `skills/obsidian-wiki-install/`, legacy exporter/cleanup scripts, and their three dedicated test files. |
| Modify | `.gitignore`, `README.md`, main helper, main skill, and active package/command/testing references. |
| Add | Focused removal/regression test(s) and `specs/plugin-packager/retirement-evidence.md`. |
| Retain | Router catalogs/projection builder and the previous work item/evidence as historical records. |

## Validation

Run after the implementation change:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run
python3 scripts/build_router_plugin_source.py
```

Then run router-packager `plan` and `apply` with
`router-plugin-invocation.json`, using the approved packaged-plugin toolchain.
Verify all of the following:

1. The rendered router description contains “optional dashboard and
   research-policy assets”.
2. The six retained skills are included and `obsidian-wiki-install` is absent.
3. No generated router input or output contains a `tests/` subtree.
4. `rg` finds no active documentation or executable reference to the removed
   command names, legacy plugin ID, legacy marketplace path, or bootstrap
   installer; prior historical specs are excluded from this check.
5. `git diff --check` passes, no legacy ignored output is created, and the
   pre-existing generated wiki remains untouched.

## Acceptance Criteria

1. A downstream user has exactly one documented distribution path: install
   the generated router package through Codex’s packaged plugin manager.
2. The repository contains no executable or user-facing direct-skill,
   bootstrap-package, or internal-marketplace-exporter path.
3. The helper’s retained command surface remains repo-local and does not
   modify global Codex or host plugin state.
4. The router package is reproducible from tracked source and still exposes
   the optional workflow assets to discovery.
5. Focused regression, full package tests, and router plan/apply validation
   pass, with evidence recorded before status is changed to `complete`.

## Risks and Stop Conditions

- Stop if the packaged plugin manager cannot install the rendered router from
  its generated artifact, or if the router packager requires untracked local
  state not captured by the invocation/catalogs.
- Stop if an identified supported consumer still requires direct installation
  or the legacy plugin ID; restore an explicit migration/compatibility phase
  rather than silently deleting its path.
- Do not delete installed copies, generated output outside this repository, or
  historical evidence as part of implementation.
