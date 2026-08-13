---
type: implementation-spec
status: approved
priority: should
created: 2026-08-12
depends_on:
  - specs/knowledge-maintenance/features/05-mvp-lint-and-pilot.md
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
---

# Feature 08: Evidence-Backed Query Packets and Offline Evaluation

## Outcome

Make the existing index-first query workflow more auditable without turning the
helper into an answer generator, source verifier, retrieval system, or runtime
judge. An optional evidence mode exposes immutable page identity and
author-declared freshness context for explicitly consulted pages. A checked-in,
offline evaluation corpus then verifies the deterministic packet contract and
gives human reviewers a repeatable rubric for answer grounding.

## Decision and Rationale

The user approved the first two recommendations from the 2026-08-12 Personal
vault review: evidence-backed query packets and an offline evaluation corpus.
The reviewed notes support a hard separation between evidence/observation and
agent interpretation, and between deterministic regression checks and
subjective human review. The current package already has source receipts,
index-first query packets, factual source summaries, explicit inference labels,
and advisory lint; this feature connects those boundaries rather than adding
new infrastructure.

## Scope

1. Add an opt-in `--evidence` mode to `obsidian-wiki query`. It preserves all
   existing packet keys and text output, and adds an `evidence_packet` object
   only when selected.
2. The evidence packet describes only valid, explicitly supplied `--consulted`
   pages. Each descriptor contains the normalized repository-relative path, the
   canonical wikilink, the SHA-256 digest of its exact on-disk UTF-8 bytes, and
   the literal `date_updated` frontmatter value when present.
3. Add a compact query-answer evidence template as an optional package asset,
   not an init file. It separates `## Claims`, `## Evidence`, `## Inference`,
   `## Known gaps`, and `## As of`; it uses ordinary wikilinks and optional
   heading locators. The template is guidance only: the helper neither writes,
   parses, validates, nor evaluates answers or claims.
4. Add a small, non-sensitive offline query evaluation corpus beneath package
   tests. Each case supplies a disposable wiki fixture, a question, expected
   packet evidence pages and expected no-coverage behavior when applicable.
   A shared human-review rubric remains separate. The deterministic test runner
   checks only helper output, containment, schema stability, digests, and
   read-only behavior.
5. Document an optional human rubric: direct factual claims cite an evidence
   page; inference is labeled; evidence dates/digests are not described as
   verification; omissions and uncertainty appear in `Known gaps`; and a
   reviewer can compare an available declared page's byte identity to its
   packet descriptor.

## Resolved Contract

### Evidence Packet

- `query` without `--evidence` is byte-for-byte compatible in its existing JSON
  keys and text sections. It remains read-only unless the existing explicit
  query-history options are used.
- `--evidence` adds no write authority. A query using it without the existing
  explicit `--key-insight` or `--not-covered` history options does not create
  an answer, save a packet, update a page, update `index.md`, append `log.md`,
  or contact an external service. When combined with either existing history
  option, it retains that option's current log behavior only after every
  evidence descriptor validates; a valid combination may change only `log.md`.
- `--consulted` retains its existing log purpose. In evidence mode, each value
  accepts only bare `target[#heading][|alias]` or the corresponding fully
  enclosed `[[target[#heading][|alias]]]` form. After trimming surrounding
  whitespace, it recognizes one whole enclosing bracket pair or no brackets,
  splits once on `|`, then splits the preceding portion once on `#`. The parsed
  target, heading when supplied, and alias when supplied must be nonempty;
  extra delimiters, partial or internal brackets, and newlines are malformed.
  Heading and alias are opaque display text, never file-lookup input. The
  parsed target alone is validated before normalization: its
  `PurePosixPath(...).suffix` must be empty or exactly `.md`; a non-Markdown
  suffix is refused before the existing resolver could append `.md`. The
  normalized target must resolve to a regular Markdown file contained by the
  resolved repo-local wiki root, and neither it nor any path component between
  the wiki root and that file may be a symlink. This permits all such wiki
  files; it adds no directory/type semantics. A malformed, missing,
  non-Markdown, or symlink target follows the existing query operational-error
  convention: it prints one concise diagnostic, returns exit code 2, renders no
  JSON or text packet, and makes no write.
