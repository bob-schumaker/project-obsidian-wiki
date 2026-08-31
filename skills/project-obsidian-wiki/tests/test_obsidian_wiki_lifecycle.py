from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"


class ObsidianWikiLifecycleTests(unittest.TestCase):
    def wiki_root(self, repo: Path) -> Path:
        slug = re.sub(r"[^a-z0-9]+", "-", repo.name.lower()).strip("-")
        return repo / f"{slug or 'project'}-llm-wki"

    def run_helper(self, cwd: Path, *args: str):
        return subprocess.run(
            [sys.executable, str(HELPER), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )

    def init_wiki(self, repo: Path):
        git = subprocess.run(
            ["git", "init"], cwd=repo, capture_output=True, text=True, check=False
        )
        self.assertEqual(0, git.returncode, git.stdout + git.stderr)
        result = self.run_helper(repo, "init")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def snapshot(self, root: Path):
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*")
            if path.is_file() and not path.is_symlink()
        }

    def page(self, repo: Path, area: str, name: str, lifecycle: str | None):
        path = self.wiki_root(repo) / area / name
        metadata = "" if lifecycle is None else f"lifecycle: {lifecycle}\n"
        path.write_text(
            f"---\ntype: {area[:-1]}\n{metadata}---\n\n# {name}\n",
            encoding="utf-8",
        )
        return path

    def test_allowed_states_are_accepted_on_concepts_and_synthesis(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            for index, state in enumerate(("draft", "review-needed", "accepted", "superseded")):
                self.page(repo, "concepts", f"concept-{index}.md", state)
                self.page(repo, "synthesis", f"summary-{index}.md", state)

            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            lifecycle_findings = [
                finding
                for finding in payload["findings"]
                if finding["code"].startswith("lifecycle_")
            ]
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual([], lifecycle_findings)

    def test_malformed_interpretive_lifecycle_is_a_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            for index, value in enumerate(("unknown", "[draft]", "")):
                path = self.wiki_root(repo) / "concepts" / f"bad-{index}.md"
                path.write_text(
                    f"---\ntype: concept\nlifecycle: {value}\n---\n\n# Bad\n",
                    encoding="utf-8",
                )
            duplicate = self.wiki_root(repo) / "synthesis" / "duplicate.md"
            duplicate.write_text(
                "---\ntype: synthesis\nlifecycle: draft\nlifecycle: accepted\n---\n\n# Duplicate\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            findings = [
                finding
                for finding in payload["findings"]
                if finding["code"] == "invalid_lifecycle_metadata"
            ]
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(4, len(findings))
            for finding in findings:
                self.assertEqual("warning", finding["severity"])
                self.assertIn("manually", finding["remediation"])

    def test_out_of_scope_lifecycle_is_a_warning_and_lint_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = self.page(repo, "sources", "source.md", "draft")
            entity = self.page(repo, "entities", "entity.md", "accepted")
            before = self.snapshot(self.wiki_root(repo))

            result = self.run_helper(repo, "lint", "--review-plan", "--json")
            payload = json.loads(result.stdout)
            findings = [
                finding
                for finding in payload["findings"]
                if finding["code"] == "lifecycle_out_of_scope"
            ]
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(
                {source.relative_to(repo).as_posix(), entity.relative_to(repo).as_posix()},
                {finding["path"] for finding in findings},
            )
            self.assertEqual(before, self.snapshot(self.wiki_root(repo)))

    def test_legacy_pages_without_lifecycle_have_no_lifecycle_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            self.page(repo, "concepts", "legacy.md", None)
            before = self.snapshot(self.wiki_root(repo))

            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertFalse(
                any(finding["code"].startswith("lifecycle_") for finding in payload["findings"])
            )
            self.assertEqual(before, self.snapshot(self.wiki_root(repo)))


if __name__ == "__main__":
    unittest.main()
