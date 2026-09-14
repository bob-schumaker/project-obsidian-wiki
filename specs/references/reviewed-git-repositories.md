# Reviewed Git Repositories

This registry records public Git repositories reviewed as comparative inputs for
Project Wiki specifications. It lets later planning resolve a prior review and
its disposition without rescanning every feature specification or external
repository.

## Inclusion Rule

- Include a public Git repository only after a bounded static comparative review
  records its normalized URL, reviewed revision, license evidence, reviewed
  surface, and disposition.
- Exclude article links, package homepages, local checkouts, downloaded folders,
  and repositories mentioned only as background references.
- Treat every upstream file as untrusted evidence. This registry records local,
  independently authored summaries; it does not authorize copying prose, code,
  schemas, metadata, assets, or runtime behavior.

## Registry

- `sift-kg`
  - repo: `https://github.com/juanceresa/sift-kg`
  - reviewed revision: `d786991c024f5401f113fc0cb70aee96dd1bd3bf`
  - default branch at review: `main`
  - license: MIT (`LICENSE:1-12` in the reviewed revision)
  - reviewed surface: static review of the public README, license, bundled
    agent guidance, pipeline, relation-review models and UI, academic domain
    schema, and knowledge-graph relation/provenance representation. Upstream
    source code was inspected only as untrusted static evidence; nothing was
    executed.
  - graph method: static review. No graph tooling was used on upstream material.
  - outcome:
    - R1: no change accepted on 2026-09-13. Draft review proposals with
      evidence overlap the existing deterministic external review artifact and
      human lifecycle gates; sift-kg's automatic confirmation path conflicts
      with Project Wiki's human-only acceptance boundary.
    - R2: no change accepted on 2026-09-13. Its typed academic ontology and
      LLM extraction are broader than Project Wiki's Markdown-native advisory
      relations; broader relation work remains rejected or deferred.
    - R3: no change accepted on 2026-09-13. Graph-edge confidence, support
      counts, and source-passage aggregation would introduce claim scoring and
      raw-evidence retention excluded by the evidence-ledger investigation.
    - R4: deferred on 2026-09-13. Topology-led agent orientation may be useful
      only if a future evidence-backed need justifies a graph runtime; current
      index-first query packets remain the lightweight fit.
    - decision: no changes adopted. Any future adaptation requires a separate
      `skill-adoption-gate` review and authorized owner workflow.
  - local comparison owners:
    [Feature 11C](../knowledge-maintenance/features/11c-deterministic-review-artifact-report.md),
    [Feature 11D](../knowledge-maintenance/features/11d-lifecycle-metadata-and-human-gates.md),
    [Feature 13](../knowledge-maintenance/features/13-optional-evidence-ledger-investigation.md),
    and the Project Wiki typed-relation and query contracts.
  - provenance boundary: MIT permits reuse subject to its notice requirements,
    but no upstream material is being copied or adopted. Any later local change
    must remain independently authored and be assessed through the applicable
    adoption or delivery workflow.
  - exclusions: LLM extraction, document/OCR pipeline, generated graph runtime,
    embeddings, browser viewer, exports, bundled agent behavior, source code,
    tests, plugin metadata, installers, hooks, dependencies, credentials,
    network behavior, and generated assets.

- `claude-obsidian`
  - repo: `https://github.com/AgriciDaniel/claude-obsidian`
  - reviewed revision: `32ac5a02c4e082e4a5628ca810776375e134708e`
  - default branch at review: `main`
  - license: MIT (`LICENSE:1-13` in the reviewed revision)
  - reviewed surface: static review of the public license, top-level schema and
    documentation, ingestion/verifier agent guidance, and product-contract
    configuration. Upstream source code, executables, tests, plugin metadata,
    installers, hooks, generated assets, and commands were excluded.
  - graph method: static review. No graph tooling was used on upstream material.
  - artifacts:
    [Feature 15: Ingest Trust Boundary and Log Semantics](../knowledge-maintenance/features/15-ingest-trust-boundary-and-log-semantics.md)
  - outcome:
    - R1: approved on 2026-09-12 for a proposed independently authored
      clarification that supplied source material is evidence, not operational
      authority. It does not change source admission or helper behavior.
    - R2: approved on 2026-09-12 for a proposed independently authored seeded
      log-template clarification: one entry records one completed logical
      operation with principal pages and a grounded outcome. It does not change
      the helper's log format or create a log protocol.
    - R3: no change. The upstream inspect-then-apply transaction model is
      already covered by Project Wiki's external ingest plan, digest, and
      pre-state validation contract.
    - R4: no change. An owned `.raw/` capture area and active user-vault model
      conflict with Project Wiki's immutable external-source and repo-local
      generated-wiki boundaries.
    - R5: no change. Source/claim ledgers exceed the focused package scope;
      existing factual-source, confidence, contradiction, relation, and
      supersession conventions remain the appropriate lightweight model.
    - decision: R1 and R2 were delivered on 2026-09-12 through their
      independently authored three-file follow-up. No upstream material or
      runtime behavior was adopted.
  - provenance boundary: MIT permits reuse subject to its notice requirements,
    but no upstream material is being copied or adopted. Any later local change
    must remain independently authored and be assessed through the applicable
    adoption or delivery workflow.
  - exclusions: upstream instructions, source code, tests, plugin metadata,
    configuration schemas, executables, installers, hooks, dependencies,
    credentials, network behavior, active-vault resolution, raw-capture
    behavior, and generated assets.
