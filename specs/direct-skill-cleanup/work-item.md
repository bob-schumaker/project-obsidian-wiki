---
type: implementation-work-item
status: complete
created: 2026-07-23
depends_on:
  - specs/plugin-packager/work-item.md
---

# Direct-Skill Cleanup Migration Work Item

## Outcome

Provide a separate, explicit, reversible migration that removes obsolete
direct-installed Project Obsidian Wiki runtime skills once the equivalent local
Codex plugin is installed and enabled. The migration must never run merely
because a plugin is used in a repository, and it must never delete content
whose ownership, integrity, and replacement state are not proved.

The replacement is the local marketplace plugin `project-obsidian-wiki`, which
contains these five runtime skills:

1. `project-obsidian-wiki`
2. `obsidian-wiki-init`
3. `obsidian-wiki-lint`
4. `obsidian-wiki-query`
5. `obsidian-wiki-ingest`

The legacy `obsidian-wiki-install` bootstrap skill is intentionally not part of
the default cleanup cohort. The plugin does not replace the bootstrap install
surface, so removing it needs a separate explicit opt-in.

## Context

The existing `obsidian-wiki install --uninstall` command can remove
directories that contain `.project-obsidian-wiki-install.json` with matching
`package` and `skill` fields. It deliberately preserves unmarked directories
and symlinks. That is a useful ownership signal but is not sufficient for a
plugin migration: a marker alone cannot prove that a marked directory was not
edited after installation, that an equivalent plugin is enabled, or that an
operator can restore the exact prior state.

Direct skills are host-level state. They are not repository output, plugin
cache content, or canonical source. This work item makes cleanup an
operator-authorized host migration with an archive and a receipt; it does not
turn plugin installation into a destructive side effect.

## Constraints

- Preserve `skills/` as canonical hand-edited source, and never delete it.
- Do not delete or modify generated `plugins/` trees, `.agents/` marketplace
  records, Codex plugin caches, user configuration, or unrelated direct skills.
- Do not invoke cleanup from runtime skills, `init`, `lint`, `query`, `ingest`,
  `plugin-plan`, `plugin-build`, package build, or bootstrap installation.
- Cleanup commands are source-management commands. They run only from the
  canonical package repository and refuse execution from generated or installed
  plugin copies.
- Keep the helper standard-library-only. If Codex CLI inspection is used, run
  it through required `--codex-bin <absolute-launcher-path>` evidence: resolve
  the supplied launcher once, require its resolved final target to be a regular
  executable, record/recheck both supplied and resolved path identities, and
  use a bounded timeout. Parse only the documented JSON output and reject
  nonzero exit, invalid UTF-8/JSON, duplicate plugin IDs, or an unknown schema
  shape.
- Make the direct-skill target and archive path explicit. Do not infer an
  active/default target from a plugin, an environment variable, or the current
  repository.
- Default behavior is read-only planning. Mutation requires both `--apply` and
  an explicit plan digest confirmation; `--confirm` alone is never intent.
- A conflict is a no-write result. There is no `--force` or automatic adoption
  of unproven paths.
- Archive first; never recursively delete an eligible skill directory as the
  migration action. Restoration is a supported command, not an undocumented
  manual procedure.
- Preserve the existing `install`, `--uninstall`, bootstrap, and plugin flows
  until this migration has passed its rollout pilot and a separate deprecation
  decision changes their documented lifecycle.
- The safety model protects against accidental drift, stale installer state,
  and hostile path substitution. A user or process that can rewrite both a
  direct skill and every local receipt is outside the ownership threat model;
  local records cannot prove provenance against that actor, so cleanup must not
  be used to make such a claim. This migration makes no claim of cryptographic
  provenance.

## Command Contract

Add these commands to the canonical `obsidian-wiki` helper:

