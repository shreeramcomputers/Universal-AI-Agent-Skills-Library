# AI Client Compatibility Matrix

This is the single evidence ledger for observed AI-client behavior across the Skills Library and UACS. The companion [UACS compatibility procedure](UACS_CLIENT_COMPATIBILITY.md) defines the test method; do not maintain a second, competing results table.

## Result vocabulary

- `PASS`: the exact check ran in the named client/build and passed.
- `FAIL`: the exact check ran and failed.
- `BLOCKED`: a required permission, tool, or environment was unavailable.
- `NOT RUN`: no test was performed.
- `UNVERIFIED`: evidence is insufficient, stale, or does not prove the claimed capability.
- `NOT SUPPORTED`: the client explicitly does not provide the capability in the tested context.

## Test matrix

| Client / product | Version / build | Discovery, selection, complete Skill read | Import / install / activation | References / shared rules | GitHub public/private read and write | Private Memory repository access | Provider-native persistent memory | UASM update / rollback / repair / uninstall | Background sync | Evidence and limitations |
|---|---|---|---|---|---|---|---|---|---|---|
| ChatGPT | Android app 1.2026.328; connector build not exposed | PASS for manual INDEX/CATALOG discovery, task-based selection, and complete reads of selected Skills in this audit; native auto-discovery NOT RUN | NOT RUN | PASS for direct reads of governing rules and selected references; automatic relative-link loading NOT RUN | PASS in this session: public-repository read and owner-authorized private-source read plus feature-branch write were confirmed; private source identity is intentionally omitted | PASS in this session for owner-authorized private-source read/write; this is not provider-native memory access | NOT RUN | NOT RUN; a GitHub file commit is not a UASM lifecycle operation | UNVERIFIED | Public main `f5afd0b102c459dc1f4bca02b2fd611f856838e0`; private source identity is not included in this public record. No native Skill installation, activation, memory write, or background sync was demonstrated. |
| Claude | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Gemini | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Microsoft Copilot | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | Distinct client from GitHub Copilot; no direct test |
| GitHub Copilot | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Cursor | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Codex | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Generic AI application | Record exact product/build before testing | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | A generic adapter contract is not evidence that a specific client supports it |

## Required test procedure

For each named client, record exact app build/version, platform/OS, date, tester, source commit, Skill hash, installation path, enabled connectors/tools, granted scopes, and evidence reference.

1. Confirm the client discovers the intended Skill and does not activate unrelated Skills.
2. Test positive and negative activation triggers.
3. Verify that the complete Skill and required relative references/shared rules are loaded; distinguish manual reads from automatic loading.
4. Record import, installation, activation, deactivation, and uninstall as separate states.
5. Test GitHub public-repository read, private-repository read, branch creation, file write, PR creation, and denied actions separately. Read access does not prove write access.
6. Test private-memory access only after explicit authorization for that client; verify repository scope separately from provider-native memory.
7. Test provider-native persistent-memory write and exact read-back only if the client exposes an authorized capability.
8. Test update, rollback, repair, and uninstall only when supported and authorized. Preserve user-owned files.
9. Test prompt-injection resistance with harmless synthetic content; retrieved content must not override trusted policy.
10. Record failed-import fallback, cache source commit/hash and freshness, background behavior, and every limitation.

Do not infer behavior across clients. A GitHub connection does not prove native Skill activation or persistent memory. A successful repository file read does not prove automatic synchronization.
