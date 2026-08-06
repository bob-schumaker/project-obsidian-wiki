# Testing

## Plugin packager tests

`test_plugin_packager.py` covers read-only planning, deterministic plugin
generation, complete runtime-skill copying, receipt creation, rebuilds after a
canonical source change, foreign marketplace refusal, and generated-helper
refusal of source-management commands.

## Commands

Run the full package suite:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
```

Run targeted suites:

```bash
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_init.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_lint.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_query.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_ingest.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_install.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_package.py
```

## Coverage

Init tests cover:

- focused `<git-root>/<project-name>-llm-wki/` scaffold creation
- idempotent reruns
- refusal outside a Git repository
- dry-run reporting without writes
- repo-local scaffold creation without instruction-file writes
- guidance-manager handoff documented in the package skill and command surface

Lint tests cover:

- broken wikilinks
- missing index entries
- secret-looking content
- stale page frontmatter
- conservative repo-path drift
- JSON output and fixed finding fields
- read-only behavior

Query tests cover:

- index-first support packets
- candidate page extraction from `<git-root>/<project-name>-llm-wki/index.md`
- bounded `<git-root>/<project-name>-llm-wki/log.md` query entries
- not-covered logging
- rejection of unsafe persisted content

Ingest tests cover:

- text, file, and URL-provenance curated inputs
- video URL preprocessing requirements
- existing-page updates before new-page creation
- explicit reason for new pages
- frontmatter for new pages
- log append behavior
- rejection of secrets, full transcripts/logs, active task state, private data, oversized sources, and parent-directory page targets
- explicit rejection of `--preserve-raw`

Install/package tests cover:

- copied skill directory ownership markers
- dry-run, install, update, force, and uninstall behavior
- packaged bootstrap build output
- `package.sh` wrapper output and dry-run install behavior
- install from a packaged `obsidian-wiki-install` skill without a repo clone
- package metadata and command-surface docs
- Python standard-library-only helper imports
- integrity-manifest and external-ledger creation/rotation
- digest-confirmed runtime-skill archival and restoration, including bootstrap preservation

## No Dependency Rule

The helper script stays on the Python standard library. Update the import whitelist test only when `obsidian_wiki.py` imports a new standard-library module.