```text
obsidian-wiki plugin-direct-skill-cleanup-plan \
  --target <direct-skills-root> \
  --plugin project-obsidian-wiki@project-obsidian-wiki-local \
  --archive <new-archive-directory> \
  --codex-bin <absolute-codex-executable> [--include-bootstrap] [--json]

obsidian-wiki plugin-direct-skill-cleanup \
  --target <direct-skills-root> \
  --plugin project-obsidian-wiki@project-obsidian-wiki-local \
  --archive <new-archive-directory> \
  --codex-bin <absolute-codex-executable> \
  --apply --confirm <cleanup-plan-sha256> [--include-bootstrap]

obsidian-wiki plugin-direct-skill-restore-plan \
  --archive <archive-directory> [--json]

obsidian-wiki plugin-direct-skill-restore \
  --archive <archive-directory> \
  --apply --confirm <restore-plan-sha256>

obsidian-wiki plugin-direct-skill-recovery-plan \
  --archive <archive-directory> [--json]

obsidian-wiki plugin-direct-skill-recover \
  --archive <archive-directory> \
  --apply --confirm <recovery-plan-sha256>
```

`--plugin` is required and identifies one configured plugin ID. The initial
implementation supports only the exact default ID above; it must reject a
different name or marketplace rather than silently selecting another plugin.

`--target` is an existing real direct-skills directory. It is not created by a
cleanup or restore command. For a new cleanup, `--archive` must be absent, its
existing parent must be a real non-symlink directory, and the archive parent
must share the target's `st_dev`; cross-filesystem cleanup fails before writing.
The path must not overlap the target, source repository, generated plugin tree,
or a Codex cache path. A later recovery or restore requires the exact archive
recorded in its receipt/journal.

`cleanup-plan` performs no writes, including no archive-directory creation.
`cleanup`, `restore`, and `recover` recompute their corresponding complete plan
immediately before moving anything and require its digest to match. All plans
have a versioned JSON schema, canonical field ordering, stable member ordering,
and statuses `ready`, `conflict`, `legacy-unproven`, `absent`, or
`recovery-required`. A no-write non-ready plan exits `2`; valid read-only plans
exit `0`.

A cleanup-plan digest binds schema versions, resolved target/archive paths and
their device/inode identities, archive admission state, selected cohort and
flags, every marker/manifest/ledger byte digest and copied-file hash/mode,
inventory snapshot bytes/digest, Codex executable/version, plugin
ID/version/cache/source/tree proof, and all staging/journal names. Restore and
recovery digests bind their receipt/journal bytes, terminal-state choice, and
all current archive/original identities and hashes. A changed inventory or path
identity makes the supplied confirmation stale and produces a no-write result.

## Ownership and Eligibility Proof

The cleanup cohort is the five runtime names above. Each candidate must pass
every condition below before it can be archived:

1. Its target path is exactly `<target>/<skill-name>`, contained beneath the
   explicit target, a real directory, and neither it, an ancestor, nor any
   descendant is a symlink or special file. The plan records `st_dev`,
   `st_ino`, resolved containment, and mode for the target, candidate, archive
   parent, and staging parent; cleanup rechecks those identities immediately
   before and after every rename.
2. It contains a valid legacy installer marker naming
   `project-obsidian-wiki` and the matching skill name.
3. It contains a new `direct-install-integrity.json`, and the explicit target
   root contains a separate installer-owned ledger entry at
   `.project-obsidian-wiki-install-ledger/<install-instance-id>.json`. The
   ledger binds the skill directory identity, marker digest, integrity-manifest
   digest, canonical source fingerprint, and every copied file's SHA-256/mode.
   The candidate-local manifest is not by itself ownership authority.
4. Recomputed file hashes/modes exactly match both records.
   An additional, removed, changed, unreadable, or missing file is a conflict.
5. The configured plugin is reported by `codex plugin list --available --json`
   as installed and enabled, with the exact requested plugin ID, one matching
   record, a local source, and a regular non-symlink source path. The packager
   then independently verifies that source's `plugin.json`, generated receipt,
   artifact hashes, and five runtime skill directories match the catalog
   cohort. For every selected skill, the direct ledger's complete relative file
   hash/mode list must exactly equal the matching installed plugin source tree
   and generated receipt entries; a version or support-file mismatch is a
   no-write conflict. Inventory snapshot bytes/digest, executable path/version,
   plugin version/cache/source, and plugin-tree equivalence evidence are bound
   into the plan and migration receipt.

