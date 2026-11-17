# Progress

## Working

- Project Wiki is a reusable skill package with a standard-library helper,
  focused generated-wiki templates, references, and tests.
- Wiki commands operate within the current Git repository's generated wiki;
  raw sources remain immutable outside it.
- Feature 16 authoring guidance documents optional aliases, context-checked
  candidate links, and Mermaid diagrams. Aliases are not helper-validated,
  candidate matches are not evidence, and diagrams do not replace ordinary
  wikilinks.
- Feature 14 provides a factual paper-summary profile, optional complete and
  partial source starters, and a source-coverage convention. Init stamps
  existing scaffold `date_updated` frontmatter with the creation date so a
  fresh wiki does not begin with stale-page warnings.
- Canonical `plugin/plugin-source.json` selects a routed skill-only plugin
  named `project-wiki`, version 0.2.3; the generated routed package was
  published to the configured local marketplace and is installed and enabled
  in Codex. The prior `project-obsidian-wiki` v0.2.2
  plugin was removed from the marketplace and Codex cache, and its entries were
  removed from marketplace manifest backups.

## In Flight

- No runtime or documentation implementation work is in flight.
- Plugin packaging, marketplace publication, and Codex installation are
  complete for `project-wiki` 0.2.3. The older `project-obsidian-wiki`
  deployment is removed from the marketplace and Codex cache; its entries were
  pruned from marketplace manifest backups. The removal receipt remains for
  audit.

## Completed

- Features 01–10 and Features 11A–11E have completion records in the
  knowledge-maintenance specification index.
- Feature 12's project-wiki skill namespace and Feature 15's ingest trust and
  log guidance are recorded complete.
- Feature 14's paper-summary guidance and optional templates are complete. The
  init freshness fix is covered by a regression test; all 207 package tests
  passed after the change.
- Feature 16's two-file documentation delivery is complete; its spec and index
  record that no helper, generated output, or runtime behavior changed.

## Remaining

- Feature 13's read-only investigation is complete; its source-note citation
  and entity-card follow-up is proposed as Feature 17.
- Feature 11G remains deferred, while Feature 11F was rejected.
- RAG, publishing, and UI work remain out of scope absent a separately approved
  specification.

## Risks or Follow-ups

- Preserve the approval boundary for proposed and deferred features.
- Keep memory-bank updates concise and based on repository evidence; use a
  task-control artifact for restart state or execution plans.
