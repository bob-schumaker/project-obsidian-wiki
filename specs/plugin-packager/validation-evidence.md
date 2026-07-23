---
type: validation-evidence
work_item: specs/plugin-packager/work-item.md
captured: 2026-07-22
status: complete
---

# Plugin Packager Validation Evidence

This record covers P008 and P009. The initial unauthenticated attempts are
retained below as diagnostic evidence; the final operator-authenticated
disposable session completed all required fresh-thread checks.

## Source State

- Git base revision: `57b92ad6d6ac3adf7c87056d2450dde1a9f24da7`.
- The implementation was an uncommitted worktree at capture. The rendered
  source fingerprint below, rather than the base revision alone, identifies
  the exact packager inputs.
- Catalog: [`plugin-packaging.json`](../../plugin-packaging.json).

## Reviewed Generated Artifact

- Plugin: `project-obsidian-wiki`
- Version: `0.1.0+codex.ff98c7dcf5dd`
- Source fingerprint: `ff98c7dcf5ddc2ed1f0cfea609684091e7f9a08f85089cf32f61fceb676d9978`
- Artifact digest: `da3a85e209965d251ea92dbe5eb4ec3690d862ba0808ee552714eaf182aeaded`
- Artifact count (excluding the self-referential receipt): `25`
- Rendered skills: `project-obsidian-wiki`, `obsidian-wiki-init`,
  `obsidian-wiki-lint`, `obsidian-wiki-query`, and `obsidian-wiki-ingest`.
- Excluded bootstrap skill: `obsidian-wiki-install`.

The receipt at
`plugins/project-obsidian-wiki/receipts/generation.json` independently records
the selected skills, canonical copied-file hashes/modes, manifest and
marketplace entry, renderer version, catalog digest, generated-artifact hashes,
and validation outcome. Generated output remains ignored and is not a
hand-edited source artifact.

## Commands and Results

All commands were run from the repository root with Python bytecode generation
disabled where applicable.

| Command | Result |
| --- | --- |
| `python3 -m unittest skills.project-obsidian-wiki.tests.test_obsidian_wiki_package skills.project-obsidian-wiki.tests.test_obsidian_wiki_install skills.project-obsidian-wiki.tests.test_plugin_packager` | 57 tests passed |
| `python3 -m unittest skills/project-obsidian-wiki/tests/test_obsidian_wiki_ingest.py` | 46 tests passed |
| `python3 -m unittest skills/project-obsidian-wiki/tests/test_obsidian_wiki_init.py` | 30 tests passed |
| `python3 -m unittest skills/project-obsidian-wiki/tests/test_obsidian_wiki_lint.py` | 56 tests passed |
| `python3 -m unittest skills/project-obsidian-wiki/tests/test_obsidian_wiki_query.py` | 16 tests passed |
| `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help` | Help exposes `plugin-plan` and `plugin-build` alongside legacy commands |
| `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-plan --json` | Valid build plan with the five-skill cohort and deferred host actions |
| `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-build` | Generated the repository-owned plugin tree and marketplace entry |
| Independent receipt/manifest/marketplace JSON and hash audit | Passed; exact artifact digest and 25 files above |

`git diff --check` also passed at capture.

## P009 Disposable-Home Pilot

The pilot used Codex CLI `0.145.0` and the explicit disposable paths below.
They were the only host configuration/cache locations modified, and both were
removed after the experiment:

```text
/private/tmp/project-obsidian-wiki-codex-pilot.lctY1L/home
/private/tmp/project-obsidian-wiki-codex-pilot.lctY1L/codex-home
```

Before marketplace registration, both directories existed but were empty; the
isolated CLI reported no marketplaces and `{ "installed": [], "available": [] }`.

| Pilot check | Result |
| --- | --- |
| Minimal fixture with the same repository-root / `.agents/plugins/marketplace.json` layout | Accepted as `pilot-fixture-marketplace`; `pilot-fixture` installed at its `0.1.0` cache path |
| Generated marketplace registration | Accepted as `project-obsidian-wiki-local` with source root `/Users/roschuma/Personal/project-obsidian-wiki` |
| Generated plugin installation | Accepted as `project-obsidian-wiki@project-obsidian-wiki-local`, version `0.1.0+codex.ff98c7dcf5dd` |
| Marketplace path resolution | CLI reported plugin source `/Users/roschuma/Personal/project-obsidian-wiki/plugins/project-obsidian-wiki` and the repository-root marketplace source |
| Build-metadata cache identity | A reversible catalog description change rendered/installled `0.1.0+codex.65f7ff571699`; its reported cache path differed from `…ff98c7dcf5dd`. The canonical catalog and generated artifact were then restored. |
| Explicit main/alias invocation and ordinary fresh-thread routing | Not proved. `codex exec --ephemeral` against the installed fixture reached the API but failed HTTP 401 because the deliberately empty `CODEX_HOME` contained no authentication material. No skill could be loaded before authentication. |
| Cleanup | Removed both installed pilot plugins, both marketplace registrations, and exactly `/private/tmp/project-obsidian-wiki-codex-pilot.lctY1L`. No normal host configuration was changed. |

Codex automatically exposed its `openai-curated` marketplace within the
disposable cache after the available-plugin inventory was queried. It was not
installed by this pilot and disappeared with the recorded temporary directory.

## Follow-up Authentication Check

A second disposable environment preserved the ordinary inherited process
environment while overriding only `HOME` and `CODEX_HOME`; it registered and
installed the generated plugin successfully at
`0.1.0+codex.ff98c7dcf5dd`. Its explicit main-skill fresh-thread invocation
still returned HTTP 401 before skill loading. This confirms that no exported
authentication mechanism is available to the pilot process. The second
environment, `/private/tmp/project-obsidian-wiki-codex-auth-pilot.nUR0jh`, was
also deregistered, uninstalled, and deleted.

## Completed Authenticated Discovery Check

The operator authenticated a third disposable session through Codex device
authorization. It used:

```text
/private/tmp/project-obsidian-wiki-codex-final-pilot.JW5WyR/home
/private/tmp/project-obsidian-wiki-codex-final-pilot.JW5WyR/codex-home
```

The session registered and installed the canonical generated artifact at
`0.1.0+codex.ff98c7dcf5dd`. Each check used a fresh ephemeral Codex thread in
the repository root with no tool execution:

| Prompt type | Result |
| --- | --- |
| Explicit main skill, `project-obsidian-wiki` | `main skill discovered.` |
| Explicit alias skill, `obsidian-wiki-init` | `alias skill discovered.` |
| Ordinary initialization request with no skill named | `project-obsidian-wiki:obsidian-wiki-init` |

The final ordinary-routing result is the installed plugin-qualified alias name,
which proves that Codex selected the generated alias skill for an initialization
request without being given a skill name. The plugin and marketplace were then
removed, and exactly `/private/tmp/project-obsidian-wiki-codex-final-pilot.JW5WyR`
was deleted, removing the disposable credentials and cache. No normal host
configuration was changed.
