---
module: 40-account-check
status: reading tested 12.2026
who: whoever runs the ads
---

# 40. Checking the ad account first

## Why
Before any work, Claude checks whether the account can run ads at all.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## What to ask Claude
| Request | MCP tool | What to look at |
|---|---|---|
| "Show my ad accounts" | `ads_get_ad_accounts` | `is_ads_mcp_enabled`, `account_status: ACTIVE`, `has_payment_method`, currency, minimum daily budget |
| "Which pages and Instagram accounts can I use for ads?" | `ads_get_user_pages`, `ads_get_ig_accounts` | your page and Instagram are in the list |
| "Are there errors blocking delivery?" | `ads_get_errors` | empty = good |
| "What changed in the account in the last 3 months?" | `ads_account_get_activity_logs` | who changed budgets and statuses |

## Check
The list of accounts loads, and `ads_get_errors` returns an empty list or errors you can understand.

- Meta enables the MCP per account, not per person. The same user may have one account enabled and another not yet.
- Creating and deleting **drafts** isn't recorded in the change log. Only published changes are.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| `is_ads_mcp_enabled: false`, "gradually being rolled out" | Meta's gradual rollout | Use module 26 for now and check once a week |
| `has_payment_method: false` | No card | Billing in Business Settings, the owner does it |
