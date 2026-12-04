#!/usr/bin/env python3
"""Install skills and shared rules with preview and recoverable overwrites."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SHARED = ("GLOBAL_RULES.md", "SKILL_RULES.md", "AI_CONTEXT.md")
PRESERVE_IF_PRESENT = {"AI_CONTEXT.md"}
SUPPORTING_DOCS = ("docs/APPLICATION_DELIVERY_LIFECYCLE.md",)


def _remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists() or path.is_symlink():
        path.unlink()


def _copy(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_symlink():
        target.symlink_to(source.readlink(), target_is_directory=source.is_dir())
    elif source.is_dir():
        shutil.copytree(source, target, symlinks=True)
    else:
        shutil.copy2(source, target, follow_symlinks=False)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--skill", action="append", help="Skill folder name; may be repeated")
    group.add_argument("--all", action="store_true", help="Install every skill in this library")
    parser.add_argument("--destination", type=Path, default=Path(".agents/skills"))
    parser.add_argument("--dry-run", action="store_true", help="Show planned changes without writing")
    parser.add_argument(
        "--force", action="store_true",
        help="Replace conflicting targets after creating a timestamped recoverable backup",
    )
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parents[1]
    skills_root = root / "skills"
    selected = sorted(p.name for p in skills_root.iterdir() if p.is_dir()) if args.all else args.skill
    if not selected:
        parser.error("No skills were selected")

    for name in selected:
        if Path(name).name != name or name in {".", ".."}:
            parser.error("Invalid skill name: " + repr(name))
        if not (skills_root / name / "SKILL.md").is_file():
            parser.error("Unknown skill: " + name)

    destination = args.destination.expanduser().resolve()
    shared_destination = destination.parent
    if (
        destination in {root, skills_root}
        or root in destination.parents
        or destination in root.parents
        or skills_root in destination.parents
        or shared_destination == root
        or root in shared_destination.parents
    ):
        parser.error("Destination and shared-file directory must not overlap the source repository")

    targets: list[tuple[Path, Path, Path]] = []
    preserved: list[Path] = []
    for name in SHARED:
        source = root / name
        target = shared_destination / name
        if name in PRESERVE_IF_PRESENT and (target.exists() or target.is_symlink()):
            preserved.append(target)
            continue
        targets.append((source, target, Path(name)))
    for rel in SUPPORTING_DOCS:
        source = root / rel
        targets.append((source, shared_destination / rel, Path(rel)))
    for name in selected:
        source = skills_root / name
        targets.append((source, destination / name, Path("skills") / name))

    missing_sources = [str(source) for source, _, _ in targets if not source.exists()]
    if missing_sources:
        parser.error("Missing required source(s): " + ", ".join(missing_sources))

    conflicts = [(target, relative) for _, target, relative in targets if target.exists() or target.is_symlink()]
    if conflicts and not args.force and not args.dry_run:
        print("Refusing to overwrite existing targets. Review them or rerun with --force:", file=sys.stderr)
        for path, _ in conflicts:
            print("- " + str(path), file=sys.stderr)
        for path in preserved:
            print("- PRESERVE USER CONTEXT: " + str(path), file=sys.stderr)
        return 2

    print("Planned installation:")
    for source, target, _ in targets:
        action = "REPLACE (backup required)" if target.exists() or target.is_symlink() else "CREATE"
        print(f"- {action}: {source} -> {target}")
    for path in preserved:
        print(f"- PRESERVE USER CONTEXT: {path}")
    if args.dry_run:
        if conflicts and not args.force:
            print("DRY RUN: conflicts found; no files changed. Add --force to preview a backed-up replacement.")
        else:
            print("DRY RUN: no files changed.")
        return 0

    shared_destination.mkdir(parents=True, exist_ok=True)
    stage_root = Path(tempfile.mkdtemp(prefix=".skill-install-stage-", dir=shared_destination))
    backup_root: Path | None = None
    original_targets = {target: (target.exists() or target.is_symlink()) for _, target, _ in targets}
    apply_started = False

    try:
        staged: list[tuple[Path, Path, Path]] = []
        for source, target, relative in targets:
            staged_target = stage_root / relative
            _copy(source, staged_target)
            staged.append((staged_target, target, relative))

        if conflicts:
            backup_base = shared_destination / ".skill-install-backups"
            backup_base.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            backup_root = Path(tempfile.mkdtemp(prefix=stamp + "-", dir=backup_base))
            for _, target, relative in targets:
                if target.exists() or target.is_symlink():
                    _copy(target, backup_root / relative)
            manifest = {
                "created_at": datetime.now(timezone.utc).isoformat(),
                "targets": [
                    str(relative) for _, _, relative in targets
                    if (backup_root / relative).exists() or (backup_root / relative).is_symlink()
                ],
            }
            (backup_root / "BACKUP_MANIFEST.json").write_text(
                json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
            )

        apply_started = True
        for staged_target, target, _ in staged:
            _remove(target)
            target.parent.mkdir(parents=True, exist_ok=True)
            staged_target.replace(target)

    except Exception as exc:
        if apply_started:
            for _, target, relative in reversed(targets):
                try:
                    _remove(target)
                    if original_targets[target] and backup_root is not None:
                        _copy(backup_root / relative, target)
                except Exception as restore_exc:
                    print(f"ROLLBACK WARNING for {target}: {restore_exc}", file=sys.stderr)
        print(f"Installation failed: {exc}", file=sys.stderr)
        if backup_root:
            print(f"Recovery backup retained at: {backup_root}", file=sys.stderr)
        return 1
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)

    print(f"Installed {len(selected)} skill(s) into {destination}")
    print(f"Shared rules installed into {shared_destination}")
    print(f"Supporting docs installed into {shared_destination / 'docs'}")
    if preserved:
        print("Existing user-owned AI_CONTEXT.md was preserved.")
    if backup_root:
        print(f"Previous targets backed up at: {backup_root}")
    print("The installed structure preserves each skill's ../../ shared-file links.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
