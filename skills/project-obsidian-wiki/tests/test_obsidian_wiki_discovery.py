from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"


class ObsidianWikiDiscoveryTests(unittest.TestCase):
    def init_repo(self, repo: Path):
        result = subprocess.run(
            ["git", "init"], cwd=repo, capture_output=True, text=True, check=False
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def run_helper(self, cwd: Path, *args: str):
        return subprocess.run(
            [sys.executable, str(HELPER), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_discovery_is_deterministic_and_reports_only_paths_and_signals(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "docs").mkdir()
            (repo / "docs" / "auth-rfc.md").write_text(
                "# Authentication RFC\n\n## Decision\nUse tokens.\n", encoding="utf-8"
            )
            (repo / "notes.txt").write_text("ordinary note\n", encoding="utf-8")
            plan_dir = repo / "plan-output"
            plan_dir.mkdir()
            first = self.run_helper(repo, "source-discover", "docs", "--plan", "plan-output/first.json")
            second = self.run_helper(repo, "source-discover", "docs", "--plan", "plan-output/second.json")

            self.assertEqual(0, first.returncode, first.stdout + first.stderr)
            self.assertEqual(0, second.returncode, second.stdout + second.stderr)
            first_bytes = (plan_dir / "first.json").read_bytes()
            second_bytes = (plan_dir / "second.json").read_bytes()
            self.assertEqual(first_bytes, second_bytes)
            report = json.loads(first_bytes)
            self.assertEqual("source_discovery", report["plan_kind"])
            self.assertEqual(
                [{"path": "docs/auth-rfc.md", "signals": ["heading:decision", "path:rfc"]}],
                report["candidates"],
            )
            self.assertNotIn("Use tokens", first_bytes.decode("utf-8"))
            self.assertEqual("source-discover: wrote plan (candidates=1, findings=0)\n", first.stdout)

    def test_discovery_skips_unsupported_and_binary_files_without_disclosure(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "secret.txt").write_bytes(b"token=do-not-print\0")
            (repo / "image.png").write_bytes(b"not text")
            result = self.run_helper(repo, "source-discover", ".", "--plan", "report.json")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            report = json.loads((repo / "report.json").read_text(encoding="utf-8"))
            self.assertEqual([], report["candidates"])
            self.assertEqual(2, report["summary"]["skipped"])
            self.assertEqual(1, report["summary"]["files_considered"])
            self.assertIn("binary_file", {finding["code"] for finding in report["findings"]})
            self.assertNotIn("do-not-print", result.stdout + result.stderr)
            self.assertNotIn("do-not-print", (repo / "report.json").read_text(encoding="utf-8"))

    def test_discovery_ignores_generated_graphify_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            self.init_repo(repo)
            snapshots = repo / ".graphify-snapshots" / "snapshot" / "cache"
            snapshots.mkdir(parents=True)
            (snapshots / "graph.json").write_text("{}", encoding="utf-8")
            plan_dir = repo / "plan-output"
            plan_dir.mkdir()
            plan = Path("plan-output/report.json")

            result = self.run_helper(repo, "source-discover", ".", "--plan", str(plan))

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            report = json.loads((repo / plan).read_text(encoding="utf-8"))
            self.assertEqual([], report["candidates"])
            self.assertEqual([], report["findings"])
            self.assertEqual(2, report["summary"]["skipped"])

    def test_discovery_refuses_existing_plan_without_replacing_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            plan = repo / "report.json"
            original = b"keep me\n"
            plan.write_bytes(original)
            result = self.run_helper(repo, "source-discover", ".", "--plan", str(plan))

            self.assertEqual(1, result.returncode)
            self.assertEqual(original, plan.read_bytes())
            self.assertEqual(
                "source-discover: no plan written (code=plan_invalid)\n", result.stdout
            )

    def test_discovery_rejects_root_outside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            outside = Path(tmp) / "outside"
            repo.mkdir()
            outside.mkdir()
            self.init_repo(repo)
            result = self.run_helper(repo, "source-discover", str(outside), "--plan", "report.json")

            self.assertEqual(1, result.returncode)
            self.assertFalse((repo / "report.json").exists())
            self.assertEqual(
                "source-discover: no plan written (code=root_invalid)\n", result.stdout
            )

    def test_discovery_reports_depth_limit_and_writes_partial_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            nested = repo
            for index in range(9):
                nested = nested / f"d{index}"
                nested.mkdir()
            (nested / "decision.md").write_text("# Decision\n", encoding="utf-8")
            result = self.run_helper(repo, "source-discover", ".", "--plan", "report.json")

            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            report = json.loads((repo / "report.json").read_text(encoding="utf-8"))
            self.assertEqual("depth_limit", report["findings"][0]["code"])

    def test_discovery_blocks_while_ingest_recovery_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            init = self.run_helper(repo, "init", "--quiet")
            self.assertEqual(0, init.returncode, init.stdout + init.stderr)
            transaction = next(repo.glob("*-llm-wki")) / "synthesis" / ".ingest-transaction"
            transaction.mkdir()
            result = self.run_helper(repo, "source-discover", ".", "--plan", "report.json")

            self.assertEqual(1, result.returncode)
            self.assertFalse((repo / "report.json").exists())
            self.assertIn("recovery_incomplete", result.stdout)

    def test_discovery_reports_all_text_signal_kinds_without_source_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            source = repo / "decision-design.md"
            source.write_text(
                "---\nstatus: proposed\n---\n"
                "# Decision\n\n## Rationale\n\ncontext\n",
                encoding="utf-8",
            )
            (repo / "config.txt").write_text("status: ready\n", encoding="utf-8")
            (repo / "ordinary.md").write_text("A plain note.\n", encoding="utf-8")

            result = self.run_helper(repo, "source-discover", ".", "--plan", "report.json")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            report = json.loads((repo / "report.json").read_text(encoding="utf-8"))
            candidates = {item["path"]: item["signals"] for item in report["candidates"]}
            self.assertEqual(
                [
                    "frontmatter:status",
                    "heading:decision",
                    "heading:rationale",
                    "path:decision",
                    "path:design",
                ],
                candidates["decision-design.md"],
            )
            self.assertEqual(["key:status"], candidates["config.txt"])
            self.assertNotIn("context", (repo / "report.json").read_text(encoding="utf-8"))

    def test_discovery_reports_invalid_utf8_and_bytes_limit_without_disclosure(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "bad.txt").write_bytes(b"prefix\xffsecret\n")
            (repo / "large.txt").write_bytes(b"x" * 262145)

            result = self.run_helper(repo, "source-discover", ".", "--plan", "report.json")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            report = json.loads((repo / "report.json").read_text(encoding="utf-8"))
            self.assertEqual(2, report["summary"]["files_considered"])
            self.assertEqual(
                {"invalid_utf8", "bytes_limit"},
                {finding["code"] for finding in report["findings"]},
            )
            self.assertNotIn("secret", result.stdout + result.stderr)
            self.assertNotIn("secret", (repo / "report.json").read_text(encoding="utf-8"))

    def test_discovery_refuses_plan_inside_wiki_and_root_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            init = self.run_helper(repo, "init", "--quiet")
            self.assertEqual(0, init.returncode, init.stdout + init.stderr)
            wiki = next(repo.glob("*-llm-wki"))

            inside = self.run_helper(
                repo, "source-discover", ".", "--plan", str(wiki / "report.json")
            )
            self.assertEqual(1, inside.returncode)
            self.assertFalse((wiki / "report.json").exists())
            self.assertIn("plan_invalid", inside.stdout)

            real_root = repo / "real-root"
            real_root.mkdir()
            link = repo / "linked-root"
            try:
                link.symlink_to(real_root, target_is_directory=True)
            except OSError:
                self.skipTest("symlinks unavailable")
            linked = self.run_helper(repo, "source-discover", "linked-root", "--plan", "report.json")
            self.assertEqual(1, linked.returncode)
            self.assertFalse((repo / "report.json").exists())
            self.assertIn("root_invalid", linked.stdout)

    def test_discovery_does_not_mutate_initialized_wiki(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            init = self.run_helper(repo, "init", "--quiet")
            self.assertEqual(0, init.returncode, init.stdout + init.stderr)
            wiki = next(repo.glob("*-llm-wki"))
            before = {
                path.relative_to(wiki): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file()
            }
            (repo / "docs").mkdir()
            (repo / "docs" / "runbook.md").write_text("# Runbook\n", encoding="utf-8")

            result = self.run_helper(repo, "source-discover", "docs", "--plan", "report.json")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            after = {
                path.relative_to(wiki): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file()
            }
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
