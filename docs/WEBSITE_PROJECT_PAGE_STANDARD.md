# Website, Software and Application Page Standard

Create only pages required by the actual product, jurisdiction, audience, payment model, data processing and business model. Do not create empty boilerplate pages merely to satisfy a checklist.

## Required discovery

Confirm the legal operator, country/state, product type, audience/age limits, data collected, analytics/cookies, payments/subscriptions, refunds/cancellations, delivery/fulfillment, support channel, account model and relevant third-party services. If material facts are unknown, record them as unknown and do not invent policy content.

## Conditional page catalogue

| Page | When it is appropriate |
|---|---|
| About / operator information | When users need the operator/product identity or background |
| Contact / support / grievance | When users need a genuine support or complaint channel |
| Privacy notice/policy | When personal data is collected or processed; accurately describe actual practices |
| Terms of service/use | When users create accounts, use a service or accept contractual rules |
| Disclaimer | When material limitations, informational content or regulated claims need explanation |
| Refund / cancellation | When fees, orders, subscriptions, bookings or refundable services exist |
| Payment policy | When payment methods, timing, settlement, failed payments or charges need separate explanation; otherwise include in terms/checkout |
| Shipping / delivery / fulfillment | When physical or digital goods/services are delivered under defined terms |
| Cookie notice/preferences | When non-essential cookies or similar tracking are used and disclosure/consent applies |
| Legal notices / licences | When statutory notices, licences, operator details or jurisdiction-specific disclosures need a dedicated page |

These are decision prompts, not universal legal requirements. Applicability and required wording depend on current law, actual practices and qualified advice.

## Shared content and page architecture

- Reuse shared headers, footers, navigation, page shells, design tokens, forms, notices and policy rendering components where this improves consistency and accessibility.
- Keep one canonical policy source per legal operator. Share content across products only if the responsible operator, data flows, terms and practices genuinely match; otherwise use product-specific policy pages or clearly scoped addenda.
- Create a page/content matrix containing the reason, intended users, owner, factual source, data/practice dependency, route, language, review date and effective date where applicable.
- Link applicable shared pages from consistent site navigation/footer without duplicating policy content unnecessarily.
- Include only pages relevant to this actual app/site; do not make every page mandatory in every project.

## File placement before implementation

Before creating a page or asset, follow [`WEBSITE_FILE_PLACEMENT.md`](WEBSITE_FILE_PLACEMENT.md): verify the actual document root and private storage boundary; provide the owner an exact file map covering repository paths and known absolute server paths for every page, PHP entry/backend module, CSS, JavaScript, configuration, upload and data directory; recommend a safe layout; and obtain confirmation before writing new files or moving files. If the actual server path is unknown, mark it `UNVERIFIED` and do not present a guessed path as the deployment plan.

## Implementation and review

- Ensure every page describes real product behavior. Never invent addresses, registrations, certifications, refund rights, payment methods, support contacts, legal claims or compliance status.
- Keep server-side authorization, trusted business logic, credentials and sensitive processing out of browser-facing code.
- Keep page content versioned; record effective dates and preserve prior versions when the product's legal process requires it.
- Test routes, navigation, keyboard/accessibility, localization, mobile/desktop layouts, forms, error states and privacy behavior.
- Have qualified local counsel review consequential legal documents. This is engineering guidance, not legal advice.
