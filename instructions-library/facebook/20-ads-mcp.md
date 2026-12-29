---
module: 20-ads-mcp
status: tested on a real setup 2026-12-09
time: ~15 min
who: a person with full permissions on the assets (module 11, step 10)
---

# 20. Meta Ads MCP in Claude

## Why
The main route for ads. Claude gets access to ads, creatives, audiences, datasets, catalogs, tests, stats and permissions. Tested 2026-12-09: reading an ad account and creating a draft campaign. This connector **doesn't** cover posts and comments (modules 21-23).

**There is nothing to download or install.** It's Meta's own server at `https://mcp.facebook.com/ads`, and Claude adds it as a connector by URL. Meta enables it account by account. If yours isn't enabled yet (`is_ads_mcp_enabled: false`), don't wait: basic ad work goes through your own connector, module 26.

## Requirements
- Modules 10-11 are done.
- A Claude account. Custom connectors are available on every plan, but Free allows only one. On Team and Enterprise the organization owner adds the connector first.

## Steps
1. Claude (web or app) → **Customize → Connectors** → "+" → **Add custom connector**.
2. Name: `Meta Ads`. URL: `https://mcp.facebook.com/ads` → Add.
3. Click **Connect** next to the connector. A Facebook login opens.
4. Log in as the person from module 11. On the permission screens choose:
   - your business portfolio (**only the selected ones**, not "all current and future")
   - pages and Instagram (also selected ones)
5. **Customize → Connectors → Meta Ads → tool settings:** set tools that change data (create, update, activate, delete, duplicate, set permissions, boost) to **Needs approval**. See module 03.
6. In a new chat: "+" → Connectors → turn on Meta Ads.
7. **Limits on Meta's side:** Business Settings → Settings → **"MCP server for ads"** (under Integrations; direct address `business.facebook.com/latest/settings/ads_mcp_server?business_id=<ID>`). There are tabs for ad accounts and catalogs. Open each account's details and switch off what Claude shouldn't do. Everything is allowed by default. If "Actions allowed" is "-" and hovering says rule management isn't available, Meta hasn't enabled the MCP for that account.

## Check
Ask Claude: "Show my ad accounts and whether the Ads MCP is enabled for them."
Expected: a list with the field `is_ads_mcp_enabled`, and `true` for the account you need.
Then: "Show the Instagram accounts available for ads in account <ID>." Expected: each Instagram with the `page_id` of its page.
Don't rely on `ads_get_ad_account_pages`. It lists only pages that have already been advertised, so it's empty for a new account.

## What this gives Claude
Section 4 of the map (modules 40-49).

## Safety and limits
- The connector inherits all permissions of your Facebook user, including other portfolios. Limit it by choosing portfolios in step 4 and rules in step 7.
- The Meta Ads MCP currently works in draft mode: everything new appears as a draft in Ads Manager and spends nothing. But publishing a draft makes the campaign **active** at once, with no pause in between. Only a person publishes, or Claude after their "yes" (modules 03, 41).
- A personal ad account outside a portfolio is visible too (its business field is empty) if you have access to it. In our test such an account got the Ads MCP earlier than one inside a portfolio.
- The error tool sees setup errors but not review rejections or account restrictions.
- It's a beta with a gradual rollout, so tools and available accounts may differ.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| `is_ads_mcp_enabled: false`, "Ads MCP is gradually being rolled out" | Meta hasn't enabled it for this account | You can't speed it up. Use your own connector (module 26), check weekly and switch once it's `true` |
| The account isn't in the list | The portfolio wasn't chosen in step 4, or no permissions | Disconnect and connect again, module 11, step 10 |
| The account isn't under "MCP server for ads" | The portfolio doesn't have the feature yet | Same as the first row |
| No data after connecting | Beta | Try later, ask Claude which tools it has |
| `has_payment_method: false` | No payment method | Module 11, step 7 |

## Add to your setup record
"Ads MCP in Claude" status, date, who connected it, which accounts have `is_ads_mcp_enabled: true`.
