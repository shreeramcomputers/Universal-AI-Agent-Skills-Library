"""Unit tests for installing the shared application lifecycle guide."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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
            installed_skill = workdir / ".agents" / "skills" / "spec-driven-development" / "SKILL.md"
            installed_doc = workdir / ".agents" / "docs" / "APPLICATION_DELIVERY_LIFECYCLE.md"
            source_doc = ROOT / "docs" / "APPLICATION_DELIVERY_LIFECYCLE.md"
            self.assertTrue(installed_skill.is_file())
            self.assertTrue(installed_doc.is_file())
            self.assertEqual(installed_doc.read_bytes(), source_doc.read_bytes())

    def test_existing_lifecycle_guide_is_not_overwritten_without_force(self):
        with tempfile.TemporaryDirectory() as temp:
            workdir = Path(temp)
            installed_doc = workdir / ".agents" / "docs" / "APPLICATION_DELIVERY_LIFECYCLE.md"
            installed_doc.parent.mkdir(parents=True)
            marker = "user-owned marker\\n"
            installed_doc.write_text(marker, encoding="utf-8")
            result = self.run_installer(workdir)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(installed_doc.read_text(encoding="utf-8"), marker)


if __name__ == "__main__":
    unittest.main()
