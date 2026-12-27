# Universal Template Compliance — Quick Start

Use this guide when adopting Universal Secure Web System Template 3.7.0.

## 1. Copy the starter files

Copy these files into your project while preserving their paths:

- docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md
- schemas/template-compliance.schema.json
- schemas/template-compliance-controls.json
- scripts/validate_template_compliance.py
- scripts/migrate_template_compliance.py
- architecture/template-compliance.example.yml
- schemas/project-verification-ledger.schema.json
- architecture/project-verification-ledger.example.json
- scripts/validate_project_verification_ledger.py
- scripts/update_project_verification_ledger.py

Install the repository's pinned development requirements if the validator dependencies are not already available:

~~~bash
python3 -m pip install --requirement requirements-dev.txt
~~~

## 2. Create your project manifest

Copy architecture/template-compliance.example.yml to architecture/template-compliance.yml.

Replace:
- project.id with a non-sensitive project identifier;
- project.source_revision with the exact Git commit being assessed;
- assessment.assessed_at and assessment.assessor_role with actual values;
- each control owner, checked_at, revalidate_by, status, reason and evidence with verified project information.

Do not mark controls PASS merely because a document exists. Evidence must support the exact claim and scope. Include a relative evidence path, SHA-256, concise claim and evidence_type. Use live_external_fact plus an HTTPS source_url when the claim depends on changing external facts.

The example intentionally uses NOT_RUN and justified NOT_APPLICABLE states. It is a starter, not a compliant assessment.

### Every-page security coverage

### API route and connector coverage

For every API, map the caller and method/path through the public URL, hosting route/proxy, optional thin connector and private handler. Record the actual DocumentRoot, target Web-SAPI/PHP-FPM, authentication/CSRF rules, limits and response contract. Tests must confirm that methods, query/body, headers/cookies, multipart uploads, response status/content type/schema and downloads are preserved; direct private-handler and connector-file access is denied. A page HTTP 200 or CLI syntax check does not prove API connectivity. Missing route mapping or target-Web-SAPI staging evidence is BLOCKED, not PASS.

Before marking a system compliant, inventory every page/screen, route/method, API/AJAX endpoint, form, upload/download, webhook/callback, worker/queue, scheduled job and internal entry point. Assign each a security profile, data classification, owner, server-side permissions, applicable request/response controls and test evidence. Public content remains public when intended; it still needs safe rendering, no private-data leakage, appropriate headers/cache/CORS and abuse limits. Do not apply MFA or CAPTCHA to every request indiscriminately: use MFA for privileged/high-impact identity/action requirements and CAPTCHA for suspicious human-facing abuse only. Maintain separate owner-approved policies for search bots, AI search, user-triggered fetch, autonomous agents and training crawlers; deny training crawlers unless explicitly opted in, verify bot identity beyond User-Agent, and keep robots.txt advisory rather than access control. If AI/agent features exist, assess prompt/goal hijack, tool authorization, memory/RAG poisoning, supply chain, output handling, sensitive-data leakage, approval gates and bounded use.

## 3. Freshness and independent review

Registry defaults: critical 30 days, high 90 days, medium 180 days. Live external facts have a 24-hour maximum. These are repository policy defaults, not universal legal standards. Revalidate earlier when a new advisory, incident, provider notice or breaking change appears.

High/critical PASS requires a distinct human reviewer, reviewer role, reviewed_at timestamp and APPROVE decision. The validator checks identifiers and metadata; it cannot prove real-world independence.

## 4. Validate

~~~bash
python3 scripts/validate_template_compliance.py --check-versions
python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.yml --json
python3 scripts/validate_template_compliance.py --root . --manifest architecture/template-compliance.yml --require-compliant
python3 -m unittest discover -s tests -v
~~~

A structurally valid manifest can still be incomplete. Only strict mode checks whether all applicable controls are currently in an accepted state.

## 5. Migrate an existing 1.0.0, 1.1.0 or 1.2.0 manifest

~~~bash
python3 scripts/migrate_template_compliance.py --input architecture/template-compliance.yml --output architecture/template-compliance.v1.6.yml
~~~

The migration never overwrites the source or an existing output. It preserves FAIL and justified NOT_APPLICABLE, but converts historical PASS and EXCEPTION_APPROVED to UNVERIFIED, adds absent 3.3.0 controls, the 3.4.0 `AUTH-ASSURANCE-BOT-DEFENSE` control, the 3.5.0 `PAGE-SURFACE-SECURITY-COVERAGE` and 3.6.0 `BOT-AUTOMATION-DEFENSE` controls as UNVERIFIED until assessed. Template 3.7.0 strengthens the existing `API-LIFECYCLE` control with a route/connector map and target-Web-SAPI evidence; migration does not invent route evidence or promote an old API result. AI/agent control `API-AI-SECURITY` is conditional critical and must be assessed whenever AI/agent features exist. It accepts schema 1.0.0, 1.1.0 and 1.2.0 source manifests. Historical evidence keeps its old checked_at as revalidate_by where available, so it must be refreshed.
The migration never overwrites the source or an existing output. It preserves FAIL and justified NOT_APPLICABLE, but converts historical PASS and EXCEPTION_APPROVED to UNVERIFIED, and adds any absent controls introduced in Templates 3.3.0 through 3.6.0 as UNVERIFIED until assessed. Template 3.7.0 adds adaptive-intake and prompt-assembly requirements but no new compliance control; projects using AI-assisted forms must run the application-level acceptance tests in §13.8. AI/agent control `API-AI-SECURITY` remains conditional critical and must be assessed whenever AI/agent features exist. The migration accepts schema 1.0.0, 1.1.0 and 1.2.0 source manifests. Historical evidence keeps its old checked_at as revalidate_by where available, so it must be refreshed.

Inspect the generated file, update actual evidence and dates, then validate it. Do not delete the original until the owner has reviewed and accepted the migrated manifest.

## 6. Project memory and verification ledger

When AI agents or repeated project checks are used, create a private ledger from `architecture/project-verification-ledger.example.json` and store it only in an owner-authorized project location. Append each verified result with source/dependency/toolchain/environment fingerprints and evidence; do not overwrite history or place secrets/customer records in the ledger.

Validate it with:

~~~bash
python3 scripts/validate_project_verification_ledger.py --root . --ledger architecture/project-verification-ledger.json --json
~~~

Append a check only after the owner authorizes the destination:

~~~bash
python3 scripts/update_project_verification_ledger.py --root . --ledger architecture/project-verification-ledger.json --entry-file architecture/check-entry.json --action CHECK_RECORDED --actor project-agent
~~~

A read-only connector or unsupported native memory capability cannot perform the write. Report BLOCKED and provide a safe update payload. No background sync is implied.

## 7. CI integration

Run the version check, compliance example validator, synthetic project-ledger validator and all unit tests in CI with read-only permissions. The example ledger is structurally valid but intentionally contains no verified checks. Do not use the illustrative example as a strict-compliance gate. Keep merge, release and production deployment approvals separate.

## 8. Important limits

- A SHA-256 hash proves file identity, not truth or adequacy.
- HTTPS URL syntax does not prove source authority.
- The validator does not fetch URLs or perform a live security audit.
- Machine-checked reviewer identifiers do not prove the person is genuinely independent.
- A green CI result is not runtime or production compliance certification.
- Reusing evidence never guarantees that a test will not need to run again; changed dependencies, runtime, provider facts, expiry or incidents invalidate affected checks.
- A project-ledger write does not update ChatGPT/another AI platform's native memory unless that provider exposes and confirms an authorized write.
