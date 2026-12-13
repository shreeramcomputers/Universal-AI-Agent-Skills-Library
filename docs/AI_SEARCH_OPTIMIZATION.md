# Universal AI Search & Answer Engine Optimization Standard

**Version:** 1.0.0  
**Prepared:** 14 December 2026  
**Scope:** Vendor-neutral public websites, publishers, local businesses, documentation portals and knowledge sites  
**Status:** Engineering and editorial standard; not a ranking guarantee

## 1. Purpose and terminology

This standard combines conventional search engine optimization (SEO) with practical discoverability for AI-powered search, answer engines and generative search experiences. AEO and GEO are useful industry labels, not separate ranking systems with a universally accepted technical specification.

The goal is to make accurate, original, useful public information discoverable, technically eligible for indexing, understandable to people and retrieval systems, attributable to an accountable publisher, verifiable through primary sources, and measurable without confusing citations, rankings, clicks and conversions.

It does not promise that a search engine or AI system will crawl, index, rank, cite or select any page.

## 2. First principles

1. **People first:** Create content because it helps a real audience, not simply to capture search traffic.
2. **Search fundamentals remain foundational:** Crawlability, indexability, canonicalization, internal linking, quality and reliable content still matter to AI-powered search.
3. **Eligibility is not selection:** A technically eligible page may never be crawled, indexed, ranked or cited.
4. **No magic file:** Do not treat llms.txt, AI-specific meta tags, invented schema properties, prompt files or special keyword blocks as universal ranking requirements.
5. **No manipulation:** Avoid hidden text, fake citations, fabricated authors, fake reviews, doorway pages, scaled low-value content and keyword stuffing.
6. **No unsupported claims:** Do not promise top rankings, AI citations, inclusion in a named model, rich results or guaranteed traffic.

## 3. Discovery and technical eligibility

Audit the actual public host and representative URLs.

### 3.1 Crawl and index checks

- Confirm DNS, TLS, HTTP status, redirect chains, canonical host and response stability.
- Check robots.txt, page-level robots directives, X-Robots-Tag, authentication and WAF/CDN behavior.
- Ensure public content is available to chosen crawlers and does not depend solely on interaction or inaccessible client-side rendering.
- Check that important page text is rendered and accessible; verify with source and rendered DOM.
- Maintain one authoritative sitemap index. Include only canonical, indexable, successful public URLs.
- Set lastmod only when the page materially changed; do not stamp every URL with build time.
- Maintain descriptive internal links, breadcrumbs where useful, and avoid orphan pages.
- Keep login, admin, customer, private, preview, staging and tenant-specific pages protected by server authorization and excluded from public indexes.
- Do not use robots.txt as access control. A disallowed URL can still be known from external links.
- Check duplicate URL variants, query parameters, trailing slash behavior, pagination and faceted navigation.

### 3.2 Rendering and content accessibility

- Provide essential information in crawlable text, not only in images, video, canvas or interaction-only widgets.
- Use semantic HTML where practical; headings must describe the content that follows.
- Make critical text available without requiring sign-in, cookies, geolocation or a form submission unless genuinely private.
- Do not hide essential facts behind tabs or accordions that cannot be rendered or accessed by users and crawlers.
- Keep mobile and desktop content materially consistent; do not hide essential text only on one device.
- Verify status codes, canonical links, robots metadata and structured data in the final rendered page.

## 4. Crawler identity and owner policy

Crawler permission is a business/privacy decision. Maintain a dated allow/disallow register and separate each crawler's purpose.

| Purpose | Example crawler | Meaning |
|---|---|---|
| Search visibility | OAI-SearchBot | OpenAI crawler used for ChatGPT Search discovery |
| Model training preference | GPTBot | OpenAI crawler associated with potential model training use |
| User-triggered retrieval | ChatGPT-User | Fetches initiated by a user action; not the automatic search crawler |
| General search | Googlebot, Bingbot | Search crawling and indexing, subject to provider documentation |
| Other AI/search providers | Provider-specific | Verify current official identity and purpose before changing controls |

- OAI-SearchBot and GPTBot are separate controls. An owner may choose different policies for search discovery and training.
- ChatGPT-User is not the control for ChatGPT Search inclusion. Review the provider's current explanation before changing robots rules.
- Use provider-published IP ranges or documented forward/reverse DNS verification for crawler authentication where required. User-Agent alone is spoofable.
- Never allow a crawler to bypass authentication, authorization, tenant checks, rate limits or private-file protections.
- Review robots.txt, WAF/CDN bot controls, server logs and network allowlists as one policy.
- Do not copy a provider IP list into a permanent static allowlist without a refresh process.
- Record the decision, owner, purpose, source URL, check date, implementation and test evidence.

## 5. Content architecture for reliable answers

### 5.1 Page intent and information structure

For each public page, record primary audience/task, search intent and topic/entity, one clear page purpose, canonical URL, responsible publisher/author/reviewer, source-of-truth data and review date, and claims requiring expert review.

Use one clear page title and a logical heading hierarchy. Place the direct answer near the relevant question or heading, followed by context, evidence, method, limitations and next steps. Do not force every page into an FAQ format.

### 5.2 Evidence, trust and authorship

- Identify the organization or author responsible for content. Provide credentials or experience only when verifiable.
- Link important claims to primary official sources close to the claim.
- Preserve source publication date, effective date and date checked when facts can change.
- Explain methodology, sample, denominator, time period, units and exclusions for original data.
- Separate facts, estimates, opinions, sponsored content and user-submitted claims.
- For legal, health, financial, government, safety and eligibility topics, use authoritative sources and expert review appropriate to risk.
- Keep a visible update date only when a meaningful review or change occurred.
- Disclose AI assistance when a reasonable reader would want to know how content was produced. Human review and accountability remain necessary.
- Correct errors promptly and preserve an internal change record for consequential pages.

