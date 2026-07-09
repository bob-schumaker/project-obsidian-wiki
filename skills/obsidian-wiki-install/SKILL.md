---
name: obsidian-wiki-install
description: Install or update Project Obsidian Wiki skills from a packaged bootstrap skill.
---

# obsidian-wiki-install

Use this skill when the user asks to install, update, repair, preview, or uninstall Project Obsidian Wiki Codex skills from an installed package.

This skill is an installer/bootstrap surface only. It does not initialize a project repository, patch `AGENTS.md`, or mutate any repo-local `Wiki/` content.

## Protocol

When invoked:

1. Prefer this skill's local helper when it exists:

   ```bash
   python3 scripts/obsidian_wiki.py install
   ```

2. If this skill was installed as part of the full repo layout and has no local `scripts/` directory, use the sibling main skill helper instead:

   ```bash
   python3 ../project-obsidian-wiki/scripts/obsidian_wiki.py install
   ```

3. Pass through user-requested install flags such as `--dry-run`, `--target`, `--force`, or `--uninstall`.
4. Do not run `init`, `lint`, `query`, or `ingest` unless the user asks for those separate repo-local operations after installation.

The packaged bootstrap contains bundled runtime skills under `assets/packaged-skills/`. The install command copies those bundled skills into `${CODEX_HOME:-~/.codex}/skills` or an explicit `--target`.

Restart Codex after installing or updating skills so the skill inventory reloads.
