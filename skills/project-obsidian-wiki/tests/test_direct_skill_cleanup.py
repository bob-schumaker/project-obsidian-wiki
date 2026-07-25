import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
HELPER_RELATIVE = Path("skills/project-obsidian-wiki/scripts/obsidian_wiki.py")
PLUGIN_ID = "project-obsidian-wiki@project-obsidian-wiki-local"
RUNTIME = ("project-obsidian-wiki", "obsidian-wiki-init", "obsidian-wiki-lint", "obsidian-wiki-query", "obsidian-wiki-ingest")


class DirectSkillCleanupTests(unittest.TestCase):
    def make_repo(self) -> Path:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name) / "fixture"
        root.mkdir()
        shutil.copytree(ROOT / "skills", root / "skills")
        shutil.copytree(ROOT / "assets", root / "assets")
        shutil.copy2(ROOT / "plugin-packaging.json", root / "plugin-packaging.json")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        return root

    def run_helper(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(root / HELPER_RELATIVE), *args], cwd=root, capture_output=True, text=True, check=False, env={"PYTHONDONTWRITEBYTECODE": "1"})

    def codex_inventory(self, root: Path) -> Path:
        launcher = root / "fake-codex"
        source = root / "plugins" / "project-obsidian-wiki"
        record = {"pluginId": PLUGIN_ID, "name": "project-obsidian-wiki", "marketplaceName": "project-obsidian-wiki-local", "version": json.loads((source / ".codex-plugin/plugin.json").read_text())["version"], "installed": True, "enabled": True, "source": {"source": "local", "path": str(source)}, "installPolicy": "AVAILABLE", "authPolicy": "ON_INSTALL"}
        payload = {"installed": [record], "available": []}
        launcher.write_text("#!/bin/sh\nprintf '%s\\n' '" + json.dumps(payload) + "'\n")
        launcher.chmod(0o755)
        return launcher

    def test_verified_runtime_cohort_archives_and_restores_without_bootstrap(self):
        root = self.make_repo()
        self.assertEqual(0, self.run_helper(root, "plugin-build").returncode)
        target = root / "host" / "skills"
        target.parent.mkdir()
        self.assertEqual(0, self.run_helper(root, "install", "--target", str(target)).returncode)
        launcher = self.codex_inventory(root)
        archive = root.parent / "archive"
        plan_result = self.run_helper(root, "plugin-direct-skill-cleanup-plan", "--target", str(target), "--plugin", PLUGIN_ID, "--archive", str(archive), "--codex-bin", str(launcher), "--json")
        self.assertEqual(0, plan_result.returncode, plan_result.stdout + plan_result.stderr)
        plan = json.loads(plan_result.stdout)
        self.assertEqual("ready", plan["status"])
        cleanup = self.run_helper(root, "plugin-direct-skill-cleanup", "--target", str(target), "--plugin", PLUGIN_ID, "--archive", str(archive), "--codex-bin", str(launcher), "--apply", "--confirm", plan["plan_digest"])
        self.assertEqual(0, cleanup.returncode, cleanup.stdout + cleanup.stderr)
        for name in RUNTIME:
            self.assertFalse((target / name).exists())
            self.assertTrue((archive / "skills" / name / "SKILL.md").is_file())
        self.assertTrue((target / "obsidian-wiki-install").is_dir())
        restore_plan = self.run_helper(root, "plugin-direct-skill-restore-plan", "--archive", str(archive), "--json")
        self.assertEqual(0, restore_plan.returncode, restore_plan.stdout + restore_plan.stderr)
        restore = self.run_helper(root, "plugin-direct-skill-restore", "--archive", str(archive), "--apply", "--confirm", json.loads(restore_plan.stdout)["plan_digest"])
        self.assertEqual(0, restore.returncode, restore.stdout + restore.stderr)
        for name in RUNTIME:
            self.assertTrue((target / name / "SKILL.md").is_file())
        self.assertEqual("restored", json.loads((archive / "receipt.json").read_text())["state"])

    def test_marker_only_cohort_is_preserved_without_archive_writes(self):
        root = self.make_repo()
        target = root / "host" / "skills"
        target.mkdir(parents=True)
        for name in RUNTIME:
            skill = target / name
            skill.mkdir()
            (skill / ".project-obsidian-wiki-install.json").write_text(json.dumps({"package": "project-obsidian-wiki", "skill": name}))
        archive = root.parent / "archive"
        launcher = root / "fake-codex"
        launcher.write_text("#!/bin/sh\nexit 1\n")
        launcher.chmod(0o755)
        result = self.run_helper(root, "plugin-direct-skill-cleanup-plan", "--target", str(target), "--plugin", PLUGIN_ID, "--archive", str(archive), "--codex-bin", str(launcher))
        self.assertEqual(2, result.returncode)
        self.assertFalse(archive.exists())
        self.assertTrue((target / "obsidian-wiki-query").is_dir())


if __name__ == "__main__":
    unittest.main()
