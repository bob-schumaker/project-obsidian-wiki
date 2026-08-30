from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"


class ObsidianWikiExtractionTests(unittest.TestCase):
    def init_repo(self, repo: Path):
        result = subprocess.run(
            ["git", "init"], cwd=repo, capture_output=True, text=True, check=False
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def run_helper(self, cwd: Path, *args: str):
        return subprocess.run(
            [sys.executable, str(HELPER), *args], cwd=cwd,
            capture_output=True, text=True, check=False,
        )

    def test_extracts_explicit_markers_with_locations_and_canonical_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            source = repo / "decision.md"
            source.write_text(
                "---\nterm: access token\nstatus: proposed\n---\n"
                "# Decision\nUse short-lived tokens.\n\n"
                "Rationale: Reduce exposure.\n\n"
                "```\nDecision: ignored\n```\n",
                encoding="utf-8",
            )
            first = self.run_helper(repo, "source-extract", "decision.md", "--plan", "one.json")
            second = self.run_helper(repo, "source-extract", "decision.md", "--plan", "two.json")

            self.assertEqual(0, first.returncode, first.stdout + first.stderr)
            self.assertEqual(0, second.returncode, second.stdout + second.stderr)
            self.assertEqual((repo / "one.json").read_bytes(), (repo / "two.json").read_bytes())
            report = json.loads((repo / "one.json").read_text(encoding="utf-8"))
            self.assertEqual("source_extraction", report["plan_kind"])
            self.assertEqual(3, report["summary"]["items"])
            self.assertEqual("frontmatter:term", report["items"][0]["signal"])
            self.assertEqual("decision", report["items"][1]["kind"])
            self.assertEqual("decision.md", report["items"][0]["location"]["path"])
            self.assertNotIn("ignored", (repo / "one.json").read_text(encoding="utf-8"))

    def test_extracts_aliases_and_does_not_deduplicate_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "notes.md").write_text(
                "## Alternatives\nA\n\nAlternative: B\n\nConstraint: C\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "source-extract", "notes.md", "--plan", "report.json")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            items = json.loads((repo / "report.json").read_text())["items"]
            self.assertEqual(["alternative", "alternative", "constraint"], [i["kind"] for i in items])
            self.assertEqual(3, len({(i["location"]["start_line"], i["signal"]) for i in items}))

    def test_all_labels_normalize_and_fenced_or_indented_labels_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            labels = [
                "Decision", "Alternative", "Rationale", "Constraint", "Terminology",
                "Named   Entity", "Uncertainties", "Confidence", "Competing Claims",
                "Affected Concepts", "Affected Entities", "Affected Systems", "Flow Steps",
                "Failure Points",
            ]
            body = "\n".join(f"{label}: value-{index}" for index, label in enumerate(labels))
            (repo / "labels.md").write_text(
                body + "\n\n```python\nDecision: hidden\n~~~\nRationale: hidden\n```\n    Constraint: hidden\n- Entity: hidden\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "source-extract", "labels.md", "--plan", "report.json")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            items = json.loads((repo / "report.json").read_text())["items"]
            self.assertEqual(14, len(items))
            self.assertEqual("label:named entity", items[5]["signal"])
            self.assertNotIn("hidden", (repo / "report.json").read_text())

    def test_mismatched_and_shorter_fences_do_not_close_a_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "fences.md").write_text(
                "# Decision\nvisible\n````\nDecision: hidden\n~~~\nDecision: hidden\n````\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "source-extract", "fences.md", "--plan", "report.json")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            items = json.loads((repo / "report.json").read_text())["items"]
            self.assertEqual(1, len(items))
            self.assertEqual("visible", items[0]["text"])

    def test_item_limit_is_partial_and_source_read_is_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "many.md").write_text(
                "\n".join(f"Decision: value-{index}" for index in range(201)),
                encoding="utf-8",
            )
            result = self.run_helper(repo, "source-extract", "many.md", "--plan", "report.json")
            self.assertEqual(2, result.returncode)
            report = json.loads((repo / "report.json").read_text())
            self.assertEqual(200, len(report["items"]))
            self.assertEqual("item_limit", report["findings"][0]["code"])

    def test_unclosed_frontmatter_is_a_warning_and_does_not_emit_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "broken.md").write_text("---\ndecision: do not emit\n", encoding="utf-8")
            result = self.run_helper(repo, "source-extract", "broken.md", "--plan", "report.json")
            self.assertEqual(2, result.returncode)
            report = json.loads((repo / "report.json").read_text())
            self.assertEqual([], report["items"])
            self.assertEqual("frontmatter_unclosed", report["findings"][0]["code"])
            self.assertNotIn("do not emit", (repo / "report.json").read_text())

    def test_invalid_sources_and_existing_reports_never_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            outside = root / "outside.md"
            self.init_repo(repo)
            outside.write_text("Decision: outside\n", encoding="utf-8")
            existing = repo / "existing.json"
            existing.write_bytes(b"keep\n")
            for source, plan, code in [
                ("missing.md", "missing.json", "source_invalid"),
                ("outside.md", "outside-report.json", "source_invalid"),
                ("notes.txt", "unsupported-report.json", "unsupported_file"),
                ("missing.md", "existing.json", "source_invalid"),
            ]:
                if source == "notes.txt":
                    (repo / source).write_text("Decision: no\n", encoding="utf-8")
                result = self.run_helper(repo, "source-extract", source, "--plan", plan)
                self.assertEqual(1, result.returncode)
                self.assertIn(code, result.stdout)
            self.assertEqual(b"keep\n", existing.read_bytes())
            self.assertFalse((repo / "outside-report.json").exists())

    def test_binary_utf8_size_and_secret_sources_are_rejected_without_disclosure(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            cases = {
                "binary.md": b"Decision: hidden\0value",
                "bad.md": b"Decision: hidden\xffvalue",
                "large.md": b"x" * 262145,
                "secret.md": b"api_key=real-not-printable-secret\n",
            }
            for name, data in cases.items():
                (repo / name).write_bytes(data)
                result = self.run_helper(repo, "source-extract", name, "--plan", f"{name}.json")
                self.assertEqual(1, result.returncode)
                self.assertNotIn("hidden", result.stdout + result.stderr)
                self.assertNotIn("real-not-printable-secret", result.stdout + result.stderr)
                self.assertFalse((repo / f"{name}.json").exists())

    def test_initialized_wiki_is_unchanged_and_plan_is_not_replaceable(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            self.assertEqual(0, self.run_helper(repo, "init", "--quiet").returncode)
            wiki = next(repo.glob("*-llm-wki"))
            before = {p.relative_to(wiki): p.read_bytes() for p in wiki.rglob("*") if p.is_file()}
            (repo / "notes.md").write_text("Decision: keep\n", encoding="utf-8")
            result = self.run_helper(repo, "source-extract", "notes.md", "--plan", "report.json")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            after = {p.relative_to(wiki): p.read_bytes() for p in wiki.rglob("*") if p.is_file()}
            self.assertEqual(before, after)
            existing = repo / "existing.json"
            existing.write_bytes(b"original\n")
            refused = self.run_helper(repo, "source-extract", "notes.md", "--plan", str(existing))
            self.assertEqual(1, refused.returncode)
            self.assertEqual(b"original\n", existing.read_bytes())

    def test_inside_wiki_symlink_and_recovery_sources_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            self.assertEqual(0, self.run_helper(repo, "init", "--quiet").returncode)
            wiki = next(repo.glob("*-llm-wki"))
            (wiki / "sources" / "inside.md").write_text("Decision: no\n", encoding="utf-8")
            inside = self.run_helper(repo, "source-extract", str(wiki / "sources" / "inside.md"), "--plan", "inside.json")
            self.assertEqual(1, inside.returncode)
            self.assertIn("source_invalid", inside.stdout)
            real = repo / "real.md"
            real.write_text("Decision: no\n", encoding="utf-8")
            link = repo / "link.md"
            try:
                link.symlink_to(real)
            except OSError:
                self.skipTest("symlinks unavailable")
            linked = self.run_helper(repo, "source-extract", "link.md", "--plan", "link.json")
            self.assertEqual(1, linked.returncode)
            transaction = wiki / "synthesis" / ".ingest-transaction"
            transaction.mkdir()
            recovery = self.run_helper(repo, "source-extract", "real.md", "--plan", "recovery.json")
            self.assertEqual(1, recovery.returncode)
            self.assertIn("recovery_incomplete", recovery.stdout)


if __name__ == "__main__":
    unittest.main()
