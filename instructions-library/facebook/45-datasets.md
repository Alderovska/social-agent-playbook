---
module: 45-datasets
status: reading tested 12.2026 (empty list)
who: whoever runs the ads
---

# 45. Datasets (pixel) and events

## Why
The pixel and Conversions API: creation, event quality, custom conversions.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_get_datasets`, `ads_get_dataset_details`, `ads_get_dataset_quality`, `ads_get_dataset_stats`, `ads_dataset_create`, `ads_get_customconversions`, `ads_pixel_event_*`.

## Check
The list request works. An empty answer means there are no datasets yet. Creating one wasn't tested.
