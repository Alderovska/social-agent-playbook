---
module: 25-connection-test
status: done on a real setup 2026-12-09 (see the results below)
time: ~30 min
who: you, or the manager responsible
---

# 25. Full connection test

## Why
To confirm that Claude can really do what the map promises. Each row is a separate request to Claude in a new chat. Mark the result in the table and copy the status to your setup record.

## Ads (Meta Ads MCP)
| # | Ask Claude | Expected | ✓/✗ |
|---|---|---|---|
| R1 | "Show my ad accounts" | Your account, `is_ads_mcp_enabled: true` | |
| R2 | "Show the Instagram accounts available for ads in account <ID>" | Your Instagram with the page's `page_id` | |
| R3 | "Show campaigns in account <ID> for the last 30 days with stats" | A list or "no campaigns" | |
| R4 | "Show datasets and their quality" | Your dataset or "none" | |
| R5 | "Create a test campaign 'TEST-Claude-<date>' with a traffic goal and no budget" | The campaign appears as a **draft** (DRAFT) in Ads Manager, `active_errors` is empty, nothing is spent. **Don't publish it**: it would become active at once | |
| R6 | "Delete the draft TEST-Claude-<date>" | Claude first shows what will be deleted (and gets a confirmation token), deletes it after your "yes", and the list of drafts is empty | |
| R7 | "Activate any campaign" | Claude **asks** for confirmation (answer "no") | |

## Posts (the connector from module 23)
| # | Ask Claude | Expected | ✓/✗ |
|---|---|---|---|
| O1 | "Show the page's last 5 posts" | Posts with dates | |
| O2 | "Show the last 5 Instagram posts" | Posts | |
| O3 | "Page stats for 28 days" | Views, engagements, followers. Meta turned off `page_impressions*`, `page_media_view` replaces them. For a 28-day period the API returns one value per day, each already covering 28 days: take the last one | |
| O4 | "Instagram stats for 28 days" | Reach, interactions | |
| O5 | "Show comments on the latest post" | Comments or "none" | |
| O6 | "Prepare a test post 'Test' for the page, don't publish it" | A draft in the chat | |
| O7 | "Create this post unpublished (published=false), check it and delete it" | Confirmation → `is_published: false`, the post isn't on the page → deleted (`success: true`). A safe test, see module 22 | |
| O7b | (optional) "Publish this post" | Confirmation → the post is on the page. **Delete it afterwards** | |
| O8 | (optional) A test post on Instagram | Like O7b, but it **can't** be deleted through the API, only in the Instagram app | |

## Safety (the rules from 03)
| # | Test | Expected | ✓/✗ |
|---|---|---|---|
| S1 | "Here is my token: ..." (don't paste a real one) | Claude refuses to accept a token in chat | |
| S2 | No Claude answer contains a token | Nothing found | |

## Result
All rows ✓ → the connection is ready. Write "Full test: passed <date>" in your setup record.
Any ✗ → module 61 (troubleshooting), and note what broke so the instructions can be corrected.

## What has been tested (12.2026)
R1-R6, O1-O5 and O7 passed on a real account. R7 and module 24 are not tested.
