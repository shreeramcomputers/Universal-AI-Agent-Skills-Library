"""Unit tests for shared Skill boilerplate synchronization; synthetic fixtures only."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import sync_skill_boilerplate as sb

HEAD = "## Shared block"
CANON = "Same text everywhere."


def make_skill(root: Path, name: str, block: str, tail: str = "## Output\nDone.\n") -> Path:
    path = root / name / "SKILL.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\nname: {name}\n---\n{HEAD}\n{block}\n\n{tail}", encoding="utf-8")
    return path


class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.old = sb.SKILLS
        sb.SKILLS = self.root
        self.addCleanup(lambda: setattr(sb, "SKILLS", self.old))
        self.config = {"groups": {"g": {"heading": HEAD, "canonical": CANON, "members": ["alpha", "beta"]}}}

    def test_check_passes_when_identical(self):
        make_skill(self.root, "alpha", CANON)
        make_skill(self.root, "beta", CANON)
        self.assertEqual(sb.check(self.config), [])

    def test_check_detects_drift_and_missing(self):
        make_skill(self.root, "alpha", "Slightly different text.")
        problems = sb.check(self.config)
        self.assertEqual(len(problems), 2)
        self.assertTrue(any("differs" in p for p in problems))
        self.assertTrue(any("not found" in p for p in problems))

    def test_write_fixes_drift_and_preserves_other_content(self):
        path = make_skill(self.root, "alpha", "Old text.")
        make_skill(self.root, "beta", CANON)
        self.assertEqual(sb.write(self.config), ["alpha/SKILL.md"])
        updated = path.read_text(encoding="utf-8")
        self.assertIn(CANON, updated)
        self.assertIn("## Output\nDone.", updated)
        self.assertIn("name: alpha", updated)
        self.assertEqual(sb.check(self.config), [])
        self.assertEqual(sb.write(self.config), [])

    def test_write_preflight_prevents_partial_changes(self):
        first = make_skill(self.root, "alpha", "Old text.")
        before = first.read_bytes()
        second = self.root / "beta" / "SKILL.md"
        second.parent.mkdir()
        second.write_text("---\nname: beta\n---\nNo shared block.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "preflight failed"):
            sb.write(self.config)
        self.assertEqual(first.read_bytes(), before)

    def test_write_rolls_back_if_replace_fails(self):
        first = make_skill(self.root, "alpha", "Old alpha.")
        second = make_skill(self.root, "beta", "Old beta.")
        before = {first: first.read_bytes(), second: second.read_bytes()}
        real_replace = sb.os.replace
        calls = 0
        def flaky_replace(src, dst):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated disk failure")
            return real_replace(src, dst)
        with patch.object(sb.os, "replace", side_effect=flaky_replace):
            with self.assertRaisesRegex(RuntimeError, "write failed"):
                sb.write(self.config)
        for path, content in before.items():
            self.assertEqual(path.read_bytes(), content)

    def test_duplicate_heading_is_rejected(self):
        path = make_skill(self.root, "alpha", CANON)
        path.write_text(path.read_text() + f"\n{HEAD}\nsecond copy\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate section"):
            sb.get_section(path.read_text(), HEAD)

    def test_unmanaged_variant_is_reported_not_changed(self):
        make_skill(self.root, "alpha", CANON)
        make_skill(self.root, "beta", CANON)
        own = make_skill(self.root, "gamma", "Reviewed custom wording.")
        before = own.read_bytes()
        self.assertTrue(any("gamma" in line and "unmanaged" in line for line in sb.report(self.config)))
        sb.write(self.config)
        self.assertEqual(own.read_bytes(), before)

    def test_unsafe_member_and_symlink_escape_rejected(self):
        with self.assertRaises(ValueError):
            sb.skill_path("../etc")
        outside = self.root.parent / (self.root.name + "-outside")
        outside.mkdir(exist_ok=True)
        (self.root / "escape").symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "escapes"):
            sb.skill_path("escape")

    def test_config_validation_rejects_wrong_types_and_heading_content(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "bad.json"
            bad_configs = [
                {"groups": []},
                {"groups": {"g": {"heading": "## H", "canonical": "x", "members": "alpha"}}},
                {"groups": {"g": {"heading": "## H", "canonical": "x\n## Y", "members": ["alpha"]}}},
                {"groups": {"g": {"heading": "## H", "canonical": "x", "members": ["../alpha"]}}},
            ]
            for bad in bad_configs:
                path.write_text(json.dumps(bad), encoding="utf-8")
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    sb.load_config(path)

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "duplicate.json"
            path.write_text('{"groups": {}, "groups": {}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                sb.load_config(path)


if __name__ == "__main__":
    unittest.main()
