# Changelog

## 4.9.0 — 2027-01-02

- Added the public read-only Universal Skills MCP connector with seven tools, including focused Universal Template section search and retrieval; preserved stdio and optional authenticated HTTP transports.
- Added reproducible pinned Node dependencies, connector documentation and regression coverage. Corrected the catalogue routing description to the existing 48-Skill inventory; no private-memory integration, remote deployment or production change is included.

## 4.8.0 — 2027-01-01

- Upgraded the Universal Secure Web System & Website Engineering Template to 3.9.0 with a complete account lifecycle and data-erasure standard: account-specific impact preview, password plus verified-email OTP and existing required MFA, immediate session/token revocation, seven-day recovery, atomic recovery-versus-purge protection, idempotent downstream deletion, backup-expiry transparency and lawful-retention exceptions.
- Added conditional critical compliance control `USER-ACCOUNT-LIFECYCLE-ERASURE`; compliance registry is now 1.6.0 with 35 controls. Kept schema structure at 1.2.0 while aligning template/registry version constants, migration, validator, example and regression tests.
- Updated Authentication and Session Security to 4.1.0 and GLOBAL_RULES to 5.3.0. Documentation and reusable policy only; no application database, production account or live service was modified or deployed.

## 4.7.1 — 2026-12-30

- Clarified the manual-entry-only policy: password fields are explicitly excluded so users can use password managers and browser credential managers for password generation, saving, autofill, copy and paste. Manual-entry restrictions continue to apply only to the separately classified non-password fields.
- Updated template, global rules, authentication, frontend and security-audit guidance and regression expectations to preserve password-manager functionality.

## 4.7.0 — 2026-12-27

- Added field-scoped manual-entry-only sensitive-input controls to Universal Template 3.8.0, GLOBAL_RULES 5.2.0, Authentication and Session Security 4.0.0, Security Audit 4.0.0, and Frontend UI Engineering 3.4.0. Covers clipboard shortcuts/events, drag/drop, supported autofill suppression, secret-safe handling, CAPTCHA token distinction, accessible alternatives and explicit browser/OS bypass limitations; no new compliance control ID was added.
- Aligned template compliance schema, registry, migration, validator, example, engine guide and regression tests to Template 3.8.0 after the prior PR's version-alignment check failed.

- Upgraded the Universal Secure Web System & Website Engineering Template to 3.8.0 with a mandatory zero-regression and backward-compatibility contract for existing-system upgrades, refactors, shared components, dependencies, APIs and database changes. Requires baseline behavior/dependency inventory, additive compatible changes by default, explicit approval for breaking changes/removals, before/after regression evidence, exact-artifact verification, and a stop/revert/fix gate for known regressions.
- Strengthened existing regression/release verification requirements; no new independent compliance control ID is introduced. Existing control registry/schema remain unchanged. This is a public engineering-standard update only; no application deployment or production changes are implied.

## Unreleased


## 4.6.0 — 2026-12-26

- Upgraded the Universal Secure Web System & Website Engineering Template to 3.7.0 with schema-driven adaptive intake and deterministic prompt assembly, including conditional fields, stale-answer clearing, bounded untrusted file intake, preview/edit/copy separation and explicit provider execution.
- Added acceptance coverage for adaptive forms and prompt integrity; retained the existing compliance control registry at 34 controls because this release adds no independent compliance control.
- Updated template compliance schema/registry target version, migration, validator, example and regression tests to 3.7.0; schema remains 1.2.0 and control registry remains 1.5.0.
- Updated Frontend UI Engineering to 3.3.0, Image and Document Photo Preparation to 1.1.0, and Secure REST API Engineering to 3.5.0 for adaptive intake, authority-backed presets/real byte-size verification, and temporary job ownership.
- Repository and documentation guidance only; no application deployment or production configuration is implied.

## 4.4.0 — 2026-12-22

- Extended Universal Template to 3.6.0 with separate AI crawler, autonomous-agent and training-crawler controls; model-training crawlers are denied unless explicitly owner-approved, while search/fetch/agent permissions remain separate.
- Added advanced LLM/agent threat containment for prompt and goal hijack, sensitive-data disclosure, excessive agency/tool misuse, identity/privilege abuse, memory/RAG poisoning, supply-chain risks, unsafe output handling, bounded consumption and cascading failures.
- Added always-applicable `BOT-AUTOMATION-DEFENSE` and raised conditional `API-AI-SECURITY` to critical; compliance registry 1.5.0 now has 34 controls. Schema stays 1.2.0; migration, validator, examples and regression tests updated.
- Updated Security Audit Skill to 3.9.0 and SKILL_RULES to 5.10.0. These are policy/template changes only; no live WAF, domain or production application was configured or deployed.

## 4.3.0 — 2026-12-22

