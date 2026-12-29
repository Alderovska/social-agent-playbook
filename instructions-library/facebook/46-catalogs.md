---
module: 46-catalogs
status: reading tested 12.2026 (empty list)
who: whoever runs the ads
---

# 46. Catalogs

## Why
Catalog, feeds, product sets, dynamic ads.

## Requirements
- Module 20: the Meta Ads MCP is connected in Claude, and your account has `is_ads_mcp_enabled: true` (ask "Show my ad accounts").
- The rules from module 03: everything new is created as a draft in Ads Manager. Publishing (it starts delivery at once), budgets and deleting need your "yes".

## Tools
`ads_catalog_list_catalogs` (with the portfolio ID), `ads_catalog_create`, `ads_catalog_create_product_feed`, `ads_catalog_list_products`, `ads_catalog_get_diagnostics`, `ads_catalog_get_dynamic_ads_health`.

## Check
The list request works. An empty answer means there are no catalogs yet. Creating one wasn't tested.