The existing marker-only installs, and installs missing the external ledger,
lack the required independent integrity evidence. They are
**legacy-unproven**: plan reports them as preserved and gives the operator a
non-destructive manual migration instruction. This work item does not infer
ownership from marker presence or offer a force/adopt switch. A later,
separately approved migration may establish an integrity baseline through a
backup-and-reinstall workflow.

For `--include-bootstrap`, `obsidian-wiki-install` additionally needs the same
marker and integrity proof. The plan must prominently state that its removal
disables bootstrap-based direct-skill installation until restored.

Cleanup is cohort-atomic. Without `--include-bootstrap`, all five runtime
skills must be present and eligible or none move. With it, all six selected
skills must be eligible or none move. `absent`, legacy-unproven, foreign, or
conflicted members make the whole plan non-ready; the receipt never represents
a partial cleanup as success.

## Archive, Receipt, and Recovery Rules

The archive has this owned structure:

```text
<archive>/
  receipt.json
  skills/<skill-name>/**
  ledger/<install-instance-id>.json
```

Its parent has a unique, exclusively created transaction journal:

```text
<archive-parent>/.project-obsidian-wiki-direct-skill-<migration-id>.journal.json
```

The migration ID is random, recorded in every plan/receipt, and is never
derived solely from a path. The parent must have no symlinked ancestor. An
existing matching journal admits only recovery commands; a collision or a
nonmatching owned journal is a no-write conflict. The valid archive admission
states are: absent for a new cleanup; a complete `archived` receipt for restore
planning; a complete `rolled-back` receipt for audit-only inspection; or a
matching incomplete journal for recovery planning. Every other existing archive
path is rejected. A rolled-back archive is never reused for a new cleanup.

`receipt.json` records:

- schema version and migration ID;
- plan digest and cleanup command inputs;
- exact target, archive, plugin ID/version/cache/source evidence;
- each archived skill's original relative path, ownership/integrity manifest,
  complete per-file hashes/modes, and archive tree digest;
- each moved installer-ledger entry and its original target-root path/digest;
- the cleanup completion time;
- the deterministic restore plan/digest and immutable original identity
  records; and
- a state-machine value: `archived`, `restored`, or `rolled-back`.

Control files are excluded from their own file lists: a candidate manifest
hashes copied content and the legacy marker but not itself; the external ledger
hashes both control files and copied content; and an archive receipt excludes
itself. D001 defines exact filenames, allowed fields, canonical JSON encoding,
sort order, modes, and digest inputs so no digest is self-referential.

Every install/update first stages a complete new candidate tree, writes its
marker and local manifest, verifies it, atomically promotes it while retaining
a verified backup, then writes/fsyncs the external ledger. A failure leaves the
prior verified candidate or a complete candidate without ledger evidence; the
latter is cleanup-ineligible.

Both directions use one typed journal schema with `direction` (`cleanup` or
`restore`), durable phase, source/destination identities, pre-state hashes,
per-member progress, staging identity, and expected terminal receipt state.
Before the first rename, the operation writes and fsyncs its journal. It uses
same-device atomic rename only; it never falls back to copy-and-delete. Before
and after every rename it revalidates no-symlink ancestry and all recorded
identities/hashes. It verifies each destination tree before advancing the
journal phase.

Cleanup has these phases: `prepared`, `archiving`, `archive-verified`,
`receipt-promoted`, and `completed`. It promotes an `archived` receipt only
after all selected skills verify in the archive. Restore uses `prepared`,
`restoring`, `target-verified`, `receipt-promoted`, and `completed`; it
promotes the receipt atomically from `archived` to `restored` only after all
selected skills verify at their original locations. A repeated cleanup of an
`archived` receipt and repeated restore of a `restored` receipt are no-write
successes with their recorded state; the opposite direction requires a fresh
explicit migration rather than silently reusing the archive.

Cleanup archives each selected skill's external ledger entry with its skill
tree, after verifying the entry is exclusively referenced by that selected
install instance. It never removes a shared ledger directory or another
skill's entry. Restore returns the entry only after the corresponding skill
tree verifies at its original path. A missing, changed, shared, or occupied
ledger entry is a conflict.

On a later command, an incomplete journal causes every normal plan to report
`recovery-required`. `plugin-direct-skill-recovery-plan` is read-only and
states the only verified recovery action. `plugin-direct-skill-recover` requires
`--apply --confirm` before it moves data. Recovery ends in exactly one state:

