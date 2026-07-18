from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "skills" / "project-obsidian-wiki"
HELPER = PACKAGE / "scripts" / "obsidian_wiki.py"
ROOT_AGENTS_START_MARKER = "<!-- PROJECT-OBSIDIAN-WIKI:START -->"
ROOT_AGENTS_END_MARKER = "<!-- PROJECT-OBSIDIAN-WIKI:END -->"
ROOT_AGENTS_MANAGED_SECTION = """<!-- PROJECT-OBSIDIAN-WIKI:START -->
## Project Obsidian Wiki

Before answering from or changing the generated wiki, read `Wiki/index.md` first, then only task-relevant linked pages.

Raw sources outside `Wiki/` are immutable. Read them when ingesting, but do not modify them as part of wiki maintenance.

Codex owns generated files under `Wiki/`: source summaries, entity pages, concept pages, synthesis pages, `overview.md`, `index.md`, and `log.md`.

Every wiki mutation must update `Wiki/index.md` when page coverage changes and append a concise entry to `Wiki/log.md`.

Use Obsidian wikilinks heavily. Every generated page should include `type:`, `tags:`, and `date_updated:` frontmatter.

Keep source summaries factual. Put interpretation, contradictions, and cross-source reasoning in concept or synthesis pages.

For live Obsidian source discovery and reads, use the global Obsidian skills (`obsidian-vault` and `obsidian-note`), but write generated wiki updates only to this repository's `Wiki/` directory.
<!-- PROJECT-OBSIDIAN-WIKI:END -->
"""


