# Roadmap

This roadmap describes potential priorities, not promises or scheduled delivery.

## Current library state on `main` — Catalogue 4.2.4

- 46 focused, portable Agent Skills, as listed in `CATALOG.json`.
- AI Repository Context Version 1.7.0; this tracks AI onboarding/routing instructions and is separate from the catalogue/release version.
- Mandatory evidence-first, no-assumption, one-question-per-turn interaction contract across the current Skill collection.
- One canonical blank context template: `AI_CONTEXT.md`; completed user context stays private.
- Shared global/domain rules, installer, validator, unit tests, and GitHub Actions CI.
- Bilingual user guides, contribution/security/licensing documents, and release-packaging workflow.

**Historical release note:** The 4.0.0 changes were merged into `main` on 25 November 2026. This roadmap does not certify a Git tag or GitHub Release. Verify the live tags/releases and release workflow before making a publication claim. The current catalogue version (4.2.4) is not automatically a release tag.

## Next priorities

1. Run controlled activation and behavior tests in named Agent Skills-compatible clients; record exact client, version, date, test cases, and results.
2. Add a small deterministic evaluation suite for activation, clarification, refusal boundaries, evidence quality, privacy, and completion claims.
3. Add structured examples and fixtures only for high-value skills where they improve repeatability.
4. Add focused reference files only where the main `SKILL.md` would otherwise become difficult to maintain.
5. Improve translations only when maintainers can review technical accuracy.
6. Strengthen release provenance and reproducibility checks, then record artifact hashes and validation evidence for each published release.

## Quality principles

- Prefer correctness, usefulness, safety, and maintainability over skill count.
- Add a new skill only for a distinct recurring workflow.
- Retire or merge overlap rather than keeping duplicate folders.
- Never claim cross-platform compatibility without testing.
- Keep public templates generic; never commit a user's private context file.
