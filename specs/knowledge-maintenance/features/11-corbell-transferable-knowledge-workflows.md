---
type: implementation-spec
status: proposed
priority: should
created: 2026-08-30
depends_on:
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
  - specs/knowledge-maintenance/features/07-typed-relations-and-provenance-roadmap.md
  - specs/knowledge-maintenance/features/08-evidence-backed-query-packets-and-evals.md
  - specs/knowledge-maintenance/features/10-agentmemory-compatible-quality-enhancements.md
---

# Feature 11: Corbell-Transferable Knowledge Workflows

## Objective

Evaluate and, in bounded additive slices, adopt useful workflow ideas observed
in the local Corbell repository: two-stage source admission, structured
knowledge extraction, deterministic fallback, typed relations, review
sidecars, explicit lifecycle, flow-oriented synthesis, and change-coupling
signals.

The goal is more inspectable corpus maintenance while preserving the existing
contract: raw sources are immutable, generated content is repo-local, lint and
analysis are read-only, and humans accept interpretations.

This is a proposal only. It does not authorize implementation, LLM
integration, automatic ingestion, embeddings, external exports, scheduled
review, or migration of existing pages.

## Comparative basis

Corbell is a multi-repository architecture graph and design-specification tool.
Its transferable ideas are workflow patterns, not a recommendation to copy
its product surface.

Evidence reviewed:

- Candidate document discovery and confirmation:
  `corbell/core/docs/scanner.py` and `corbell/core/docs/models.py`.
- Durable document extraction: `corbell/core/docs/learner.py`.
- Typed nodes and edges: `corbell/core/graph/schema.py`.
- Separate review artifacts: `corbell/core/spec/reviewer.py`.
- Lifecycle and validation: `corbell/core/spec/linter.py` and
  `corbell/core/spec/schema.py`.
- Ordered process evidence: `corbell/core/graph/flow_tracer.py`.
- Git co-change relationships: `corbell/core/graph/git_coupling.py`.

Corbell’s architecture graph, vector embeddings, cloud/model integrations,
UI, and Linear/Jira/Notion exporters are outside this feature.

## Design principles

### Preserve the authority boundary

The helper may discover, validate, summarize, and report. It must not decide
that a candidate is authoritative, that an interpretation is true, or that a
page should be retained, superseded, or deleted.

### Separate evidence from interpretation

Source pages remain factual summaries of immutable material. Decisions,
rationale, hypotheses, contradictions, and flow interpretations belong in
concept or synthesis pages with explicit source links.

### Prefer deterministic inspection

Every workflow has a model-free analysis path. Optional model enrichment may
improve a draft or review report, but model failure must never prevent safe
inspection or cause an automatic write.

### Keep state visible and changes additive

Candidates, findings, lifecycle markers, and prioritization signals must be
explicit and inspectable. Existing pages, commands, JSON output, and relation
behavior remain valid unless a later feature defines a compatible extension.

## Scope

### A. Source discovery and admission

Add a read-only discovery plan for an explicitly bounded set of repository
paths. A candidate may contain:

```yaml
path: docs/auth-rfc.md
title: Authentication RFC
source_kind: design_doc
detected_date: 2026-08-20
admission_status: proposed
reasons:
  - contains decision-oriented headings
  - contains source metadata
```

Discovery must not ingest, copy, rewrite, or relocate candidates. Admission is
an explicit subsequent action and still requires curated, de-secreted content
under the existing ingest protocol. No default recursive crawl, network fetch,
active-vault scan, or unbounded traversal is introduced.

### B. Structured extraction profile

The bounded first slice is defined by
[Feature 11B](11b-deterministic-source-extraction-plan.md). It surfaces,
without asserting truth:

- decisions and alternatives;
- rationale and constraints;
- terminology and named entities;
- uncertainty and stated confidence;
- contradictions or competing claims;
- affected concepts, entities, and systems; and
- candidate flow steps or failure points.

Extraction output is review input, not a generated concept. Feature 11B uses
only its fixed headings, frontmatter, explicit-label vocabulary, limits, and
line-location schema. Model output is not part of 11B; any later enrichment
requires a separately approved child contract and remains marked proposed
until accepted.

### C. Deterministic fallback and model enrichment

The allowed sequence is:

```text
curated source -> deterministic extraction -> optional enrichment
               -> review report or analyze plan -> authorized mutation
```

Model calls require explicit input/output limits. Errors, timeouts, malformed
responses, and unavailable credentials fall back to deterministic results and
produce visible warnings. The standard-library-only helper remains model-free;
any model support requires a separately approved integration boundary.

### D. Typed relations and provenance

Retain `derived_from` and `supersedes`. Consider these additive relations:

| Relation | Meaning | Target | Default effect |
| --- | --- | --- | --- |
| `supports` | Supports an interpretation. | source/concept/synthesis | advisory |
| `contradicts` | Conflicts with an interpretation. | source/concept/synthesis | advisory |
| `applies_to` | Applies a rule or concept to a scope. | entity/concept | advisory |
| `derived_from` | Interpretation is based on a page. | source/concept/synthesis | existing |
| `supersedes` | New interpretation replaces an older scope. | concept/synthesis | existing |

Relations must resolve within the generated wiki and remain Markdown-native.
Any metadata such as `basis`, `scope`, or `note` is author-declared and cannot
claim machine-verified truth. Relations do not change ranking, visibility,
confidence, retention, or validity by default.

### E. Review artifacts

