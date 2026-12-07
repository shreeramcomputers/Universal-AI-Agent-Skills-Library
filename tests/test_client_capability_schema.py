"""Contract tests for the UACS client capability JSON Schema."""
import copy
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "schemas" / "client-capability.schema.json"


class ClientCapabilitySchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        cls.validator = Draft202012Validator(
            cls.schema,
            format_checker=FormatChecker(),
        )

    def valid_record(self):
        statuses = {
            "skill_discovery": "NOT_RUN",
            "native_install": "NOT_RUN",
            "relative_references": "NOT_RUN",
            "shared_rules": "NOT_RUN",
            "github_read": "NOT_RUN",
            "github_write": "NOT_RUN",
            "private_memory_read": "NOT_RUN",
            "private_memory_write": "NOT_RUN",
            "background_sync": "NOT_RUN",
        }
        return {
            "client": "Generic AI client",
            "version": None,
            "platform": None,
            "tested_at": "2026-12-07T12:00:00Z",
            "source_commit": "a" * 40,
            "capabilities": statuses,
            "evidence_status": "NOT_RUN",
            "evidence": [],
            "limitations": ["No client runtime test has been performed."],
        }

    def assert_invalid(self, record):
        self.assertTrue(
            list(self.validator.iter_errors(record)),
            "The malformed capability record was unexpectedly accepted.",
        )

    def test_schema_is_valid_draft_2020_12(self):
        self.assertEqual(
            self.schema["$schema"],
            "https://json-schema.org/draft/2020-12/schema",
        )
        Draft202012Validator.check_schema(self.schema)

    def test_valid_minimal_capability_record(self):
        record = self.valid_record()
        self.assertEqual(list(self.validator.iter_errors(record)), [])

    def test_rejects_unknown_capability_status(self):
        record = self.valid_record()
        record["capabilities"]["github_write"] = "ALWAYS_ALLOWED"
        self.assert_invalid(record)

    def test_rejects_invalid_source_commit(self):
        record = self.valid_record()
        record["source_commit"] = "not-a-git-sha"
        self.assert_invalid(record)

    def test_rejects_invalid_date_time_format(self):
        record = self.valid_record()
        record["tested_at"] = "not-a-date"
        self.assert_invalid(record)

    def test_rejects_missing_required_capability(self):
        record = self.valid_record()
        del record["capabilities"]["private_memory_read"]
        self.assert_invalid(record)

    def test_rejects_unrecognised_top_level_property(self):
        record = self.valid_record()
        record["access_token"] = "synthetic-never-a-real-secret"
        self.assert_invalid(record)

    def test_rejects_invalid_nested_object_property(self):
        record = self.valid_record()
        record["capabilities"]["unexpected"] = "PASS"
        self.assert_invalid(record)


if __name__ == "__main__":
    unittest.main()
