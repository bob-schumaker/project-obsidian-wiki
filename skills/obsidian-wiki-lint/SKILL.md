---
name: obsidian-wiki-lint
description: Lint a repo-local <project-name>-llm-wki/ for structure, concept-induction gaps, safety, freshness, and repo/wiki drift.
---

# obsidian-wiki-lint

Thin alias for the `obsidian-wiki-lint` mode in `project-obsidian-wiki`.

When invoked:

1. Read the `project-obsidian-wiki` skill in the same skill root.
2. Follow its lint mode and safety boundaries.
3. Resolve the sibling main skill directory, then run its `scripts/obsidian_wiki.py lint --quiet` from the current repository. The helper resolves the Git root and checks `<git-root>/<project-name>-llm-wki`; warnings and errors still remain visible. Use `--review-plan` only when a read-only prioritized queue is requested; pair it with `--json` for structured output.
5. Report errors before warnings, and keep lint read-only.

Use JSON output only when the user asks for parseable output or automation.
