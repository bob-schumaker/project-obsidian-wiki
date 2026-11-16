# Technical Context

## Implementation

- Python helper: `skills/project-wiki/scripts/obsidian_wiki.py`.
- Skill instructions and aliases: `skills/`.
- Wiki templates: `skills/project-wiki/assets/templates/obsidian-wiki/`.
- Behavioral references: `skills/project-wiki/references/`.
- Tests: `skills/project-wiki/tests/`.
- Canonical routed-plugin metadata lives in `plugin/plugin-source.json`;
  `.router-plugin-source/` and `.router-plugin/` are generated local packaging
  artifacts. The packaged plugin manager owns install, update, and removal
  outside this repository.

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
- Init renders the current date into existing scaffold-template
  `date_updated` frontmatter fields; optional package assets are not part of
  the generated scaffold.

## Validation

Run the full suite after behavior changes:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests
```

Useful targeted checks:

```bash
python3 skills/project-wiki/scripts/obsidian_wiki.py --help
python3 skills/project-wiki/scripts/obsidian_wiki.py init --dry-run
```
