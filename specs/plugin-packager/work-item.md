---
type: implementation-work-item
status: proposed
created: 2026-07-22
---

# Plugin Packager Work Item

## Outcome

Add a deterministic, repository-local packager that distributes Project
Obsidian Wiki's runtime skills as a local Codex plugin marketplace. The
packager must preserve the current `skills/` tree as canonical source, render
a cohesive `project-obsidian-wiki` plugin, and provide enough structural and
hash evidence to safely test installation through the Codex CLI.

This work item is based on
`codex-plugin-packaging-guide.md` from the local `clinerules-roschuma`
repository. Its local-marketplace observations were tested with Codex CLI
0.145.0 on 2026-07-22; implementation must revalidate host commands and scope
against the target Codex version.

## Context

The repository currently ships a reusable skill package in `skills/` and a
separate bootstrap package, `obsidian-wiki-install`. The bootstrap contains
runtime skills beneath `assets/packaged-skills/`, then copies them into a
global direct-skill directory. That is useful for the existing installation
path, but it is not a plugin marketplace layout: Codex should discover plugin
skills directly under a plugin's `skills/` directory.

The five runtime skills form one cohesive workflow:

1. `project-obsidian-wiki`
2. `obsidian-wiki-init`
3. `obsidian-wiki-lint`
4. `obsidian-wiki-query`
5. `obsidian-wiki-ingest`

`obsidian-wiki-install` is intentionally excluded from the plugin cohort. A
plugin is already installed by Codex; retaining an in-plugin skill that copies
plugin-owned content to direct global skill roots would create an ambiguous
second distribution path.

## Constraints

- `skills/` remains the only hand-edited canonical skill source. Generated
  plugin and marketplace files are never hand-edited.
- Keep the helper Python standard-library only.
- Copy every runtime-required support file, not only `SKILL.md`. The main
  skill needs its helper, templates, and references in its generated skill
  directory.
- The generated marketplace is repository-local and contained beneath the
  repository root.
- Plugin manifest names match their containing plugin directory.
- Plugin versions use strict semantic versioning and change whenever rendered
  plugin content changes.
- Generation defaults to no pruning. It must never delete direct skills,
  installed plugin caches, user-owned marketplace entries, or source files.
- Do not modify host plugin configuration or install a plugin as part of
  ordinary generation. Host registration, installation, and removal remain
  explicit operator actions.
- Preserve the existing `install`, `package`, `install.sh`, and bootstrap
  behavior until a separately approved deprecation decision.
- Do not claim workspace, organization, or recipient-sharing behavior from
  local CLI validation.

## Proposed Source and Output Boundaries

```text
Canonical source (hand-edited)
skills/<runtime-skill>/**
skills/project-obsidian-wiki/scripts/obsidian_wiki.py
skills/project-obsidian-wiki/assets/**
skills/project-obsidian-wiki/references/**
plugin-packaging.json

Wholly owned generated plugin tree
plugins/project-obsidian-wiki/.codex-plugin/plugin.json
plugins/project-obsidian-wiki/skills/<runtime-skill>/**
plugins/project-obsidian-wiki/receipts/generation.json

Shared, entry-scoped registry state
.agents/plugins/marketplace.json
```

`plugin-packaging.json` is the single authoritative cohort and metadata
mapping. It must define:

- a format version;
- the `project-obsidian-wiki` plugin/cohort identifier and its ordered five
  runtime-skill members;
- `obsidian-wiki-install` as an explicit exclusion with the lifecycle reason
  above;
- the base plugin version and required publisher/interface metadata; and
- the maximum rendered discovery-description budget for the default cohort.

The catalog schema is JSON with these required fields:

