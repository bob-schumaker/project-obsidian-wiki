# Source-Summary Authoring

Use this guide when authoring Project Wiki source summaries, optional `tldr` or
`source_kind` frontmatter, citations, or linked entity cards. These are
authoring conventions: the helper does not parse, validate, generate,
normalize, query, or synchronize them. Absent and unrecognized optional fields
remain compatible with existing wikis.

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

## Source Citations

Every source note must help a reader identify and revisit each originating
resource it summarizes. Use one `## Source references` section with one bullet
per originating resource. A citation is a navigation aid; it does not assert
that the source is authoritative, complete, current, or supportive of a claim.
Use a safe clickable link when available, or a plain-text locator when direct
linking is unavailable or unsafe.

```markdown
## Source references

- URL: [Storage guide](https://docs.example.invalid/storage#replication)
- Local document: “Storage review notes, 2026-10-02” (local copy; it may no
  longer be available)
- Wiki: [Architecture Decisions / Storage](https://wiki.example.invalid/adr/storage)
  — “Replication” section (the wiki may change or disappear)
- Slack: `#storage-team` in workspace “Core Infrastructure”; [thread
  reference](https://slack.example.invalid/core-infrastructure/storage-team/2026-10-02)
  at `2026-10-02 10:15 UTC`
- Jira alias as supplied: `OCI Jira: PROJ-1234`
- Jira host as supplied: [PROJ-1234](https://jira.example.invalid/browse/PROJ-1234)
```

Apply these source-specific rules:

- **URLs:** omit user information and remove query values unless each retained
  parameter is known to be safe and needed to locate the resource. Preserve a
  safe fragment locator. If the URL cannot be sanitized without making the
  link unsafe or unusable, omit the direct link and record a safe resource
  identity and why the locator is unavailable.
- **Local documents:** use a repository-relative path only when the document
  is inside the repository and the path is safe to disclose. Otherwise use a
  human-readable title or filename and non-sensitive context. Never record a
  machine-specific absolute path; state that the local copy may no longer be
  available.
- **Wiki documents:** record the page title and wiki or space identity, plus a
  safe link or stable page identifier and section locator when available. A
  wiki's expected longer lifetime is not a permanence guarantee.
- **Slack:** identify the channel and workspace when needed to disambiguate.
  Include a safe message or thread link and timestamp when available.
- **Jira:** record the ticket key and preserve whether the supplied host was a
  common alias such as `OCI Jira` or an actual hostname/URL. Do not guess or
  infer a mapping from an alias to a host.

When no safe, useful locator exists, state the source identity details that
are known and the access or locator limitation. Do not invent a URL, path,
host mapping, source author, or locator.

## Associated Authors and Participants

When the curated source identifies an author or participant, link the source
note to an entity card under `entities/`. An author is a creator of the
originating material, not the wiki owner, source-note curator, or summarizer.
Participants are named contributors, speakers, or attendees in the source
context; a person merely mentioned is not thereby associated. Link an
organization only when the source identifies it as an author or participant.

Use an `## Associated entities` section with one explicit wikilink per known
associated entity. If the source identifies no author or participant, say so
briefly and do not create a placeholder card. Record only durable, relevant
facts supported by the source notes, such as the name, role in the source, or
relevant affiliation. Do not add private contact details, credentials, or
unrelated biography.

Each entity card must contain a `## Referencing notes` section linking to every
authored knowledge page under `sources/`, `entities/`, `concepts/`, or
`synthesis/` that explicitly wikilinks to it. Keep both sides aligned when a
link is added, removed, or corrected. Ordinary text mentions do not count as
links; do not infer identity or add a global name-mention scanner. Directory
indexes, logs, and overview pages are not part of the reverse-reference list.

Reuse an entity card only when source evidence supports the same identity.
Keep distinct same-name people separate when the sources establish that they
are different, using a concise source-grounded disambiguator in the page name.
When identity remains uncertain, do not create an entity link or merge cards.
If you maintain an ambiguity list, use the optional
`entities/ambiguous-identities.md` starter: record the name or reference, source
notes, possible entity cards, supporting evidence, uncertainty, and status.
A user may resolve an entry; an authoring process may infer a match only from
newly recorded source information that supports it, and must record the
evidence and rationale. After resolution, update the source note and entity
card together and mark the ambiguity entry resolved.

The citation and entity-link requirement applies to existing notes as well as
new ones. Review legacy source notes and backfill them through an authorized,
human-reviewed wiki mutation; existing notes without these links remain
structurally valid but are not compliant until updated. Do not silently rewrite
or bulk-migrate existing notes. Update `index.md` when coverage changes and
append a concise `log.md` entry for the mutation.

Optional source-note, entity-card, and ambiguity-list starters are packaged
under `assets/templates/obsidian-wiki/`. Copy only the selected starter into a
repo-local wiki when useful. They are not copied by `project-wiki init`.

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
