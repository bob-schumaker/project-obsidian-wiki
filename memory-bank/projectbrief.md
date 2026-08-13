# Project Brief

## Purpose

Project Obsidian Wiki is a reusable Codex skill package that creates and maintains an LLM-generated, repo-local `<project-name>-llm-wki/` knowledge layer for a Git repository.

## Scope

- Main skill: `skills/project-obsidian-wiki/`.
- Alias skills for init, lint, query, ingest, and install.
- Standard-library Python helper, templates, references, and unit tests.
- Router-plugin source projection; the packaged plugin manager owns install,
  update, and removal outside this repository.
- No RAG/retrieval stack, publishing surface, or UI work.

## Success Criteria

- Wiki operations stay confined to the current repository's Git root.
- Generated pages remain structured, linked, and index/log-maintained.
- Raw sources remain immutable outside the generated wiki layer.
- Installation remains separate from target-repository mutation.
