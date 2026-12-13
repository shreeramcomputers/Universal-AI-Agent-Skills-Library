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
6. Read the live public main-branch INDEX.md, then VERSION.json. Record repository version, component versions, and live main commit SHA.
7. Compare the live repository version and SHA with the last verified snapshot. If no snapshot exists, treat this as first initialization.
8. If the repository version increased, read applicable CHANGELOG.md entries and inspect changed files. Update installed repository-managed Skills/shared files using the client's supported installation/update method.
9. Preserve user-owned files and local modifications. Inspect conflicts and backups. Never silently overwrite local changes or force-replace them without owner approval.
10. Read back and verify installed versions. Save the new repository version and SHA only after successful verification.
11. If installation is unavailable, use latest live files and report READ / NOT INSTALLED. Never claim installation without evidence.
12. If the current version is lower than the saved version, verify a possible rollback; do not automatically downgrade.
13. If the version is unchanged but SHA changed, inspect commits and diffs.
14. Read GLOBAL_RULES.md, SKILL_RULES.md, complete CATALOG.json, and required instructions. Select the smallest task-matched Skill set and read each selected SKILL.md completely.
15. Distinguish DISCOVERED, READ, IMPORTED, INSTALLED, UPDATED, ACTIVE, VALIDATED and CLIENT_TESTED. Never claim a later state without evidence.
16. Detect capability limits before using tools, importing Skills, writing memory or claiming background synchronization.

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
