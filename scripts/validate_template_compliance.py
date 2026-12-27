#!/usr/bin/env python3
"""Validate Universal Template compliance manifests and evidence integrity.

This tool validates project assertions and evidence files. It does not perform
a live security audit, accessibility certification, restore drill, or runtime
compliance assessment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any
from urllib.parse import urlparse

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from yaml.constructor import ConstructorError
from yaml.tokens import AliasToken, AnchorToken, TagToken

MAX_MANIFEST_BYTES = 1_000_000
MAX_REGISTRY_BYTES = 500_000
MAX_EVIDENCE_BYTES = 10 * 1024 * 1024
EXPECTED_SCHEMA_VERSION = "1.2.0"
EXPECTED_TEMPLATE_VERSION = "3.7.0"
EXPECTED_REGISTRY_VERSION = "1.6.0"
EXPECTED_REGISTRY_VERSION = "1.5.0"


class UniqueKeyLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""


def _construct_unique_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError as exc:
            raise ConstructorError("while constructing a mapping", node.start_mark,
                                   "found an unhashable key", key_node.start_mark) from exc
        if duplicate:
            raise ConstructorError("while constructing a mapping", node.start_mark,
                                   f"duplicate key {key!r}", key_node.start_mark)
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping
)


def parse_datetime(value: str) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def safe_project_file(root: Path, relative: str) -> tuple[Path | None, str | None]:
    """Resolve a relative project file without traversal or symlink components."""
    if not isinstance(relative, str) or not relative.strip():
        return None, "evidence path is empty"
    posix = PurePosixPath(relative)
    windows = PureWindowsPath(relative)
    if posix.is_absolute() or windows.is_absolute() or windows.drive:
        return None, "absolute evidence paths are forbidden"
    if any(part in ("..", ".") for part in (*posix.parts, *windows.parts)):
        return None, "parent/current-directory path components are forbidden"
    candidate = root
    for part in posix.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            return None, "symlink components are forbidden"
    try:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError):
        return None, "evidence file is missing or resolves outside the project root"
    if not resolved.is_file():
        return None, "evidence path is not a regular file"
    try:
        size = resolved.stat().st_size
        if size == 0:
            return None, "evidence file is empty"
        if size > MAX_EVIDENCE_BYTES:
            return None, "evidence file exceeds the 10 MiB size limit"
        with resolved.open("rb") as handle:
            handle.read(1)
    except OSError:
        return None, "evidence file is unreadable"
    return resolved, None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_json(path: Path, max_bytes: int) -> Any:
    if path.stat().st_size > max_bytes:
        raise ValueError(f"{path.name} exceeds the size limit")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_json_keys)


def is_https_url(value: str) -> bool:
    if not isinstance(value, str) or len(value) > 2048:
        return False
    try:
        parsed = urlparse(value)
        return (
            parsed.scheme.lower() == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def check_versions(root: Path) -> list[str]:
    """Check the canonical template, engine, schema, registry and example versions."""
    errors: list[str] = []
    try:
        schema = load_json(root / "schemas/template-compliance.schema.json", MAX_REGISTRY_BYTES)
        registry = load_json(root / "schemas/template-compliance-controls.json", MAX_REGISTRY_BYTES)
        example_path = root / "architecture/template-compliance.example.yml"
        example = yaml.load(example_path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
        template_text = (root / "docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md").read_text(encoding="utf-8")
        engine_text = (root / "docs/TEMPLATE_COMPLIANCE_ENGINE.md").read_text(encoding="utf-8")
        migration_text = (root / "scripts/migrate_template_compliance.py").read_text(encoding="utf-8")
        ledger_schema = load_json(root / "schemas/project-verification-ledger.schema.json", MAX_REGISTRY_BYTES)
        ledger_example = load_json(root / "architecture/project-verification-ledger.example.json", MAX_REGISTRY_BYTES)
    except (OSError, UnicodeError, json.JSONDecodeError, yaml.YAMLError, ValueError) as exc:
        return [f"VERSION CHECK: cannot read required version source: {exc}"]

    expected = {
        "schema.schema_version": (schema.get("properties", {}).get("schema_version", {}).get("const"), EXPECTED_SCHEMA_VERSION),
        "schema.template_version": (schema.get("properties", {}).get("template_version", {}).get("const"), EXPECTED_TEMPLATE_VERSION),
        "schema.registry_version": (schema.get("properties", {}).get("registry_version", {}).get("const"), EXPECTED_REGISTRY_VERSION),
        "registry.registry_version": (registry.get("registry_version"), EXPECTED_REGISTRY_VERSION),
        "registry.template_version": (registry.get("template_version"), EXPECTED_TEMPLATE_VERSION),
        "example.schema_version": (example.get("schema_version"), EXPECTED_SCHEMA_VERSION),
        "example.template_version": (example.get("template_version"), EXPECTED_TEMPLATE_VERSION),
        "example.registry_version": (example.get("registry_version"), EXPECTED_REGISTRY_VERSION),
    }
    template_match = re.search(r"^\*\*Version:\*\*\s+([0-9]+\.[0-9]+\.[0-9]+)", template_text, re.MULTILINE)
    engine_match = re.search(r"^\*\*Version:\*\*\s+([0-9]+\.[0-9]+\.[0-9]+)", engine_text, re.MULTILINE)
    migration_expected = {
        "migration.SCHEMA_VERSION": (re.search(r'^SCHEMA_VERSION\s*=\s*"([^"]+)"', migration_text, re.MULTILINE), EXPECTED_SCHEMA_VERSION),
        "migration.TEMPLATE_VERSION": (re.search(r'^TEMPLATE_VERSION\s*=\s*"([^"]+)"', migration_text, re.MULTILINE), EXPECTED_TEMPLATE_VERSION),
        "migration.REGISTRY_VERSION": (re.search(r'^REGISTRY_VERSION\s*=\s*"([^"]+)"', migration_text, re.MULTILINE), EXPECTED_REGISTRY_VERSION),
    }
    expected["template.document_version"] = (template_match.group(1) if template_match else None, EXPECTED_TEMPLATE_VERSION)
    expected["engine.document_version"] = (engine_match.group(1) if engine_match else None, EXPECTED_REGISTRY_VERSION)
    expected["project_ledger_schema.version"] = (ledger_schema.get("properties", {}).get("schema_version", {}).get("const"), "1.0.0")
    expected["project_ledger_example.version"] = (ledger_example.get("schema_version"), "1.0.0")
    for name, (actual, wanted) in expected.items():
        if actual != wanted:
            errors.append(f"{name}: expected {wanted}, found {actual!r}")
    for name, (match, wanted) in migration_expected.items():
        actual = match.group(1) if match else None
        if actual != wanted:
            errors.append(f"{name}: expected {wanted}, found {actual!r}")
    return errors


def validate_manifest(root: Path, manifest_path: Path) -> dict[str, Any]:
    root = root.resolve(strict=True)
    errors: list[str] = []
    warnings: list[str] = []
    try:
        manifest_file, path_error = safe_project_file(root, str(manifest_path))
        if path_error:
            raise ValueError(path_error)
        assert manifest_file is not None
        if manifest_file.stat().st_size > MAX_MANIFEST_BYTES:
            raise ValueError("manifest exceeds the 1 MB size limit")
        raw_manifest = manifest_file.read_text(encoding="utf-8")
        for token in yaml.scan(raw_manifest):
            if isinstance(token, (AliasToken, AnchorToken, TagToken)):
                raise ValueError("YAML aliases, anchors and explicit tags are not allowed")
        manifest = yaml.load(raw_manifest, Loader=UniqueKeyLoader)
        if not isinstance(manifest, dict):
            raise ValueError("manifest root must be a YAML mapping")
    except (OSError, UnicodeError, yaml.YAMLError, ValueError) as exc:
        return {"valid": False, "compliant": False, "errors": [f"MANIFEST: {exc}"],
                "warnings": [], "counts": {}, "controls": []}

    schema_path = root / "schemas" / "template-compliance.schema.json"
    registry_path = root / "schemas" / "template-compliance-controls.json"
    try:
        schema = load_json(schema_path, MAX_REGISTRY_BYTES)
        registry = load_json(registry_path, MAX_REGISTRY_BYTES)
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        for issue in sorted(validator.iter_errors(manifest), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in issue.absolute_path) or "$"
            errors.append(f"SCHEMA {location}: {issue.message}")
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        return {"valid": False, "compliant": False, "errors": [f"SCHEMA/REGISTRY: {exc}"],
                "warnings": [], "counts": {}, "controls": []}

    if manifest.get("schema_version") != schema.get("properties", {}).get("schema_version", {}).get("const"):
        errors.append("VERSION: manifest schema_version does not match the active schema")
    if manifest.get("template_version") != registry.get("template_version"):
        errors.append("VERSION: manifest template_version does not match the control registry")
    if manifest.get("registry_version") != registry.get("registry_version"):
        errors.append("VERSION: manifest registry_version does not match the control registry")
    if registry.get("template_version") != schema.get("properties", {}).get("template_version", {}).get("const"):
        errors.append("VERSION: control registry and schema target different template versions")

    policy = registry.get("freshness_policy", {})
    severity_days = policy.get("severity_max_age_days", {})
    live_hours = policy.get("live_external_fact_max_age_hours")
    definitions = registry.get("controls", []) if isinstance(registry, dict) else []
    definition_by_id = {item.get("id"): item for item in definitions if isinstance(item, dict)}
    seen: dict[str, int] = {}
    for item in manifest.get("controls", []):
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            seen[item["id"]] = seen.get(item["id"], 0) + 1
    for control_id, count in sorted(seen.items()):
        if count > 1:
            errors.append(f"CONTROL {control_id}: duplicate control ID")
        if control_id not in definition_by_id:
            errors.append(f"CONTROL {control_id}: unknown control ID")
    for control_id in sorted(set(definition_by_id) - set(seen)):
        errors.append(f"CONTROL {control_id}: required registry control is missing")

    now = datetime.now(timezone.utc)
    assessment = manifest.get("assessment", {})
    assessed_at = parse_datetime(assessment.get("assessed_at", "")) if isinstance(assessment, dict) else None
    if assessed_at is not None and assessed_at > now:
        errors.append("ASSESSMENT: assessed_at must not be in the future")

    control_results = []
    counts: dict[str, int] = {}
    failed = False
    incomplete = False

    for item in manifest.get("controls", []):
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            continue
        control_id = item["id"]
        definition = definition_by_id.get(control_id)
        if not definition:
            continue
        status = item.get("status", "UNVERIFIED")
        counts[status] = counts.get(status, 0) + 1
        control_errors: list[str] = []
        evidence_items = item.get("evidence", [])
        checked_at = parse_datetime(item.get("checked_at", ""))
        revalidate_by = parse_datetime(item.get("revalidate_by", ""))

        if checked_at is not None and checked_at > now:
            control_errors.append("checked_at must not be in the future")
        if status in ("PASS", "EXCEPTION_APPROVED"):
            if checked_at is None:
                control_errors.append("PASS/exception requires a timezone-aware checked_at")
            if revalidate_by is None:
                control_errors.append("PASS/exception requires a timezone-aware revalidate_by")
            elif revalidate_by <= now:
                control_errors.append("evidence is stale: revalidate_by has reached or passed")
            if checked_at is not None and revalidate_by is not None and revalidate_by < checked_at:
                control_errors.append("revalidate_by must not be earlier than checked_at")

        if status == "PASS" and not evidence_items:
            control_errors.append("PASS requires at least one evidence item")

        evidence_types = set()
        for evidence in evidence_items if isinstance(evidence_items, list) else []:
            if not isinstance(evidence, dict):
                control_errors.append("evidence item must be a mapping")
                continue
            path, path_error = safe_project_file(root, evidence.get("path", ""))
            if path_error:
                control_errors.append(f"{evidence.get('path', '[empty]')}: {path_error}")
                continue
            if path.resolve() == manifest_file.resolve():
                control_errors.append("manifest cannot be used as its own evidence")
                continue
            evidence_type = evidence.get("evidence_type")
            evidence_types.add(evidence_type)
            source_url = evidence.get("source_url")
            if evidence_type in ("url", "live_external_fact") and not is_https_url(source_url):
                control_errors.append("url/live_external_fact evidence requires a valid HTTPS source_url")
            elif source_url is not None and not is_https_url(source_url):
                control_errors.append("source_url, when supplied, must be a valid HTTPS URL")
            try:
                actual = sha256_file(path)
            except OSError:
                control_errors.append(f"{evidence.get('path')}: cannot hash evidence file")
                continue
            expected_hash = str(evidence.get("sha256", "")).lower()
            if actual != expected_hash:
                control_errors.append(f"{evidence.get('path')}: SHA-256 mismatch")

        applicability = definition.get("applicability")
        severity = definition.get("severity")
        reason = item.get("reason", "").strip() if isinstance(item.get("reason", ""), str) else ""

        if status in ("PASS", "EXCEPTION_APPROVED") and checked_at is not None and revalidate_by is not None:
            max_days = severity_days.get(severity)
            if not isinstance(max_days, int) or max_days <= 0:
                control_errors.append(f"registry has no valid freshness policy for severity {severity!r}")
            else:
                maximum = checked_at + timedelta(days=max_days)
                if revalidate_by > maximum:
                    control_errors.append(
                        f"revalidate_by exceeds the {severity} control maximum age of {max_days} days"
                    )
            if "live_external_fact" in evidence_types:
                if not isinstance(live_hours, int) or live_hours <= 0:
                    control_errors.append("registry live external-fact freshness policy is invalid")
                elif revalidate_by > checked_at + timedelta(hours=live_hours):
                    control_errors.append(
                        f"live external-fact evidence cannot be valid for more than {live_hours} hours"
                    )

        if status == "PASS" and severity in ("high", "critical"):
            review = item.get("human_review")
            if not isinstance(review, dict):
                control_errors.append("high/critical PASS requires independent human_review metadata")
            else:
                reviewer = review.get("reviewer", "")
                owner = item.get("owner", "")
                if isinstance(reviewer, str) and isinstance(owner, str) and reviewer.strip().casefold() == owner.strip().casefold():
                    control_errors.append("human reviewer must be different from the control owner")
                reviewed_at = parse_datetime(review.get("reviewed_at", ""))
                if reviewed_at is None:
                    control_errors.append("human_review.reviewed_at must be timezone-aware")
                else:
                    if reviewed_at > now:
                        control_errors.append("human_review.reviewed_at must not be in the future")
                    if checked_at is not None and reviewed_at < checked_at:
                        control_errors.append("human review must occur at or after checked_at")
                if review.get("decision") != "APPROVE":
                    control_errors.append("high/critical PASS requires human_review decision APPROVE")

        if status in ("STALE", "INVALIDATED", "BLOCKED", "UNVERIFIED") and not reason:
            control_errors.append(f"{status} requires a specific reason")

        if status == "NOT_APPLICABLE":
            if applicability != "conditional":
                control_errors.append("NOT_APPLICABLE is permitted only for conditional controls")
            if not reason:
                control_errors.append("NOT_APPLICABLE requires a specific reason")

        if status == "EXCEPTION_APPROVED":
            if severity == "critical":
                control_errors.append("critical controls cannot be excepted")
            if not reason:
                control_errors.append("EXCEPTION_APPROVED requires a reason")
            if not item.get("approved_by"):
                control_errors.append("EXCEPTION_APPROVED requires approved_by")
            expiry = parse_datetime(item.get("expires_at", ""))
            if expiry is None:
                control_errors.append("EXCEPTION_APPROVED requires timezone-aware expires_at")
            else:
                if expiry <= now:
                    control_errors.append("EXCEPTION_APPROVED has expired")
                if revalidate_by is not None and expiry > revalidate_by:
                    control_errors.append("exception expiry cannot exceed the evidence freshness deadline")
            if not evidence_items:
                control_errors.append("EXCEPTION_APPROVED requires supporting evidence")

        if status == "FAIL":
            failed = True
        if status not in ("PASS", "NOT_APPLICABLE", "EXCEPTION_APPROVED"):
            incomplete = True
        if control_errors:
            errors.extend(f"CONTROL {control_id}: {message}" for message in control_errors)
            failed = True

        control_results.append({
            "id": control_id,
            "title": definition.get("title", control_id),
            "status": status,
            "applicability": applicability,
            "severity": severity,
            "errors": control_errors,
        })

    valid = not errors
    compliant = valid and not failed and not incomplete
    return {
        "valid": valid,
        "compliant": compliant,
        "errors": sorted(errors),
        "warnings": sorted(warnings),
        "counts": dict(sorted(counts.items())),
        "controls": sorted(control_results, key=lambda item: item["id"]),
        "assessed_at": assessment.get("assessed_at") if isinstance(assessment, dict) else None,
        "project_id": manifest.get("project", {}).get("id") if isinstance(manifest.get("project"), dict) else None,
        "source_revision": manifest.get("project", {}).get("source_revision") if isinstance(manifest.get("project"), dict) else None,
    }


def exit_code(report: dict[str, Any], require_compliant: bool) -> int:
    if report.get("errors"):
        return 1
    if any(item.get("status") == "FAIL" for item in report.get("controls", [])):
        return 1
    if require_compliant and not report.get("compliant", False):
        return 2
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Project root (default: current directory)")
    parser.add_argument("--manifest", default="architecture/template-compliance.yml",
                        help="Manifest path relative to --root")
    parser.add_argument("--require-compliant", action="store_true",
                        help="Fail closed unless all required controls are verified")
    parser.add_argument("--check-versions", action="store_true",
                        help="Check template, engine, schema, registry, migration and example version alignment")
    parser.add_argument("--json", action="store_true", help="Emit deterministic JSON report")
    args = parser.parse_args(argv)

    try:
        root = Path(args.root).resolve(strict=True)
    except OSError as exc:
        print(f"ERROR: project root unavailable: {exc}", file=sys.stderr)
        return 1

    if args.check_versions:
        errors = check_versions(root)
        if args.json:
            print(json.dumps({"valid": not errors, "errors": sorted(errors)}, sort_keys=True, indent=2))
        else:
            print("Template version alignment: " + ("PASS" if not errors else "FAIL"))
            for error in errors:
                print(f"ERROR: {error}")
        return 1 if errors else 0

    report = validate_manifest(root, Path(args.manifest))
    code = exit_code(report, args.require_compliant)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    else:
        print("Universal Template Compliance Assessment")
        print(f"Project: {report.get('project_id', 'unknown')}")
        print(f"Source revision: {report.get('source_revision', 'unknown')}")
        print(f"Manifest valid: {'YES' if report.get('valid') else 'NO'}")
        print(f"Compliance verified: {'YES' if report.get('compliant') else 'NO'}")
        print("Counts: " + (", ".join(f"{key}={value}" for key, value in report.get("counts", {}).items()) or "none"))
        for warning in report.get("warnings", []):
            print(f"WARNING: {warning}")
        for error in report.get("errors", []):
            print(f"ERROR: {error}")
        if args.require_compliant and not report.get("compliant"):
            print("STRICT GATE: incomplete or unverified controls prevent compliance.")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
