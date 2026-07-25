import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]


class PluginPackagerTests(unittest.TestCase):
    def make_repo(self) -> Path:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name) / "plugin-fixture"
        root.mkdir()
        shutil.copytree(ROOT / "skills", root / "skills")
        shutil.copytree(ROOT / "assets", root / "assets")
        shutil.copy2(ROOT / "plugin-packaging.json", root / "plugin-packaging.json")
        result = subprocess.run(["git", "init", "-q"], cwd=root, capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        return root

    def run_helper(self, root: Path, *args: str, extra_env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        helper = root / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"
        environment = {"PYTHONDONTWRITEBYTECODE": "1"}
        if extra_env:
            environment.update(extra_env)
        return subprocess.run(
            [sys.executable, str(helper), *args], cwd=root, capture_output=True,
            text=True, check=False, env=environment,
        )

    def test_plugin_plan_is_read_only_and_lists_runtime_skills(self):
        root = self.make_repo()

        result = self.run_helper(root, "plugin-plan", "--json")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual("build", plan["status"])
        self.assertEqual(
            [
                "project-obsidian-wiki", "obsidian-wiki-init", "obsidian-wiki-lint",
                "obsidian-wiki-query", "obsidian-wiki-ingest",
            ],
            plan["plugin"]["members"],
        )
        self.assertFalse((root / "plugins").exists())
        self.assertFalse((root / ".agents").exists())

    def test_plugin_build_copies_complete_runtime_tree_and_is_idempotent(self):
        root = self.make_repo()

        first = self.run_helper(root, "plugin-build")
        second = self.run_helper(root, "plugin-build")

        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        self.assertEqual(0, second.returncode, second.stdout + second.stderr)
        self.assertIn("no changes", second.stdout)
        plugin = root / "plugins" / "project-obsidian-wiki"
        manifest = json.loads((plugin / ".codex-plugin" / "plugin.json").read_text())
        self.assertEqual("project-obsidian-wiki", manifest["name"])
        self.assertTrue(manifest["version"].startswith("0.1.0+codex."))
        self.assertEqual("./assets/project-obsidian-wiki-icon.png", manifest["interface"]["composerIcon"])
        self.assertEqual("./assets/project-obsidian-wiki-icon.png", manifest["interface"]["logo"])
        self.assertEqual("./assets/project-obsidian-wiki-icon.png", manifest["interface"]["logoDark"])
        self.assertTrue((plugin / "assets" / "project-obsidian-wiki-icon.png").is_file())
        for source in (root / "skills").iterdir():
            if source.name == "obsidian-wiki-install":
                self.assertFalse((plugin / "skills" / source.name).exists())
            else:
                self.assertTrue((plugin / "skills" / source.name / "SKILL.md").is_file())
        marketplace = json.loads((root / ".agents" / "plugins" / "marketplace.json").read_text())
        self.assertEqual("./plugins/project-obsidian-wiki", marketplace["plugins"][0]["source"]["path"])
        receipt = json.loads((plugin / "receipts" / "generation.json").read_text())
        self.assertEqual("project-obsidian-wiki", receipt["plugin"])
        self.assertEqual(
            ["project-obsidian-wiki", "obsidian-wiki-init", "obsidian-wiki-lint", "obsidian-wiki-query", "obsidian-wiki-ingest"],
            receipt["selected_skills"],
        )
        self.assertEqual("passed", receipt["validation"]["artifact"])
        self.assertFalse(any("__pycache__" in item["path"] for item in receipt["artifacts"]))

    def test_plugin_build_rebuilds_when_canonical_skill_changes(self):
        root = self.make_repo()
        first = self.run_helper(root, "plugin-build")
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        manifest_path = root / "plugins" / "project-obsidian-wiki" / ".codex-plugin" / "plugin.json"
        before = json.loads(manifest_path.read_text())["version"]
        source = root / "skills" / "obsidian-wiki-query" / "SKILL.md"
        source.write_text(source.read_text() + "\n<!-- fixture mutation -->\n")

        result = self.run_helper(root, "plugin-build")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        after = json.loads(manifest_path.read_text())["version"]
        self.assertNotEqual(before, after)
        self.assertIn("fixture mutation", (root / "plugins" / "project-obsidian-wiki" / "skills" / "obsidian-wiki-query" / "SKILL.md").read_text())

    def test_renderer_source_change_changes_fingerprint(self):
        root = self.make_repo()
        before = json.loads(self.run_helper(root, "plugin-plan", "--json").stdout)["fingerprint"]
        renderer = root / "skills" / "project-obsidian-wiki" / "scripts" / "plugin_packager.py"
        renderer.write_text(renderer.read_text() + "\n# fixture renderer mutation\n")

        result = self.run_helper(root, "plugin-plan", "--json")

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertNotEqual(before, json.loads(result.stdout)["fingerprint"])

    def test_renderer_version_downgrade_refuses_existing_generated_output(self):
        root = self.make_repo()
        catalog_path = root / "plugin-packaging.json"
        catalog = json.loads(catalog_path.read_text())
        catalog["renderer_version"] = 2
        catalog_path.write_text(json.dumps(catalog))
        build = self.run_helper(root, "plugin-build")
        self.assertEqual(0, build.returncode, build.stdout + build.stderr)
        catalog["renderer_version"] = 1
        catalog_path.write_text(json.dumps(catalog))

        result = self.run_helper(root, "plugin-plan")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("renderer_version downgrade", result.stdout)

    def test_optional_catalog_metadata_must_not_be_placeholder(self):
        root = self.make_repo()
        catalog_path = root / "plugin-packaging.json"
        catalog = json.loads(catalog_path.read_text())
        catalog["plugins"][0]["license"] = ""
        catalog_path.write_text(json.dumps(catalog))

        result = self.run_helper(root, "plugin-plan")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("license", result.stdout)
        self.assertFalse((root / "plugins").exists())

    def test_corrupt_generated_artifact_refuses_rebuild(self):
        root = self.make_repo()
        build = self.run_helper(root, "plugin-build")
        self.assertEqual(0, build.returncode, build.stdout + build.stderr)
        generated = root / "plugins" / "project-obsidian-wiki" / "skills" / "obsidian-wiki-init" / "SKILL.md"
        generated.write_text(generated.read_text() + "\nforeign change\n")

        result = self.run_helper(root, "plugin-build")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("does not verify", result.stdout)

    def test_source_symlink_refuses_planning_without_output(self):
        root = self.make_repo()
        target = root / "external.txt"
        target.write_text("not packaged")
        (root / "skills" / "obsidian-wiki-query" / "linked.txt").symlink_to(target)

        result = self.run_helper(root, "plugin-plan")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("must not contain symlinks", result.stdout)
        self.assertFalse((root / "plugins").exists())

    def test_interrupted_promotions_recover_before_next_build(self):
        for failpoint in (
            "after-journal",
            "after-plugin-removal",
            "after-plugin-promotion",
            "after-marketplace-promotion",
            "before-journal-cleanup",
            "after-backup-cleanup",
        ):
            with self.subTest(failpoint=failpoint):
                root = self.make_repo()
                failed = self.run_helper(
                    root,
                    "plugin-build",
                    extra_env={"PROJECT_OBSIDIAN_WIKI_PLUGIN_FAILPOINT": failpoint},
                )
                self.assertEqual(2, failed.returncode, failed.stdout + failed.stderr)
                self.assertTrue((root / "plugins" / ".project-obsidian-wiki-plugin-transaction.json").is_file())
                planned = self.run_helper(root, "plugin-plan", "--json")
                self.assertEqual(0, planned.returncode, planned.stdout + planned.stderr)
                self.assertEqual("recovery-required", json.loads(planned.stdout)["status"])

                recovered = self.run_helper(root, "plugin-build")

                self.assertEqual(0, recovered.returncode, recovered.stdout + recovered.stderr)
                self.assertFalse((root / "plugins" / ".project-obsidian-wiki-plugin-transaction.json").exists())
                self.assertTrue((root / "plugins" / "project-obsidian-wiki" / ".codex-plugin" / "plugin.json").is_file())
                self.assertTrue((root / ".agents" / "plugins" / "marketplace.json").is_file())

    def test_interrupted_recovery_is_idempotent_at_restore_and_cleanup_boundaries(self):
        for recovery_failpoint in (
            "recovery-before-plugin-restore",
            "recovery-after-plugin-restore",
            "recovery-after-marketplace-restore",
            "recovery-before-backup-cleanup",
            "recovery-after-backup-cleanup",
        ):
            with self.subTest(recovery_failpoint=recovery_failpoint):
                root = self.make_repo()
                interrupted = self.run_helper(
                    root,
                    "plugin-build",
                    extra_env={"PROJECT_OBSIDIAN_WIKI_PLUGIN_FAILPOINT": "after-marketplace-promotion"},
                )
                self.assertEqual(2, interrupted.returncode, interrupted.stdout + interrupted.stderr)

                retry = self.run_helper(
                    root,
                    "plugin-build",
                    extra_env={"PROJECT_OBSIDIAN_WIKI_PLUGIN_FAILPOINT": recovery_failpoint},
                )
                self.assertEqual(2, retry.returncode, retry.stdout + retry.stderr)

                recovered = self.run_helper(root, "plugin-build")
                self.assertEqual(0, recovered.returncode, recovered.stdout + recovered.stderr)
                self.assertFalse((root / "plugins" / ".project-obsidian-wiki-plugin-transaction.json").exists())
                self.assertTrue((root / "plugins" / "project-obsidian-wiki" / ".codex-plugin" / "plugin.json").is_file())

    def test_interrupted_update_restores_previous_artifact_before_rebuild(self):
        root = self.make_repo()
        first = self.run_helper(root, "plugin-build")
        self.assertEqual(0, first.returncode, first.stdout + first.stderr)
        manifest_path = root / "plugins" / "project-obsidian-wiki" / ".codex-plugin" / "plugin.json"
        old_version = json.loads(manifest_path.read_text())["version"]
        source = root / "skills" / "obsidian-wiki-init" / "SKILL.md"
        source.write_text(source.read_text() + "\n<!-- rebuild fixture mutation -->\n")

        failed = self.run_helper(
            root,
            "plugin-build",
            extra_env={"PROJECT_OBSIDIAN_WIKI_PLUGIN_FAILPOINT": "after-marketplace-promotion"},
        )
        self.assertEqual(2, failed.returncode, failed.stdout + failed.stderr)
        self.assertTrue((root / "plugins" / ".project-obsidian-wiki-plugin-transaction.json").exists())

        recovered = self.run_helper(root, "plugin-build")

        self.assertEqual(0, recovered.returncode, recovered.stdout + recovered.stderr)
        new_version = json.loads(manifest_path.read_text())["version"]
        self.assertNotEqual(old_version, new_version)
        copied = root / "plugins" / "project-obsidian-wiki" / "skills" / "obsidian-wiki-init" / "SKILL.md"
        self.assertIn("rebuild fixture mutation", copied.read_text())

    def test_forged_journal_cannot_restore_or_remove_outside_repository(self):
        root = self.make_repo()
        outside = root.parent / "outside-transaction-data"
        outside.mkdir()
        backup_plugin = outside / "project-obsidian-wiki"
        backup_plugin.mkdir()
        backup_marketplace = outside / "marketplace.json"
        backup_marketplace.write_text("{}\n")
        journal = root / "plugins" / ".project-obsidian-wiki-plugin-transaction.json"
        journal.parent.mkdir()
        journal.write_text(json.dumps({
            "backup_plugin": str(backup_plugin),
            "backup_marketplace": str(backup_marketplace),
            "plugin_was_present": True,
            "marketplace_was_present": True,
        }))

        result = self.run_helper(root, "plugin-build")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("journal", result.stdout)
        self.assertTrue(backup_plugin.is_dir())
        self.assertTrue(backup_marketplace.is_file())

    def test_journal_never_removes_an_unverified_destination(self):
        root = self.make_repo()
        foreign = root / "plugins" / "project-obsidian-wiki"
        foreign.mkdir(parents=True)
        marker = foreign / "foreign.txt"
        marker.write_text("preserve me")
        backup = root / "plugins" / ".plugin-backup-fixture"
        (backup / "project-obsidian-wiki").mkdir(parents=True)
        (backup / "marketplace.json").write_text("{}\n")
        journal = root / "plugins" / ".project-obsidian-wiki-plugin-transaction.json"
        journal.write_text(json.dumps({
            "backup_plugin": "plugins/.plugin-backup-fixture/project-obsidian-wiki",
            "backup_marketplace": "plugins/.plugin-backup-fixture/marketplace.json",
            "plugin_was_present": False,
            "marketplace_was_present": False,
        }))

        result = self.run_helper(root, "plugin-build")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("unverified plugin destination", result.stdout)
        self.assertEqual("preserve me", marker.read_text())

    def test_foreign_marketplace_entry_refuses_without_writing_plugin(self):
        root = self.make_repo()
        market = root / ".agents" / "plugins" / "marketplace.json"
        market.parent.mkdir(parents=True)
        market.write_text(json.dumps({
            "name": "project-obsidian-wiki-local", "plugins": [{
                "name": "project-obsidian-wiki", "source": {"source": "local", "path": "./foreign"},
            }],
        }))

        result = self.run_helper(root, "plugin-build")

        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertFalse((root / "plugins" / "project-obsidian-wiki").exists())
        self.assertIn("conflicting plugin entry", result.stdout)

    def test_generated_helper_refuses_plugin_management_commands(self):
        root = self.make_repo()
        build = self.run_helper(root, "plugin-build")
        self.assertEqual(0, build.returncode, build.stdout + build.stderr)
        generated = root / "plugins" / "project-obsidian-wiki" / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"
        result = subprocess.run(
            [sys.executable, str(generated), "plugin-plan"], cwd=root,
            capture_output=True, text=True, check=False, env={"PYTHONDONTWRITEBYTECODE": "1"},
        )
        self.assertEqual(2, result.returncode, result.stdout + result.stderr)
        self.assertIn("refuse execution", result.stdout)

    def test_generated_helper_runs_repo_local_wiki_mode_from_another_repo(self):
        root = self.make_repo()
        build = self.run_helper(root, "plugin-build")
        self.assertEqual(0, build.returncode, build.stdout + build.stderr)
        target = root / "target-repo"
        target.mkdir()
        init = subprocess.run(["git", "init", "-q"], cwd=target, capture_output=True, text=True)
        self.assertEqual(0, init.returncode, init.stderr)
        generated = root / "plugins" / "project-obsidian-wiki" / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"

        result = subprocess.run(
            [sys.executable, str(generated), "init", "--dry-run"], cwd=target,
            capture_output=True, text=True, check=False, env={"PYTHONDONTWRITEBYTECODE": "1"},
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Would create paths:", result.stdout)