- Extended Universal Template to 3.5.0: system-wide and every-page/route/entry-point security is mandatory across public and private pages, mobile/desktop surfaces, APIs, forms, files, webhooks, callbacks, workers and scheduled jobs.
- Added a per-surface security inventory/matrix and release gate. Public content remains public when intended but must still have safe rendering, data boundaries, headers/cache/CORS policy and abuse controls; MFA/CAPTCHA stay risk-appropriate rather than blanket challenges.
- Added the always-applicable critical `PAGE-SURFACE-SECURITY-COVERAGE` control. Compliance Registry is 1.4.0 with 33 controls; schema remains 1.2.0. Updated validator, migration and regression tests.
- Upgraded GLOBAL_RULES to 5.1.0, SKILL_RULES to 5.9.0 and Security Audit Skill to 3.8.0. Repository version 4.3.0; AI Repository Context 1.19.0.

## 4.2.0 — 2026-12-20

- Upgraded the Universal Secure Web System & Website Engineering Template to 3.4.0 with mandatory risk-tiered MFA assurance for privileged/high-impact access, action-bound step-up, safer factor recovery and adaptive CAPTCHA/bot defence for suspicious human-facing flows.
- Added the critical conditional `AUTH-ASSURANCE-BOT-DEFENSE` compliance control; upgraded registry to 1.3.0 and retained schema 1.2.0. Extended migration, version-alignment validation and tests so existing schema 1.2.0 manifests can be upgraded without overwriting source files.
- Updated authentication, security-audit and central-identity Skills plus shared authentication rules. CAPTCHA remains adaptive, accessible and server-verified; machine APIs/webhooks use client credentials/signatures and quotas, not browser CAPTCHA.

## 4.1.2 — 2026-12-17

- Upgraded the Universal Secure Web System & Website Engineering Template to 3.3.0 with dependency-first discovery, existing-route connectivity verification, backend-outside-document-root migration gates, server-managed runtime discovery, project-scoped persistent memory, append-only evidence continuity, fingerprint-based reuse and selective revalidation.
- Added six machine-enforced controls, compliance schema/registry 1.2.0, explicit STALE/INVALIDATED states, a project verification ledger schema and example, an append-only local update helper, validation tooling and regression tests.
- Updated the existing `incremental-verification-and-evidence-ledger` Skill to 1.1.0; no new Skill was added. Catalogue remains 4.5.3 with 48 Skills. Shared SKILL_RULES is now 5.7.0 and AI Repository Context is 1.17.0.
- Clarified that AI-native memory changes require a confirmed authorized write; otherwise an owner-approved private project store is used or the update is reported BLOCKED. No hidden platform-memory write or background sync is implied.

## 4.1.1 — 2026-12-14

- Removed SRC-specific package identity examples from the public Android extension template and Skill. Replaced them with a fictional documentation-only prefix and explicit owner-scoped prefix setup/retrieval rules; each owner stores and reuses only their own prefix. No catalogue entries or Java 11 baseline changed.

## 4.1.0 — 2026-12-14

- Introduced VERSION.json as the canonical repository-level SemVer manifest, separate from component versions.
- Added mandatory AI repository version/SHA freshness checks, safe update/install guidance, rollback protection, and installation read-back verification.
- Added automated CI enforcement and regression tests requiring every post-baseline repository change to increment the repository version.
- Added a vendor-neutral Android extension engineering template requiring Java 11 source compatibility and immutable owner-defined package prefixes with class-derived lowercase package suffixes.
- Routed Android extension tasks through the new template and aligned the Android extension Skill with the Java 11 and package identity rules.

- Upgraded the Universal Secure Web System & Website Engineering Template from 3.1.0 to 3.2.0. Corrected the Section 2.5 manifest example and added machine-enforced freshness and review requirements in Section 17. Upgraded the compliance schema and registry to 1.1.0; added strict version checks, timezone/future-date validation, severity-based freshness (critical 30 days, high 90 days, medium 180 days), a 24-hour live-external-fact cap, high/critical independent-review metadata, empty/self-reference evidence rejection, and URL syntax checks without network access.
- Added a non-destructive 1.0.0-to-1.1.0 manifest migration. Historical PASS and exception states become UNVERIFIED until current evidence and review are supplied; the original file is never overwritten. Added a Quick Start guide, expanded synthetic regression tests, and added CI version-alignment validation. No control IDs or Skill catalogue entries changed.


- Upgraded the Universal Secure Web System & Website Engineering Template from 3.0.0 to 3.1.0. Reworked Section 17 into a risk-based live verification protocol with freshness/revalidation windows, stable-version selection, project-specific server profiles, privacy boundaries, evidence ledger and safe handling of unverified facts. Updated the compliance example/registry and test fixture to target template 3.1.0; no compliance control IDs or schema structure changed.

