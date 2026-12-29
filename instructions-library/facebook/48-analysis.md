---
module: 48-analysis
status: reading tested 2026-12-04
who: whoever runs the ads
---

# 48. Analysis

## Why
Stats, anomalies, comparison with the market, recommendations.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_get_ad_entities` (campaigns, ad sets and ads with metrics for a period), `ads_insights_performance_trend`, `ads_insights_anomaly_signal`, `ads_insights_performance_vs_peers`, `ads_insights_industry_benchmark`, `ads_get_opportunity_score`.

## What to ask
"Report on the account for 28 days: spend, reach, results, cost per result, what does worse than the market and what to change."

## Check
The list of campaigns with spend loads. A report on an account with active spend wasn't tested.
