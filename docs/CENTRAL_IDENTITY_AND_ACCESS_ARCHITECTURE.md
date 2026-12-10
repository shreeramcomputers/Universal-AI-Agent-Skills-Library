# Central Identity and Access Architecture

**Status:** Vendor-neutral reference architecture; implementation must be adapted to the verified application estate.  
**Purpose:** Let a person maintain one first-party account and authenticate once, while each application independently decides what that person may access and what extra security is required.

## 1. Core decision

Use one authoritative identity provider (IdP) for human accounts across a first-party software ecosystem. Each application should not create a separate password store or unrelated registration flow unless a documented legal, tenant, technical, or trust-boundary reason requires it.

**One identity does not mean one permission set.** Central authentication answers “Who is this?” Each application still answers “May this person enter this app and perform this action?”

## 2. Reference architecture

```text
                    Human user
                        |
                  Central IdP
             registration / login / MFA
                        |
                OpenID Connect SSO
                        |
          +-------------+-------------+
          |             |             |
       Website         CRM        Admin Portal
      Relying Party  Relying Party  Relying Party
          |             |             |
       App policy    App policy    App policy
       + local RBAC  + grants      + privileged MFA
          |             |             |
          +-------------+-------------+
                        |
                Central Access Registry
           apps / roles / grants / approvals
           policy / expiry / audit / revocation

  API Management Portal: platform_admin or approved api_operator
  API Resource Servers: separate machine/client identities + scopes
```

## 3. Keep five security layers separate

| Layer | Responsibility | Example |
|---|---|---|
| Central identity | One human account, credentials, MFA, recovery, account disablement | User signs in once |
| Federation / SSO | Securely proves identity to each registered app | Website and CRM redirect to the same IdP |
| Central app entitlement | Decides which app the user may enter or request | CRM access pending admin approval |
| App-local authorization | Decides what the user may do inside the app | CRM sales staff can view/edit assigned records only |
| Machine identity | Authenticates non-human API callers | Each integration has its own scoped client identity |

A central access registry can store application roles, requests, approvals, grants, start/end times and audit history. Each application must still enforce authorization at its own server/API boundary. A shared policy decision service is useful, but it does not remove the need for a policy enforcement point beside each protected resource.

## 4. Example application access matrix

This example illustrates how one account can have different permissions in different applications:

| Application | Entry policy | Additional controls |
|---|---|---|
| Public website | Anonymous visitors can view public pages; registered users sign in through the central IdP for account features | Public content does not require login |
| CRM | Approved CRM entitlement or explicit platform-wide administrator | Non-admins request access; approval is checked server-side; CRM may require its own fresh OTP/TOTP |
| Admin portal | Explicit `platform_admin` only | Strong MFA, short privileged session, re-authentication for sensitive actions, full audit |
| API management portal | `platform_admin` or approved `api_operator` | API operators manage only assigned clients/scopes |
| API resource endpoints | Approved service client or user-delegated token | Machine identity, audience, scope, quota, expiry and revocation are checked per request |

## 5. Global administrator

If the business requires one administrator role to access all first-party applications, reserve a distinct global role such as `platform_admin`.

- It receives an explicit cross-application authorization override for the organization's registered first-party applications.
- It does not automatically create local role records or rewrite each app's database roles.
- It does not bypass required MFA/step-up, account/session validity, resource state, high-impact confirmations, legal controls, or audit.
- Only an authorized privileged workflow can assign or remove this role. Assignment requires strong re-authentication, reason, notification and immutable audit.
- Use a time-limited break-glass elevation for emergency access if appropriate; do not use permanent broad access for routine operations when a narrower role is sufficient.

Do not reuse an ambiguous `admin` label across identity, API portal, CRM and local databases. Define the role's issuer, scope, exact permissions, assignment process and revocation behavior.

## 6. Human administrator versus API client

An `api_operator` is a human who may administer selected API clients. A machine client is a separate non-human principal.

