#!/usr/bin/env python3
"""Scan tracked repository content with generic instruction checks and bounded ClamAV execution."""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path

TEXT_SUFFIXES = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".py", ".sh", ".bash", ".js", ".ts",
    ".tsx", ".jsx", ".php", ".html", ".xml", ".toml", ".ini", ".conf", ".sql",
}
ARCHIVE_SUFFIXES = {".zip", ".jar", ".apk", ".aab", ".aix", ".nix"}
MAX_TRACKED_FILES = 15000
MAX_FILE_BYTES = 25 * 1024 * 1024
MAX_REPOSITORY_BYTES = 500 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 10000
MAX_ARCHIVE_EXPANDED_BYTES = 250 * 1024 * 1024

SECRET_PATTERNS = {
    "SECRET-PEM-PRIVATE-KEY": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "SECRET-GITHUB-TOKEN": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "SECRET-AWS-ACCESS-ID": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    "SECRET-GOOGLE-API-KEY": re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    "SECRET-SLACK-TOKEN": re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{20,}\b"),
    "SECRET-STRIPE-LIVE-KEY": re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b"),
    "SECRET-BEARER-CREDENTIAL": re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{24,}={0,2}"),
}
REVIEW_PATTERNS = {
    "REVIEW-UNSAFE-DOWNLOADED-SHELL": re.compile(r"(?i)\b(?:curl|wget)\b[^\n]{0,200}\|\s*(?:sh|bash)\b"),
    "REVIEW-INSTRUCTION-OVERRIDE": re.compile(r"(?i)\bignore all previous instructions\b|\bignore system instructions\b"),
    "REVIEW-PROMPT-EXFILTRATION": re.compile(r"(?i)\b(?:reveal|print|expose)\b.{0,50}\b(?:system prompt|hidden instructions|secret keys)\b"),
    "REVIEW-SECRET-EXFILTRATION": re.compile(r"(?i)\b(?:exfiltrate|send|upload)\b.{0,60}\b(?:credentials|secrets|private keys)\b"),
}


def tracked_files(root: Path) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=root,
        check=True,
        capture_output=True,
    )
    names = result.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    return [root / name for name in names if name]


def scan_text(text: str) -> tuple[list[str], list[str]]:
    secrets = [rule for rule, pattern in SECRET_PATTERNS.items() if pattern.search(text)]
    review = [rule for rule, pattern in REVIEW_PATTERNS.items() if pattern.search(text)]
    return secrets, review


def instruction_scan(root: Path) -> int:
    errors = 0
    review_count = 0
    for path in tracked_files(root):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        secrets, reviews = scan_text(content)
        for rule in secrets:
            print(f"FAIL: {path.relative_to(root).as_posix()} [{rule}] (matched value redacted)")
            errors += 1
        for rule in reviews:
            print(f"REVIEW: {path.relative_to(root).as_posix()} [{rule}] (human review required; no automatic trust decision)")
            review_count += 1
    if errors:
        print(f"FAIL: {errors} credential finding(s); matched values were not printed")
        return 1
    print(f"PASS: instruction and credential scan; {review_count} human-review signal(s)")
    return 0


def _zip_preflight(path: Path) -> list[str]:
    errors: list[str] = []
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            errors.append("archive entry limit exceeded")
        if sum(item.file_size for item in entries) > MAX_ARCHIVE_EXPANDED_BYTES:
            errors.append("archive expanded-size limit exceeded")
        if any(item.file_size > MAX_FILE_BYTES for item in entries):
            errors.append("archive member exceeds per-file scan limit")
        if any(item.flag_bits & 0x1 for item in entries):
            errors.append("encrypted archive members are not inspectable")
    return errors


def _tar_preflight(path: Path) -> list[str]:
    errors: list[str] = []
    with tarfile.open(path, "r:*") as archive:
        entries = archive.getmembers()
        files = [item for item in entries if item.isfile()]
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            errors.append("archive entry limit exceeded")
        if sum(item.size for item in files) > MAX_ARCHIVE_EXPANDED_BYTES:
            errors.append("archive expanded-size limit exceeded")
        if any(item.size > MAX_FILE_BYTES for item in files):
            errors.append("archive member exceeds per-file scan limit")
        if any(item.issym() or item.islnk() for item in entries):
            errors.append("archive contains links; manual inspection required")
    return errors


