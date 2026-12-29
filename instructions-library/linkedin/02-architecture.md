---
module: 02-architecture
status: draft (not tested)
time: ~5 min read
who: everyone
---

# 02. How Claude connects to LinkedIn

## Why
To see what this connector covers and, more importantly, what it **doesn't**, so you don't expect things LinkedIn's self-serve API doesn't offer.

## Two layers
1. **A LinkedIn Developer app.** You register it at developers.linkedin.com. It gives you a `client_id`, a `client_secret` and products (scopes). Without it there is no OAuth login (module 10).
2. **LinkedIn's REST API through our own connector.** LinkedIn has no official MCP server, so Claude talks to it through a small local server called `linkedin-organic` (module 12).

## What covers what
| Task | Connection | Module |
|---|---|---|
| Publish a text post on a personal profile | `linkedin-organic` (Posts API) | 12, 20 |
| Post with an image | `linkedin-organic` (Images API + Posts API) | 12, 20 |
| Post with a link card | `linkedin-organic` | 12, 20 |
| Delete your own post | `linkedin-organic` | 12 |
| Who am I (name, person URN) | `linkedin-organic` (OpenID userinfo) | 12 |
| **List my posts for a period** | **not available** self-serve | 62 |
| Post analytics (views, engagement) | **not available** through the API; use the Export file | 33, 62 |
| Board, ideas, drafts | Notion and scheduled tasks, no LinkedIn connector | 22 |
| **Comments under posts** | **not available** self-serve | 62 |
| Company page (organization) | not in this version | - |

## Good to know
- LinkedIn doesn't publish an official MCP server (we searched the LinkedIn Developer docs in 12.2026). If that changes, update this table and module 62.
- The connector can do only what the **Share on LinkedIn** product allows. That is the lowest access level: self-serve, no manual approval. Analytics, post lists, company pages and comments need partner status from LinkedIn. More code won't get you there.
