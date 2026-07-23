---
name: obsidian-wiki-init
description: Initialize a Codex-managed repo-local <project-name>-llm-wki/ layer.
---

# obsidian-wiki-init

Thin alias for the `obsidian-wiki-init` mode in `project-obsidian-wiki`.

When invoked:

1. Read the `project-obsidian-wiki` skill in the same skill root.
2. Follow repo-boundary and safety rules.
3. Resolve the sibling main skill directory, then run its `scripts/obsidian_wiki.py init --quiet` by default so the alias initializes or updates the current Git repository immediately without consuming context on routine progress output.
4. Run `obsidian-wiki init --dry-run --quiet` only when the user asks to preview, dry run, or avoid writes.

Do not initialize `<git-root>/<project-name>-llm-wki/` in the active/default Obsidian vault. Project Obsidian Wiki writes only to the current repository's Git root.
