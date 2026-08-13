# Product Context

## Who It Serves

Codex users and maintainers who want durable, Obsidian-oriented project knowledge without relying on an active or default Obsidian vault.

## Value

The package gives agents a deterministic scaffold and command surface for turning curated source material into traceable, interlinked project knowledge while preserving source provenance and repository boundaries.

## Operating Model

- `init` creates or repairs the focused wiki scaffold.
- `lint` checks structural and safety issues without changing content.
- `query` prepares index-first support packets; optional `--evidence` emits
  byte-identity descriptors for explicitly declared consulted pages, while the
  agent provides the semantic answer.
- `ingest` records curated, de-secreted knowledge in existing or explicitly justified new pages.
- The router-plugin source projection prepares a package artifact; the
  packaged plugin manager owns its lifecycle and neither path mutates a target
  repository.
