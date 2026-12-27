# Universal Template Compliance Engine

**Version:** 1.6.0  
**Prepared:** 22 December 2026  
**Purpose:** Validate a project's template manifest, control coverage, evidence integrity, evidence freshness and review metadata.  
**Status:** Reference validator; not a security certification or runtime audit.

## 1. Files

- schemas/template-compliance.schema.json — strict schema 1.2.0.
- schemas/template-compliance-controls.json — registry 1.6.0, stable control IDs, applicability/severity and freshness policy.
- architecture/template-compliance.example.yml — synthetic starter with all controls NOT_RUN or justified NOT_APPLICABLE.
- schemas/project-verification-ledger.schema.json — project-scoped append-only check/evidence/event ledger schema 1.0.0.
- architecture/project-verification-ledger.example.json — synthetic empty ledger, not a real verification claim.
- scripts/validate_project_verification_ledger.py — ledger schema, evidence freshness/hash and event-chain validator.
- scripts/update_project_verification_ledger.py — owner-authorized append-only local ledger writer.
- scripts/validate_template_compliance.py — YAML/schema/control/evidence/version/freshness validator.
- scripts/migrate_template_compliance.py — non-destructive schema 1.0.0/1.1.0/1.2.0 manifest migration to Template 3.7.0 and registry 1.6.0.
- scripts/migrate_template_compliance.py — non-destructive schema 1.0.0/1.1.0/1.2.0 manifest migration to Template 3.7.0 and registry 1.5.0.
- tests/test_project_verification_ledger.py — evidence hash, event-chain and append-only writer tests.
- tests/test_template_compliance.py — synthetic positive and negative tests.
- docs/TEMPLATE_COMPLIANCE_QUICK_START.md — adoption and migration guide.

## 2. Manifest contract

Template 3.3.0 added six controls for dependency-first discovery, backend separation, server-managed runtime discovery, project-memory continuity, incremental evidence reuse and related controls. Template 3.4.0 added conditional critical `AUTH-ASSURANCE-BOT-DEFENSE` for privileged MFA assurance, step-up/recovery and adaptive CAPTCHA. Template 3.5.0 added always-applicable critical `PAGE-SURFACE-SECURITY-COVERAGE`. Template 3.6.0 adds always-applicable high `BOT-AUTOMATION-DEFENSE`: every system surface remains inventoried and verified, and conventional search, AI search, fetch agents, autonomous agents, training crawlers and unknown automation receive explicit identity, scope, rate and access policies. `API-AI-SECURITY` is conditional critical. Template 3.7.0 strengthens the existing conditional-high `API-LIFECYCLE` control with a caller-to-private-handler route map, safe transport-only connector boundary, request/response preservation, direct-entry denial, legacy consumer compatibility and target-Web-SAPI staging evidence. No control IDs are added; the registry remains at 34 controls. `STALE` and `INVALIDATED` are recorded historical states and never satisfy a current PASS gate.
Template 3.3.0 added six controls for dependency-first discovery, backend separation, server-managed runtime discovery, project-memory continuity, incremental evidence reuse and related controls. Template 3.4.0 added conditional critical `AUTH-ASSURANCE-BOT-DEFENSE` for privileged MFA assurance, step-up/recovery and adaptive CAPTCHA. Template 3.5.0 added always-applicable critical `PAGE-SURFACE-SECURITY-COVERAGE`. Template 3.6.0 adds always-applicable high `BOT-AUTOMATION-DEFENSE`: every system surface remains inventoried and verified, and conventional search, AI search, fetch agents, autonomous agents, training crawlers and unknown automation receive explicit identity, scope, rate and access policies. Template 3.7.0 adds structured adaptive intake and deterministic prompt-assembly requirements, with acceptance tests in the template; it adds no new compliance control. `API-AI-SECURITY` remains conditional critical. The registry contains 34 controls. `STALE` and `INVALIDATED` are recorded historical states and never satisfy a current PASS gate.

Each adopting project maintains architecture/template-compliance.yml (or an explicitly documented equivalent). The manifest must use the exact schema, template and registry versions shipped together.

