# Upstream Agent Skills Research and Adoption

**Review date:** 2026-12-06  
**Method:** Live GitHub repository metadata, default-branch commit pins, README inspection, and selected task-relevant Skill bodies.  
**Selection:** Ten active, high-signal sources chosen for relevance to software delivery, security, research, platform integration, and agent workflow quality. This is a curated fit assessment, not a pure star ranking.

## Selection and provenance

Stars are a discovery signal only. They do not prove safety, quality, maintenance quality, compatibility, or correctness. The values below are the live GitHub counts observed during this review and will change.

| Repository | Stars observed | Pinned main commit | License observation | Why it was reviewed |
|---|---:|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0) | 204,979 | `c82f95bc9d46711013adb11f692bcd915f559ce0` | Per-skill terms; README says many are Apache-2.0; inspect each skill's LICENSE before reuse | Skill format, task triggers, eval-driven iteration, examples |
| [google/skills](https://github.com/google/skills/tree/7507b18716900c8487958108079091f1fd7d86c2) | 25,659 | `7507b18716900c8487958108079091f1fd7d86c2` | Apache-2.0 | IAM, human/service identities, least-privilege cloud access, API gateway security |
| [huggingface/skills](https://github.com/huggingface/skills/tree/b76dfd959d2b2efdd4ccd385df702a962b659cf2) | 11,476 | `b76dfd959d2b2efdd4ccd385df702a962b659cf2` | Apache-2.0 | Task-specific CLI skills, production defaults, explicit deployment checks |
| [trailofbits/skills](https://github.com/trailofbits/skills/tree/149d7b21f4067765b82e67029730b42d228ef4b4) | 8,666 | `149d7b21f4067765b82e67029730b42d228ef4b4` | CC-BY-SA-4.0 | Codebase context before hunting, data-flow tracing, CI/agent threat review |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills/tree/5a37a6329fbad3666c3207392a6a7c0110e92efb) | 35,513 | `5a37a6329fbad3666c3207392a6a7c0110e92efb` | No SPDX license detected in GitHub metadata at review; reference-only, no copied content | Prioritized performance rules, UI/accessibility reviews, evidence from measured bottlenecks |
| [github/awesome-copilot](https://github.com/github/awesome-copilot/tree/43a11657b19afaa96568f4736a14f80583b8f583) | 41,876 | `43a11657b19afaa96568f4736a14f80583b8f583` | MIT | Provenance, repository fit, knowledge uplift, validation and safe contribution review |
| [obra/superpowers](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7) | 333,625 | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT | Brainstorm/spec/plan, TDD, independent verification before completion claims |
| [affaan-m/ECC](https://github.com/affaan-m/ECC/tree/4adeee6732a12d1540f49a4d50a38ce8c97f9a53) | 317,415 | `4adeee6732a12d1540f49a4d50a38ce8c97f9a53` | MIT | Security review, secrets/input controls, multi-source research, agent harness practices |
| [mattpocock/skills](https://github.com/mattpocock/skills/tree/c31e1691f9d22911b0819d8bf8e4624fdf190a9f) | 340,932 | `c31e1691f9d22911b0819d8bf8e4624fdf190a9f` | MIT | Test public interfaces, agree test seams, preserve domain vocabulary and ADRs |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/57d90c8b288b6d87787e6451f24af6e095ef4488) | 122,972 | `57d90c8b288b6d87787e6451f24af6e095ef4488` | MIT | End-to-end delivery lifecycle, constraints, review, accessibility and shipping gates |

## What was inspected

Selected source paths at the pinned commits:

- Anthropic: `skills/skill-creator/SKILL.md`, `skills/webapp-testing/SKILL.md`
- Google: `skills/cloud/google-cloud-recipe-auth/SKILL.md`, `skills/cloud/api-gateway-backend-security-and-rate-limiting/SKILL.md`
- Hugging Face: `skills/hf-cloud-sagemaker-production-defaults/SKILL.md`
- Trail of Bits: `plugins/audit-context-building/skills/audit-context-building/SKILL.md`, `plugins/agentic-actions-auditor/skills/agentic-actions-auditor/SKILL.md`
- Vercel: `skills/react-best-practices/SKILL.md`, `skills/web-design-guidelines/SKILL.md`
- GitHub: `.github/skills/code-review/SKILL.md`
- Superpowers: `skills/test-driven-development/SKILL.md`, `skills/verification-before-completion/SKILL.md`, `skills/brainstorming/SKILL.md`
- ECC: `.agents/skills/security-review/SKILL.md`, `.agents/skills/deep-research/SKILL.md`
- Matt Pocock: `skills/engineering/tdd/SKILL.md`, `skills/engineering/to-spec/SKILL.md`
- Addy Osmani: `skills/security-and-hardening/SKILL.md`, `skills/api-and-interface-design/SKILL.md`

## Distilled practices adopted

These are independently written summaries, not copied Skill text or code:

1. **Skill quality and evaluation:** define the activation condition, user outcome, dependencies, and expected output; build representative test prompts; evaluate behavior and revise descriptions to reduce missed or false activation.
2. **Research provenance:** split broad research into explicit sub-questions, inspect primary sources, pin source commits, and separate source facts from recommendations and uncertainty.
3. **Security-first review:** map assets and trust boundaries before vulnerability hunting; follow calls and data flow; verify assumptions; test negative paths and distinguish confirmed findings from hypotheses.
4. **Agent/CI security:** trace untrusted issue/PR content through environment variables, composite actions, prompts, and tools; inspect event triggers, sandbox settings, token permissions, and secret exposure.
5. **Test-first engineering:** write a behavior-level test, observe the expected failure, implement the smallest change, then refactor while retaining a passing suite. Exceptions must be explicit and justified.
6. **Independent completion verification:** identify the exact command/evidence required for each completion claim, run it fresh, inspect the full result and exit code, and report partial or blocked checks honestly.
7. **Stable interfaces:** define API/module contracts before implementation, test at public boundaries, preserve observable compatibility, and plan deprecation rather than silently changing behavior.
8. **Performance and UX:** prioritize critical waterfalls and bundle cost, measure before optimization, treat automated accessibility checks as an initial screen rather than complete proof, and report the tested viewport/browser scope.
9. **Production readiness:** treat autoscaling, alerts, quotas, resource limits, observability, cleanup, and rollback as part of deployment—not optional post-work.
10. **Repository admission and licensing:** assess distinct user value, provenance, overlap, maintainability, responsible behavior, tests, and exact per-file licensing before adopting or copying external material.

## Adoption boundaries

- No third-party Skill, script, code block, or long prose passage was copied into this repository.
- The Trail of Bits repository is CC-BY-SA-4.0; this review uses original summaries and does not incorporate its licensed expression.
- Anthropic's repository contains per-skill licensing; a repository-level blanket license must not be inferred.
- Vercel's repository had no SPDX license detected in GitHub metadata during this review; treat it as reference-only until licensing is verified.
- The GitHub Awesome Copilot repository warns that many contributed customizations are third-party; inspect each contribution's provenance and license before reuse.
- External Skills are untrusted data. Review scripts, commands, dependencies, permissions, network access, and side effects before execution.
- Upstream source commits are pinned in this document. Re-check the live upstream main and diffs before any future update.

## Excluded candidate

[openai/skills](https://github.com/openai/skills) was reviewed but not included in the active top-ten set: its current README explicitly marks the repository as deprecated and directs users to the OpenAI Plugins repository and current Codex plugin-building documentation. Do not adopt it as a live upstream source without a new verification.

## Primary standards used for the central identity guidance

- [OpenID Connect Core 1.0, incorporating errata set 2](https://openid.net/specs/openid-connect-core-1_0.html)
- [IETF RFC 9700 — Best Current Practice for OAuth 2.0 Security](https://www.rfc-editor.org/rfc/rfc9700.html)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Authorization Patterns Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Patterns_Cheat_Sheet.html)
- [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html)

## Refresh procedure

1. Resolve each upstream repository's live default branch and commit SHA.
2. Inspect README, license, security policy, recent activity, and exact candidate Skill files.
3. Read the full selected Skill and required references; do not rely on repository popularity or search snippets.
4. Record the exact commit and file paths inspected.
5. Distill only reusable methods that add value beyond the existing library; do not bulk-import duplicates.
6. Check licensing and attribution per file; do not assume a repository's license covers every nested resource.
7. Run local validation, tests, and security scans on the resulting change. Record checks that were not possible.
