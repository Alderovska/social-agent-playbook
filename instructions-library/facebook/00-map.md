---
status: draft v2
updated: 2026-12-29
---

# Facebook and Instagram with Claude: library map

These modules connect Claude to Meta: your pages and Instagram content, and your ads. You go through them yourself. No IDs are hard-coded, everything comes from your setup record (module 01).

> **About button names.** Part of the testing was done in the Ukrainian version of Meta's interface. For those screens the English labels here are our translation and may differ slightly from what you see. If a name doesn't match, look for the closest one in the same place and tell your agent what's on the screen.

## How things connect (as of 12.2026)
| What Claude needs | Route | Type |
|---|---|---|
| Ads, audiences, creatives, catalogs, datasets, tests, ad stats, access | Meta Ads MCP `https://mcp.facebook.com/ads` | official, main route |
| Ads in accounts where Meta hasn't enabled the Ads MCP yet (paused campaigns, ad sets, creatives, ads, stats) | Our `meta-organic` connector, `meta_ads_*` tools (Marketing API) | official API, own connector, backup |
| Setting up and checking a Meta app, webhooks, docs | Meta Social Technologies MCP `https://mcp.facebook.com/devtools` | official |
| WhatsApp Business (templates, messages) | WhatsApp Business Tools MCP | official, optional |
| Posts, Reels, Stories, comments, page and Instagram stats | Your own Meta app (Graph API) + a connector for Claude | official API, own connector |
| The same, if you can't run your own connector | A third-party connector service | fallback |

Meta has no official MCP for posts and comments, so those go through the Graph API.

Each module follows `../_template.md`: purpose, requirements, steps, a check, what Claude gains, limits and safety, common errors.

## 0. Start
- 00 Map and order of steps.
- 01 Setup record. Assets, IDs, people and access to collect first.
- 02 Architecture. Which route covers which task, what Claude can and can't do.
- 03 Rules for Claude with Meta. What it does alone and what needs a person's confirmation (publishing, launching, spending, deleting).

## 1. Preparing Meta
- 10 Business portfolio, roles and 2FA. The minimum without which nothing connects.
- 11 Linking assets. Page ↔ Instagram ↔ ad account ↔ dataset ↔ catalog in one portfolio.
- 12 System user and partner access. Long-lived tokens that don't depend on a personal profile.
- 13 Portfolio security and business verification. Mandatory 2FA, a backup admin, legal details, documents.
- 14 Setting up the page from an Instagram profile. Photo, cover, bio, categories, links, button, username (in the browser).

## 2. Connecting
- 20 Meta Ads MCP in Claude. Connecting, OAuth, which accounts and pages are visible, a test question.
- 21 Meta app for posts and comments. Creating it, use cases (page, Instagram), permissions, App Review, development or live mode.
- 22 Tokens. Page token, system token, lifetime, storage, rotation. Never paste them into a chat.
- 23 Connector for posts. Giving Claude access to the Graph API through your own MCP server.
- 24 Meta Social Technologies MCP. App diagnostics, webhooks, searching the docs.
- 25 Full connection test. Reading, a draft, a test post, a test campaign.
- 26 Ads through your own connector (Marketing API). For accounts where the official Ads MCP isn't enabled yet.

## 3. Content
- 30 Publishing on Facebook and Instagram. Posts, carousels, Reels, Stories: draft → approval → publish.
- 31 Content calendar. Planning, writing, schedule.
- 32 Comments and messages. Reading, replying, moderating, limits of auto-replies.
- 33 Stats. A regular report on the page and Instagram.

## 4. Ads
- 40 Checking the ad account first. Payment, limits, errors, change log.
- 41 Creating campaigns. Campaign, ad set, ads, one naming scheme, nothing goes live by itself.
- 42 Creatives. Uploading images and video, variants, previews.
- 43 Audiences. Custom, lookalike, exclusions.
- 44 Boosting Instagram posts.
- 45 Datasets (pixel) and events. Creation, quality, custom conversions.
- 46 Catalogs. Catalog, feeds, product sets, dynamic ads.
- 47 Tests. A/B tests and lift tests.
- 48 Analysis. Stats, anomalies, comparison with the market, recommendations.
- 49 Ad Library. Researching competitors' ads.

## 5. Automation
- 50 Scheduled tasks in Claude. Daily and weekly runs: reports, spend checks, comment reviews. Ready-made texts.
- 51 Turning instructions into Claude skills. How SKILL.md works, uploading, sharing with a team.
- 52 Calendar posting (Facebook + Instagram). A calendar file, approval by status, a timed script.
- 53 Ad skills pack. Account audit, brief, copy, Reels scripts, reference videos, campaign drafts, creative QA, checking other people's skills. Folder `skills/`.

## 6. Support
- 60 Granting and revoking access. Who gets what, a new manager, someone leaving, disconnecting Claude completely.
- 61 Troubleshooting. Quick diagnosis and error tables.
- 62 API limits and changes. What Claude can't do, Graph API versions, a quarterly check.
