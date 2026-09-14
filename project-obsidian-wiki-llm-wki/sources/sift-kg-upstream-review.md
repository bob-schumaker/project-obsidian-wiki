---
type: source
tags:
  - source
  - upstream-review
  - sift-kg
date_updated: 2026-09-13
source_kind: notes
tldr: "Bounded static review of sift-kg recorded a no-change decision, with topology-led orientation deferred."
---

# sift-kg Upstream Review

## Provenance

- Public repository: `https://github.com/juanceresa/sift-kg`
- Reviewed revision: `d786991c024f5401f113fc0cb70aee96dd1bd3bf` on `main`
- License evidence: MIT (`LICENSE:1-12` at the reviewed revision).
- Detailed audit record: `specs/references/reviewed-git-repositories.md`.

## Review scope

The review was static only. It covered the README, license, bundled agent
guidance, pipeline, relation-review models and UI, academic domain schema, and
knowledge-graph relation/provenance representation. No upstream code, skill
command, dependency, installer, or generated artifact was executed.

## Recorded outcome

The accepted disposition was no change. Existing deterministic review artifacts
and human lifecycle gates cover the compatible review idea; typed ontology,
confidence aggregation, source-passage retention, and graph runtime behavior
remain outside the current Project Wiki boundary. Topology-led agent orientation
is deferred pending evidence that a graph runtime would be useful.

## Exclusions

LLM extraction, document and OCR processing, graph runtime, embeddings,
browser viewer, exports, bundled agent behavior, tests, plugin metadata,
installers, hooks, dependencies, credentials, network behavior, and generated
assets were excluded from adoption.
