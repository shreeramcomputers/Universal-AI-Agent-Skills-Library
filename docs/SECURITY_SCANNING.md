# Repository Security Scanning

## Scope

The GitHub Actions security workflow runs on pull requests, pushes to main, a weekly schedule, and manual dispatch. It scans tracked repository content. It is not a live antivirus agent for a user's machine, AI client, hosting account, or StackCP server.

## Layers

1. Instruction and credential scan: high-confidence credential patterns fail the job with values redacted. Unsafe downloaded-shell and prompt-injection-like patterns are human-review signals, not automatic proof of malicious intent.
2. ClamAV signature refresh: the workflow installs ClamAV on the GitHub runner and refreshes official signatures using freshclam. A missing scanner or failed signature refresh blocks the job.
3. EICAR self-test: a temporary, isolated EICAR test file verifies that ClamAV detects a known benign test signature. The fixture is not committed or published.
4. Repository scan: ClamAV scans the tracked file list. Preflight bounds tracked file count, individual file size, total repository size, archive member count, and expanded archive size. Encrypted archive members and out-of-limit inputs are blocked for manual review.

## Fail-closed rules

- A missing scanner, signature-update failure, EICAR miss, scan error, infected result, timeout, or skipped/unscanned content is not a clean result and fails the job.
- Files above the configured scan limit are rejected during preflight. Do not rely on ClamAV's max-filesize option as proof that an oversized file was scanned: the official scanner documentation states that files above this setting are skipped and assumed clean.
- The workflow does not automatically delete or modify an alerted file. Preserve evidence and use the incident-response process.
- Findings must not print credential values. A false positive requires a narrow, documented, human-reviewed exception.
- A successful CI scan applies only to the exact commit and files scanned. It does not prove that a later deployment or runtime is clean.

## Reproduction

    python3 scripts/security/scan_repository.py --instruction-scan

ClamAV must be installed and have current signatures before the following checks:

    python3 scripts/security/scan_repository.py --clamav-self-test
    python3 scripts/security/scan_repository.py --clamav-scan

See the official ClamAV scanning guide: https://docs.clamav.net/manual/Usage/Scanning.html

The public Skills validator uses PyYAML 6.0.4, pinned in requirements-dev.txt. PyPI lists the release as MIT-licensed, but its 6.0.4 distribution files did not carry PyPI provenance metadata on the date checked. Recheck package integrity and provenance when updating the pin.
