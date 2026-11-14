# AGENTS.local.md

<!-- BEGIN MANAGED KNOWLEDGE-GRAPH ROUTING -->
<!-- rumdl-disable MD041 -->
- Source/calls: CodeGraph when `.codegraph/` exists; otherwise normal source tools.
- Docs, decisions, plans: Graphify; require curated zero-code `.graphifyignore`.
- Process discovery or blast radius: GitNexus when `.gitnexus/` exists and status succeeds.
- Commits, PRs, blame, ownership: Git/SCM.
- Graph setup/repair: `knowledge-graph-bootstrap`.
- AGENTS blocks: `agents-local-guidance`.

Do not create or refresh indexes during ordinary requests. For Graphify changes,
require staged curation, validation, diagnostics, smoke query, and snapshot
promotion; keep the accepted snapshot unless every gate passes.
<!-- END MANAGED KNOWLEDGE-GRAPH ROUTING -->

<!-- BEGIN MANAGED PROJECT OBSIDIAN WIKI GUIDANCE -->
<!-- rumdl-disable MD041 -->
Before answering from or changing the repo-local generated wiki, read its `index.md` first and then only task-relevant linked pages.
Keep raw sources outside the repo-local generated wiki immutable.
Codex owns generated wiki pages under the repo-local generated wiki.
Update its `index.md` and `log.md` for every wiki mutation.
Keep source summaries factual and put interpretation in concepts or synthesis pages.
Use `type:`, `tags:`, and `date_updated:` frontmatter on generated pages.
Use the global Obsidian skills only for live source discovery and read-only source-vault checks.
<!-- END MANAGED PROJECT OBSIDIAN WIKI GUIDANCE -->

<!-- BEGIN MANAGED MEMORY-BANK ROUTING -->
<!-- rumdl-disable MD041 -->
For "initialize memory bank", "update memory bank", or "update memory-bank", use
`memory-bank-maintenance`.
Use `memory-bank/` as project-local memory.
Use `obsidian-memory` only for explicit Obsidian-vault memory.
Do not treat Obsidian memory as current project memory unless explicitly asked.
<!-- END MANAGED MEMORY-BANK ROUTING -->

## Repository Model-Dispatch Policy

When the multi-agent dispatch capability is available, use it by default for
work that has two or more independent, safe workstreams—such as repository
exploration, parallel review lenses, test/design analysis, or disjoint file
changes. Keep the main agent responsible for scope, integration, validation,
and the final result.

Use the smallest useful dispatch: prefer one to three focused agents, give
each a bounded output, and do not duplicate the main agent's immediate
critical-path work. Agents should use read-only access for review and
analysis; delegated edits must have disjoint write sets and be reviewed before
integration. Let the session's available thread limit and model policy decide
the actual fan-out and model assignments.

Do not dispatch for trivial one-step edits, tightly sequential work, sensitive
material, or tasks where delegation would broaden authority. A task may opt
out with `no dispatch` or `work locally`; if the capability is unavailable,
continue locally and disclose the reduced independence.

<!-- BEGIN MANAGED PLUGIN DISTRIBUTION GUIDANCE -->
<!-- rumdl-disable MD041 -->
Route plugin packaging, publishing, and runtime follow-ups to `plugin-distribution:plugin-distribution`, unless higher-priority instructions or explicit user direction say otherwise; do not apply this route to unrelated tasks.
<!-- END MANAGED PLUGIN DISTRIBUTION GUIDANCE -->
