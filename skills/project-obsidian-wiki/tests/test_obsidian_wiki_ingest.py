from pathlib import Path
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

    def run_helper(self, cwd: Path, *args: str):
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
