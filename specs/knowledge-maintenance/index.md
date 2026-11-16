---
type: feature-spec-index
status: active
created: 2026-07-16
---

# Knowledge-Maintenance Specifications

## Purpose

This folder is the specification authority for the Project Obsidian Wiki
plan-before-apply ingest initiative. It replaces the former standalone work
item and separates shared constraints from independently reviewable features.

## Reading Order

1. [Overview](overview.md) — shared outcome, constraints, and scope.
2. [Foundation Contracts](features/01-foundation-contracts.md) — versioned,
   inert purpose and legacy-compatibility contracts.
3. [Source Admission and Receipts](features/02-source-admission-receipts.md)
   — safe input handling and unchanged-source behavior.
4. [Read-Only Ingest Analysis](features/03-read-only-ingest-analysis.md) —
   inspectable exact-output plan generation.
5. [Approved Apply](features/04-approved-apply.md) — stale-plan rejection,
   path-safe staging, and rollback recovery.
6. [MVP Lint and Pilot](features/05-mvp-lint-and-pilot.md) — completed
   recovery-aware lint and pilot-evidence protocol for the MVP.
7. [Wiki Quality Workflows](features/06-wiki-quality-workflows.md) —
   completed quality-workflow contract integrating the child work packages
   below.
8. [Quality Metadata and Interpretive Pages](features/06a-quality-metadata-and-interpretive-pages.md)
   — completed additive metadata and quality conventions.
9. [Read-Only Health Signals](features/06b-read-only-health-signals.md) —
   completed deterministic lint enhancements.
10. [Optional Workflow Assets](features/06c-optional-workflow-assets.md) —
    completed optional dashboard and agent-guidance assets.
11. [Pilot and Rollout](features/06d-pilot-and-rollout.md) — completed
    approval, compatibility, and promotion record for the Feature 06 children.
12. [Typed Relations and Provenance Roadmap](features/07-typed-relations-and-provenance-roadmap.md)
    — completed Markdown-native provenance and
    supersession conventions.
13. [Evidence-Backed Query Packets and Offline Evaluation](features/08-evidence-backed-query-packets-and-evals.md)
    — completed auditable query support and local regression evidence.
14. [LLM Wikid Comparative Review and Compatible Enhancements](features/09-llm-wikid-compatible-enhancements.md)
    — completed optional index-summary and source-kind authoring guidance from
    a comparative design review.
15. [Agentmemory-Compatible Quality Enhancements](features/10-agentmemory-compatible-quality-enhancements.md)
    — completed canonical freshness repair, offline query-packet regression
    corpus, opt-in source-grounded quality contract v2, and read-only review
    planning from a comparative design review.
16. [Corbell-Transferable Knowledge Workflows](features/11-corbell-transferable-knowledge-workflows.md)
    — proposed source admission, structured extraction, review artifacts,
    lifecycle, flow synthesis, relation, and review-prioritization concepts
    adapted from a comparative Corbell review; children 11A–11E are complete
    under their bounded specifications, 11F is rejected, and 11G is deferred.
17. [Deterministic Source-Discovery Plan](features/11a-deterministic-source-discovery-plan.md)
    — completed read-only candidate discovery that reuses Feature 02 admission
    and Feature 03 plan boundaries without creating receipts or wiki writes.
18. [Deterministic Source-Extraction Plan](features/11b-deterministic-source-extraction-plan.md)
    — completed model-free, read-only extraction of explicit evidence markers
    from one repository-local Markdown source; see the pilot evidence.
19. [Deterministic Review Artifact Report](features/11c-deterministic-review-artifact-report.md)
    — completed model-free external review evidence for one authored concept or
    synthesis page; see the pilot evidence.
20. [Lifecycle Metadata and Human Gates](features/11d-lifecycle-metadata-and-human-gates.md)
    — completed additive lifecycle validation for authored concept and
    synthesis pages; see the pilot evidence.
21. [Evidence-Labeled Flow Synthesis](features/11e-evidence-labeled-flow-synthesis.md)
    — completed optional Markdown-native flow structure with explicit evidence
    labels; see the pilot evidence.
22. **Feature 11F — Relation Extensions** — rejected by the user on 2026-08-30;
    no corpus improvement case was identified, so no child specification or
    implementation is authorized.
23. [Project-Wiki Skill Namespace](features/12-project-wiki-skill-namespace.md)
    — completed clean rename of the package's main and alias skills so their
    project-local ownership is distinct from the global Obsidian tools.
24. [Optional Evidence-Ledger Investigation](features/13-optional-evidence-ledger-investigation.md)
    — completed bounded pilot; source-note citation and associated-entity
    follow-up is proposed as Feature 17. No implementation is authorized.
25. [Paper Evidence Authoring and Partial-Source Convention](features/14-paper-evidence-authoring-and-partial-source-convention.md)
    — completed paper-summary profile and partial-source convention with
    opt-in complete and partial source templates; its compatibility pilot and
    package validation passed after init began stamping scaffold freshness dates.
26. [Ingest Trust Boundary and Log Semantics](features/15-ingest-trust-boundary-and-log-semantics.md)
    — complete, independently authored documentation/template follow-up that
    makes supplied-source authority limits and logical-operation log guidance
    explicit without changing runtime behavior.
