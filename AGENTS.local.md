# AGENTS.local.md

<!-- BEGIN MANAGED KNOWLEDGE-GRAPH ROUTING -->
<!-- rumdl-disable MD041 -->
## Knowledge-Graph Routing

Use the narrowest concern owner; do not invoke every graph mechanically.

| Need | First Choice | Boundary |
|---|---|---|
| Locate or read current source; trace exact calls | CodeGraph | Requires `.codegraph/`; otherwise use normal source tools |
| Connect documentation, decisions, plans, and rationale | Graphify | Requires a curated `.graphifyignore` and knowledge-only graph |
| Discover execution processes or assess change impact | GitNexus | Requires `.gitnexus/`; not a Git-history database |
| Commits, PRs, blame, authorship, or ownership history | Git and SCM tooling | Do not route to the graph trio |

For mixed questions, sequence Graphify for documented intent, CodeGraph for the
exact implementation, GitNexus for change risk, and Git/SCM for provenance.
Graph results are context evidence; tests, linters, and runtime behavior remain
correctness authority.

Load the corresponding installed skill before graph work:

- `codegraph-source-navigation`
- `graphify-knowledge-extraction`
- `gitnexus-change-impact`
- `knowledge-graph-bootstrap` for setup, repair, or instruction maintenance

Do not initialize or refresh indexes during ordinary questions. Graphify corpus
changes require reviewed, project-specific `.graphifyignore` curation. Refresh
Graphify through the staged curation, validation, diagnostics, and snapshot
promotion procedure in `graphify-knowledge-extraction`; preserve the accepted
snapshot whenever any candidate gate fails.

## GitNexus Guardrails

When `.gitnexus/` is available and a task requires code-impact evidence:

- Read `gitnexus-change-impact` before using GitNexus.
- Before modifying a function, class, or method, run upstream impact analysis
  and report high or critical risk before editing.
- Before committing code changes, run `detect_changes()` to confirm the
  affected symbols and execution flows match the intended scope.
- Do not initialize or refresh the index during ordinary work; report a stale
  or unavailable index instead.
<!-- END MANAGED KNOWLEDGE-GRAPH ROUTING -->
