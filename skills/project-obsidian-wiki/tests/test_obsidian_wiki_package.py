import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "skills" / "project-obsidian-wiki"


class ObsidianWikiPackageTests(unittest.TestCase):
    def wiki_root(self, repo: Path) -> Path:
        slug = re.sub(r"[^a-z0-9]+", "-", repo.name.lower()).strip("-")
        return repo / f"{slug or 'project'}-llm-wki"

    def run_helper(self, *args):
        return subprocess.run(
            [sys.executable, str(PACKAGE / "scripts" / "obsidian_wiki.py"), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_skill_file_documents_modes(self):
        skill = (PACKAGE / "SKILL.md").read_text()

        self.assertIn("obsidian-wiki-init", skill)
        self.assertIn("obsidian-wiki-lint", skill)
        self.assertIn("obsidian-wiki-query", skill)
        self.assertIn("obsidian-wiki-ingest", skill)
        self.assertIn("obsidian-wiki-install", skill)

    def test_mode_alias_skills_exist_for_codex_dollar_triggers(self):
        aliases = (
            ("obsidian-wiki-init", "`obsidian-wiki-init` mode"),
            ("obsidian-wiki-lint", "`obsidian-wiki-lint` mode"),
            ("obsidian-wiki-query", "`obsidian-wiki-query` mode"),
            ("obsidian-wiki-ingest", "`obsidian-wiki-ingest` mode"),
        )

        for alias, mode_phrase in aliases:
            with self.subTest(alias=alias):
                skill_path = ROOT / "skills" / alias / "SKILL.md"
                text = skill_path.read_text()

                self.assertIn(f"name: {alias}", text)
                self.assertIn("project-obsidian-wiki", text)
                self.assertIn(mode_phrase, text)

    def test_obsidian_wiki_init_alias_applies_by_default(self):
        alias = (ROOT / "skills" / "obsidian-wiki-init" / "SKILL.md").read_text()

        self.assertIn("scripts/obsidian_wiki.py init --quiet", alias)
        self.assertIn("initializes or updates the current Git repository immediately", alias)
        self.assertIn("Run `obsidian-wiki init --dry-run --quiet` only when", alias)
        self.assertNotIn("Prefer `init --dry-run` before writing", alias)

    def test_obsidian_wiki_install_skill_documents_bootstrap_flow(self):
        install_skill = (ROOT / "skills" / "obsidian-wiki-install" / "SKILL.md").read_text()

        self.assertIn("name: obsidian-wiki-install", install_skill)
        self.assertIn("packaged bootstrap", install_skill)
        self.assertIn("assets/packaged-skills/", install_skill)
        self.assertIn("python3 scripts/obsidian_wiki.py install", install_skill)
        self.assertIn("../project-obsidian-wiki/scripts/obsidian_wiki.py install", install_skill)
        self.assertIn("does not initialize a project repository", install_skill)

    def test_package_contract_states_local_boundary(self):
        contract = (PACKAGE / "references" / "package-contract.md").read_text()

        self.assertIn("reusable Project Obsidian Wiki Codex skill package", contract)
        self.assertIn("marker-owned skill directories", contract)
        self.assertIn("Raw captures stay outside `<git-root>/<project-name>-llm-wki/`", contract)
        self.assertIn("obsidian-wiki-install", contract)
        self.assertIn("does not require a project repo clone", contract)

    def test_readme_points_to_skill_package(self):
        readme = (ROOT / "README.md").read_text()

        self.assertIn("skills/project-obsidian-wiki/SKILL.md", readme)

    def test_plugin_catalog_advertises_optional_workflows(self):
        catalog = (ROOT / "plugin-packaging.json").read_text()

        self.assertIn("optional dashboard and research-policy assets", catalog)
        self.assertIn("dashboard and research-policy assets", catalog)

    def test_root_install_script_delegates_to_helper_install(self):
        installer = (ROOT / "install.sh").read_text()

        self.assertIn("https://github.com/huangc28/project-obsidian-wiki.git", installer)
        self.assertIn("mktemp -d", installer)
        self.assertIn("trap", installer)
        self.assertIn("obsidian_wiki.py\" install \"$@\"", installer)
        self.assertIn("Restart Codex", installer)
        self.assertIn("target repo", installer)
        self.assertNotIn("$HOME/.local/share/project-obsidian-wiki", installer)

    def test_readme_documents_user_getting_started_flow(self):
        readme = (ROOT / "README.md").read_text()

        for expected in (
            "Quick Start",
            "curl -fsSL https://raw.githubusercontent.com/huangc28/project-obsidian-wiki/main/install.sh | bash",
            "Restart Codex",
            "$obsidian-wiki-init",
            "$obsidian-wiki-lint",
            "$obsidian-wiki-query",
            "$obsidian-wiki-ingest",
            "$obsidian-wiki-install",
            "./package.sh --force --archive",
            "${CODEX_HOME:-~/.codex}/skills/obsidian-wiki-install",
            "assets/packaged-skills",
            "obsidian_wiki.py\" package --force --archive",
            "dist/obsidian-wiki-install",
            "CLI",
            "obsidian_wiki.py\" init --dry-run",
            "Operating Model",
            "Python standard library only",
        ):
            self.assertIn(expected, readme)
        self.assertNotIn("Current phase: Phase 1", readme)
        self.assertNotIn("Later phases add deterministic init", readme)

    def test_readme_documents_apply_by_default_update_flow(self):
        readme = (ROOT / "README.md").read_text()

        self.assertIn("Re-running init is idempotent", readme)
        self.assertIn("Inside the intended Git repository", readme)
        self.assertIn("does not use Obsidian's active/default vault", readme)
        self.assertNotIn("--vault-path /path/to/vault", readme)
        self.assertIn("obsidian_wiki.py\" init --dry-run", readme)
        self.assertIn("obsidian_wiki.py\" init", readme)
        self.assertNotIn("The alias should run `obsidian-wiki init --dry-run` first", readme)

    def test_helper_help_exits_zero(self):
        result = self.run_helper("--help")

        self.assertEqual(0, result.returncode)
        self.assertIn("Repo-local Wiki helper for Project Obsidian Wiki", result.stdout)
        self.assertIn("package", result.stdout)
        self.assertIn(
            "query prepares index-first support packets; ingest updates curated wiki pages.",
            result.stdout,
        )
        self.assertNotIn("query and ingest remain planned for later phases", result.stdout)

    def test_lint_help_documents_json_flag(self):
        result = self.run_helper("lint", "--help")

        self.assertEqual(0, result.returncode)
        self.assertIn("--json", result.stdout)

    def test_init_help_documents_scaffold_only_contract(self):
        result = self.run_helper("init", "--help")

        self.assertEqual(0, result.returncode)
        self.assertIn("--dry-run", result.stdout)
        self.assertNotIn("--no-patch-agents", result.stdout)
        self.assertNotIn("--vault-path", result.stdout)

    def test_operational_commands_reject_vault_path_override(self):
        commands = (
            ("init", "--vault-path", "/tmp/not-the-repo"),
            ("lint", "--vault-path", "/tmp/not-the-repo"),
            ("query", "What does the wiki cover?", "--vault-path", "/tmp/not-the-repo"),
            (
                "ingest",
                "--text",
                "Curated note.",
                "--title",
                "Note",
                "--target-page",
                "concepts/ideas",
                "--key-idea",
                "A durable idea.",
                "--vault-path",
                "/tmp/not-the-repo",
            ),
        )
        for command in commands:
            with self.subTest(command=command[0]):
                result = self.run_helper(*command)
                output = result.stdout + result.stderr

                self.assertNotEqual(0, result.returncode, output)
                self.assertIn("unrecognized arguments: --vault-path", output)

    def test_install_help_documents_safety_flags(self):
        result = self.run_helper("install", "--help")

        self.assertEqual(0, result.returncode)
        for expected in ("--target", "--dry-run", "--force", "--uninstall"):
            self.assertIn(expected, result.stdout)

    def test_package_help_documents_build_flags(self):
        result = self.run_helper("package", "--help")

        self.assertEqual(0, result.returncode)
        for expected in (
            "build the packaged obsidian-wiki-install bootstrap skill",
            "--output",
            "--dry-run",
            "--force",
            "--archive",
        ):
            self.assertIn(expected, result.stdout)

    def test_package_command_builds_packaged_installer_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "obsidian-wiki-install"

            result = self.run_helper(
                "package",
                "--output",
                str(output_dir),
                "--archive",
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertTrue((output_dir / "SKILL.md").is_file())
            self.assertTrue((output_dir / "scripts" / "obsidian_wiki.py").is_file())
            self.assertTrue((output_dir / "scripts" / "plugin_packager.py").is_file())
            bundled_root = output_dir / "assets" / "packaged-skills"
            for name in (
                "project-obsidian-wiki",
                "obsidian-wiki-init",
                "obsidian-wiki-lint",
                "obsidian-wiki-query",
                "obsidian-wiki-ingest",
            ):
                with self.subTest(name=name):
                    self.assertTrue((bundled_root / name / "SKILL.md").is_file())
            self.assertFalse((bundled_root / "obsidian-wiki-install").exists())

            manifest = json.loads(
                (output_dir / "assets" / "package-manifest.json").read_text()
            )
            self.assertEqual("project-obsidian-wiki", manifest["package"])
            self.assertEqual("obsidian-wiki-install", manifest["packaged_skill"])
            self.assertIn("project-obsidian-wiki", manifest["bundled_skills"])
            self.assertTrue(output_dir.with_suffix(".zip").is_file())

    def test_package_dry_run_does_not_write_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "obsidian-wiki-install"

            result = self.run_helper(
                "package",
                "--output",
                str(output_dir),
                "--dry-run",
                "--archive",
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Would build packaged skill:", result.stdout)
            self.assertIn("Would build package archive:", result.stdout)
            self.assertFalse(output_dir.exists())
            self.assertFalse(output_dir.with_suffix(".zip").exists())

    def test_package_script_help_documents_wrapper_flags(self):
        script = ROOT / "package.sh"

        self.assertTrue(os.access(script, os.X_OK))
        result = subprocess.run(
            [str(script), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        for expected in (
            "Build the packaged obsidian-wiki-install bootstrap skill.",
            "--install",
            "--target PATH",
            "Packaged skill directory: ./dist/obsidian-wiki-install",
            "Packaged skill entry:",
        ):
            self.assertIn(expected, result.stdout)

    def test_package_script_builds_package_and_prints_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "obsidian-wiki-install"

            result = subprocess.run(
                [
                    str(ROOT / "package.sh"),
                    "--output",
                    str(output_dir),
                    "--archive",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn(f"Packaged skill directory: {output_dir}", result.stdout)
            self.assertIn(
                f"Packaged skill entry: {output_dir / 'SKILL.md'}",
                result.stdout,
            )
            self.assertIn(f"Packaged skill archive: {output_dir}.zip", result.stdout)
            self.assertTrue((output_dir / "SKILL.md").is_file())
            self.assertTrue((output_dir / "assets" / "packaged-skills").is_dir())
            self.assertTrue(output_dir.with_suffix(".zip").is_file())

    def test_package_script_install_dry_run_does_not_copy_to_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            output_dir = tmp_path / "obsidian-wiki-install"
            target = tmp_path / "codex" / "skills"

            result = subprocess.run(
                [
                    str(ROOT / "package.sh"),
                    "--output",
                    str(output_dir),
                    "--target",
                    str(target),
                    "--install",
                    "--dry-run",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn(
                f"Would copy packaged skill to: {target / 'obsidian-wiki-install'}",
                result.stdout,
            )
            self.assertFalse(output_dir.exists())
            self.assertFalse(target.exists())

    def test_query_help_documents_phase_4_flags(self):
        result = self.run_helper("query", "--help")

        self.assertEqual(0, result.returncode)
        for expected in (
            "--json",
            "--consulted",
            "--key-insight",
            "--not-covered",
            "--suggest-source",
        ):
            self.assertIn(expected, result.stdout)

    def test_ingest_help_documents_phase_4_flags(self):
        result = self.run_helper("ingest", "--help")

        self.assertEqual(0, result.returncode)
        for expected in (
            "--text",
            "--file",
            "--url",
            "--effective-date",
            "--title",
            "--target-page",
            "--new-page",
            "--new-page-reason",
            "--key-idea",
            "--preserve-raw",
            "--summary-page",
            "--json",
        ):
            self.assertIn(expected, result.stdout)

    def test_command_surface_documents_completed_lint_contract(self):
        command_surface = (PACKAGE / "references" / "command-surface.md").read_text()

        self.assertIn("obsidian-wiki lint --json", command_surface)
        self.assertIn("Warning-only runs exit `0`", command_surface)
        for expected in ("severity", "code", "path", "message", "remediation"):
            self.assertIn(expected, command_surface)
        self.assertNotIn("Lint and safety checks: Phase 3", command_surface)

    def test_command_surface_documents_completed_query_and_ingest_contract(self):
        command_surface = (PACKAGE / "references" / "command-surface.md").read_text()

        for expected in (
            "Prepares an index-first support packet",
            "obsidian-wiki query QUESTION",
            "obsidian-wiki query QUESTION --consulted PAGE --key-insight TEXT",
            "Updates existing wiki pages from curated, de-secreted source notes",
            "obsidian-wiki ingest --text TEXT --title TITLE --target-page PAGE --key-idea TEXT",
            "obsidian-wiki ingest --url URL --text CURATED_TEXT --title TITLE --target-page PAGE --key-idea TEXT",
            "$obsidian-wiki-init",
            "$obsidian-wiki-lint",
            "$obsidian-wiki-query",
            "$obsidian-wiki-ingest",
            "--preserve-raw",
        ):
            self.assertIn(expected, command_surface)
        self.assertNotIn("Query and ingest loop: Phase 4", command_surface)

    def test_command_surface_documents_completed_agents_integration_contract(self):
        command_surface = (PACKAGE / "references" / "command-surface.md").read_text()

        for expected in (
            "obsidian-wiki init",
            "obsidian-wiki init --dry-run",
            "assets/templates/AGENTS.local.project-obsidian-wiki.md",
            "obsidian-wiki install --dry-run",
            "obsidian-wiki install --target",
            "obsidian-wiki install --uninstall",
            "obsidian-wiki package --archive",
            "assets/packaged-skills/",
            "$obsidian-wiki-install",
            "Init does not edit `AGENTS.md` or `AGENTS.local.md`.",
            "use the `agents-local-guidance` skill",
            "does not accept a vault-path override",
        ):
            self.assertIn(expected, command_surface)
        self.assertNotIn(
            "AGENTS integration and real repo validation: Phase 5",
            command_surface,
        )

    def test_testing_reference_documents_phase_3_validation_contract(self):
        testing_reference = (PACKAGE / "references" / "testing.md").read_text()

        for expected in (
            "Lint tests cover:",
            "test_obsidian_wiki_lint.py",
            "broken wikilinks",
            "missing index entries",
            "secret-looking content",
            "stale page frontmatter",
            "conservative repo-path drift",
            "read-only",
        ):
            self.assertIn(expected, testing_reference)

    def test_testing_reference_documents_phase_4_validation_contract(self):
        testing_reference = (PACKAGE / "references" / "testing.md").read_text()

        for expected in (
            "Query tests cover:",
            "Ingest tests cover:",
            "test_obsidian_wiki_query.py",
            "test_obsidian_wiki_ingest.py",
            "index-first support packets",
            "bounded `<git-root>/<project-name>-llm-wki/log.md` query entries",
            "video URL preprocessing requirements",
            "explicit rejection of `--preserve-raw`",
        ):
            self.assertIn(expected, testing_reference)

    def test_testing_reference_documents_phase_5_validation_contract(self):
        testing_reference = (PACKAGE / "references" / "testing.md").read_text()

        for expected in (
            "Run targeted suites:",
            'python3 -m unittest discover -s skills/project-obsidian-wiki/tests -p test_obsidian_wiki_init.py',
            "Init tests cover:",
            "focused `<git-root>/<project-name>-llm-wki/` scaffold creation",
            "refusal outside a Git repository",
            "repo-local scaffold creation without instruction-file writes",
            "guidance-manager handoff documented",
        ):
            self.assertIn(expected, testing_reference)

    def test_helper_version_output(self):
        result = self.run_helper("version")

        self.assertEqual(0, result.returncode)
        self.assertIn("project-obsidian-wiki 0.1.0-foundation", result.stdout)

    def test_helper_init_refuses_non_git_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            result = subprocess.run(
                [sys.executable, str(PACKAGE / "scripts" / "obsidian_wiki.py"), "init"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                check=False,
            )
            output = result.stdout + result.stderr

            self.assertEqual(2, result.returncode, output)
            self.assertIn("No git repository found for current directory.", output)
            self.assertFalse((self.wiki_root(tmp_path)).exists())

    def test_helper_imports_only_allowed_modules(self):
        allowed = {
            "argparse",
            "base64",
            "datetime",
            "hashlib",
            "json",
            "os",
            "pathlib",
            "re",
            "shutil",
            "stat",
            "subprocess",
            "sys",
            "tempfile",
            "textwrap",
            "uuid",
            "urllib",
            "plugin_packager",
        }
        script = (PACKAGE / "scripts" / "obsidian_wiki.py").read_text()
        imported = set()

        for line in script.splitlines():
            if line.startswith("import "):
                module = line.removeprefix("import ").split()[0].split(".")[0]
                imported.add(module)
            elif line.startswith("from "):
                module = line.removeprefix("from ").split()[0].split(".")[0]
                imported.add(module)

        self.assertTrue(imported)
        self.assertLessEqual(imported, allowed)

    def test_template_readme_lists_llm_wiki_inventory(self):
        template_readme = (PACKAGE / "assets" / "templates" / "README.md").read_text()

        self.assertIn("obsidian-wiki/README.md", template_readme)
        self.assertIn("obsidian-wiki/concepts/ideas.md", template_readme)
        self.assertIn("Templates must not contain secrets", template_readme)

    def test_agents_local_guidance_template_is_marker_bounded(self):
        template = (
            PACKAGE / "assets" / "templates" / "AGENTS.local.project-obsidian-wiki.md"
        ).read_text(encoding="utf-8")

        self.assertIn("BEGIN MANAGED PROJECT OBSIDIAN WIKI GUIDANCE", template)
        self.assertIn("END MANAGED PROJECT OBSIDIAN WIKI GUIDANCE", template)
        self.assertIn("agents-local-guidance", (PACKAGE / "SKILL.md").read_text())


if __name__ == "__main__":
    unittest.main()
