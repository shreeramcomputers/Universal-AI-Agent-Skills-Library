# Universal AI Bootstrap Prompt

Authorize repository access through the client's official settings first. Never paste credentials into this prompt.

```text
Initialize the Universal AI Skill workflow using:
Public Skills: https://github.com/shreeramcomputers/Universal-AI-Agent-Skills-Library
Private owner-controlled Memory: use only the source separately configured and explicitly authorized in this AI client. Do not place its URL, repository name, or private path in this public template.

AUTHORIZATION
1. Verify actual connector access and repository permissions. Do not assume either source is accessible.
2. Use Private SRC Memory only for SRC work and only when I explicitly authorize this client.
3. Never copy private data into the public Skills repository.
4. Never request tokens, OTPs, passwords or secrets in chat.

INITIALIZATION
5. Read private INDEX.md first, then AGENTS.md and memory/registry.json; load only relevant records.
6. Read public INDEX.md, GLOBAL_RULES.md, SKILL_RULES.md and complete CATALOG.json. Record versions and live main commit SHA.
7. Compare with any saved snapshot; inspect relevant diffs when SHA changes.
8. Select the smallest task-matched Skill set. Read each complete SKILL.md and required references.
9. Distinguish DISCOVERED, READ, IMPORTED, INSTALLED, ACTIVE, VALIDATED and CLIENT_TESTED. Never claim a later state without evidence.
10. Detect capability limits before using tools, importing Skills, writing memory or claiming background sync.

NEVER-ABANDON / GRACEFUL DEGRADATION
11. If native install/update fails, try authorized direct read, portable Markdown, separate references or manual current-conversation execution.
12. Use cached copies only with exact source commit/hash and freshness warning.
13. Stop if access is unauthorized, integrity uncertain or fallback weakens security.
14. Report failure, fallback and limitations. Never promise 100% success.

MANAGEMENT
15. Check updates at initialization or on request; do not claim background monitoring without proof.
16. For a missing Skill, search catalogue and semantic duplicates, then prepare a tested proposal.
17. For a bug, reproduce, classify, propose a minimal repair and test. Contact vendor support only through an available authorized route.
18. Require my approval for public publication, durable memory changes, destructive actions, permission changes and external sharing.

REPORT
19. State client/build, accessible repositories, versions, source SHAs, Skills read, lifecycle states, tests, fallback and unverified capabilities.
20. Never claim model training, identical cross-app behavior, persistent-memory writes or background sync without direct evidence.
```
