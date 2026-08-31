"""Contract tests for the Feature 11C review-artifact command.

These tests are intentionally RED until F11C-T002 supplies the command.  The
fixture and assertions define the external report boundary without allowing a
review run to mutate authored wiki files.
"""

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


class ObsidianWikiReviewArtifactTests(unittest.TestCase):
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

    def file_snapshot(self, root: Path):
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in root.rglob("*")
            if path.is_file() and not path.is_symlink()
        }

    def seed_pages(self, repo: Path):
        wiki = self.wiki_root(repo)
        (repo / "reports").mkdir()
        concept = wiki / "concepts" / "access.md"
        synthesis = wiki / "synthesis" / "access-summary.md"
        concept.write_text(
            "---\n"
            "type: concept\n"
            "quality_contract: v1\n"
            "confidence: low\n"
            "human_reviewed: false\n"
            "---\n\n"
            "# Access\n\n"
            "## Counter-arguments\n\nNone recorded.\n\n"
            "## Data gaps\n\nNone recorded.\n",
            encoding="utf-8",
        )
        synthesis.write_text(
            "---\n"
            "type: synthesis\n"
            "quality_contract: v1\n"
            "confidence: medium\n"
            "human_reviewed: false\n"
            "---\n\n"
            "# Access summary\n\n"
            "## Counter-arguments\n\nNone recorded.\n\n"
            "## Data gaps\n\nNone recorded.\n",
            encoding="utf-8",
        )
        index = wiki / "index.md"
        index.write_text(
            index.read_text(encoding="utf-8")
            + "\n- [[concepts/access]]\n- [[synthesis/access-summary]]\n",
            encoding="utf-8",
        )
        return concept, synthesis

    def test_concept_and_synthesis_reports_have_the_fixed_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            self.seed_pages(repo)

            first = self.run_helper(
                repo,
                "review-artifact",
                "concepts/access.md",
                "--report",
                "reports/access-one.json",
                "--as-of",
                "2026-08-30",
            )
            second = self.run_helper(
                repo,
                "review-artifact",
                "synthesis/access-summary.md",
                "--report",
                "reports/access-two.json",
                "--as-of",
                "2026-08-30",
            )

            self.assertEqual(0, first.returncode, first.stdout + first.stderr)
            self.assertEqual(0, second.returncode, second.stdout + second.stderr)
            concept_report = json.loads(
                (repo / "reports/access-one.json").read_text(encoding="utf-8")
            )
            synthesis_report = json.loads(
                (repo / "reports/access-two.json").read_text(encoding="utf-8")
            )
            self.assertEqual(1, concept_report["format_version"])
            self.assertEqual("review_artifact", concept_report["artifact_kind"])
            self.assertEqual("feature10_review_plan_v1", concept_report["profile"])
            self.assertEqual("2026-08-30", concept_report["as_of"])
            self.assertEqual("concept", concept_report["subject"]["kind"])
            self.assertEqual("synthesis", synthesis_report["subject"]["kind"])
            self.assertEqual([], concept_report["findings"])
            self.assertEqual(1, len(concept_report["review_plan"]["items"]))
            self.assertEqual(
                "low_confidence",
                concept_report["review_plan"]["items"][0]["components"][0]["code"],
            )
            self.assertEqual(0, concept_report["summary"]["findings"])
            self.assertEqual(1, concept_report["summary"]["review_plan_items"])

    def test_repeated_fixed_date_reports_are_byte_identical_and_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            self.seed_pages(repo)
            before = self.file_snapshot(self.wiki_root(repo))

            for report_name in ("reports/first.json", "reports/second.json"):
                result = self.run_helper(
                    repo,
                    "review-artifact",
                    "concepts/access.md",
                    "--report",
                    report_name,
                    "--as-of",
                    "2026-08-30",
                )
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)

            self.assertEqual(
                (repo / "reports/first.json").read_bytes(),
                (repo / "reports/second.json").read_bytes(),
            )
            self.assertEqual(before, self.file_snapshot(self.wiki_root(repo)))
            self.assertNotIn("source excerpt", (repo / "reports/first.json").read_text())

    def test_invalid_subject_and_report_paths_write_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            concept, _synthesis = self.seed_pages(repo)
            source = self.wiki_root(repo) / "sources" / "source.md"
            source.write_text("# Source\n", encoding="utf-8")

            invalid_subject = self.run_helper(
                repo,
                "review-artifact",
                "sources/source.md",
                "--report",
                "reports/source.json",
                "--as-of",
                "2026-08-30",
            )
            self.assertEqual(1, invalid_subject.returncode)
            self.assertFalse((repo / "reports/source.json").exists())

            existing_report = repo / "reports/existing.json"
            existing_report.write_text("sentinel\n", encoding="utf-8")
            invalid_report = self.run_helper(
                repo,
                "review-artifact",
                "concepts/access.md",
                "--report",
                "reports/existing.json",
                "--as-of",
                "2026-08-30",
            )
            self.assertEqual(1, invalid_report.returncode)
            self.assertEqual("sentinel\n", existing_report.read_text())
            self.assertTrue(concept.exists())

    def test_help_exposes_the_review_artifact_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_helper(Path(tmp), "--help")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("review-artifact", result.stdout)


if __name__ == "__main__":
    unittest.main()
