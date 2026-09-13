---
type: wiki-agent-notes
tags:
  - wiki/meta
date_updated: 2026-07-09
---

# Project Wiki Agent Notes

Read `Wiki/index.md` before answering from or changing generated wiki pages.

Raw sources outside `Wiki/` are immutable. Read them completely when ingesting, but do not modify them as part of wiki maintenance.

Codex owns generated files under `Wiki/`: source summaries, entity pages, concept pages, synthesis pages, `overview.md`, `index.md`, and `log.md`.

Every wiki mutation must update `Wiki/index.md` when page coverage changes and append a concise entry to `Wiki/log.md`.

Use the global Obsidian skills for live Obsidian source discovery and reads:

- `obsidian-vault` for vault discovery and shared CLI mechanics.
- `obsidian-note` for reads and searches.
- `obsidian-vault-health` for read-only structural health reports.

Write generated wiki updates only to this repository's `Wiki/` directory.

Do not add full source documents, raw captures, secrets, credentials, auth tokens, private customer data, full logs, database exports, generated dumps, or unvalidated raw material. Keep original source documents outside `Wiki/` and author concise factual summaries instead.
