#!/usr/bin/env python3
"""Materialize a test-free, generated source projection for router packaging."""

from __future__ import annotations

import argparse
import pathlib
import shutil


RUNTIME_SKILLS = (
    "project-obsidian-wiki",
    "obsidian-wiki-init",
    "obsidian-wiki-lint",
    "obsidian-wiki-query",
    "obsidian-wiki-ingest",
    "obsidian-wiki-install",
)
MAIN_SUPPORT_DIRECTORIES = ("assets", "references", "scripts")


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(
        description="Create a test-free router plugin source projection."
    )
    result.add_argument(
        "--output",
        default=".router-plugin-source",
        help="new repo-local projection directory (default: .router-plugin-source)",
    )
    return result


def repo_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parents[1]


def contained(path: pathlib.Path, root: pathlib.Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def build(output: pathlib.Path) -> None:
    root = repo_root().resolve()
    destination = output.resolve()
    if not contained(destination, root):
        raise ValueError("--output must stay inside the repository")
    if destination.exists() or destination.is_symlink():
        raise ValueError("--output must not already exist")

    destination_skills = destination / "skills"
    for skill in RUNTIME_SKILLS:
        source = root / "skills" / skill
        target = destination_skills / skill
        if not (source / "SKILL.md").is_file():
            raise ValueError(f"canonical skill is missing SKILL.md: {skill}")
        target.mkdir(parents=True)
        shutil.copy2(source / "SKILL.md", target / "SKILL.md")
        if skill != "project-obsidian-wiki":
            continue
        for directory in MAIN_SUPPORT_DIRECTORIES:
            shutil.copytree(source / directory, target / directory)


def main() -> int:
    args = parser().parse_args()
    try:
        build(pathlib.Path(args.output))
    except (OSError, ValueError) as error:
        print(f"Router source build failed: {error}")
        return 2
    print(f"Router source created: {pathlib.Path(args.output)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
