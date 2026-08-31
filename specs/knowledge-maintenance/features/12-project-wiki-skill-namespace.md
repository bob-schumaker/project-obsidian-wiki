---
type: implementation-spec
status: complete
priority: must
created: 2026-08-30
reviewed: 2026-08-30
depends_on:
  - specs/plugin-packager/retirement-work-item.md
---

# Feature 12: Project-Wiki Skill Namespace

## Objective

Rename this package's skill namespace from `project-obsidian-wiki` and
`obsidian-wiki-*` to `project-wiki` and `project-wiki-*`. The new namespace
must make it clear that these skills operate on a repository-local project
wiki, rather than on the global/base Obsidian tools.

## Scope

The canonical runtime-skill mapping is:

| Current identifier | New identifier |
| --- | --- |
| `project-obsidian-wiki` | `project-wiki` |
| `obsidian-wiki-init` | `project-wiki-init` |
| `obsidian-wiki-lint` | `project-wiki-lint` |
| `obsidian-wiki-query` | `project-wiki-query` |
| `obsidian-wiki-ingest` | `project-wiki-ingest` |

The implementation must rename the corresponding `skills/` directories,
frontmatter `name` values, headings, sibling-skill references, and the active
router/cohort/invocation identifiers. It must also update active package
documentation, package-contract references, tests and fixtures that name the
skill directories, and the helper's user-facing package identity.

The router package's canonical plugin/cohort/router/surface identifier becomes
`project-wiki`, with user-facing branding updated to **Project Wiki**. Generated
router output is rebuilt from the renamed source inputs; it is never edited by
hand. The tracked `.codex-plugin/plugin.json` manifest and the package icon
asset are part of the active package identity and are renamed with the source.

The packaged-plugin manager may treat `project-wiki` as a new package rather
than an in-place update. The release note must instruct operators to install
`project-wiki` through that manager, leave the old installed package untouched,
and remove it only through a separately confirmed manager action. The source
manifest and invocation metadata advance from `0.1.2` to `0.2.0` together.

## Requirements

### PW-001 — Canonical, project-scoped skill names

The runtime package exposes exactly these five canonical skill names, in this
order: `project-wiki`, `project-wiki-init`, `project-wiki-lint`,
`project-wiki-query`, and `project-wiki-ingest`.

Each alias must identify itself as a thin alias for the matching mode in
`project-wiki` and resolve the renamed sibling main-skill directory before
invoking the existing helper.

### PW-002 — No active legacy aliases

The old `project-obsidian-wiki` and `obsidian-wiki-{init,lint,query,ingest}`
identifiers must not remain active skills, router members, user-facing package
references, or compatibility aliases. This is a deliberate clean rename: an
installed older package may require a normal package update, but the helper
must not mutate global Codex state to perform it.

An explicit migration/release note may name the retired identifiers solely to
explain the upgrade. Historical specifications, evidence, and decision records
remain immutable historical references and are not mechanically rewritten.
The established `PROJECT-OBSIDIAN-WIKI` managed-guidance delimiters remain
unchanged: changing them would require a separate target-repository migration
contract and must not be attempted by this package rename.

### PW-003 — Preserve the operational contract

The rename must not change helper commands, helper filename,
`<project-name>-llm-wki` vault naming, repo-local Git-root resolution, raw-source
immutability, or the no-active-vault/no-`--vault-path` boundary. The template
subdirectory `assets/templates/obsidian-wiki/` remains unchanged because it
describes the initialized wiki format, not a Codex skill identifier.

References to the global Obsidian skills retain their existing meaning and must
not be renamed or made project-owned.

### PW-004 — Source and generated-package consistency

The source catalogs, tracked package manifest, projection builder, and
invocation metadata must agree on the new five-member roster and package
identifier. The `.graphifyignore` curated-documentation allowlist must admit
the renamed source paths. Router projection/build artifacts must be regenerated
through the existing builder, and the resulting manifest/roster must match the
source configuration exactly.

### PW-005 — Verifiable release migration

