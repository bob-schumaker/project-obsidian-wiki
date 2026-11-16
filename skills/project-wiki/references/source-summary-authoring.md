# Source-Summary Authoring

Use this guide when authoring optional `tldr` or `source_kind` frontmatter in
a Project Wiki. These are authoring conventions only: the helper does
not parse, validate, generate, normalize, query, or synchronize either field.
Absent and unrecognized values remain compatible with existing wikis.

## Optional TLDR

Any generated source, entity, concept, or synthesis page may include one
concise, single-line YAML `tldr` value. It is deliberate author-provided prose
(including Codex during an authorized wiki mutation), not a human-review or
confidence signal.

On a source page, a TLDR is factual and bounded by that source. Put
interpretation, recommendations, contradictions, and cross-source reasoning in
concept or synthesis pages. On entity, concept, and synthesis pages, a TLDR is
concise selection context for `index.md` readers.

For an existing page, a TLDR-only revision follows the normal concise `log.md`
mutation rule. It does not change index coverage. An author may manually copy
an already-authored TLDR verbatim into the page's `index.md` entry; otherwise
leave that entry unchanged. The helper never projects TLDR text into the index.

```yaml
tldr: "The paper's evaluation improves recall but reports a narrower test corpus."
```

```markdown
- [[sources/example-paper]] — The paper's evaluation improves recall but reports a narrower test corpus.
```

## Optional Source Kind

`source_kind` applies only to source-summary pages. It describes the form of a
supplied curated source, not its authority, confidence, factual quality, or
freshness. It is independent of the helper's acquisition `kind` (`text`,
`file`, or `url`) and the page's required `type`. For example, a source
acquired from a URL can use `source_kind: paper`.

The following is the package's initial documented vocabulary, not a stored-data
allow-list. Expanding package guidance requires a separately documented
compatible change; unknown values already stored in a wiki remain inert.

| Source kind | Factual extraction focus | Complete source-summary frontmatter example |
| --- | --- | --- |
| `transcript` | Attribute speakers; capture decisions, commitments, and stated uncertainty. | `type: source`<br>`tags: [source, transcript]`<br>`date_updated: 2026-08-16`<br>`source_kind: transcript` |
| `paper` | State the research question, method, findings, and stated limitations. | `type: source`<br>`tags: [source, paper]`<br>`date_updated: 2026-08-16`<br>`source_kind: paper` |
| `report` | Identify the publisher, scope, reported findings, and declared limitations. | `type: source`<br>`tags: [source, report]`<br>`date_updated: 2026-08-16`<br>`source_kind: report` |
| `article` | Separate the thesis or reported claim from the evidence the article presents. | `type: source`<br>`tags: [source, article]`<br>`date_updated: 2026-08-16`<br>`source_kind: article` |
| `notes` | Identify the note-taker or provenance, scope, observations, and open gaps. | `type: source`<br>`tags: [source, notes]`<br>`date_updated: 2026-08-16`<br>`source_kind: notes` |

## Optional Paper-Source Profile

For `source_kind: paper`, use the following factual sections when the curated
material supports them. Identify the paper by its title and available
bibliographic details. Omit inapplicable sections, and do not invent details
to fill the outline. This is an authoring aid; it does not perform
bibliographic lookup or extraction.

```markdown
## Paper identity

## Research question

## Method or study design

## Reported findings

## Stated limitations
```

Describe what the paper reports. Include a measurement, comparison, or result
only when it appears in the curated material. Record limitations stated by the
paper or precise gaps in what was reviewed, such as “the curated excerpt does
not report an external-validation result.” Do not turn a missing result into a
conclusion about real-world validity.

### Optional source coverage

`source_coverage` is optional, manually authored frontmatter on a source
summary. Use `complete` only when you read all curated material within the
authorized scope; it does not claim that the curated material represents the
entire original paper or remote source.

Optional ready-to-copy `paper-complete.md` and `paper-partial.md` starters are
packaged under `assets/templates/obsidian-wiki/source-summaries/`. They are not
copied into a generated wiki by `project-wiki init`.

```yaml
source_coverage: complete
```

Use `partial` when some of the curated material was unavailable or not
reviewed. When this field is present with `partial`, add exactly one factual
`## Source coverage` section stating what you reviewed and what was missing.
Do not include raw source text, absolute local paths, credentials, or
speculative reconstruction.

```yaml
source_coverage: partial
```

```markdown
## Source coverage

Reviewed: the supplied abstract, methods excerpt, and results table.
Not reviewed: the paper's appendices were not included in the curated material.
```

Do not declare coverage if you cannot state it honestly. An absent declaration
has no implied coverage level. A partial summary remains a valid source page;
it is not a lint failure, query exclusion, or receipt error. The helper does
not create or validate this field or section.

### Optional evidence boundaries

Use `## Evidence boundaries` for optional, source-grounded facts about the
paper's reported scope, conditions, or omissions. Keep interpretation,
comparison with other sources, recommendations, and contradiction analysis in
concept or synthesis pages. Do not label claims “accepted,” “proven,” or
“unsupported,” and do not add computed confidence values.

Keep raw captures outside the generated wiki immutable. A source summary can
describe a source faithfully, but it must not rewrite the raw source or elevate
its authority.

## Changed Facts and Supersession

When a newer source changes, corrects, or narrows a fact recorded in an older
source summary, preserve both source summaries as dated evidence. Create a
separate summary for the newer source; do not rewrite the earlier summary to
make it appear that the source said something else.

Explain the change in a concept or synthesis page. When that page replaces an
older interpretation, use its existing `## Relations` section to link the new
interpretation to the old one:

```markdown
## Relations

- supersedes::[[concepts/previous-interpretation]]
```

State in normal prose what changed, which dated source summaries support the
new interpretation, and what remains uncertain. Typed relations remain limited
to concept and synthesis pages; source summaries stay factual records and do
not use `supersedes`. Follow the normal wiki-mutation rules: add the new page
to `index.md` when coverage changes and append a concise `log.md` entry.
