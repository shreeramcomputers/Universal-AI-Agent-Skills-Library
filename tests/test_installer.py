"""Unit tests for the skill installer and dependency-free validator."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skills import NAME_RE, parse_frontmatter


class FrontmatterTests(unittest.TestCase):
    def test_valid_frontmatter(self):
        values, body = parse_frontmatter("---\\nname: sample-skill\\ndescription: A sample skill.\\nlicense: CC-BY-4.0\\n---\\n# Body\\n")
        self.assertEqual(values["name"], "sample-skill")
        self.assertIn("# Body", body)

    def test_missing_closing_delimiter(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\\nname: missing\\n")

    def test_duplicate_keys_rejected(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\\nname: first\\nname: second\\n---\\n")

    def test_name_pattern(self):
        self.assertTrue(NAME_RE.fullmatch("valid-skill-2"))
        self.assertFalse(NAME_RE.fullmatch("-invalid"))
        self.assertFalse(NAME_RE.fullmatch("Invalid Name"))


class InstallerSupportingDocsTests(unittest.TestCase):
    def run_installer(self, workdir, *extra):
        destination = workdir / ".agents" / "skills"
        return subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / "install_skill.py"),
                "--skill",
                "spec-driven-development",
                "--destination",
                str(destination),
                *extra,
            ],
            cwd=workdir,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_installs_lifecycle_guide_with_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            workdir = Path(temp)
            result = self.run_installer(workdir)
            self.assertEqual(result.returncode, 0, result.stderr)
            installed_doc = workdir / ".agents" / "docs" / "APPLICATION_DELIVERY_LIFECYCLE.md"
            source_doc = ROOT / "docs" / "APPLICATION_DELIVERY_LIFECYCLE.md"
            self.assertTrue(installed_doc.is_file())
            self.assertEqual(installed_doc.read_bytes(), source_doc.read_bytes())

    def test_existing_lifecycle_guide_is_not_overwritten_without_force(self):
        with tempfile.TemporaryDirectory() as temp:
            workdir = Path(temp)
            installed_doc = workdir / ".agents" / "docs" / "APPLICATION_DELIVERY_LIFECYCLE.md"
            installed_doc.parent.mkdir(parents=True)
            installed_doc.write_text("user-owned marker\\n", encoding="utf-8")
            result = self.run_installer(workdir)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(installed_doc.read_text(encoding="utf-8"), "user-owned marker\\n")


if __name__ == "__main__":
    unittest.main()
