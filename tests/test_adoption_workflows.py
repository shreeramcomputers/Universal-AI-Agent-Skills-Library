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


if __name__ == "__main__":
    unittest.main()
