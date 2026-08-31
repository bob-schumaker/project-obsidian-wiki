---
type: implementation-spec
status: complete
priority: should
created: 2026-08-30
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/11-corbell-transferable-knowledge-workflows.md
---

# Feature 11E: Evidence-Labeled Flow Synthesis

## Objective

Provide an optional Markdown-native structure for documenting processes in a
synthesis page. The structure makes actors, entry conditions, ordered steps,
dependencies/data, outcomes, failures/recovery, and unresolved steps easy to
inspect while preserving the distinction between direct evidence, inference,
and hypothesis.

This child is an authoring convention and optional template, not an automatic
flow detector or generator. It does not infer omitted steps, invent an order,
promote a hypothesis to fact, or authorize a page mutation. Existing synthesis
pages and pages without the structure retain their current behavior.

## Scope and artifact contract

The flow structure is optional and applies only to `synthesis/` pages. The
implementation asset is exactly the frontmatter-free Markdown fragment
`skills/project-obsidian-wiki/assets/templates/obsidian-wiki/meta/flow-synthesis.md`.
It begins with `## Flow`, contains the headings shown below in the recommended
order, and uses `...` only as author-replacement placeholder text. It is not a
complete page and is not copied by `init`. A page may contain one `## Flow`
section. The template recommends the subsections below in this order, but v1
does not parse or enforce section order:

```markdown
## Flow

### Actors
- Evidence: direct
- Basis: [[sources/process-notes]]
- Description: ...

### Entry condition
- Evidence: direct
- Basis: [[sources/process-notes]]
- Description: ...

### Steps
#### 1. Step name
- Evidence: direct | inference | hypothesis
- Basis: [[sources/process-notes]]
- Description: ...

### Dependencies and data
- Evidence: direct | inference | hypothesis
- Basis: [[sources/process-notes]]
- Description: ...

### Outcome
- Evidence: direct | inference | hypothesis
- Basis: [[sources/process-notes]]
- Description: ...

### Failure and recovery
- Evidence: direct | inference | hypothesis
- Basis: [[sources/process-notes]]
- Description: ...

### Unresolved steps
- Evidence: direct | inference | hypothesis
- Basis: [[sources/process-notes]]
- Description: ...
```

The author may omit a subsection when it is genuinely not applicable, but may
not silently represent an unknown as a completed step. The following are
human-enforced v1 authoring conventions, not parser rules: each non-empty claim
is represented as a block with exactly one `Evidence`, `Basis`, and
`Description` line; `Evidence` is exactly one of `direct`, `inference`, or
`hypothesis`; and `Basis` contains one or more ordinary Markdown wikilinks.
For a direct claim, at least one basis link should resolve to a note under
`sources/`. Basis links support the author's statement but do not independently
assert its truth. Inline citation syntax is out of scope for v1.

`direct` means the cited source explicitly states the claim; `inference` means
the author derives it by interpreting cited evidence; and `hypothesis` means
the author proposes it without sufficient evidence to establish it. All three
labels retain their basis line when support exists; `Basis: none identified`
is allowed only for a hypothesis and makes the lack of support explicit.

The template recommends headings of the form `#### N. Step name`, numbered
contiguously from 1 for readability. The author controls the order, and the
numbering is not machine-validated. The explicit unresolved-step location
makes missing process evidence visible rather than filled by automation;
unresolved entries describe the uncertainty or missing evidence and never
present an inferred step as completed.

## Validation and mutation boundary

Feature 11E v1 supplies an optional template and authored guidance. It does
not add a helper command, parser, automatic section insertion, or generated
page mutation. Human or authorized authoring workflows may use the template
through the existing repo-local mutation gates.

If a later validator is added, it may report malformed labels, missing basis,
duplicate flow sections, or invalid step numbering, but it must not rewrite the
page. Such validation is outside this child’s v1 delivery unless the task slice
below explicitly adds it. Existing quality-contract, provenance, lifecycle,
relation, index/log, recovery, and raw-immutability rules remain authoritative.

The flow structure does not change confidence, lifecycle, ranking, retention,
query results, relation effects, or acceptance state. It is not a replacement
for Feature 11B extraction or Feature 11C review artifacts, and it is not
included in those outputs automatically.

## Implementation route and boundaries

Use `delivery-and-change:documentation-authoring` with the existing
standard-library package-test route:

1. Add one optional, non-init-scaffolded flow template under the existing
   authored template assets.
2. Add the source-of-truth guidance at
   `skills/project-obsidian-wiki/references/flow-synthesis.md`, describing the
   human-enforced evidence vocabulary, basis rule, recommended step format,
   and unresolved-step rule.
3. Add a focused package test that asserts the template and guidance are
   present, preserves the existing page scaffold, and proves neither is copied
   by normal `init`.
4. Do not add a parser, auto-generation path, model/network integration, or
   lifecycle/relation mutation.

## Validation and pilot

Tests inspect the exact template and guidance artifacts, including a complete
direct-evidence example, mixed direct/inference/hypothesis examples, an
explicitly unresolved example, the no-inference boundary, template/guidance
presence, init non-copy behavior, and unchanged legacy/template-independent
package behavior. They do not parse arbitrary authored pages or claim to
enforce the conventions. The test suite must remain standard-library only.

The focused test command is:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s \
  skills/project-obsidian-wiki/tests -p 'test_obsidian_wiki_flow_synthesis.py'
```

The compatibility gate is:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover \
  -s skills/project-obsidian-wiki/tests
git diff --check
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run
```

The disposable pilot must initialize a temporary repository, manually copy the
optional template outside `init`, author one synthesis page with source links
and mixed evidence labels, and run only the existing read-only commands
`lint`, `lint --json`, and `query --json` against that page. Record command
lines and exit statuses, before/after hashes for the page, index, log, receipts,
and all wiki Markdown files, plus the absence of model or network calls, in
`evidence/feature-11e-pilot.md`. The pilot does not test parsing or automatic
authorship.

## Delivery record

The four F11E tasks were delivered in order through
`delivery-and-change:documentation-authoring`. The delivered implementation is
the optional template, authored guidance, focused tests, and disposable-pilot
evidence. The full package suite passed, and the pilot records that no step was
inferred or automatically authored.

This plan was implementation-ready and has now been delivered under its stated
gates.
