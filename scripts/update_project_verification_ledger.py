#!/usr/bin/env python3
"""Append a verified project check and hash-chained event to an authorized local ledger."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from validate_project_verification_ledger import (
    MAX_LEDGER_BYTES, canonical_event_hash, load_json, safe_file, validate_ledger_data
)

SENSITIVE_KEY = re.compile(r"(?:password|passwd|secret|private.?key|access.?token|refresh.?token|api.?key|otp|credential)", re.I)
SENSITIVE_VALUE = re.compile(r"(?:-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b|\bAIza[0-9A-Za-z_-]{30,}\b|\bBearer\s+[A-Za-z0-9._~+/-]{24,})", re.I)
ALLOWED_ACTIONS = {"CHECK_RECORDED", "CHECK_REUSED", "CHECK_RERUN", "CHECK_STALE", "CHECK_INVALIDATED", "CHECK_CORRECTED"}
STALE_ONLY_ERRORS = ("evidence is stale; append a STALE or INVALIDATED record",)


def scan_sensitive_values(value: Any, path: str = "$") -> list[str]:
    findings: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            if SENSITIVE_KEY.search(str(key)):
                findings.append(f"prohibited secret-like field at {path}.{key}")
            findings.extend(scan_sensitive_values(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            findings.extend(scan_sensitive_values(child, f"{path}[{index}]"))
    elif isinstance(value, str) and SENSITIVE_VALUE.search(value):
        findings.append(f"credential-like value at {path}; value redacted")
    return findings


def atomic_write(path: Path, payload: bytes) -> None:
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temp_path = Path(temp_name)
    try:
        if hasattr(os, "fchmod"):
            os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
        try:
            dir_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except (OSError, AttributeError):
            pass
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def append_entry(root: Path, ledger_relative: str, entry: dict[str, Any], action: str, actor: str) -> dict[str, Any]:
    root = root.resolve(strict=True)
    if action not in ALLOWED_ACTIONS:
        raise ValueError("unsupported event action")
    ledger_path, path_error = safe_file(root, ledger_relative)
    if path_error:
        raise ValueError(f"ledger path: {path_error}")
    assert ledger_path is not None
    lock_path = ledger_path.with_name(ledger_path.name + ".lock")
    if lock_path.is_symlink():
        raise ValueError("ledger lock path must not be a symlink")
    try:
        lock_fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as exc:
        raise RuntimeError("ledger is locked by another updater; verify whether a prior process crashed before removing the lock") from exc

    try:
        os.write(lock_fd, f"pid={os.getpid()}\n".encode("ascii"))
        os.fsync(lock_fd)
        os.close(lock_fd)
        ledger = load_json(ledger_path, MAX_LEDGER_BYTES)
        report = validate_ledger_data(root, ledger)
        if not report["valid"]:
            only_freshness = bool(report["errors"]) and all(
                any(fragment in error for fragment in STALE_ONLY_ERRORS) for error in report["errors"]
            )
            if not (action in ("CHECK_STALE", "CHECK_INVALIDATED") and only_freshness):
                raise ValueError("existing ledger must be structurally valid before append: " + "; ".join(report["errors"]))

        if not isinstance(entry, dict):
            raise ValueError("check entry must be a JSON object")
        sensitive = scan_sensitive_values(entry)
        if sensitive:
            raise ValueError("ledger entry rejected: " + "; ".join(sensitive))
        entry = dict(entry)
        entry.setdefault("entry_id", uuid.uuid4().hex)
        now = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
        entry["recorded_at"] = now

        schema = load_json(root / "schemas/project-verification-ledger.schema.json", 1024 * 1024)
        entry_schema = {
            "$schema": schema["$schema"],
            "$defs": schema["$defs"],
            **schema["$defs"]["checkEntry"],
        }
        Draft202012Validator.check_schema(entry_schema)
        entry_validator = Draft202012Validator(entry_schema, format_checker=FormatChecker())
        entry_errors = sorted(entry_validator.iter_errors(entry), key=lambda issue: list(issue.path))
        if entry_errors:
            raise ValueError("invalid check entry: " + "; ".join(issue.message for issue in entry_errors))

        if any(old["entry_id"] == entry["entry_id"] for old in ledger["checks"]):
            raise ValueError("entry_id already exists; append a new unique record")
        if action == "CHECK_STALE" and entry["status"] != "STALE":
            raise ValueError("CHECK_STALE requires an entry with status STALE")
        if action == "CHECK_INVALIDATED" and entry["status"] != "INVALIDATED":
            raise ValueError("CHECK_INVALIDATED requires an entry with status INVALIDATED")
        if action == "CHECK_REUSED" and entry["status"] != "PASS":
            raise ValueError("CHECK_REUSED requires the reused evidence to retain PASS status")
        if action in ("CHECK_STALE", "CHECK_INVALIDATED") and not entry.get("reason"):
            raise ValueError("stale/invalidated entry needs a reason")
        if not isinstance(actor, str) or not actor.strip() or len(actor) > 128:
            raise ValueError("actor must be a non-empty identifier (max 128 characters)")

        previous_hash = ledger["events"][-1]["event_sha256"] if ledger["events"] else "0" * 64
        event = {
            "event_id": uuid.uuid4().hex,
            "entry_id": entry["entry_id"],
            "check_id": entry["check_id"],
            "action": action,
            "occurred_at": now,
            "actor": actor.strip(),
            "source_revision": entry["source_revision"],
            "previous_event_sha256": previous_hash,
            "event_sha256": ""
        }
        if entry.get("reason"):
            event["reason"] = entry["reason"]
        event["event_sha256"] = canonical_event_hash(event)
        ledger["checks"].append(entry)
        ledger["events"].append(event)
        ledger["project"]["source_revision"] = entry["source_revision"]
        ledger["project"]["updated_at"] = now
        after = validate_ledger_data(root, ledger)
        permitted_stale_transition = (
            action in ("CHECK_STALE", "CHECK_INVALIDATED")
            and bool(after["errors"])
            and all(any(fragment in error for fragment in STALE_ONLY_ERRORS) for error in after["errors"])
        )
        if not after["valid"] and not permitted_stale_transition:
            raise ValueError("new ledger state failed validation: " + "; ".join(after["errors"]))

        data = (json.dumps(ledger, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
        if len(data) > MAX_LEDGER_BYTES:
            raise ValueError("updated ledger exceeds the 5 MiB limit")
        atomic_write(ledger_path, data)
        return after
    finally:
        try:
            lock_path.unlink(missing_ok=True)
        except OSError:
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".", help="Project root")
    parser.add_argument("--ledger", required=True, help="Existing ledger path relative to project root")
    parser.add_argument("--entry-file", required=True, help="Sanitized JSON check record path relative to project root")
    parser.add_argument("--action", required=True, choices=sorted(ALLOWED_ACTIONS))
    parser.add_argument("--actor", required=True, help="Authorized actor/tool identifier")
    args = parser.parse_args(argv)
    try:
        root = Path(args.root).resolve(strict=True)
        entry_path, error = safe_file(root, args.entry_file)
        if error:
            raise ValueError(f"entry file: {error}")
        assert entry_path is not None
        entry = load_json(entry_path)
        result = append_entry(root, args.ledger, entry, args.action, args.actor)
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        print(f"LEDGER UPDATE FAILED: {exc}", file=sys.stderr)
        return 1
    print("Ledger update appended; prior entries were retained.")
    print(f"Checks: {result['check_count']}; events: {result['event_count']}; ledger valid: {result['valid']}")
    if result["errors"]:
        print("Remaining stale evidence: " + "; ".join(result["errors"]))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
