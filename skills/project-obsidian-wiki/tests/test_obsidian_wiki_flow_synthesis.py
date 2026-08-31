from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "skills" / "project-obsidian-wiki" / "scripts" / "obsidian_wiki.py"
TEMPLATE = (
    ROOT
    / "skills"
    / "project-obsidian-wiki"
    / "assets"
    / "templates"
    / "obsidian-wiki"
    / "meta"
    / "flow-synthesis.md"
)
GUIDANCE = ROOT / "skills" / "project-obsidian-wiki" / "references" / "flow-synthesis.md"


class ObsidianWikiFlowSynthesisTests(unittest.TestCase):
    def run_helper(self, cwd: Path, *args: str):
        return subprocess.run(
            [sys.executable, str(HELPER), *args],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_template_and_guidance_define_static_evidence_labeled_fragment(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        guidance = GUIDANCE.read_text(encoding="utf-8")

        self.assertTrue(template.startswith("## Flow\n"))
        self.assertNotIn("---\n", template)
        for heading in (
            "### Actors",
            "### Entry condition",
            "### Steps",
            "### Dependencies and data",
            "### Outcome",
            "### Failure and recovery",
            "### Unresolved steps",
        ):
            self.assertIn(heading, template)
        for label in ("direct", "inference", "hypothesis"):
            self.assertIn(f"Evidence: {label}", template)
            self.assertIn(label, guidance)
        self.assertIn("Basis: [[sources/example-note]]", template)
        self.assertIn("Basis: none identified", template)
        self.assertIn("does not parse", guidance)
        self.assertIn("never turn an inferred", guidance)

    def test_init_does_not_copy_optional_fragment_or_guidance(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(
                ["git", "init"], cwd=repo, capture_output=True, text=True, check=True
            )
            result = self.run_helper(repo, "init")

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            wiki = next(repo.glob("*-llm-wki"))
            self.assertFalse((wiki / "meta" / "flow-synthesis.md").exists())
            self.assertFalse((wiki / "references" / "flow-synthesis.md").exists())


if __name__ == "__main__":
    unittest.main()
