---
module: 41-campaigns
status: creating a draft tested 12.2026, publishing not tested
who: whoever runs the ads
---

# 41. Creating campaigns

## Why
Claude builds a campaign, ad set and ads from a brief. Nothing goes live by itself.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## How
1. Brief: goal, budget, location, audience, page/Instagram, creative, link.
2. Names: `<Brand>_<Goal>_<Location>_<DDMMYY>` for the campaign, `..._<Audience>` for the ad set, `..._<Creative>` for the ad.
3. Claude: `ads_create_campaign` → `ads_create_ad_set` → `ads_create_creative` → `ads_create_ad`.
   **Important (as of 12.2026):** the Meta Ads MCP works in draft mode. Everything Claude creates appears as a **draft in Ads Manager** (status DRAFT), not as a live paused campaign. Nothing runs or spends money until the draft is published.
4. Review: "Show my drafts" (`ads_get_ad_entities` with `object_state=draft`), `ads_get_ad_preview`, the `active_errors` field.
5. Publishing: `ads_activate_entity`, only after a "yes". **A published campaign becomes ACTIVE at once**, there is no separate unpause step. Check the budget, dates and audience before you say "yes".
6. Deleting a draft: `ads_update_entity` with `discard_draft_changes=true`. The first call shows what will be deleted and returns a confirmation token, the second call with the token deletes it. This can't be undone.

## Check
"Create a test campaign TEST-Claude-<date>, traffic goal, no budget, show the drafts and delete it."
Tested: the draft is created and deleted without errors. Publishing wasn't tested.

## Safety
- In Business Settings → Settings → "MCP server for ads" you can limit Claude's actions for each account (module 20).
- The account's minimum daily budget is in `ads_get_ad_accounts` (`min_daily_budget`, in the smallest currency units, such as cents).
