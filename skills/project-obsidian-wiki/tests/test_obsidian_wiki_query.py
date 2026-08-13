from pathlib import Path
import hashlib
import re
import json
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "skills" / "project-obsidian-wiki"
HELPER = PACKAGE / "scripts" / "obsidian_wiki.py"
QUERY_EVAL_FIXTURES = PACKAGE / "tests" / "fixtures" / "query-evals"


class ObsidianWikiQueryTests(unittest.TestCase):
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
        return subprocess.run(
            [sys.executable, str(HELPER), *args],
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

    def copy_query_eval_fixture(self, repo: Path, target: str) -> Path:
        destination = self.wiki_root(repo) / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(QUERY_EVAL_FIXTURES / "evidence-page.md", destination)
        return destination

    def test_query_reads_index_first_and_lists_candidate_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "query", "What ideas are tracked?")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"Index: {self.wiki_root(repo).name}/index.md", output)
            self.assertIn("Candidate pages:", output)
            self.assertIn("[[concepts/ideas]]", output)
            self.assertIn("[[overview]]", output)

    def test_query_output_states_wikilink_citation_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "query", "What does the wiki cover?")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("Answer contract:", output)
            self.assertIn(f"Read {self.wiki_root(repo).name}/index.md first.", output)
            self.assertIn("Direct claims require [[wikilink]] citations.", output)
            self.assertIn(
                "Put synthesis or inference under a labeled Inference section.",
                output,
            )

    def test_query_missing_wiki_returns_operational_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "query", "What does the wiki cover?")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn(
                f"No {self.wiki_root(repo).name} directory found in the resolved Git root.",
                output,
            )

    def test_query_missing_index_returns_operational_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            (self.wiki_root(repo) / "index.md").unlink()

            result = self.run_helper(repo, "query", "What does the wiki cover?")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn(
                f"No {self.wiki_root(repo).name}/index.md found in the resolved Git root.",
                output,
            )

    def test_query_helper_does_not_emit_final_answer_label(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "query", "What does the wiki cover?")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertNotIn("Answer:", output)
            self.assertNotIn("Final answer:", output)
            self.assertNotIn("Final Answer:", output)

    def test_query_appends_log_entry_with_date_summary_pages_and_key_insight(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "query",
                "What ideas are tracked?",
                "--consulted",
                "concepts/ideas",
                "--key-insight",
                "Ideas are tracked in the Obsidian wiki.",
            )
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("] query | What ideas are tracked?", log_text)
            self.assertIn("Pages consulted: [[concepts/ideas]]", log_text)
            self.assertIn("Key insight: Ideas are tracked in the Obsidian wiki.", log_text)

    def test_query_not_covered_log_lists_consulted_pages_and_source_suggestion(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "query",
                "What does the wiki know about billing?",
                "--consulted",
                "concepts/ideas",
                "--not-covered",
                "--suggest-source",
                "architecture note",
            )
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("query | not-covered: What does the wiki know about billing?", log_text)
            self.assertIn("Pages consulted: [[concepts/ideas]]", log_text)
            self.assertIn("not currently cover", log_text)
            self.assertIn("architecture note", log_text)

    def test_query_log_does_not_store_full_answer_transcript(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            transcript = "\n\n".join(
                [
                    "This is the concise finding.",
                    "Full answer transcript with many details should not be stored.",
                    "Another paragraph that should be collapsed into bounded log text.",
                ]
            )

            result = self.run_helper(
                repo,
                "query",
                "Summarize ideas",
                "--consulted",
                "concepts/ideas",
                "--key-insight",
                transcript,
            )
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertNotIn("\n\nFull answer transcript", log_text)
            self.assertIn("- Key insight: This is the concise finding.", log_text)

    def test_query_log_normalizes_consulted_pages_to_wikilinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "query",
                "What ideas are tracked?",
                "--consulted",
                "[[concepts/ideas.md]]",
                "--key-insight",
                "Ideas are tracked in the Obsidian wiki.",
            )
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Pages consulted: [[concepts/ideas]]", log_text)

    def test_query_log_rejects_secret_like_key_insight(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            log_path = self.wiki_root(repo) / "log.md"
            before = log_path.read_text(encoding="utf-8")

            result = self.run_helper(
                repo,
                "query",
                "What ideas are tracked?",
                "--consulted",
                "concepts/ideas",
                "--key-insight",
                "DATABASE_PASSWORD=super-secret-value",
            )
            output = result.stdout + result.stderr
            after = log_path.read_text(encoding="utf-8")

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe wiki content was not stored.", output)
            self.assertIn("key insight contains secret-looking material", output)
            self.assertEqual(before, after)

    def test_query_log_rejects_secret_like_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            log_path = self.wiki_root(repo) / "log.md"
            before = log_path.read_text(encoding="utf-8")

            result = self.run_helper(
                repo,
                "query",
                "DATABASE_PASSWORD=super-secret-value",
                "--consulted",
                "concepts/ideas",
                "--key-insight",
                "Safe insight.",
            )
            output = result.stdout + result.stderr
            after = log_path.read_text(encoding="utf-8")

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Unsafe wiki content was not stored.", output)
            self.assertIn("query title contains secret-looking material", output)
            self.assertEqual(before, after)

    def test_query_rejects_symlinked_log_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            log_path = self.wiki_root(repo) / "log.md"
            outside_log = repo / "outside-log.md"
            outside_log.write_text("outside\n", encoding="utf-8")
            log_path.unlink()
            self.symlink_or_skip(log_path, outside_log)

            result = self.run_helper(
                repo,
                "query",
                "What ideas are tracked?",
                "--consulted",
                "concepts/ideas",
                "--key-insight",
                "Safe insight.",
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("write target must stay inside Wiki", output)
            self.assertEqual("outside\n", outside_log.read_text(encoding="utf-8"))

    def test_seeded_query_fixture_supports_cited_answer_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            (self.wiki_root(repo) / "concepts" / "ideas.md").write_text(
                "# Ideas\n\nIdeas are tracked in the Obsidian wiki.\n",
                encoding="utf-8",
            )
            overview = self.wiki_root(repo) / "overview.md"
            overview.write_text(
                overview.read_text(encoding="utf-8")
                + "\nRelated evidence lives in [[concepts/ideas]].\n",
                encoding="utf-8",
            )

            result = self.run_helper(
                repo,
                "query",
                "What does the Obsidian wiki know about ideas?",
            )
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("[[concepts/ideas]]", output)
            self.assertIn("Direct claims require [[wikilink]] citations.", output)
            self.assertNotIn("Final answer:", output)

    def test_seeded_query_fixture_appends_log_after_answer(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "query",
                "What does the Obsidian wiki know about ideas?",
                "--consulted",
                "concepts/ideas",
                "--key-insight",
                "Ideas are tracked in the Obsidian wiki.",
            )
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Pages consulted: [[concepts/ideas]]", log_text)
            self.assertIn("Key insight: Ideas are tracked in the Obsidian wiki.", log_text)

    def test_seeded_query_not_covered_fixture_lists_pages_and_suggestion(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "query",
                "What does the Obsidian wiki know about billing?",
                "--consulted",
                "concepts/ideas",
                "--not-covered",
                "--suggest-source",
                "billing architecture note",
            )
            output = result.stdout + result.stderr
            log_text = (self.wiki_root(repo) / "log.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, output)
            self.assertIn("Not-covered template:", output)
            self.assertIn("Pages consulted: [[concepts/ideas]]", log_text)
            self.assertIn("billing architecture note", log_text)

    def test_seeded_query_json_packet_is_parseable(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(
                repo,
                "query",
                "What does the Obsidian wiki know about ideas?",
                "--json",
            )
            payload = json.loads(result.stdout)

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(f"{self.wiki_root(repo).name}/index.md", payload["index_path"])
            self.assertIn("[[concepts/ideas]]", payload["candidate_pages"])
            self.assertIn(
                "Direct claims require [[wikilink]] citations.",
                payload["answer_contract"],
            )
            self.assertEqual(
                {
                    "question",
                    "index_path",
                    "candidate_pages",
                    "answer_contract",
                    "not_covered_template",
                },
                set(payload),
            )

            text_result = self.run_helper(
                repo,
                "query",
                "What does the Obsidian wiki know about ideas?",
            )
            self.assertEqual(0, text_result.returncode, text_result.stdout + text_result.stderr)
            self.assertNotIn("Evidence packet:", text_result.stdout)

    def test_query_evidence_json_describes_exact_consulted_page_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            page = self.copy_query_eval_fixture(repo, "concepts/evidence.md")
            raw_bytes = (
                b"---\r\n"
                b"type: concept\r\n"
                b"date_updated: 2026-08-12\r\n"
                b"---\r\n\r\n"
                b"# Evidence\r\n"
            )
            page.write_bytes(raw_bytes)

            result = self.run_helper(
                repo,
                "query",
                "What evidence exists?",
                "--json",
                "--evidence",
                "--consulted",
                "concepts/evidence#Identity|Evidence page",
                "--consulted",
                "[[concepts/evidence.md|Duplicate]]",
            )
            payload = json.loads(result.stdout)

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(
                {
                    "pages": [
                        {
                            "path": f"{self.wiki_root(repo).name}/concepts/evidence.md",
                            "wikilink": "[[concepts/evidence]]",
                            "sha256": hashlib.sha256(raw_bytes).hexdigest(),
                            "date_updated": "2026-08-12",
                        }
                    ]
                },
                payload["evidence_packet"],
            )

    def test_query_evidence_empty_packet_and_text_section_are_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki_root = self.wiki_root(repo)
            before = {
                path.relative_to(wiki_root).as_posix(): path.read_bytes()
                for path in wiki_root.rglob("*")
                if path.is_file()
            }

            json_result = self.run_helper(
                repo, "query", "What evidence exists?", "--json", "--evidence"
            )
            text_result = self.run_helper(repo, "query", "What evidence exists?", "--evidence")
            after = {
                path.relative_to(wiki_root).as_posix(): path.read_bytes()
                for path in wiki_root.rglob("*")
                if path.is_file()
            }

            self.assertEqual(0, json_result.returncode, json_result.stdout + json_result.stderr)
            self.assertEqual([], json.loads(json_result.stdout)["evidence_packet"]["pages"])
            self.assertEqual(0, text_result.returncode, text_result.stdout + text_result.stderr)
            self.assertIn("Evidence packet:", text_result.stdout)
            self.assertEqual(before, after)

    def test_query_evidence_valid_history_preserves_existing_log_behavior(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            self.copy_query_eval_fixture(repo, "concepts/evidence.md")
            log_path = self.wiki_root(repo) / "log.md"
            before = log_path.read_bytes()

            result = self.run_helper(
                repo,
                "query",
                "What evidence exists?",
                "--json",
                "--evidence",
                "--consulted",
                "[[concepts/evidence#Identity|Evidence page]]",
                "--key-insight",
                "Evidence is recorded in the consulted page.",
            )
            payload = json.loads(result.stdout)
            after = log_path.read_bytes()

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("[[concepts/evidence]]", payload["evidence_packet"]["pages"][0]["wikilink"])
            self.assertNotEqual(before, after)
            self.assertIn("Pages consulted: [[concepts/evidence]]", after.decode("utf-8"))

    def test_query_evidence_invalid_targets_refuse_before_history_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki_root = self.wiki_root(repo)
            log_path = wiki_root / "log.md"
            notes_path = wiki_root / "concepts" / "notes.txt.md"
            notes_path.write_text("# Notes\n", encoding="utf-8")
            before = {
                path.relative_to(wiki_root).as_posix(): path.read_bytes()
                for path in wiki_root.rglob("*")
                if path.is_file()
            }

            for target in (
                "[[concepts/ideas",
                "concepts/ideas#",
                "concepts/ideas|",
                "concepts/ideas#one#two",
                "../outside",
                "concepts/notes.txt",
                "concepts/missing",
            ):
                result = self.run_helper(
                    repo,
                    "query",
                    "What evidence exists?",
                    "--json",
                    "--evidence",
                    "--consulted",
                    target,
                    "--key-insight",
                    "Safe insight.",
                )
                self.assertEqual(2, result.returncode, target + result.stdout + result.stderr)
                self.assertNotIn('"evidence_packet"', result.stdout, target)
                self.assertEqual(before, {
                    path.relative_to(wiki_root).as_posix(): path.read_bytes()
                    for path in wiki_root.rglob("*")
                    if path.is_file()
                })

            self.assertNotIn("Safe insight.", log_path.read_text(encoding="utf-8"))

    def test_query_evidence_rejects_symlinked_file_or_parent_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki_root = self.wiki_root(repo)
            outside = repo / "outside.md"
            outside.write_text("# Outside\n", encoding="utf-8")
            leaf_link = wiki_root / "concepts" / "linked.md"
            self.symlink_or_skip(leaf_link, outside)

            result = self.run_helper(
                repo, "query", "What evidence exists?", "--evidence", "--consulted", "concepts/linked"
            )
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)

            leaf_link.unlink()
            linked_directory = wiki_root / "entities" / "linked"
            self.symlink_or_skip(linked_directory, wiki_root / "concepts", target_is_directory=True)
            result = self.run_helper(
                repo, "query", "What evidence exists?", "--evidence", "--consulted", "entities/linked/ideas"
            )
            self.assertEqual(2, result.returncode, result.stdout + result.stderr)

    def test_query_evidence_date_updated_uses_narrow_frontmatter_rule(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            page = self.copy_query_eval_fixture(repo, "concepts/evidence.md")

            for content in (
                "---\n date_updated: 2026-08-12\n---\n",
                "---\ndate_updated:\ndate_updated: 2026-08-12\n---\n",
                "---\ndate_updated: 2026-08-12\n--- trailing\n",
                "no frontmatter\n",
            ):
                page.write_text(content, encoding="utf-8")
                result = self.run_helper(
                    repo, "query", "What evidence exists?", "--json", "--evidence", "--consulted", "concepts/evidence"
                )
                payload = json.loads(result.stdout)
                self.assertEqual(0, result.returncode, result.stdout + result.stderr)
                self.assertIsNone(payload["evidence_packet"]["pages"][0]["date_updated"])


if __name__ == "__main__":
    unittest.main()
