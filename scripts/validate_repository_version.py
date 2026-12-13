#!/usr/bin/env python3
"""Validate canonical repository version metadata and enforce SemVer bumps."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any

REPOSITORY = "shreeramcomputers/Universal-AI-Agent-Skills-Library"
SEMVER_RE = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$"
)
SHA_RE = re.compile(r"^[0-9a-fA-F]{40,64}$")
COMPONENTS = {"ai_repository_context", "catalogue", "global_rules", "skill_rules"}


class VersionValidationError(Exception):
    pass


def parse_semver(value: Any, label: str = "version") -> tuple[int, int, int]:
    if not isinstance(value, str):
        raise VersionValidationError(f"{label} must be a string.")
    match = SEMVER_RE.fullmatch(value)
    if not match:
        raise VersionValidationError(f"{label} is not valid SemVer: {value!r}.")
    if match.group(4):
        for part in match.group(4).split("."):
            if not part or (part.isdigit() and len(part) > 1 and part.startswith("0")):
                raise VersionValidationError(f"{label} has an invalid prerelease identifier.")
    if match.group(5):
        for part in match.group(5).split("."):
            if not part:
                raise VersionValidationError(f"{label} has an invalid build identifier.")
    return tuple(int(match.group(i)) for i in (1, 2, 3))


def compare_semver(left: str, right: str) -> int:
    """Compare SemVer precedence; build metadata does not affect precedence."""
    def parts(value: str) -> tuple[tuple[int, int, int], tuple[str, ...] | None]:
        core = parse_semver(value)
        match = SEMVER_RE.fullmatch(value)
        assert match is not None  # parse_semver has already validated the value.
        prerelease = tuple(match.group(4).split(".")) if match.group(4) else None
        return core, prerelease

    left_core, left_pre = parts(left)
    right_core, right_pre = parts(right)
    if left_core != right_core:
        return (left_core > right_core) - (left_core < right_core)
    if left_pre is None and right_pre is None:
        return 0
    if left_pre is None:
        return 1
    if right_pre is None:
        return -1

    for left_id, right_id in zip(left_pre, right_pre):
        if left_id == right_id:
            continue
        left_numeric = left_id.isdigit()
        right_numeric = right_id.isdigit()
        if left_numeric and right_numeric:
            return (int(left_id) > int(right_id)) - (int(left_id) < int(right_id))
        if left_numeric != right_numeric:
            return -1 if left_numeric else 1
        return (left_id > right_id) - (left_id < right_id)
    return (len(left_pre) > len(right_pre)) - (len(left_pre) < len(right_pre))


def read_json(path: Path, label: str) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise VersionValidationError(f"Missing {label}.") from exc
    except json.JSONDecodeError as exc:
        raise VersionValidationError(f"Invalid JSON in {label}: {exc}") from exc
    if not isinstance(value, dict):
        raise VersionValidationError(f"{label} must be a JSON object.")
    return value


def find_version(text: str, pattern: str, label: str) -> str:
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise VersionValidationError(f"Missing version marker in {label}.")
    return match.group(1)


def validate_manifest(root: Path) -> dict[str, Any]:
    root = root.resolve()
    manifest = read_json(root / "VERSION.json", "VERSION.json")
    if manifest.get("repository") != REPOSITORY:
        raise VersionValidationError("VERSION.json repository identity mismatch.")
    version = manifest.get("version")
    parse_semver(version, "repository version")
    if manifest.get("versioning") != "SemVer 2.0.0":
        raise VersionValidationError('versioning must be "SemVer 2.0.0".')
    release_date = manifest.get("release_date")
    if not isinstance(release_date, str):
        raise VersionValidationError("release_date must be YYYY-MM-DD.")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", release_date):
        raise VersionValidationError("release_date must be YYYY-MM-DD.")
    try:
        date.fromisoformat(release_date)
    except ValueError as exc:
        raise VersionValidationError("release_date must be YYYY-MM-DD.") from exc

    components = manifest.get("components")
    if not isinstance(components, dict) or set(components) != COMPONENTS:
        raise VersionValidationError("VERSION.json components are incomplete or unexpected.")
    for name, value in components.items():
        parse_semver(value, f"component {name}")

    index_text = (root / "INDEX.md").read_text(encoding="utf-8")
    catalogue = read_json(root / "CATALOG.json", "CATALOG.json")
    global_text = (root / "GLOBAL_RULES.md").read_text(encoding="utf-8")
    skill_text = (root / "SKILL_RULES.md").read_text(encoding="utf-8")
    actual = {
        "ai_repository_context": find_version(
            index_text,
            r"^\*\*Repository version:\*\*\s*[0-9A-Za-z.+-]+\s*\|\s*"
            r"\*\*AI Repository Context Version:\*\*\s*([0-9A-Za-z.+-]+)",
            "INDEX.md",
        ),
        "catalogue": catalogue.get("version"),
        "global_rules": find_version(
            global_text, r"^\*\*Version:\*\*\s*([0-9A-Za-z.+-]+)", "GLOBAL_RULES.md"
        ),
        "skill_rules": find_version(
            skill_text, r"^\*\*Version:\*\*\s*([0-9A-Za-z.+-]+)", "SKILL_RULES.md"
        ),
    }
    for name, actual_version in actual.items():
        parse_semver(actual_version, f"{name} source version")
        if components[name] != actual_version:
            raise VersionValidationError(
                f"{name} mismatch: manifest={components[name]}, source={actual_version}."
            )

    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    headings = [
        line.strip() for line in changelog.splitlines()
        if line.startswith("## ") and line.strip() != "## Unreleased"
    ]
    expected = f"## {version} — {release_date}"
    if not headings or headings[0] != expected:
        raise VersionValidationError(
            f"Latest CHANGELOG release must be {expected!r}."
        )
    return manifest


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", *args], cwd=root, text=True, capture_output=True, check=False
    )
    if result.returncode:
        raise VersionValidationError(result.stderr.strip() or "Git command failed.")
    return result


def validate_transition(root: Path, base_ref: str) -> None:
    root = root.resolve()
    if not SHA_RE.fullmatch(base_ref):
        raise VersionValidationError("--base-ref must be a full commit SHA.")
    git(root, "rev-parse", "--verify", f"{base_ref}^{{commit}}")
    exists = subprocess.run(
        ["git", "cat-file", "-e", f"{base_ref}:VERSION.json"],
        cwd=root, text=True, capture_output=True, check=False
    )
    if exists.returncode:
        print("[INFO] Base commit predates VERSION.json; initial baseline accepted.")
        return

    try:
        previous = json.loads(git(root, "show", f"{base_ref}:VERSION.json").stdout)
    except json.JSONDecodeError as exc:
        raise VersionValidationError(f"Base VERSION.json is invalid: {exc}") from exc
    if not isinstance(previous, dict):
        raise VersionValidationError("Base VERSION.json must be an object.")
    old_version_text = previous.get("version")
    parse_semver(old_version_text, "base repository version")

    changed = {
        item for item in git(root, "diff", "--name-only", f"{base_ref}...HEAD").stdout.splitlines()
        if item
    }
    if not changed:
        return
    if "VERSION.json" not in changed:
        raise VersionValidationError(
            "Repository files changed without changing VERSION.json."
        )
    current = read_json(root / "VERSION.json", "VERSION.json")
    new_version_text = current.get("version")
    parse_semver(new_version_text, "current repository version")
    if compare_semver(new_version_text, old_version_text) <= 0:
        raise VersionValidationError(
            f"Repository version must increase: {old_version_text} -> "
            f"{new_version_text}."
        )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--base-ref")
    args = parser.parse_args()
    try:
        manifest = validate_manifest(args.root)
        if args.base_ref:
            validate_transition(args.root, args.base_ref)
        print(f"[PASS] Repository version {manifest['version']} is consistent.")
        return 0
    except (VersionValidationError, OSError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