27. [Expressive Navigation and Synthesis](features/16-expressive-navigation-and-synthesis.md)
    — complete, documentation-only guidance for optional aliases, contextual
    connection review, and Mermaid authoring; no retrieval infrastructure.
28. [Source-Note Citations and Associated Entity Cards](features/17-source-note-citations-and-author-entities.md)
    — proposed source-note citations, durable source-associated entity cards,
    and bidirectional note links; delivery ownership remains open.

## Supporting Analysis

- [Haystack-Supported Local Wiki Search Analysis](analysis/haystack-local-wiki-search.md)
  — recommendation to defer optional indexed retrieval until measured recall
  or scale needs justify a separately approved experiment.

## Status and Gates

- Mode: guided.
- Features 01–05 are complete; their plan, tasks, and Feature 05 pilot evidence
  are complete/passed.
- Feature 06 and children 06a–06d are complete; the Feature 06 pilot evidence
  is passed.
- Deferred work remains explicitly out of the completed releases until it has a
  separate approved feature specification.
- Feature 07 is complete with passed full-suite and pilot evidence. Its
  relation language remains optional and advisory.
- Feature 08 is complete with passed full-suite, non-sensitive pilot, and
  human-review evidence. It preserves the helper's local, read-only query
  boundary.
- Feature 09 is complete with passed package regression and disposable-init
  smoke checks. Parsing, validation, synchronization, and the
  repeated-unlinked-term advisory remain deferred.
- Feature 10 is complete with bounded implementation, passed validation, and
  recorded pilot/promotion evidence in
  [evidence/feature-10-pilot.md](evidence/feature-10-pilot.md).
- Feature 16 is complete as a documentation-only update to the main skill and
  seeded wiki README; no helper or runtime behavior changed.

## Readiness Review (2026-08-30)

- **Collection disposition:** active, with intentionally mixed lifecycle states;
  this directory is a specification portfolio, not one implementation-ready
  work item.
- **Completed baseline:** Features 01–09 and their recorded validation or pilot
  evidence are complete.
- **Completed:** Feature 10 has bounded implementation, passed package and
  disposable-pilot validation, and recorded promotion evidence.
- **Proposed work:** Feature 11 remains a comparative roadmap. Features 11A
  and 11B are separately reviewed and completed child specifications; 11C is
  now complete under its own bounded child specification. Feature 11D is now
  complete under its own bounded child specification, while
  11E is complete under its own bounded child specification. Feature 11F is
  rejected and Feature 11G remains a deferred experiment; neither is
  authorized by 11B, 11C, or 11D.
- **Readiness boundary:** 11A and 11B are complete under their own
  specifications and delivery handoffs. The collection as a whole must not
  be treated as an approval to implement 11F or 11G. Features 11C and 11D were
  delivered through their child specifications, task gates, and pilot evidence.
  Feature 11E was delivered through its child specification, four task gates,
  and pilot evidence.
- **Completed:** Feature 12 delivered the clean `project-wiki*` package-namespace
  rename, with source and local rendered-package evidence. Historical portfolio
  records remain unchanged.
- **Completed (investigation; follow-up proposed):** Feature 13's pilot found
  no exact receipt-to-source association because the current helper renders no
  source-page locator marker. The user identified a need for human-followable
  citations on source notes so readers can return to the original material.
  The user approved drafting a separate source-note citation and associated
  entity-card specification; the proposed contract is Feature 17. See its
  [specification](features/17-source-note-citations-and-author-entities.md)
  and the [investigation record](features/13-optional-evidence-ledger-investigation.md#investigation-record-2026-11-15).
- **Feature 14 delivery:** the user approved documentation delivery on
  2026-11-15 and optional complete/partial paper starter templates on
  2026-11-16. The authoring guide, main-skill cross-reference, and opt-in
  templates are implemented; `project-wiki init` does not copy the new
  starters. At the user's request, init now stamps scaffold frontmatter dates
  so fresh wikis pass stale-page lint checks. The scope amendment and package
  suite result are recorded in [pilot evidence](evidence/feature-14-paper-authoring-pilot.md).
- **Completed:** Feature 15 delivered its documentation/template-only
  source-as-evidence boundary and seeded-log semantics. Helper, CLI,
  raw-capture, transaction, and host-state behavior remain unchanged.
- **Proposed:** Feature 17 captures source-note citations, durable cards for
  known source authors and participants, and bidirectional note/entity links.
  Its delivery mode, card content and identity rules, optional ambiguity-list
  citation representation, legacy coverage, and validation contract remain
  `NEEDS CLARIFICATION`; no implementation approval has been given.

The collection is ready to execute only through an explicitly selected,
implementation-ready child specification under its stated gates.

## Feature 13 Investigation Outcome (2026-11-15)

- Both source records reported `admission.status: absent`; the report did not
  distinguish the receipt-bearing source from the legacy source.
- Follow-up is proposed in Feature 17 and awaits specification review and
  separate implementation approval. It covers human-followable references for
  URLs, local and wiki documents, Slack channels, and Jira tickets; safe source
  locators and Jira alias handling; durable cards for known source authors and
  participants; links from each source note to associated entities and from
  each entity to all referring notes; and optional ambiguity tracking for user
  resolution or evidence-based inference from new information. Citations are
  navigational and do not imply authority, completeness, or claim support. Any
  source-derived implementation proposal, including documentation or template
  changes that implement this follow-up, requires explicit user approval and
  the named adoption-gate review.