Required top-level fields:
- schema_version: 1.2.0
- template_version: 3.7.0
- registry_version: 1.6.0
- registry_version: 1.5.0
- project: project id and exact source revision
- assessment: timezone-aware assessed_at and assessor_role
- controls: every registry control exactly once

Every control records id, status, owner and evidence. `checked_at` and `revalidate_by` are mandatory for PASS/EXCEPTION_APPROVED; NOT_APPLICABLE requires a reason; BLOCKED, UNVERIFIED, STALE and INVALIDATED require a reason. Optional fields include expires_at, approved_by and human_review.

Allowed statuses:
- PASS: implemented and supported by current evidence whose file is present, readable, non-empty and hash-matched; freshness and review gates must also pass.
- FAIL: a verified control failure exists.
- NOT_RUN: assessment has not been performed.
- BLOCKED: check could not be completed.
- UNVERIFIED: available information is insufficient or requires revalidation.
- NOT_APPLICABLE: only a conditional control, with a specific reason.
- STALE: prior evidence reached its revalidation deadline; preserve the old record and append a new state.
- INVALIDATED: a relevant dependency, runtime, incident or external fact changed; preserve prior evidence and append a new state.
- EXCEPTION_APPROVED: only a non-critical control, with approver, reason, supporting evidence and future expiry. It cannot bypass evidence freshness.

A PASS without evidence is invalid. Missing controls never default to PASS. Historical PASS assertions are not automatically carried forward by migration.

## 3. Freshness policy

The registry defines these maximum evidence ages:
| Control severity | Maximum age |
|---|---:|
| Critical | 30 days |
| High | 90 days |
| Medium | 180 days |

These are repository engineering defaults, not universal legal, regulatory or industry standards. Projects may revalidate earlier; they may not extend the registry maximum without an approved registry change.

Evidence with evidence_type live_external_fact has a stricter maximum age of 24 hours, regardless of control severity. This applies to changing API/provider/runtime facts where the current external contract is material. A new advisory, incident, provider notice or breaking change invalidates affected evidence immediately.

For PASS and EXCEPTION_APPROVED:
- checked_at and revalidate_by must be timezone-aware.
- checked_at cannot be in the future.
- revalidate_by must be in the future; the exact expiry boundary is stale.
- revalidate_by cannot exceed the severity policy or the live external-fact limit.
- An exception's expires_at cannot exceed its evidence freshness deadline.

## 4. Independent review

A PASS on a high- or critical-severity control requires:
- reviewer identifier and reviewer role;
- timezone-aware reviewed_at at or after checked_at and not in the future;
- decision APPROVE;
- reviewer identifier different from the control owner.

The validator can compare supplied identifiers and check timestamps. It cannot prove that the reviewer is a real human, that the person has the claimed role, or that the review was genuinely independent. Those require organizational controls and audit.

## 5. Evidence integrity and URL boundaries

- Evidence paths are relative to the project root and must resolve inside it.
- Absolute paths, parent traversal, symlink components, missing, empty, unreadable and oversized files are rejected.
- A manifest cannot be used as its own evidence.
- Each evidence item records SHA-256, a short claim and evidence_type.
- URL/live_external_fact evidence requires a syntactically valid HTTPS source_url.
- The validator does not perform network requests. HTTPS syntax does not prove that a source is official or that its claim is true; a human reviewer must verify source authority and scope.
- Evidence must be safely redacted and free of secrets/customer data. The validator never prints evidence contents.
- A checksum proves file identity, not truth, sufficiency or authenticity.

## 6. Project verification ledger

The ledger is separate from the template compliance manifest. It retains individual check records and a SHA-256 linked append-only event history. Each record identifies project/source revision, relevant fingerprints, dependency scope, tool/environment identity, state, timestamps, evidence references and limitations. Do not store credentials, customer records or raw production rows.

Validate an adopting project's ledger:

~~~bash
python3 scripts/validate_project_verification_ledger.py --root . --ledger architecture/project-verification-ledger.json --json
~~~

