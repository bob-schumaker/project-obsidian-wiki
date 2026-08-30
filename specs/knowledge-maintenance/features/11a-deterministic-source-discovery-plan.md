---
type: implementation-spec
status: implementation-ready
priority: should
created: 2026-08-30
depends_on:
  - specs/knowledge-maintenance/features/01-foundation-contracts.md
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/03-read-only-ingest-analysis.md
  - specs/knowledge-maintenance/features/11-corbell-transferable-knowledge-workflows.md
---

# Feature 11A: Deterministic Source-Discovery Plan

## Objective

Add a read-only, deterministic way to identify likely source documents before
the user explicitly admits one for ingest. This adopts Corbell’s separation of
candidate discovery from source learning while reusing Project Obsidian Wiki’s
existing repository-path, plan-output, and recovery contracts.

Discovery is a convenience for finding candidates. It is not admission, source
validation, ingestion, summarization, or authorization to mutate the wiki.

## Scope

The command is:

```text
obsidian-wiki source-discover ROOT --plan PLAN.json
```

`ROOT` is an explicitly supplied directory inside the current Git repository.
It must be a non-symlink directory whose resolved path is under the Git root.
The plan path is explicitly supplied, must have an existing non-symlink parent,
and must be outside the generated wiki. The command does not scan the
active/default Obsidian vault, accept a vault-path override, follow directory
symlinks, or traverse outside `ROOT`.

The command inspects regular UTF-8 text files under `ROOT` using a bounded,
deterministic traversal. The supported extensions are `.md`, `.markdown`,
`.txt`, and `.rst`.
Directories named `.git`, `.codegraph`, `.gitnexus`, `.venv`, `node_modules`,
`__pycache__`, and the generated `<project-name>-llm-wki` directory are ignored
without entering them. Binary files, unreadable files, oversized files,
symlinks, special files, and unsupported extensions are not candidates and are
represented only by the documented safe findings and counts.

The initial candidate heuristic is deliberately small and case-insensitive. A
supported file is a candidate when it has at least one of these observable
signals:

- a filename or path component containing `adr`, `rfc`, `design`, `decision`,
  `proposal`, `architecture`, or `runbook`;
- a Markdown heading whose text contains `decision`, `rationale`, `context`,
  `alternatives`, `constraints`, `status`, or `rollout`;
- a top-level structured key beginning with one of those terms followed by
  `:`; or
- an opening frontmatter block containing one of the same decision-oriented
  terms as an unindented key.

Path signals use filename/path-component tokens, not arbitrary substrings:
`adr`, `rfc`, `design`, `decision`, `proposal`, `architecture`, and `runbook`.
Token matching is case-insensitive and treats non-alphanumeric characters as
boundaries.

No title, date, source kind, frontmatter value, or body text is copied into the
plan. Frontmatter is used only to detect the documented key signal. Quoted,
nested, duplicate, or malformed keys do not count; a key must be an
unindented, case-insensitive scalar line in the opening block.

The heuristic reports signals; it does not claim that a document is useful,
authoritative, current, safe to ingest, or factually correct.

## Output contract

The external plan is canonical UTF-8 JSON serialized with
`sort_keys=true`, `ensure_ascii=false`, separators `(',', ':')`, and one final
newline. Arrays are sorted as specified below. It must contain:

```json
{
  "format_version": 1,
  "plan_kind": "source_discovery",
  "root": "repo-relative/path",
  "candidates": [
    {
      "path": "docs/auth-rfc.md",
      "signals": ["path:design", "heading:decision"]
    }
  ],
  "findings": [],
  "summary": {
    "files_considered": 1,
    "candidates": 1,
    "skipped": 0
  }
}
```

Required output rules:

- `format_version` is an integer and binds the plan schema.
- `plan_kind` is exactly `source_discovery`; it distinguishes this report from
  Feature 03 ingest plans, even though both plans have a version field.
- `root` is repository-relative and never an absolute machine path.
- Candidate paths are repository-relative, normalized, sorted, and unique.
- `signals` is a sorted, unique list of stable detector codes, never matched
  source excerpts.
- `findings` contain safe codes, paths when safe, severity, and remediation;
  they never contain secret values, raw excerpts, credentials, or full source
  content.
- `summary` counts are deterministic and must reconcile with the arrays and
  traversal results.
- Candidate arrays sort by normalized `path`; `signals` sort lexicographically.
- Findings use the schema `{code, severity, path, remediation}`. `path` is
  nullable only for root or plan-path errors, `severity` is `warning` or
  `error`, and finding arrays sort by `(path-or-empty, code)`.
- Stable finding codes are `root_invalid`, `plan_invalid`,
  `recovery_incomplete`, `unsupported_file`, `binary_file`, `unreadable_file`,
  `invalid_utf8`, `depth_limit`, `entry_limit`, `file_limit`, and
  `bytes_limit`.
