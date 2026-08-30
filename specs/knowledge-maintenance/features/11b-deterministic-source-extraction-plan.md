---
type: implementation-spec
status: complete
priority: should
created: 2026-08-30
depends_on:
  - specs/knowledge-maintenance/features/02-source-admission-receipts.md
  - specs/knowledge-maintenance/features/03-read-only-ingest-analysis.md
  - specs/knowledge-maintenance/features/11a-deterministic-source-discovery-plan.md
  - specs/knowledge-maintenance/features/11-corbell-transferable-knowledge-workflows.md
---

# Feature 11B: Deterministic Source-Extraction Plan

## Objective

Add a bounded, deterministic evidence-locator for one explicitly selected
Markdown source. The command reports author-marked candidates with literal
values and line locations in an external canonical JSON plan. It does not
decide that a candidate is true, authoritative, accepted, or ready for wiki
mutation.

This child narrows the parent Feature 11 extraction profile to an offline,
model-free first slice. Optional model enrichment is explicitly deferred to a
separately approved child and is not part of this command, schema, or gate.

## Scope and command

The command is:

```text
obsidian-wiki source-extract SOURCE --plan PLAN.json
```

`SOURCE` is exactly one explicitly supplied `.md` or `.markdown` regular file
inside the current Git root. It must be outside the generated
`<project-name>-llm-wki` directory, must not be a symlink, and must be valid
UTF-8 without NUL bytes. It must also pass the existing high-confidence
secret-looking-content check; rejected content is never copied into a plan.
The source is not discovered recursively; Feature 11A remains the bounded
candidate-discovery option.

`PLAN` is a new external path using the existing safe external-plan behavior.
It must not exist, be a symlink, have an unsafe parent, or resolve inside the
generated wiki. The command refuses while the existing ingest recovery journal
is incomplete. It writes only the named plan; it never writes the source,
wiki, receipt, `index.md`, or `log.md`.

The implementation reuses the helper's current Git-root containment,
symlink, recovery, canonical-JSON, and no-replace plan-path boundaries. It
uses no network, active-vault lookup, embedding, model call, dependency, or
Feature 03 ingest payload.

## Deterministic extraction profile

The extractor reads only these observable signals, outside fenced code blocks:

1. An opening YAML-like frontmatter block delimited by `---`. Only an
   unindented scalar `key: value` line is eligible; values are retained as
   trimmed literal text and are never YAML-coerced.
2. An ATX Markdown heading (`#` through `######`) whose normalized heading
   text is one of the accepted labels below. Its candidate value is the
   trimmed direct body through the line before the next ATX heading of equal
   or lower level. Empty bodies produce no item.
3. An unindented `Label: value` body line. The value is retained as trimmed
   literal text. Labels in fenced code, indented code, block quotes, and
   list items do not match.

Matching is case-insensitive and collapses internal whitespace. The accepted
labels and output kinds are fixed:

| Output kind | Accepted labels |
| --- | --- |
| `decision` | `decision`, `decisions` |
| `alternative` | `alternative`, `alternatives` |
| `rationale` | `rationale` |
| `constraint` | `constraint`, `constraints` |
| `term` | `term`, `terms`, `terminology` |
| `entity` | `entity`, `entities`, `named entity`, `named entities` |
| `uncertainty` | `uncertainty`, `uncertainties` |
| `confidence` | `confidence` |
| `contradiction` | `contradiction`, `contradictions`, `competing claim`, `competing claims` |
| `affected_concept` | `affected concept`, `affected concepts` |
| `affected_entity` | `affected entity`, `affected entities` |
| `affected_system` | `affected system`, `affected systems` |
| `flow_step` | `flow step`, `flow steps` |
| `failure_point` | `failure point`, `failure points` |

Frontmatter keys use the same normalized label vocabulary. Frontmatter,
heading, and body-label matches are independent; distinct source locations are
not deduplicated. The extractor never infers a kind from ordinary prose,
extracts an entity from a name, resolves a contradiction, fills an omitted
flow step, or generates a summary.

## Output contract

The plan is canonical UTF-8 JSON serialized with `sort_keys=true`,
`ensure_ascii=false`, separators `(',', ':')`, and one final newline:

```json
{
  "format_version": 1,
  "plan_kind": "source_extraction",
  "profile": "deterministic_v1",
  "source": {
    "path": "docs/auth-rfc.md",
    "sha256": "sha256:...",
    "bytes": 1234
  },
  "items": [
    {
      "kind": "decision",
      "signal": "heading:decision",
      "text": "Use short-lived access tokens.",
      "location": {
        "path": "docs/auth-rfc.md",
        "start_line": 12,
        "end_line": 14
      }
    }
  ],
  "findings": [],
  "summary": {"items": 1}
}
```

Every item contains only a fixed kind, signal, trimmed literal source text,
and repository-relative line location. Items sort by
`(start_line, end_line, kind, signal, text)`. Findings use the existing safe
finding shape `{code, severity, path, remediation}` and sort by
`(path-or-empty, code)`. Diagnostics never print source text, secret values,
absolute paths, or model output.

