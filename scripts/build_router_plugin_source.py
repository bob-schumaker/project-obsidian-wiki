#!/usr/bin/env python3
"""Materialize a test-free, generated source projection for router packaging."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil


RUNTIME_SKILLS = (
    "project-wiki",
    "project-wiki-init",
    "project-wiki-lint",
    "project-wiki-query",
    "project-wiki-ingest",
)
MAIN_SUPPORT_DIRECTORIES = ("assets", "references", "scripts")
PROJECTION_RECEIPT = ".router-source-projection.json"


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


def projection_entries(destination: pathlib.Path) -> list[dict[str, str]]:
    """Describe every selected projected source file with its proof."""

    entries: list[dict[str, str]] = []
    for projected in sorted((destination / "skills").rglob("*")):
        if not projected.is_file():
            continue
        relative = projected.relative_to(destination)
        digest = hashlib.sha256(projected.read_bytes()).hexdigest()
        entries.append(
            {
                "canonical_path": relative.as_posix(),
                "projected_path": relative.as_posix(),
                "sha256": f"sha256:{digest}",
            }
        )
    if not entries:
        raise ValueError("router source projection contains no files")
    return sorted(entries, key=lambda entry: entry["canonical_path"])


def write_projection_receipt(root: pathlib.Path, destination: pathlib.Path) -> None:
    receipt = {
        "format": "router-source-projection-v1",
        "canonical_root": destination.relative_to(root).as_posix(),
        "projection_root": destination.relative_to(root).as_posix(),
        "entries": projection_entries(destination),
    }
    (destination / PROJECTION_RECEIPT).write_text(
        json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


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
        if skill != "project-wiki":
            continue
        for directory in MAIN_SUPPORT_DIRECTORIES:
            shutil.copytree(source / directory, target / directory)
    write_projection_receipt(root, destination)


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