- The JSON object is additive and has this stable shape:

  ```json
  {
    "evidence_packet": {
      "pages": [
        {
          "path": "<wiki-root>/concepts/example.md",
          "wikilink": "[[concepts/example]]",
          "sha256": "<64 lowercase hex characters>",
          "date_updated": "<literal frontmatter value or null>"
        }
      ]
    }
  }
  ```

- `path` is exactly `resolved_file.relative_to(git_root).as_posix()` after the
  containment and symlink checks (for example,
  `<wiki-root>/concepts/example.md`); it is never an absolute path or a user
  spelling. `wikilink` is its canonical extensionless wikilink relative to the
  wiki root (for example, `[[concepts/example]]`). A descriptor is emitted only
  after the regular-file,
  containment, symlink, UTF-8, and existence checks succeed.
- To compute `sha256`, the helper reads raw file bytes, requires that those
  exact bytes decode as UTF-8, and hashes those exact bytes. It must not hash
  re-encoded or newline-normalized text. It decodes the same bytes only to
  inspect frontmatter.
- `date_updated` uses a deliberately narrow, non-YAML rule: inspect only a
  top-of-file frontmatter block. For this inspection only, split decoded text
  into logical lines by removing each line ending. The block opens only if the
  first logical line is exactly `---` and closes at the first later logical line
  that is exactly `---`. Within that block, a candidate is only an unindented
  line matching `^date_updated:[ \t]*(.*?)[ \t]*$`; its value is the captured
  substring after outer space/tab trimming. Exactly one candidate with a
  nonempty value emits that literal value; zero candidates, a blank value,
  duplicates, a malformed line, or no closing delimiter emits `null`. No YAML,
  quote, comment, or date interpretation applies.
- The helper records a byte identity and an author-declared date only. Neither
  field proves factual correctness, source authority, freshness, coverage, or
  human review. Only an author or reviewer may state substantive gaps in a
  separately authored answer record.
- Page descriptors follow first-supplied order after duplicate removal by their
  resolved canonical repository-relative Markdown path. Thus aliases, heading
  locators, and an optional `.md` suffix for the same page produce one
  descriptor. `query --evidence` with no `--consulted` succeeds with
  `pages: []`; that states only that no pages were declared, never coverage,
  non-coverage, adequacy, or the absence of substantive gaps. Existing query
  candidate-page extraction, wikilink normalization, containment, and safety
  behavior remain unchanged.
- The text renderer adds an `Evidence packet:` section only in evidence mode.
  It lists descriptor paths/digests without printing an answer or interpreting
  a page.

### Offline Evaluation Corpus

- Store fixtures and test cases within
  `skills/project-obsidian-wiki/tests/fixtures/query-evals/`; do not create a
  runtime evaluator, background job, model grader, benchmark downloader, or
  network dependency.
- Fixture Markdown is package-local disposable wiki input; focused test code
  names expected deterministic output. Human-written candidate answers and
  reviewer records belong only in the named pilot evidence and use one shared
  rubric. The corpus never stores a model transcript, secret, customer data, or
  an asserted ground-truth answer.
- Deterministic checks verify JSON schema, source/page hashes, declared
  `date_updated` literal passthrough, legacy-page `null`, canonical duplicate suppression,
  invalid-target refusal, pre/post byte identity, and unchanged existing query
  output without `--evidence`.
- Human review is a separate offline step. It assesses groundedness, citation
  coverage, clear inference separation, and explicit known gaps against the
  case rubric; it must not be represented as an automated pass/fail claim.

## Non-Goals

- Generating, scoring, approving, or storing query answers, claims, summaries,
  or rubrics automatically.
- Claim-level truth verification, provenance extraction, source-quality
  scoring, confidence calculation, freshness crawling, automatic updates, or
  human-review promotion.
- RAG, embeddings, BM25/vector search, reranking, a graph database, an MCP
  server, an LLM judge, a scheduled evaluator, hooks, telemetry, or external
  services.
- A new wiki directory, an owned raw-source directory, an active/default vault
  target, or a `--vault-path` override.
- Changes to generic wikilink semantics, lint severity/exit behavior, ingest
  planning/apply authority, Feature 06 metadata, or Feature 07 relations.

## Implementation Plan

1. In `obsidian_wiki.py`, add an evidence-descriptor helper that first parses
   and validates the evidence-only `--consulted` grammar and raw suffix, then
   reuses the normalized wikilink resolver, containment checks, and SHA-256
   helper while adding a raw-byte read that requires UTF-8 decoding before
   frontmatter inspection. Add the `--evidence` query flag and render only the
   additive object/section.
