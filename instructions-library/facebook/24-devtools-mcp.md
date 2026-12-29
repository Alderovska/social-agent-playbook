---
module: 24-devtools-mcp
status: draft
time: ~10 min
who: whoever sets up the app (module 21)
---

# 24. Meta Social Technologies MCP (optional)

## Why
Meta's official MCP for developers: app status, permissions, webhooks, API health and documentation search. It helps Claude work out by itself why the posts connector isn't working. It gives no access to pages or ads.

## Steps
1. Claude → Customize → Connectors → "+" → Add custom connector.
2. Name: `Meta Devtools`. URL: `https://mcp.facebook.com/devtools` → Add → Connect → Facebook login.
3. If Claude asks for a Client ID, enter the App ID from module 21.
4. Set tools that change app settings to Needs approval.

## Check
"Check the status of my app <name from the setup record>: mode, use cases, permissions."

## Limits
Claude's free plan allows only one custom connector. In that case skip this module.

## Add to your setup record
"Devtools MCP" status.