The fixed source limit is `262144` bytes, reused from Feature 11A. The fixed
item limit is `200` total items. When the item limit is reached, extraction
stops, records `item_limit`, writes the bounded partial plan, and exits `2`.
An empty source is valid and produces an empty item list.

Stable finding codes are:

| Code | Severity | Meaning |
| --- | --- | --- |
| `source_invalid` | error | Source is missing, unsafe, outside the Git root, inside the wiki, a symlink, or not a regular file. |
| `secret_looking_content` | error | The existing high-confidence secret-content check rejected the source; do not emit its values. |
| `report_invalid` | error | Plan path is unsafe, existing, a symlink, inside the wiki, or not safely creatable. |
| `recovery_incomplete` | error | An ingest recovery journal exists; run `obsidian-wiki ingest --recover --rollback`. |
| `unsupported_file` | error | Source extension is not `.md` or `.markdown`. |
| `binary_file` | error | NUL content was detected; no text is parsed. |
| `invalid_utf8` | error | Source is not valid UTF-8. |
| `bytes_limit` | error | Source exceeds the fixed byte limit. |
| `frontmatter_unclosed` | warning | Opening frontmatter has no closing delimiter; no candidates are emitted because the remainder cannot be safely classified as body text. |
| `item_limit` | warning | The fixed item limit stopped extraction; the plan is partial. |

Exit status `0` means a complete plan was written with no warning or error
finding. Exit status `2` means a plan was written but extraction is partial or
has a warning/error finding. Exit status `1` means no plan was written because
the source, secret check, plan path, or recovery state is invalid. The command emits one
stable stdout line: either `source-extract: wrote plan (items=N,
findings=N)` or `source-extract: no plan written (code=CODE)`.

## Requirements

- **[MUST] SE-001**: Analysis is read-only for source files, the generated
  wiki, receipts, index, and log.
- **[MUST] SE-002**: Exactly one explicit repository-local Markdown source and
  one new external plan path are required.
- **[MUST] SE-003**: Source and plan path handling reuse repository
  containment, symlink, no-replace, and recovery boundaries.
- **[MUST] SE-004**: Extraction uses only the fixed deterministic signals and
  label vocabulary in this specification.
- **[MUST] SE-005**: Every item has a literal value, stable signal, and exact
  repository-relative line location.
- **[MUST] SE-006**: Canonical JSON, item ordering, finding ordering, limits,
  exit statuses, diagnostics, and count behavior are stable.
- **[MUST] SE-007**: Output contains no generated page bytes, receipt,
  authorization, accepted interpretation, or model output.
- **[MUST] SE-008**: Model calls, network access, active-vault access, and
  semantic inference are out of scope.
- **[MUST] SE-009**: The helper remains Python standard-library only.
- **[MUST] SE-010**: A later model-enrichment child must define its own
  authorization, limits, validation, timeout, fallback, and provenance
  contract; it cannot extend this command implicitly.

## Implementation route

Use the `core-development:development-router` implementation workflow.
Modify only these authored surfaces:

- `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`: pure extraction
  functions, command handler, parser/dispatch entry, and canonical plan
  writing by reusing existing helpers;
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_extraction.py`:
  focused offline contract tests; and
- `skills/project-obsidian-wiki/references/command-surface.md`: command
  guidance and the read-only boundary.

Do not add a parser class, profile registry, YAML dependency, model adapter,
alias skill, generated router output, wiki mutation path, or generalized
extraction framework.

## Validation and pilot gate

Implementation must add tests for every accepted label and signal, source-order
and repeated-run determinism, duplicates, empty results, fenced-code and
indented/list exclusions, opening and unclosed frontmatter, literal values,
line ranges, item and byte limits, and all fixed finding/exit behaviors.

It must also test unsupported extension, binary, invalid UTF-8, symlink,
outside-root, inside-wiki, unsafe/existing plan, incomplete recovery, secret-
looking content, source byte preservation, and unchanged wiki hashes.

Before promotion, run the package suite, helper help, and a disposable Git
repository pilot containing only non-sensitive fixtures. The pilot must prove
canonical byte-identical reruns, no report replacement, no source/wiki/index/
log/receipt mutation, safe diagnostics, and the declared exit statuses. Record
the results in `evidence/feature-11b-pilot.md` and update the index only after
the evidence passes.

## Readiness and delivery handoff

The child was implementation-ready for the bounded contract above and has now
been delivered. This plan was ready to execute under its stated gates.

Delivery uses the `core-development:development-router` implementation
workflow and the `deliver-ready-item` downstream workflow. The authoritative
target is this child specification. The named implementation route, modified
file set, validation commands, acceptance checks, and promotion evidence gate
above are the complete handoff. Delivery may implement the command and tests,
but may not widen the input, signal, output, model, or mutation boundaries.
