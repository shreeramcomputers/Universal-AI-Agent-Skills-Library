"""Tests for repository-level version validation."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_repository_version import (
    VersionValidationError, compare_semver, parse_semver, validate_manifest, validate_transition
)


class SemVerTests(unittest.TestCase):
    def test_valid_stable_version(self):
        self.assertEqual(parse_semver("4.1.0"), (4, 1, 0))

    def test_rejects_invalid_versions(self):
        for value in ("4.1", "04.1.0", "4.01.0", "4.1.0.2", "4.1.0-01"):
            with self.subTest(value=value), self.assertRaises(VersionValidationError):
                parse_semver(value)

    def test_semver_prerelease_precedence(self):
        self.assertLess(compare_semver("4.1.1-alpha.1", "4.1.1-alpha.2"), 0)
        self.assertLess(compare_semver("4.1.1-alpha.2", "4.1.1-rc.1"), 0)
        self.assertLess(compare_semver("4.1.1-rc.1", "4.1.1"), 0)
        self.assertLess(compare_semver("4.1.1-alpha.2", "4.1.1-alpha.10"), 0)
        self.assertLess(compare_semver("4.1.1-alpha", "4.1.1-alpha.1"), 0)

    def test_build_metadata_does_not_change_precedence(self):
        self.assertEqual(compare_semver("4.1.1+build.1", "4.1.1+build.2"), 0)


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "INDEX.md").write_text(
            "**Repository version:** 4.1.0 | **AI Repository Context Version:** 1.2.0\n",
            encoding="utf-8",
        )
        (self.root / "CATALOG.json").write_text('{"version":"2.3.0"}', encoding="utf-8")
        (self.root / "GLOBAL_RULES.md").write_text("**Version:** 3.4.0\n", encoding="utf-8")
        (self.root / "SKILL_RULES.md").write_text("**Version:** 5.6.0\n", encoding="utf-8")
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\n## 4.1.0 — 2026-12-14\n",
            encoding="utf-8",
        )
        self.write_manifest()

    def tearDown(self):
        self.temp.cleanup()

    def write_manifest(self):
        manifest = {
            "repository": "shreeramcomputers/Universal-AI-Agent-Skills-Library",
            "version": "4.1.0",
            "release_date": "2026-12-14",
            "versioning": "SemVer 2.0.0",
            "components": {
                "ai_repository_context": "1.2.0",
                "catalogue": "2.3.0",
                "global_rules": "3.4.0",
                "skill_rules": "5.6.0",
            },
        }
        (self.root / "VERSION.json").write_text(json.dumps(manifest), encoding="utf-8")

    def test_manifest_passes(self):
        self.assertEqual(validate_manifest(self.root)["version"], "4.1.0")

    def test_release_date_requires_exact_calendar_format(self):
        manifest_path = self.root / "VERSION.json"
        for value in ("20261214", "2026-W50-1", "2026-1-14", "2026-02-30"):
            with self.subTest(value=value):
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                manifest["release_date"] = value
                manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
                with self.assertRaises(VersionValidationError):
                    validate_manifest(self.root)
        self.write_manifest()

    def test_component_mismatch_fails(self):
        (self.root / "CATALOG.json").write_text('{"version":"2.3.1"}', encoding="utf-8")
        with self.assertRaises(VersionValidationError):
            validate_manifest(self.root)

    def test_changelog_mismatch_fails(self):
        (self.root / "CHANGELOG.md").write_text(
            "# Changelog\n\n## Unreleased\n\n## 4.0.0 — 2026-11-25\n",
            encoding="utf-8",
        )
        with self.assertRaises(VersionValidationError):
            validate_manifest(self.root)


class TransitionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.git("init", "--quiet")
        self.git("config", "user.name", "Version Tests")
        self.git("config", "user.email", "version-tests@example.invalid")

    def tearDown(self):
        self.temp.cleanup()

    def git(self, *args):
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, text=True, capture_output=True
        )

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-m", message)
        return self.git("rev-parse", "HEAD").stdout.strip()

    def manifest(self, version):
        (self.root / "VERSION.json").write_text(
            json.dumps({"version": version}), encoding="utf-8"
        )

    def test_changed_files_require_version_increase(self):
        self.manifest("1.0.0")
        (self.root / "README.md").write_text("before", encoding="utf-8")
        base = self.commit("baseline")
        (self.root / "README.md").write_text("after", encoding="utf-8")
        self.commit("change without version")
        with self.assertRaises(VersionValidationError):
            validate_transition(self.root, base)
        self.manifest("1.0.1")
        self.commit("bump version")
        validate_transition(self.root, base)

    def test_version_decrease_fails(self):
        self.manifest("2.0.0")
        (self.root / "README.md").write_text("before", encoding="utf-8")
        base = self.commit("baseline")
        self.manifest("1.9.9")
        (self.root / "README.md").write_text("after", encoding="utf-8")
        self.commit("downgrade")
        with self.assertRaises(VersionValidationError):
            validate_transition(self.root, base)

    def test_pre_manifest_base_is_initial_baseline(self):
        (self.root / "README.md").write_text("before", encoding="utf-8")
        base = self.commit("pre-version baseline")
        self.manifest("1.0.0")
        self.commit("introduce manifest")
        validate_transition(self.root, base)

    def test_prerelease_increment_is_accepted(self):
        self.manifest("4.1.1-alpha.1")
        (self.root / "README.md").write_text("before", encoding="utf-8")
        base = self.commit("prerelease baseline")
        self.manifest("4.1.1-alpha.2")
        (self.root / "README.md").write_text("after", encoding="utf-8")
        self.commit("increment prerelease")
        validate_transition(self.root, base)

    def test_release_after_release_candidate_is_accepted(self):
        self.manifest("4.1.1-rc.1")
        (self.root / "README.md").write_text("before", encoding="utf-8")
        base = self.commit("release candidate baseline")
        self.manifest("4.1.1")
        (self.root / "README.md").write_text("after", encoding="utf-8")
        self.commit("stable release")
        validate_transition(self.root, base)

    def test_prerelease_after_stable_is_rejected(self):
        self.manifest("4.1.1")
        (self.root / "README.md").write_text("before", encoding="utf-8")
        base = self.commit("stable baseline")
        self.manifest("4.1.1-alpha.1")
        (self.root / "README.md").write_text("after", encoding="utf-8")
        self.commit("move backwards to prerelease")
        with self.assertRaises(VersionValidationError):
            validate_transition(self.root, base)


if __name__ == "__main__":
    unittest.main()