Tests must assert the exact canonical roster, renamed filesystem locations,
and absence of retired identifiers from active runtime/package surfaces. They
must prove existing helper behavior through the established regression fixtures,
rather than an unrecorded before/after comparison, and may allow old identifiers
only in the Feature 12 migration note, immutable historical records, and the
preserved managed-guidance delimiters.

## Non-goals

- Renaming, modifying, or taking ownership of the base/global Obsidian tools.
- Renaming `<project-name>-llm-wki/`, its Markdown page types, or the
  `assets/templates/obsidian-wiki/` directory that describes the wiki format.
- Restoring the retired `obsidian-wiki-install` bootstrap skill.
- Rewriting historical specifications, pilot evidence, or archived migration
  records merely to erase old names.
- Adding a compatibility alias, automatic migration, network operation, or
  global Codex-state mutation.

## Acceptance criteria

1. Given a fresh package projection, when the runtime skills are enumerated,
   then it contains exactly the five `project-wiki*` identifiers and none of
   the retired identifiers.
2. Given any renamed alias skill, when it is read, then it points to the
   `project-wiki` main skill and preserves its existing mode and repo-local
   helper behavior.
3. Given the renamed main skill and source catalogs, when the router package is
   built, then its builder, cohort, router, invocation metadata, tracked
   manifest, and generated manifest agree on `project-wiki`, version `0.2.0`,
   and the ordered five-member roster.
4. Given the established helper regression fixtures, when `init`, `lint`,
   `query`, or `ingest` is tested in disposable Git repositories, then the
   repo-local wiki contract remains unchanged apart from intentional
   package-identity wording.
5. Given the active surface roots `README.md`, `AGENTS.md`, `memory-bank/`,
   `.graphifyignore`, `.codex-plugin/plugin.json`, `router-plugin-*.yaml`,
   `router-plugin-invocation.json`, `scripts/`, `tests/`, and `skills/`, when
   searched for retired identifiers, then any remaining matches are confined to
   the preserved managed-guidance delimiters and the explicit release-migration
   note. Historical specifications/evidence and the untracked generated wiki
   are excluded from this check.

## Implementation route and validation

Implement test expectations before moving package paths, then update the
canonical skill source, active router configuration, package manifest/icon,
`.graphifyignore` curated-documentation allowlist, helper identity text, and
active documentation together. Use `git mv` for tracked directory and asset
moves and rebuild generated router artifacts only through the existing project
builder.

Required validation includes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
python3 skills/project-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-wiki/scripts/obsidian_wiki.py init --dry-run
git diff --check
```

Run `python3 scripts/build_router_plugin_source.py` only after confirming its
default ignored output path is absent. Before that check, F12-T003 must inspect
the exact ignored roots `.router-plugin-source/` and `.router-plugin/`, their
Git status, and their projection/rendered receipts when present. If either
exists, it must not overwrite, delete, move, reuse, or treat it as disposable;
it records the collision and stops for separately authorized disposition.

Once the roots are absent, use the documented packaged-tool command form from
`README.md` for `router-packager plan` and `apply` with
`router-plugin-invocation.json`. Resolving the environment-specific
`<plugin-distribution-launcher>` is an execution prerequisite for F12-T003;
it does not authorize any global plugin-manager mutation outside that task.

## Readiness review

Reviewed on 2026-08-30 against the repository's SDD specification and task
gates. Requirements PW-001–PW-005 have observable acceptance criteria and are
mapped to ordered, verifiable tasks. The only environment-dependent action is
the existing router-packager launcher; it is isolated as an explicit F12-T003
prerequisite and stop condition. Feature 12 was implementation-ready before
selection and is now delivered under the recorded task gates.

## Delivery record

Completed on 2026-08-30. The canonical source, router catalogs, source
projection, and rendered local package all use `project-wiki` at version
`0.2.0`. The release-validation evidence is recorded in
[`feature-12-skill-namespace.md`](../evidence/feature-12-skill-namespace.md).
