import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_SECTIONS = {
    "skills/project-reverse-engineering/SKILL.md": [
        "Archive and source-package intake",
        "Architecture reconstruction output",
    ],
    "skills/frontend-ui-engineering/SKILL.md": [
        "Responsive and browser-surface verification",
    ],
    "skills/php-shared-hosting-engineering/SKILL.md": [
        "Public entry points and private application structure",
        "API front controllers, connectors and route integrity",
    ],
    "skills/secure-rest-api-engineering/SKILL.md": [
        "Existing-client compatibility audit",
    ],
    "skills/browser-testing-and-automation/SKILL.md": [
        "Responsive and interaction test matrix",
    ],
    "skills/ci-cd-and-release-engineering/SKILL.md": [
        "Release archive and artifact verification",
    ],
    "skills/documentation-and-architecture-decisions/SKILL.md": [
        "Architecture baseline and project documentation",
        "Legal and policy page documentation",
    ],
    "skills/technical-research-and-source-verification/SKILL.md": [
        "Legal and policy research boundary",
    ],
    "skills/incremental-verification-and-evidence-ledger/SKILL.md": [
        "1. Evidence identity",
        "3. Reuse and invalidation workflow",
        "6. Validation scenarios",
    ],
    "skills/mariadb-database-engineering/SKILL.md": [
        "SQL dump pre-import inspection",
        "Required reference-data and status-seed integrity",
    ],
    "skills/android-extension-engineering/SKILL.md": [
        "Cross-artifact, endpoint and documentation integrity",
    ],
    "skills/youtube-content-and-trust-safety/SKILL.md": [
        "Claim and source ledger",
        "High-risk and time-sensitive content",
        "Originality, creator voice, and trend adaptation",
        "Title, thumbnail, and retention integrity",
        "Copyright, likeness, and asset clearance",
        "Comments, viewer privacy, and community safety",
        "Pre-publication trust and safety review",
        "Handoff to channel operations",
    ],
    "skills/youtube-channel-operations/SKILL.md": [
        "Niche intelligence and viral-pattern research",
        "Creator voice profile",
        "Hook, script, and retention design",
        "Title and thumbnail experimentation",
        "Video editing blueprint",
        "Long-form to Shorts repurposing",
        "Smart comment analysis and reply drafts",
        "Specialist capability map",
    ],
}


