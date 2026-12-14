# Universal AI Agent Skills Library

**A practical, open collection of portable Agent Skills for real work.**

[![Agent Skills format](https://img.shields.io/badge/format-Agent%20Skills-blue)](https://agentskills.io/)
[![Skills](https://img.shields.io/badge/skills-48-brightgreen)](skills/)
[![Validation](https://github.com/shreeramcomputers/Universal-AI-Agent-Skills-Library/actions/workflows/validate-skills.yml/badge.svg)](https://github.com/shreeramcomputers/Universal-AI-Agent-Skills-Library/actions/workflows/validate-skills.yml)
[![MIT code](https://img.shields.io/badge/code-MIT-green)](LICENSE)
[![CC BY 4.0 content](https://img.shields.io/badge/skill%20content-CC%20BY%204.0-blue)](LICENSE-CONTENT.md)

A vendor-neutral library of **48 reusable AI agent skills** for individuals, developers, teams, agencies, and organizations. It covers software engineering, web development, security, data, finance, product discovery, research, operations, and content workflows.

The library uses the open [Agent Skills format](https://agentskills.io/): each skill is a folder containing a `SKILL.md` with YAML frontmatter and clear task instructions. Skills are modular; use only the ones relevant to the job.

## Documentation in English and Hinglish

- [English user guide](docs/USER_GUIDE_EN.md)
- [Hinglish user guide](docs/USER_GUIDE_HINGLISH.md)
- [English guide for all 48 Skills](docs/ALL_SKILLS_GUIDE_EN.md)
- [Hinglish guide for all 48 Skills](docs/ALL_SKILLS_GUIDE_HINGLISH.md)
- [Connect an AI agent directly to this GitHub repository](docs/AI_REPOSITORY_CONNECTION.md)
- [One-time persistent-memory setup prompt](docs/AI_CUSTOM_INSTRUCTION.md)
- [Personal Assistant context export, review and import](docs/PERSONAL_ASSISTANT_DATA_WORKFLOW.md)
- [Website/software legal and project page standard](docs/WEBSITE_PROJECT_PAGE_STANDARD.md)
- [Application delivery lifecycle for apps, websites, APIs, and integrations](docs/APPLICATION_DELIVERY_LIFECYCLE.md)
- [Central identity and access architecture](docs/CENTRAL_IDENTITY_AND_ACCESS_ARCHITECTURE.md)
- [Universal AI Search & Answer Engine Optimization Standard](docs/AI_SEARCH_OPTIMIZATION.md)
- [Universal Secure Web System Template 3.2.0](docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md)
- [Universal Template Compliance Engine](docs/TEMPLATE_COMPLIANCE_ENGINE.md)
- [Universal Template Compliance Quick Start](docs/TEMPLATE_COMPLIANCE_QUICK_START.md)
- [Upstream Skills research and adoption record](docs/UPSTREAM_SKILLS_ADOPTION.md)
- [Read-only MCP Server — setup, tools and security](docs/MCP_SERVER.md)

## Connect an MCP-compatible AI application

Use the repository's read-only MCP server to search the live Skill catalogue, read complete Skills and shared documents, and prepare a commit-pinned task context. It supports local stdio and optional self-hosted Streamable HTTP. It does not provide private-memory access, GitHub write tools, automatic native Skill activation, background synchronization or a hosted public endpoint.

- [MCP server guide](docs/MCP_SERVER.md)
- [MCP integration source](integrations/universal-skills-mcp/)


## Universal AI compatibility and Skill management

The library now documents **UACS** (Universal AI Compatibility Standard) and **UASM** (Universal AI Skill Manager) for portable Skill discovery, task-matched loading, lifecycle management, client capability testing, updates, rollback, repair and graceful degradation.

- [UACS/UASM Standard](docs/UACS_UASM_STANDARD.md)
- [Security and Privacy](docs/UACS_SECURITY_AND_PRIVACY.md)
- [Skill Lifecycle](docs/UACS_SKILL_LIFECYCLE.md)
- [Client Compatibility Matrix](docs/UACS_CLIENT_COMPATIBILITY.md)
- [Universal AI Bootstrap Prompt](templates/UNIVERSAL_AI_BOOTSTRAP.md)

These are specifications and test procedures, not proof that every AI client supports native Skill installation, persistent memory or background synchronization. Verify each client independently.

- [YouTube no-API operating model and manual Studio workflows](docs/YOUTUBE_NO_API_OPERATING_MODEL.md)
- [YouTube channel audit, content, publishing and analytics templates](docs/YOUTUBE_OPERATIONS_TEMPLATES.md)

## Quick start

### Browse before installing

```bash
npx skills add shreeramcomputers/Universal-AI-Agent-Skills-Library --list
```

### Install one skill with its shared rules (recommended)

Clone the repository, then use the included installer from your project directory:

```bash
git clone --depth 1 https://github.com/shreeramcomputers/Universal-AI-Agent-Skills-Library.git
python3 Universal-AI-Agent-Skills-Library/scripts/install_skill.py \
  --skill php-shared-hosting-engineering \
  --destination .agents/skills
```

Install more than one skill by repeating `--skill`. Install the complete collection with:

```bash
python3 Universal-AI-Agent-Skills-Library/scripts/install_skill.py \
  --all --destination .agents/skills
```

The installer copies the selected skill folders and places `GLOBAL_RULES.md`, `SKILL_RULES.md`, and `AI_CONTEXT.md` at the correct shared location. It preserves an existing `AI_CONTEXT.md`, skips byte-identical targets, and refuses default overwrites. Forced replacement requires a verified backup; non-interactive replacement requires `--force --yes`.

### Install using a Skills-compatible CLI

```bash
npx skills add shreeramcomputers/Universal-AI-Agent-Skills-Library \
  --skill php-shared-hosting-engineering
```

**Important:** some CLI installers copy only the selected skill folder, not repository-root shared files. In that case, copy the three shared files into the location expected by the installed relative links, or use the included installer. Client behavior varies; verify the installed paths.

## What is included

- **48 skills** with focused triggers, workflows, guardrails, and expected outputs.
- A read-only MCP server for live public Skill discovery, complete document reads and version-pinned context packs.
- **Three shared rules files** used across the collection.
- A neutral project configuration template; unfilled values are unknown, not defaults.
- Installation and migration guidance.
- A pinned YAML/JSON-Schema-based Skill validator, a Universal Template compliance manifest/evidence validator, a non-destructive schema migration tool, and unit tests.
- A vendor-neutral AI Search Optimization standard covering Google, Bing/Copilot, ChatGPT Search, crawler governance, content trust and AI visibility measurement.
- GitHub Actions validation plus separate instruction/credential and ClamAV security scans.
- Security policy, incident response, scanning guidance, client compatibility matrix, support, code-of-conduct, changelog, and roadmap documents.

## Universal web engineering and compliance

The [Universal Secure Web System Template](docs/UNIVERSAL_SECURE_WEB_SYSTEM_TEMPLATE.md) is the mandatory first-read engineering baseline for website/browser-system work. Version 3.2.0 adds machine-enforced evidence freshness, strict schema/template/registry version alignment, independent review metadata for high/critical PASS claims, and a safe migration path. Version 3.1.0 added risk-based live technology/API verification, project-specific server profiles, and a verification ledger. Version 3.0.0 added AI Search Optimization, disaster recovery, Secure SDLC, data governance, WCAG 2.2 AA, browser compatibility, localization, observability, release/rollback, API lifecycle, feature flags, cost governance, documentation, operations, user data rights and a reusable compliance evidence engine. The engine validates a project's manifest and evidence integrity; it does not certify runtime compliance.

## Skill catalogue

| Skill | What it helps with |
|---|---|
| `accessibility-engineering` | Accessibility audits, semantic UI, keyboard and screen-reader workflows |
| `agricultural-marketplace-planning` | Marketplace roles, inventory, fulfillment, disputes, and settlement |
| `android-extension-engineering` | Android extension/component engineering and compatibility |
| `android-platform-policy-compliance` | Android API, permissions, privacy, and distribution review |
| `authentication-and-session-security` | Authentication, MFA, OTP, session, and authorization security |
| `browser-testing-and-automation` | Reliable browser automation and end-to-end testing |
| `central-identity-and-access-management` | One central identity provider with per-application SSO, roles, grants, and policy enforcement |
| `ci-cd-and-release-engineering` | CI pipelines, release artifacts, permissions, deployment, and rollback |
| `client-website-delivery` | Multi-client website delivery and handover |
| `cloud-architecture-and-cost-optimization` | Cloud architecture, reliability, cost, and exit planning |
| `code-review-and-quality` | Correctness, security, maintainability, and release reviews |
| `consent-based-location-sharing` | Consent-based GPS sharing and location privacy |
| `context-builder` | Task-relevant context retrieval under privacy and size limits |
| `contract-first-project-planning` | Scoped plans, acceptance criteria, dependencies, and approvals |
| `data-analysis-and-visualization` | Reproducible data analysis and accurate visualization |
| `dependency-and-supply-chain-security` | Dependency, license, provenance, and build-supply-chain review |
| `digital-service-center-operations` | Customer-facing service workflows, documents, payments, and privacy |
| `documentation-and-architecture-decisions` | Technical documentation, architecture decisions, and runbooks |
| `financial-data-governance` | Financial records, sensitive data, consent, and reconciliation |
| `frontend-ui-engineering` | Consistent design systems, responsive layouts, and frontend architecture |
| `github-delivery` | Safe repository changes, pull requests, CI, and releases |
| `image-document-photo-preparation` | Identity-preserving photo restoration, enhancement, and document-photo preparation |
| `incremental-verification-and-evidence-ledger` | Reusing exact verification evidence and invalidating affected checks across project sessions |
| `mariadb-database-engineering` | Relational schemas, migrations, queries, and integrity |
| `mcp-and-api-integration` | MCP servers, tool schemas, API integrations, and safe permissions |
| `memory-governance-and-source-control` | Versioned knowledge, decisions, provenance, and source conflicts |
| `observability-and-incident-response` | Logs, metrics, traces, alerts, incidents, and recovery |
| `payment-and-wallet-ledger-workflow` | Payment, wallet, refund, settlement, and ledger integrity |
| `performance-engineering` | Measurement-led latency, throughput, and resource optimization |
| `php-shared-hosting-engineering` | Secure PHP engineering for shared/restricted hosting |
| `privacy-first-browser-tools` | Browser tools with clear storage, network, and privacy behavior |
| `product-discovery-and-validation` | User problem discovery and evidence-led product experiments |
| `qr-code-api-engineering` | QR/barcode APIs, validation, decoding, and resource limits |
| `repository-first-memory` | Using authorized project repositories as canonical context |
| `secure-rest-api-engineering` | Secure REST/JSON contracts, authorization, validation, and abuse controls |
| `security-audit` | Authorized defensive security reviews and evidence-based findings |
| `spec-driven-development` | Approved specifications and observable acceptance criteria |
| `systematic-debugging` | Reproduction, root-cause analysis, narrow fixes, and regression proof |
| `technical-research-and-source-verification` | Current primary-source research and claim-to-source traceability |
| `test-driven-development` | Red-green-refactor implementation and regression testing |
| `universal-skill-creator` | Creating, upgrading, reviewing, and validating portable skills |
| `upi-payment-integrity` | UPI intent/QR integrity and server-side payment verification |
| `website-seo-and-local-search` | Technical SEO, local search, structured data, AI search visibility, and content trust |
| `workflow-automation-and-process-design` | Safe, observable, approval-aware workflow automation |
| `youtube-channel-operations` | End-to-end YouTube channel planning, publishing, community, and analytics operations |
| `youtube-content-and-trust-safety` | Accurate YouTube content and platform/trust review |

The complete machine-readable catalogue is [CATALOG.json](CATALOG.json). The routing rules are in [SKILL_RULES.md](SKILL_RULES.md).

## Shared rules

Every skill links to these files:

- [GLOBAL_RULES.md](GLOBAL_RULES.md) — truth, evidence, communication, privacy, safety, engineering, and completion claims.
- [SKILL_RULES.md](SKILL_RULES.md) — domain-specific rules and the skill routing matrix.
- [AI_CONTEXT.md](AI_CONTEXT.md) — neutral per-user/per-project settings. Unknown values must remain unconfigured until verified.

Preserve the shared files alongside the skills. Relative links do not guarantee automatic loading in every AI client.

## Mandatory website and web-tool standard

Every website, web app, admin panel, customer portal, browser-based tool, and web UI must be treated as one coherent product:

- One consistent UI/UX design system across the complete tool.
- Reusable common header, footer, navigation, page shell, and shared components.
- Organized, separate CSS and JavaScript assets/modules.
- Clear frontend/backend boundary; secrets and trusted business logic remain server-side.
- Fully responsive mobile, tablet, laptop, and desktop layouts.
- Sensitive files and data—including environment files, credentials, private keys, logs, backups, private uploads, and customer data—outside the actual document root wherever the host permits.
- Shared server-side code outside the public document root where possible.
- Direct URL tests for sensitive paths before claiming that they are protected.

See [SKILL_RULES.md §1](SKILL_RULES.md) for the full standard.

## Quality and validation

Install the pinned validator dependency and run the validator and tests before submitting a change:

```bash
python3 -m pip install --requirement requirements-dev.txt
python3 scripts/validate_skills.py
python3 -m unittest discover -s tests -v
```

The validator uses PyYAML SafeLoader with duplicate-key rejection, verifies Skill frontmatter, interaction-contract rules, names, references, catalogue and exact routing consistency, and scans text files for high-confidence credential patterns. Recommended structure gaps are reported separately from hard failures. Static validation is not a full security audit or runtime test.

## Portability and limitations

Skills are instruction packages, not executable programs or permission grants. Tool access, activation, references, and UI differ by AI client. A skill may need client-specific installation or explicit file loading. Runtime compatibility and real behavior must be tested in the target environment.

## Research basis

The collection's structure and quality practices were informed by public documentation and examples from the Agent Skills specification and well-known skill collections, including [agentskills/agentskills](https://github.com/agentskills/agentskills), [anthropics/skills](https://github.com/anthropics/skills), [obra/superpowers](https://github.com/obra/superpowers), [mattpocock/skills](https://github.com/mattpocock/skills), [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills), [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills), and [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill).

These are independent projects. This library does not claim affiliation or endorsement. Their skill files were not copied into this repository; the references were used to study public structure, workflow, testing, and quality practices.

## Security operations

- [Security policy](SECURITY.md)
- [Incident response](docs/INCIDENT_RESPONSE.md)
- [Security scanning](docs/SECURITY_SCANNING.md)
- [AI client compatibility matrix](docs/CLIENT_COMPATIBILITY.md)

## Licensing

- Skill files and documentation: **CC BY 4.0**. Attribution and change-notice conditions apply.
- Scripts, tests, and workflow code: **MIT**.
- See [LICENSE](LICENSE), [LICENSE-CODE](LICENSE-CODE), and [LICENSE-CONTENT.md](LICENSE-CONTENT.md) for exact scope. Check third-party asset licenses separately.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [SECURITY.md](SECURITY.md) before opening a pull request.

## Project status

Verified main baseline after UACS/UASM merge: AI Repository Context **1.11.0**, Catalogue **4.4.0** (48 Skills), GLOBAL_RULES **5.0.0**, SKILL_RULES **5.5.0**. This feature proposes AI Repository Context **1.12.0** and Catalogue **4.5.1** (48 Skills), upgrading the two existing YouTube Skills and adding a strict no-API operating model plus manual Studio templates. The UACS/UASM standard is now merged into main; this branch preserves and integrates that standard. This project will not use YouTube APIs, API keys or OAuth integrations. A catalogue/context version change is not a release tag or GitHub Release. Live channel access, private Studio data and non-API client UI automation remain unverified.
