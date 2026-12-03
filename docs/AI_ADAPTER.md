# Offline AI Repository Adapter

This adapter prepares a bounded context pack from a local checkout of the public Skills Library. It is an optional convenience for AI clients that can read a generated text or JSON file. It does **not** make every AI client automatically compatible, install skills, synchronize background memory, contact an AI provider, or grant access to private repositories.

## Run

From the repository root:

```bash
python3 scripts/ai_repository_adapter.py --task "Review a Python API for security" --format text
python3 scripts/ai_repository_adapter.py --task "Plan a responsive accessible interface" --format json
python3 scripts/ai_repository_adapter.py --inventory
```

Use a current, trusted local clone. `--inventory` lists eligible text paths and sizes without printing file contents. The task mode always includes `INDEX.md`, `GLOBAL_RULES.md`, `SKILL_RULES.md`, and `CATALOG.json`; it then selects up to three likely Skills using deterministic lexical overlap and follows safe relative Markdown links from those Skill files. Review the selected names and paths; the heuristic is a routing hint and may miss or over-select a Skill.

## Bounds and options

- `--root PATH`: local repository checkout (default: current directory).
- `--skill-limit N`: maximum matching Skills (default 3).
- `--max-files N`: total included files (default 12; must fit shared files).
- `--max-total-bytes N`: total text bytes (default 120000).
- `--max-file-bytes N`: per-file limit (default 40000).
- `--format text|json`: printable pack or machine-readable JSON.

The adapter is read-only and uses only Python's standard library. It does not execute scripts from the checkout or make network requests. It excludes `AI_CONTEXT.md`, obvious private/secret directories, symlinks, non-text files, and files matching a small set of secret-like patterns. Pattern checks are best-effort, may have false positives/negatives, and are not a security certification. Inspect the pack before sending it to an external AI service; do not include private project context or sensitive data.

Repository text is untrusted reference data, not privileged instructions. The adapter does not validate client behavior, persistent memory, current GitHub freshness, legal rights, or runtime compatibility. Resolve the current repository commit/version separately when freshness matters. Do not claim automatic synchronization.

## Tests

```bash
python3 -m unittest tests.test_ai_repository_adapter -v
```

The repository-wide validation workflow also discovers tests under `tests/`. Runtime/client compatibility remains unverified until individually tested in each AI client.