- Upgraded the Universal Secure Web System & Website Engineering Template from 2.0.0 to 3.0.0. Added AI Search/AEO/GEO requirements and 15 additional engineering domains covering disaster recovery, Secure SDLC, data governance, WCAG 2.2 AA, browser/device compatibility, localization, observability, staged deployment/rollback, database recovery, API lifecycle, feature flags, cost governance, technical documentation, operations ownership and user data rights.
- Added the Universal AI Search & Answer Engine Optimization Standard with current provider-specific crawler governance, Google/Bing/ChatGPT Search guidance, people-first content, entity/structured-data integrity, local/multilingual discovery, citation measurement and explicit no-guarantee safeguards.
- Added the Universal Template Compliance Engine: JSON Schema, stable control registry, example YAML manifest, evidence SHA-256/path validation, strict compliance gate, synthetic tests and CI validation. It validates manifests/evidence; it does not claim live security or runtime certification.
- Upgraded the existing website-seo-and-local-search Skill to 3.2.0; no duplicate SEO Skill was added. Updated INDEX context to 1.14.0, SKILL_RULES to 5.6.0 and CATALOG to 4.5.3; Skill count remains 48.

- Added the vendor-neutral `docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md` as the mandatory first-read engineering baseline for new and existing websites/browser-based systems. Updated `INDEX.md` routing so existing systems are assessed and brought to verified baseline conformance before unrelated feature work; new systems adopt the baseline before implementation. No Skill catalogue entry or dependency was added.

- Extended the existing central identity architecture and guide with a reusable uniform-permission-profile option and a carefully bounded custom one-time handoff fallback, including atomic redemption, audience/purpose binding, independent relying-party sessions, and negative/concurrency tests. Upgraded `central-identity-and-access-management` to v1.1.0; upgraded `php-shared-hosting-engineering` to v3.4.0 with shared-helper versus workflow-processor boundaries, `code-review-and-quality` to v3.1.0 with extraction review checks, and `test-driven-development` to v3.2.0 with cross-application permission/session regression cases. No new Skill was added; the catalogue remains at 48 entries.

- Upgraded `php-shared-hosting-engineering` to v3.3.0 with a constrained single-renderer/modular-backend migration workflow, HTML/API/file response classification, feature-parity gates, safe compatibility routing, archive fingerprint reconciliation, archive path safety, and strict workstream/path-boundary isolation. Added adoption regression coverage; no catalogue route or new Skill was required.

- Upgraded `authentication-and-session-security` to v3.8.0 with privileged relying-party factor ownership and explicit application Email OTP rules. A privileged app may require its own Email OTP even when central MFA is OFF or used TOTP; central Email OTP is reusable only with purpose/audience, subject, method, session/browser, freshness and one-time proof binding. Updated the central identity architecture guide and regression checks for role-before-OTP ordering, proof reuse, duplicate-send prevention and profile re-verification separation.

- Upgraded the existing `youtube-channel-operations` Skill to v1.3.0 and `youtube-content-and-trust-safety` to v3.3.0. The owner explicitly selected a strict **no-YouTube-API** approach: no Data API, Analytics API, Reporting API, API keys or OAuth integration. Work is based on public research, owner-supplied redacted Studio exports, and manual YouTube Studio workflows.
- Added `docs/YOUTUBE_NO_API_OPERATING_MODEL.md` with the prohibited API boundary, allowed non-API work modes, public research evidence, manual channel audit/analytics/publishing, Studio-only procedures, privacy limits and UACS/UASM client evidence.
- Added reusable YouTube operations templates for channel audits, strategy, metadata, thumbnails, manual publishing, Studio analytics exports, comments, Shorts, live streams and non-API UI assistance. Updated the two existing YouTube catalogue descriptions; Catalogue **4.5.1** remains at 48 Skills with no duplicate Skill.
- Added regression tests for the no-API boundary, lifecycle states, policy safeguards, reference integrity, template coverage and credential-pattern checks. No live channel access, upload, public reply, moderation action, merge or deployment was performed. Client-specific private Studio access remains NOT TESTED.

- Added a vendor-neutral Central Identity and Access Management Skill and architecture guide for one identity provider across multiple applications, with separate relying-party clients, app-level authorization, approval/grant workflows, explicit platform-wide administration, and human-versus-machine identity boundaries.
- Researched ten active upstream Agent Skills repositories at pinned commits. Adopted only distilled, independently authored practices for skill evaluation, TDD, verification, security, research provenance, API design, UI performance, and release workflows; no third-party Skill text or code was copied.
- Updated catalogue and routing to 47 Skills, refreshed the shared Skill boilerplate manifest, and clarified that private project context may only be used when explicitly authorized and never copied into the public library.

