"""Regression tests for the project-scoped append-only verification ledger."""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_project_verification_ledger import validate_ledger, validate_ledger_data
from update_project_verification_ledger import append_entry


class ProjectVerificationLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "schemas").mkdir()
        (self.root / "architecture").mkdir()
        shutil.copy(ROOT / "schemas/project-verification-ledger.schema.json", self.root / "schemas/project-verification-ledger.schema.json")
        self.ledger_path = self.root / "architecture/project-verification-ledger.json"
        self.ledger = {
            "schema_version": "1.0.0",
            "project": {"id": "synthetic-project", "source_revision": "a" * 40, "updated_at": "2026-12-17T00:00:00Z"},
            "storage": {"kind": "private_project_repository", "scope": "project", "access_controlled": True, "secrets_allowed": False, "customer_data_allowed": False},
            "checks": [],
            "events": [],
        }
        self.ledger_path.write_text(json.dumps(self.ledger), encoding="utf-8")
        self.evidence_path = self.root / "evidence.txt"
        self.evidence_path.write_text("synthetic test evidence\n", encoding="utf-8")
        self.now = datetime.now(timezone.utc)

    def tearDown(self):
        self.temp.cleanup()

    def make_entry(self, status="PASS", entry_id="entry-001", check_id="frontend-api-contract"):
        checked = self.now - timedelta(minutes=5)
        entry = {
            "entry_id": entry_id,
            "check_id": check_id,
            "claim": "Synthetic endpoint contract test passed.",
            "status": status,
            "severity": "high",
            "scope": ["frontend/api-client.js", "backend/api.php"],
            "source_revision": "b" * 40,
            "fingerprints": {"source_tree": "a" * 64, "api_contract": "b" * 64},
            "dependencies": ["frontend/api-client.js", "backend/api.php"],
            "environment": "synthetic-test",
            "toolchain": {"python": "3.x", "runner": "unittest"},
            "command": "python3 -m unittest",
            "checked_at": checked.isoformat().replace("+00:00", "Z"),
            "revalidate_by": (checked + timedelta(days=30)).isoformat().replace("+00:00", "Z"),
            "evidence": [{
                "path": "evidence.txt",
                "sha256": hashlib.sha256(self.evidence_path.read_bytes()).hexdigest(),
                "claim": "Synthetic test report.",
                "evidence_type": "test_result"
            }],
            "produced_by": "test-agent",
            "recorded_at": self.now.isoformat().replace("+00:00", "Z"),
        }
        if status in {"FAIL", "BLOCKED", "UNVERIFIED", "NOT_APPLICABLE", "STALE", "INVALIDATED"}:
            entry["reason"] = "Synthetic state transition for regression testing."
        return entry

    def test_empty_ledger_is_structurally_valid_but_not_compliant(self):
        report = validate_ledger(self.root, "architecture/project-verification-ledger.json")
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["compliant"])
        self.assertEqual(report["check_count"], 0)

    def test_append_creates_check_and_hash_chained_event(self):
        report = append_entry(self.root, "architecture/project-verification-ledger.json", self.make_entry(), "CHECK_RECORDED", "test-runner")
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["compliant"], report["errors"])
        saved = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        self.assertEqual(len(saved["checks"]), 1)
        self.assertEqual(len(saved["events"]), 1)
        self.assertEqual(saved["events"][0]["previous_event_sha256"], "0" * 64)
        self.assertEqual(validate_ledger(self.root, "architecture/project-verification-ledger.json")["valid"], True)

    def test_stale_transition_appends_without_overwriting_pass(self):
        append_entry(self.root, "architecture/project-verification-ledger.json", self.make_entry(), "CHECK_RECORDED", "test-runner")
        stale = self.make_entry(status="STALE", entry_id="entry-002")
        stale["reason"] = "A dependency fingerprint changed after the earlier check."
        report = append_entry(self.root, "architecture/project-verification-ledger.json", stale, "CHECK_STALE", "test-runner")
        saved = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        self.assertEqual(len(saved["checks"]), 2)
        self.assertEqual(saved["checks"][0]["status"], "PASS")
        self.assertEqual(saved["checks"][1]["status"], "STALE")
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["compliant"])

    def test_event_tampering_is_detected(self):
        append_entry(self.root, "architecture/project-verification-ledger.json", self.make_entry(), "CHECK_RECORDED", "test-runner")
        saved = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        saved["events"][0]["actor"] = "forged-actor"
        report = validate_ledger_data(self.root, saved)
        self.assertFalse(report["valid"])
        self.assertTrue(any("event hash does not match" in item for item in report["errors"]))

    def test_evidence_hash_mismatch_is_detected(self):
        append_entry(self.root, "architecture/project-verification-ledger.json", self.make_entry(), "CHECK_RECORDED", "test-runner")
        saved = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        saved["checks"][0]["evidence"][0]["sha256"] = "0" * 64
        report = validate_ledger_data(self.root, saved)
        self.assertFalse(report["valid"])
        self.assertTrue(any("SHA-256 mismatch" in item for item in report["errors"]))

    def test_traversal_and_missing_evidence_are_rejected(self):
        entry = self.make_entry()
        entry["evidence"][0]["path"] = "../outside.txt"
        with self.assertRaises(ValueError):
            append_entry(self.root, "architecture/project-verification-ledger.json", entry, "CHECK_RECORDED", "test-runner")

    def test_secret_like_fields_are_rejected_before_write(self):
        entry = self.make_entry()
        entry["api_key"] = "redacted-placeholder"
        with self.assertRaises(ValueError):
            append_entry(self.root, "architecture/project-verification-ledger.json", entry, "CHECK_RECORDED", "test-runner")
        saved = json.loads(self.ledger_path.read_text(encoding="utf-8"))
        self.assertEqual(saved["checks"], [])

    def test_stale_entry_requires_a_reason(self):
        entry = self.make_entry(status="STALE")
        entry.pop("reason", None)
        with self.assertRaises(ValueError):
            append_entry(self.root, "architecture/project-verification-ledger.json", entry, "CHECK_STALE", "test-runner")


if __name__ == "__main__":
    unittest.main()
