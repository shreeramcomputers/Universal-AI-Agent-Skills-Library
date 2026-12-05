"""Safety tests for the skill installer; all writes use temporary destinations."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import install_skill


class InstallerSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.destination = Path(self.temp.name) / ".agents" / "skills"

    def tearDown(self):
        self.temp.cleanup()

    def run_installer(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = install_skill.main([*args, "--destination", str(self.destination)])
        return code, output.getvalue()

    def test_dry_run_does_not_create_destination(self):
        code, output = self.run_installer("--skill", "project-reverse-engineering", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("DRY RUN", output)
        self.assertFalse(self.destination.exists())

    def test_existing_target_refused_without_force(self):
        self.destination.mkdir(parents=True)
        existing = self.destination / "project-reverse-engineering"
        existing.mkdir()
        marker = existing / "user-note.txt"
        marker.write_text("keep me", encoding="utf-8")
        code, output = self.run_installer("--skill", "project-reverse-engineering")
        self.assertEqual(code, 2)
        self.assertIn("Refusing to overwrite", output)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep me")

    def test_force_keeps_recoverable_backup_and_preserves_ai_context(self):
        shared = self.destination.parent
        shared.mkdir(parents=True)
        old_rule = shared / "GLOBAL_RULES.md"
        old_rule.write_text("owner custom rule", encoding="utf-8")
        context = shared / "AI_CONTEXT.md"
        context.write_text("private owner context", encoding="utf-8")
        self.destination.mkdir()
        existing = self.destination / "project-reverse-engineering"
        existing.mkdir()
        (existing / "user-note.txt").write_text("owner data", encoding="utf-8")

        code, output = self.run_installer("--skill", "project-reverse-engineering", "--force", "--yes")
        self.assertEqual(code, 0, output)
        self.assertTrue((self.destination / "project-reverse-engineering" / "SKILL.md").is_file())
        self.assertIn("Previous targets backed up at:", output)
        self.assertEqual(context.read_text(encoding="utf-8"), "private owner context")
        backup_line = next(line for line in output.splitlines() if line.startswith("Previous targets backed up at:"))
        backup_root = Path(backup_line.split(": ", 1)[1])
        self.assertEqual((backup_root / "GLOBAL_RULES.md").read_text(encoding="utf-8"), "owner custom rule")
        self.assertEqual((backup_root / "skills" / "project-reverse-engineering" / "user-note.txt").read_text(encoding="utf-8"), "owner data")
        self.assertTrue((backup_root / "BACKUP_MANIFEST.json").is_file())

    def test_force_replaces_symlink_without_touching_its_external_target(self):
        self.destination.mkdir(parents=True)
        external = Path(self.temp.name) / "external-owned-directory"
        external.mkdir()
        marker = external / "keep.txt"
        marker.write_text("external owner data", encoding="utf-8")
        target = self.destination / "project-reverse-engineering"
        target.symlink_to(external, target_is_directory=True)

        code, output = self.run_installer("--skill", "project-reverse-engineering", "--force", "--yes")
        self.assertEqual(code, 0, output)
        self.assertFalse(target.is_symlink())
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertEqual(marker.read_text(encoding="utf-8"), "external owner data")
        backup_line = next(line for line in output.splitlines() if line.startswith("Previous targets backed up at:"))
        backup_target = Path(backup_line.split(": ", 1)[1]) / "skills" / "project-reverse-engineering"
        self.assertTrue(backup_target.is_symlink())

    def test_partial_install_failure_restores_existing_targets(self):
        shared = self.destination.parent
        shared.mkdir(parents=True)
        old_rule = shared / "GLOBAL_RULES.md"
        old_rule.write_text("original shared rule", encoding="utf-8")
        self.destination.mkdir()
        existing = self.destination / "project-reverse-engineering"
        existing.mkdir()
        marker = existing / "owner-file.txt"
        marker.write_text("original skill data", encoding="utf-8")

        original_replace = Path.replace
        calls = {"count": 0}

        def fail_second_replace(path, target):
            calls["count"] += 1
            if calls["count"] == 2:
                raise OSError("simulated staging promotion failure")
            return original_replace(path, target)

        with patch.object(Path, "replace", fail_second_replace):
            code, output = self.run_installer("--skill", "project-reverse-engineering", "--force", "--yes")

        self.assertEqual(code, 1)
        self.assertIn("Installation failed", output)
        self.assertEqual(old_rule.read_text(encoding="utf-8"), "original shared rule")
        self.assertEqual(marker.read_text(encoding="utf-8"), "original skill data")
        self.assertTrue((existing / "SKILL.md").is_file() is False)


    def test_force_requires_confirmation_in_non_interactive_use(self):
        self.destination.mkdir(parents=True)
        target = self.destination / "project-reverse-engineering"
        target.mkdir()
        marker = target / "owner.txt"
        marker.write_text("keep", encoding="utf-8")
        code, output = self.run_installer("--skill", "project-reverse-engineering", "--force")
        self.assertEqual(code, 2)
        self.assertIn("without --yes", output)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_backup_failure_blocks_replacement(self):
        self.destination.mkdir(parents=True)
        target = self.destination / "project-reverse-engineering"
        target.mkdir()
        marker = target / "owner.txt"
        marker.write_text("keep", encoding="utf-8")
        original_copy = install_skill._copy

        def fail_backup(source, destination):
            if ".skill-install-backups" in destination.parts:
                raise OSError("simulated backup failure")
            return original_copy(source, destination)

        with patch.object(install_skill, "_copy", side_effect=fail_backup):
            code, output = self.run_installer("--skill", "project-reverse-engineering", "--force", "--yes")
        self.assertEqual(code, 1)
        self.assertIn("simulated backup failure", output)
        self.assertEqual(marker.read_text(encoding="utf-8"), "keep")
        self.assertFalse((target / "SKILL.md").exists())

    def test_second_force_run_is_idempotent_and_creates_no_backup(self):
        code, first_output = self.run_installer("--skill", "project-reverse-engineering")
        self.assertEqual(code, 0, first_output)
        backups = self.destination.parent / ".skill-install-backups"
        before = sorted(backups.iterdir()) if backups.exists() else []
        code, second_output = self.run_installer("--skill", "project-reverse-engineering", "--force", "--yes")
        self.assertEqual(code, 0, second_output)
        after = sorted(backups.iterdir()) if backups.exists() else []
        self.assertIn("No changes required", second_output)
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
