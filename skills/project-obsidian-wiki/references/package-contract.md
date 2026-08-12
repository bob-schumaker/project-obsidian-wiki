# Project Obsidian Wiki Package Contract

## Source Of Truth

This repository is the hand-edited source of truth for the reusable Project
Obsidian Wiki Codex router plugin. The canonical source consists of the five
runtime skills and the tracked router catalogs, invocation, and test-free
projection builder.

The runtime cohort is:

- `project-obsidian-wiki`
- `obsidian-wiki-init`
- `obsidian-wiki-lint`
- `obsidian-wiki-query`
- `obsidian-wiki-ingest`

There is no bootstrap installer, direct-skill installer, or repository-local
marketplace exporter.

## Router Package Boundary

`scripts/build_router_plugin_source.py` projects the canonical runtime cohort
without any `tests/` subtree. `router-plugin-cohorts.yaml`,
`router-plugin-routers.yaml`, and `router-plugin-invocation.json` define the
reviewed router-packager inputs.

The projection and rendered router package are generated, non-source output
under `.router-plugin-source/` and `.router-plugin/`. They are never
hand-edited. The packaged plugin manager owns registration, installation,
updates, removal, and caches; normal wiki operations never perform those host
actions.

## Repo Boundary

Project Obsidian Wiki mutation happens only through `obsidian-wiki init`,
`lint`, `query`, or `ingest` modes run from inside the intended Git repository.
The helper resolves the Git root and operates only under
`<git-root>/<project-name>-llm-wki`.

Operational commands must not target Obsidian's active/default vault or accept
a vault-path override. Raw captures stay outside the generated wiki and remain
immutable.

## Non-Goals

- Do not create or manage a `<git-root>/<project-name>-llm-wki/raw/` scaffold.
- Do not install Obsidian plugins.
- Do not write generated wiki pages to global or default Obsidian vaults.
- Do not modify global Codex state or host plugin state from the helper.
- Do not store active task state, full transcripts, full logs, secrets, private
  data, or execution checkpoints in `<git-root>/<project-name>-llm-wki/`.