```json
{
  "format_version": 1,
  "renderer_version": 1,
  "renderer_files": ["skills/project-obsidian-wiki/scripts/obsidian_wiki.py"],
  "marketplace": {"name": "...", "display_name": "..."},
  "plugins": [{
    "name": "project-obsidian-wiki",
    "base_version": "0.1.0",
    "description": "...",
    "members": ["project-obsidian-wiki", "obsidian-wiki-init", "..."],
    "author": {"name": "..."},
    "interface": {
      "display_name": "...",
      "short_description": "...",
      "long_description": "...",
      "developer_name": "...",
      "category": "Productivity",
      "capabilities": ["..."],
      "default_prompt": ["..."]
    }
  }],
  "exclusions": [{"name": "obsidian-wiki-install", "reason": "..."}],
  "default_description_budget": 0
}
```

Ellipses above stand for real, non-placeholder values. P001 accepts only these
catalog fields (plus optional `author.url`, `homepage`, `repository`, `license`,
and `keywords`), validates non-empty strings/arrays, caps `default_prompt` at
three entries of at most 128 characters, and rejects unknown fields. The
`renderer_files` list contains canonical repository-relative regular files only;
it is sorted, non-empty, and includes every file whose code can alter plugin
rendering. The renderer hashes those files as part of the fingerprint.
The renderer maps snake-case catalog interface keys to the plugin manifest's
camel-case interface keys. It renders the marketplace entry with the fixed
required policy `{"installation":"AVAILABLE","authentication":"ON_INSTALL"}`
and the catalog interface category. Optional URLs must be absolute `https://`
URLs. No app, MCP, hook, or asset field is emitted unless its real companion
file is added in a separately approved change.
`skills/*/SKILL.md` directories are the entire eligible set for this repository
at generation time. A directory is active when it is a real non-symlink
directory with a regular `SKILL.md`; each active skill must appear exactly once
in either `members` or `exclusions`. A member list is ordered and must contain
only active skills. The rendered discovery budget is the sum of the generated
runtime skill frontmatter `description` values, counted in Unicode code points.

Generation must reject missing, duplicate, inactive, or unaccounted-for
eligible skills. It must also reject metadata that would result in placeholders
or an invalid manifest. Do not duplicate cohort membership in skill frontmatter
or generated manifests.

## Copy and Ownership Rules

For every selected member, recursively copy every regular file and directory
below its canonical `skills/<member>/` root into the matching generated skill
root. Preserve relative paths, file bytes, and executable permission bits;
reject symlinks, special files, unreadable paths, traversal, and duplicate
destination paths. This intentionally includes future support files, such as
scripts, templates, references, fixtures, and tests, rather than relying on an
incomplete hand-maintained allow-list. The generation receipt records every
copied relative path, byte hash, and mode.

The packager owns only:

- the `plugins/project-obsidian-wiki/` directory when its prior receipt proves
  that directory was generated by this packager; and
- the one marketplace `plugins[]` object whose `name` is
  `project-obsidian-wiki` and whose source is exactly
  `{"source":"local","path":"./plugins/project-obsidian-wiki"}`.

All other marketplace root fields and plugin entries are user-owned. An absent
marketplace file is created from the catalog. An existing marketplace must be a
real, non-symlink regular JSON file with one matching `name`, an array-valued
`plugins`, and no duplicate plugin names. The build preserves unrelated entries
and their order and JSON values semantically (not their original whitespace),
appends the owned entry when absent, and replaces it only when it is
source-compatible and receipt-verified. A conflicting same-name entry,
malformed file, duplicate entry, or unproven existing plugin directory is a
no-write error.

Before replacing any output, the packager parses the prior receipt and
independently recomputes the recorded source fingerprint, plugin-tree artifact
digest, every copied file's hash/mode, and the owned marketplace entry. Receipt
presence alone never proves ownership. The exact rebuild state contract is:

| Current state | `plugin-build` result |
| --- | --- |
| Plugin and owned entry absent | Build. |
| Receipt-verified output, same fingerprint | No-op success. |
| Receipt-verified output, changed fingerprint | Rebuild without a force flag. |
| Receipt present but any verification mismatch | No-write failure. |
| Foreign plugin directory or conflicting marketplace entry | No-write failure. |
| Incomplete transaction journal | Recover first; do not build until recovery verifies. |

`plugin-build` has no `--force` flag. An exceptional manual replacement of a
foreign destination is a separate, explicitly authorized migration and is out
of scope for this packager.

