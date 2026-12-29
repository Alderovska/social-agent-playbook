---
module: 43-audiences
status: reading tested 2026-12-04
who: whoever runs the ads
---

# 43. Audiences

## Why
Custom and lookalike audiences, exclusions.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_get_ad_account_custom_audiences` (list), `ads_get_custom_audience`, `ads_create_custom_audience`, `ads_update_custom_audience`, `ads_delete_custom_audience`.

## Check
The list of audiences loads. Creating one wasn't tested.

## Safety
Upload customer lists (emails, phones) only with the customers' consent, and make sure they are hashed. Don't paste personal data into a chat.
