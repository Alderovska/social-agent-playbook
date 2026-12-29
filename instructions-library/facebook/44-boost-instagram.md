---
module: 44-boost-instagram
status: not tested
who: whoever runs the ads
---

# 44. Boosting Instagram posts

## Why
Boosting an ordinary Instagram post from Claude.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_get_ig_accounts` → `ads_get_ig_media` (choose a post) → `ads_boost_ig_post` (creates a campaign; only after a "yes", because it spends money).

## Check
`ads_get_ig_accounts` returns your Instagram accounts with the `page_id` of their pages.

`ads_get_ig_media` returns recent **Stories** first (with no caption), so ask for "posts and Reels only" (`product_type` FEED, REELS). We didn't test the boost itself, because it costs money.