## Generator Contract

Extend the deterministic helper with additive plugin commands, or add an
equivalently tested standard-library-only generator invoked by the helper:

```text
obsidian-wiki plugin-plan
obsidian-wiki plugin-build
```

`plugin-plan` performs no writes. It reports selected inputs, explicit
exclusions, support files, output paths, content digest/version, validation
findings, and deferred host actions. `plugin-build` first performs the same
validation, then replaces the owned plugin directory and its owned marketplace
entry only.

The version fingerprint is a SHA-256 digest of canonical JSON containing the
catalog format/renderer versions, the renderer implementation file hashes,
validated plugin metadata, ordered cohort membership, and each copied canonical
relative path, byte SHA-256, and mode.
It explicitly excludes all generated files, including `plugin.json`, the
marketplace, and the receipt. The rendered version is the configured valid base
version plus the fingerprint prefix, for example `0.1.0+codex.<digest-prefix>`.
The receipt separately records an artifact digest and per-file hashes for all
generated files except the receipt itself; the receipt's own bytes are not
self-hashed. A changed copied source or catalog produces a changed fingerprint;
identical inputs reproduce byte-identical output.

The packager tests a renderer-code mutation that changes manifest or marketplace
output and requires a changed fingerprint. It also rejects a renderer-version
downgrade or a renderer implementation not listed by the catalog schema. Source
revision is recorded in the separate validation evidence, not in generated
receipt bytes, so reproducibility depends only on the declared canonical inputs.

P009 must prove with the target Codex CLI that a build-metadata-only version
change results in a distinct installed plugin cache and refreshed skills. If
that proof fails, the renderer switches to a documented strict-semver
pre-release form, `base-core-codex.<digest-prefix>`, before the marketplace is
used outside the pilot. If the configured base version cannot safely derive
that form, build refuses until the catalog supplies a compatible new base
version.

The generator must render:

```text
.agents/plugins/marketplace.json
plugins/project-obsidian-wiki/.codex-plugin/plugin.json
plugins/project-obsidian-wiki/skills/project-obsidian-wiki/**
plugins/project-obsidian-wiki/skills/obsidian-wiki-init/SKILL.md
plugins/project-obsidian-wiki/skills/obsidian-wiki-lint/SKILL.md
plugins/project-obsidian-wiki/skills/obsidian-wiki-query/SKILL.md
plugins/project-obsidian-wiki/skills/obsidian-wiki-ingest/SKILL.md
plugins/project-obsidian-wiki/receipts/generation.json
```

The marketplace entry uses a contained relative source path,
`./plugins/project-obsidian-wiki`. The marketplace source root is the
repository root registered with `codex plugin marketplace add`, because it
contains `.agents/plugins/marketplace.json`. This is a target-CLI assumption,
not a generator-only assertion: P009 must prove it using the generated
marketplace and a minimal known-good fixture with the same layout before the
artifact is accepted.

The generated receipt records the catalog digest, rendered-artifact digest,
plugin version, selected skills, copied support files, per-file hashes,
generated manifests, and validation outcome. The external validation evidence
records the source revision when available. Neither record is evidence that a
direct-skill directory or installed cache can be deleted.

Build stages the complete plugin directory and merged marketplace bytes in
validated, non-symlink sibling temporary paths. Before replacing either target,
it atomically writes and fsyncs a generator-owned journal under `plugins/`
containing the exact marketplace pre-state, the prior verified plugin state,
staged identities, and replacement progress. It promotes the plugin directory
first, then the marketplace entry: an interrupted first build can therefore
leave an unregistered plugin but never a registry entry that points to an absent
plugin. An update can temporarily expose the old entry with a compatible new
plugin tree. No two-path filesystem operation is called atomic.

The guarantee is crash recovery: `plugin-plan` detects the journal before
reading normal state and reports recovery-required without writing;
`plugin-build` detects it first, idempotently restores or completes the recorded
transition, verifies both targets, then removes the journal before beginning a
new build. Recovery itself is journaled and fault-injected at every journal
write, rename, restore, and cleanup boundary. Missing generated parent
directories may be created only after every validation succeeds; existing
ancestors must be real directories and must not be symlinks. This is the only
build-time mutation outside staged temporary paths.