- `files_considered` counts supported regular files selected for inspection,
  including files that fail decoding or reading; `skipped` counts files or
  directories excluded before inspection. A file contributes to exactly one of
  these counts. `candidates` equals the length of the candidate array.
- Exit status `0` means the plan was written and has no `error` finding. Exit
  status `2` means the plan was written but the bounded scan was incomplete or
  encountered an `error` finding. Exit status `1` means no plan was written
  because arguments, paths, an existing plan, or recovery state are invalid.
- Diagnostics go to stderr; stdout contains exactly one line. On success it is
  `source-discover: wrote plan (candidates=N, findings=N)`; when no plan is
  written it is `source-discover: no plan written (code=CODE)`. Neither form
  contains source content.

The finding contract is:

| Code | Severity | Count effect | Meaning and remediation |
| --- | --- | --- | --- |
| `root_invalid` | error | none | Root is absent, unsafe, outside the Git root, or not a real directory; supply a safe root. |
| `plan_invalid` | error | none | Plan path is unsafe, existing, or not creatable; supply a new external path. |
| `recovery_incomplete` | error | none | `synthesis/.ingest-transaction` exists; run `obsidian-wiki ingest --recover --rollback` first. |
| `unsupported_file` | warning | skipped +1 | Extension is outside the supported set; no action is required. |
| `binary_file` | warning | considered +1 | NUL content was detected; exclude or convert the file to text. |
| `unreadable_file` | warning | considered +1 | File could not be read; repair access if it should be inspected. |
| `invalid_utf8` | warning | considered +1 | File is not valid UTF-8; convert it before inspection. |
| `depth_limit` | error | none | Maximum depth was reached; narrow `ROOT`. |
| `entry_limit` | error | none | Maximum entries were reached; narrow `ROOT`. |
| `file_limit` | error | none | Maximum supported files were reached; narrow `ROOT`. |
| `bytes_limit` | warning | considered +1 | File exceeds the per-file read limit; narrow or convert it. |

Finding severity and remediation text are literal contract values. Findings
for excluded files use the normalized safe path; root, plan, and recovery
findings use `null` when no safe path can be reported. The first reached limit
is reported and traversal stops. An error finding from a limit makes the scan
incomplete and causes exit `2`; other warnings do not.

The plan is written only to the named external path. Existing plan files are
never overwritten. The implementation writes through a same-directory
temporary file and an exclusive no-replace finalization operation; a
pre-existing plan, concurrent creator, symlink, unsafe parent, or failed
finalization leaves no replacement plan and removes only its own temporary
file.
The command emits a stable error and performs no plan write when the plan path
is inside the wiki, is a symlink, already exists, or cannot be safely created.

The plan is a discovery report, not an applyable ingest plan. It contains no
generated page bytes, receipt, admission hash, index update, log update, or
authorization token. A user who wants to ingest a candidate must separately
provide that source through the existing Feature 02 admission path.

Feature 11A output cannot be transformed implicitly into an ingest plan. The
`plan_kind` field identifies this report; any future Feature 03 compatibility
handling for a mismatched kind belongs to Feature 03.

## Deterministic traversal and safety limits

The fixed limits are maximum depth `8` (root depth is `0`), maximum
directory/file entries `5000` (the root entry counts), maximum supported files
opened `2000`, and maximum bytes read per file `262144`. Traversal visits
directory and file entries in normalized relative path order. There is no
completeness option in Feature 11A.

Path handling must reuse the repository’s existing safe path and symlink
rules. Discovery must not resolve or disclose a path outside the supplied
root, even when a candidate contains links or include directives.

## Admission boundary

Feature 11A does not create, read, compare, or modify Feature 02 receipts. It
must not infer admission from a filename, content hash, or prior discovery
plan.

When a candidate is later admitted, Feature 02 remains authoritative for:

- secret-bearing input rejection;
- normalization and content hashing;
- safe locator construction;
- source-unavailable behavior;
- no-op comparison;
- receipt persistence; and
- credential, query-parameter, and machine-path redaction.

Feature 11A adds no receipt format, receipt lookup, or admission status machine.

## Requirements

- **[MUST] SD-001**: Discovery is read-only with respect to the generated wiki,
  source files, receipts, index, and log.
- **[MUST] SD-002**: The command requires an explicit bounded root and an
  explicit external plan path.
- **[MUST] SD-003**: Discovery never follows symlinks or traverses outside the
  supplied root or current repository boundary.
- **[MUST] SD-004**: The plan uses canonical UTF-8 JSON with versioned schema,
  stable ordering, normalized unique paths, and deterministic counts.
- **[MUST] SD-005**: Candidate detection uses only documented deterministic
  signals and reports signals rather than semantic conclusions.