- all selected directories are back in their original direct-skill locations,
  with original hashes and a `rolled-back` receipt when recovery undoes an
  incomplete new cleanup, or a `restored` receipt when it completes/repairs a
  restore; or
- all selected directories and an `archived` receipt verify in the archive.

It must never guess which state is correct. A forged journal, path escape,
missing archive, changed direct directory, or hash mismatch is a no-write
failure. Test-only failure injection covers journal write, each move, each
verification, receipt promotion, rollback, and journal cleanup boundary.

`restore-plan` emits the only valid restore digest. It binds the archived
receipt state, archive/original device/inode identities, all archive tree
hashes/modes, target absence, and schema versions. Restore verifies every
archived file/hash/mode, confirms every original location is absent, real, and
contained, then uses the typed restore journal above. Existing destination
paths, symlinks, modified archives, or missing receipt records are conflicts.
After restoration, retain the `restored` receipt and journal-free audit record;
it is never deleted automatically.

## Install-Integrity Manifest Migration

First extend `obsidian-wiki install` so every newly installed or updated direct
skill gets a versioned integrity manifest alongside the existing marker. The
manifest is written only after a complete copied tree verifies. `--uninstall`
continues to honor the legacy marker-only ownership rule; it must not become
more destructive as a side effect of this work item.

Every install instance has one unique ledger ID. An update stages and verifies
the replacement skill, promotes it, writes/fsyncs its new ledger entry, then
removes only the prior entry proved to belong to the replaced verified skill.
If any step fails, recovery retains or restores the previous verified
tree/ledger pair; duplicate, stale, or multiply matching ledger entries make a
candidate cleanup-ineligible. `--uninstall` removes a ledger entry only when it
matches the verified marker/integrity pair it is already authorized to remove;
marker-only uninstall keeps all ledger records. This preserves the current
marker-only path-preservation semantics.

Existing direct installs receive no automatic manifest. This deliberately
creates three plan states:

| State | Cleanup result |
| --- | --- |
| Marker plus verified integrity manifest and target-root ledger plus enabled equivalent plugin | Eligible to archive after confirmation. |
| Marker only | Preserved as legacy-unproven; no mutation. |
| Missing/invalid marker or integrity mismatch | Preserved as foreign/conflicted; no mutation. |

## Tasks

- [x] D001 Define versioned direct-install integrity-manifest and migration
  receipt/ledger/journal schemas, including canonical JSON/digest inputs,
  control-file exclusions, receipt states, identity fields, and strict unknown
  field handling.
  - Evidence: malformed, placeholder, duplicate, self-referential, or
    path-escaping records fail without changing target or archive paths.

- [x] D002 Extend direct-skill install/update tests and implementation to write
  and independently verify staged per-skill manifests plus target-root external
  ledger entries after atomic promotion, ledger rotation, and compatible
  marker-owned uninstall behavior.
  - Depends on: D001.
  - Evidence: unchanged installs verify; source changes refresh the baseline;
    marker-only legacy installs remain distinguishable.

- [x] D003 Add read-only plugin/direct-skill inspection helpers and failing
  cleanup-plan tests for enabled-plugin evidence, cohort selection,
  marker/ledger/integrity proof, `--include-bootstrap`, same-device archive
  containment, resolved-launcher identity, plugin/direct-tree byte equivalence,
  identity revalidation, and deterministic plan digest output.
  - Evidence: plan mode writes no filesystem state and reports each candidate
    as eligible, absent, legacy-unproven, foreign, or conflicted.

- [x] D004 Implement `plugin-direct-skill-cleanup-plan` with exact JSON and
  human-readable output, source-management execution guard, strict
  `--codex-bin` inventory contract validation, generated-plugin-tree proof,
  and `plugin-direct-skill-restore-plan` / recovery-plan output.
  - Depends on: D003.
  - Evidence: a disabled, missing, duplicate, mismatched, malformed, timed-out,
    nonzero, or invalid-UTF8 plugin inventory causes a no-write failure;
    unrelated installed plugins are ignored, and a valid but non-equivalent
    plugin/direct skill pair is preserved.

