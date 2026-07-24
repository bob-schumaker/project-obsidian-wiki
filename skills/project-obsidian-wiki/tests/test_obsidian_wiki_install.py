import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
PACKAGE = ROOT / "skills" / "project-obsidian-wiki"
HELPER = PACKAGE / "scripts" / "obsidian_wiki.py"
SKILLS_ROOT = ROOT / "skills"
RUNTIME_SKILL_NAMES = (
    "project-obsidian-wiki",
    "obsidian-wiki-init",
    "obsidian-wiki-lint",
    "obsidian-wiki-query",
    "obsidian-wiki-ingest",
)
INSTALL_SKILL_NAMES = (*RUNTIME_SKILL_NAMES, "obsidian-wiki-install")
MARKER_FILE = ".project-obsidian-wiki-install.json"
INTEGRITY_FILE = "direct-install-integrity.json"
LEDGER_DIR = ".project-obsidian-wiki-install-ledger"


class ObsidianWikiInstallTests(unittest.TestCase):
    def run_install(self, *args):
        return subprocess.run(
            [sys.executable, str(HELPER), "install", *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def make_target(self, tmp_path: Path) -> Path:
        codex_home = tmp_path / "codex"
        codex_home.mkdir()
        return codex_home / "skills"

    def assert_installed_skill_dirs(self, target: Path, names=INSTALL_SKILL_NAMES):
        for name in names:
            with self.subTest(name=name):
                skill_dir = target / name
                self.assertTrue(skill_dir.is_dir(), f"{skill_dir} is not a directory")
                self.assertFalse(skill_dir.is_symlink(), f"{skill_dir} is a symlink")
                self.assertTrue((skill_dir / "SKILL.md").is_file())
                marker = skill_dir / MARKER_FILE
                self.assertTrue(marker.is_file(), f"{marker} is missing")
                self.assertIn(f'"skill": "{name}"', marker.read_text())
                integrity = skill_dir / INTEGRITY_FILE
                self.assertTrue(integrity.is_file(), f"{integrity} is missing")
                integrity_data = json.loads(integrity.read_text())
                instance_id = integrity_data["install_instance_id"]
                ledger = target / LEDGER_DIR / f"{instance_id}.json"
                self.assertTrue(ledger.is_file(), f"{ledger} is missing")
                ledger_data = json.loads(ledger.read_text())
                self.assertEqual(name, ledger_data["skill"])
                self.assertEqual(instance_id, ledger_data["install_instance_id"])

    def test_fresh_install_creates_expected_skill_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self.make_target(Path(tmp))

            result = self.run_install("--target", str(target))

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assert_installed_skill_dirs(target)

    def test_install_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self.make_target(Path(tmp))

            first = self.run_install("--target", str(target))
            second = self.run_install("--target", str(target))

            self.assertEqual(0, first.returncode, first.stdout + first.stderr)
            self.assertEqual(0, second.returncode, second.stdout + second.stderr)
            self.assertIn("Updated installed skills:", second.stdout)
            self.assert_installed_skill_dirs(target)

    def test_update_rotates_only_the_replaced_skill_ledger_entry(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self.make_target(Path(tmp))
            first = self.run_install("--target", str(target))
            self.assertEqual(0, first.returncode, first.stdout + first.stderr)
            before = {
                name: json.loads((target / name / INTEGRITY_FILE).read_text())["install_instance_id"]
                for name in INSTALL_SKILL_NAMES
            }

            second = self.run_install("--target", str(target))
            self.assertEqual(0, second.returncode, second.stdout + second.stderr)
            after = {
                name: json.loads((target / name / INTEGRITY_FILE).read_text())["install_instance_id"]
                for name in INSTALL_SKILL_NAMES
            }
            ledger_entries = {path.stem for path in (target / LEDGER_DIR).glob("*.json")}

            self.assertEqual(set(after.values()), ledger_entries)
            self.assertTrue(set(before.values()).isdisjoint(ledger_entries))

    def test_dry_run_reports_plan_without_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self.make_target(Path(tmp))

            result = self.run_install("--target", str(target), "--dry-run")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertIn("Would install skills:", result.stdout)
            self.assertFalse(target.exists())

    def test_existing_unmarked_directory_aborts_without_partial_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self.make_target(Path(tmp))
            target.mkdir()
            conflict = target / "obsidian-wiki-init"
            conflict.mkdir()

            result = self.run_install("--target", str(target))

            self.assertEqual(2, result.returncode, result.stdout + result.stderr)
            self.assertIn("Conflicts:", result.stdout)
            self.assertTrue(conflict.is_dir())
            for name in INSTALL_SKILL_NAMES:
                if name == "obsidian-wiki-init":
                    continue
                self.assertFalse((target / name).exists(), f"{name} was partially installed")

    def test_existing_symlink_requires_force_then_replaces_with_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            target = self.make_target(tmp_path)
            target.mkdir()
            stale_source = tmp_path / "stale-skill"
            stale_source.mkdir()
            stale_link = target / "obsidian-wiki-init"
            stale_link.symlink_to(stale_source, target_is_directory=True)

            blocked = self.run_install("--target", str(target))
            forced = self.run_install("--target", str(target), "--force")

            self.assertEqual(2, blocked.returncode, blocked.stdout + blocked.stderr)
            self.assertEqual(0, forced.returncode, forced.stdout + forced.stderr)
            self.assertFalse(stale_link.is_symlink())
            self.assertTrue((stale_link / "SKILL.md").is_file())
            self.assert_installed_skill_dirs(target)

    def test_uninstall_removes_only_marker_owned_directories(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            target = self.make_target(tmp_path)
            install = self.run_install("--target", str(target))
            self.assertEqual(0, install.returncode, install.stdout + install.stderr)
            foreign_dir = target / "obsidian-wiki-query"
            marker = foreign_dir / MARKER_FILE
            marker.unlink()
            (foreign_dir / "custom.txt").write_text("foreign")

            result = self.run_install("--target", str(target), "--uninstall")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            for name in INSTALL_SKILL_NAMES:
                skill_dir = target / name
                if name == "obsidian-wiki-query":
                    self.assertTrue(skill_dir.is_dir())
                    self.assertEqual("foreign", (skill_dir / "custom.txt").read_text())
                else:
                    self.assertFalse(skill_dir.exists(), f"{name} was not removed")

    def test_uninstall_preserves_foreign_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            target = self.make_target(tmp_path)
            target.mkdir()
            foreign_source = tmp_path / "foreign-skill"
            foreign_source.mkdir()
            foreign_link = target / "obsidian-wiki-query"
            foreign_link.symlink_to(foreign_source, target_is_directory=True)

            result = self.run_install("--target", str(target), "--uninstall")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertTrue(foreign_link.is_symlink())
            self.assertEqual(foreign_source.resolve(), foreign_link.resolve())

    def test_packaged_bootstrap_installs_bundled_runtime_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            package_dir = tmp_path / "package" / "obsidian-wiki-install"
            build = subprocess.run(
                [
                    sys.executable,
                    str(HELPER),
                    "package",
                    "--output",
                    str(package_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, build.returncode, build.stdout + build.stderr)

            target = self.make_target(tmp_path)
            target.mkdir()
            bootstrap = target / "obsidian-wiki-install"
            shutil.copytree(package_dir, bootstrap)

            result = subprocess.run(
                [
                    sys.executable,
                    str(bootstrap / "scripts" / "obsidian_wiki.py"),
                    "install",
                    "--target",
                    str(target),
                ],
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assert_installed_skill_dirs(target, RUNTIME_SKILL_NAMES)
            self.assertTrue((bootstrap / "scripts" / "obsidian_wiki.py").is_file())
            self.assertFalse((bootstrap / MARKER_FILE).exists())

    def test_install_does_not_initialize_repo_or_modify_root_agents(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = self.make_target(Path(tmp))
            agents_path = ROOT / "AGENTS.md"
            wiki_path = ROOT / "Wiki"
            agents_before = agents_path.read_bytes()
            if wiki_path.exists():
                wiki_before = {
                    path.relative_to(wiki_path): path.read_bytes()
                    for path in wiki_path.rglob("*")
                    if path.is_file()
                }
            else:
                wiki_before = None

            result = self.run_install("--target", str(target))

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            if wiki_before is None:
                self.assertFalse(wiki_path.exists())
            else:
                wiki_after = {
                    path.relative_to(wiki_path): path.read_bytes()
                    for path in wiki_path.rglob("*")
                    if path.is_file()
                }
                self.assertEqual(wiki_before, wiki_after)
            self.assertEqual(agents_before, agents_path.read_bytes())


if __name__ == "__main__":
    unittest.main()
