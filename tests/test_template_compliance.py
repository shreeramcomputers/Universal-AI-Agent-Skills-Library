"""Synthetic tests for the Universal Template compliance validator."""
import copy
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_template_compliance import exit_code, validate_manifest


class TemplateComplianceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "schemas").mkdir()
        shutil.copy(ROOT / "schemas/template-compliance.schema.json", self.root / "schemas/")
        shutil.copy(ROOT / "schemas/template-compliance-controls.json", self.root / "schemas/")
        self.evidence = self.root / "evidence.txt"
        self.evidence.write_text("synthetic verification evidence\n", encoding="utf-8")
        self.digest = hashlib.sha256(self.evidence.read_bytes()).hexdigest()
        registry = json.loads((self.root / "schemas/template-compliance-controls.json").read_text())
        controls = []
        for definition in registry["controls"]:
            if definition["applicability"] == "always":
                controls.append(self.control(definition["id"], "PASS"))
            else:
                controls.append(self.control(definition["id"], "NOT_APPLICABLE",
                                             reason="Not part of this synthetic fixture."))
        self.manifest = {
            "schema_version": "1.0.0",
            "template_version": "3.1.0",
            "project": {"id": "synthetic-test", "source_revision": "a" * 40, "environment": "test"},
            "assessment": {"assessed_at": "2026-12-14T00:00:00Z", "assessor_role": "test"},
            "controls": controls,
        }
        self.manifest_path = self.root / "architecture/template-compliance.yml"
        self.manifest_path.parent.mkdir()
        self.write_manifest()

    def tearDown(self):
        self.temp.cleanup()

    def control(self, control_id, status, reason=None):
        item = {
            "id": control_id,
            "status": status,
            "owner": "test-owner",
            "checked_at": "2026-12-14T00:00:00Z",
            "evidence": [],
        }
        if status == "PASS":
            item["evidence"] = [{"path": "evidence.txt", "sha256": self.digest,
                                 "claim": "Synthetic evidence used only for validator tests."}]
        if reason:
            item["reason"] = reason
        return item

    def write_manifest(self):
        self.manifest_path.write_text(yaml.safe_dump(self.manifest, sort_keys=False), encoding="utf-8")

    def test_complete_synthetic_manifest_is_compliant(self):
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["compliant"], report["errors"])
        self.assertEqual(exit_code(report, True), 0)

    def test_example_not_run_states_are_valid_but_not_compliant(self):
        example = yaml.safe_load((ROOT / "architecture/template-compliance.example.yml").read_text())
        path = self.root / "example.yml"
        path.write_text(yaml.safe_dump(example, sort_keys=False), encoding="utf-8")
        report = validate_manifest(self.root, Path("example.yml"))
        self.assertTrue(report["valid"], report["errors"])
        self.assertFalse(report["compliant"])
        self.assertEqual(exit_code(report, True), 2)

    def test_missing_control_is_rejected(self):
        self.manifest["controls"].pop()
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("required registry control is missing" in error for error in report["errors"]))

    def test_duplicate_control_is_rejected(self):
        self.manifest["controls"].append(copy.deepcopy(self.manifest["controls"][0]))
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("duplicate control ID" in error for error in report["errors"]))

    def test_unknown_control_is_rejected(self):
        unknown = self.control("UNKNOWN-CONTROL", "NOT_RUN")
        self.manifest["controls"].append(unknown)
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("unknown control ID" in error for error in report["errors"]))

    def test_missing_evidence_file_is_rejected(self):
        self.manifest["controls"][0]["evidence"][0]["path"] = "missing-evidence.txt"
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("evidence file is missing" in error for error in report["errors"]))

    def test_pass_without_evidence_is_rejected(self):
        self.manifest["controls"][0]["evidence"] = []
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("PASS requires at least one evidence item" in error for error in report["errors"]))

    def test_evidence_hash_mismatch_is_rejected(self):
        self.manifest["controls"][0]["evidence"][0]["sha256"] = "0" * 64
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("SHA-256 mismatch" in error for error in report["errors"]))

    def test_parent_traversal_and_absolute_paths_are_rejected(self):
        self.manifest["controls"][0]["evidence"][0]["path"] = "../outside.txt"
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("parent/current-directory" in error for error in report["errors"]))
        self.manifest["controls"][0]["evidence"][0]["path"] = str(self.evidence)
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("absolute evidence paths" in error for error in report["errors"]))
        self.manifest["controls"][0]["evidence"][0]["path"] = r"..\\outside\\evidence.txt"
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("parent/current-directory" in error for error in report["errors"]))

    def test_symlink_evidence_is_rejected(self):
        target = self.root / "external.txt"
        target.write_text("outside evidence", encoding="utf-8")
        link = self.root / "linked.txt"
        link.symlink_to(target)
        self.manifest["controls"][0]["evidence"][0]["path"] = "linked.txt"
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("symlink components" in error for error in report["errors"]))

    def test_not_applicable_requires_reason_and_conditional_control(self):
        conditional = next(item for item in self.manifest["controls"] if item["id"] == "I18N-LOCALIZATION")
        conditional.pop("reason")
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("NOT_APPLICABLE requires a specific reason" in error for error in report["errors"]))
        self.manifest["controls"][0]["status"] = "NOT_APPLICABLE"
        self.manifest["controls"][0]["reason"] = "test"
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("only for conditional controls" in error for error in report["errors"]))

    def test_critical_control_cannot_be_excepted(self):
        item = next(item for item in self.manifest["controls"] if item["id"] == "PUBLIC-PRIVATE-BOUNDARY")
        item.update({
            "status": "EXCEPTION_APPROVED",
            "reason": "synthetic exception",
            "approved_by": "owner-role",
            "expires_at": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
        })
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("critical controls cannot be excepted" in error for error in report["errors"]))

    def test_expired_exception_is_rejected(self):
        item = next(item for item in self.manifest["controls"] if item["id"] == "I18N-LOCALIZATION")
        item.update({
            "status": "EXCEPTION_APPROVED",
            "reason": "synthetic exception",
            "approved_by": "owner-role",
            "expires_at": (datetime.now(timezone.utc) - timedelta(days=1)).isoformat(),
            "evidence": [{"path": "evidence.txt", "sha256": self.digest, "claim": "Synthetic evidence."}],
        })
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(any("has expired" in error for error in report["errors"]))

    def test_yaml_aliases_are_rejected(self):
        self.manifest_path.write_text("base: &base value\\ncopy: *base\\n", encoding="utf-8")
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertFalse(report["valid"])
        self.assertTrue(any("aliases, anchors" in error for error in report["errors"]))

    def test_duplicate_yaml_keys_are_rejected(self):
        self.manifest_path.write_text("schema_version: '1.0.0'\nschema_version: '1.0.0'\n", encoding="utf-8")
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertFalse(report["valid"])
        self.assertTrue(any("duplicate key" in error for error in report["errors"]))

    def test_valid_noncritical_exception_is_allowed(self):
        item = next(item for item in self.manifest["controls"] if item["id"] == "I18N-LOCALIZATION")
        item.update({
            "status": "EXCEPTION_APPROVED",
            "reason": "Temporary documented exception for a synthetic test.",
            "approved_by": "owner-role",
            "expires_at": (datetime.now(timezone.utc) + timedelta(days=5)).isoformat(),
            "evidence": [{"path": "evidence.txt", "sha256": self.digest, "claim": "Synthetic exception evidence."}],
        })
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertTrue(report["valid"], report["errors"])
        self.assertTrue(report["compliant"], report["errors"])

    def test_fail_status_returns_failure_exit_code(self):
        self.manifest["controls"][0]["status"] = "FAIL"
        self.write_manifest()
        report = validate_manifest(self.root, Path("architecture/template-compliance.yml"))
        self.assertEqual(exit_code(report, False), 1)


if __name__ == "__main__":
    unittest.main()