class ObsidianWikiInitTests(unittest.TestCase):
    def wiki_root(self, repo: Path) -> Path:
        slug = re.sub(r"[^a-z0-9]+", "-", repo.name.lower()).strip("-")
        return repo / f"{slug or 'project'}-llm-wki"

    def managed_section(self, repo: Path) -> str:
        return ROOT_AGENTS_MANAGED_SECTION.replace(
            "Wiki/", f"{self.wiki_root(repo).name}/"
        )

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

    def git_status_short(self, repo: Path):
        return subprocess.run(
            ["git", "status", "--short"],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )

    def marker_external_bytes(self, content: bytes) -> bytes:
        start_marker = ROOT_AGENTS_START_MARKER.encode("utf-8")
        end_marker = ROOT_AGENTS_END_MARKER.encode("utf-8")
        start = content.index(start_marker)
        end = content.index(end_marker, start) + len(end_marker)
        return content[:start] + content[end:]

    def test_init_creates_root_agents_when_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(
                self.managed_section(repo),
                (repo / "AGENTS.md").read_text(encoding="utf-8"),
            )
            self.assertIn("Root AGENTS.md: created", output)

    def test_quiet_dry_run_suppresses_routine_preview_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "init", "--dry-run", "--quiet")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stdout)

    def test_init_appends_obsidian_wiki_section_without_overwriting_existing_agents(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = textwrap.dedent(
                """\
                # Agent Instructions

                ## Repo-Specific Workflow

                Keep this local deployment rule.
                """
            )
            (repo / "AGENTS.md").write_text(original, encoding="utf-8")

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            updated = (repo / "AGENTS.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, output)
            self.assertTrue(updated.startswith(original), updated)
            self.assertIn(self.managed_section(repo), updated)
            self.assertIn("Root AGENTS.md: updated", output)

    def test_init_appends_to_crlf_agents_without_rewriting_existing_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = (
                b"# Agent Instructions\r\n"
                b"\r\n"
                b"## NotebookLM Second Brain\r\n"
                b"Keep this retrieval rule byte-for-byte.\r\n"
            )
            agents = repo / "AGENTS.md"
            agents.write_bytes(original)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            updated = agents.read_bytes()

            self.assertEqual(0, result.returncode, output)
            self.assertTrue(updated.startswith(original), updated)
            self.assertIn(self.managed_section(repo).encode("utf-8"), updated)
            self.assertIn("Root AGENTS.md: updated", output)

    def test_init_updates_only_marker_bounded_obsidian_wiki_section(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = textwrap.dedent(
                """\
                # Agent Instructions

                Prefix rule stays untouched.

                <!-- PROJECT-OBSIDIAN-WIKI:START -->
                Old wiki instructions that should be replaced.
                <!-- PROJECT-OBSIDIAN-WIKI:END -->

                Suffix rule stays untouched.
                """
            ).encode("utf-8")
            agents = repo / "AGENTS.md"
            agents.write_bytes(original)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            updated = agents.read_bytes()

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(
                self.marker_external_bytes(original),
                self.marker_external_bytes(updated),
            )
            updated_text = updated.decode("utf-8")
            self.assertIn(self.managed_section(repo).rstrip("\n"), updated_text)
            self.assertNotIn("Old wiki instructions", updated_text)
            self.assertIn("Root AGENTS.md: updated", output)

    def test_init_updates_crlf_marker_section_without_mutating_external_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = (
                b"# Agent Instructions\r\n"
                b"\r\n"
                b"Prefix rule stays untouched.\r\n"
                b"\r\n"
                + ROOT_AGENTS_START_MARKER.encode("utf-8")
                + b"\r\n"
                b"Old wiki instructions that should be replaced.\r\n"
                + ROOT_AGENTS_END_MARKER.encode("utf-8")
                + b"\r\n"
                b"\r\n"
                b"Suffix rule stays untouched.\r\n"
            )
            agents = repo / "AGENTS.md"
            agents.write_bytes(original)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            updated = agents.read_bytes()

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(
                self.marker_external_bytes(original),
                self.marker_external_bytes(updated),
            )
            self.assertIn(self.managed_section(repo).rstrip("\n").encode("utf-8"), updated)
            self.assertNotIn(b"Old wiki instructions", updated)
            self.assertIn("Root AGENTS.md: updated", output)

    def test_init_preserves_notebooklm_gsd_and_workflow_sections_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = textwrap.dedent(
                """\
                # Agent Instructions

                ## NotebookLM Second Brain

                Keep this NotebookLM retrieval guidance byte-for-byte.

                <!-- PROJECT-OBSIDIAN-WIKI:START -->
                Old managed wiki section.
                <!-- PROJECT-OBSIDIAN-WIKI:END -->

                ## GSD Workflow Enforcement

                Keep this GSD workflow rule byte-for-byte.

                ## Repo-Specific Workflow

                Keep this repo-specific workflow byte-for-byte.
                """
            ).encode("utf-8")
            agents = repo / "AGENTS.md"
            agents.write_bytes(original)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            updated = agents.read_bytes()

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(
                self.marker_external_bytes(original),
                self.marker_external_bytes(updated),
            )
            for section in (
                b"## NotebookLM Second Brain",
                b"## GSD Workflow Enforcement",
                b"## Repo-Specific Workflow",
            ):
                self.assertIn(section, updated)

    def test_dry_run_reports_managed_agents_section_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "init", "--dry-run")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertFalse((self.wiki_root(repo)).exists())
            self.assertFalse((repo / "AGENTS.md").exists())
            self.assertIn("Root AGENTS.md: would create", output)
            self.assertIn("Managed AGENTS.md section:", output)
            self.assertIn(self.managed_section(repo), output)

    def test_init_no_patch_agents_skips_root_agents_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = b"# Agent Instructions\n\nDo not change this file.\n"
            (repo / "AGENTS.md").write_bytes(original)

            result = self.run_helper(repo, "init", "--no-patch-agents")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(original, (repo / "AGENTS.md").read_bytes())
            self.assertTrue((self.wiki_root(repo) / "index.md").is_file())
            self.assertIn("Root AGENTS.md: skipped by --no-patch-agents", output)

    def test_init_rejects_invalid_utf8_root_agents_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = b"\xff\xfeinvalid root agents\n"
            (repo / "AGENTS.md").write_bytes(original)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn(
                "AGENTS.md: expected readable UTF-8, could not patch Project Obsidian Wiki section",
                output,
            )
            self.assertEqual(original, (repo / "AGENTS.md").read_bytes())
            self.assertFalse((self.wiki_root(repo)).exists())

    def test_init_rejects_unmatched_obsidian_wiki_marker_without_writing(self):
        cases = (
            (
                "start",
                f"# Agents\n\n{ROOT_AGENTS_START_MARKER}\nMissing end\n",
                "AGENTS.md: unmatched Project Obsidian Wiki start marker",
            ),
            (
                "end",
                f"# Agents\n\nMissing start\n{ROOT_AGENTS_END_MARKER}\n",
                "AGENTS.md: unmatched Project Obsidian Wiki end marker",
            ),
        )
        for _name, content, expected in cases:
            with self.subTest(marker=_name):
                with tempfile.TemporaryDirectory() as tmp:
                    repo = Path(tmp)
                    self.init_repo(repo)
                    original = content.encode("utf-8")
                    (repo / "AGENTS.md").write_bytes(original)

                    result = self.run_helper(repo, "init")
                    output = result.stdout + result.stderr

                    self.assertEqual(2, result.returncode, output)
                    self.assertIn(expected, output)
                    self.assertEqual(original, (repo / "AGENTS.md").read_bytes())
                    self.assertFalse((self.wiki_root(repo)).exists())

    def test_init_rejects_duplicate_obsidian_wiki_markers_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            original = textwrap.dedent(
                f"""\
                # Agents

                {ROOT_AGENTS_START_MARKER}
                First section.
                {ROOT_AGENTS_END_MARKER}

                {ROOT_AGENTS_START_MARKER}
                Second section.
                {ROOT_AGENTS_END_MARKER}
                """
            ).encode("utf-8")
            (repo / "AGENTS.md").write_bytes(original)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("AGENTS.md: multiple Project Obsidian Wiki marker pairs", output)
            self.assertEqual(original, (repo / "AGENTS.md").read_bytes())
            self.assertFalse((self.wiki_root(repo)).exists())

    def test_init_creates_wiki_at_git_root_from_subdirectory(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "README.md").write_text("# Test Repo\n", encoding="utf-8")
            (repo / "AGENTS.md").write_text("# Agent Instructions\n", encoding="utf-8")
            nested = repo / "nested" / "deeper"
            nested.mkdir(parents=True)

            result = self.run_helper(nested, "init")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            expected_files = [
                f"{self.wiki_root(repo).name}/README.md",
                f"{self.wiki_root(repo).name}/AGENTS.md",
                f"{self.wiki_root(repo).name}/index.md",
                f"{self.wiki_root(repo).name}/log.md",
                f"{self.wiki_root(repo).name}/overview.md",
                f"{self.wiki_root(repo).name}/purpose.md",
                f"{self.wiki_root(repo).name}/concepts/ideas.md",
                f"{self.wiki_root(repo).name}/sources/.gitkeep",
                f"{self.wiki_root(repo).name}/entities/.gitkeep",
                f"{self.wiki_root(repo).name}/concepts/.gitkeep",
                f"{self.wiki_root(repo).name}/synthesis/.gitkeep",
            ]
            for relative_path in expected_files:
                self.assertTrue((repo / relative_path).is_file(), relative_path)
            self.assertFalse((nested / "Wiki").exists())
            self.assertIn("Resolved Git root:", output)
            self.assertIn("Created paths:", output)

    def test_init_rejects_non_git_vault_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            (vault / ".obsidian").mkdir()

            result = self.run_helper(vault, "init")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertFalse((vault / "Wiki").exists())
            self.assertIn("No git repository found for current directory.", output)

    def test_dry_run_reports_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "README.md").write_text("# Test Repo\n", encoding="utf-8")

            result = self.run_helper(repo, "init", "--dry-run")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertFalse((self.wiki_root(repo)).exists())
            self.assertIn("Resolved Git root:", output)
            self.assertIn("Would create paths:", output)
            self.assertIn("Sources found: README.md", output)
            self.assertIn("Skipped sources: AGENTS.md", output)

    def test_conflict_fails_before_partial_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.mkdir()
            (wiki / "sources").write_text("not a directory\n", encoding="utf-8")

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertNotEqual(0, result.returncode)
            self.assertIn(f"{self.wiki_root(repo).name}/sources: expected directory, found file", output)
            self.assertFalse((wiki / "README.md").exists())

    def test_dry_run_conflict_reports_plan_and_conflicts_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.mkdir()
            (wiki / "sources").write_text("not a directory\n", encoding="utf-8")

            result = self.run_helper(repo, "init", "--dry-run")
            output = result.stdout + result.stderr

            self.assertNotEqual(0, result.returncode)
            self.assertIn("Would create paths:", output)
            self.assertIn("Would skip existing paths:", output)
            self.assertIn("Conflicts:", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources: expected directory, found file", output)
            self.assertFalse((wiki / "README.md").exists())

    def test_init_rejects_symlinked_required_paths_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            repo = parent / "repo"
            outside = parent / "outside-wiki"
            repo.mkdir()
            outside.mkdir()
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.symlink_to(outside, target_is_directory=True)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertNotEqual(0, result.returncode)
            self.assertIn("repo-llm-wki: expected real directory, found symlink", output)
            self.assertFalse((outside / "README.md").exists())

    def test_init_rejects_symlinked_wiki_before_reading_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            repo = parent / "repo"
            outside = parent / "outside-wiki"
            repo.mkdir()
            outside.mkdir()
            self.init_repo(repo)
            (outside / "index.md").write_bytes(b"\xff\xfeoutside index\n")
            (self.wiki_root(repo)).symlink_to(outside, target_is_directory=True)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("repo-llm-wki: expected real directory, found symlink", output)
            self.assertNotIn("Traceback", output)

    def test_init_rejects_broken_symlinked_required_file_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            repo = parent / "repo"
            outside_file = parent / "outside-readme.md"
            repo.mkdir()
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.mkdir()
            (wiki / "README.md").symlink_to(outside_file)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertNotEqual(0, result.returncode)
            self.assertIn(f"{self.wiki_root(repo).name}/README.md: expected real file, found symlink", output)
            self.assertFalse(outside_file.exists())

    def test_init_rejects_invalid_existing_index_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.mkdir()
            (wiki / "index.md").write_bytes(b"\xff\xfeinvalid index\n")

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn(
                f"{self.wiki_root(repo).name}/index.md: expected UTF-8 markdown, could not read",
                output,
            )
            self.assertNotIn("Traceback", output)
            self.assertFalse((wiki / "README.md").exists())
            self.assertFalse((wiki / "raw").exists())

    def test_dry_run_rejects_invalid_existing_index_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.mkdir()
            (wiki / "index.md").write_bytes(b"\xff\xfeinvalid index\n")

            result = self.run_helper(repo, "init", "--dry-run")
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("Would create paths:", output)
            self.assertIn(
                f"{self.wiki_root(repo).name}/index.md: expected UTF-8 markdown, could not read",
                output,
            )
            self.assertNotIn("Traceback", output)
            self.assertFalse((wiki / "README.md").exists())

    def test_clean_repo_status_shows_llm_wiki_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            status = self.git_status_short(repo)

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(0, status.returncode, status.stdout + status.stderr)
            self.assertTrue(
                "?? Wiki/" in status.stdout or f"{self.wiki_root(repo).name}/" in status.stdout,
                status.stdout,
            )
            self.assertTrue((self.wiki_root(repo) / "README.md").exists())
            self.assertTrue((self.wiki_root(repo) / "index.md").exists())
            self.assertTrue((self.wiki_root(repo) / "sources").is_dir())
            self.assertTrue((self.wiki_root(repo) / "entities").is_dir())
            self.assertTrue((self.wiki_root(repo) / "concepts" / "ideas.md").exists())
            self.assertTrue((self.wiki_root(repo) / "synthesis").is_dir())
            self.assertTrue((self.wiki_root(repo) / "overview.md").exists())
            self.assertTrue((self.wiki_root(repo) / "purpose.md").exists())

    def test_rerun_preserves_existing_files_and_reports_missing_index_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            first = self.run_helper(repo, "init")
            first_output = first.stdout + first.stderr
            self.assertEqual(0, first.returncode, first_output)

            index = self.wiki_root(repo) / "index.md"
            overview = self.wiki_root(repo) / "overview.md"
            index.write_text("# Custom Index\n\nSentinel\n", encoding="utf-8")
            overview.write_text("# Custom Overview\n\nSentinel\n", encoding="utf-8")

            rerun = self.run_helper(repo, "init")
            output = rerun.stdout + rerun.stderr

            self.assertEqual(0, rerun.returncode, output)
            self.assertIn("Sentinel", index.read_text(encoding="utf-8"))
            self.assertIn("Sentinel", overview.read_text(encoding="utf-8"))
            self.assertIn("Skipped existing paths:", output)
            self.assertIn("Added index links:", output)
            self.assertIn("[[purpose]]", output)
            self.assertIn("Missing recommended index links:", output)
            self.assertIn("[[concepts/ideas]]", output)
            self.assertIn("[[overview]]", output)
            self.assertIn("- Purpose: [[purpose]]", index.read_text(encoding="utf-8"))

    def test_init_creates_inert_index_linked_purpose_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            wiki = self.wiki_root(repo)
            purpose = (wiki / "purpose.md").read_text(encoding="utf-8")
            index = (wiki / "index.md").read_text(encoding="utf-8")

            self.assertEqual(0, result.returncode, output)
            self.assertIn("type: wiki-purpose", purpose)
            self.assertIn("intentionally inert", purpose)
            self.assertIn(
                "no helper command treats it as an analysis or apply input", purpose
            )
            self.assertIn("[[purpose]]", index)

    def test_legacy_init_creates_purpose_without_rewriting_existing_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            wiki = self.wiki_root(repo)
            wiki.mkdir()
            original_index = "# Legacy Index\n\nKeep this content unchanged.\n"
            (wiki / "index.md").write_text(original_index, encoding="utf-8")

            result = self.run_helper(repo, "init", "--no-patch-agents")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            updated_index = (wiki / "index.md").read_text(encoding="utf-8")
            self.assertTrue(updated_index.startswith(original_index), updated_index)
            self.assertIn("- Purpose: [[purpose]]", updated_index)
            self.assertTrue((wiki / "purpose.md").is_file())
            self.assertIn("Added index links:", output)
            self.assertIn("[[purpose]]", output)

    def test_legacy_read_only_lint_does_not_create_or_rewrite_purpose_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            initialized = self.run_helper(repo, "init")
            self.assertEqual(0, initialized.returncode, initialized.stdout + initialized.stderr)
            wiki = self.wiki_root(repo)
            purpose = wiki / "purpose.md"
            purpose.unlink()
            index = wiki / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace(
                    "- Purpose: [[purpose]]\n", ""
                ),
                encoding="utf-8",
            )
            before = {
                path.relative_to(wiki).as_posix(): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file() and not path.is_symlink()
            }

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr
            after = {
                path.relative_to(wiki).as_posix(): path.read_bytes()
                for path in wiki.rglob("*")
                if path.is_file() and not path.is_symlink()
            }

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(before, after)
            self.assertNotIn("purpose.md", after)
            self.assertIn("missing_purpose_page", output)
            self.assertIn("Run obsidian-wiki init", output)

    def test_lint_reports_missing_purpose_index_link_without_rewriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            initialized = self.run_helper(repo, "init")
            self.assertEqual(0, initialized.returncode, initialized.stdout + initialized.stderr)
            wiki = self.wiki_root(repo)
            index = wiki / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace(
                    "- Purpose: [[purpose]]\n", ""
                ),
                encoding="utf-8",
            )
            before = index.read_bytes()

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertEqual(before, index.read_bytes())
            self.assertIn("missing_purpose_index_link", output)
            self.assertIn("Add - Purpose: [[purpose]]", output)

    def test_repo_overview_uses_only_readme_and_agents(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)
            (repo / "README.md").write_text("# Test Repo\n", encoding="utf-8")
            (repo / "AGENTS.md").write_text("# Agent Instructions\n", encoding="utf-8")
            (repo / "package.json").write_text("{}\n", encoding="utf-8")
            (repo / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
            (repo / "go.mod").write_text("module example.com/test\n", encoding="utf-8")
            (repo / "Cargo.toml").write_text("[package]\n", encoding="utf-8")

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr
            overview = self.wiki_root(repo) / "overview.md"

            self.assertEqual(0, result.returncode, output)
            overview_text = overview.read_text(encoding="utf-8")
            self.assertIn("Sources found: README.md, AGENTS.md", overview_text)
            self.assertNotIn("package.json", overview_text)
            self.assertNotIn("pyproject.toml", overview_text)
            self.assertNotIn("go.mod", overview_text)
            self.assertNotIn("Cargo.toml", overview_text)

    def test_generated_templates_and_ideas_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_repo(repo)

            result = self.run_helper(repo, "init")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            readme = (self.wiki_root(repo) / "README.md").read_text(encoding="utf-8")
            agents = (self.wiki_root(repo) / "AGENTS.md").read_text(encoding="utf-8")
            ideas = (self.wiki_root(repo) / "concepts" / "ideas.md").read_text(
                encoding="utf-8"
            )

            self.assertIn(
                f"Raw sources outside `{self.wiki_root(repo).name}/` are authoritative",
                readme,
            )
            self.assertIn("Use the global Obsidian skills", agents)
            self.assertIn("type: concept", ideas)
            self.assertIn("Use this page for durable ideas", ideas)
            self.assertIn("[[overview]]", ideas)


if __name__ == "__main__":
    unittest.main()