- Aligned the README and roadmap with the verified `main` state: Catalogue 4.2.4, 46 Skills, and AI Repository Context 1.7.0. Clarified that context, catalogue, and release-tag versions are separate.
- Kept AI-client compatibility results as NOT-RUN unless exact client/version runtime evidence is recorded; GitHub connector access is not a Skill activation test.

- Upgraded image/document-photo preparation with explicit user-defined workflow-alias handling, conservative operation mapping, identity-preservation boundaries, and authority-specific passport/document-photo checks.
- Expanded memory governance with file-, section-, and code-level cross-repository classification, privacy/licensing and destination review, history-exposure checks, PR/read-back gates, and approval-controlled private cleanup.

- Added provider instruction preflight and filtered discovery, progressive memory retrieval, independent security finding verification, isolated worktree and bidirectional Git-sync safeguards, a deferred-shortcut ledger, layered multi-tenant API isolation, tenant-scoped audit retention, and an evidence-backed Skill quality scorecard.
- Corrected the INDEX catalogue version to 4.2.2 and aligned it with CATALOG.json; no Skill count or routing identifiers changed.

- Strengthened existing Skills with generic identity-type separation, evidence-based file-usage and quarantine states, per-request UTC grant-expiry enforcement, and explicit MariaDB trigger/DDL privilege and implicit-commit limits.

- Hardened the public installer with content-identical skips, verified backups, and explicit non-interactive replacement confirmation.
- Replaced the hand-written frontmatter parser and SRC-specific privacy patterns with pinned safe YAML parsing, interaction-contract checks, exact catalogue/routing validation, and generic redacted credential detection.
- Added instruction/credential scanning, bounded ClamAV scanning with an isolated EICAR self-test, incident response, security-scanning, and client-compatibility documentation.
- Added authentication event evidence rules that separate request receipt, credential/MFA outcome, session lifecycle, and authorization decisions.

- Added the focused Incremental Verification and Evidence Ledger Skill; strengthened MariaDB SQL-dump and required seed/reference-row checks; added Android extension artifact, endpoint, checksum, and documentation cross-consistency checks.

- Added identity-preserving image restoration and document-photo preparation guidance with privacy, authenticity, and authority-specific requirement checks.
- Expanded `financial-data-governance` with liability-role separation, borrowed-fund utilisation registers, lender-purpose and third-party payoff checks, consolidation cost-versus-cash-flow analysis, payment reconciliation, provenance, and financial regression checks.
- Consolidated engineering, installer-safety, CRM-integrity, and workflow-governance improvements across existing Skills, including archive forensics, responsive/browser verification, PHP public/private architecture, legacy API compatibility, authentication handoff, rate limiting, log attribution, and ledger controls. Kept regression tests and consolidated overlapping Skill version increments.
- Added a shared, vendor-neutral application delivery lifecycle for discovery, specification, design, synthetic-data prototyping, read-before-write changes, build/preview testing, real-data promotion gates, and versioned release verification.
- Updated the installer and release archive to include the shared lifecycle guide, with tests for installed guide availability and conflict preservation.
- Extended authentication, secure API, MariaDB, security-audit, shared-hosting, observability, and SEO Skills with resource-grant lifecycle, archive-boundary verification, authentication evidence correlation, database-backed rate limiting, web access-log/IP attribution, crawler validation, and packaged-artifact checks.
- Updated the Personal Assistant Context Steward with an explicit, privacy-safe end-of-task context gap check.
- Consolidated the overlapping `scoped-memory-governance` guidance into `memory-governance-and-source-control`; use `personal-assistant-context-steward` for user-owned context export and review.

- Upgraded `authentication-and-session-security` to v3.7.0 with explicit central-versus-relying-party factor ownership, prohibition of duplicate local TOTP enrollment when TOTP is owned by the identity provider, and a fail-closed sequence that validates identity and application access before issuing an application-specific OTP. Added regression-oriented checks for grant changes, direct entry paths and revalidation before session creation.

## 4.0.0 — 2026-11-25

- Made a strict no-assumption, evidence-first, one-question-per-turn clarification protocol mandatory across all 45 Skills.
- Required AI agents to finish necessary clarification before starting the main task, without delaying independent work for optional details.
- Added an explicit truth-over-agreement rule: verify factual claims and respectfully correct unsafe, false, or unsupported statements.
- Standardized a single user-owned context template: `AI_CONTEXT.md`; removed the duplicate configuration concept.
- Updated installer, validator, documentation, and release packaging to use the canonical context filename.
- Added validation that every Skill contains the mandatory interaction contract.
- Kept private user context out of the public repository.

## 3.1.0

- Added bilingual guides, AI repository connection guidance, and Personal Assistant Context Steward workflow.

## 3.0.0

- Expanded and consolidated the skill library, shared governance, installer, validator, and CI checks.