- [x] D005 Add failure-first tests for archival cleanup, receipt verification,
  cohort atomicity, per-skill cleanup/restore/recovery moves, cross-device
  refusal, symlink/ancestor-substitution attacks, modified files, occupied
  restore targets, stale plans, inventory changes, and every transaction fault
  boundary.
  - Depends on: D004.
  - Evidence: each interruption recovers byte-for-byte to the documented
    pre-state or completed archive state, without touching foreign paths.

- [x] D006 Implement `plugin-direct-skill-cleanup` and
  `plugin-direct-skill-restore` plus explicit recovery with `--apply` and
  digest confirmation, same-device archive-first renames, verified receipts,
  typed journals, rollback/recovery, and no force/adoption mode.
  - Depends on: D005.
  - Evidence: cleanup moves all-and-only the eligible cohort; restore recreates
    all-and-only receipt-recorded paths with original hashes/modes.

- [x] D007 Document the migration in README, command surface, package contract,
  install help, and skill guidance. Clearly distinguish plugin installation,
  legacy direct installation, cleanup planning, cleanup execution, archival,
  and restoration.
  - Depends on: D006.
  - Evidence: documentation never suggests that repository use or plugin
    installation automatically deletes direct skills.

- [x] D008 Run focused install/cleanup/restore tests and the complete package
  suite. Build a reviewed archive fixture and retain its receipt/digest evidence.
  - Depends on: D006–D007.

- [x] D009 Conduct an operator-authorized disposable-home migration pilot:
  install the plugin, create fresh integrity-proven direct copies in an explicit
  target, plan, archive, verify absence, restore, verify hashes, and clean up
  only the temporary target/archive/home paths.
  - Depends on: D008.
  - Evidence: before/after plugin inventory, fresh-thread main/alias discovery
    at the installed cache version, plan/receipt digests, cache/source identity,
    direct-tree hashes, restore result, exact paths, and cleanup commands are
    retained.

## Acceptance Criteria

1. A plugin-enabled host can archive exactly the five verified direct runtime
   skills only when the complete cohort is eligible, through an explicit
   `--apply`, digest-confirmed command; no other direct skill is changed.
2. A marker-only, modified, foreign, symlinked, unreadable, or otherwise
   unproven local copy is preserved with an actionable no-write result.
3. The bootstrap installer is preserved unless `--include-bootstrap` is set
   and its independent proof succeeds.
4. Every cleanup archive contains a verifiable receipt and supports a safe,
   deterministic restore into absent original locations.
5. Cleanup, restore, and explicit recovery never delete data, never cross a
   filesystem boundary, and never escape explicit target/archive boundaries.
6. Existing install and uninstall behavior remains compatible, including
   marker-only preservation semantics.
7. Focused migration tests, the full existing package suite, and a disposable
   host pilot pass before any legacy direct-skill deprecation or default cleanup
   recommendation is made.

## Non-Goals

- Automatically removing direct skills after plugin installation or when a
  plugin is used in a repository.
- Removing the canonical source `skills/` tree, generated marketplace output,
  plugin caches, or a user's other Codex skills.
- Adopting marker-only or user-edited directories through a force flag.
- Deleting archives or migration receipts automatically.
- Deprecating `obsidian-wiki-install` or legacy direct-skill installation.
- Altering remote distribution, sharing, MCP, apps, hooks, or wiki semantics.

## Verification Commands

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py install --dry-run --target <direct-skills-root>
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-cleanup-plan --target <direct-skills-root> --plugin project-obsidian-wiki@project-obsidian-wiki-local --archive <new-archive-dir> --codex-bin <absolute-codex-executable>
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-cleanup --target <direct-skills-root> --plugin project-obsidian-wiki@project-obsidian-wiki-local --archive <new-archive-dir> --codex-bin <absolute-codex-executable> --apply --confirm <cleanup-plan-sha256>
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-restore-plan --archive <archive-dir>
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-restore --archive <archive-dir> --apply --confirm <restore-plan-sha256>
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-recovery-plan --archive <archive-dir>
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py plugin-direct-skill-recover --archive <archive-dir> --apply --confirm <recovery-plan-sha256>
```

The last six commands are acceptance targets and do not exist until D004 and
D006 are implemented.