After the owner authorizes the destination, append a new check entry rather than replacing history:

~~~bash
python3 scripts/update_project_verification_ledger.py --root . --ledger architecture/project-verification-ledger.json --entry-file architecture/check-entry.json --action CHECK_RECORDED --actor project-agent
~~~

The helper writes only the specified local file. It does not access an AI provider's hidden memory or create background synchronization. If the AI has no authorized writable memory destination, it must report BLOCKED and provide a sanitized update payload.

## 7. Strict versions and commands

Version mismatches are errors, not warnings. Schema, template, registry and manifest must target the same versions.

~~~bash
# Check the template/schema/registry/migration/example version matrix.
python3 scripts/validate_template_compliance.py --check-versions

# Validate the synthetic starter (valid structure, intentionally not compliant).
python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.example.yml --json

# Validate an adopting project's manifest.
python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.yml

# Use strict mode only for a real project manifest with current evidence.
python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.yml --require-compliant

# Run compliance regression tests.
python3 -m unittest discover -s tests -p 'test_template_compliance.py' -v
~~~

Normal mode validates shape, coverage, integrity, freshness and review metadata and reports status counts. It does not claim compliance merely because the manifest is valid. With --require-compliant, incomplete/blocked/unverified states return exit code 2; validation errors and FAIL return exit code 1.

## 8. Migration from schema 1.0.0, 1.1.0 or 1.2.0

Run the migration from the project root:

~~~bash
python3 scripts/migrate_template_compliance.py --input architecture/template-compliance.yml --output architecture/template-compliance.v1.5.yml
~~~

The migration:
- supports schema 1.0.0, 1.1.0 and 1.2.0;
- writes a separate output and refuses to overwrite either the input or an existing output;
- preserves the original file;
- updates schema/template/registry version markers to schema 1.2.0, template 3.7.0 and registry 1.5.0;
- preserves FAIL and justified NOT_APPLICABLE states;
- changes historical PASS and EXCEPTION_APPROVED to UNVERIFIED because the old manifest does not establish the new freshness and independent-review requirements;
- adds evidence_type=file to existing file evidence;
- adds any missing 3.3.0 controls, the 3.4.0 `AUTH-ASSURANCE-BOT-DEFENSE` control, the 3.5.0 `PAGE-SURFACE-SECURITY-COVERAGE` control and the 3.6.0 `BOT-AUTOMATION-DEFENSE` control as UNVERIFIED with explicit reasons;
- adds no new compliance control for Template 3.7.0; adaptive-intake requirements are verified through the applicable existing controls and the template's application-level tests;
- sets revalidate_by to the historical checked_at, deliberately making prior evidence immediately due for revalidation rather than inventing a new validity period;
- never creates human-review metadata or declares compliance.

Review the generated file, refresh evidence, set real revalidation deadlines and obtain required reviews before restoring any PASS state. The migration is a structural aid, not a compliance assessment.

## 9. Security boundaries and limitations

- The manifest is an assertion by the adopting project, not proof by itself.
- The validator does not independently test live security, accessibility, crawler behavior, backup restoration, data deletion, deployment or business logic.
- It is not a replacement for SAST, DAST, dependency scanning, penetration testing, accessibility testing, disaster-recovery drills or independent review.
- The validator performs no outbound network requests and must run in trusted CI with read-only repository permissions.
- Never store real secrets, private customer data, identity records or production database dumps in evidence.

## 10. Acceptance coverage

Automated tests cover valid synthetic manifests and project-ledger event integrity, evidence hashes, path traversal, secret-like field rejection and append-only stale transitions;  missing/duplicate/unknown controls; strict version mismatch; stale and exact-expiry boundaries; future, malformed and timezone-less timestamps; severity and 24-hour live-fact freshness caps; high/critical review requirements and owner/reviewer separation; evidence absence, emptiness, hash mismatch, self-reference, path traversal and symlinks; conditional N/A; exception expiry and freshness; YAML aliases/duplicate keys; migration preservation and no-overwrite behavior.

The validator does not certify real-world source authenticity or human independence.
