---
module: 02-architecture
status: draft (as of 12.2026)
time: ~10 min read
who: everyone
---

# 02. How Claude connects to Meta

## Why
To know which connection covers which task, so you don't look for something in a tool that doesn't have it.

## Three layers
1. **Meta Business (the portfolio).** Pages, Instagram, ad accounts, datasets, catalogs and people's permissions live here. If the portfolio isn't set up properly, no connection will see your assets (modules 10-12).
2. **Meta's official MCP servers.** Claude connects to them by URL. You log in with Facebook.
3. **The Graph API through your own Meta app.** For what the official servers don't do, mainly posts and comments.

## What covers what
| Task | Connection | Module |
|---|---|---|
| Campaigns, ad sets, ads, budgets, statuses | Meta Ads MCP | 20 |
| Creatives, previews, image variants | Meta Ads MCP | 20 |
| Audiences (custom, lookalike) | Meta Ads MCP | 20 |
| Datasets, events, signal quality | Meta Ads MCP | 20 |
| Catalogs, feeds, product sets | Meta Ads MCP | 20 |
| A/B tests, lift tests | Meta Ads MCP | 20 |
| Ad stats, anomalies, benchmarks | Meta Ads MCP | 20 |
| Boosting an Instagram post | Meta Ads MCP | 20 |
| Ad Library (competitors) | Meta Ads MCP | 20 |
| People and permissions on assets | Meta Ads MCP | 20 |
| **Publishing posts, Reels and Stories on the page and Instagram** | Graph API + posts connector | 21-23 |
| **Comments** | Graph API + posts connector | 21-23 |
| **Messages** | not covered by our app, see module 32 | 32 |
| **Page and Instagram stats** | Graph API + posts connector | 21-23 |
| App diagnostics, webhooks, docs | Meta Social Technologies MCP | 24 |
| WhatsApp Business | WhatsApp Business Tools MCP | not in this version |

## Meta's official MCP servers
| Server | Address |
|---|---|
| Meta Ads MCP | `https://mcp.facebook.com/ads` |
| Meta Social Technologies MCP | `https://mcp.facebook.com/devtools` |
| WhatsApp Business Tools MCP | `https://mcp.facebook.com/whatsapp_business_tools` |

There is no official MCP for posts and comments (checked 12.2026). Look at the list once a quarter: https://developers.facebook.com/documentation/mcp

## Good to know
- The Ads MCP is in open beta with a gradual rollout, so the set of tools may differ between accounts. Ask Claude "which Meta tools do you have".
- The connector sees everything your Facebook user can access, including other people's portfolios. Limit access at the portfolio level (module 20, step 7).
