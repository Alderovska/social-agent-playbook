---
module: 01-connection-passport
status: tested on a real setup 2026-12-09
time: ~20 min
who: you, or the manager responsible
---

# 01. Setup record (connection passport)

## Why
One document with all the IDs, people and connection statuses. Every other module refers to it, so the instructions contain no hard-coded IDs.

## Where to keep it
In a private document (Google Drive, Notion). **Never write tokens in it**, only where they are stored (see 22).

## Template (copy it and fill it in as you go)

### Company
| Field | Value |
|---|---|
| Company or brand name | |
| Person responsible | |
| Backup admin | |
| Agency partner, if any | |

### Meta assets
If you have several portfolios (say, a personal brand and a shop), add a "Portfolio" column and use one row per asset. Usernames can change, so compare by ID, not by name.

| Asset | Name | ID | Where to find the ID |
|---|---|---|---|
| Business portfolio (one row each) | | | Business Settings → Business info |
| Facebook page | | | Business Settings → Accounts → Pages |
| Instagram account (one row each, and which page it's linked to) | | | Business Settings → Accounts → Instagram accounts |
| Ad account (is the Ads MCP enabled, is there a payment method) | | | Business Settings → Accounts → Ad accounts. MCP status: Settings → MCP server for ads |
| Dataset (pixel) | | | Business Settings → Data sources → Datasets |
| Catalog | | | Business Settings → Data sources → Catalogs |
| Meta app | | | developers.facebook.com/apps |
| System user | | | Business Settings → Users → System users |

### Connection status
| Connection | Module | Status | Checked on | Connected by |
|---|---|---|---|---|
| Ads MCP in Claude | 20 | | | |
| App for posts and comments | 21 | | | |
| Page token / system token | 22 | | | |
| Posts connector in Claude | 23 | | | |
| Devtools MCP | 24 | | | |
| Full test | 25 | | | |
| Calendar posting (where it runs, dry-run or live) | 52 | | | |

### Tokens (metadata only)
| Token (variable name) | Type | Permissions | Created | Valid until | Data access until | Stored in |
|---|---|---|---|---|---|---|

Claude can read "Valid until" and "Data access until" through the posts connector (`meta_check_connection`). The token itself is never shown.

## How Claude helps
After modules 20 and 23, ask Claude: "Fill in the setup record with what the connectors can see." It checks pages, Instagram and ad accounts with `meta_list_accounts` and `ads_get_ad_accounts`. Portfolios, system users and datasets without an ad account you copy from Business Settings.

## Check
Every "Meta assets" row you need is filled in, and each ID opens in Business Settings.
