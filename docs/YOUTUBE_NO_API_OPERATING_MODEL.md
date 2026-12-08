# YouTube No-API Operating Model

**Decision:** This Skills Library workflow does not use or integrate YouTube APIs.  
**Checked:** 7 December 2026.  
**Scope:** Public research, channel planning, manual YouTube Studio operations, owner-supplied exports, and verified native AI-client tools that do not require this project to implement an API integration.

## 1. Absolute boundary

Do not build, call, connect, request, store, or document operational use of:

- YouTube Data API v3.
- YouTube Analytics API.
- YouTube Reporting API.
- YouTube API keys or Google Cloud API credentials.
- YouTube OAuth client IDs, client secrets, access tokens or refresh tokens.
- Direct REST calls, undocumented endpoints, private network requests, or scraping to replace an API.
- Background jobs or synchronization that rely on an API.

Do not ask the owner for YouTube/Google passwords, API keys, OAuth codes, tokens, cookies, recovery codes or session exports. Do not place credentials or browser session data in Skills, GitHub, prompts, reports or logs.

A platform feature available inside YouTube Studio is not permission to automate it. Use the normal Studio UI manually, or a verified native client capability only when the owner explicitly authorizes the exact operation. Never assume a third-party connector is API-free; its implementation is outside this project's control. When that fact matters, record its mechanism as UNKNOWN and do not depend on it.

## 2. Permitted operating modes

| Mode | Permitted work | Evidence | Limitation |
|---|---|---|---|
| Public web research | Public channel/video pages, official YouTube Help and policy pages, publicly visible metrics | Exact URL, query, date/time/timezone, publication date and observed values | No private Studio analytics, hidden metrics, search-volume estimate or private comment data |
| Owner-supplied material | Channel screenshots, manually exported Studio CSV/XLSX/PDF, scripts, video assets, draft metadata | File name, export date/window, owner confirmation, visible limitations | Treat as sensitive; redact viewer identifiers; no inference beyond supplied columns |
| Manual YouTube Studio workflow | Human follows a checklist to upload, set visibility, schedule, change metadata, add thumbnail/captions/playlist, review Analytics, moderate comments or manage live streams | Human-confirmed completion and where available a post-action screenshot or visible state | The Skill prepares instructions and validates evidence; it does not claim the UI action happened |
| Authorized native AI-client UI tool | Only an actual supported browser/desktop tool that controls the visible YouTube Studio interface, if the active client exposes it and user authorizes it | Exact client/build, tool, visible UI steps, approval, before/after read-back | NOT AVAILABLE unless demonstrated; do not use APIs or undocumented network calls |

The current ChatGPT conversation has no verified connection to this YouTube channel's Studio account. Public research is possible; private Studio access, analytics export and publishing are NOT TESTED / NOT AVAILABLE in this session.

## 3. Public research method

For public research:

1. Write down the exact research question, niche, language, geography, date range, query and filters.
2. Use ordinary public web search and publicly viewable YouTube pages. Prefer official YouTube sources for platform rules and policies.
3. Record the source URL, channel/video name and ID when visible, publication date, video format, visible metrics and the date/time observed.
4. Separate observed facts from estimates, hypotheses and recommendations.
5. Compare like-for-like formats and reporting periods.
6. State when data is missing, stale, hidden, sampled, rounded or unavailable.
7. Do not scrape, evade rate limits, use hidden endpoints, or mass-collect personal data.

Public views/subscribers do not disclose Studio impressions, CTR, audience retention, revenue, RPM/CPM, subscriber demographics or competitor keyword performance. Do not invent those figures. A public search ranking is a point-in-time observation, not a permanent rank or search-volume metric.

## 4. Manual channel audit

Use the reusable [YouTube Operations Templates](YOUTUBE_OPERATIONS_TEMPLATES.md).

Review public channel identity, handle, About/description, profile image, banner, public links, trailer/featured sections, playlists, public uploads, Shorts, live archives, titles, descriptions, thumbnails and visible comment activity.

For private channel settings and performance, ask the owner to inspect YouTube Studio and provide only the minimum required screenshots or export. Prefer aggregate reports. Remove viewer names, email addresses, profile identifiers and other personal data before sharing.

Audit findings must include evidence, severity/priority, impact, recommended action, owner, confidence and a verification method. Do not label public inspection as a full private channel audit.

## 5. Manual analytics workflow

The channel owner can inspect Analytics in YouTube Studio and, where available, use Advanced Mode to compare reports and export the current view. The owner may then provide a redacted export for analysis.

For each export record:

- Channel/video scope and format.
- Date range and timezone.
- Exported at date/time.
- Metric names, definitions and units.
- Filters, grouping, comparison periods and selected columns.
- Rows omitted, thresholds, rounding and any Studio limitations.

Potential available measures include views, watch time, average view duration, average percentage viewed, impressions, impressions click-through rate, subscribers gained/lost, returning viewers, traffic sources, audience retention and eligible revenue measures. Do not assume every metric appears in every report or for every video format.

Use only the columns actually present. Do not derive private analytics from public view counters. Do not make causal claims from correlation. Do not report RPM/CPM or estimated revenue unless those exact figures appear in a valid owner-supplied Studio report, with period and definition.

