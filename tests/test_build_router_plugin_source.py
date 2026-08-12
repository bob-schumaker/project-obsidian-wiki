from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "build_router_plugin_source.py"


class BuildRouterPluginSourceTests(unittest.TestCase):
    def test_builds_runtime_projection_without_tests(self):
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
            main_skill = output / "skills" / "project-obsidian-wiki"
            self.assertTrue((main_skill / "scripts" / "obsidian_wiki.py").is_file())
            self.assertTrue((main_skill / "assets" / "templates").is_dir())
            self.assertFalse((main_skill / "tests").exists())
            self.assertIn(
                "optional dashboard and research-policy assets",
                (main_skill / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1],
            )
            self.assertTrue(
                (output / "skills" / "obsidian-wiki-init" / "SKILL.md").is_file()
            )

    def test_refuses_existing_or_outside_output(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            output = Path(tmp) / "router-source"
            output.mkdir()
            existing = subprocess.run(
                [sys.executable, str(BUILDER), "--output", str(output)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            outside = subprocess.run(
                [sys.executable, str(BUILDER), "--output", "/private/tmp/router-source"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(2, existing.returncode)
            self.assertIn("must not already exist", existing.stdout)
            self.assertEqual(2, outside.returncode)
            self.assertIn("must stay inside the repository", outside.stdout)
