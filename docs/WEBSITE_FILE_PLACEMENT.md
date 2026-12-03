# Website File Placement and Pre-Write Confirmation Standard

Apply this standard to new websites, web apps, portals, APIs and substantial file-structure changes. It complements `SKILL_RULES.md` and does not replace project-specific deployment instructions.

## Mandatory path confirmation before file creation or relocation

Before creating a new file, moving a file, or introducing a new runtime path for a web project:

1. Inspect the repository and current project instructions; identify the real deployment target and actual document root from verified evidence. Do not infer server paths from a domain name or an old project.
2. Prepare a file-placement plan listing **every proposed file**: project-relative path, intended absolute server path (when known), purpose, owner (frontend/backend/config/data), and whether it is public or private.
3. Include all frontend assets and entry points individually: HTML/PHP templates, CSS, JavaScript, images, manifests, service workers, API routes, configuration, logs, uploads and runtime data. Do not say “assets folder” when exact filenames/locations matter.
4. Recommend a safe layout, explain required hosting/document-root changes and compatibility risks, then ask the owner to confirm the exact paths before writing files or producing a deployment-ready package.
5. If the owner has not confirmed the paths, stop file creation/relocation. You may continue read-only discovery and provide a proposed tree or draft diff, clearly marked `PREPARED — NOT APPLIED`.
6. Record unknown runtime mappings as `UNVERIFIED`; never invent an account home, username, document root, private directory, deployment path or permission.

For repository-only work with no verified server mapping, ask the owner to confirm the **repository-relative target paths**. Label the eventual server mapping `UNVERIFIED` rather than pretending that a repository path is a server path.

## Default trust-boundary layout

Use the smallest public surface that the actual host and application need. Confirm and document exceptions before implementation.

| File/data class | Default placement | Public access expectation |
|---|---|---|
| Public HTML/PHP front controller and explicitly public route adapters | Actual web document root | Public entry point only; validate every request server-side |
| CSS, browser JavaScript, images, fonts, public manifest and public service worker | Public assets directory under the document root | Treat every byte as public; never embed secrets, private settings or trusted authorization logic |
| Business logic, reusable backend modules, private templates and server-side authorization | Outside document root where host supports it | Not directly addressable over HTTP |
| `.env`, credentials, private keys, internal configuration, SQL dumps, backups, logs, private uploads and user/customer data | Outside document root in owner-approved private storage | No direct public URL; authorize any application-mediated download |
| Temporary/cache/runtime data | Private storage, bounded and permission-restricted | Never rely on hidden filenames or directory indexes for protection |

A public API/controller file may need to exist in the document root; keep it as a narrow bootstrap/delegator and place sensitive processing/configuration outside when possible. Do not move a public entry point if routing or client compatibility depends on its existing URL without an approved migration plan. If physical separation is not supported, propose provider-supported private storage or explicit server denial controls, direct-URL tests and residual-risk documentation. `.htaccess`, obscurity and code comments alone do not prove protection.

## Required file map

Before implementation, provide a table like this and obtain confirmation:

| Project path | Proposed server path | Purpose | Class | Public/private | Owner confirmed? |
|---|---|---|---|---|---|
| `public/index.php` | `<verified document root>/index.php` | Front controller | PHP entry | Public | Pending |
| `public/assets/css/site.css` | `<verified document root>/assets/css/site.css` | Presentation | CSS | Public | Pending |
| `public/assets/js/site.js` | `<verified document root>/assets/js/site.js` | Browser interaction | JavaScript | Public | Pending |
| `app/...` | `<private app root>/...` | Business logic | Backend | Private | Pending |
| `config/...` | `<private config root>/...` | Server configuration | Config | Private | Pending |
| `storage/...` | `<private data root>/...` | Uploads/state/logs | Data | Private | Pending |

The placeholders above are examples, not real paths. Replace them only with paths established for the actual host and approved by the owner.

## Page and policy selection

Use [`WEBSITE_PROJECT_PAGE_STANDARD.md`](WEBSITE_PROJECT_PAGE_STANDARD.md) before defining a sitemap or legal/policy routes. Build a product-specific page matrix and include only pages justified by the actual audience, operator, data collection, account model, payments, fulfillment, support and jurisdiction. Reuse shared components and canonical policy content only when the responsible operator and actual practices match. Do not create filler pages or invent legal claims, contact details, refunds, certifications or compliance status. A page list is a planning checklist—not legal advice or proof that a page is legally required.

## Verification gate

Before claiming a file is private or correctly deployed, verify the actual document root, resolved filesystem path, PHP/Web-SAPI access where relevant, filesystem permissions and direct-URL behavior. Record checks as `PASS`, `FAIL`, `NOT RUN`, `BLOCKED` or `UNVERIFIED`. A local repository tree or CLI test does not prove live-host isolation.
