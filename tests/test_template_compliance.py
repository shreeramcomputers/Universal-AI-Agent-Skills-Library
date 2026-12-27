"""Synthetic regression tests for the Universal Template compliance engine."""
import copy, hashlib, json, shutil, sys, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_template_compliance import check_versions, exit_code, validate_manifest
from migrate_template_compliance import migrate_file, migrate_manifest

class TemplateComplianceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "schemas").mkdir()
        (self.root / "architecture").mkdir()
        for name in ("template-compliance.schema.json", "template-compliance-controls.json"):
            shutil.copy(ROOT / "schemas" / name, self.root / "schemas" / name)
        self.evidence = self.root / "evidence.txt"
        self.evidence.write_text("synthetic evidence\n", encoding="utf-8")
        self.digest = hashlib.sha256(self.evidence.read_bytes()).hexdigest()
        self.registry = json.loads((self.root / "schemas/template-compliance-controls.json").read_text())
        self.now = datetime.now(timezone.utc)
        controls = []
        for definition in self.registry["controls"]:
            status = "PASS" if definition["applicability"] == "always" else "NOT_APPLICABLE"
            controls.append(self.make_control(definition, status,
                "Not part of this synthetic fixture." if status == "NOT_APPLICABLE" else None))
        self.manifest = {
            "schema_version": "1.2.0", "template_version": "3.7.0", "registry_version": "1.6.0",
            "schema_version": "1.2.0", "template_version": "3.7.0", "registry_version": "1.5.0",
            "project": {"id": "synthetic-test", "source_revision": "a" * 40, "environment": "test"},
            "assessment": {"assessed_at": self.iso(self.now - timedelta(minutes=10)), "assessor_role": "test"},
            "controls": controls,
        }
        self.path = self.root / "architecture/template-compliance.yml"
        self.write()

    def tearDown(self): self.tmp.cleanup()
    def iso(self, value): return value.isoformat().replace("+00:00", "Z")
    def definition(self, cid): return next(x for x in self.registry["controls"] if x["id"] == cid)
    def item(self, cid): return next(x for x in self.manifest["controls"] if x["id"] == cid)

    def make_control(self, definition, status, reason=None):
        checked = self.now - timedelta(minutes=10)
        days = self.registry["freshness_policy"]["severity_max_age_days"][definition["severity"]]
        item = {"id": definition["id"], "status": status, "owner": "test-owner",
                "checked_at": self.iso(checked), "revalidate_by": self.iso(checked + timedelta(days=days-1)),
                "evidence": []}
        if status == "PASS":
            item["evidence"] = [{"path":"evidence.txt","sha256":self.digest,
                "claim":"Synthetic evidence only.","evidence_type":"file"}]
            if definition["severity"] in ("high","critical"):
                item["human_review"] = {"reviewer":"independent-reviewer","reviewer_role":"reviewer",
                    "reviewed_at":self.iso(self.now-timedelta(minutes=5)),"decision":"APPROVE"}
        if reason: item["reason"] = reason
        return item

    def write(self): self.path.write_text(yaml.safe_dump(self.manifest, sort_keys=False), encoding="utf-8")
    def report(self): return validate_manifest(self.root, Path("architecture/template-compliance.yml"))

    def test_fresh_complete_synthetic_manifest_is_compliant(self):
        r=self.report(); self.assertTrue(r["valid"],r["errors"]); self.assertTrue(r["compliant"],r["errors"])
        self.assertEqual(exit_code(r,True),0)

    def test_example_not_run_is_valid_but_not_compliant(self):
        ex=yaml.safe_load((ROOT/"architecture/template-compliance.example.yml").read_text())
        p=self.root/"example.yml"; p.write_text(yaml.safe_dump(ex,sort_keys=False))
        r=validate_manifest(self.root,Path("example.yml"))
        self.assertTrue(r["valid"],r["errors"]); self.assertFalse(r["compliant"]); self.assertEqual(exit_code(r,True),2)

    def test_missing_duplicate_unknown_controls_fail(self):
        self.manifest["controls"].pop(); self.write()
        self.assertTrue(any("required registry control is missing" in e for e in self.report()["errors"]))
        self.manifest["controls"].append(copy.deepcopy(self.manifest["controls"][0])); self.write()
        self.assertTrue(any("duplicate control ID" in e for e in self.report()["errors"]))
        self.manifest["controls"].append(self.make_control({"id":"UNKNOWN-CONTROL","severity":"medium"},"NOT_RUN")); self.write()
        self.assertTrue(any("unknown control ID" in e for e in self.report()["errors"]))

    def test_pass_requires_evidence_and_matching_hash(self):
        x=self.item("ARCH-BASELINE"); x["evidence"]=[]; self.write()
        self.assertTrue(any("PASS requires at least one evidence item" in e for e in self.report()["errors"]))
        x["evidence"]=[{"path":"evidence.txt","sha256":"0"*64,"claim":"x","evidence_type":"file"}]; self.write()
        self.assertTrue(any("SHA-256 mismatch" in e for e in self.report()["errors"]))

    def test_missing_empty_traversal_absolute_and_symlink_evidence_fail(self):
        x=self.item("ARCH-BASELINE"); ev=x["evidence"][0]
        ev["path"]="missing.txt"; self.write()
        self.assertTrue(any("missing or resolves outside" in e for e in self.report()["errors"]))
        (self.root/"empty.txt").write_text(""); ev["path"]="empty.txt"; self.write()
        self.assertTrue(any("evidence file is empty" in e for e in self.report()["errors"]))
        ev["path"]="../outside.txt"; self.write()
        self.assertTrue(any("parent/current-directory" in e for e in self.report()["errors"]))
        ev["path"]=str(self.evidence); self.write()
        self.assertTrue(any("absolute evidence paths" in e for e in self.report()["errors"]))
        target=self.root/"target.txt"; target.write_text("x"); link=self.root/"linked.txt"; link.symlink_to(target)
        ev["path"]="linked.txt"; self.write()
        self.assertTrue(any("symlink components" in e for e in self.report()["errors"]))

    def test_manifest_self_reference_is_rejected(self):
        self.item("ARCH-BASELINE")["evidence"][0]={"path":"architecture/template-compliance.yml",
          "sha256":"0"*64,"claim":"self","evidence_type":"file"}; self.write()
        self.assertTrue(any("cannot be used as its own evidence" in e for e in self.report()["errors"]))

    def test_not_applicable_reason_and_conditional_rule(self):
        self.item("I18N-LOCALIZATION").pop("reason"); self.write()
        self.assertTrue(any("NOT_APPLICABLE requires a specific reason" in e for e in self.report()["errors"]))
        self.item("ARCH-BASELINE").update({"status":"NOT_APPLICABLE","reason":"test"}); self.write()
        self.assertTrue(any("only for conditional controls" in e for e in self.report()["errors"]))

    def test_critical_exception_is_rejected(self):
        x=self.item("PUBLIC-PRIVATE-BOUNDARY")
        x.update({"status":"EXCEPTION_APPROVED","reason":"test","approved_by":"owner",
          "expires_at":self.iso(self.now+timedelta(days=5))}); self.write()
        self.assertTrue(any("critical controls cannot be excepted" in e for e in self.report()["errors"]))

    def test_valid_noncritical_exception_is_allowed(self):
        x=self.item("I18N-LOCALIZATION")
        x.update(self.make_control(self.definition("I18N-LOCALIZATION"),"EXCEPTION_APPROVED","Temporary synthetic exception."))
        x.update({"approved_by":"owner","expires_at":self.iso(self.now+timedelta(days=5)),
          "evidence":[{"path":"evidence.txt","sha256":self.digest,"claim":"synthetic","evidence_type":"file"}]})
        self.write(); r=self.report(); self.assertTrue(r["valid"],r["errors"]); self.assertTrue(r["compliant"],r["errors"])

    def test_expired_exception_and_stale_exception_evidence_fail(self):
        x=self.item("I18N-LOCALIZATION")
        x.update({"status":"EXCEPTION_APPROVED","reason":"test","approved_by":"owner",
          "expires_at":self.iso(self.now+timedelta(days=5)),
          "evidence":[{"path":"evidence.txt","sha256":self.digest,"claim":"synthetic","evidence_type":"file"}],
          "revalidate_by":self.iso(self.now-timedelta(seconds=1))})
        self.write(); self.assertTrue(any("evidence is stale" in e for e in self.report()["errors"]))
        x["revalidate_by"]=self.iso(self.now+timedelta(days=10)); x["expires_at"]=self.iso(self.now-timedelta(days=1)); self.write()
        self.assertTrue(any("has expired" in e for e in self.report()["errors"]))

    def test_exact_expiry_boundary_is_stale(self):
        self.item("ARCH-BASELINE")["revalidate_by"]=self.iso(datetime.now(timezone.utc)); self.write()
        self.assertTrue(any("evidence is stale" in e for e in self.report()["errors"]))

    def test_risk_freshness_and_live_fact_24h_limit(self):
        x=self.item("PUBLIC-PRIVATE-BOUNDARY"); checked=datetime.fromisoformat(x["checked_at"].replace("Z","+00:00"))
        x["revalidate_by"]=self.iso(checked+timedelta(days=31)); self.write()
        self.assertTrue(any("maximum age of 30 days" in e for e in self.report()["errors"]))
        api=self.item("API-LIFECYCLE"); api.update(self.make_control(self.definition("API-LIFECYCLE"),"PASS"))
        api["evidence"][0].update({"evidence_type":"live_external_fact","source_url":"https://example.org/api"})
        checked=datetime.fromisoformat(api["checked_at"].replace("Z","+00:00"))
        api["revalidate_by"]=self.iso(checked+timedelta(hours=25)); self.write()
        self.assertTrue(any("cannot be valid for more than 24 hours" in e for e in self.report()["errors"]))

    def test_live_source_requires_https_and_no_network_claim(self):
        api=self.item("API-LIFECYCLE"); api.update(self.make_control(self.definition("API-LIFECYCLE"),"PASS"))
        api["evidence"][0].update({"evidence_type":"live_external_fact","source_url":"http://example.org/api"})
        self.write(); self.assertTrue(any("valid HTTPS source_url" in e for e in self.report()["errors"]))

    def test_high_critical_pass_needs_distinct_approved_review(self):
        x=self.item("ARCH-BASELINE"); x.pop("human_review"); self.write()
        self.assertTrue(any("requires independent human_review" in e for e in self.report()["errors"]))
        x["human_review"]={"reviewer":"TEST-OWNER","reviewer_role":"reviewer",
          "reviewed_at":self.iso(self.now),"decision":"APPROVE"}; self.write()
        self.assertTrue(any("different from the control owner" in e for e in self.report()["errors"]))
        x["human_review"]["reviewer"]="other"; x["human_review"]["decision"]="REJECT"; self.write()
        self.assertTrue(any("decision APPROVE" in e for e in self.report()["errors"]))

    def test_future_and_timezone_less_timestamps_fail(self):
        x=self.item("ARCH-BASELINE"); x["checked_at"]=self.iso(datetime.now(timezone.utc)+timedelta(days=1)); self.write()
        self.assertTrue(any("must not be in the future" in e for e in self.report()["errors"]))
        x["checked_at"]="2026-12-14T00:00:00"; self.write()
        self.assertTrue(any("date-time" in e or "timezone-aware checked_at" in e for e in self.report()["errors"]))

    def test_version_mismatch_is_strict(self):
        self.manifest["template_version"]="3.1.0"; self.write()
        self.assertTrue(any("template_version" in e for e in self.report()["errors"]))
        self.manifest["template_version"]="3.2.0"; self.manifest["registry_version"]="1.1.0"; self.write()
        self.assertTrue(any("registry_version" in e for e in self.report()["errors"]))

    def test_yaml_aliases_and_duplicate_keys_fail(self):
        self.path.write_text("base: &base value\ncopy: *base\n"); self.assertFalse(self.report()["valid"])
        self.path.write_text("schema_version: '1.1.0'\nschema_version: '1.1.0'\n")
        self.assertTrue(any("duplicate key" in e for e in self.report()["errors"]))

    def test_fail_status_returns_exit_one(self):
        self.item("ARCH-BASELINE")["status"]="FAIL"; self.write()
        self.assertEqual(exit_code(self.report(),False),1)

    def test_repo_version_alignment(self):
        self.assertEqual(check_versions(ROOT),[])

    def test_migration_downgrades_pass_and_preserves_fail_and_na(self):
        old=copy.deepcopy(self.manifest); old["schema_version"]="1.0.0"; old["template_version"]="3.1.0"; old.pop("registry_version")
        for c in old["controls"]:
            c.pop("revalidate_by",None); c.pop("human_review",None)
            for e in c["evidence"]: e.pop("evidence_type",None)
        old["controls"]=[c for c in old["controls"] if c["id"] not in {"AUTH-ASSURANCE-BOT-DEFENSE","PAGE-SURFACE-SECURITY-COVERAGE","BOT-AUTOMATION-DEFENSE"}]
        old["controls"][0]["status"]="PASS"; old["controls"][1]["status"]="FAIL"; old["controls"][1]["evidence"]=[]
        m=migrate_manifest(old)
        self.assertEqual((m["schema_version"],m["template_version"],m["registry_version"]),("1.2.0","3.7.0","1.6.0"))
        self.assertEqual((m["schema_version"],m["template_version"],m["registry_version"]),("1.2.0","3.7.0","1.5.0"))
        self.assertEqual(m["controls"][0]["status"],"UNVERIFIED"); self.assertEqual(m["controls"][1]["status"],"FAIL")
        self.assertEqual(next(c for c in m["controls"] if c["id"]=="I18N-LOCALIZATION")["status"],"NOT_APPLICABLE")
        for control_id in ("AUTH-ASSURANCE-BOT-DEFENSE","PAGE-SURFACE-SECURITY-COVERAGE","BOT-AUTOMATION-DEFENSE"):
            added=next(c for c in m["controls"] if c["id"]==control_id)
            self.assertEqual(added["status"],"UNVERIFIED")
            self.assertIn("3.7.0",added["reason"])
        self.assertEqual(m["controls"][0]["revalidate_by"],m["controls"][0]["checked_at"])
        self.assertEqual(m["controls"][0]["evidence"][0]["evidence_type"],"file")

    def test_migration_from_schema_1_2_adds_page_coverage_control(self):
        old=copy.deepcopy(self.manifest)
        old["schema_version"]="1.2.0"; old["template_version"]="3.4.0"; old["registry_version"]="1.3.0"
        old["controls"]=[c for c in old["controls"] if c["id"] not in {"PAGE-SURFACE-SECURITY-COVERAGE","BOT-AUTOMATION-DEFENSE"}]
        migrated=migrate_manifest(old)
        self.assertEqual((migrated["schema_version"],migrated["template_version"],migrated["registry_version"]),
                         ("1.2.0","3.7.0","1.6.0"))
                         ("1.2.0","3.7.0","1.5.0"))
        for control_id in ("PAGE-SURFACE-SECURITY-COVERAGE","BOT-AUTOMATION-DEFENSE"):
            added=next(c for c in migrated["controls"] if c["id"]==control_id)
            self.assertEqual(added["status"],"UNVERIFIED")
            self.assertIn("3.7.0",added["reason"])
        self.assertIn("AUTH-ASSURANCE-BOT-DEFENSE",{c["id"] for c in migrated["controls"]})


    def test_migration_from_template_3_5_adds_bot_control_as_unverified(self):
        old=copy.deepcopy(self.manifest)
        old["template_version"]="3.5.0"; old["registry_version"]="1.4.0"
        old["controls"]=[c for c in old["controls"] if c["id"]!="BOT-AUTOMATION-DEFENSE"]
        migrated=migrate_manifest(old)
        added=next(c for c in migrated["controls"] if c["id"]=="BOT-AUTOMATION-DEFENSE")
        self.assertEqual(added["status"],"UNVERIFIED")
        self.assertIn("3.7.0",added["reason"])
        self.assertEqual((migrated["template_version"],migrated["registry_version"]),("3.7.0","1.6.0"))
        self.assertEqual((migrated["template_version"],migrated["registry_version"]),("3.7.0","1.5.0"))

    def test_migration_from_template_3_6_adds_no_new_controls(self):
        old=copy.deepcopy(self.manifest)
        old["template_version"]="3.6.0"; old["registry_version"]="1.5.0"
        expected_ids={item["id"] for item in self.registry["controls"]}
        migrated=migrate_manifest(old)
        self.assertEqual((migrated["schema_version"],migrated["template_version"],migrated["registry_version"]),
                         ("1.2.0","3.7.0","1.5.0"))
        self.assertEqual({item["id"] for item in migrated["controls"]},expected_ids)
        self.assertEqual(len(migrated["controls"]),34)

    def test_migration_never_overwrites_source_or_existing_output(self):
        old=copy.deepcopy(self.manifest); old["schema_version"]="1.0.0"; old["template_version"]="3.1.0"; old.pop("registry_version")
        for c in old["controls"]:
            c.pop("revalidate_by",None); c.pop("human_review",None)
            for e in c["evidence"]: e.pop("evidence_type",None)
        source=self.root/"old.yml"; source.write_text(yaml.safe_dump(old,sort_keys=False)); before=source.read_bytes()
        output=self.root/"new.yml"; output.write_text("keep")
        with self.assertRaises(FileExistsError): migrate_file(source,output)
        self.assertEqual(source.read_bytes(),before); self.assertEqual(output.read_text(),"keep")
        fresh=self.root/"migrated.yml"; migrate_file(source,fresh)
        self.assertTrue(fresh.is_file()); self.assertEqual(source.read_bytes(),before)

if __name__ == "__main__": unittest.main()
