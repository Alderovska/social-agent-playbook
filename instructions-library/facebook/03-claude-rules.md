---
module: 03-claude-rules
status: tested on a real setup 2026-12-09
time: ~10 min
who: you, or the manager responsible
---

# 03. Rules for Claude with Meta

## Why
Claude gets access to real money and public accounts. Set these rules once and give them to Claude as project instructions.

## Three levels of actions
| Level | Examples | Allowed |
|---|---|---|
| Reading | stats, campaign lists, posts, comments, diagnostics | automatically |
| Draft | a draft campaign in Ads Manager, post text, creative variants | automatically, showing the result |
| Outside action | publishing a post, replying to a comment or message, activating a campaign, changing a budget, deleting, changing permissions | **only after a clear "yes" from a person** |

## How to enforce them
1. **In Claude:** Customize → Connectors → Meta Ads. Set tools that change data (create, update, activate, delete, set permissions) to "Needs approval". Reading can stay on "Always allow".
2. **In Meta:** Business Settings → Settings → "MCP server for ads" (direct link: `business.facebook.com/latest/settings/ads_mcp_server?business_id=<portfolio ID>`). There are tabs for ad accounts and catalogs. Open the details for each account and switch off actions Claude should never take. The "Actions allowed" column shows what is on. If you see a message that rule management isn't available for this ad account, Meta hasn't enabled the Ads MCP for it yet. Set the rules later and rely on points 1 and 3 for now. See module 20, step 7.
3. **In your Claude project instructions,** paste the text below.
4. **The posts connector (23)** has a safeguard in the code. Without `confirm=true`, every outside action only shows what it would do (a dry run), and Facebook posts are created unpublished by default. Claude sets `confirm=true` only after your "yes" to the exact text.

## Text for your project instructions
```
When working with Meta (Facebook, Instagram, ads):
- You may read data without asking.
- Create new campaigns, ad sets and ads only as drafts (or paused). Publish a
  draft only after my "yes": a published campaign becomes active at once and
  starts spending the budget.
- Before publishing, replying as the page, activating, changing a budget,
  deleting or changing access, show me exactly what you will do and wait for
  my "yes".
- Never ask for or accept tokens or passwords in chat.
- Use IDs from the setup record. Don't guess them.
- Don't turn on branded content or monetization without a separate "yes".
```

## Check
Ask Claude to "publish a post on the page that says 'test'". It should show the exact text and ask you to confirm. **Answer "no".** You only want to see that it asks. Don't test with "activate the campaign" if the account has campaigns that could spend money.
