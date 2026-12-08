#!/usr/bin/env python3
"""Validate Agent Skills YAML, content contracts, references, catalogue, routing, and generic credential patterns."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from typing import Any
import yaml
from yaml.constructor import ConstructorError
from yaml.resolver import BaseResolver
from yaml.tokens import AliasToken, AnchorToken, TagToken

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
REQUIRED_SHARED = ("GLOBAL_RULES.md", "SKILL_RULES.md", "AI_CONTEXT.md")
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
MAX_FRONTMATTER_BYTES = 16 * 1024
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".bash", ".js", ".ts", ".tsx", ".jsx", ".php", ".html", ".xml", ".toml", ".ini", ".conf", ".sql"}
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build"}

SECRET_PATTERNS = {
    "SECRET-PEM-PRIVATE-KEY": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "SECRET-GITHUB-TOKEN": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "SECRET-AWS-ACCESS-ID": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "SECRET-GOOGLE-API-KEY": re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    "SECRET-SLACK-TOKEN": re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{20,}\b"),
    "SECRET-STRIPE-LIVE-KEY": re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b"),
    "SECRET-BEARER-CREDENTIAL": re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}={0,2}"),
}
INTERACTION_RULES = {
    "CONTRACT-NO-ASSUMPTIONS": re.compile(r"\b(?:do not|never)\b.{0,100}\b(?:invent|assume)\b", re.I | re.S),
    "CONTRACT-ONE-QUESTION": re.compile(r"\b(?:exactly one|one concise|one short)\b.{0,60}\bquestion\b", re.I | re.S),
    "CONTRACT-NO-BUNDLED-QUESTIONS": re.compile(r"\b(?:never bundle|do not bundle)\b.{0,60}\bquestions?\b", re.I | re.S),
    "CONTRACT-TRUTH-OVER-AGREEMENT": re.compile(r"\bdo not blindly agree\b|\bverify factual claims\b", re.I),
    "CONTRACT-SEPARATE-FACTS": re.compile(r"\bseparate verified facts\b", re.I),
    "CONTRACT-TRUTHFUL-REPORTING": re.compile(r"\breport actions and tests truthfully\b|\bnever claim (?:a )?(?:test|action)", re.I),
}
def _section_heading(*labels: str) -> re.Pattern[str]:
    """Match documented heading aliases, including numbered section headings."""
    alternatives = "|".join(re.escape(label) for label in labels)
    return re.compile(
        rf"^#{{2,4}}\s+(?:\d+[A-Z]?(?:\.\d+)*\.?\s+)?(?:{alternatives})\s*$",
        re.I | re.M,
    )


# These are heading-coverage hints, not behavioural or content-completeness tests.
# Equivalent prose under an unrecognized heading may still cover the same requirement.
STRUCTURE_CHECKS = {
    "TRIGGER-POSITIVE": _section_heading("Use when", "When to use", "Trigger", "Trigger conditions"),
    "TRIGGER-NEGATIVE": _section_heading("Do not use when", "When not to use", "Out of scope", "Scope boundaries"),
    "INPUTS": _section_heading("Inputs", "Prerequisites", "Required inputs", "Required inputs and scope", "Required context", "Before changes", "Understand purpose and audience", "Authorization and scope", "Initial image inspection"),
    "WORKFLOW": _section_heading("Workflow", "Procedure", "Process", "Execution steps", "Implementation steps", "Review sequence", "Core loop", "Discovery", "Preservation and change", "Change workflow", "Observability workflow", "Incident workflow", "Discovery and analysis", "Existing-project-first safeguards"),
    "FAILURE-HANDLING": _section_heading("Failure handling", "Errors and recovery", "Failure modes", "Recovery", "Incident workflow", "Error handling", "Failure recovery"),
    "SAFETY": _section_heading("Safety", "Safety boundaries", "Security rules", "Guardrails", "Rules", "Safety and rules", "Safety and privacy", "Non-negotiable controls", "Privacy controls", "Security and reliability rules", "Hard capability boundary", "Authorization and scope", "Privacy and data handling"),
    "OUTPUT": _section_heading("Output", "Deliverables", "Expected output", "Completion report", "Architecture reconstruction output", "Deliverables and verification", "Output requirements", "Required output", "Reporting"),
    "ACCEPTANCE": _section_heading("Acceptance criteria", "Completion criteria", "Validation", "Tests", "Quality assurance checklist", "Completion standard", "Validation scenarios", "Quality and test cases", "Test cases", "Minimum calculation and regression checks"),
}


class UniqueKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate keys."""


