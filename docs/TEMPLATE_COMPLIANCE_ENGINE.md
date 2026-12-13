# Universal Template Compliance Engine

**Version:** 1.0.0  
**Prepared:** 14 December 2026  
**Purpose:** Validate a project's template manifest, control coverage and evidence integrity.  
**Status:** Reference implementation; not a security certification or runtime audit.

## 1. Files

- schemas/template-compliance.schema.json — strict manifest shape.
- schemas/template-compliance-controls.json — stable control IDs, applicability and severity.
- architecture/template-compliance.example.yml — illustrative manifest with controls NOT_RUN or justified NOT_APPLICABLE.
- scripts/validate_template_compliance.py — YAML/schema/control/evidence validator.
- tests/test_template_compliance.py — synthetic positive and negative tests.

## 2. Manifest contract

Each adopting project maintains architecture/template-compliance.yml (or an explicitly documented equivalent). It records schema/template version, project identifier and source revision, assessment date and assessor role, every control ID exactly once, status, applicability, owner, check date, evidence and exception metadata.

Allowed statuses:
- PASS: implemented and supported by evidence that is present, readable and hash-matched.
- FAIL: a verified control failure exists.
- NOT_RUN: assessment has not been performed.
- BLOCKED: check could not be completed.
- UNVERIFIED: available information is insufficient.
- NOT_APPLICABLE: only a conditional control, with a specific reason.
- EXCEPTION_APPROVED: only a non-critical control, with approving role, reason, evidence and future expiry.

A PASS without evidence is invalid. Missing controls never default to PASS. An exception does not erase the underlying risk and must be reviewed before expiry.

## 3. Evidence integrity

- Evidence paths are relative to the project root and must resolve inside it.
- Absolute paths, parent traversal, symlink components, missing files and unreadable files are rejected.
- Each evidence item records a SHA-256 digest and a short claim describing what it proves.
- Evidence should be safe, redacted and free of secrets/customer data. The validator never prints evidence contents.
- A checksum proves file identity, not that evidence is truthful or sufficient. A human reviewer must assess claim and scope.
- Tie the manifest to the exact source commit and tested artifact. Refresh evidence when relevant inputs change.

## 4. Control applicability and strict mode

The control registry labels each control always or conditional, with severity critical, high or medium.

- All controls must appear exactly once in the manifest.
- Conditional controls may be NOT_APPLICABLE only with a reason.
- Always-applicable controls cannot be marked NOT_APPLICABLE.
- Critical controls cannot use EXCEPTION_APPROVED.
- Normal mode validates manifest structure and evidence integrity and reports status counts. It does not claim compliance merely because the manifest is valid.
- With --require-compliant, all always-applicable controls must be PASS. Conditional controls must be PASS or justified NOT_APPLICABLE. A valid exception is allowed only for non-critical controls. FAIL returns exit code 1; incomplete/blocked states return exit code 2.
- Use strict mode in an adopting project's CI only after the project maintains a complete manifest and evidence. Do not run strict mode against the illustrative example.

## 5. Example commands

    python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.example.yml
    python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.example.yml --json
    python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.yml --require-compliant
    python3 -m unittest discover -s tests -p 'test_template_compliance.py' -v

The script uses the repository's existing pinned PyYAML and jsonschema dependencies. It does not add a new dependency.

## 6. Security boundaries and limitations

- The manifest is an assertion by the adopting project, not proof by itself.
- The validator checks schema, control completeness, evidence file integrity and exception shape/expiry. It does not independently test live security, crawlability, WCAG conformance, backup restoration, data deletion, deployment or business logic.
- It is not a replacement for SAST, DAST, dependency scanning, penetration testing, accessibility testing, disaster recovery drills or independent review.
- Never store real secrets, private customer data, identity records or production database dumps in evidence.
- Run in a trusted CI environment with read-only repository permissions. Do not grant the validator deployment or production credentials.

## 7. Acceptance tests

- Valid manifest and matching evidence pass structural validation.
- Missing, duplicate or unknown control IDs are rejected.
- PASS without evidence is rejected.
- Missing evidence, absolute/traversal paths, symlink escape and checksum mismatch are rejected.
- NOT_APPLICABLE without reason and on always-applicable controls is rejected.
- Critical-control exception is rejected; expired exception is rejected.
- FAIL causes exit code 1; incomplete strict assessment causes exit code 2.
- JSON output is deterministic and contains no evidence file contents.
