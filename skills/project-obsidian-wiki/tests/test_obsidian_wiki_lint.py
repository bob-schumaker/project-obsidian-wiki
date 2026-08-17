from pathlib import Path
import re
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "skills" / "project-obsidian-wiki"
HELPER = PACKAGE / "scripts" / "obsidian_wiki.py"


class ObsidianWikiLintTests(unittest.TestCase):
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

    def init_wiki(self, repo: Path):
        self.init_repo(repo)
        result = self.run_helper(repo, "init")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    def snapshot_wiki_files(self, repo: Path):
        wiki_root = self.wiki_root(repo)
        snapshot = {}
        for path in sorted(wiki_root.rglob("*")):
            if path.is_symlink() or not path.is_file():
                continue
            snapshot[path.relative_to(repo).as_posix()] = path.read_bytes()
        return snapshot

    def load_helper_module(self):
        spec = importlib.util.spec_from_file_location("obsidian_wiki_under_test", HELPER)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_lint_clean_initialized_wiki_reports_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_lint_accepts_complete_v1_quality_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            concept = self.wiki_root(repo) / "concepts" / "quality.md"
            concept.write_text(
                "\n".join(
                    [
                        "---",
                        "type: concept",
                        "quality_contract: v1",
                        "confidence: medium",
                        "human_reviewed: false",
                        "---",
                        "",
                        "# Quality",
                        "",
                        "## Counter-arguments",
                        "",
                        "No counter-evidence is currently recorded.",
                        "",
                        "## Data gaps",
                        "",
                        "No known gaps are currently recorded.",
                        "",
                    ]
                ),
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            codes = {finding["code"] for finding in payload["findings"]}
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertNotIn("invalid_quality_metadata", codes)
            self.assertNotIn("missing_counter_arguments", codes)
            self.assertNotIn("missing_data_gaps", codes)

    def test_lint_warns_for_invalid_v1_metadata_and_missing_quality_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            synthesis = self.wiki_root(repo) / "synthesis" / "quality.md"
            synthesis.write_text(
                "---\ntype: synthesis\nquality_contract: v1\nconfidence: unsupported\n---\n\n# Quality\n\n## Counter-arguments\n",
                encoding="utf-8",
            )
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n- [[synthesis/quality]]\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            codes = {
                finding["code"]
                for finding in payload["findings"]
                if finding["path"].endswith("/synthesis/quality.md")
            }
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(
                {
                    "invalid_quality_metadata",
                    "missing_data_gaps",
                },
                codes,
            )

    def test_lint_ignores_legacy_and_non_interpretive_v1_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = self.wiki_root(repo) / "sources" / "quality.md"
            source.write_text(
                "---\ntype: source\nquality_contract: v1\nconfidence: high\nhuman_reviewed: true\n---\n\n# Source\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            source_codes = {
                finding["code"]
                for finding in payload["findings"]
                if finding["path"].endswith("/sources/quality.md")
            }
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertNotIn("missing_counter_arguments", source_codes)
            self.assertNotIn("missing_data_gaps", source_codes)

    def test_lint_reports_orphan_pages_but_counts_index_inbound_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            orphan = self.wiki_root(repo) / "concepts" / "orphan.md"
            linked = self.wiki_root(repo) / "concepts" / "linked.md"
            orphan.write_text("# Orphan\n", encoding="utf-8")
            linked.write_text("# Linked\n", encoding="utf-8")
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n- [[concepts/linked]]\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            orphan_paths = {
                finding["path"]
                for finding in payload["findings"]
                if finding["code"] == "orphan_wiki_page"
            }
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn(
                f"{self.wiki_root(repo).name}/concepts/orphan.md", orphan_paths
            )
            self.assertNotIn(
                f"{self.wiki_root(repo).name}/concepts/linked.md", orphan_paths
            )

    def test_lint_reports_exact_normalized_duplicate_page_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            entities = self.wiki_root(repo) / "entities"
            concepts = self.wiki_root(repo) / "concepts"
            (entities / "Case Study.md").write_text("# Entity\n", encoding="utf-8")
            (concepts / "case   study.md").write_text("# Concept\n", encoding="utf-8")
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            duplicate_paths = {
                finding["path"]
                for finding in payload["findings"]
                if finding["code"] == "possible_duplicate_page_name"
            }
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual(
                {
                    f"{self.wiki_root(repo).name}/entities/Case Study.md",
                    f"{self.wiki_root(repo).name}/concepts/case   study.md",
                },
                duplicate_paths,
            )

    def test_lint_blocks_incomplete_ingest_transaction(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            transaction = self.wiki_root(repo) / "synthesis" / ".ingest-transaction"
            transaction.mkdir()
            (transaction / "journal.json").write_text("{}", encoding="utf-8")
            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr
            self.assertEqual(1, result.returncode, output)
            self.assertIn("incomplete_ingest_transaction", output)

    def test_quiet_lint_suppresses_clean_success_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "lint", "--quiet")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stdout)

    def test_lint_warns_when_sources_outgrow_durable_concepts(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            sources = self.wiki_root(repo) / "sources"
            for index in range(3):
                (sources / f"source-{index}.md").write_text("# Source\n", encoding="utf-8")

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("concept_induction_needed", output)

    def test_lint_reports_broken_obsidian_wikilink_as_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8") + "\nSee [[missing-page]].\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(1, result.returncode, output)
            self.assertIn("severity: error", output)
            self.assertIn("code: broken_wikilink", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/ideas.md", output)
            self.assertIn("missing-page", output)

    def test_lint_text_output_includes_fixed_finding_fields(self):
        helper = self.load_helper_module()
        self.assertTrue(hasattr(helper, "render_text_findings"))

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8") + "\nSee [[missing-page]].\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr
            stripped_lines = [line.strip() for line in output.splitlines()]

            self.assertEqual(1, result.returncode, output)
            for label in (
                "severity:",
                "code:",
                "path:",
                "message:",
                "remediation:",
            ):
                self.assertTrue(
                    any(line.startswith(label) for line in stripped_lines), output
                )

    def test_lint_json_output_uses_fixed_finding_fields(self):
        helper = self.load_helper_module()
        self.assertTrue(hasattr(helper, "render_json_findings"))

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8") + "\nSee [[missing-page]].\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)

            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stderr)
            self.assertEqual(["findings"], list(payload.keys()))
            self.assertTrue(payload["findings"])
            self.assertEqual(
                {"severity", "code", "path", "message", "remediation"},
                set(payload["findings"][0].keys()),
            )
            self.assertEqual("error", payload["findings"][0]["severity"])

    def test_lint_json_success_outputs_empty_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stderr)
            self.assertEqual({"findings": []}, payload)

    def test_lint_exit_code_is_one_only_when_error_exists(self):
        helper = self.load_helper_module()

        self.assertEqual(0, helper.lint_exit_code([]))
        self.assertEqual(
            0,
            helper.lint_exit_code(
                [
                    helper.make_finding(
                        "warning",
                        "missing_index_entry",
                        f"{helper.WIKI_ROOT}/concepts/ideas.md",
                        "Main wiki page is not linked from Wiki/index.md.",
                        "Add [[concepts/ideas]] to Wiki/index.md.",
                    )
                ]
            ),
        )
        self.assertEqual(
            1,
            helper.lint_exit_code(
                [
                    helper.make_finding(
                        "error",
                        "broken_wikilink",
                        f"{helper.WIKI_ROOT}/concepts/ideas.md",
                        "Wikilink points to missing page.",
                        "Create the page or update the wikilink.",
                    )
                ]
            ),
        )

    def test_lint_supports_alias_heading_and_md_wikilink_forms(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            overview = self.wiki_root(repo) / "overview.md"
            overview.write_text(
                "\n".join(
                    [
                        overview.read_text(encoding="utf-8"),
                        "Valid aliases: [[concepts/ideas|Ideas]]",
                        "Valid headings: [[concepts/ideas#Related links]]",
                        "Valid explicit suffix: [[concepts/ideas.md]]",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_lint_supports_dotted_markdown_page_wikilinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            dotted = self.wiki_root(repo) / "concepts" / "api.v2.md"
            dotted.write_text("# API v2\n", encoding="utf-8")
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n- API v2: [[concepts/api.v2]]\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_lint_accepts_canonical_typed_relations_and_counts_orphan_inbound(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            source = wiki / "sources" / "evidence.md"
            older = wiki / "concepts" / "older.md"
            newer = wiki / "concepts" / "newer.md"
            source.write_text("# Evidence\n", encoding="utf-8")
            older.write_text("# Older\n", encoding="utf-8")
            newer.write_text(
                "# Newer\n\n## Relations\n\n- derived_from::[[sources/evidence]]\n- supersedes::[[concepts/older]]\n",
                encoding="utf-8",
            )
            index = wiki / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n- [[concepts/newer]]\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            codes = {finding["code"] for finding in payload["findings"]}

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertFalse(codes & {
                "malformed_typed_relation",
                "unsupported_relation_target",
                "missing_relation_target",
                "orphan_wiki_page",
            })

    def test_lint_typed_relation_parser_boundaries_and_source_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            concept = wiki / "concepts" / "relations.md"
            source = wiki / "sources" / "source.md"
            source.write_text(
                "# Source\n\n## Relations\n\n- not_a_predicate::[[missing]]\n",
                encoding="utf-8",
            )
            concept.write_text(
                "\n".join(
                    [
                        "# Relations",
                        "",
                        "## Relations",
                        "",
                        "    - derived_from::[[missing-indented]]",
                        "* derived_from::[[missing-asterisk]]",
                        "Prose is ignored.",
                        "### Nested heading",
                        "> - derived_from::[[missing-quote]]",
                        "```markdown",
                        "- derived_from::[[missing-fence]]",
                        "```",
                        "- unsupported::[[missing-predicate]]",
                        "",
                        "## Elsewhere",
                        "- derived_from::[[missing-after]]",
                        "",
                        "## Relations",
                    ]
                ),
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            typed = [
                finding for finding in payload["findings"]
                if finding["code"] == "malformed_typed_relation"
            ]

            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertEqual(4, len(typed), payload)
            self.assertTrue(all("Line " in finding["message"] for finding in typed))
            self.assertNotIn("source.md", {finding["path"] for finding in typed})

    def test_lint_typed_relation_target_failures_preserve_broken_wikilinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            concept = wiki / "concepts" / "relations.md"
            entity = wiki / "entities" / "person.md"
            evidence = wiki / "sources" / "evidence.md"
            entity.write_text("# Person\n", encoding="utf-8")
            evidence.write_text("# Evidence\n", encoding="utf-8")
            concept.write_text(
                "\n".join(
                    [
                        "# Relations",
                        "",
                        "## Relations",
                        "- derived_from::[[missing]]",
                        "- derived_from::[[sources/evidence|Alias]]",
                        "- derived_from::[[sources/evidence#Heading]]",
                        "- derived_from::[[sources/evidence^block]]",
                        "- supersedes::[[entities/person]]",
                        "- derived_from::![[sources/evidence]]",
                    ]
                ),
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            codes = [finding["code"] for finding in payload["findings"]]

            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertIn("broken_wikilink", codes)
            self.assertIn("missing_relation_target", codes)
            self.assertEqual(5, codes.count("unsupported_relation_target"), payload)

    def test_lint_typed_relation_supersedes_topology_is_advisory(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            wiki = self.wiki_root(repo)
            for name, target in {
                "a": "b",
                "b": "c",
                "c": "a",
                "d": "older",
                "older": "older",
            }.items():
                (wiki / "concepts" / f"{name}.md").write_text(
                    f"# {name}\n\n## Relations\n- supersedes::[[concepts/{target}]]\n",
                    encoding="utf-8",
                )
            (wiki / "concepts" / "e.md").write_text(
                "# e\n\n## Relations\n- supersedes::[[concepts/older]]\n- supersedes::[[concepts/older]]\n",
                encoding="utf-8",
            )
            result = self.run_helper(repo, "lint", "--json")
            payload = json.loads(result.stdout)
            codes = {finding["code"] for finding in payload["findings"]}

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertTrue({
                "supersedes_self_link",
                "supersedes_cycle",
                "multiple_superseders",
            } <= codes, payload)
            self.assertEqual(
                2,
                sum(
                    finding["code"] == "multiple_superseders"
                    for finding in payload["findings"]
                ),
                payload,
            )

    def test_lint_rejects_parent_directory_wikilink_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            (repo / "outside.md").write_text("# Outside\n", encoding="utf-8")
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8") + "\nEscape: [[../outside]].\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(1, result.returncode, output)
            self.assertIn("code: broken_wikilink", output)
            self.assertIn("../outside", output)
            self.assertIn("stay inside Wiki", output)

    def test_lint_does_not_follow_symlinked_wiki_file_outside_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            repo = parent / "repo"
            outside = parent / "outside.md"
            repo.mkdir()
            self.init_wiki(repo)
            outside.write_text("This escaped page has [[missing-page]].\n", encoding="utf-8")
            symlink = self.wiki_root(repo) / "concepts" / "escaped.md"
            symlink.symlink_to(outside)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing-page", output)

    def test_lint_reports_unreadable_wiki_file_as_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            locked = self.wiki_root(repo) / "concepts" / "locked.md"
            locked.write_text("[[concepts/ideas]]\n", encoding="utf-8")
            locked.chmod(0)
            try:
                result = self.run_helper(repo, "lint")
            finally:
                locked.chmod(0o644)
            output = result.stdout + result.stderr

            self.assertEqual(1, result.returncode, output)
            self.assertIn("severity: error", output)
            self.assertIn("code: unreadable_wiki_file", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/locked.md", output)
            self.assertNotIn("Traceback", output)

    def test_lint_reports_unreadable_markdown_file_once_without_index_noise(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            locked = self.wiki_root(repo) / "concepts" / "locked.md"
            locked.write_text("[[concepts/ideas]]\n", encoding="utf-8")
            locked.chmod(0)
            try:
                result = self.run_helper(repo, "lint", "--json")
            finally:
                locked.chmod(0o644)
            payload = json.loads(result.stdout)
            locked_findings = [
                finding
                for finding in payload["findings"]
                if finding["path"] == f"{self.wiki_root(repo).name}/concepts/locked.md"
            ]

            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stderr)
            self.assertEqual(1, len(locked_findings), payload)
            self.assertEqual("unreadable_wiki_file", locked_findings[0]["code"])
            self.assertNotIn(
                "missing_index_entry",
                {finding["code"] for finding in payload["findings"]},
            )

    def test_lint_reports_unreadable_index_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            index = self.wiki_root(repo) / "index.md"
            index.chmod(0)
            try:
                result = self.run_helper(repo, "lint", "--json")
            finally:
                index.chmod(0o644)
            payload = json.loads(result.stdout)
            index_findings = [
                finding
                for finding in payload["findings"]
                if finding["path"] == f"{self.wiki_root(repo).name}/index.md"
            ]

            self.assertEqual(1, result.returncode, result.stdout + result.stderr)
            self.assertEqual("", result.stderr)
            self.assertEqual(1, len(index_findings), payload)
            self.assertEqual("unreadable_wiki_file", index_findings[0]["code"])

    def test_lint_ignores_general_markdown_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8") + "\nNot checked: [Missing](missing.md).\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_lint_reports_missing_index_entry_as_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            glossary = self.wiki_root(repo) / "concepts" / "glossary.md"
            glossary.write_text("# Glossary\n", encoding="utf-8")

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: missing_index_entry", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/glossary.md", output)
            self.assertIn("[[concepts/glossary]]", output)

    def test_missing_index_entry_fixture_covers_test_04(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace(
                    "- Durable ideas: [[concepts/ideas]]\n", ""
                ),
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("missing_index_entry", output)
            self.assertIn("warning", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/ideas.md", output)
            self.assertIn("Main wiki page is not linked from Wiki/index.md.", output)

    def test_lint_reports_missing_source_index_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = self.wiki_root(repo) / "sources" / "source.md"
            source.write_text("# Source\n", encoding="utf-8")

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: missing_index_entry", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/source.md", output)
            self.assertIn("[[sources/source]]", output)

    def test_lint_requires_source_summaries_in_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = self.wiki_root(repo) / "sources" / "source.md"
            source.write_text("# Source\n", encoding="utf-8")

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("missing_index_entry", output)
            self.assertIn("source.md", output)

    def test_lint_does_not_require_outgoing_links_on_topic_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            standalone = self.wiki_root(repo) / "concepts" / "standalone.md"
            standalone.write_text("# Standalone\n\nNo outgoing links.\n", encoding="utf-8")
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n- Standalone: [[concepts/standalone]]\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_lint_reports_oversized_raw_file_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            oversized = self.wiki_root(repo) / "sources" / "large.log"
            oversized.write_text("x" * (100 * 1024 + 1), encoding="utf-8")

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: oversized_raw_file", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/large.log", output)
            self.assertIn("102400 bytes", output)

    def test_lint_does_not_size_check_non_raw_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            large_page = self.wiki_root(repo) / "concepts" / "large.md"
            large_page.write_text("x" * (100 * 1024 + 1), encoding="utf-8")
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8") + "\n- Large: [[concepts/large]]\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("oversized_raw_file", output)

    def test_lint_reports_secret_like_raw_content_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "unsafe.md"
            unsafe.write_text(
                "-----BEGIN OPENSSH PRIVATE KEY-----\nkey-body\n-----END OPENSSH PRIVATE KEY-----\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/unsafe.md", output)
            self.assertIn("redact", output)

    def test_lint_reports_secret_like_non_markdown_raw_file_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "unsafe.env"
            unsafe.write_text(
                "DATABASE_URL=postgres://wiki_user:wiki_pass@example.invalid/db\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/unsafe.env", output)
            self.assertIn("redact", output)

    def test_lint_reports_key_value_secret_in_markdown_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nDo not keep OPENAI_API_KEY=sk-liveexample01234567890 here.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/ideas.md", output)

    def test_lint_reports_key_value_secret_in_non_markdown_raw_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "unsafe.env"
            unsafe.write_text(
                "AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/unsafe.env", output)

    def test_lint_reports_multi_component_env_secret_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "secrets.env"
            unsafe.write_text(
                "\n".join(
                    [
                        "DATABASE_PASSWORD=prod-db-password",
                        "SLACK_BOT_TOKEN=slack-token-test-fixture",
                        "STRIPE_SECRET_KEY=sk_live_12345678901234567890",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/secrets.env", output)

    def test_lint_reports_common_pass_env_secret_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "db.env"
            unsafe.write_text(
                "\n".join(
                    [
                        "DB_PASS=prod-db-password",
                        "PGPASSWORD=prod-pg-password",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/db.env", output)

    def test_lint_reports_bare_github_fine_grained_pat(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "unsafe.log"
            unsafe.write_text(
                "Leaked token: github_pat_1234567890abcdefghijklmnopqrstuvwxyz\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/unsafe.log", output)

    def test_lint_allows_placeholder_multi_component_secret_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            example = self.wiki_root(repo) / "sources" / "placeholders.env"
            example.write_text(
                "\n".join(
                    [
                        "DATABASE_PASSWORD=REDACTED",
                        "SLACK_BOT_TOKEN=changeme",
                        "STRIPE_SECRET_KEY=your-token",
                        "DB_PASS=REDACTED",
                        "PGPASSWORD=changeme",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_lint_allows_placeholder_key_value_secret_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            example = self.wiki_root(repo) / "sources" / "example.env"
            example.write_text("API_KEY=REDACTED\nTOKEN=changeme\n", encoding="utf-8")

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)

    def test_secret_like_raw_file_fixture_covers_test_05(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            unsafe = self.wiki_root(repo) / "sources" / "unsafe.env"
            unsafe.write_text(
                "DATABASE_URL=postgres://wiki_user:wiki_pass@example.invalid/db\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("secret_like_content", output)
            self.assertIn("warning", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/unsafe.env", output)
            self.assertIn("redact", output)

    def test_lint_scans_secret_like_content_outside_raw(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nCredential URL: https://agent:secret@example.invalid/private\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/ideas.md", output)

    def test_lint_default_raw_policy_does_not_trigger_secret_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("secret_like_content", output)

    def test_lint_secret_scan_does_not_follow_symlink_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            repo = parent / "repo"
            repo.mkdir()
            outside = parent / "outside.env"
            outside.write_text(
                "DATABASE_URL=postgres://wiki_user:wiki_pass@example.invalid/db\n",
                encoding="utf-8",
            )
            self.init_wiki(repo)
            symlink = self.wiki_root(repo) / "sources" / "escaped.env"
            symlink.symlink_to(outside)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("secret_like_content", output)

    def test_lint_reports_unreadable_wiki_file_for_all_file_scan(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            locked = self.wiki_root(repo) / "sources" / "locked.env"
            locked.write_text(
                "DATABASE_URL=postgres://user:pass@example.invalid/db\n",
                encoding="utf-8",
            )
            locked.chmod(0)
            try:
                result = self.run_helper(repo, "lint")
            finally:
                locked.chmod(0o644)
            output = result.stdout + result.stderr

            self.assertEqual(1, result.returncode, output)
            self.assertIn("severity: error", output)
            self.assertIn("code: unreadable_wiki_file", output)
            self.assertIn(f"{self.wiki_root(repo).name}/sources/locked.env", output)
            self.assertNotIn("Traceback", output)

    def test_collect_wiki_files_reports_unreadable_directory(self):
        helper = self.load_helper_module()

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            locked_dir = self.wiki_root(repo) / "sources" / "locked-dir"
            locked_dir.mkdir()
            original_iterdir = Path.iterdir

            def fake_iterdir(path):
                if path == locked_dir:
                    raise OSError("permission denied")
                return original_iterdir(path)

            with mock.patch.object(Path, "iterdir", fake_iterdir):
                _files, findings = helper.collect_wiki_files(repo)

            self.assertTrue(
                any(
                    finding["code"] == "unreadable_wiki_directory"
                    for finding in findings
                ),
                findings,
            )

    def test_lint_reports_stale_updated_frontmatter_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                "---\nupdated: 2000-01-01\n---\n"
                + ideas.read_text(encoding="utf-8"),
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: stale_page", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/ideas.md", output)
            self.assertIn("review", output)
            self.assertIn("current repo files", output)

    def test_lint_ignores_pages_without_updated_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("stale_page", output)

    def test_warning_only_secret_and_stale_findings_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                "---\nupdated: 2000-01-01\n---\n"
                + ideas.read_text(encoding="utf-8")
                + "\nCredential URL: https://agent:secret@example.invalid/private\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: secret_like_content", output)
            self.assertIn("code: stale_page", output)

    def test_lint_reports_missing_repo_path_from_inline_code_span(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nImplementation lives in `src/missing.py`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("severity: warning", output)
            self.assertIn("code: missing_repo_path", output)
            self.assertIn(f"{self.wiki_root(repo).name}/concepts/ideas.md", output)
            self.assertIn("src/missing.py", output)

    def test_lint_reports_missing_repo_path_from_fenced_code_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\n```text\nsrc/missing.py\n```\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: missing_repo_path", output)
            self.assertIn("src/missing.py", output)

    def test_lint_reports_missing_repo_path_from_tilde_fenced_code_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\n~~~text\nsrc/missing.py\n~~~\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: missing_repo_path", output)
            self.assertIn("src/missing.py", output)

    def test_lint_keeps_backtick_fence_open_across_tilde_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\n```markdown\n~~~text\nsrc/missing.py\n```\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: missing_repo_path", output)
            self.assertIn("src/missing.py", output)

    def test_lint_keeps_tilde_fence_open_across_backtick_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\n~~~markdown\n```text\nsrc/missing.py\n~~~\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: missing_repo_path", output)
            self.assertIn("src/missing.py", output)

    def test_lint_ignores_repo_path_like_text_in_plain_prose(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nPlain prose mentions src/missing.py as an example.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing_repo_path", output)

    def test_lint_ignores_placeholder_repo_path_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nExamples: `sources/reviewed-ecars-YYYY-MM-DD-to-YYYY-MM-DD.md` and `synthesis/ecar-action-items-NN.md`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing_repo_path", output)

    def test_lint_reports_missing_uppercase_repo_path_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            docs = repo / "docs"
            docs.mkdir()
            (docs / "COMMON.md").write_text("# Common\n", encoding="utf-8")
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nReal paths: `docs/COMMON.md` and `docs/CONNECT.md`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: missing_repo_path", output)
            self.assertIn("docs/CONNECT.md", output)
            self.assertNotIn("docs/COMMON.md", output)

    def test_lint_ignores_outside_repo_path_drift_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nIgnored: `../outside.txt`, `/etc/passwd`, and `~/secret.txt`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing_repo_path", output)

    def test_lint_ignores_outside_repo_paths_in_plain_prose(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nPlain prose can mention /tmp/example.txt or ../outside.txt.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing_repo_path", output)

    def test_lint_does_not_warn_for_existing_repo_path_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = repo / "src" / "app.py"
            source.parent.mkdir()
            source.write_text("print('ok')\n", encoding="utf-8")
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nExisting implementation: `src/app.py`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing_repo_path", output)

    def test_lint_does_not_warn_for_existing_repo_path_line_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            source = repo / "src" / "app.py"
            source.parent.mkdir()
            source.write_text("print('ok')\n", encoding="utf-8")
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nExisting implementation: `src/app.py:12`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn(f"No issues found in {self.wiki_root(repo).name}/", output)
            self.assertNotIn("missing_repo_path", output)

    def test_warning_only_repo_path_drift_exits_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8")
                + "\nOutdated implementation: `docs/missing.md`.\n",
                encoding="utf-8",
            )

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr

            self.assertEqual(0, result.returncode, output)
            self.assertIn("code: missing_repo_path", output)

    def test_lint_warning_runs_are_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            index = self.wiki_root(repo) / "index.md"
            index.write_text(
                index.read_text(encoding="utf-8").replace(
                    "- Durable ideas: [[concepts/ideas]]\n", ""
                ),
                encoding="utf-8",
            )
            before = self.snapshot_wiki_files(repo)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr
            after = self.snapshot_wiki_files(repo)

            self.assertEqual(0, result.returncode, output)
            self.assertIn("missing_index_entry", output)
            self.assertEqual(before, after)

    def test_lint_error_runs_are_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text(
                ideas.read_text(encoding="utf-8") + "\nSee [[missing-page]].\n",
                encoding="utf-8",
            )
            before = self.snapshot_wiki_files(repo)

            result = self.run_helper(repo, "lint")
            output = result.stdout + result.stderr
            after = self.snapshot_wiki_files(repo)

            self.assertEqual(1, result.returncode, output)
            self.assertIn("broken_wikilink", output)
            self.assertEqual(before, after)

    def test_lint_prefers_date_updated_and_keeps_legacy_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            concept = self.wiki_root(repo) / "concepts" / "ideas.md"
            concept.write_text("---\ndate_updated: 2000-01-01\nupdated: 2099-01-01\n---\n# Ideas\n", encoding="utf-8")
            result = self.run_helper(repo, "lint")
            self.assertIn("stale_page", result.stdout + result.stderr)
            concept.write_text("---\nupdated: 2000-01-01\n---\n# Ideas\n", encoding="utf-8")
            result = self.run_helper(repo, "lint")
            self.assertIn("stale_page", result.stdout + result.stderr)

    def test_lint_review_plan_json_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            self.init_wiki(repo)
            ideas = self.wiki_root(repo) / "concepts" / "ideas.md"
            ideas.write_text("---\nquality_contract: v1\nconfidence: low\nhuman_reviewed: false\n---\n# Ideas\n\n## Counter-arguments\n\nNone.\n\n## Data gaps\n\nNone.\n", encoding="utf-8")
            before = self.snapshot_wiki_files(repo)
            result = self.run_helper(repo, "lint", "--json", "--review-plan")
            payload = json.loads(result.stdout)
            self.assertEqual(before, self.snapshot_wiki_files(repo))
            self.assertIn("review_plan", payload)
            self.assertTrue(any(item["path"].endswith("concepts/ideas.md") for item in payload["review_plan"]["items"]))


if __name__ == "__main__":
    unittest.main()
