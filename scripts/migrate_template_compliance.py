#!/usr/bin/env python3
"""Safely migrate a v1.0.0 compliance manifest to schema 1.1.0."""
from __future__ import annotations
import argparse, copy, sys
from pathlib import Path
import yaml
from yaml.tokens import AliasToken, AnchorToken, TagToken
from validate_template_compliance import UniqueKeyLoader

SCHEMA_VERSION = "1.1.0"
TEMPLATE_VERSION = "3.2.0"
REGISTRY_VERSION = "1.1.0"
SOURCE_SCHEMA_VERSION = "1.0.0"

def migrate_manifest(old: dict) -> dict:
    if not isinstance(old, dict) or old.get("schema_version") != SOURCE_SCHEMA_VERSION:
        raise ValueError("only schema_version 1.0.0 manifests are supported")
    result = copy.deepcopy(old)
    result["schema_version"] = SCHEMA_VERSION
    result["template_version"] = TEMPLATE_VERSION
    result["registry_version"] = REGISTRY_VERSION
    if not isinstance(result.get("controls"), list):
        raise ValueError("manifest controls must be a list")
    for control in result["controls"]:
        if not isinstance(control, dict):
            raise ValueError("every control must be a mapping")
        checked_at = control.get("checked_at")
        if not isinstance(checked_at, str) or not checked_at.strip():
            raise ValueError("each control needs its original checked_at; migration will not invent it")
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
            control["reason"] = "Migrated from historical PASS. Re-run the check and supply current freshness evidence plus independent human review before marking PASS."
        elif status == "EXCEPTION_APPROVED":
            control["status"] = "UNVERIFIED"
            control["reason"] = "Migrated from historical exception. Reassess risk, approval, evidence freshness and expiry before requesting a new exception."
        elif status == "NOT_APPLICABLE" and not str(control.get("reason", "")).strip():
            control["status"] = "UNVERIFIED"
            control["reason"] = "Historical NOT_APPLICABLE had no reason; reassess applicability."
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
    parser.add_argument("--input", required=True, help="Existing schema 1.0.0 manifest")
    parser.add_argument("--output", required=True, help="New output path; must not already exist")
    args = parser.parse_args(argv)
    try:
        migrated = migrate_file(Path(args.input), Path(args.output))
    except (OSError, UnicodeError, yaml.YAMLError, ValueError) as exc:
        print(f"MIGRATION FAILED: {exc}", file=sys.stderr)
        return 1
    counts = {}
    for item in migrated["controls"]:
        counts[item.get("status", "UNKNOWN")] = counts.get(item.get("status", "UNKNOWN"), 0) + 1
    print("Migration file created; source manifest preserved.")
    print("Statuses: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print("No historical PASS or exception was automatically approved.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
