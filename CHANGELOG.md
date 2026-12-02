# Changelog

## Unreleased

- Expanded `financial-data-governance` to version 3.1.0 with liability-role separation, borrowed-fund utilisation registers, lender-purpose/third-party payoff checks, consolidation cost-versus-cash-flow analysis, payment reconciliation, and financial regression checks.
- Bumped the Skills catalogue to 4.1.0; the Skill inventory remains at 45 with no new Skill ID.

- Added a shared, vendor-neutral application delivery lifecycle for project discovery, specification, design, synthetic-data prototyping, read-before-write changes, build/preview testing, real-data promotion gates, and versioned release verification.
- Upgraded ten existing Skills to reference the lifecycle and add task-specific discovery, UI, database, API/MCP, security, browser QA, and release gates; no new Skill IDs were added.
- Updated the installer and release archive to include the shared lifecycle guide, with tests for installed guide availability and conflict preservation.
- Corrected the v4.0.0 roadmap and catalogue so the published documentation consistently describes all 45 skills and the canonical `AI_CONTEXT.md` template.
- Updated the Personal Assistant Context Steward with an explicit, privacy-safe end-of-task context gap check.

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