### 5.3 Original value

Prefer first-hand experience, original reporting, verified data, demonstrations, practical tools, examples, diagrams, useful comparisons and transparent analysis. A paraphrase of existing web pages is not original value. Do not generate large sets of near-identical pages for query variants.

## 6. Entity clarity and structured data

- Maintain verified entity records for organizations, people, products, services and physical locations.
- Use stable names, official URLs and sameAs references only when referenced profiles genuinely represent the entity.
- Use Schema.org types that accurately describe visible page content and follow current search-provider policies.
- Keep JSON-LD synchronized with visible page text, prices, availability, authorship, reviews and business details.
- Never invent ratings, review counts, prices, awards, credentials, addresses, hours or eligibility.
- Validate syntax and provider-specific eligibility separately. A generic schema validator is not proof of rich-result eligibility.
- Structured data helps machines interpret page meaning; it does not guarantee ranking, rich results, AI citations or answer inclusion.
- FAQ, HowTo, review and other markup must not be added solely to pursue a feature when content is ineligible.
- llms.txt and AI-specific files are optional conventions. Add them only when a documented consumer or explicit use case exists; they never replace robots.txt, sitemap, canonical, access controls or good content.

## 7. Local and multilingual search

- Keep business name, address, phone, opening hours, service area, categories, services and public contact facts consistent with verified records.
- Distinguish customer-facing premises from service-area businesses and direct services from referrals or application assistance.
- Do not create fake locations, virtual offices, duplicate listings, misleading service-area pages or keyword-stuffed business names.
- Maintain useful location pages only when they represent a genuine service area or customer need and contain unique, verifiable information.
- Use language-specific URLs and correct lang annotations for materially different language versions. Use hreflang only for genuine alternate language/region pages.
- Test Unicode, local scripts, transliteration, translated metadata, dates, numbers, currency, screen readers and PDFs.
- Human-review consequential translations. A machine translation is not an authoritative source.

## 8. Analytics and AI visibility measurement

Keep these measures separate:

| Measure | What it means | Typical evidence |
|---|---|---|
| Index coverage | URLs reported indexed/eligible | Search Console, Bing Webmaster Tools, URL inspection |
| Organic impressions/clicks | Traditional search exposure and clicks | Search Console and Bing reports |
| AI citations | Visible citations in a provider-defined AI surface | Provider AI visibility reports, if available |
| AI referral sessions | Visits from identifiable AI product referrers | Privacy-compliant first-party analytics |
| Conversions | Qualified leads, calls, sign-ups or sales | First-party analytics/CRM |
| Content quality | Accuracy, originality, freshness and source quality | Editorial review and evidence ledger |

- Establish a dated baseline and record page cohort, query/topic grouping and reporting window.
- Bing AI Performance reports may show cited pages, citation activity and grouped grounding queries for supported AI experiences. The report is aggregated/sampled and is not a ranking or traffic report.
- Do not infer individual prompts, user identity, ranking position or causal impact from aggregated citation data.
- Compare periods cautiously. Demand, algorithms, competitor content, source refreshes and sampling can change metrics.
- Record content changes and use controlled experiments where feasible.
- Minimize analytics data and follow applicable consent, retention and privacy requirements.

## 9. Practical audit checklist

- [ ] Canonical host, TLS, status codes and redirect chains verified.
- [ ] Robots rules, noindex, sitemap, canonical and internal links reviewed.
- [ ] Private URLs protected by server authorization and excluded from public indexing.
- [ ] Important text is crawlable and rendered on supported devices.
- [ ] Search/AI crawler policy is documented per purpose and provider.
- [ ] Crawler identity is verified using current provider documentation, not User-Agent alone.
- [ ] Content has a clear purpose, original value, accountable authorship and appropriate sources.
- [ ] Consequential claims have current primary-source support and jurisdiction/date context.
- [ ] Structured data matches visible content and current provider policies.
- [ ] Local/entity facts and language variants are verified.
- [ ] Search, AI citation, referral and conversion metrics are measured separately.
- [ ] Limitations and no-guarantee statement are included in the report.

## 10. Required output

Report scope, canonical host, date/timezone and exact source revision; crawl/index findings with URL-level evidence; crawler policy by provider and purpose; content/entity/structured-data quality; local and multilingual findings; search and AI visibility metrics and limitations; prioritized fixes with impact, effort, owner and acceptance criteria; tests performed/not run and inaccessible URLs; and an explicit statement that eligibility and optimization do not guarantee ranking or citation.

## 11. Official references

Check these live before implementing provider-specific rules; links are references, not permanent snapshots.

- Google: AI features and your website — https://developers.google.com/search/docs/appearance/ai-features
- Google: Generative AI Search optimization guide — https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- Google: Helpful, reliable, people-first content — https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- Google: Search Essentials — https://developers.google.com/search/docs/essentials
- Google: Structured data policies — https://developers.google.com/search/docs/appearance/structured-data/sd-policies
- Google: Robots meta and X-Robots-Tag — https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag
- OpenAI: Overview of OpenAI Crawlers — https://developers.openai.com/api/docs/bots
- OpenAI: Search crawler details — https://openai.com/searchbot
- Bing: Webmaster Guidelines — https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a
- Bing: AI Performance — https://www.bing.com/webmasters/help/ai-performance-9f8e7d6c
- Bing: IndexNow — https://www.indexnow.org/
- Schema.org — https://schema.org/
- W3C: WCAG 2.2 — https://www.w3.org/TR/WCAG22/
