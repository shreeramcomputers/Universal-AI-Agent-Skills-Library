# Changelog

## Unreleased

- Upgraded `youtube-content-and-trust-safety` to v3.1.0 with a claim-level source ledger, high-risk public-service/financial/cybersecurity review, originality and creator-voice boundaries, title-thumbnail-retention integrity, rights clearance, comment privacy safeguards, and a pre-publication trust gate. Clarified its handoff boundary with `youtube-channel-operations` and updated catalogue, bilingual guide, and regression tests.

- Added the vendor-neutral `youtube-channel-operations` Skill and upgraded it to v1.1.0 with niche/viral-pattern research, creator voice profiling, hook and retention design, title-thumbnail experimentation, editor handoff blueprints, Shorts repurposing, smart comment analysis, weekly calendar coordination, and an 11-role specialist capability map. Added approval, copyright, privacy, anti-spam, and no-virality-guarantee safeguards; updated catalogue, bilingual guides, and regression tests.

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
