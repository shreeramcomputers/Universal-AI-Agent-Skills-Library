#!/usr/bin/env python3
"""Validate project verification ledger schema, evidence integrity and append-only event chain."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any
from urllib.parse import urlparse

from jsonschema import Draft202012Validator, FormatChecker

MAX_LEDGER_BYTES = 5 * 1024 * 1024
MAX_SCHEMA_BYTES = 1024 * 1024
GENESIS_HASH = "0" * 64
SEVERITY_DAYS = {"critical": 30, "high": 90, "medium": 180}


def reject_duplicate_json_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def load_json(path: Path, max_bytes: int = MAX_LEDGER_BYTES) -> Any:
    if path.stat().st_size > max_bytes:
        raise ValueError(f"{path.name} exceeds the {max_bytes}-byte limit")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_json_keys)


def parse_datetime(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None or dt.utcoffset() is None:
        return None
    return dt.astimezone(timezone.utc)


def safe_file(root: Path, relative: Any) -> tuple[Path | None, str | None]:
    if not isinstance(relative, str) or not relative.strip():
        return None, "path is empty"
    posix = PurePosixPath(relative)
    windows = PureWindowsPath(relative)
    if posix.is_absolute() or windows.is_absolute() or windows.drive:
        return None, "absolute paths are forbidden"
    if any(part in ("..", ".") for part in (*posix.parts, *windows.parts)):
        return None, "dot and parent path components are forbidden"
    candidate = root
    for part in posix.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            return None, "symlink components are forbidden"
    try:
        resolved = candidate.resolve(strict=True)
        resolved.relative_to(root)
    except (OSError, ValueError):
        return None, "file is missing or resolves outside the project root"
    if not resolved.is_file():
        return None, "path is not a regular file"
    try:
        size = resolved.stat().st_size
        if size <= 0:
            return None, "file is empty"
        if size > MAX_LEDGER_BYTES:
            return None, "file exceeds the size limit"
        with resolved.open("rb") as handle:
            handle.read(1)
    except OSError:
        return None, "file is unreadable"
    return resolved, None


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_event_hash(event: dict[str, Any]) -> str:
    unsigned = dict(event)
    unsigned.pop("event_sha256", None)
    raw = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def validate_ledger_data(root: Path, ledger: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    root = root.resolve(strict=True)
    schema_path = root / "schemas/project-verification-ledger.schema.json"
    try:
        schema = load_json(schema_path, MAX_SCHEMA_BYTES)
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        if not isinstance(ledger, dict):
            raise ValueError("ledger root must be a JSON object")
        for issue in sorted(validator.iter_errors(ledger), key=lambda item: list(item.path)):
            location = ".".join(str(part) for part in issue.absolute_path) or "$"
            errors.append(f"SCHEMA {location}: {issue.message}")
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
        return {"valid": False, "compliant": False, "errors": [f"SCHEMA: {exc}"], "warnings": [], "check_count": 0, "event_count": 0}
    if errors:
        return {"valid": False, "compliant": False, "errors": sorted(errors), "warnings": [], "check_count": len(ledger.get("checks", [])), "event_count": len(ledger.get("events", []))}

    entries: dict[str, dict[str, Any]] = {}
    for entry in ledger["checks"]:
        entry_id = entry["entry_id"]
        if entry_id in entries:
            errors.append(f"CHECK {entry_id}: duplicate entry_id")
        entries[entry_id] = entry

    event_ids: set[str] = set()
    event_entry_ids: set[str] = set()
    latest_by_check: dict[str, dict[str, Any]] = {}
    previous_hash = GENESIS_HASH
    now = datetime.now(timezone.utc)

    for event in ledger["events"]:
        event_id = event["event_id"]
        entry_id = event["entry_id"]
        if event_id in event_ids:
            errors.append(f"EVENT {event_id}: duplicate event_id")
        event_ids.add(event_id)
        entry = entries.get(entry_id)
        if entry is None:
            errors.append(f"EVENT {event_id}: references unknown entry_id")
        else:
            if entry["check_id"] != event["check_id"]:
                errors.append(f"EVENT {event_id}: check_id does not match referenced entry")
            if entry_id in event_entry_ids:
                errors.append(f"EVENT {event_id}: each check entry must have exactly one event")
            event_entry_ids.add(entry_id)
            latest_by_check[event["check_id"]] = entry
            if event["action"] == "CHECK_STALE" and entry["status"] != "STALE":
                errors.append(f"EVENT {event_id}: CHECK_STALE must reference a STALE record")
            if event["action"] == "CHECK_INVALIDATED" and entry["status"] != "INVALIDATED":
                errors.append(f"EVENT {event_id}: CHECK_INVALIDATED must reference an INVALIDATED record")
        if event["previous_event_sha256"].lower() != previous_hash:
            errors.append(f"EVENT {event_id}: previous-event hash does not match")
        calculated = canonical_event_hash(event)
        if event["event_sha256"].lower() != calculated:
            errors.append(f"EVENT {event_id}: event hash does not match canonical event content")
        previous_hash = event["event_sha256"].lower()

    for entry_id in sorted(set(entries) - event_entry_ids):
        errors.append(f"CHECK {entry_id}: missing append-only event")

    for entry in ledger["checks"]:
        entry_id = entry["entry_id"]
        for evidence in entry["evidence"]:
            evidence_path, path_error = safe_file(root, evidence["path"])
            if path_error:
                errors.append(f"CHECK {entry_id}: evidence {evidence['path']}: {path_error}")
                continue
            assert evidence_path is not None
            if sha256_file(evidence_path).lower() != evidence["sha256"].lower():
                errors.append(f"CHECK {entry_id}: evidence {evidence['path']} SHA-256 mismatch")
            if evidence.get("evidence_type") == "live_external_fact":
                url = evidence.get("source_url", "")
                parsed = urlparse(url) if isinstance(url, str) else None
                if not parsed or parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username or parsed.password:
                    errors.append(f"CHECK {entry_id}: live external fact requires a valid HTTPS source_url")

    for check_id, entry in latest_by_check.items():
        if entry["status"] != "PASS":
            continue
        checked_at = parse_datetime(entry.get("checked_at"))
        revalidate_by = parse_datetime(entry.get("revalidate_by"))
        if checked_at is None or revalidate_by is None:
            errors.append(f"CHECK {check_id}: PASS requires timezone-aware checked_at and revalidate_by")
            continue
        if checked_at > now:
            errors.append(f"CHECK {check_id}: checked_at is in the future")
        if revalidate_by <= now:
            errors.append(f"CHECK {check_id}: evidence is stale; append a STALE or INVALIDATED record")
        if revalidate_by < checked_at:
            errors.append(f"CHECK {check_id}: revalidate_by is earlier than checked_at")
        maximum = checked_at + timedelta(days=SEVERITY_DAYS[entry["severity"]])
        if revalidate_by > maximum:
            errors.append(f"CHECK {check_id}: evidence exceeds {SEVERITY_DAYS[entry['severity']]}-day severity freshness")
        if any(ev["evidence_type"] == "live_external_fact" for ev in entry["evidence"]):
            if revalidate_by > checked_at + timedelta(hours=24):
                errors.append(f"CHECK {check_id}: live external-fact evidence exceeds 24-hour freshness")

    if len(ledger["checks"]) != len(ledger["events"]):
        errors.append("LEDGER: checks and events must have a one-to-one append-only relationship")

    compliant = not errors and bool(latest_by_check) and all(
        item["status"] in ("PASS", "NOT_APPLICABLE") for item in latest_by_check.values()
    )
    if not latest_by_check:
        warnings.append("ledger has no check entries yet; structure is valid but no checks are verified")
    return {
        "valid": not errors, "compliant": compliant, "errors": sorted(errors), "warnings": warnings,
        "check_count": len(ledger["checks"]), "event_count": len(ledger["events"]),
        "latest_checks": [{"check_id": key, "entry_id": val["entry_id"], "status": val["status"]} for key, val in sorted(latest_by_check.items())],
        "project_id": ledger["project"]["id"], "source_revision": ledger["project"]["source_revision"]
    }


def validate_ledger(root: Path, ledger_relative: str) -> dict[str, Any]:
    root = root.resolve(strict=True)
    path, error = safe_file(root, ledger_relative)
    if error:
        return {"valid": False, "compliant": False, "errors": [f"LEDGER: {error}"], "warnings": [], "check_count": 0, "event_count": 0}
    assert path is not None
    try:
        data = load_json(path)
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
        return {"valid": False, "compliant": False, "errors": [f"LEDGER: {exc}"], "warnings": [], "check_count": 0, "event_count": 0}
    return validate_ledger_data(root, data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Project root")
    parser.add_argument("--ledger", default="architecture/project-verification-ledger.json", help="Ledger path relative to project root")
    parser.add_argument("--require-compliant", action="store_true", help="Return exit 2 unless each latest check is PASS or NOT_APPLICABLE")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)
    try:
        root = Path(args.root).resolve(strict=True)
        report = validate_ledger(root, args.ledger)
    except OSError as exc:
        print(f"ERROR: project root unavailable: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    else:
        print("Universal Project Verification Ledger")
        print(f"Project: {report.get('project_id', 'unknown')}")
        print(f"Source revision: {report.get('source_revision', 'unknown')}")
        print(f"Checks: {report.get('check_count', 0)}; events: {report.get('event_count', 0)}")
        print(f"Valid: {'YES' if report.get('valid') else 'NO'}; latest checks compliant: {'YES' if report.get('compliant') else 'NO'}")
        for warning in report.get("warnings", []):
            print(f"WARNING: {warning}")
        for error in report.get("errors", []):
            print(f"ERROR: {error}")
    if report.get("errors"):
        return 1
    if args.require_compliant and not report.get("compliant"):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
