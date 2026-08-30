---
type: feature-overview
status: complete
version: 0.1.0
created: 2026-07-16
---

# Knowledge-Maintenance Overview

## Objective

Improve human control and source traceability by adding a safe,
plan-before-apply ingest workflow to the repo-local generated wiki.

## Shared Constraints

- The helper remains Python standard-library only.
- Raw sources remain immutable outside `<project-name>-llm-wki/`.
- Generated wiki mutations preserve the focused structure and keep `index.md`
  and `log.md` consistent.
- Lint and analysis are read-only. Installation remains separate from target
  repository mutation.
- Existing command flags, exit codes, JSON keys, templates, and legacy vaults
  remain compatible unless an additive, documented migration changes them.
- The existing 15-page ingest cap remains authoritative.
- A reviewed plan is the sole authorization artifact: apply writes its declared
  bytes and never regenerates content from the source.

## Explicit Non-Goals

- RAG, embeddings, vector databases, rerankers, or retrieval-stack work.
- Publishing, public sharing, static-site generation, or UI work.
- Autonomous crawling, gap-filling research, scheduled jobs, or unattended
  actions.
- An owned `raw/` directory inside the generated wiki.
- Active/default Obsidian-vault targeting or a vault-path override.
- Automatic semantic contradiction resolution or an LLM-backed evaluator in the
  deterministic helper.

## Feature Dependencies

```text
01 Foundation Contracts
          │
          ├── 02 Source Admission and Receipts
          │             │
          └── 03 Read-Only Ingest Analysis
                        │
                        └── 04 Approved Apply
                                      │
                                      └── 05 MVP Lint and Pilot
                                                    │
                                                    └── 06 Wiki Quality Workflows
                                                                  │
                                                                  ├── 07 Typed Relations
                                                                  │             │
                                                                  │             └── 08 Evidence-Backed Query Packets
                                                                  │                           │
                                                                  │                           └── 09 LLM Wikid-Compatible Guidance
                                                                  │
                                                                  └── 10 Agentmemory-Compatible Quality Enhancements (approved;
                                                                      implementation evidence present, promotion pending;
                                                                      depends on 06, 07, and 08)
```

## Deferred Follow-Ups

Claim-level evidence IDs, context-size reporting, domain profiles, calibration
persistence, and freshness evaluation require pilot evidence and separate
approved feature specs. Feature 08 implements minimal page-identity evidence
packets and an offline query evaluation corpus; it does not evaluate claim
truth or source quality.

Feature 10 is approved for bounded implementation and its helper/test changes
are present, but its pilot and promotion evidence are still pending. It adds
only canonical stale-date handling, compact query regressions, opt-in quality
v2 provenance checks, and a read-only review plan. It does not approve live
freshness evaluation, semantic scoring, automatic review-queue merging, or any
runtime memory system.

Also deferred: helper-generated semantic summaries, key claims, durable-concept
candidates, contradiction/review candidates, purpose-aware decision logic,
automatic review-queue merging, and broad legacy migration. The deterministic
helper may carry opaque, reviewed proposed content but does not vouch for its
semantic correctness.

Feature 09 adds optional, documentation-only `tldr` and `source_kind`
authoring conventions. Helper parsing, validation, query/lint behavior,
automatic TLDR index synchronization, and a repeated-unlinked-term advisory
remain deferred to separate approved specifications.

## Council Questions

The council questions are resolved for this MVP:

1. Analysis requires `ingest --analyze --plan FILE`; apply requires
   `ingest --apply --plan FILE`.
2. The plan contains canonical, exact declared output bytes and bounded target
   pre-states. Hashes and schema/version determine validity; it has no separate
   time expiry. Apply validates the plan and target pre-states only; source
   changes after analysis do not invalidate the approved exact-output plan.
3. Same content at different safe locators receives distinct provenance
   receipts that share its normalized content hash.
4. `purpose.md` is an inert, index-linked `init` artifact. Source-card prose
   and opaque payloads are deferred; a provenance-only card is permitted only
   when it is an existing deterministic artifact.
5. Recovery uses a repo-local transaction journal and the initial
   `ingest --recover --rollback` command. It restores the recorded pre-state,
   is idempotent, and is the only recovery behavior in the MVP.
6. The pilot uses a small non-sensitive Markdown source, an unchanged repeat,
   target-drift rejection, a secret-bearing rejection fixture, and injected
   failures at every replacement boundary. Its results are recorded with the
   package test evidence.

## Council Findings Adopted

- Prefer a saved canonical JSON plan file. It makes human approval observable:
  the user reviews one exact artifact and apply either uses that artifact or
  refuses it.
- Bind the plan to a format version, admitted-content hash, safe locator,
  bounded target pre-states, and exact declared write-set bytes/digests. These
  hashes, rather than elapsed time, define drift.
- Stage every declared output before replacement. If multi-file replacement is
  interrupted, write a detectable durable recovery record, refuse ordinary
  ingest until recovery completes, and make recovery idempotent.
- Keep the first plan semantic-neutral: receipt/no-op status, bounded affected
  paths, blocking findings, and exact proposed bytes. Do not promise
  helper-generated factual summaries, opaque source-card prose, or
  contradiction detection.
- Defer review-queue ownership merges and generalized migration until the core
  loop passes repeatable-analysis, secret-rejection, success, stale-state, and
  injected-failure fixtures.

## Transaction Model

The helper follows this bounded state machine:

```text
clean → staged → replacing → clean
                       └──→ recovery-required → recovered-clean
```

The transaction journal and staged backups live under
`<project-name>-llm-wki/synthesis/.ingest-transaction/`, are never indexed as
wiki pages, and are created before the first replacement. While a journal is
present, `ingest --analyze` and `ingest --apply` refuse to run; lint reports a
stable blocking finding. Recovery rolls back every declared target to its exact
pre-state (including deletion when the pre-state was absent) and removes the
journal only after validating the resulting clean state.
