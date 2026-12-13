#!/usr/bin/env python3
"""Validate Universal Template compliance manifests and evidence integrity.

This tool validates assertions and evidence files. It does not perform a live
security audit, accessibility certification, crawler test, restore drill, or
runtime compliance assessment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from yaml.constructor import ConstructorError
from yaml.tokens import AliasToken, AnchorToken, TagToken


MAX_MANIFEST_BYTES = 1_000_000
MAX_REGISTRY_BYTES = 500_000
MAX_EVIDENCE_BYTES = 10 * 1024 * 1024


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
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def safe_project_file(root: Path, relative: str) -> tuple[Path | None, str | None]:
    """Resolve a relative evidence file without traversal or symlink components."""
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
        if resolved.stat().st_size > MAX_EVIDENCE_BYTES:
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


def load_json(path: Path, max_bytes: int) -> Any:
    if path.stat().st_size > max_bytes:
        raise ValueError(f"{path.name} exceeds the size limit")
    return json.loads(path.read_text(encoding="utf-8"))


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
        if status == "PASS" and not evidence_items:
            control_errors.append("PASS requires at least one evidence item")
        for evidence in evidence_items if isinstance(evidence_items, list) else []:
            if not isinstance(evidence, dict):
                control_errors.append("evidence item must be a mapping")
                continue
            path, path_error = safe_project_file(root, evidence.get("path", ""))
            if path_error:
                control_errors.append(f"{evidence.get('path', '[empty]')}: {path_error}")
                continue
            try:
                actual = sha256_file(path)
            except OSError:
                control_errors.append(f"{evidence.get('path')}: cannot hash evidence file")
                continue
            expected = str(evidence.get("sha256", "")).lower()
            if actual != expected:
                control_errors.append(f"{evidence.get('path')}: SHA-256 mismatch")
        applicability = definition.get("applicability")
        severity = definition.get("severity")
        reason = item.get("reason", "").strip() if isinstance(item.get("reason", ""), str) else ""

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
            elif expiry <= now:
                control_errors.append("EXCEPTION_APPROVED has expired")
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

    if manifest.get("template_version") != registry.get("template_version"):
        warnings.append(
            "Manifest template_version differs from the control registry target; confirm a compatible registry."
        )

    valid = not errors
    compliant = valid and not failed and not incomplete
    return {
        "valid": valid,
        "compliant": compliant,
        "errors": sorted(errors),
        "warnings": sorted(warnings),
        "counts": dict(sorted(counts.items())),
        "controls": sorted(control_results, key=lambda item: item["id"]),
        "assessed_at": manifest.get("assessment", {}).get("assessed_at"),
        "project_id": manifest.get("project", {}).get("id"),
        "source_revision": manifest.get("project", {}).get("source_revision"),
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
    parser.add_argument("--json", action="store_true", help="Emit deterministic JSON report")
    args = parser.parse_args(argv)

    try:
        root = Path(args.root).resolve(strict=True)
    except OSError as exc:
        print(f"ERROR: project root unavailable: {exc}", file=sys.stderr)
        return 1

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