- A machine client gets its own client identity and credentials.
- Bind each credential to one client, intended resource server/audience, scopes, owner, expiry, rotation and revocation.
- Do not use a human password, browser cookie, OTP, or platform-admin session as an API integration credential.
- API keys identify/authorize a client only to the extent defined by the system; they are not proof of a human end-user identity.
- Keep machine secrets server-side; never expose them in browser code, URLs, logs or public repositories.

## 7. Protocol and session design

- Use OpenID Connect for user authentication and OAuth 2.0 for API authorization.
- Prefer Authorization Code Flow with PKCE (S256) for browser and native public clients. Use exact HTTPS redirect URI allowlists.
- Validate issuer, audience, signature, expiry, nonce/state, client binding and required authentication context.
- Access tokens must be short-lived and audience-restricted. Refresh tokens for public clients require rotation or sender-constraining under current OAuth security guidance.
- Do not put codes or tokens in URLs beyond the protocol's short-lived authorization code response; never put access/refresh tokens in query strings.
- Each relying application creates its own local session after validating the IdP response. Keep cookies host-scoped and secure; do not share raw session IDs across unrelated apps.
- Define central logout, relying-party logout, back-channel revocation, password reset, account disablement, role removal and grant revocation. State the maximum acceptable propagation delay and test it.
- Keep app-specific step-up factors separate. Central login success does not automatically satisfy a CRM OTP or privileged admin MFA requirement.

### Custom one-time handoff fallback

Prefer OIDC/OAuth. Use a custom handoff only when the verified platform cannot support a maintained standard flow and the protocol has a documented threat model.

- Generate an opaque, short-lived proof bound to one registered client/audience, purpose and pending login transaction.
- Store only a verifier/hash server-side where applicable; bind state/nonce and the initiating browser/server-side transaction context.
- Redeem through an authenticated back channel where supported; atomically consume the proof so concurrent redemption cannot succeed twice.
- Re-query current account and application authorization before creating a new local application session.
- Reject expiry, replay, revocation, wrong audience/client/purpose/state/session/browser and malformed proofs; allow only exact registered callback routes.
- Keep proof values and sensitive claims out of URLs, browser history, referrers and logs.

### Privileged relying-party factor policy

A central identity provider controls the central account's authentication factors. A relying application may still require a distinct step-up factor for a privileged audience or action. Keep the two policies separate.

| Central authentication result | Privileged application policy requiring Email OTP |
|---|---|
| Central MFA is OFF | The application Email OTP is still required after active-account and trusted privileged-role checks. |
| Central Email OTP completed | Reuse the same challenge only when its proof explicitly binds the privileged application's purpose/audience, Email method, subject, session/browser context, freshness and one-time consumption. Otherwise issue one application Email OTP. |
| Central TOTP completed | TOTP does not satisfy a required Email OTP. Complete the application's Email OTP after its role/access gate. |
| Central authentication or role gate failed | Do not issue the privileged application's OTP and do not create an application session. |

- Evaluate the central account factor first, then re-query active account and trusted privileged role/authorization state on the server, then issue the relying-party challenge.
- Do not use a generic `mfa_complete` flag as proof for another application or purpose. Keep explicit proof type, purpose, audience, subject, freshness, session binding and replay state.
- Avoid duplicate Email OTP messages only when one fresh, properly bound proof satisfies both controls. Do not weaken either factor to reduce email delivery.
- Keep profile/contact re-verification separate from login Email OTP.
- Re-check account, role, grant and session state on OTP issue, resend, verify and immediately before creating the application session.

## 8. Authorization model

Every protected request must be checked against current trusted state:

```text
allow =
  account_active
  AND application_enabled
  AND valid_application_session
  AND (platform_admin OR app_entitlement_active)
  AND (platform_admin OR app_policy_allows_action)
  AND required_step_up_is_fresh
  AND resource_and_tenant_policy_allows
```

The expression is illustrative; actual rules should be explicit and testable. Do not implement a shortcut that lets a client supply `platform_admin=true`.

- Deny by default.
- Check server-side on every request, including APIs, downloads, exports, deep links and background actions.
- Check object ownership, tenant, record state and action permission.
- Revalidate long-lived sessions and privileged actions when central role/grant state changes.
- Use UTC and server-side expiry for temporary grants.
- Make grant transitions idempotent, concurrency-safe and auditable.
- Fail closed if the IdP, policy source or security configuration is unavailable, except for explicitly public routes.

