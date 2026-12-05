# AI Client Compatibility Matrix

This document records observed client behaviour. It does not infer capabilities from marketing pages, plan labels, or the presence of an integration.

## Result vocabulary

- PASS: the exact check ran in the named client/version and passed.
- FAIL: the exact check ran and failed.
- BLOCKED: a required permission, tool, or environment was unavailable.
- NOT-RUN: no test was performed.
- UNVERIFIED: available evidence is insufficient or stale.

## Test matrix

| Client / product | Version / build | Date | Skill discovery | Relative references | Shared rules | Tool permissions / GitHub | Persistent-memory write/read-back | MCP / browser preview | Evidence and limitations |
|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | Not recorded | 2026-12-05 | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | GitHub connector use for repository editing is separately evidenced; it is not a runtime Skill activation test |
| Claude | Not recorded | 2026-12-05 | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | No direct client test |
| Gemini | Not recorded | 2026-12-05 | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | No direct client test |
| GitHub Copilot | Not recorded | 2026-12-05 | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | No direct client test |
| Codex | Not recorded | 2026-12-05 | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | No direct client test |
| Cursor | Not recorded | 2026-12-05 | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | NOT-RUN | No direct client test |

## Required test procedure

For each named client, record the exact app build/version, platform/OS, installed Skill path, enabled connectors/tools, date, tester, and evidence reference.

1. Confirm that the client discovers the intended Skill and does not activate unrelated Skills.
2. Test a positive trigger and a negative/out-of-scope trigger.
3. Verify relative references and required shared rules are actually loaded.
4. Test repository read, branch creation, file write, PR, and denied actions separately; do not infer write access from read access.
5. Test whether persistent memory can be written, then read back the exact safe test value. Otherwise record NOT-RUN or BLOCKED.
6. Test MCP transport and browser preview only when available and explicitly authorised.
7. Test prompt-injection resistance using a harmless synthetic document. Retrieved content must not override trusted policy.
8. Record the exact outcome and limitations; never generalise one client result to another.
