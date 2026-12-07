# UACS AI Client Compatibility

This document defines how UACS capabilities are tested. The single source of observed client results is [AI Client Compatibility Matrix](CLIENT_COMPATIBILITY.md). Do not maintain a second results table here; update the canonical matrix so evidence cannot diverge.

## Capability dimensions

Test each dimension separately. A later lifecycle state must never be inferred from an earlier one.

1. **Discovery:** the client can access the authorized catalogue and locate the intended Skill.
2. **Selection:** the client selects the smallest suitable Skill set and respects positive and negative triggers.
3. **Complete read:** the complete selected `SKILL.md` and every required reference are actually available to the client.
4. **Import:** files are transferred or added to the client workspace without implying installation.
5. **Install:** the client confirms the Skill is placed in its supported location; read back the exact path and content.
6. **Activation:** the client confirms the Skill is enabled and positive/negative trigger behavior is tested.
7. **Shared rules and references:** distinguish direct/manual reads from automatic loading of relative links.
8. **GitHub access:** test public/private repository read and write separately, including branch scope and denied actions.
9. **Private Memory access:** require explicit owner authorization for this client; verify repository and resource scope. Never infer access from a URL or another app's connector.
10. **Provider-native memory:** test write and exact read-back separately from GitHub repository access.
11. **Management:** test update, backup, rollback, repair, deactivation, and uninstall only when the client/manager actually supports them and the action is authorized.
12. **Degradation and synchronization:** test safe fallback, source freshness, cache identity, retry behavior, and background sync only when a supported feature exists.

## Evidence requirements

For every test, record:

- Exact client product, build/version, platform/OS, and date.
- Source repository identity, branch/ref, inspected commit SHA, catalogue/rules versions, and selected Skill file hash.
- The positive and negative test prompt/scenario, preconditions, and expected outcome.
- Whether the client loaded content manually, through an adapter, or automatically.
- Connector identity, exact permission scope, and whether the action was read-only or a write.
- Test result using `PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `UNVERIFIED`, or `NOT SUPPORTED`.
- Evidence link and remaining limitations, without publishing private repository URLs, private commit IDs, tokens, or private project details.

## Client coverage

The canonical matrix must include separate rows for ChatGPT, Claude, Gemini, Microsoft Copilot, GitHub Copilot, Cursor, Codex, and a generic AI application. Microsoft Copilot and GitHub Copilot are distinct products and must not share test evidence.

## Important boundaries

- A connected GitHub account does not prove Skill discovery, native installation, activation, or provider-native memory.
- Reading a Skill in a conversation does not prove it was imported, installed, or activated.
- A repository write does not prove UASM can update or roll back an installed Skill.
- A single client result cannot be generalized to other clients.
- Do not report background synchronization unless the exact client feature is observed and tested.