Feature 11C defines the first bounded review-artifact convention in
[the child specification](11c-deterministic-review-artifact-report.md): one
deterministic external JSON report for one existing concepts or synthesis page.
It reuses Feature 10 findings and review-plan items and may cover provenance,
required sections, relation resolution, freshness, and path drift. It does not
perform semantic contradiction or data-gap interpretation.

Review generation never rewrites the authored page body, frontmatter,
index/log, or receipts. The report identifies its subject and explicit
`--as-of` date, is not source evidence, and is not consumed by ingest/query.
In-wiki review metadata and durable sidecars remain deferred beyond 11C v1.

### F. Lifecycle states

Feature 11D defines the bounded additive lifecycle field and human gate in
[the child specification](11d-lifecycle-metadata-and-human-gates.md). It is
optional frontmatter on concept and synthesis pages and is validated
read-only; the helper never sets or transitions lifecycle state.

| State | Meaning | Advancement |
| --- | --- | --- |
| `draft` | Incomplete or being prepared. | authorized agent or human |
| `review-needed` | Created or materially changed; needs review. | deterministic workflow |
| `accepted` | Human accepted for durable use. | human only |
| `superseded` | Replaced for an explicit scope. | human-authorized mutation |

State remains separate from `confidence`, `human_reviewed`, and lint severity.
Automated checks cannot set `accepted` or `superseded`; pages without the field
retain current behavior. Lifecycle-aware review artifacts and mutation paths
remain deferred beyond 11D v1.

### G. Flow-oriented synthesis

Feature 11E defines the optional structure in
[the child specification](11e-evidence-labeled-flow-synthesis.md). It covers
actors, entry condition, ordered steps, dependencies/data, outcome,
failure/recovery, and unresolved steps. It must not infer omitted steps. Each
non-empty flow claim has an explicit `Evidence` label and `Basis` citation;
direct evidence, inference, and hypothesis remain distinct.

### H. Change-coupling signals

Future read-only review planning may use bounded, explicitly supplied history
to prioritize inspection. It must report its time window and evidence basis
and must never trigger updates, deletion, supersession, or confidence changes.
This remains deferred pending history-input, privacy, and retention review.

## Requirements

- **[MUST] C11-001**: Discovery and analysis never mutate a target wiki.
- **[MUST] C11-002**: Discovery is separate from explicit, curated admission.
- **[MUST] C11-003**: Raw immutability, repo-local containment, the 15-page
  cap, index/log synchronization, and recovery boundaries remain unchanged.
- **[MUST] C11-004**: Model-assisted workflows have deterministic fallbacks and
  visible failure reporting.
- **[MUST] C11-005**: Extracted candidates are not durable concepts until an
  authorized mutation creates or updates a concept or synthesis page.
- **[MUST] C11-006**: New relations, if implemented, are additive, validated,
  and advisory by default.
- **[MUST] C11-007**: Review artifacts never replace or rewrite page bodies.
- **[MUST] C11-008**: Automation cannot set human acceptance or supersession.
- **[MUST] C11-009**: Flow synthesis distinguishes direct evidence, inference,
  and hypothesis and cites direct claims.
- **[MUST] C11-010**: Change-coupling is read-only prioritization, never refresh.
- **[MUST] C11-011**: The helper remains Python standard-library only unless a
  separate integration boundary is approved.
- **[MUST] C11-012**: Implementation requires a bounded child feature,
  compatibility analysis, and test plan.

## Non-goals

- Corbell’s architecture graph, embeddings, vector search, UI, or exporters.
- Automatic crawling, admission, concept generation, or contradiction solving.
- Runtime memory, retention scoring, access tracking, or session capture.
- Scheduled jobs, background daemons, network research, or database replacement.
- Treating Git co-change frequency as proof of semantic dependency.

## Proposed implementation slices

1. **11A — Discovery plan:** candidates only; Feature 02 remains the sole
   authority for admission and receipts.
2. **11B — Extraction profile:** deterministic candidates and optional marked
   enrichment.
3. **11C — Review artifacts:** deterministic external interpretive-page
   reports without body or wiki metadata rewrites; see the child spec.
4. **11D — Lifecycle metadata:** additive, lint-validated states and
   human-approval gates; see the child spec.
5. **11E — Flow template:** optional evidence-labeled process documentation;
   see the child spec.
6. **11F — Relation extensions:** rejected by the user on 2026-08-30 because
   no corpus improvement case was identified; do not implement.
7. **11G — Change coupling:** deferred history-based prioritization experiment.

11A and 11B are recommended first. 11C can reuse Feature 10’s quality and
review-plan machinery. 11G remains deferred because it would expand the
history, privacy, and compatibility surfaces.

## Acceptance criteria

- Every transferable idea has a corpus adaptation and a safety boundary.
- Slices have explicit write boundaries and do not authorize one unbounded
  implementation.
- Features 06–10 remain the compatibility baseline.
- Source facts, candidates, findings, accepted interpretations, and
  superseded interpretations are distinct states/artifacts.
- Future implementation can be tested offline with deterministic fixtures and
  without a model, network, active vault, or external service.

## Validation plan for child features

Each child feature must test valid, invalid, duplicate, malformed, and boundary
inputs; compatibility for pages without new metadata; path containment and
secret-looking content; and byte/hash preservation for read-only analysis.
Model slices must test failure fallback. Mutation slices require a disposable
repository pilot and updated specification/index evidence before promotion.

Completion requires evidence that old pages and existing command contracts
retain their declared behavior; generating a report or metadata is not enough.
