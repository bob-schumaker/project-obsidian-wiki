from pathlib import Path
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "skills" / "project-obsidian-wiki"
HELPER = PACKAGE / "scripts" / "obsidian_wiki.py"


class ObsidianWikiIngestTests(unittest.TestCase):
    def wiki_root(self, repo: Path) -> Path:
        slug = re.sub(r"[^a-z0-9]+", "-", repo.name.lower()).strip("-")
        return repo / f"{slug or 'project'}-llm-wki"

    def run_git(self, repo: Path, *args: str):
        return subprocess.run(
            ["git", *args],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )

    def init_repo(self, repo: Path):
        result = subprocess.run(
            ["git", "init"],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    def run_helper(self, cwd: Path, *args: str, env: dict[str, str] | None = None):
        command_args = list(args)
        if command_args and command_args[0] == "ingest" and "--concept-review" not in command_args:
            concept_review = (
                "updated"
                if any(
                    value.startswith("concepts/")
                    for index, value in enumerate(command_args)
                    if index and command_args[index - 1] in {"--target-page", "--new-page"}
                )
                else "none-warranted"
            )
            command_args.extend(["--concept-review", concept_review])
        return subprocess.run(
            [sys.executable, str(HELPER), *command_args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, **(env or {})},
        )

    def symlink_or_skip(
        self, link_path: Path, target_path: Path, *, target_is_directory: bool = False
    ):
        try:
            link_path.symlink_to(target_path, target_is_directory=target_is_directory)
        except (NotImplementedError, OSError) as error:
            self.skipTest(f"symlink unavailable: {error}")

    def init_wiki(self, repo: Path):
        self.init_repo(repo)
        result = self.run_helper(repo, "init")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    def test_ingest_accepts_curated_text_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note about wiki query behavior.",
                "--title",
                "Query Note",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Query uses wiki evidence.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("Ingest source accepted.", output)
            self.assertIn("Source kind: text", output)
            self.assertIn("Raw preservation: skipped", output)
            self.assertIn("Concept review: updated", output)

    def test_analyze_writes_canonical_external_plan_without_wiki_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            before = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            plan_path = base / "ingest-plan.json"

            result = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(plan_path),
                "--effective-date", "2026-07-17",
                "--text", "Curated source note about deterministic plans.",
                "--title", "Plan Note", "--target-page", "concepts/ideas",
                "--key-idea", "Plans contain reviewed exact bytes.",
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertTrue(plan_path.is_file())
            after = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            self.assertEqual(before, after)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertEqual(1, plan["format_version"])
            self.assertEqual("2026-07-17", plan["effective_date"])
            self.assertEqual("inline:" + plan["admitted_content_sha256"], plan["locator"])
            self.assertNotIn("2008-", plan_path.read_text(encoding="utf-8"))
            digest_payload = dict(plan)
            digest_payload.pop("plan_digest")
            canonical = json.dumps(digest_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            self.assertEqual(hashlib.sha256(canonical).hexdigest(), plan["plan_digest"])
            self.assertEqual(sorted(output["path"] for output in plan["outputs"]), [output["path"] for output in plan["outputs"]])
            repeat_path = base / "repeat-plan.json"
            repeat = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(repeat_path),
                "--effective-date", "2026-07-17",
                "--text", "Curated source note about deterministic plans.",
                "--title", "Plan Note", "--target-page", "concepts/ideas",
                "--key-idea", "Plans contain reviewed exact bytes.",
            )
            self.assertEqual(0, repeat.returncode, repeat.stdout + repeat.stderr)
            self.assertEqual(plan_path.read_bytes(), repeat_path.read_bytes())

    def test_analyze_rejects_invalid_effective_date_without_plan_or_wiki_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            before = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            plan_path = base / "bad-date.json"

            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--effective-date", "2008-99-99", "--text", "Safe text.", "--title", "Bad Date", "--target-page", "concepts/ideas", "--key-idea", "Invalid analysis dates should be rejected.")

            self.assertEqual(2, result.returncode)
            self.assertIn("--effective-date must be a valid calendar date", result.stdout + result.stderr)
            self.assertFalse(plan_path.exists())
            after = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_analyze_reports_legacy_source_pages_without_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            (wiki / "sources" / "legacy.md").write_text(
                "---\ntype: source\n---\n\n# Legacy Source\n", encoding="utf-8"
            )
            plan_path = base / "legacy-receipts.json"

            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--effective-date", "2026-07-17", "--text", "New curated source.", "--title", "Legacy Receipts", "--target-page", "concepts/ideas", "--key-idea", "Receipt history starts with applied plans.")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertIn(
                "legacy_receipts_absent",
                [finding["category"] for finding in plan["findings"]],
            )
            self.assertEqual("new", plan["receipt_status"])

    def test_analyze_matching_receipt_is_zero_write_no_op(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            source = "Unchanged curated source."
            digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
            receipts = wiki / "sources" / ".ingest-receipts.json"
            receipts.write_text(json.dumps({"schema_version": 1, "tool_version": "test", "receipts": [{"locator": "inline:" + digest, "content_sha256": digest}]}), encoding="utf-8")
            before = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            plan_path = base / "no-op.json"

            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--text", source, "--title", "Unchanged", "--target-page", "concepts/ideas", "--key-idea", "No durable change.")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertEqual("no-op", plan["receipt_status"])
            self.assertEqual([], plan["outputs"])
            after = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_apply_writes_exact_reviewed_plan_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            plan_path = base / "plan.json"
            analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(plan_path),
                "--effective-date", "2026-07-17", "--text", "Curated plan source.",
                "--title", "Apply Plan", "--target-page", "concepts/ideas",
                "--key-idea", "Apply writes reviewed bytes.",
            )
            self.assertEqual(0, analyze.returncode, analyze.stdout + analyze.stderr)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            result = self.run_helper(repo, "ingest", "--apply", "--plan", str(plan_path))
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            wiki = self.wiki_root(repo)
            for output in plan["outputs"]:
                self.assertEqual(
                    base64.b64decode(output["content_base64"]),
                    (wiki / output["path"]).read_bytes(),
                )
            self.assertFalse((wiki / "synthesis" / ".ingest-transaction").exists())

    def test_apply_rejects_target_drift_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            plan_path = base / "plan.json"
            analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(plan_path),
                "--text", "Curated plan source.", "--title", "Drift Plan",
                "--target-page", "concepts/ideas", "--key-idea", "Detect drift.",
            )
            self.assertEqual(0, analyze.returncode, analyze.stdout + analyze.stderr)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(ideas.read_text(encoding="utf-8") + "\nDrift.\n", encoding="utf-8")
            before = {path.relative_to(self.wiki_root(repo)).as_posix(): path.read_bytes() for path in self.wiki_root(repo).rglob("*") if path.is_file()}
            result = self.run_helper(repo, "ingest", "--apply", "--plan", str(plan_path))
            after = {path.relative_to(self.wiki_root(repo)).as_posix(): path.read_bytes() for path in self.wiki_root(repo).rglob("*") if path.is_file()}
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            self.assertIn("pre-state drifted", result.stdout + result.stderr)
            self.assertEqual(before, after)

    def test_recover_rolls_back_journaled_pre_state_idempotently(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            ideas = wiki / "concepts" / "ideas.md"
            original = ideas.read_bytes()
            ideas.write_bytes(b"# Interrupted write\n")
            transaction = wiki / "synthesis" / ".ingest-transaction"
            transaction.mkdir()
            (transaction / "journal.json").write_text(
                json.dumps(
                    {
                        "version": 1,
                        "outputs": [
                            {
                                "path": "concepts/ideas.md",
                                "before": base64.b64encode(original).decode("ascii"),
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            result = self.run_helper(repo, "ingest", "--recover", "--rollback")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(original, ideas.read_bytes())
            self.assertFalse(transaction.exists())
            repeat = self.run_helper(repo, "ingest", "--recover", "--rollback")
            self.assertEqual(0, repeat.returncode, repeat.stdout + repeat.stderr)

    def test_recover_rejects_malformed_journal_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            ideas = wiki / "concepts" / "ideas.md"
            before = ideas.read_bytes()
            transaction = wiki / "synthesis" / ".ingest-transaction"
            transaction.mkdir()
            (transaction / "journal.json").write_text(
                json.dumps({"version": 1, "outputs": [{"path": "concepts/ideas.md", "before": "not-base64"}]}),
                encoding="utf-8",
            )
            result = self.run_helper(repo, "ingest", "--recover", "--rollback")
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            self.assertEqual(before, ideas.read_bytes())
            self.assertTrue(transaction.exists())

    def test_apply_failure_injection_recovers_every_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            original = {
                path.relative_to(wiki).as_posix(): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file()
            }
            plan_path = base / "plan.json"
            analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(plan_path),
                "--text", "Failure fixture.", "--title", "Failure Plan",
                "--target-page", "concepts/ideas", "--key-idea", "Recover all boundaries.",
            )
            self.assertEqual(0, analyze.returncode, analyze.stdout + analyze.stderr)
            output_count = len(json.loads(plan_path.read_text(encoding="utf-8"))["outputs"])
            for point in ("after-journal", *(f"after-replace-{index}" for index in range(1, output_count + 1)), "before-cleanup"):
                with self.subTest(point=point):
                    result = self.run_helper(
                        repo, "ingest", "--apply", "--plan", str(plan_path),
                        env={"OBSIDIAN_WIKI_TEST_FAILURE": point},
                    )
                    self.assertEqual(2, result.returncode, result.stdout + result.stderr)
                    self.assertTrue((wiki / "synthesis" / ".ingest-transaction").is_dir())
                    recovery = self.run_helper(repo, "ingest", "--recover", "--rollback")
                    self.assertEqual(0, recovery.returncode, recovery.stdout + recovery.stderr)
                    after = {
                        path.relative_to(wiki).as_posix(): path.read_bytes()
                        for path in wiki.rglob("*")
                        if path.is_file()
                    }
                    self.assertEqual(original, after)

    def test_apply_rejects_tampered_plan_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            plan_path = base / "plan.json"
            analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(plan_path),
                "--text", "Tamper fixture.", "--title", "Tamper Plan",
                "--target-page", "concepts/ideas", "--key-idea", "Reject tampered plans.",
            )
            self.assertEqual(0, analyze.returncode, analyze.stdout + analyze.stderr)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            plan["outputs"][0]["path"] = "../outside.md"
            plan_path.write_text(json.dumps(plan), encoding="utf-8")
            before = {
                path.relative_to(wiki).as_posix(): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file()
            }
            result = self.run_helper(repo, "ingest", "--apply", "--plan", str(plan_path))
            after = {
                path.relative_to(wiki).as_posix(): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file()
            }
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            self.assertIn("digest", result.stdout + result.stderr)
            self.assertEqual(before, after)

    def test_apply_rejects_rehashed_duplicate_and_bad_content_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            source_plan = base / "source-plan.json"
            analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(source_plan),
                "--text", "Hostile output fixture.", "--title", "Hostile Output",
                "--target-page", "concepts/ideas", "--key-idea", "Reject hostile outputs.",
            )
            self.assertEqual(0, analyze.returncode, analyze.stdout + analyze.stderr)
            source = json.loads(source_plan.read_text(encoding="utf-8"))
            for name, mutate in (
                ("duplicate", lambda plan: plan["outputs"].append(dict(plan["outputs"][0]))),
                ("content", lambda plan: plan["outputs"][0].update({"content_base64": "AA=="})),
            ):
                with self.subTest(name=name):
                    plan = json.loads(json.dumps(source))
                    mutate(plan)
                    plan.pop("plan_digest")
                    plan["plan_digest"] = hashlib.sha256(
                        json.dumps(plan, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
                    ).hexdigest()
                    plan_path = base / f"{name}.json"
                    plan_path.write_text(json.dumps(plan), encoding="utf-8")
                    before = {
                        path.relative_to(wiki).as_posix(): path.read_bytes()
                        for path in wiki.rglob("*")
                        if path.is_file()
                    }
                    result = self.run_helper(repo, "ingest", "--apply", "--plan", str(plan_path))
                    after = {
                        path.relative_to(wiki).as_posix(): path.read_bytes()
                        for path in wiki.rglob("*")
                        if path.is_file()
                    }
                    self.assertEqual(2, result.returncode, result.stdout + result.stderr)
                    self.assertEqual(before, after)

    def test_analyze_and_apply_refuse_while_recovery_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            plan_path = base / "plan.json"
            analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(plan_path),
                "--text", "Recovery gate fixture.", "--title", "Recovery Gate",
                "--target-page", "concepts/ideas", "--key-idea", "Recovery blocks mutation.",
            )
            self.assertEqual(0, analyze.returncode, analyze.stdout + analyze.stderr)
            transaction = self.wiki_root(repo) / "synthesis" / ".ingest-transaction"
            transaction.mkdir()
            (transaction / "journal.json").write_text(json.dumps({"version": 1, "outputs": []}), encoding="utf-8")
            apply = self.run_helper(repo, "ingest", "--apply", "--plan", str(plan_path))
            self.assertEqual(2, apply.returncode, apply.stdout + apply.stderr)
            self.assertIn("Recovery is required", apply.stdout + apply.stderr)
            blocked_plan = base / "blocked-plan.json"
            blocked_analyze = self.run_helper(
                repo, "ingest", "--analyze", "--plan", str(blocked_plan),
                "--text", "Recovery gate fixture.", "--title", "Recovery Gate",
                "--target-page", "concepts/ideas", "--key-idea", "Recovery blocks mutation.",
            )
            self.assertEqual(2, blocked_analyze.returncode, blocked_analyze.stdout + blocked_analyze.stderr)
            self.assertFalse(blocked_plan.exists())

    def test_analyze_refuses_wiki_or_existing_plan_paths_without_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            before = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            plan_path = wiki / "analysis.json"

            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--text", "Safe text.", "--title", "Unsafe plan location", "--target-page", "concepts/ideas", "--key-idea", "Plan locations must be external.")

            self.assertEqual(2, result.returncode)
            self.assertIn("outside the wiki", result.stdout + result.stderr)
            self.assertFalse(plan_path.exists())
            after = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_analyze_refuses_plan_parent_with_nested_symlink_ancestor(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            real_parent = base / "real" / "plans"
            real_parent.mkdir(parents=True)
            linked_parent = base / "linked"
            self.symlink_or_skip(linked_parent, base / "real", target_is_directory=True)
            plan_path = linked_parent / "plans" / "analysis.json"

            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--text", "Safe text.", "--title", "Symlink parent", "--target-page", "concepts/ideas", "--key-idea", "Plan parents must be real.")

            self.assertEqual(2, result.returncode)
            self.assertIn("ancestry must not contain a symlink", result.stdout + result.stderr)
            self.assertFalse(plan_path.exists())

    def test_analyze_refuses_plan_parent_with_root_symlink_ancestor(self):
        root_alias = next(
            (
                path
                for path in (Path("/tmp"), Path("/var"))
                if path.exists() and path.is_symlink()
            ),
            None,
        )
        if root_alias is None:
            self.skipTest("no root-level symlink alias is available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            try:
                with tempfile.TemporaryDirectory(dir=str(root_alias)) as plan_tmp:
                    plan_path = Path(plan_tmp) / "analysis.json"
                    result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--text", "Safe text.", "--title", "Root symlink parent", "--target-page", "concepts/ideas", "--key-idea", "Plan parent ancestry must be real.")
            except OSError as error:
                self.skipTest(f"root-level symlink alias is not writable: {error}")

            self.assertEqual(2, result.returncode)
            self.assertIn("ancestry must not contain a symlink", result.stdout + result.stderr)
            self.assertFalse(plan_path.exists())

    def test_analyze_rejects_duplicate_target_and_new_page_output_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            repeated_plan = base / "repeated.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(repeated_plan), "--text", "Safe text.", "--title", "Duplicate", "--target-page", "concepts/ideas", "--target-page", "concepts/ideas", "--key-idea", "Duplicate targets are invalid.")
            self.assertEqual(2, result.returncode)
            self.assertIn("duplicate output path", result.stdout + result.stderr)
            self.assertFalse(repeated_plan.exists())
            overlap_plan = base / "overlap.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(overlap_plan), "--text", "Safe text.", "--title", "Overlap", "--target-page", "concepts/ideas", "--new-page", "concepts/ideas", "--new-page-reason", "Exercise duplicate validation.", "--key-idea", "New pages cannot overlap targets.")
            self.assertEqual(2, result.returncode)
            self.assertIn("duplicate output path", result.stdout + result.stderr)
            self.assertFalse(overlap_plan.exists())

    def test_analyze_rejects_collisions_with_automatic_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            log_plan = base / "log-collision.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(log_plan), "--text", "Safe text.", "--title", "Log collision", "--target-page", "concepts/ideas", "--target-page", "log", "--key-idea", "Automatic log output must not collide with target pages.")
            self.assertEqual(2, result.returncode)
            self.assertIn("duplicate output path(s): log.md", result.stdout + result.stderr)
            self.assertFalse(log_plan.exists())

            index_plan = base / "index-collision.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(index_plan), "--text", "Safe text.", "--title", "Index collision", "--target-page", "concepts/ideas", "--target-page", "index", "--new-page", "concepts/index-collision", "--new-page-reason", "Exercise automatic index output collision.", "--key-idea", "Automatic index output must not collide with target pages.")
            self.assertEqual(2, result.returncode)
            self.assertIn("duplicate output path(s): index.md", result.stdout + result.stderr)
            self.assertFalse(index_plan.exists())

    def test_analyze_file_locator_is_hashed_and_source_moves_or_changes_are_not_no_ops(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            first = base / "first.md"
            second = base / "second.md"
            first.write_text("Shared curated content.\n", encoding="utf-8")
            second.write_text("Shared curated content.\n", encoding="utf-8")
            first_plan = base / "first.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(first_plan), "--file", str(first), "--title", "File", "--target-page", "concepts/ideas", "--key-idea", "File provenance is safe.")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            first_data = json.loads(first_plan.read_text(encoding="utf-8"))
            expected_first_locator = "file:" + hashlib.sha256(str(first.resolve()).encode("utf-8")).hexdigest()
            self.assertEqual(expected_first_locator, first_data["locator"])

            digest = first_data["admitted_content_sha256"]
            (wiki / "sources" / ".ingest-receipts.json").write_text(json.dumps({"receipts": [{"locator": expected_first_locator, "content_sha256": digest}]}), encoding="utf-8")
            moved_plan = base / "moved.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(moved_plan), "--file", str(second), "--title", "File", "--target-page", "concepts/ideas", "--key-idea", "File provenance is safe.")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            moved_data = json.loads(moved_plan.read_text(encoding="utf-8"))
            self.assertEqual(digest, moved_data["admitted_content_sha256"])
            self.assertNotEqual(expected_first_locator, moved_data["locator"])
            self.assertEqual("new", moved_data["receipt_status"])

            first.write_text("Changed curated content.\n", encoding="utf-8")
            changed_plan = base / "changed.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(changed_plan), "--file", str(first), "--title", "File", "--target-page", "concepts/ideas", "--key-idea", "File provenance is safe.")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            changed_data = json.loads(changed_plan.read_text(encoding="utf-8"))
            self.assertNotEqual(digest, changed_data["admitted_content_sha256"])
            self.assertEqual("new", changed_data["receipt_status"])

    def test_analyze_url_locator_strips_credentials_query_and_fragment(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            plan_path = base / "url.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--url", "HTTPS://user@Example.COM/design/note?private=value#section", "--text", "Curated URL content.", "--title", "URL", "--target-page", "concepts/ideas", "--key-idea", "URL locators are sanitized.")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            plan = json.loads(plan_path.read_text(encoding="utf-8"))
            self.assertEqual("url:https://example.com/design/note", plan["locator"])
            self.assertNotIn("private=value", plan_path.read_text(encoding="utf-8"))
            self.assertNotIn("user@", plan_path.read_text(encoding="utf-8"))
            port_plan_path = base / "url-port.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(port_plan_path), "--url", "https://example.com:8443/design/note", "--text", "Curated URL content.", "--title", "URL", "--target-page", "concepts/ideas", "--key-idea", "URL locators are sanitized.")
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            port_plan = json.loads(port_plan_path.read_text(encoding="utf-8"))
            self.assertEqual("url:https://example.com:8443/design/note", port_plan["locator"])
            self.assertNotEqual(plan["locator"], port_plan["locator"])

    def test_analyze_rejects_malformed_url_locator_without_traceback_or_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            for url in ("https://example.com:bad/design/note", "https://[example.com/design/note"):
                with self.subTest(url=url):
                    plan_path = base / (hashlib.sha256(url.encode("utf-8")).hexdigest() + ".json")
                    result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(plan_path), "--url", url, "--text", "Curated URL content.", "--title", "Malformed URL", "--target-page", "concepts/ideas", "--key-idea", "Malformed URL authorities must be rejected safely.")
                    output = result.stdout + result.stderr
                    self.assertEqual(2, result.returncode)
                    self.assertIn("Could not normalize curated source locator.", output)
                    self.assertNotIn("Traceback", output)
                    self.assertNotIn(url, output)
                    self.assertFalse(plan_path.exists())

    def test_analyze_rejects_unavailable_or_secret_sources_without_plan_or_wiki_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            repo = base / "repo"
            repo.mkdir()
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            before = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            missing_plan = base / "missing.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(missing_plan), "--file", str(base / "missing.md"), "--title", "Missing", "--target-page", "concepts/ideas", "--key-idea", "Unavailable sources have no receipt.")
            self.assertEqual(2, result.returncode)
            self.assertFalse(missing_plan.exists())
            secret_plan = base / "secret.json"
            result = self.run_helper(repo, "ingest", "--analyze", "--plan", str(secret_plan), "--text", "DATABASE_PASSWORD=super-secret-value", "--title", "Secret", "--target-page", "concepts/ideas", "--key-idea", "Unsafe input is rejected.")
            self.assertEqual(2, result.returncode)
            self.assertNotIn("super-secret-value", result.stdout + result.stderr)
            self.assertFalse(secret_plan.exists())
            after = {path.relative_to(wiki).as_posix(): path.read_bytes() for path in wiki.rglob("*") if path.is_file()}
            self.assertEqual(before, after)

    def test_quiet_ingest_suppresses_routine_acknowledgement(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--quiet",
                "--text",
                "Curated source note.",
                "--title",
                "Quiet Ingest",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Routine acknowledgement is unnecessary.",
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stdout)

    def test_ingest_requires_an_explicit_concept_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            result = subprocess.run(
                [
                    sys.executable,
                    str(HELPER),
                    "ingest",
                    "--text",
                    "Curated source note.",
                    "--title",
                    "Review Required",
                    "--target-page",
                    "concepts/ideas",
                    "--key-idea",
                    "A review decision is required.",
                ],
                cwd=repo,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(2, result.returncode)
            self.assertIn("Ingest requires --concept-review", result.stdout)

    def test_ingest_rejects_updated_review_without_a_concept_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Review Mismatch",
                "--target-page",
                "overview",
                "--key-idea",
                "A concept update must be real.",
                "--concept-review",
                "updated",
            )
            self.assertEqual(2, result.returncode)
            self.assertIn("requires a concepts/ target", result.stdout)

    def test_ingest_accepts_file_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = repo / "source-note.md"
            source.write_text("Curated source note from a local file.\n", encoding="utf-8")

            result = self.run_helper(
                repo,
                "ingest",
                "--file",
                str(source),
                "--title",
                "File Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "File sources can seed durable ideas.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("Source kind: file", output)
            self.assertIn(str(source), output)

    def test_ingest_accepts_url_with_curated_text_as_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--url",
                "https://example.com/design-note",
                "--text",
                "Curated summary from a stable URL.",
                "--title",
                "URL Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "URL source is recorded as provenance.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("Source kind: url", output)
            self.assertIn("https://example.com/design-note", output)

    def test_ingest_video_url_without_curated_text_requests_transcript(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--url",
                "https://www.youtube.com/watch?v=abc123",
                "--title",
                "Video Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Video sources need preprocessing.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn(
                "Provide a transcript, summary, or curated notes before ingesting video sources.",
                output,
            )

    def test_ingest_rejects_secret_like_raw_material(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "DATABASE_PASSWORD=super-secret-value",
                "--title",
                "Unsafe Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Unsafe material must be rejected.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe raw material was not stored.", output)
            self.assertIn("secret-looking", output)

    def test_ingest_rejects_secret_like_key_idea_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas_path = self.wiki_root(repo) / "concepts" / "ideas.md"
            log_path = self.wiki_root(repo) / "log.md"
            ideas_before = ideas_path.read_text(encoding="utf-8")
            log_before = log_path.read_text(encoding="utf-8")

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note about safe wiki behavior.",
                "--title",
                "Safe Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "DATABASE_PASSWORD=super-secret-value",
            )
            output = result.stdout + result.stderr
            ideas_after = ideas_path.read_text(encoding="utf-8")
            log_after = log_path.read_text(encoding="utf-8")

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe wiki content was not stored.", output)
            self.assertIn("key idea contains secret-looking material", output)
            self.assertEqual(ideas_before, ideas_after)
            self.assertEqual(log_before, log_after)

    def test_ingest_rejects_disallowed_title_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note about safe wiki behavior.",
                "--title",
                "Full transcript source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Safe durable idea.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe wiki content was not stored.", output)
            self.assertIn("title appears to contain transcripts", output)

    def test_ingest_rejects_credential_bearing_url_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--url",
                "https://user:super-secret@example.com/source",
                "--text",
                "Curated summary from a URL.",
                "--title",
                "Credential URL Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Credential-bearing URLs must not be stored.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe wiki content was not stored.", output)
            self.assertIn("source provenance contains secret-looking material", output)

    def test_ingest_rejects_large_unreviewed_raw_material(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            large_text = "x" * (101 * 1024)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                large_text,
                "--title",
                "Large Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Large source must be rejected.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe raw material was not stored.", output)
            self.assertIn("larger than the raw size policy allows", output)

    def test_ingest_does_not_store_full_transcript_or_task_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Full transcript from a call plus active task state checkpoint.",
                "--title",
                "Unsafe Transcript",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Unsafe transcript must be rejected.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe raw material was not stored.", output)
            self.assertIn("transcripts, logs, dumps, private data, or active task state", output)

    def test_ingest_updates_existing_page_before_creating_new_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Existing Page Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Existing pages receive the durable update first.",
            )
            ideas = (self.wiki_root(repo) / "concepts" / "ideas.md").read_text(
                encoding="utf-8"
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Existing pages receive the durable update first.", ideas)
            self.assertFalse((self.wiki_root(repo) / "concepts" / "new-page.md").exists())

    def test_ingest_requires_reason_before_creating_new_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "New Page Source",
                "--new-page",
                "concepts/new-topic",
                "--key-idea",
                "New page creation needs a reason.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("New page creation requires --new-page-reason.", output)

    def test_ingest_requires_at_least_one_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "No Destination Source",
                "--key-idea",
                "This should not silently disappear.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Provide at least one --target-page or --new-page.", output)
            self.assertNotIn("Ingest source accepted.", output)

    def test_ingest_missing_later_target_leaves_prior_pages_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas_path = self.wiki_root(repo) / "concepts" / "ideas.md"
            log_path = self.wiki_root(repo) / "log.md"
            ideas_before = ideas_path.read_text(encoding="utf-8")
            log_before = log_path.read_text(encoding="utf-8")

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Partial Write Source",
                "--target-page",
                "concepts/ideas",
                "--target-page",
                "concepts/missing",
                "--key-idea",
                "Failed ingests must not partially update wiki pages.",
            )
            output = result.stdout + result.stderr
            ideas_after = ideas_path.read_text(encoding="utf-8")
            log_after = log_path.read_text(encoding="utf-8")

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Target page does not exist: [[concepts/missing]]", output)
            self.assertEqual(ideas_before, ideas_after)
            self.assertEqual(log_before, log_after)

    def test_ingest_rejects_symlinked_log_before_page_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas_path = self.wiki_root(repo) / "concepts" / "ideas.md"
            log_path = self.wiki_root(repo) / "log.md"
            outside_log = repo / "outside-log.md"
            outside_log.write_text("outside\n", encoding="utf-8")
            ideas_before = ideas_path.read_text(encoding="utf-8")
            log_path.unlink()
            self.symlink_or_skip(log_path, outside_log)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Symlink Log Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Log symlinks must not receive writes.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("write target must stay inside Wiki", output)
            self.assertEqual(ideas_before, ideas_path.read_text(encoding="utf-8"))
            self.assertEqual("outside\n", outside_log.read_text(encoding="utf-8"))

    def test_ingest_rejects_symlinked_index_before_new_page_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            index_path = self.wiki_root(repo) / "index.md"
            outside_index = repo / "outside-index.md"
            outside_index.write_text("outside\n", encoding="utf-8")
            index_path.unlink()
            self.symlink_or_skip(index_path, outside_index)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Symlink Index Source",
                "--new-page",
                "concepts/symlink-index",
                "--new-page-reason",
                "no existing page covers this concept",
                "--key-idea",
                "Index symlinks must not receive writes.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("write target must stay inside Wiki", output)
            self.assertFalse(
                (self.wiki_root(repo) / "concepts" / "symlink-index.md").exists()
            )
            self.assertEqual("outside\n", outside_index.read_text(encoding="utf-8"))

    def test_ingest_rejects_more_than_fifteen_touched_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            args = [
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Large Blast Radius",
                "--key-idea",
                "Too many pages should be rejected.",
            ]
            for index in range(16):
                args.extend(["--target-page", f"concepts/page-{index}"])

            result = self.run_helper(repo, *args)
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Ingest touches more than the 15 page hard cap.", output)

    def test_ingest_adds_provenance_to_every_touched_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            overview = self.wiki_root(repo) / "overview.md"

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Provenance Source",
                "--target-page",
                "concepts/ideas",
                "--target-page",
                "overview",
                "--key-idea",
                "Every touched page receives provenance.",
            )
            ideas = (self.wiki_root(repo) / "concepts" / "ideas.md").read_text(
                encoding="utf-8"
            )
            overview_text = overview.read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Updated from Provenance Source", ideas)
            self.assertIn("Updated from Provenance Source", overview_text)

    def test_ingest_updates_index_only_for_new_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            index_path = self.wiki_root(repo) / "index.md"
            before = index_path.read_text(encoding="utf-8")

            existing_result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Existing Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Existing page update does not touch index.",
            )
            after_existing = index_path.read_text(encoding="utf-8")

            new_result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "New Source",
                "--new-page",
                "concepts/new-topic",
                "--new-page-title",
                "New Topic",
                "--new-page-reason",
                "no existing page covers this concept",
                "--key-idea",
                "New page updates the index once.",
            )
            after_new = index_path.read_text(encoding="utf-8")

            self.assertEqual(0, existing_result.returncode, existing_result.stdout)
            self.assertEqual(before, after_existing)
            self.assertEqual(0, new_result.returncode, new_result.stdout)
            self.assertIn("[[concepts/new-topic]] - New Topic", after_new)

    def test_new_interpretive_pages_include_the_v1_quality_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            for page in ("concepts/quality-topic", "synthesis/quality-summary"):
                result = self.run_helper(
                    repo,
                    "ingest",
                    "--text",
                    "Curated source note.",
                    "--title",
                    "Quality Source",
                    "--new-page",
                    page,
                    "--new-page-reason",
                    "no existing page covers this durable interpretation",
                    "--key-idea",
                    "New interpretive pages need quality scaffolding.",
                    *( ["--summary-page"] if page.startswith("synthesis/") else [] ),
                )
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                page_text = (self.wiki_root(repo) / f"{page}.md").read_text(
                    encoding="utf-8"
                )
                self.assertIn("quality_contract: v1", page_text)
                self.assertIn("confidence: low", page_text)
                self.assertIn("human_reviewed: false", page_text)
                self.assertEqual(1, page_text.count("## Counter-arguments"))
                self.assertEqual(1, page_text.count("## Data gaps"))

    def test_ingest_appends_log_with_pages_touched_and_key_idea(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Log Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Ingest logs touched pages.",
            )
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("] ingest | Log Source", log_text)
            self.assertIn("Pages touched: [[concepts/ideas]]", log_text)
            self.assertIn("Key insight: Ingest logs touched pages.", log_text)

    def test_ingest_rejects_raw_copy_when_requested(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas_path = self.wiki_root(repo) / "concepts" / "ideas.md"
            before = ideas_path.read_text(encoding="utf-8")

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Short curated source note.",
                "--title",
                "Curated Raw Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Raw copies are optional and policy-gated.",
                "--preserve-raw",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Raw preservation is not supported", output)
            self.assertEqual(before, ideas_path.read_text(encoding="utf-8"))
            self.assertFalse((self.wiki_root(repo) / "raw").exists())

    def test_ingest_rejects_raw_copy_for_duplicate_titles(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            for source_text in ("First curated note.", "Second curated note."):
                result = self.run_helper(
                    repo,
                    "ingest",
                    "--text",
                    source_text,
                    "--title",
                    "Duplicate Raw Source",
                    "--target-page",
                    "concepts/ideas",
                    "--key-idea",
                    "Raw copies with duplicate titles remain distinct.",
                    "--preserve-raw",
                )
                self.assertEqual(2, result.returncode, result.stdout + result.stderr)
                self.assertIn("Raw preservation is not supported", result.stdout)

            self.assertFalse((self.wiki_root(repo) / "raw").exists())

    def test_ingest_rejects_preserve_raw_before_page_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas_path = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas_before = ideas_path.read_text(encoding="utf-8")

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Symlink Raw Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Raw symlinks must not receive writes.",
                "--preserve-raw",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Raw preservation is not supported", output)
            self.assertEqual(ideas_before, ideas_path.read_text(encoding="utf-8"))

    def test_ingest_prefers_existing_pages_over_new_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Existing Preference Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Existing page update is preferred.",
            )
            ideas = (self.wiki_root(repo) / "concepts" / "ideas.md").read_text(
                encoding="utf-8"
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Existing page update is preferred.", ideas)
            self.assertFalse((self.wiki_root(repo) / "concepts" / "auto-created.md").exists())

    def test_ingest_creates_synthesis_page_without_cross_cutting_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            missing_flag = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Summary Source",
                "--new-page",
                "synthesis/source-note",
                "--new-page-reason",
                "cross-cutting source",
                "--key-idea",
                "Summary pages need the summary flag.",
            )
            wikilink_missing_flag = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Summary Source",
                "--new-page",
                "[[synthesis/wikilink-source-note]]",
                "--new-page-reason",
                "cross-cutting source",
                "--key-idea",
                "Wikilink summary pages still need the summary flag.",
            )
            summary_result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Summary Source",
                "--new-page",
                "synthesis/source-note",
                "--new-page-reason",
                "cross-cutting source",
                "--summary-page",
                "--key-idea",
                "Summary pages capture cross-cutting sources.",
            )
            durable_result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Durable Page Source",
                "--new-page",
                "concepts/durable-note",
                "--new-page-reason",
                "no existing page covers this concept",
                "--key-idea",
                "Non-summary durable pages do not need the summary flag.",
            )

            self.assertEqual(0, missing_flag.returncode, missing_flag.stdout)
            self.assertEqual(0, wikilink_missing_flag.returncode, wikilink_missing_flag.stdout)
            self.assertTrue(
                (self.wiki_root(repo) / "synthesis" / "wikilink-source-note.md").exists()
            )
            self.assertEqual(0, summary_result.returncode, summary_result.stdout)
            self.assertTrue(
                (self.wiki_root(repo) / "synthesis" / "source-note.md").is_file()
            )
            self.assertEqual(0, durable_result.returncode, durable_result.stdout)
            self.assertTrue(
                (self.wiki_root(repo) / "concepts" / "durable-note.md").is_file()
            )

    def test_ingest_new_page_adds_index_link_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            for key_idea in ("First durable idea.", "Second durable idea."):
                result = self.run_helper(
                    repo,
                    "ingest",
                    "--text",
                    "Curated source note.",
                    "--title",
                    "Index Source",
                    "--new-page",
                    "concepts/indexed-topic",
                    "--new-page-title",
                    "Indexed Topic",
                    "--new-page-reason",
                    "no existing page covers this concept",
                    "--key-idea",
                    key_idea,
                )
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)

            index_text = (self.wiki_root(repo) / "index.md").read_text(encoding="utf-8")
            self.assertEqual(1, index_text.count("[[concepts/indexed-topic]]"))

    def test_ingest_raw_copy_is_optional(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Short curated source note.",
                "--title",
                "Optional Raw Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Raw copy is optional.",
            )
            raw_path = self.wiki_root(repo) / "raw" / "curated" / "optional-raw-source.md"

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertFalse(raw_path.exists())

    def test_ingest_url_provenance_does_not_fetch_or_store_full_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--url",
                "https://example.com/source",
                "--title",
                "URL Only Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Stable URLs can be provenance only.",
            )
            raw_path = self.wiki_root(repo) / "raw" / "curated" / "url-only-source.md"

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Provenance: https://example.com/source", result.stdout)
            self.assertFalse(raw_path.exists())

    def test_ingest_boundary_rejects_parent_directory_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Curated source note.",
                "--title",
                "Boundary Source",
                "--target-page",
                "../outside",
                "--key-idea",
                "Outside pages must be rejected.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("target must stay inside Wiki", output)

    def test_ingest_boundary_rejects_checkpoint_or_full_log_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "ingest",
                "--text",
                "Full log with execution checkpoint and active task state.",
                "--title",
                "Checkpoint Source",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "Checkpoint text must be rejected.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe raw material was not stored.", output)


if __name__ == "__main__":
    unittest.main()
