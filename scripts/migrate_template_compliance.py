#!/usr/bin/env python3
"""Safely migrate schema 1.0.0, 1.1.0 or 1.2.0 manifests to template 3.9.0."""
from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

import yaml
from yaml.tokens import AliasToken, AnchorToken, TagToken

from validate_template_compliance import UniqueKeyLoader

SCHEMA_VERSION = "1.2.0"
TEMPLATE_VERSION = "3.9.0"
REGISTRY_VERSION = "1.6.0"
SOURCE_SCHEMA_VERSIONS = {"1.0.0", "1.1.0", "1.2.0"}
NEW_CONTROLS = [
    "DEPENDENCY-FIRST-DISCOVERY",
    "BACKEND-OUTSIDE-DOCUMENT-ROOT",
    "SERVER-RUNTIME-CONFIG-DISCOVERY",
    "PROJECT-MEMORY-CONTINUITY",
    "INCREMENTAL-REVALIDATION",
    "AI-MEMORY-PRIVACY",
    "AUTH-ASSURANCE-BOT-DEFENSE",
    "PAGE-SURFACE-SECURITY-COVERAGE",
    "BOT-AUTOMATION-DEFENSE",
    "USER-ACCOUNT-LIFECYCLE-ERASURE",
]


def migrate_manifest(old: dict) -> dict:
    if not isinstance(old, dict) or old.get("schema_version") not in SOURCE_SCHEMA_VERSIONS:
        raise ValueError("only schema_version 1.0.0, 1.1.0 or 1.2.0 manifests are supported")
    result = copy.deepcopy(old)
    result["schema_version"] = SCHEMA_VERSION
    result["template_version"] = TEMPLATE_VERSION
    result["registry_version"] = REGISTRY_VERSION
    if not isinstance(result.get("controls"), list):
        raise ValueError("manifest controls must be a list")

    seen: set[str] = set()
    for control in result["controls"]:
        if not isinstance(control, dict):
            raise ValueError("every control must be a mapping")
        control_id = control.get("id")
        if not isinstance(control_id, str) or not control_id or control_id in seen:
            raise ValueError("every existing control needs a unique non-empty id")
        seen.add(control_id)
        checked_at = control.get("checked_at")
        if isinstance(checked_at, str) and checked_at.strip():
            # Historical evidence is never silently promoted to current evidence.
            control["revalidate_by"] = checked_at
        evidence = control.get("evidence", [])
        if not isinstance(evidence, list):
            raise ValueError("control evidence must be a list")
        for entry in evidence:
            if not isinstance(entry, dict):
                raise ValueError("evidence entries must be mappings")
            entry.setdefault("evidence_type", "file")
        status = control.get("status")
        if status == "PASS":
            control["status"] = "UNVERIFIED"
            control["reason"] = "Migrated historical PASS. Re-run the check and attach current evidence before marking PASS."
        elif status == "EXCEPTION_APPROVED":
            control["status"] = "UNVERIFIED"
            control["reason"] = "Migrated historical exception. Reassess risk, approval, evidence freshness and expiry."
        elif status == "NOT_APPLICABLE" and not str(control.get("reason", "")).strip():
            control["status"] = "UNVERIFIED"
            control["reason"] = "Historical NOT_APPLICABLE had no reason; reassess applicability."

    for control_id in NEW_CONTROLS:
        if control_id not in seen:
            result["controls"].append({
                "id": control_id,
                "status": "UNVERIFIED",
                "owner": "unassigned",
                "reason": "Control absent from the source manifest; assess the actual project under template 3.9.0 before assigning a result.",
                "evidence": [],
            })
    return result


def migrate_file(input_path: Path, output_path: Path) -> dict:
    source = input_path.resolve(strict=True)
    if input_path.is_symlink() or source == output_path.resolve(strict=False):
        raise ValueError("input must not be a symlink and input/output must differ")
    if output_path.exists() or output_path.is_symlink():
        raise FileExistsError("output already exists; migration never overwrites files")
    if not output_path.parent.is_dir():
        raise FileNotFoundError("output directory must already exist")
    raw = source.read_text(encoding="utf-8")
    for token in yaml.scan(raw):
        if isinstance(token, (AliasToken, AnchorToken, TagToken)):
            raise ValueError("YAML aliases, anchors and explicit tags are not allowed")
    migrated = migrate_manifest(yaml.load(raw, Loader=UniqueKeyLoader))
    with output_path.resolve(strict=False).open("x", encoding="utf-8", newline="\n") as handle:
        yaml.safe_dump(migrated, handle, sort_keys=False, allow_unicode=True)
    return migrated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Existing schema 1.0.0, 1.1.0 or 1.2.0 manifest")
    parser.add_argument("--output", required=True, help="New output path; must not already exist")
    args = parser.parse_args(argv)
    try:
        migrated = migrate_file(Path(args.input), Path(args.output))
    except (OSError, UnicodeError, yaml.YAMLError, ValueError) as exc:
        print(f"MIGRATION FAILED: {exc}", file=sys.stderr)
        return 1
    counts: dict[str, int] = {}
    for item in migrated["controls"]:
        status = item.get("status", "UNKNOWN")
        counts[status] = counts.get(status, 0) + 1
    print("Migration file created; source manifest preserved.")
    print("Statuses: " + ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    print("Historical PASS/exception states were not automatically approved.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
