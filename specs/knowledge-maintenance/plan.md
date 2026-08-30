---
type: implementation-plan
status: complete
created: 2026-07-17
---

# Knowledge-Maintenance Implementation Plan

## Spec Trace and Gate

- Authority: [index.md](index.md), [overview.md](overview.md), and Features
  01–05. This plan and the paired [tasks.md](tasks.md) cover the original
  plan-before-apply implementation slice only; later feature specifications
  have their own scope, gates, and evidence.
- Planning approval: user approved on 2026-07-17.
- Implementation approval: user approved on 2026-07-17.

## Objective

Add a deterministic `analyze → reviewed plan → apply or rollback` ingest loop
that writes only exact, reviewed plan bytes to the repo-local wiki.

## Planning Baseline (2026-07-17)

At planning time, `run_ingest` validated curated input and then directly
appended or created wiki pages, updated `index.md` for new pages, and appended
`log.md`. `run_lint` collected read-only findings. The parser made
normal-ingest fields required unconditionally. Existing path helpers rejected
traversal and symlinked wiki write targets.

## Scope

In scope: purpose-page initialization, source admission and receipts, canonical
external plans, apply preflight, staging, rollback recovery, lint findings,
tests, and command documentation.

Out of scope: semantic source-card prose, claim extraction, review queues,
legacy migration, RAG, publishing, and UI work.

## Architecture and Data Flow

```text
curated input
  → admission + deterministic render
  → external canonical plan (no wiki writes)
  → validate plan and bounded wiki pre-states
  → stage exact output bytes + backups
  → replace outputs → clean
                    └→ recovery journal → rollback → clean
```

### Command Modes

- Keep existing normal ingest behavior as the compatibility path.
- Add `ingest --analyze --plan FILE` for source admission and canonical-plan
  creation. It accepts the same source and destination inputs as normal ingest,
  but makes no wiki mutation and refuses to overwrite `FILE`.
- Add `ingest --apply --plan FILE`. It accepts no source or destination input,
  validates the plan and current declared target pre-states, and writes exactly
  the plan’s bytes. Source changes after analysis are intentionally irrelevant.
- Add `ingest --recover --rollback` as the only recovery mode.
- Make parser validation mode-aware so existing required normal-ingest fields
  remain required only for normal/analyze modes.

### Plan and Receipt Contract

Use canonical UTF-8 JSON encoded with stable key ordering and compact
separators. The format has an explicit version and a whole-plan SHA-256 digest
computed over the canonical object with its `plan_digest` field omitted; apply
recomputes that exact digest before trusting any declared output.
Each output contains a normalized wiki-relative path, expected pre-state
(`absent` or SHA-256), Base64-encoded exact output bytes, and a per-output
digest. The applyable plan contains no semantic claims beyond the existing
mechanically rendered ingest output.

Receipts live in `sources/.ingest-receipts.json` and are written only by apply
as part of the declared write set. They record schema/tool version, normalized
content SHA-256, and a safe locator. Inline text uses `inline:<content-sha256>`;
file input uses `file:<sha256(resolved-path)>`; URL input uses its lowercase
scheme/host and path after removing credentials, query, and fragment. Same
content at a new locator creates a new receipt; an exact locator/hash match
produces a zero-write no-op plan.

The external plan path must resolve outside the wiki. Its leaf must not exist;
its parent must exist, be a real non-symlink directory, and resolve outside the
wiki. Analysis refuses every other path shape instead of overwriting or
following a symlink. Apply treats plan content as untrusted: size, version,
digest, path, duplicate-target, cap, and declared-output validation all happen
before staging.

### Transaction and Recovery

Use `synthesis/.ingest-transaction/` for a journal, staged exact outputs, and
pre-state backups. Create a journal before the first replacement. The journal
records operation ID, declared targets, pre-state identities, backup locations,
and replacement progress.

Apply validates every target before staging, then stages and validates the
complete set. An exception after journal creation leaves `recovery-required`.
Analyze and apply refuse while that journal exists. `--recover --rollback`
restores every recorded pre-state (deleting targets whose pre-state was absent),
verifies the restored state, and removes the journal. Repeating recovery after
success is harmless.

### Initialization, Lint, and Compatibility

Add an inert index-linked `purpose.md` template and include it in the required
init shape. Read-only commands do not migrate legacy wikis: missing new
artifacts produce stable remediation. Lint reports the journal as a stable
blocking finding and does not index transaction artifacts as wiki content.

## Affected Areas

- `skills/project-obsidian-wiki/scripts/obsidian_wiki.py` — parser, plan
  serialization, receipts, transaction lifecycle, lint, init, and recovery.
- `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/` — purpose page
  template and index link.
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_ingest.py` — command,
  plan, admission, apply, tamper, and recovery fixtures.
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_lint.py` — recovery
  finding and legacy compatibility fixtures.
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_init.py` — purpose
  page and legacy-init expectations.
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_package.py` and
  `references/command-surface.md` — shipped command contract.

## Compatibility and Rollout

Additive commands leave normal ingest behavior and its existing flags intact.
No legacy wiki is rewritten by lint or analysis. `init` adds `purpose.md` only
when it is safe to create; legacy remediation remains explicit. There is no
automatic migration or destructive cleanup.

