---
module: 47-tests
status: reading tested 2026-12-04
who: whoever runs the ads
---

# 47. Tests

## Why
A/B tests and lift tests.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_experiment_list_tests`, `ads_experiment_check_eligibility`, `ads_experiment_abtest_create_test`, `ads_experiment_lift_create_test`.

## Check
`ads_experiment_list_tests` works. Creating tests wasn't tested.

## Rule
While a test is running, Claude doesn't change its budget, targeting or creatives without a separate "yes".