2. Validate consulted evidence pages before any existing optional query-log
   append. Preserve the existing explicit log behavior and refuse safely before
   writes when evidence selection is invalid.
3. Add the optional evidence-record template under the package meta templates,
   document manual copying in the template README, and add the authoring/review
   protocol to the main skill and command-surface reference. Do not add it to
   `TEMPLATE_FILES` or copy it during init.
4. Add disposable wiki fixtures and focused query tests. Keep expected values
   in the test code rather than introducing a fixture schema or evaluator; keep
   the corpus entirely local and standard-library-only, with no model or
   network invocation.
5. Run the full package suite and a disposable-repository pilot containing one
   grounded query packet and one deliberately not-covered query. Record a
   human-reviewed sample answer separately from the deterministic results.

## Expected File Changes

- `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`
- `skills/project-obsidian-wiki/tests/test_obsidian_wiki_query.py`
- `skills/project-obsidian-wiki/tests/fixtures/query-evals/`
- `skills/project-obsidian-wiki/SKILL.md`
- `skills/project-obsidian-wiki/references/command-surface.md`
- `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/README.md`
- `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/meta/query-evidence-packet.md`
- `specs/knowledge-maintenance/evidence/feature-08-pilot.md`

## Test and Pilot Matrix

| Area | Required evidence |
| --- | --- |
| Compatibility | Existing JSON keys and normal text packet are unchanged without `--evidence`; existing query-history behavior remains unchanged. Valid `--evidence` plus history logging changes only `log.md`, after validation. |
| Descriptor correctness | One valid concept/synthesis/source page; digest equals exact on-disk UTF-8 bytes (including a CRLF fixture); literal `date_updated` passthrough; absent/invalid legacy metadata is `null`; the exact bare/enclosed target-heading-alias forms canonicalize and deduplicate in first-supplied order. Fixtures cover exact delimiters, CRLF, blank/indented/duplicate fields, and delimiter suffixes. |
| Safety | Empty target/heading/alias, extra delimiters, partial/internal brackets, traversal, raw non-Markdown suffix (including `notes.txt` when `notes.txt.md` exists), missing, leaf-symlink, and symlinked-parent-directory consulted targets return exit 2 with no packet and byte-identical wiki/index/log state. Invalid evidence plus a history option still makes no write. |
| Empty and no coverage | `query --evidence` without `--consulted` returns `pages: []` with no coverage conclusion. A not-covered case, with zero or more actually consulted pages, does not invent a source, answer, or freshness conclusion. |
| Corpus | Every fixture runs offline; deterministic assertions cover schema, packet order, digests, legacy page compatibility, and no writes. |
| Human rubric | One non-sensitive grounded answer and one not-covered answer are reviewed for citations, inference separation, and explicit gaps. A reviewer reopens each available declared page and compares its exact UTF-8-byte SHA-256 digest to the packet; an unavailable or mismatched file is a stated limitation/gap, never semantic verification. Reviewer status remains human-authored evidence only. |
| Regression | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests` passes. |

## Authorization Gate

This is implementation-ready. Implementation may begin as the next approved
feature slice, but only after focused tests are authored alongside the code.
Promotion requires the full suite and a recorded non-sensitive pilot. Any
proposal to evaluate answer semantics automatically, fetch live freshness data,
or add a retrieval/runtime service requires a separate feature specification.

## Local Review Inputs

These are local research inputs for this decision, not downstream package
dependencies or runtime-resolvable sources.

- `Personal/AI/Agents/Why Every AI Agent Decision Needs a Receipt.md` — evidence
  packets should distinguish observations, `as_of` context, gaps, and model
  interpretation.
- `Personal/AI/Evaluation/Demystifying evals for AI agents Anthropic.md` —
  deterministic regression checks and human/rubric evaluation have different
  authority.
- `Personal/AI/Context-Management/Compaction as Epistemic Failure.md` — only
  persisted artifacts, not transient tool output, support completion claims.
- `Personal/AI/Knowledge-Systems/I Tested 5 LLM Wiki Implementations.md` —
  schema discipline and ingest quality are more valuable than retrieval novelty.
- `Personal/AI/Agents/The case for running AI agents on Markdown files instead
  of MCP servers.md` — durable workflow knowledge belongs in versioned Markdown;
  live execution remains a separate concern.
