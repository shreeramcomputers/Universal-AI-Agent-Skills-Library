"""Tests for YAML parsing, interaction contracts, and redacted credential scanning."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skills import STRUCTURE_CHECKS, parse_frontmatter, scan_text_for_secrets, validate_skill


class FrontmatterTests(unittest.TestCase):
    def test_valid_nested_yaml_frontmatter(self):
        values, body = parse_frontmatter(
            '---\nname: sample-skill\ndescription: "A sample skill."\nlicense: CC-BY-4.0\n'
            'metadata:\n  author: example-org\n  version: "1.0"\nallowed-tools: "read search"\n---\n# Body\n'
        )
        self.assertEqual(values["name"], "sample-skill")
        self.assertEqual(values["metadata"]["version"], "1.0")
        self.assertEqual(values["allowed-tools"], "read search")
        self.assertIn("# Body", body)

    def test_structure_heading_aliases_are_recognized(self):
        body = """\
## When to use
## When not to use
## 1. Initial image inspection
## Review sequence
## Incident workflow
## Privacy controls
## Completion report
## 8. Quality assurance checklist
"""
        self.assertTrue(STRUCTURE_CHECKS["TRIGGER-POSITIVE"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["TRIGGER-NEGATIVE"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["INPUTS"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["WORKFLOW"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["FAILURE-HANDLING"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["SAFETY"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["OUTPUT"].search(body))
        self.assertTrue(STRUCTURE_CHECKS["ACCEPTANCE"].search(body))

    def test_missing_closing_delimiter(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\nname: missing\n")

    def test_duplicate_top_level_key_rejected(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\nname: first\nname: second\n---\n")

    def test_duplicate_nested_key_rejected(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\nname: sample-skill\ndescription: x\nmetadata:\n  version: one\n  version: two\n---\n")

    def test_aliases_anchors_and_explicit_tags_rejected(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\nname: &name sample-skill\ndescription: *name\n---\n")

    def test_metadata_values_must_be_strings(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\nname: sample-skill\ndescription: x\nmetadata:\n  version: 1\n---\n")

    def test_unknown_fields_are_forward_compatible(self):
        values, _ = parse_frontmatter("---\nname: sample-skill\ndescription: x\nfuture-field: true\n---\n")
        self.assertTrue(values["future-field"])

    def test_oversized_frontmatter_rejected(self):
        with self.assertRaises(ValueError):
            parse_frontmatter("---\nname: sample-skill\ndescription: " + ("x" * 17000) + "\n---\n")

    def test_invalid_name_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill = root / "skills" / "sample-skill"
            skill.mkdir(parents=True)
            for shared in ("GLOBAL_RULES.md", "SKILL_RULES.md", "AI_CONTEXT.md"):
                (root / shared).write_text("# shared\n", encoding="utf-8")
            content = (
                "---\nname: Invalid Name\ndescription: x\nlicense: CC-BY-4.0\n---\n"
                "## Mandatory interaction contract\nDo not invent facts. Ask exactly one concise question and never bundle questions. "
                "Do not blindly agree; verify factual claims. Separate verified facts. Report actions and tests truthfully.\n"
                "[Rules](../../GLOBAL_RULES.md) [Domain](../../SKILL_RULES.md) [Context](../../AI_CONTEXT.md)\n"
            )
            file = skill / "SKILL.md"
            file.write_text(content, encoding="utf-8")
            errors, _ = validate_skill(file, root)
            self.assertTrue(any("[NAME]" in error for error in errors))

    def test_valid_skill_contract_and_links_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            skill = root / "skills" / "sample-skill"
            skill.mkdir(parents=True)
            for shared in ("GLOBAL_RULES.md", "SKILL_RULES.md", "AI_CONTEXT.md"):
                (root / shared).write_text("# shared\n", encoding="utf-8")
            body = (
                "## Mandatory interaction contract\n"
                "Do not invent facts. Ask exactly one concise question and never bundle questions. "
                "Do not blindly agree; verify factual claims. Separate verified facts. "
                "Report actions and tests truthfully.\n"
                "## Use when\nUse for sample tasks.\n"
                "## Do not use when\nDo not use for unrelated tasks.\n"
                "## Inputs\nUse the supplied source.\n"
                "## Workflow\n1. Inspect.\n"
                "## Failure handling\nStop safely when blocked.\n"
                "## Safety\nUse safe inputs.\n"
                "## Output\nProvide evidence.\n"
                "## Acceptance criteria\nTests must pass.\n"
            )
            file = skill / "SKILL.md"
            file.write_text(
                "---\nname: sample-skill\ndescription: Sample.\nlicense: CC-BY-4.0\n"
                "metadata:\n  version: '1.0.0'\n---\n"
                + "[Rules](../../GLOBAL_RULES.md)\n"
                + "[Domain](../../SKILL_RULES.md)\n"
                + "[Context](../../AI_CONTEXT.md)\n"
                + body,
                encoding="utf-8",
            )
            errors, warnings = validate_skill(file, root)
            self.assertEqual(errors, [])
            self.assertEqual(warnings, [])


class CatalogueConsistencyTests(unittest.TestCase):
    def test_catalogue_skill_count_matches_entries_directories_and_routing_description(self):
        catalogue = json.loads((ROOT / "CATALOG.json").read_text(encoding="utf-8"))
        entries = catalogue["skills"]
        directories = sorted((ROOT / "skills").glob("*/SKILL.md"))
        names = [entry["name"] for entry in entries]
        skill_count = len(directories)

        self.assertEqual(catalogue["skill_count"], skill_count)
        self.assertEqual(len(entries), skill_count)
        self.assertEqual(len(set(names)), skill_count)
        self.assertEqual(
            sorted(directory.parent.name for directory in directories),
            sorted(names),
        )

        shared_files = catalogue["shared_files"]
        skill_rules = next(item for item in shared_files if item["name"] == "SKILL_RULES.md")
        self.assertIn(str(skill_count), skill_rules["purpose"])


class CredentialScanTests(unittest.TestCase):
    def test_synthetic_github_token_detected_by_rule_id(self):
        token = "ghp_" + ("A" * 36)
        self.assertIn("SECRET-GITHUB-TOKEN", scan_text_for_secrets("token=" + token))

    def test_scanner_does_not_return_secret_value(self):
        token = "ghp_" + ("B" * 36)
        findings = scan_text_for_secrets("token=" + token)
        self.assertEqual(findings, ["SECRET-GITHUB-TOKEN"])
        self.assertNotIn(token, str(findings))

    def test_owner_and_business_identifiers_are_not_hardcoded(self):
        from validate_skills import SECRET_PATTERNS
        patterns = " ".join(pattern.pattern for pattern in SECRET_PATTERNS.values()).lower()
        for phrase in ("gaurav", "daurala", "meerut", "shreeramcomputers"):
            self.assertNotIn(phrase, patterns)


if __name__ == "__main__":
    unittest.main()