## Runtime Path Contract

Before packaging, audit every command and local reference in the runtime
skills. Repair portable paths in canonical skill text before copying it; the
generated skill trees must remain byte/hash-equal to canonical source. Runtime
instructions must tell the agent to resolve `scripts/obsidian_wiki.py`,
templates, and references relative to that skill's own `SKILL.md` directory,
not relative to the target repository CWD, a checkout path, a direct-skill
root, or an undocumented environment variable. Add a generated-tree execution
fixture that proves this contract.

`plugin-plan` and `plugin-build` are source-management commands. They resolve
the canonical repository from the current Git root and require its
`plugin-packaging.json` and canonical `skills/` roots; they refuse execution
from an installed plugin cache or generated plugin tree. The runtime wiki
commands remain available from the copied helper and continue to resolve their
target repository from the user CWD. Copying the helper is intentional: its
source-management commands are disabled by that guard in the runtime payload.

## Validation Requirements

The packager must fail before writing on any of the following:

- malformed catalog or manifest metadata;
- invalid strict-semver base version or generated version;
- plugin/directory name mismatch;
- duplicate, missing, ineligible, or unaccounted-for cohort members;
- default discovery-description budget overflow;
- source or generated path traversal, absolute paths, symlinks, or output
  containment escape;
- missing runtime support file or source-hash mismatch;
- malformed JSON, an invalid marketplace entry, or an invalid plugin manifest;
- a foreign, corrupt, or receipt-unverified existing generated destination; or
- an incomplete generation journal or inability to create a safe staged sibling
  temporary directory.

After a successful build, validate JSON parsing, path containment, manifest
agreement, exact generated skill/support-file hashes, receipt completeness, and
deterministic rebuild behavior. Add a failure-injection test for every journal,
promotion, restore, and cleanup boundary, proving the documented crash states
and eventual byte-for-byte recovery. The full existing package test suite
remains required, along with focused plugin-packager tests.

## Operator Validation and Rollout

Generation is not installation. Before any local marketplace registration,
the operator reviews the approved checkout and revision, catalog/manifest and
artifact digests, and every copied script or executable template. Then, using
the target Codex CLI version, they inspect existing configuration before
registering the marketplace or installing the plugin:

```sh
codex plugin marketplace list
codex plugin list --available --json
codex plugin marketplace add <repository-root>
codex plugin add project-obsidian-wiki@<marketplace-name>
```

The first discovery experiment uses disposable, explicitly created empty
`HOME` and `CODEX_HOME` directories. Before registration, record that the
temporary `HOME` contains no direct skill root and capture
`codex plugin marketplace list` plus `codex plugin list --available --json`.
After registration/install, capture those commands again, verify explicit
invocation of `project-obsidian-wiki`, then one alias skill, then normal routing
in a fresh Codex thread. First install a minimal known-good fixture using the
same repository-root and `.agents/plugins/marketplace.json` layout; record its
CLI acceptance before testing the generated artifact. Record the plugin ID,
version, marketplace path, cache path, commands, and results. Reinstall after a
content/version change and prove the cache identity changes. Record the exact
temporary paths and removal command; remove only those explicit directories
after the experiment.

Direct skills remain installed and untouched throughout this work item. Any
future direct-skill cleanup requires a distinct authorized migration with a
fresh ownership/hash baseline, a recovery archive and restore rehearsal, a
canary, and proof that the physical direct-skill root is exclusive to the
migration.

## Tasks

- [ ] P001 Define `plugin-packaging.json` and tests for its concrete schema,
  lifecycle eligibility derived from `skills/*/SKILL.md`, unique membership,
  explicit exclusion, manifest metadata, and discovery-description budget.
  - Evidence: invalid catalogs produce actionable no-write failures.

- [ ] P002 Add failing tests for plugin planning: selected skills, recursive
  support-file copying, output paths, deferred host actions, and the
  non-self-referential fingerprint/version calculation including renderer-code
  mutation.
  - Evidence: plan mode produces no filesystem changes.

