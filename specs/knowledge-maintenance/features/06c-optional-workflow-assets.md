---
type: implementation-spec
status: complete
priority: could
created: 2026-08-11
depends_on:
  - specs/knowledge-maintenance/features/06a-quality-metadata-and-interpretive-pages.md
  - specs/knowledge-maintenance/features/06-wiki-quality-workflows.md
---

# Feature 06c: Optional Workflow Assets

## Objective

Offer reusable, inert assets and agent guidance that make quality workflows
easier to adopt without expanding helper authority or making Obsidian plugins
and external tools mandatory.

## Requirements

- [SHOULD] WA-001: Provide an optional Obsidian Bases dashboard asset for
  recent, stale, low-confidence, and not-human-reviewed pages. It must be safe
  to ignore when the user's Obsidian version does not support Bases.
- [MUST] WA-002: Keep the dashboard optional: no helper command requires it,
  installs a plugin, or assumes Obsidian availability.
- [MUST] WA-003: Add manual conversation-filing guidance that requires durable,
  user-authorized scope; concise generated content; existing-page links; and
  bounded `index.md`/`log.md` updates. It must prohibit filing full
  conversations or active task state.
- [SHOULD] WA-004: Provide an optional repo-local research-policy template for
  source preferences, evidence standards, and bounded stop conditions. It is
  guidance only and does not authorize browsing or create an autonomous command.

## Acceptance Criteria

1. A scaffold can omit every optional asset with no helper behavior change.
2. The dashboard is a static template with no plugin installation, runtime
   dependency, or generated-wiki mutation side effect.
3. The filing protocol demonstrates a concise output page and rejects storing a
   full transcript in a testable example.
4. The policy template contains no command that fetches sources, writes raw
   material, commits, pushes, schedules work, or starts a background process.

## Resolved Decisions

- The dashboard, research policy, and query-evidence record are documented as
  manual optional assets. `init` copies none of them, and no init option was
  added.
- User-authorized conversation filing produces a factual source summary, a
  reusable concept, or a cross-source synthesis; it never stores a transcript
  or active task state.
