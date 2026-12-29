---
status: partly tested on a real account (see below)
updated: 2026-12-29
---

# LinkedIn with Claude: library map

These modules connect Claude to **your own personal LinkedIn profile** so it can draft and publish posts. Company pages need different permissions and aren't covered.

No IDs are hard-coded. Everything comes from your setup record (module 01).

**What has been tested (one account, December 2026):** modules 10-13, one published text post (20), the board (22) and one analytics import (33). Not tested: images, link cards, deleting through the connector, scheduled tasks.

## How things connect (as of 12.2026)
| What Claude needs | Route | Type |
|---|---|---|
| Publish posts, images and link cards on a personal profile | Your own LinkedIn Developer app (Posts API) + the `linkedin-organic` connector | official API, own connector |
| Post analytics | **Not available through the API without partner access.** Workaround: LinkedIn's own Export button, module 33 | .xlsx file |
| A list of your posts through the API | **Not available without partner access** (Community Management API) | not in this version |
| Company page (organization) | **Not in this version.** Needs other permissions (`w_organization_social`) and page admin roles | not built |
| Comments under your posts | **Not available without partner access** for a self-serve app | not built |

LinkedIn has no official MCP server like `mcp.facebook.com`, so everything goes through your own app and the REST API.

Each module follows `../_template.md`: purpose, requirements, steps, a check, what Claude gains, limits and safety, common errors.

## 0. Start
- 00 Map and order of steps.
- 01 Setup record. The IDs, people and access to collect first.
- 02 Architecture. What Claude can and can't do through this connector.
- 03 Rules for Claude on LinkedIn. What runs automatically and what needs your "yes".

## 1. Connection
- 10 LinkedIn Developer app. Creating it, products, scopes.
- 11 Token through OAuth. The `get_token.py` script and where the token goes.
- 12 The `linkedin-organic` connector. One command on a Mac.
- 13 Connection test. Reading, a dry run and a short real post.

## 2. Content
- 20 Publishing. Text, image or link card, from draft to approval to post. LinkedIn has **no unpublished state**, so Claude always shows the exact text first.
- 21 Company rules (template). Content mix, green and red zones, tags, hashtags, language, NDA. An empty frame you fill in yourself.
- 22 Content board in Notion, topic clusters and scheduled drafts.
- 33 Analytics: from LinkedIn's export file to the board.

## 3. Support
- 60 Granting and revoking access.
- 61 Troubleshooting.
- 62 API limits and changes. What Claude can't do and why.
