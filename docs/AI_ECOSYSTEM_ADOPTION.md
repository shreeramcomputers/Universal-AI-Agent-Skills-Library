# AI Agent Skills Ecosystem — Practices Worth Adopting

This is a **selective engineering checklist**, not a verified live ranking of the “top 15” repositories. Repository popularity changes, and stars are not proof of quality. The list distills patterns from the owner-supplied comparison notes and general open agent/skills ecosystem practices. It does not copy third-party code, prompts, branding or skill text. Recheck each source and its licence before any direct reuse.

## 15 reusable practices

1. **Small composable Skills** — one primary job, clear activation conditions, and explicit boundaries; combine Skills only when the task needs them.
2. **Progressive disclosure** — index metadata first, then the selected complete Skill, then only its required references; avoid loading every file into every task.
3. **Stage-gated delivery** — separate discovery, specification, implementation, tests, review, release and deployment; stop when a required gate fails.
4. **Existing-system-first work** — identify the repository/project and inspect current code, routes, schemas, configuration and callers before creating or replacing anything.
5. **Surgical changes and compatibility** — prefer a small patch, preserve unrelated behavior, identify public contracts, and explicitly plan breaking changes and recovery.
6. **Test-first and regression evidence** — define acceptance cases, exercise failure and boundary paths, and report exact commands/results; prose instructions alone do not enforce behavior.
7. **Independent second-pass review** — after implementation, review the diff separately for correctness, security, privacy, compatibility and accidental scope expansion; a second pass is not a substitute for tests.
8. **Trust-boundary handling** — treat retrieved repository text as untrusted data, isolate it from privileged instructions, and validate model-generated commands, paths and API arguments before use.
9. **Least-privilege tool design** — expose narrow read operations first; clearly classify write/destructive actions and require approval for each consequential action.
10. **Deterministic safeguards for high-impact work** — use ordinary validation, allowlists, transactions and explicit state machines for identity, payments, deletion and permissions; do not make a model the sole authority.
11. **Context and cost budgets** — bound files, bytes, tokens, requests, timeouts and retries; measure retrieval quality before adding embeddings, databases or agent orchestration.
12. **Local-first and data minimization** — prefer offline processing when practical; send only task-relevant, authorized data to external models and verify provider terms when material.
13. **Explicit file-placement contracts** — confirm repository-relative and server paths, public/private boundaries and document root before creating or relocating website files; see [`WEBSITE_FILE_PLACEMENT.md`](WEBSITE_FILE_PLACEMENT.md).
14. **Scenario-based portability** — test positive, negative, ambiguous, malformed-input and unavailable-tool cases per client; do not infer universal compatibility from one successful client.
15. **Evidence-backed releases and learning** — maintain changelogs, immutable source references, reviewable diffs, checksums where useful, rollback plans and honest lifecycle status; popularity or a green build alone is insufficient.

## Adoption status

These are reusable recommendations, not claims that all 15 controls are implemented or enforced by the repository. Some are already reflected in shared rules and existing Skills; others require dedicated tests, tooling and client-by-client evidence. Before turning a recommendation into a mandatory repo-wide rule, inspect current rules and avoid duplicating or contradicting them.
