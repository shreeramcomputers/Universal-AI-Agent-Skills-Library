#!/usr/bin/env python3
"""Check and safely synchronize explicitly managed shared SKILL.md sections."""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "scripts" / "skill_boilerplate.json"
SKILLS = ROOT / "skills"


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key!r}")
        result[key] = value
    return result


def load_config(path: Path = CANONICAL) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    if not isinstance(data, dict):
        raise ValueError("canonical root must be an object")
    groups = data.get("groups")
    if not isinstance(groups, dict) or not groups:
        raise ValueError("canonical file needs a non-empty 'groups' object")
    for name, group in groups.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", name):
            raise ValueError(f"unsafe group name: {name!r}")
        if not isinstance(group, dict):
            raise ValueError(f"group {name!r} must be an object")
        heading, canonical, members = (group.get(k) for k in ("heading", "canonical", "members"))
        if not isinstance(heading, str) or not re.fullmatch(r"## [^\r\n]+", heading):
            raise ValueError(f"group {name!r}: heading must be one level-2 heading")
        if not isinstance(canonical, str) or not canonical.strip():
            raise ValueError(f"group {name!r}: canonical text must be a non-empty string")
        if re.search(r"(?m)^##\s", canonical):
            raise ValueError(f"group {name!r}: canonical text must not contain level-2 headings")
        if not isinstance(members, list) or not members:
            raise ValueError(f"group {name!r}: members must be a non-empty array")
        if any(not isinstance(member, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", member) for member in members):
            raise ValueError(f"group {name!r}: members contain an unsafe skill name")
        if len(set(members)) != len(members):
            raise ValueError(f"group {name!r}: duplicate members")
    return data


def skill_path(name: str) -> Path:
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise ValueError(f"unsafe skill name: {name!r}")
    root = SKILLS.resolve()
    path = (SKILLS / name / "SKILL.md").resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"skill path escapes skills directory: {name!r}")
    return path


def _section_matches(text: str, heading: str) -> list[re.Match[str]]:
    pattern = re.compile(r"(?m)^" + re.escape(heading) + r"\r?\n(?P<body>.*?)(?=^##\s|\Z)", re.S)
    return list(pattern.finditer(text))


def get_section(text: str, heading: str) -> str | None:
    matches = _section_matches(text, heading)
    if len(matches) > 1:
        raise ValueError(f"duplicate section heading {heading!r}")
    return None if not matches else matches[0].group("body").strip()


def replace_section(text: str, heading: str, canonical: str) -> str:
    matches = _section_matches(text, heading)
    if len(matches) != 1:
        raise ValueError(f"expected exactly one section {heading!r}; found {len(matches)}")
    match = matches[0]
    body_start, body_end = match.start("body"), match.end("body")
    old_body = text[body_start:body_end]
    newline = "\r\n" if "\r\n" in old_body else "\n"
    replacement = canonical.strip().replace("\r\n", "\n").replace("\n", newline)
    suffix = newline * (2 if text[body_end:].strip() else 1)
    return text[:body_start] + replacement + suffix + text[body_end:].lstrip("\r\n")


def _preflight(config: dict[str, Any]) -> tuple[list[str], dict[Path, str]]:
    problems: list[str] = []
    contents: dict[Path, str] = {}
    for group_name, group in config["groups"].items():
        for member in group["members"]:
            path = skill_path(member)
            if not path.is_file():
                problems.append(f"[{group_name}] {member}: SKILL.md not found")
                continue
            try:
                source = path.read_text(encoding="utf-8")
                current = get_section(source, group["heading"])
                if current is None:
                    problems.append(f"[{group_name}] {member}: section {group['heading']!r} missing")
                elif current != group["canonical"].strip():
                    contents[path] = replace_section(source, group["heading"], group["canonical"])
            except (OSError, UnicodeError, ValueError) as exc:
                problems.append(f"[{group_name}] {member}: {exc}")
    return problems, contents


def check(config: dict[str, Any]) -> list[str]:
    problems, _ = _preflight(config)
    for group_name, group in config["groups"].items():
        for member in group["members"]:
            path = skill_path(member)
            if not path.is_file():
                continue
            try:
                current = get_section(path.read_text(encoding="utf-8"), group["heading"])
                if current is not None and current != group["canonical"].strip():
                    problems.append(f"[{group_name}] {member}: differs from canonical (review, then run --write)")
            except (OSError, UnicodeError, ValueError) as exc:
                problems.append(f"[{group_name}] {member}: {exc}")
    return problems


def write(config: dict[str, Any]) -> list[str]:
    problems, staged = _preflight(config)
    if problems:
        raise ValueError("preflight failed; no files changed:\n" + "\n".join(problems))
    if not staged:
        return []
    originals = {path: path.read_bytes() for path in staged}
    temp_paths: dict[Path, Path] = {}
    replaced: list[Path] = []
    try:
        for path, content in staged.items():
            fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
            tmp = Path(tmp_name)
            temp_paths[path] = tmp
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
        for path, tmp in temp_paths.items():
            os.replace(tmp, path)
            replaced.append(path)
    except Exception as exc:
        rollback_errors = []
        for path in reversed(replaced):
            try:
                fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.rollback.", suffix=".tmp", dir=path.parent)
                with os.fdopen(fd, "wb") as stream:
                    stream.write(originals[path])
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(tmp_name, path)
            except Exception as rollback_exc:
                rollback_errors.append(f"{path}: {rollback_exc}")
        detail = f"write failed: {exc}"
        if rollback_errors:
            detail += "; rollback also failed: " + "; ".join(rollback_errors)
        raise RuntimeError(detail) from exc
    finally:
        for tmp in temp_paths.values():
            try:
                tmp.unlink(missing_ok=True)
            except OSError:
                pass
    return [str(path.relative_to(SKILLS)) for path in staged]


def report(config: dict[str, Any]) -> list[str]:
    lines = []
    for group_name, group in config["groups"].items():
        managed = set(group["members"])
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            name = path.parent.name
            if name in managed:
                continue
            try:
                current = get_section(path.read_text(encoding="utf-8"), group["heading"])
                state = "section absent" if current is None else "own variant (unmanaged)"
            except (OSError, UnicodeError, ValueError) as exc:
                state = f"unreadable/ambiguous ({exc})"
            lines.append(f"[{group_name}] {name}: {state}")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--report", action="store_true")
    args = parser.parse_args(argv)
    try:
        config = load_config()
        if args.check:
            problems = check(config)
            if problems:
                print("\n".join(problems))
                print(f"FAIL: {len(problems)} boilerplate issue(s)")
                return 1
            total = sum(len(group["members"]) for group in config["groups"].values())
            print(f"PASS: {total} managed sections match canonical text")
            return 0
        if args.write:
            changed = write(config)
            print("\n".join(changed) if changed else "No changes needed")
            return 0
        lines = report(config)
        print("\n".join(lines) if lines else "No unmanaged Skills found")
        return 0
    except (OSError, UnicodeError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
