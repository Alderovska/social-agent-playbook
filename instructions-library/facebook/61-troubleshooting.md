---
module: 61-troubleshooting
status: draft (collected from errors we met while testing, 12.2026)
time: when needed
who: you, or a developer who helps you
---

# 61. Troubleshooting

## Why
When Claude says "I can't" or returns a Meta error, look here to see what broke and which module fixes it.

## First: a quick diagnosis (5 min)
Ask Claude one by one:
1. "Which Meta tools do you have?" None → the problem is in Claude (section A).
2. "Show my ad accounts and `is_ads_mcp_enabled`." An error → Ads MCP (section B).
3. "Check the posts connection" (`meta_check_connection`). An error → tokens or the app (section C).
4. Compare with the same thing in Meta's interface (Ads Manager, Business Suite). If it's missing there too, the problem is access in Meta (section D), not Claude.

## A. Claude doesn't see the tools
| Symptom | Cause | What to do |
|---|---|---|
| The connector isn't in the chat | It's off in this chat | "+" → Connectors → turn it on (20, step 6) |
| The connector is "Disconnected" or asks for a login | The Facebook session ended | Customize → Connectors → Connect again |
| No tools for posts | The Claude app wasn't restarted after installation | Cmd+Q and open again (23) |
| The tools are in Claude Code but not in the app, or the other way round | Registered in only one place | `install.sh` from module 23 registers both |
| A scheduled task can't see the posts connector | The connector is local, the task runs in the cloud | "Require this computer" (50) |

## B. Ads (Meta Ads MCP)
| Symptom | Cause | What to do |
|---|---|---|
| The account is listed with `is_ads_mcp_enabled: false`, "gradually being rolled out" | Meta hasn't opened the Ads MCP for it | Use module 26 for now, or an account that shows `true` |
| The account isn't in the list | No permissions, or the portfolio wasn't chosen when connecting | Permissions in People (60), then Disconnect → Connect and choose the portfolio (20, step 4) |
| The action isn't allowed | It's switched off in Settings → "MCP server for ads" | That's intended (03). Only the owner should change it |
| The campaign was "created" but doesn't run | The Ads MCP creates **drafts** (DRAFT) | A person checks and publishes it in Ads Manager (41) |
| An ad was rejected and Claude doesn't see why | The error tool doesn't see ad review | Account Quality / Ads Manager by hand (40) |
| A payment error | No payment method, or a debt | Billing in the ad account (40) |

## C. Posts (Meta app + tokens)
| Code / symptom | Cause | What to do |
|---|---|---|
| **190** `Invalid OAuth access token` / `Session has expired` | The token expired or was revoked, or the person changed the password or lost access | A new token (22), replace it in the file |
| The token never expires, but data can't be read | About 90 days of **data access** are over (option B) | Go through option B again or switch to A |
| **10** / **200** `Permission denied`, `requires ... permission` | The token lacks a permission | Add it in the app (21) and generate the token again with all permissions ticked |
| **100** `must be a valid insights metric` | Meta retired the metric | The list of working metrics (33), module 62 |
| `Object does not exist` after deletion | The object really is deleted | Normal |
| **4** / **17** / **32** `rate limit` | Too many requests | Wait an hour, run tasks less often (50) |
| **9007** / Instagram container `ERROR` / **2207076** | The media isn't ready, or the format is wrong | Wait for `FINISHED`; JPEG 4:5-1.91:1; for Reels an ordinary public MP4 (30) |
| **324** / **9004** | Meta couldn't download the image from the link | Another public link or a local file (52) |
| Instagram: `content_publishing_limit` | More than 100 posts in 24 hours | Wait |
| `me/accounts` is empty | No pages were chosen in the Facebook window | Generate the token again (22, option B, step 3) |
| Instagram isn't linked to the page | It's a personal account, or the link was lost (often after moving the page between portfolios) | A professional account, link Instagram to the page (11) |

## D. Access and the portfolio
| Symptom | Cause | What to do |
|---|---|---|
| The page or Instagram isn't visible anywhere | It's in another portfolio or on a personal profile | Request access or move it (11) |
| A person can't be added | They have no 2FA, and it's required for everyone | They turn on 2FA (13) |
| The portfolio is restricted | A policy violation or unverified details | Security Center, business verification (13) |
| No System users tab | You aren't an admin | Log in as an admin (12) |

## E. Calendar posting (module 52)
| Symptom | Cause | What to do |
|---|---|---|
| `logs/autopost.log` has had no entries for a long time | Normal: in `live` mode it logs only when a row is due | Check `ls -la logs/.lock` (updated every 5 minutes) and `launchctl list \| grep autopost` |
| A row is `missed` | The Mac was asleep or off longer than `MAX_LATE_MINUTES` | A new time + `approved` |
| A row is `error`, code 190 | The token was revoked (for example after a password change) | Module 22, a new token in the file |

## How to ask for help
Collect what you asked Claude, the exact error text (code, `error_subcode`, `fbtrace_id`), the time, the module and the step. **No tokens.** For app errors, Meta Social Technologies MCP (24) or the Meta Business Help Center can help.

## Check
After a fix, repeat the matching rows of module 25 and update the status in your setup record.

## Add to your setup record
Date and nature of the failure, what you fixed, when the token has to be renewed next.
