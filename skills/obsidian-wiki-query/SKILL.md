---
name: obsidian-wiki-query
description: Answer from a repo-local Wiki/ using index-first lookup and [[wikilink]] citations.
---

# obsidian-wiki-query

Thin alias for the `obsidian-wiki-query` mode in `project-obsidian-wiki`.

When invoked:

1. Read the `project-obsidian-wiki` skill in the same skill root.
2. Read `<git-root>/Wiki/index.md` first in the current repository.
4. Inspect relevant linked wiki pages before answering.
5. Cite direct claims with repo-local `[[wikilink]]` citations.
6. Put synthesis under an `Inference` section.
7. If the wiki does not cover the topic, say so, list pages consulted, and suggest what source to ingest next.

Append only concise query learnings to `Wiki/log.md`; never store full chat transcripts.