class AdoptionWorkflowTests(unittest.TestCase):
    def test_required_workflow_sections_exist(self):
        for path, headings in REQUIRED_SECTIONS.items():
            with self.subTest(path=path):
                content = (ROOT / path).read_text(encoding="utf-8")
                for heading in headings:
                    self.assertIn("## " + heading, content)

    def test_legal_standard_reference_exists(self):
        standard = ROOT / "docs/WEBSITE_PROJECT_PAGE_STANDARD.md"
        self.assertTrue(standard.is_file())

    def test_security_operations_docs_and_authentication_evidence_exist(self):
        for relative in (
            "SECURITY.md",
            "docs/INCIDENT_RESPONSE.md",
            "docs/SECURITY_SCANNING.md",
            "docs/CLIENT_COMPATIBILITY.md",
        ):
            with self.subTest(relative=relative):
                self.assertTrue((ROOT / relative).is_file())
        auth = (ROOT / "skills/authentication-and-session-security/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## Authentication event evidence", auth)
        self.assertIn("A 302 redirect followed by a dashboard 200 is not proof", auth)

    def test_php_single_renderer_migration_and_archive_scope_rules(self):
        skill = (ROOT / "skills/php-shared-hosting-engineering/SKILL.md").read_text(encoding="utf-8")
        self.assertIn('version: "3.5.0"', skill)
        for phrase in (
            "## Single-renderer and modular backend migrations",
            "observable response contract",
            "second renderer remains a concern",
            "Never convert a state-changing POST into GET",
            "## Source-archive identity and scope isolation",
            "Compute the actual SHA-256",
            "When the owner explicitly designates the current attachment as latest",
            "A strict CRM-only patch must not modify shared authentication libraries",
            "Mark live PHP-FPM",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_central_identity_skill_and_architecture_guide_exist(self):
    def test_api_route_connector_contract_is_mandatory(self):
        template = (ROOT / "docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md").read_text(encoding="utf-8")
        php = (ROOT / "skills/php-shared-hosting-engineering/SKILL.md").read_text(encoding="utf-8")
        rules = (ROOT / "SKILL_RULES.md").read_text(encoding="utf-8")
        index = (ROOT / "INDEX.md").read_text(encoding="utf-8")
        self.assertIn("**Version:** 3.7.0", template)
        for phrase in (
            "### 33.1 API route and connector contract",
            "### 33.2 API connector acceptance and compatibility tests",
            "### 40.4 API routing and connector verification",
            "frontend/API client",
            "target Web-SAPI",
            "Multipart uploads",
            "Direct requests to connector implementation filenames",
            "API-LIFECYCLE",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, template)
        self.assertIn('version: "3.5.0"', php)
        for phrase in (
            "## API front controllers, connectors and route integrity",
            "Preserve the complete request contract",
            "multipart",
            "actual target Web-SAPI/PHP-FPM handler",
            "connector implementation filenames",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, php)
        self.assertIn("### 1.6 API routing and connector contracts", rules)
        self.assertIn("host route/connector", index)
        self.assertIn("target Web-SAPI in staging", index)

    def test_central_identity_skill_and_architecture_guide_exist(self):
        skill = ROOT / "skills/central-identity-and-access-management/SKILL.md"
        guide = ROOT / "docs/CENTRAL_IDENTITY_AND_ACCESS_ARCHITECTURE.md"
        self.assertTrue(skill.is_file())
        self.assertTrue(guide.is_file())
        for guide_path in ("docs/ALL_SKILLS_GUIDE_EN.md", "docs/ALL_SKILLS_GUIDE_HINGLISH.md"):
            self.assertIn("central-identity-and-access-management", (ROOT / guide_path).read_text(encoding="utf-8"))
        skill_text = skill.read_text(encoding="utf-8")
        self.assertIn("platform_admin", skill_text)
        self.assertIn("machine identity", skill_text.lower())

    def test_privileged_relying_party_factor_is_distinct_from_central_mfa(self):
        auth = (ROOT / "skills/authentication-and-session-security/SKILL.md").read_text(encoding="utf-8")
        guide = (ROOT / "docs/CENTRAL_IDENTITY_AND_ACCESS_ARCHITECTURE.md").read_text(encoding="utf-8")
        self.assertIn('version: "3.9.0"', auth)
        for phrase in (
            "## Privileged relying-party factor requirements",
            "Only after that gate succeeds",
            "central MFA is OFF or the central flow used TOTP",
            "purpose and audience",
            "one-time consumption",
            "wrong-purpose proof",
            "profile/contact re-verification separate",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, auth)
        for phrase in (
            "### Privileged relying-party factor policy",
            "Central MFA is OFF",
            "Central TOTP completed",
            "Do not use a generic",
            "Do not weaken either factor",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guide)

    def test_evidence_ledger_states_and_catalogue_route(self):
        skill = (ROOT / "skills/incremental-verification-and-evidence-ledger/SKILL.md").read_text(encoding="utf-8")
        for state in ("PASS", "FAIL", "BLOCKED", "UNVERIFIED", "NOT APPLICABLE", "STALE", "INVALIDATED"):
            with self.subTest(state=state):
                self.assertIn("`" + state + "`", skill)
        for delivery_state in ("PATCH PREPARED — NOT DEPLOYED", "STAGING VERIFIED", "PRODUCTION DEPLOYED", "PRODUCTION VERIFIED"):
            with self.subTest(delivery_state=delivery_state):
                self.assertIn(delivery_state, skill)
        catalog = json.loads((ROOT / "CATALOG.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["skill_count"], len(catalog["skills"]))
        self.assertIn("incremental-verification-and-evidence-ledger", {item["name"] for item in catalog["skills"]})
        self.assertIn("central-identity-and-access-management", {item["name"] for item in catalog["skills"]})
        self.assertIn("youtube-channel-operations", {item["name"] for item in catalog["skills"]})
        self.assertTrue((ROOT / "skills/youtube-channel-operations/SKILL.md").is_file())
        yt_skill = (ROOT / "skills/youtube-channel-operations/SKILL.md").read_text(encoding="utf-8")
        self.assertIn('version: "1.3.0"', yt_skill)
        self.assertIn("never a deliverable or guarantee", yt_skill)
        self.assertIn("Do not claim automatic extraction or export", yt_skill)
        rules = (ROOT / "SKILL_RULES.md").read_text(encoding="utf-8")
        self.assertIn("| incremental-verification-and-evidence-ledger |", rules)
        self.assertIn("| central-identity-and-access-management |", rules)
        self.assertIn("| youtube-channel-operations |", rules)
        safety_skill = (ROOT / "skills/youtube-content-and-trust-safety/SKILL.md").read_text(encoding="utf-8")
        self.assertIn('version: "3.3.0"', safety_skill)
        self.assertIn("claim and source ledger", safety_skill.lower())
        self.assertIn("Channel operations must not bypass a blocked content-safety review.", safety_skill)

    def test_central_auth_handoff_uniform_permissions_and_helper_boundaries(self):
        ciam = (ROOT / "skills/central-identity-and-access-management/SKILL.md").read_text(encoding="utf-8")
        php = (ROOT / "skills/php-shared-hosting-engineering/SKILL.md").read_text(encoding="utf-8")
        review = (ROOT / "skills/code-review-and-quality/SKILL.md").read_text(encoding="utf-8")
        tdd = (ROOT / "skills/test-driven-development/SKILL.md").read_text(encoding="utf-8")
        self.assertIn('version: "1.2.0"', ciam)
        self.assertIn("## Uniform application permission profile option", ciam)
        self.assertIn("## Custom one-time handoff fallback", ciam)
        self.assertIn("at most one successful consumption", ciam)
        self.assertIn('version: "3.5.0"', php)
        self.assertIn("## Shared authentication helpers and workflow processors", php)
        self.assertIn("whole login processor", php)
        self.assertIn('version: "3.1.0"', review)
        self.assertIn("## Shared-helper extraction review", review)
        self.assertIn('version: "3.2.0"', tdd)
        self.assertIn("same allowed action set", tdd)


if __name__ == "__main__":
    unittest.main()