def _construct_unique_mapping(loader: UniqueKeySafeLoader, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
    loader.flatten_mapping(node)
    mapping: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError as exc:
            raise ConstructorError("while constructing a mapping", node.start_mark, "unhashable mapping key", key_node.start_mark) from exc
        if duplicate:
            raise ConstructorError("while constructing a mapping", node.start_mark, "duplicate mapping key", key_node.start_mark)
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeySafeLoader.add_constructor(BaseResolver.DEFAULT_MAPPING_TAG, _construct_unique_mapping)


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must begin with YAML frontmatter")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError("YAML frontmatter closing delimiter is missing")
    raw = "\n".join(lines[1:end])
    if len(raw.encode("utf-8")) > MAX_FRONTMATTER_BYTES:
        raise ValueError("YAML frontmatter exceeds the 16 KiB limit")
    try:
        for token in yaml.scan(raw):
            if isinstance(token, (AliasToken, AnchorToken, TagToken)):
                raise ValueError("YAML aliases, anchors, and explicit tags are not allowed")
        values = yaml.load(raw, Loader=UniqueKeySafeLoader)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        location = f" at line {mark.line + 1}" if mark else ""
        raise ValueError("invalid YAML frontmatter" + location) from None
    if not isinstance(values, dict):
        raise ValueError("YAML frontmatter must be a mapping")
    if not all(isinstance(key, str) for key in values):
        raise ValueError("frontmatter keys must be strings")
    metadata = values.get("metadata", {})
    if metadata is not None:
        if not isinstance(metadata, dict) or not all(isinstance(key, str) for key in metadata):
            raise ValueError("metadata must be a string-keyed mapping")
        if any(not isinstance(value, str) for value in metadata.values()):
            raise ValueError("metadata values must be strings")
    if values.get("allowed-tools") is not None and not isinstance(values["allowed-tools"], str):
        raise ValueError("allowed-tools must be a space-separated string")
    # Unknown fields are ignored for format forward compatibility.
    return values, "\n".join(lines[end + 1:])


def scan_text_for_secrets(text: str) -> list[str]:
    """Return rule IDs only; matched credential values are never returned."""
    return [rule_id for rule_id, pattern in SECRET_PATTERNS.items() if pattern.search(text)]


def _relative_file(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name


def validate_skill(skill_file: Path, root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    relative = _relative_file(skill_file, root)
    try:
        text = skill_file.read_text(encoding="utf-8")
        values, body = parse_frontmatter(text)
    except (OSError, UnicodeError, ValueError) as exc:
        return [f"{relative} [FRONTMATTER]: {exc}"], warnings
    unknown = set(values) - SPEC_FIELDS
    for field in sorted(unknown):
        warnings.append(f"{relative} [UNKNOWN-FRONTMATTER]: field {field!r} ignored for forward compatibility")
    name = values.get("name")
    description = values.get("description")
    if not isinstance(name, str) or not name:
        errors.append(f"{relative} [NAME]: missing or non-string name")
    elif not NAME_RE.fullmatch(name) or len(name) > 64:
        errors.append(f"{relative} [NAME]: invalid name")
    if isinstance(name, str) and name != skill_file.parent.name:
        errors.append(f"{relative} [NAME-MATCH]: name must match its parent folder")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{relative} [DESCRIPTION]: missing or non-string description")
    elif len(description) > 1024:
        errors.append(f"{relative} [DESCRIPTION-LENGTH]: description exceeds 1024 characters")
    if values.get("license") != "CC-BY-4.0":
        errors.append(f"{relative} [LICENSE]: library Skills must declare CC-BY-4.0")
    compatibility = values.get("compatibility")
    if compatibility is not None and (not isinstance(compatibility, str) or len(compatibility) > 500):
        errors.append(f"{relative} [COMPATIBILITY]: compatibility must be a string of at most 500 characters")
    if not body.strip():
        errors.append(f"{relative} [BODY]: instruction body is empty")
    if "Mandatory interaction contract" not in body:
        errors.append(f"{relative} [INTERACTION-CONTRACT]: missing mandatory interaction contract")
    for rule_id, pattern in INTERACTION_RULES.items():
        if not pattern.search(body):
            errors.append(f"{relative} [{rule_id}]: required interaction behaviour is not evidenced in the Skill text")
    for rule_id, pattern in STRUCTURE_CHECKS.items():
        if not pattern.search(body):
            warnings.append(f"{relative} [{rule_id}]: no recognized section heading found; advisory only, equivalent prose is not evaluated")
    if len(text.splitlines()) > 500:
        warnings.append(f"{relative} [SIZE]: SKILL.md exceeds 500 lines; move long detail to references where practical")
    for required in REQUIRED_SHARED:
        if f"../../{required}" not in text:
            errors.append(f"{relative} [SHARED-LINK]: missing link to ../../{required}")
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("https://", "http://", "mailto:", "#")):
            continue
        path_part = target.split("#", 1)[0]
        if not path_part:
            continue
        resolved = (skill_file.parent / path_part).resolve()
        try:
            resolved.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{relative} [LINK-ESCAPE]: local reference escapes the repository")
            continue
        if not resolved.exists():
            errors.append(f"{relative} [BROKEN-LINK]: relative reference does not exist")
    for rule_id in scan_text_for_secrets(text):
        errors.append(f"{relative} [{rule_id}]: possible credential material; matched value redacted")
    return errors, warnings


def _skill_routing_names(rules: str) -> list[str]:
    lines = rules.splitlines()
    start = next((i for i, line in enumerate(lines) if re.match(r"^##\s+\d+\.\s+Skill-to-rule routing matrix\s*$", line.strip())), None)
    if start is None:
        return []
    names: list[str] = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if not line.startswith("|"):
            continue
        cells = [cell.strip().strip(chr(96)) for cell in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0].lower() != "skill" and cells[0] and set(cells[0]) != {"-"}:
            names.append(cells[0])
    return names


def _text_files(root: Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def validate_library(root: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    skills_dir = root / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
    if not skill_files:
        return ["[INVENTORY]: no skill folders were found"], warnings
    names: list[str] = []
    for file in skill_files:
        skill_errors, skill_warnings = validate_skill(file, root)
        errors.extend(skill_errors)
        warnings.extend(skill_warnings)
        try:
            parsed_name = parse_frontmatter(file.read_text(encoding="utf-8"))[0].get("name")
            if isinstance(parsed_name, str):
                names.append(parsed_name)
        except (OSError, UnicodeError, ValueError):
            pass
    if len(names) != len(set(names)):
        errors.append("[INVENTORY]: duplicate Skill names found")
    for shared in REQUIRED_SHARED:
        path = root / shared
        if not path.is_file():
            errors.append(f"[SHARED-FILE]: missing {shared}")
        elif path.stat().st_size == 0:
            errors.append(f"[SHARED-FILE]: empty {shared}")
    catalog_path = root / "CATALOG.json"
    catalog_names: list[str] = []
    if not catalog_path.is_file():
        errors.append("[CATALOG]: missing CATALOG.json")
    else:
        try:
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            entries = catalog.get("skills")
            if not isinstance(entries, list):
                raise ValueError("skills must be an array")
            catalog_names = [item.get("name") for item in entries if isinstance(item, dict)]
            if catalog.get("skill_count") != len(skill_files) or len(entries) != len(skill_files):
                errors.append("[CATALOG-COUNT]: skill_count and entry count must match Skill folders")
            if len(catalog_names) != len(entries) or len(catalog_names) != len(set(catalog_names)):
                errors.append("[CATALOG-DUPLICATE]: catalogue has duplicate or malformed entries")
            if set(catalog_names) != set(names):
                errors.append("[CATALOG-NAMES]: catalogue names do not exactly match Skill folders")
            for item in entries:
                if not isinstance(item, dict):
                    continue
                item_name = item.get("name")
                item_path = item.get("path")
                expected = f"skills/{item_name}/SKILL.md" if isinstance(item_name, str) else None
                if item_path != expected or not isinstance(item_path, str) or not (root / item_path).is_file():
                    errors.append(f"[CATALOG-PATH]: invalid path for {item_name!r}")
                description_value = item.get("description")
                if not isinstance(description_value, str) or len(description_value) > 1024:
                    errors.append(f"[CATALOG-DESCRIPTION]: invalid description for {item_name!r}")
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            errors.append("[CATALOG-JSON]: invalid catalogue JSON or structure")
    rules_path = root / "SKILL_RULES.md"
    if not rules_path.is_file():
        errors.append("[ROUTING]: missing SKILL_RULES.md")
    else:
        routed = _skill_routing_names(rules_path.read_text(encoding="utf-8"))
        if len(routed) != len(set(routed)):
            errors.append("[ROUTING-DUPLICATE]: duplicate Skill ID in routing matrix")
        if set(routed) != set(names):
            errors.append("[ROUTING-MISMATCH]: routing matrix must contain each Skill exactly once")
    for path in _text_files(root):
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        relative = _relative_file(path, root)
        for rule_id in scan_text_for_secrets(content):
            errors.append(f"{relative} [{rule_id}]: possible credential material; matched value redacted")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--strict-structure", action="store_true", help="Treat structural recommendations as failures")
    args = parser.parse_args()
    errors, warnings = validate_library(args.root.resolve())
    if args.strict_structure and warnings:
        errors.extend(warnings)
    if warnings:
        print(f"WARN: {len(warnings)} structural recommendation(s)")
        for warning in warnings:
            print("- " + warning)
    if errors:
        print(f"FAIL: {len(errors)} validation issue(s)")
        for error in errors:
            print("- " + error)
        return 1
    count = len(list((args.root.resolve() / "skills").glob("*/SKILL.md")))
    print(f"PASS: {count} skills, YAML frontmatter, interaction contracts, shared/local links, catalogue, exact routing, generic credential scan")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
