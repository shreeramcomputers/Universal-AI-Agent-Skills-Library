"""Tests for the offline repository context-pack adapter."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from ai_repository_adapter import AdapterError, _collect_files, inventory, select_skills


class AdapterTests(unittest.TestCase):
    def make_repo(self, root: Path) -> None:
        (root / "skills" / "sample-skill" / "references").mkdir(parents=True)
        (root / "INDEX.md").write_text("# Index\n", encoding="utf-8")
        (root / "GLOBAL_RULES.md").write_text("# Rules\n", encoding="utf-8")
        (root / "SKILL_RULES.md").write_text("# Skill rules\n", encoding="utf-8")
        catalog = {"version": "1.0", "skills": [{"name": "sample-skill", "title": "Sample Engineering", "category": "engineering", "description": "Review Python security code safely.", "path": "skills/sample-skill/SKILL.md"}]}
        (root / "CATALOG.json").write_text(json.dumps(catalog), encoding="utf-8")
        (root / "skills" / "sample-skill" / "SKILL.md").write_text("# Sample\n[Reference](references/guide.md)\n", encoding="utf-8")
        (root / "skills" / "sample-skill" / "references" / "guide.md").write_text("Reference material.\n", encoding="utf-8")
        (root / "AI_CONTEXT.md").write_text("private user context must not enter pack", encoding="utf-8")

    def test_selects_skill_by_task_text(self):
        catalog = {"skills": [{"name": "api-security", "title": "API Security", "category": "security", "description": "Review API authentication."}]}
        self.assertEqual(select_skills(catalog, "Review API security", 2)[0]["name"], "api-security")

    def test_includes_shared_rules_skill_and_relative_reference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            content, files, metadata = _collect_files(root, "Python security code review", 2, 10, 20_000, 10_000)
            self.assertIn("GLOBAL_RULES.md", content)
            self.assertIn("skills/sample-skill/SKILL.md", content)
            self.assertIn("skills/sample-skill/references/guide.md", content)
            self.assertNotIn("AI_CONTEXT.md", content)
            self.assertEqual(metadata["selected_skills"], ["sample-skill"])
            self.assertEqual(len(files), len(content))

    def test_inventory_lists_paths_not_contents_and_excludes_ai_context(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            paths = [item["path"] for item in inventory(root)]
            self.assertIn("CATALOG.json", paths)
            self.assertNotIn("AI_CONTEXT.md", paths)

    def test_rejects_catalogue_path_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            catalog = json.loads((root / "CATALOG.json").read_text(encoding="utf-8"))
            catalog["skills"][0]["path"] = "../../outside/SKILL.md"
            (root / "CATALOG.json").write_text(json.dumps(catalog), encoding="utf-8")
            with self.assertRaises(AdapterError):
                _collect_files(root, "security", 1, 10, 20_000, 10_000)

    def test_secret_like_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            (root / "GLOBAL_RULES.md").write_text("API_KEY = 'abcdefghijklmno1234567890'", encoding="utf-8")
            with self.assertRaises(AdapterError):
                _collect_files(root, "security", 1, 10, 20_000, 10_000)

    def test_byte_budget_is_enforced(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            with self.assertRaises(AdapterError):
                _collect_files(root, "security", 1, 10, 1, 10_000)

    def test_symlink_is_not_followed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_repo(root)
            outside = root.parent / "outside-adapter-test.md"
            outside.write_text("outside", encoding="utf-8")
            link = root / "skills" / "sample-skill" / "references" / "link.md"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation unavailable on this platform")
            catalog = json.loads((root / "CATALOG.json").read_text(encoding="utf-8"))
            catalog["skills"][0]["path"] = "skills/sample-skill/SKILL.md"
            (root / "CATALOG.json").write_text(json.dumps(catalog), encoding="utf-8")
            self.assertNotIn("link.md", [item["path"] for item in inventory(root)])


if __name__ == "__main__":
    unittest.main()