Official manual help: [Check your YouTube Analytics data](https://support.google.com/youtube/answer/6085583) and [Learn to use Advanced Mode for Analytics reports](https://support.google.com/youtube/answer/9717005).

## 6. Manual publishing workflow

Before any upload or edit, prepare a preview of the exact file, title, description, thumbnail, playlist, chapters/captions, audience setting, disclosures, visibility and scheduled date/time/timezone.

The owner performs the Studio steps. The AI Skill may explain and check a screenshot of the screen, but must not say "published", "scheduled", "updated" or "uploaded" until the owner or a verified visible UI read-back provides evidence.

Use the following rules:

- Choose visibility deliberately: Private, Unlisted or Public. Do not rely on the account's default.
- For scheduled publishing, set the exact date, time and timezone in Studio and confirm the schedule shown after saving.
- Recheck title, description, thumbnail, audience setting and visibility after saving.
- Check the copyright/checks screen, but do not describe it as a permanent guarantee; YouTube says check results are not final and later claims or policy action can occur.
- Record the final public URL or Studio content identifier only when visible and confirmed.
- For edits to existing content, capture the current metadata and present a before/after change list. Destructive edits and deletion always need separate explicit owner approval.

Official guides: [Upload YouTube videos](https://support.google.com/youtube/answer/57407), [Schedule video publish time](https://support.google.com/youtube/answer/1270709), and [Change video privacy settings](https://support.google.com/youtube/answer/157177).

## 7. Thumbnails, tags, Shorts and live streams

- Thumbnail: prepare concept, image-generation prompt (only when the owner asks for image creation), final asset, and manual upload as separate states. Verify the image in Studio after upload. YouTube Help states that a verified account is needed for custom thumbnails, and custom Shorts thumbnails are currently added in Studio on a computer; recheck the current guide.
- Tags: prioritize title, thumbnail and description. YouTube Help says tags are mainly useful for common misspellings and otherwise play a minimal role in discovery. Do not keyword-stuff tags or descriptions.
- Shorts: prepare hook, script, vertical framing, captions, title and related long-form link. If Studio offers a thumbnail/frame control, the owner applies it manually; never assume identical controls on every device.
- Live: prepare run-of-show, title, description, schedule, audience, moderation, copyright and emergency checklist. The owner starts, changes and ends the stream manually. The AI Skill does not claim stream control.

## 8. Comments and moderation

The Skill can analyse comments that are public and lawfully accessible, or comments the owner deliberately supplies after removing personal details. Prepare classifications and draft replies.

The owner must perform any action that publishes a reply, deletes/rejects/hides a comment, bans a user or changes moderation settings. Do not use browser automation for mass moderation. Do not expose or repeat viewer personal details.

## 9. Current policy checks

Policy was checked against official YouTube Help pages on 7 December 2026. Recheck the original page immediately before publication:

- [Channel monetization policies](https://support.google.com/youtube/answer/1311392): on 15 July 2025 YouTube renamed the repetitious-content monetization rule to inauthentic content; reused-content review remains separate. Generic mass-produced templates with little original value can be ineligible for monetization.
- [Set your channel or video's audience](https://support.google.com/youtube/answer/9527654): made-for-kids designation affects features such as comments, notifications, cards/end screens, live chat and personalized advertising. Determine the setting from actual content and current rules; never guess.
- [Disclosing use of GenAI content](https://support.google.com/youtube/answer/14328491): disclose realistic synthetic/altered content when required, including when it makes a real person appear to say/do something they did not, changes real-event footage, or creates a realistic event that did not occur.
- [Add tags to your videos](https://support.google.com/youtube/answer/146402): title, thumbnail and description matter more for discovery; tags are mainly useful for common misspellings.
- [Add custom thumbnails](https://support.google.com/youtube/answer/72431): verify account eligibility and current format/device limits.
- [Community Guidelines](https://support.google.com/youtube/answer/9288567): verify current rules before handling high-risk content or moderation.

These links do not replace legal advice or the owner's final policy review.

## 10. Graceful degradation

When a private channel feature or Studio data is unavailable:

1. Stop the unavailable private action.
2. Continue with permitted public research and official help sources.
3. Prepare a manual Studio checklist or draft.
4. Ask the owner to carry out the UI action or supply a minimum, redacted export.
5. Record the missing capability and evidence needed to resume.

Never substitute an API, scrape, hidden endpoint, borrowed session, password request, or unsupported automation.

## 11. UACS/UASM lifecycle and client evidence

Record these states separately:

`DISCOVERED`, `SELECTED`, `READ`, `IMPORTED`, `INSTALLED`, `ACTIVE`, `VALIDATED`, `CLIENT_TESTED`.

For ChatGPT, Claude, Gemini, Microsoft Copilot, GitHub Copilot, Cursor, Codex and generic AI applications, test the exact client/build, platform, Skill path, full instruction/reference loading and visible browser/UI tools separately. A read Skill is not installed or active. A GitHub connector is not a YouTube account connection. An available web search is not private Studio access.

The canonical result is in [AI Client Compatibility Matrix](CLIENT_COMPATIBILITY.md). Use `PASS`, `FAIL`, `BLOCKED`, `NOT RUN`, `UNVERIFIED` or `NOT SUPPORTED`; include evidence and limitations. Do not award external certification or claim identical behavior across clients.

## 12. Non-API source references

- [YouTube Help Center](https://support.google.com/youtube/)
- [YouTube Studio](https://studio.youtube.com/)
- [YouTube Upload help](https://support.google.com/youtube/answer/57407)
- [YouTube Analytics Advanced Mode help](https://support.google.com/youtube/answer/9717005)
- [YouTube Channel Monetization Policies](https://support.google.com/youtube/answer/1311392)
- [Made for Kids audience guidance](https://support.google.com/youtube/answer/9527654)
- [Altered/synthetic content disclosure](https://support.google.com/youtube/answer/14328491)
- [Tags guidance](https://support.google.com/youtube/answer/146402)
- [Custom thumbnails guidance](https://support.google.com/youtube/answer/72431)
- [Community Guidelines](https://support.google.com/youtube/answer/9288567)
