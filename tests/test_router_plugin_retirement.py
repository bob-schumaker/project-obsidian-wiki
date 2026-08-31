import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
MAIN_SKILL = "project-wiki"
RUNTIME_SKILLS = (
    MAIN_SKILL,
    "project-wiki-init",
    "project-wiki-lint",
    "project-wiki-query",
    "project-wiki-ingest",
)
HELPER = ROOT / "skills" / MAIN_SKILL / "scripts" / "obsidian_wiki.py"
BUILDER = ROOT / "scripts" / "build_router_plugin_source.py"
MANIFEST = ROOT / ".codex-plugin" / "plugin.json"
RETAINED_COMMANDS = ("init", "lint", "query", "ingest")
REMOVED_COMMANDS = (
    "install",
    "package",
    "plugin-plan",
    "plugin-build",
    "plugin-direct-skill-cleanup-plan",
    "plugin-direct-skill-cleanup",
    "plugin-direct-skill-restore-plan",
    "plugin-direct-skill-restore",
    "plugin-direct-skill-recovery-plan",
    "plugin-direct-skill-recover",
)


class RouterPluginRetirementTests(unittest.TestCase):
    def test_canonical_skill_roster_and_manifest_use_project_wiki_namespace(self):
        self.assertEqual(
            sorted(RUNTIME_SKILLS),
            sorted(
                path.name
                for path in (ROOT / "skills").iterdir()
                if path.is_dir() and (path / "SKILL.md").is_file()
            ),
        )
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(MAIN_SKILL, manifest["name"])
        self.assertEqual("Project Wiki", manifest["interface"]["displayName"])
        self.assertEqual("0.2.0", manifest["version"])

    def test_helper_exposes_only_repo_local_operations(self):
        result = subprocess.run(
            [sys.executable, str(HELPER), "--help"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        for command in RETAINED_COMMANDS:
            self.assertIn(command, result.stdout)
        for command in REMOVED_COMMANDS:
            self.assertNotIn(command, result.stdout)

    def test_router_projection_excludes_installer_and_tests(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            output = Path(tmp) / "router-source"
            result = subprocess.run(
                [sys.executable, str(BUILDER), "--output", str(output)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertFalse((output / "skills" / "obsidian-wiki-install").exists())
            self.assertFalse(any(path.name == "tests" for path in output.rglob("tests")))
            self.assertIn(
                "optional dashboard, research-policy, and query-evidence assets",
                (output / "skills" / MAIN_SKILL / "SKILL.md").read_text(
                    encoding="utf-8"
                ),
            )
            self.assertEqual(
                sorted(RUNTIME_SKILLS),
                sorted(path.name for path in (output / "skills").iterdir()),
            )
            receipt = json.loads(
                (output / ".router-source-projection.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual("router-source-projection-v1", receipt["format"])
            self.assertEqual(
                output.relative_to(ROOT).as_posix(), receipt["canonical_root"]
            )
            self.assertEqual(
                "skills", receipt["entries"][0]["projected_path"].split("/")[0]
            )
            self.assertEqual(
                [entry["canonical_path"] for entry in receipt["entries"]],
                sorted(entry["canonical_path"] for entry in receipt["entries"]),
            )
            self.assertTrue(
                all(
                    entry["canonical_path"].startswith(f"skills/{MAIN_SKILL}")
                    or entry["canonical_path"]
                    in {
                        f"skills/{skill}/SKILL.md"
                        for skill in RUNTIME_SKILLS[1:]
                    }
                    for entry in receipt["entries"]
                )
            )


if __name__ == "__main__":
    unittest.main()