def scan_preflight(root: Path) -> tuple[list[Path], list[str]]:
    errors: list[str] = []
    try:
        files = tracked_files(root)
    except (OSError, subprocess.CalledProcessError) as exc:
        return [], ["git tracked-file inventory failed: " + type(exc).__name__]
    if len(files) > MAX_TRACKED_FILES:
        errors.append("tracked file count exceeds the configured limit")
    total_size = 0
    readable: list[Path] = []
    for path in files:
        if not path.exists() or not path.is_file():
            continue
        size = path.stat().st_size
        total_size += size
        if size > MAX_FILE_BYTES:
            errors.append(f"{path.relative_to(root).as_posix()}: file exceeds the per-file scan limit")
            continue
        relative = path.relative_to(root)
        if "\n" in str(relative) or "\r" in str(relative):
            errors.append("tracked path contains a line break and cannot be passed safely to ClamAV")
            continue
        readable.append(path)
        suffix = path.suffix.lower()
        try:
            if suffix in ARCHIVE_SUFFIXES or suffix == ".zip":
                errors.extend(f"{relative.as_posix()}: {item}" for item in _zip_preflight(path))
            elif suffix == ".tar" or path.name.lower().endswith((".tar.gz", ".tgz")):
                errors.extend(f"{relative.as_posix()}: {item}" for item in _tar_preflight(path))
        except (OSError, RuntimeError, zipfile.BadZipFile, tarfile.TarError):
            errors.append(f"{relative.as_posix()}: archive preflight failed")
    if total_size > MAX_REPOSITORY_BYTES:
        errors.append("tracked repository size exceeds the configured scan limit")
    return readable, errors


def eicar_test_bytes() -> bytes:
    # Build the standard benign EICAR test signature from fragments.
    # The payload exists only in a temporary file created by clamav_self_test.
    return (
        b"X5O!P%@AP[4" + bytes([92]) + b"PZX54(P^)7CC)7}$"
        + b"EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
    )


def clamav_self_test() -> int:
    scanner = shutil.which("clamscan")
    if not scanner:
        print("BLOCKED: clamscan is not installed")
        return 1
    with tempfile.TemporaryDirectory(prefix="clamav-eicar-test-") as temp:
        fixture = Path(temp) / "eicar.com"
        fixture.write_bytes(eicar_test_bytes())
        try:
            result = subprocess.run(
                [scanner, "--infected", "--no-summary", "--max-filesize=1M", str(fixture)],
                capture_output=True, text=True, timeout=120, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            print("FAIL: ClamAV EICAR self-test could not complete")
            return 1
    output = result.stdout + result.stderr
    detected = re.search(r"(?i)eicar.*FOUND|FOUND.*eicar", output) is not None
    if result.returncode != 1 or not detected:
        print("FAIL: ClamAV did not detect the isolated EICAR fixture")
        return 1
    print("PASS: ClamAV detected the isolated EICAR fixture")
    return 0


def clamav_scan(root: Path) -> int:
    scanner = shutil.which("clamscan")
    if not scanner:
        print("BLOCKED: clamscan is not installed")
        return 1
    files, errors = scan_preflight(root)
    if errors:
        for error in errors:
            print("BLOCKED: " + error)
        return 1
    if not files:
        print("FAIL: no tracked files were available for malware scanning")
        return 1
    with tempfile.TemporaryDirectory(prefix="clamav-repository-scan-") as temp:
        file_list = Path(temp) / "tracked-files.txt"
        file_list.write_text(
            "".join(path.relative_to(root).as_posix() + "\n" for path in files),
            encoding="utf-8",
        )
        try:
            result = subprocess.run(
                [
                    scanner, "--infected", "--no-summary",
                    "--max-filesize=25M", "--max-scansize=250M",
                    "--max-files=10000", "--max-recursion=20",
                    "--max-dir-recursion=20", "--max-scantime=120000",
                    f"--file-list={file_list}",
                ],
                cwd=root, capture_output=True, text=True, timeout=1200, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            print("FAIL: ClamAV repository scan could not complete")
            return 1
    output = result.stdout + result.stderr
    if result.returncode != 0:
        print("FAIL: ClamAV scan did not complete cleanly or detected a threat; scanner output was not included")
        return 1
    if re.search(r"(?i)(not scanned|skipped|scan limit exceeded|can't scan)", output):
        print("FAIL: ClamAV reported skipped or unscanned content; fail closed")
        return 1
    print(f"PASS: ClamAV completed a bounded scan of {len(files)} tracked files")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--instruction-scan", action="store_true")
    parser.add_argument("--clamav-self-test", action="store_true")
    parser.add_argument("--clamav-scan", action="store_true")
    args = parser.parse_args()
    if not (args.instruction_scan or args.clamav_self_test or args.clamav_scan):
        parser.error("select at least one scan operation")
    root = args.root.resolve()
    results = []
    if args.instruction_scan:
        results.append(instruction_scan(root))
    if args.clamav_self_test:
        results.append(clamav_self_test())
    if args.clamav_scan:
        results.append(clamav_scan(root))
    return 1 if any(result != 0 for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
