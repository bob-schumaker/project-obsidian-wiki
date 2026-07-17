---
type: feature-overview
status: draft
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
```

## Deferred Follow-Ups

Claim-level evidence IDs, confidence vocabulary, relationship predicates,
context-size reporting, broader graph-health lint, domain profiles, calibration
persistence, and evidence-navigation evaluation require pilot evidence and
separate approved feature specs.

Also deferred: helper-generated semantic summaries, key claims, durable-concept
candidates, contradiction/review candidates, purpose-aware decision logic,
automatic review-queue merging, and broad legacy migration. The deterministic
helper may carry opaque, reviewed proposed content but does not vouch for its
semantic correctness.

## Council Questions

The following questions block technical planning. They require an explicit user
decision or a recorded, approved assumption:

1. Should `ingest --analyze` require an explicitly named persisted plan file,
   and should apply be `ingest --apply --plan FILE`?
2. What recovery record and recovery command should be used when replacement is
   interrupted after staging succeeds?
3. Should identical content at different safe locators produce separate
   provenance receipts or one shared receipt with multiple locators?
4. Should an opaque source-card payload be in the first apply slice, or should
   it follow after the transaction loop passes its pilot fixtures?
5. What small, non-sensitive pilot source set and operator scenarios establish
   that the transaction loop is useful?

## Council Opinions

These are recommendations, not approved requirements until the user accepts
them:

- Prefer a saved canonical JSON plan file. It makes human approval observable:
  the user reviews one exact artifact and apply either uses that artifact or
  refuses it.
- Bind the plan to a format version, admitted-content hash, safe locator,
  target-state hashes, declared write-set hashes, and expiry/drift rule.
- Stage every declared output before replacement. If multi-file replacement is
  interrupted, write a detectable durable recovery record, refuse ordinary
  ingest until recovery completes, and make recovery idempotent.
- Keep the first plan semantic-neutral: receipt/no-op status, bounded affected
  paths, blocking findings, and optional opaque proposed bytes. Do not promise
  helper-generated factual summaries or contradiction detection.
- Defer review-queue ownership merges and generalized migration until the core
  loop passes repeatable-analysis, secret-rejection, success, stale-state, and
  injected-failure fixtures.