### Uniform application permission profile

An application may deliberately assign one identical action-permission bundle to every user who passes its required approval/access gate. This is an explicit authorization model, not a shortcut around authorization.

- Keep identity, application entry grant, permission bundle and object/data access boundaries separate.
- Do not invent differentiated local roles when the product owner has selected a uniform profile.
- Apply the same action bundle to every eligible user, but continue checking object ownership, tenant/data partition, record state, workflow invariants, sensitive operations and audit server-side.
- Test equality of the allowed action set across approved users and denial for unapproved users; separately test cross-object and cross-tenant access denial.

## 9. Threats and mitigations

| Threat | Required control |
|---|---|
| Token used at the wrong application | Audience/client binding and resource-server validation |
| Stale role after demotion | Short token lifetime plus server-side role/grant re-check and revocation propagation |
| One app trusts another app's cookie | Separate relying-party sessions; no shared session identifier |
| Open redirect / authorization-code theft | Exact redirect allowlist, state/nonce and PKCE S256 |
| Global admin account takeover | Strong MFA, re-authentication, alerts, short sessions and privileged audit |
| API key leak | Per-client credentials, scoped permissions, rotation/revocation and no browser exposure |
| Approval bypass | Server-side workflow, independent approver permission, atomic state transition and audit |
| Central IdP outage | Tested recovery, availability monitoring, controlled emergency access and fail-closed protected routes |

## 10. Migration sequence

1. Inventory current applications, account tables, login routes, roles, cookies, API clients and data ownership.
2. Define canonical user identity and verified account-linking rules. Do not merge accounts on email alone without confirming email verification, uniqueness and authority.
3. Build the app/role/grant/MFA matrix and approve it before coding.
4. Register each relying party and configure OIDC client settings.
5. Pilot one low-risk application using synthetic accounts.
6. Validate session isolation, role enforcement, approval flows, step-up MFA and logout/revocation.
7. Migrate existing users in controlled batches with conflict handling, account recovery and rollback.
8. Add further applications one at a time; do not disable legacy login until migration acceptance criteria pass.
9. Review global administrator assignments and app entitlements periodically.

## 11. Acceptance tests

- One central account signs into each approved application without duplicate registration.
- A public website visitor can read public content without signing in.
- An authenticated but unapproved user is denied CRM entry and cannot bypass the approval with a direct API call.
- A pending, rejected, expired, suspended or revoked CRM grant is denied.
- An authorized `platform_admin` can access all first-party applications, while required step-up MFA and audit still apply.
- A normal user cannot reach the Admin Portal by changing a URL or forging a role claim.
- An `api_operator` cannot access unrelated apps or unassigned API clients.
- A human browser session cannot be substituted for a machine-client credential.
- Two simultaneous attempts to redeem the same one-time handoff result in at most one successful redemption.
- One application's session cookie or identifier cannot authenticate another application.
- Under a uniform permission profile, every approved user gets the same action set while object/tenant boundaries continue to deny unauthorized records.
- Wrong issuer, audience, client, redirect URI, scope, expired/replayed code, invalid PKCE and revoked tokens are rejected.
- Role/grant removal and central account disablement take effect within the documented revocation window.
- App-local roles, object ownership and tenant boundaries remain enforced for non-global administrators.

## 12. Standards and source basis

- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) defines the identity layer and ID-token claims used by relying parties.
- [IETF RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) is the OAuth 2.0 Security Best Current Practice, including PKCE and refresh-token replay protections.
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) recommends least privilege, deny-by-default and permission checks on every request.
- [OWASP Authorization Patterns](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Patterns_Cheat_Sheet.html) describes policy decision/enforcement separation.
- [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html) provides current digital-authentication assurance guidance.

## 13. Limitations

This is an architecture guide, not a deployed identity service or legal certification. Provider selection, hosting, identity proofing, data residency, account recovery, availability, cost, and jurisdiction-specific requirements must be verified for the real product. A central IdP is also a high-value dependency and must have a tested recovery and availability plan.