## Verification Strategy

| Requirements | Evidence | Command |
| --- | --- | --- |
| FC-001–004 | init and legacy compatibility tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_init.py'` |
| SR-001–006, IA-001–005 | admission, receipt, plan determinism, and no-write tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_ingest.py'` |
| AA-001–005, LP-001–003 | apply, tampered-plan, target-drift, crash, recovery, and lint tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests` |
| Command contract | help and package tests | `python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help` |
| SD-001–SD-012 | deterministic discovery tests and disposable pilot | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests` plus the Feature 11A disposable pilot |

## Follow-up Task

- [x] **KM-013 — Reduce unsupported-file warning noise in source discovery.**
  Use the Oracle vault pilot as the baseline: 3,251 unsupported-file findings
  consisted primarily of 3,150 `.json` files, with 57 `.png`, 9 `.gif`, 6
  `.jpg`, and smaller counts for code, configuration, and other files. Evaluate
  whether generated artifact directories such as `.graphify-snapshots/` should
  be excluded by default. Do not change the finding schema or hide individual
  unsupported paths in this slice; warning aggregation is deferred until a
  measured consumer need justifies a contract change. Preserve the fixed
  supported-text list and deterministic output; add fixture coverage and rerun
  the Oracle vault pilot before changing the contract.

## Risks and Mitigations

| Risk | Trigger | Mitigation |
| --- | --- | --- |
| Partial replacement | injected or real interruption | journal-before-replace, backups, rollback-only recovery tests |
| Plan path escape or tampering | malformed external plan | preflight validation before any staging |
| Compatibility regression | existing ingest tests fail | preserve normal mode and run the full suite |
| Scope creep into semantics | new generated prose or queues | enforce exact rendered bytes and explicit non-goals |
| Stale CodeGraph detail | source changes before implementation | re-read relevant symbols at each task start |

## Rejected Alternatives

- Re-rendering content during apply — rejected because it changes the reviewed
  authorization artifact.
- Source revalidation at apply — rejected by user choice; target-state and plan
  integrity are the validity boundary.
- Commit-forward recovery — rejected for the MVP; rollback has a simpler,
  auditable end state.

## Plan Approval

- Technical planning: approved 2026-07-17.
- Implementation: approved 2026-07-17.

## Readiness Review (2026-08-30)

- **Disposition:** complete; the implementation described by this plan is
  present in the repository and its verification suite passes.
- **Authority and scope:** the plan remains the native authority for the
  analyze → reviewed-plan → apply-or-rollback loop; KM-013 completed its
  scoped ignored-directory change without changing that completed slice.
- **Evidence:** the full package suite passes (`180` tests), the command help
  exposes the documented modes, and the disposable Oracle vault pilot produced
  deterministic, schema-valid, read-only output.
- **Readiness boundary:** no implementation or delivery approval remains
  pending. Broader unsupported-warning aggregation remains a separate,
  non-blocking follow-up with its own scope and acceptance condition.

This plan is ready to execute under its stated gates.

## KM-013 Readiness Review (2026-08-30)

- **Council:** the problem is evidenced by the Oracle pilot, but generated
  artifact exclusion and warning aggregation are separate design decisions.
  The former is in scope; the latter is explicitly deferred.
- **Ponytail:** reuse the existing `DISCOVERY_IGNORED_DIRS` set and add only
  the observed generated directory. Keep per-path findings and avoid a new
  summary schema, configuration surface, or warning renderer.
- **Implementation target:** update `DISCOVERY_IGNORED_DIRS` in
  `skills/project-obsidian-wiki/scripts/obsidian_wiki.py` and add focused
  assertions in `skills/project-obsidian-wiki/tests/test_obsidian_wiki_discovery.py`.
- **Validation:** run the focused discovery tests, the full package suite, and
  the Oracle vault pilot; verify the snapshot directory is absent from the
  plan, supported-text candidate behavior is unchanged, output remains
  deterministic, and no vault files are modified.
- **Acceptance:** the pilot's 3,150 `.json` snapshot warnings disappear without
  suppressing unsupported files outside the ignored directory or changing the
  finding wire format.

This task is ready to execute under its stated gates.

## KM-013 Completion Evidence (2026-08-30)

- Added `.graphify-snapshots` to the existing ignored-directory set and added a
  focused fixture proving that descendants are skipped without findings.
- Focused discovery tests pass (`7` tests); the full package suite passes (`181`
  tests). Candidate detection, finding schema, and supported extensions remain
  unchanged.
- The Oracle vault rerun produced `57` candidates, `921` considered files, and
  `3,251` unsupported-file findings with zero findings under
  `.graphify-snapshots/`. The vault did not contain that directory during the
  rerun, so the live pilot cannot quantify a before/after reduction; the
  disposable fixture is the direct behavioral proof.
- Both the live pilot and its repeat were exit `0` with byte-identical plans,
  and the vault Git status was unchanged.

KM-013 is complete for its scoped generated-directory exclusion. Unsupported
warning aggregation remains a separate, unapproved follow-up.
