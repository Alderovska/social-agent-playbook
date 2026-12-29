---
module: 62-limits-and-api-changes
status: draft (as of 12.2026)
time: ~10 min read, ~15 min for the quarterly check
who: whoever looks after the setup
---

# 62. API limits and changes

## Why
Meta changes its API regularly, and Claude and the connectors get updates too. This module says what Claude can't do and how to notice changes in time, so your automation doesn't break quietly.

## What Claude can't do (12.2026)
| What | Why | Workaround |
|---|---|---|
| Posts and comments through Meta's official MCP | The Meta Ads MCP doesn't cover them | Your own app + connector (21-23) |
| Delete an Instagram post | The Graph API doesn't allow it | By hand in Instagram |
| Schedule an Instagram post through the API | There is no schedule parameter | Calendar posting publishes at the right minute (52), or Business Suite |
| Private messages (Messenger / Instagram Direct) | A separate use case and App Review, not set up in our app | Business Suite → Inbox |
| Publish a campaign and keep it paused | The Ads MCP creates drafts, and publishing makes them active at once | A person checks and publishes (41) |
| See ad review rejections and account restrictions | The tools don't have it | Account Quality by hand (40) |
| Publish from a personal Facebook profile | The API works only with pages and professional Instagram accounts | None |
| Stats for old periods | Instagram insights cover up to 30 days per request, and Meta removed some metrics (`page_impressions*`) | Save regular reports to files (50) |
| Ads MCP on any account | Gradual rollout (`is_ads_mcp_enabled: false`) | Your own connector (26) |

## How Meta changes its API
- The Graph API and Marketing API have versions (`v23.0` ... `v27.0`). A new one comes out several times a year. Each Graph API version works for at least **2 years**, until 2 years after the next one is released.
- Requests to a retired version are redirected to the oldest working one. Nothing fails at once, but behavior can change unnoticed.
- Apart from versions, Meta sometimes retires metrics or fields everywhere at once (that's how `page_impressions*` went). It announces this in the changelog and in emails to developers.
- Our connector (posts and ads) and calendar posting take the version from `META_GRAPH_VERSION` in the token file. Without it the default is `v27.0` (raised 2026-12-10, reading pages, Instagram and stats tested). At the quarterly check, compare your version with the current one and raise it when less than 6 months of support are left: first the variable in the token file, then `autopost.py check` and the reading requests from module 22.
- Checked 2026-12-09 on the versions page (developers.facebook.com/docs/graph-api/changelog/versions): **v23.0 works until October 8, 2027**, so raise it by April 2027. Next: v24.0 until 2028-02-18, v25.0 until 2028-07-29, v26.0 (July 2026) with no end date.
- Meta updates the Meta Ads MCP itself. Tools can appear, disappear or be renamed without warning.

## Where to look
| Source | What's there |
|---|---|
| developers.facebook.com → Docs → Graph API → **Changelog** | Versions, end-of-support dates, changes |
| **Meta for Developers Blog** | New version announcements ("Introducing Graph API vNN") |
| developers.facebook.com → your app → **Alerts / App Dashboard** | Warnings for your app (permissions, policies, version) |
| The app admin's email | Meta's letters about retired APIs you use |
| metastatus.com | Platform outages |
| Claude help (support.claude.com) | Changes in connectors, scheduled tasks, skills |

## Quarterly check (15 min)
1. Changelog: is there a new version, when does support for ours end.
2. App Dashboard: no red warnings, the app is in the right mode (Development / Live).
3. A short version of module 25: R1, R2, O1, O3, O4.
4. Ask Claude "which Meta tools do you have" and compare with module 02.
5. Write the changes into the modules and put the date in the `status` line.

## Check
Your setup record has the date of the last quarterly check, no older than 3 months.

## Safety and limits
- If you look after several brands, don't raise the API version everywhere at once. Try one test account first (module 25), then the rest.
- Set new Ads MCP tools that change data to "Needs approval" as soon as they appear (03).

## Add to your setup record
Graph API version in the connector, date of the last quarterly check, limits you found.
