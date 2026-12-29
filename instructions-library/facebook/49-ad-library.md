---
module: 49-ad-library
status: tested 2026-12-04
who: whoever runs the ads
---

# 49. Ad Library

## Why
Researching competitors' ads.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tool
`ads_library_search` (keywords, pages, ISO-2 country codes). It works only for a person who has at least one active ad account.

## Check
"Find active ads with the word <your niche> in <country>" returns a list with page names and links to the ads in the library.

The tool doesn't always return the ad text. Open `ad_snapshot_url` for details.
