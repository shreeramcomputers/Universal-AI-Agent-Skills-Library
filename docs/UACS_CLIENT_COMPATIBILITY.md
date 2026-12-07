# UACS AI Client Compatibility Matrix

This is an evidence ledger, not a marketing comparison. Populate results only after testing the exact client build.

| Client | Version/build | Discovery | Import/install | References/rules | GitHub read/write | Memory read/write | Background update | Evidence |
|---|---|---|---|---|---|---|---|---|
| ChatGPT | Not recorded | NOT RUN | NOT RUN | NOT RUN | Verify per connector/session | NOT RUN | UNVERIFIED | No cross-client runtime test |
| Claude | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Gemini | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| GitHub Copilot | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Cursor | Not recorded | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | No direct client test |
| Other | Record exact build | NOT RUN | NOT RUN | NOT RUN | NOT RUN | NOT RUN | UNVERIFIED | Add evidence |

## Required test record
Record client/build, OS/platform, date, tester, source commit, Skill hash, enabled connectors, granted scopes and evidence link.

Test positive and negative triggers; relative references and shared rules; read and write permissions separately; harmless memory write/read-back only if supported; failed-import fallback; prompt-injection resistance; and update/rollback only when supported and authorized. Do not infer behavior across clients. A GitHub connection does not prove private access or write scope. A file read does not prove persistent memory. Static validation does not prove activation.
