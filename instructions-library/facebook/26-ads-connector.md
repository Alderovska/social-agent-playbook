---
module: 26-ads-connector
status: "draft: the code is ready, not tested on a real ad account"
time: ~20 min, once
who: portfolio admin (steps 1-3), a person with the Mac where the token file is (steps 4-6)
---

# 26. Ads through your own connector (Marketing API), while the official Ads MCP isn't enabled

## Why
The official Meta Ads MCP (module 20) is the **main route**. But Meta enables it gradually. Some accounts show `is_ads_mcp_enabled: false` with the reason "gradually being rolled out", and there's nothing you can do about it. So that you don't have to wait, our `meta-organic` server (module 23) has ad tools, `meta_ads_*`, for the same basic actions. They call the Marketing API directly through your Meta app and system user.

When Meta enables the official MCP for your account, switch to module 20. It can do more: benchmarks, anomalies, catalogs, tests, the Ad Library.

## Requirements
- Modules 12 (system user), 21 (app), 22 (tokens), 23 (`meta-organic` installed).
- The ad account belongs to your portfolio or was added to it as a partner asset.

## Steps
1. **App → Marketing API use case.** developers.facebook.com → your app → Use cases → **Add use cases** → "Create & manage ads with Marketing API" → Save. Under Customize, `ads_read` and `ads_management` should say "Ready for testing". App Review isn't needed: standard access is enough for accounts your portfolio manages.
2. **Assign the system user to the ad account.** Business Settings → Accounts → Ad accounts → your account → **Assign people** → the system user → turn on "Manage campaigns" (viewing performance turns on by itself) → Assign. Don't give full control (finance). Before you click Assign, check that the full control switch, "Manage ad accounts", is **off**, because the window sometimes turns it on by itself. Partial access means "Manage campaigns" + "View performance" (Creative Hub comes along with them).
   - If Claude does this in the browser, a person confirms the Assign step: it changes access in the portfolio.
3. **A new system user token with ad permissions.** Users → System users → the user → **Generate token** → app → expiration "Never" → permissions `ads_read`, `ads_management`, `business_management` (you can add the page ones from module 22) → Generate. **Don't** paste the token into a chat.
4. **Save the token to the file.** Run the command in Terminal first. For 4 minutes it watches the clipboard and saves the token as soon as it appears there (a string starting with `EAA`). Then click Copy next to the token:
   ```
   echo "Waiting for the token..."; for i in $(seq 120); do t=$(pbpaste); case "$t" in EAA*) sed -i '' '/^META_ADS_TOKEN_<KEY>=/d' ~/.config/<company>/meta-tokens.env; printf 'META_ADS_TOKEN_<KEY>=%s\n' "$t" >> ~/.config/<company>/meta-tokens.env; pbcopy </dev/null; echo OK; break;; esac; sleep 2; done
   ```
   Don't use `read -p`. It doesn't work in zsh, the default macOS shell, and saves garbage instead of the token. The order matters: if you copy the command after the token, it overwrites the clipboard.
5. **Update the server.** `cd ~/Sites/meta-organic-mcp && bash install.sh ~/.config/<company>/meta-tokens.env <default-key>`, then restart the Claude app.
6. **Self-test.** `META_TOKENS_FILE=~/.config/<company>/meta-tokens.env python3 ~/.local/share/meta-organic-mcp/selftest_ads.py` (reading only). With `--write` it also creates one **paused** campaign, reads it and deletes it.

## Settings in the token file
| Variable | What it does |
|---|---|
| `META_ADS_TOKEN_<KEY>` | The ads token (step 3). You can have several, one per portfolio. If there are none, the server tries `META_SYSTEM_TOKEN_<KEY>` |
| `META_AD_ACCOUNTS=act_1,act_2` | Optional: Claude sees only these accounts |
| `META_ADS_ALLOW_ACTIVATE=1` | Lets Claude turn campaigns on (spends money). **Off** by default: a person launches in Ads Manager |

## What it can do (14 tools)
| Tool | What it does | Writes? |
|---|---|---|
| `meta_ads_list_accounts` | Accounts, status, currency, amount spent, whether there is a payment method | no |
| `meta_ads_list` | Campaigns, ad sets and ads with budgets and statuses | no |
| `meta_ads_get` | One object by id | no |
| `meta_ads_insights` | Stats: spend, impressions, reach, clicks, CTR, CPC, CPM, actions, breakdowns, by day | no |
| `meta_ads_search_targeting` | Search for interests and locations for targeting | no |
| `meta_ads_estimate_audience` | Audience size estimate | no |
| `meta_ads_preview` | Preview link for an ad or creative | no |
| `meta_ads_create_campaign` | A campaign, **always paused** | yes |
| `meta_ads_create_adset` | An ad set (budget, targeting, goal), **always paused** | yes |
| `meta_ads_upload_image` | An image for the account's library (a file on the Mac or a URL) | yes, invisible |
| `meta_ads_create_creative` | A creative: promote a Facebook or Instagram post, or a new ad with a link | yes, invisible |
| `meta_ads_create_ad` | An ad, **always paused** | yes |
| `meta_ads_update` | Name, budget, end date, targeting, pause or archive. ACTIVE only with `META_ADS_ALLOW_ACTIVATE=1` and `spend_ok=true` | yes |
| `meta_ads_delete` | Delete a paused object (a test one, for example). Doesn't delete active ones | yes |

Budgets are in the account's normal currency units: `150` = 150 UAH if the account is in hryvnias. The server converts to the smallest units itself.

## How it differs from the official Ads MCP
| | Official (module 20) | Own connector (this module) |
|---|---|---|
| Where it runs | Meta's server, connected by URL | on your Mac, with a token file |
| Access | your personal Facebook login | a system user (doesn't depend on a person) |
| What it creates | a draft in Ads Manager; publishing it = ACTIVE at once | real objects with the status PAUSED; turning them on is a separate step |
| Scope | everything (audiences, catalogs, tests, benchmarks, Ad Library) | the basics: accounts, campaigns, ad sets, creatives, ads, stats |
| When | the account has `is_ads_mcp_enabled: true` | the account isn't enabled yet, or you need access without a personal profile |

## Safety
- Nothing that spends money without a person's clear "yes" to a stated amount (module 03).
- Everything is created paused. A paused campaign spends nothing, even with a card on the account.
- Without `confirm=true`, every tool that writes only shows what it would do.
- The system user gets only "Manage campaigns", no finance. The token stays in the file (permissions 600), never in a chat.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| "No ads token configured" | No `META_ADS_TOKEN_*` / `META_SYSTEM_TOKEN_*` in the file | Steps 3-4 |
| The account isn't in `meta_ads_list_accounts` | The system user isn't assigned to it | Step 2 |
| `(#200) ... ads_management` or `ads_read` | The token was generated without ad permissions, or the app has no Marketing API use case | Step 1, then a new token (step 3) |
| A payment method error when creating an ad set or ad | No card on the account | Module 11, step 7 (the account owner adds it) |
| The new tools aren't in Claude | The server wasn't reinstalled or the app wasn't restarted | Step 5 |

## Add to your setup record
Which accounts use this connector, the token key (`META_ADS_TOKEN_<KEY>`), the date it was generated, whether activation is on.

Tested: not yet, never run on a real ad account.
