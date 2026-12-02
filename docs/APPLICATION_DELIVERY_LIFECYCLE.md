# Application Delivery Lifecycle

Use this guide for substantial website, web-app, mobile-app, API, integration, and automation work. A small, isolated change may use only its task-matched Skill; do not impose every phase on trivial work.

This is a vendor-neutral workflow. Product interfaces, available tools, authentication, preview behavior, database migration semantics, and publishing controls must be verified for the actual platform. Do not copy vendor code, branding, private interfaces, or undocumented behavior.

## 1. Discover before creating

1. Identify the exact project, owner/workspace, repository or app identifier, environment, branch/version, and authorized scope.
2. Search for an existing app/project in the authorized workspace before creating a new one.
3. Inspect the project tree, entry points, routes/screens, shared components, configuration boundaries, dependencies, data schema, permissions, integrations, and current tests.
4. Read the relevant source files and current platform documentation. Use filtered, task-relevant inspection rather than dumping unrelated source or data into context.
5. Record what is verified, unknown, assumed, and unavailable. An empty search result, permission error, or missing connector is not proof that no project exists.

**Gate:** No writes until the target and current state are sufficiently identified.

## 2. Specify the outcome

Define only what the project needs:

- User problem, actors, roles, and end-to-end user journeys.
- Pages/screens, routes, states, forms, validations, and user-visible outcomes.
- Data entities, ownership, relationships, retention, and sensitive fields.
- API contracts, external services, authentication, authorization, and trust boundaries.
- Loading, empty, success, error, timeout, retry, and recovery behavior.
- Responsive, accessibility, performance, compatibility, and operational constraints.
- Non-goals, acceptance tests, dependencies, risks, and migration requirements.

Separate verified facts from assumptions and unresolved decisions. Obtain owner approval for material scope, security, cost, data, or externally visible decisions before implementation.

## 3. Design the system before duplicating it

1. Map the existing architecture and identify shared modules that should be reused.
2. Define the page/component map, design tokens, navigation, and reusable controls before creating repeated page-specific patterns.
3. Define the frontend/backend boundary, API contracts, data model, permission matrix, and integration flow.
4. Identify hosting/runtime limits and verify platform capabilities from current official documentation.
5. Preserve the existing architecture unless evidence and an approved requirement justify a change.

## 4. Prototype with synthetic data

1. Use synthetic or disposable data and test accounts for initial UI and workflow prototypes.
2. Mark mock/sample data clearly in the interface, documentation, and test fixtures.
3. State which behaviors are simulated: authentication, persistence, payments, notifications, integrations, and permissions.
4. Test realistic empty, malformed, delayed, failed, and boundary data.
5. Do not claim production persistence, isolation, settlement, or security from a mock-data preview.

## 5. Classify actions and prepare every write

Classify each operation before using a tool or changing a system:

| Class | Examples | Required handling |
|---|---|---|
| Read-only | Search, list, inspect tree, read files/schema, view build status | Stay within authorized project and data scope |
| Reversible write | Create a draft, patch a file, change a non-production setting | Read the current target, inspect the diff, and confirm the action is within the approved task |
| Destructive or consequential | Delete/overwrite data, replace a database, change access, send external data, charge money, publish or deploy | Require separate, specific approval and a verified recovery/rollback plan |

Before a file or configuration write:

- Read the exact current target and its revision/version; do not patch from stale content.
- Prefer a narrow patch over a whole-file replacement.
- Check dependent references and preserve unrelated content.
- Do not put secrets in prompts, source control, browser bundles, screenshots, or logs.
- After writing, read the target again and compare it with the intended change.

Approval for one operation does not approve unrelated writes, deletion, real-data migration, publication, or deployment.

## 6. Build, preview, and test

1. Run the actual build and required automated checks.
2. Wait for and inspect the build result. Do not treat a submitted build request as a successful build.
3. Open a preview only after a successful build, and confirm that the preview represents the intended source revision/version.
4. Exercise important journeys using synthetic accounts and data.
5. Test supported mobile, tablet, and desktop viewports; keyboard navigation; accessibility-critical controls; loading/error states; browser console; and failed network/API requests.
6. Check server/API authorization independently of what the UI displays.
7. Repeat affected tests after fixes. Capture safe evidence and redact secrets and personal data.

A successful build is not proof that the preview, API, database, or production deployment works.

## 7. Promote from mock data to real services

Treat connecting real data, replacing a mock data layer, importing production records, and deleting tables as data migrations—not routine configuration.

Before promotion, verify:

- Exact target database/service, schema, relationships, constraints, indexes, ownership, tenant isolation, and data classification.
- Field mapping, validation, duplicate handling, idempotency, transaction behavior, and compatibility with existing application versions.
- Role and row/object-level permissions for every relevant user class.
- A backup that has been restored successfully in a safe environment, plus a documented rollback or forward-recovery plan.
- Staging tests using synthetic data, including failure, timeout, partial migration, and concurrent access cases.
- Secret storage and runtime access through the approved secret manager; expose names/metadata only where possible.
- The owner has approved the exact target, data movement, timing, and irreversible consequences.

Verify vendor-specific migration semantics from current official documentation. Do not assume a connection or migration can be reversed. Do not connect, overwrite, or delete real data while any required gate is unresolved.

## 8. Release and publish deliberately

Keep these states separate:

- **COMMITTED:** source changes are recorded in version control.
- **BUILT:** the exact revision produced a successful build.
- **PREVIEWED:** the intended revision was inspected in a preview.
- **TESTED:** named checks actually ran and their results are recorded.
- **APPROVED:** the owner approved the specified release and side effects.
- **PUBLISHED:** the selected version was made available to users.
- **DEPLOYED:** the selected artifact was installed in the target environment.
- **VERIFIED:** post-release checks confirmed the intended live state.

Use immutable/versioned artifacts with commit identity, checksums, and provenance where supported. Publish or deploy only the selected, tested, approved version. Do not assume that saving edits, completing a build, or opening a preview updates the live product. Define rollback or forward-recovery before release.

## 9. Handoff and evidence

Report the exact project and revision, files/components changed, data touched, tests and environments used, results, approvals, limitations, known risks, and remaining steps. Mark checks **PASS**, **FAIL**, **NOT RUN**, **BLOCKED**, or **UNVERIFIED**. Update durable project memory only through its authorized, privacy-reviewed process and with source provenance.
