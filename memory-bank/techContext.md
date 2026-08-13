# Technical Context

## Implementation

- Python helper: `skills/project-obsidian-wiki/scripts/obsidian_wiki.py`.
- Skill instructions and aliases: `skills/`.
- Wiki templates: `skills/project-obsidian-wiki/assets/templates/obsidian-wiki/`.
- Behavioral references: `skills/project-obsidian-wiki/references/`.
- Tests: `skills/project-obsidian-wiki/tests/`.

## Constraints

- Python standard library only.
- Package build output under `dist/` is generated, not source of truth.
- Preserve focused wiki structure and repo-local behavior.
- `.graphifyignore` defines the reviewed, knowledge-only Graphify corpus.
- Graphify, CodeGraph, and GitNexus are optional local indexes; their output is
  supporting evidence, not correctness authority.
- Query evidence descriptors hash raw UTF-8 file bytes and use a narrow,
  non-YAML `date_updated` frontmatter extraction rule; the helper stays
  standard-library only.

## Validation

Run the full suite after behavior changes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
```

Useful targeted checks:

```bash
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-obsidian-wiki/scripts/obsidian_wiki.py init --dry-run
```