- [ ] P003 Implement read-only `plugin-plan` and the catalog/content-digest
  helpers using only the standard library.
  - Depends on: P001, P002.
  - Evidence: valid plans are stable; each catalog or source mutation changes
    the relevant planned digest/version.

- [ ] P004 Add failing build and validation tests for entry-scoped marketplace
  merge/conflicts, receipt recomputation, exact rebuild-state behavior,
  transaction rollback/recovery at every fault boundary, manifest, full
  generated skill trees, containment, and byte-identical repeat builds.
  - Depends on: P003.
  - Evidence: hostile paths, symlinks, missing support files, and malformed
    metadata leave output unchanged.

- [ ] P005 Implement `plugin-build`, safe staged promotion and rollback,
  receipt-owned marketplace merging, manifest rendering, complete recursive
  support-file copying, and generation receipts.
  - Depends on: P004.
  - Evidence: generated output validates against independently recomputed
    source/artifact hashes; every documented crash state recovers; no source or
    direct-skill path is modified.

- [ ] P006 Repair canonical runtime helper/reference path instructions and add
  generated-tree execution plus source-management command refusal fixtures.
  - Depends on: P005.
  - Evidence: every documented helper command resolves from an installed-style
    plugin tree, not only from this repository checkout.

- [ ] P007 Update `README.md`, package contract, command surface, and relevant
  skills to document plugin generation and clearly distinguish it from legacy
  bootstrap/direct-skill installation.
  - Depends on: P005, P006.
  - Evidence: documentation contains only implemented commands and makes no
    unsupported sharing or automatic-update claims.

- [ ] P008 Run focused and full tests, build a reviewed marketplace artifact,
  and record its revision/digests plus structural validation evidence.
  - Depends on: P005–P007.
  - Evidence: test output and receipt are retained with the implementation
    change.

- [ ] P009 Conduct a separate, operator-authorized disposable-home Codex CLI
  installation, cachebuster compatibility, and fresh-thread discovery pilot.
  - Depends on: P008.
  - Evidence: empty isolated `HOME`/`CODEX_HOME` pre-state, minimal-fixture
    acceptance and marketplace-path resolution evidence, before/after CLI JSON
    inventories, marketplace/plugin identity, source path, CLI version,
    build-metadata cache identity result or fallback-version evidence, main and
    alias explicit-invocation results, ordinary-routing result, and
    cleanup/recovery steps.

## Acceptance Criteria

1. Editing only canonical source and `plugin-packaging.json`, then running
   `plugin-plan` and `plugin-build`, produces a valid local marketplace with
   one `project-obsidian-wiki` plugin and exactly the five runtime skills.
2. Every generated runtime file is present, contained, and hash-equal to its
   canonical source; no bootstrap installer is packaged as a runtime plugin
   skill.
3. The generated manifest and marketplace are valid JSON, use matching names,
   and have a content-derived strict-semver version.
4. Planning is read-only; building changes only the receipt-verified plugin
   directory and entry-scoped marketplace state, with documented crash recovery
   rather than a false cross-path atomicity claim. Direct skills, plugin caches,
   and unrelated marketplace entries are preserved.
5. Full package tests and focused plugin-packager tests pass.
6. A separately authorized pilot proves the intended local Codex lifecycle in
   a fresh thread. It makes no claim beyond the tested host scope.

## Non-Goals

- Deleting, migrating, or automatically reconciling direct global skill
  installations.
- Editing installed Codex plugin caches.
- Adding MCP servers, apps, hooks, external dependencies, or network calls.
- Creating a remote marketplace, public distribution channel, or sharing
  workflow.
- Changing Project Obsidian Wiki's repo-local wiki semantics or adding an
  Obsidian-vault target override.
- Replacing the current bootstrap installer before plugin rollout evidence and
  a separate deprecation decision.

## Verification Commands

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-plan
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-build --dry-run
```

The final two commands are acceptance targets for this work item; they do not
exist until P003 and P005 are complete.
