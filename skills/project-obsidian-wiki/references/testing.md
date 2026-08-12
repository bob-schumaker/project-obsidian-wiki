# Testing

## Commands

Run the repo-level router-retirement checks:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests
```

Run the full helper suite:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-obsidian-wiki/tests
```

Run focused helper suites:

```bash
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_init.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_lint.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_query.py
python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_ingest.py
```

## Coverage

The helper suites cover focused repo-local initialization, read-only lint,
index-first query packets, safe ingest analysis/apply/recovery, and raw-source
immutability. Router-retirement tests cover the absence of legacy distribution
commands and installer aliases, test-free router projection, and visible
optional workflow-asset discovery.

## No Dependency Rule

The helper script stays on the Python standard library. Update the import
whitelist test only when `obsidian_wiki.py` imports a new standard-library
module.
