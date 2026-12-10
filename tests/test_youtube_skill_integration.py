"""Regression tests for the YouTube Skills no-API integration."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
YOUTUBE_SKILLS = {
    "youtube-channel-operations": {
        "path": "skills/youtube-channel-operations/SKILL.md",
        "version": 'version: "1.3.0"',
    },
    "youtube-content-and-trust-safety": {
        "path": "skills/youtube-content-and-trust-safety/SKILL.md",
        "version": 'version: "3.3.0"',
    },
}
YOUTUBE_DOCS = (
    "docs/YOUTUBE_NO_API_OPERATING_MODEL.md",
    "docs/YOUTUBE_OPERATIONS_TEMPLATES.md",
)


class YouTubeCatalogueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = json.loads((ROOT / "CATALOG.json").read_text(encoding="utf-8"))
        cls.entries = cls.catalogue["skills"]
        cls.names = [item["name"] for item in cls.entries]

    def test_catalogue_version_count_and_unique_names(self):
        self.assertEqual(self.catalogue["version"], "4.5.2")
        self.assertEqual(self.catalogue["skill_count"], 48)
        self.assertEqual(len(self.entries), 48)
        self.assertEqual(len(self.names), len(set(self.names)))

    def test_exactly_two_existing_youtube_skills_are_registered(self):
        names = sorted(name for name in self.names if name.startswith("youtube-"))
        self.assertEqual(
            names,
            ["youtube-channel-operations", "youtube-content-and-trust-safety"],
        )
        for name, expected in YOUTUBE_SKILLS.items():
            entry = next(item for item in self.entries if item["name"] == name)
            self.assertEqual(entry["path"], expected["path"])
            self.assertTrue((ROOT / entry["path"]).is_file())
            self.assertTrue(entry["description"].strip())


class YouTubeSkillIntegrationTests(unittest.TestCase):
    def test_channel_operations_skill_version_size_and_no_api_rule(self):
        path = ROOT / YOUTUBE_SKILLS["youtube-channel-operations"]["path"]
        text = path.read_text(encoding="utf-8")
        self.assertIn(YOUTUBE_SKILLS["youtube-channel-operations"]["version"], text)
        self.assertLessEqual(len(text.splitlines()), 500)
        self.assertIn("This project uses no YouTube APIs", text)
        self.assertIn("YouTube API", text)
        self.assertNotIn("For API-backed work", text)
        self.assertNotIn("videos.insert", text)
        self.assertNotIn("videos.update", text)
        self.assertNotIn("OAuth scope", text)

    def test_channel_operations_links_to_non_api_references(self):
        path = ROOT / YOUTUBE_SKILLS["youtube-channel-operations"]["path"]
        text = path.read_text(encoding="utf-8")
        for link in (
            "../../docs/YOUTUBE_NO_API_OPERATING_MODEL.md",
            "../../docs/YOUTUBE_OPERATIONS_TEMPLATES.md",
            "../../docs/CLIENT_COMPATIBILITY.md",
            "../youtube-content-and-trust-safety/SKILL.md",
        ):
            with self.subTest(link=link):
                self.assertIn(link, text)
                self.assertTrue((path.parent / link).resolve().is_file(), link)

    def test_lifecycle_states_remain_separate(self):
        text = (ROOT / YOUTUBE_SKILLS["youtube-channel-operations"]["path"]).read_text(encoding="utf-8")
        for state in (
            "DISCOVERED", "SELECTED", "READ", "IMPORTED",
            "INSTALLED", "ACTIVE", "VALIDATED", "CLIENT_TESTED",
        ):
            with self.subTest(state=state):
                self.assertIn(state, text)

    def test_shared_youtube_rules_enforce_no_api_model(self):
        text = (ROOT / "SKILL_RULES.md").read_text(encoding="utf-8")
        section = text.split("### 15.2 YouTube channel operations", 1)[1].split(
            "## 16. Memory and context governance", 1
        )[0]
        self.assertIn("strict no-API model", section)
        self.assertIn("manual YouTube Studio workflows", section)
        self.assertIn("unknown mechanism", section)
        self.assertNotIn("OAuth scopes", section)
        self.assertIn("do not require API documentation or API behavior", section)

    def test_trust_safety_skill_has_current_policy_checkpoints(self):
        path = ROOT / YOUTUBE_SKILLS["youtube-content-and-trust-safety"]["path"]
        text = path.read_text(encoding="utf-8")
        self.assertIn(YOUTUBE_SKILLS["youtube-content-and-trust-safety"]["version"], text)
        for phrase in (
            "inauthentic content",
            "reused content",
            "made for kids",
            "synthetic media",
            "minimal discovery role",
            "Copyright and monetization are separate reviews",
            "YOUTUBE_NO_API_OPERATING_MODEL.md",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), text.lower())

    def test_no_api_model_prohibits_all_youtube_api_access(self):
        text = (ROOT / YOUTUBE_DOCS[0]).read_text(encoding="utf-8")
        for phrase in (
            "does not use or integrate YouTube APIs",
            "YouTube Data API v3",
            "YouTube Analytics API",
            "YouTube Reporting API",
            "API keys or Google Cloud API credentials",
            "Do not ask the owner for YouTube/Google passwords",
            "Manual YouTube Studio workflow",
            "owner-supplied exports",
            "no-API",
            "never substitute an API",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), text.lower())

    def test_operations_templates_cover_all_required_manual_workflows(self):
        text = (ROOT / YOUTUBE_DOCS[1]).read_text(encoding="utf-8")
        for heading in (
            "1. Research evidence record",
            "2. Channel audit",
            "3. Channel strategy and video brief",
            "4. SEO and metadata review",
            "5. Thumbnail review",
            "6. Publishing preflight",
            "7. Manual Studio analytics report",
            "8. Comment review queue",
            "9. Shorts brief",
            "10. Live-stream run sheet",
            "11. Manual workflow / UI assistance proposal",
            "12. Cross-client compatibility evidence",
            "13. No-API boundary declaration",
        ):
            with self.subTest(heading=heading):
                self.assertIn("## " + heading, text)

    def test_public_youtube_files_have_no_credentials_or_private_keys(self):
        paths = [
            ROOT / YOUTUBE_SKILLS["youtube-channel-operations"]["path"],
            ROOT / YOUTUBE_SKILLS["youtube-content-and-trust-safety"]["path"],
            ROOT / YOUTUBE_DOCS[0],
            ROOT / YOUTUBE_DOCS[1],
        ]
        patterns = (
            re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
            re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
            re.compile(r"\bgithub_pat_[A-Za-z0-9_]{40,}\b"),
            re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
            re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}={0,2}"),
        )
        for path in paths:
            content = path.read_text(encoding="utf-8")
            for pattern in patterns:
                with self.subTest(path=path.name, pattern=pattern.pattern):
                    self.assertIsNone(pattern.search(content))

    def test_index_and_readme_route_non_api_documents(self):
        index = (ROOT / "INDEX.md").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for path in YOUTUBE_DOCS:
            with self.subTest(path=path):
                self.assertIn(path, index)
                self.assertIn(path, readme)
                self.assertTrue((ROOT / path).is_file())
        self.assertNotIn("YOUTUBE_API_OAUTH_AND_POLICY.md", index)
        self.assertNotIn("YOUTUBE_API_OAUTH_AND_POLICY.md", readme)


if __name__ == "__main__":
    unittest.main()