- **[MUST] SD-006**: Output excludes raw excerpts, source-content secrets,
  credentials, private URL details, absolute machine paths, and full source
  content. Candidate paths remain normalized repository-relative paths.
- **[MUST] SD-007**: An existing plan path, unsafe plan path, invalid root, or
  `<project-name>-llm-wki/synthesis/.ingest-transaction` causes a no-write
  failure with exit status `1`; the recovery remediation is
  `obsidian-wiki ingest --recover --rollback`.
- **[MUST] SD-008**: Feature 02 remains the sole authority for source
  admission, normalization, hashing, receipts, and no-op behavior.
- **[MUST] SD-009**: Discovery produces no applyable ingest payload, receipt,
  index update, log entry, or generated wiki page.
- **[MUST] SD-010**: Traversal uses maximum depth `8`, maximum directory/file
  entries `5000`, maximum supported files opened `2000`, and maximum bytes read
  per file `262144`; reaching a limit emits the corresponding stable finding,
  writes the partial plan, and exits `2`.
- **[MUST] SD-010a**: Unsupported extensions and ignored directories are
  counted as skipped without being opened; symlinks and special files are
  never followed or read.
- **[MUST] SD-010b**: Malformed UTF-8 emits `invalid_utf8` and does not expose
  the malformed bytes; NUL-bearing content emits `binary_file` and is not
  parsed as text.
- **[MUST] SD-010c**: Finding codes, severities, remediation text, exit
  statuses, stdout/stderr rules, serialization, and count reconciliation are
  exactly those defined in this specification.
- **[MUST] SD-011**: Model calls, network access, active-vault access, and
  embedding/vector search are out of scope.
- **[MUST] SD-012**: The helper remains Python standard-library only.

## Non-goals

- Automatically admitting or ingesting candidates.
- Copying source material into the generated wiki.
- Generating source summaries, concepts, entities, or synthesis pages.
- Proving source authority, freshness, secrecy, or factual correctness.
- Emitting Feature 02 receipts from discovery.
- Replacing the Feature 03 exact-output ingest plan.
- Searching external URLs, Obsidian vaults, databases, or cloud services.

## Acceptance criteria

- Given the same bounded root and unchanged files, two runs produce identical
  plan bytes.
- Given a candidate document, the plan reports its normalized relative path and
  stable detector signals without copying metadata or content.
- Given no candidate documents, the plan contains empty candidates and
  reconciled zero counts.
- Given duplicate lexical signals, the candidate and signal arrays remain
  unique and deterministically ordered.
- Given a symlink, special file, binary file, unreadable file, malformed UTF-8
  file, or unsupported extension, the command follows the exact count,
  finding, and no-disclosure rules above.
- Given each configured limit, the plan contains the corresponding finding,
  no later entries are inspected, and the command exits `2` without claiming
  an unconstrained complete scan.
- Given a plan path inside the wiki, a symlink, an existing file, an invalid
  root, or an incomplete recovery journal, the command writes no plan and
  exits `1`.
- Given secret-looking source content, output contains no secret value and no
  source excerpt; source admission remains a separate Feature 02 operation.
- Given an existing legacy wiki, the command does not rewrite or migrate it.

## Implementation gate

This feature is ready for implementation. The implementation must preserve the
fixed limits, finding-code table, supported-extension list, JSON serialization,
exit/status behavior, and Feature 02/03 boundaries above. It must add offline
schema and fixture tests plus a disposable-repository pilot before promotion.
It must not add a receipt type, mutate `index.md` or `log.md`, or broaden
Feature 02’s authority boundary.

This plan is ready to execute under its stated gates.

## Delivery handoff

### Implementation route

Use the `core-development:development-router` implementation workflow and
modify only the standard-library helper at
`skills/project-obsidian-wiki/scripts/obsidian_wiki.py`. Add the command to the
helper’s existing parser/dispatch surface and update the authored command
reference at `skills/project-obsidian-wiki/references/command-surface.md`.
Do not modify generated router output or global skill state.

Implementation order:

1. Add pure path, traversal, detector, finding, and canonical-plan functions.
2. Add the `source-discover ROOT --plan PLAN.json` parser and handler.
3. Add the dedicated tests and command-reference entry.
4. Run the full package suite and the disposable pilot.

### Validation route

The dedicated test module is
`skills/project-obsidian-wiki/tests/test_obsidian_wiki_discovery.py`. The
required validation command is:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s skills/project-obsidian-wiki/tests
```

Also run:

```bash
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
```

The disposable pilot must create a temporary Git repository, initialize a
minimal generated wiki and source tree, exercise a candidate, non-candidate,
symlink, invalid UTF-8, limit, existing-plan, and recovery-journal case, then
verify output bytes, exit statuses, no-write behavior, and absence of source
content in diagnostics. The pilot must leave no files in this repository.
