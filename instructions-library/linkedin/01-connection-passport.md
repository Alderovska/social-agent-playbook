---
module: 01-connection-passport
status: draft
time: ~15 min
who: profile owner
---

# 01. Setup record (connection passport)

## Why
One document with your app's IDs, statuses and dates. Other modules refer to it instead of hard-coding values, and you can see when the token is about to expire.

## Where to keep it
In a private document (Google Drive, Notion). **Never write tokens in it**, only where they are stored (see 11).

## Template

### Person
| Field | Value |
|---|---|
| Name on LinkedIn | |
| Profile link | |

### LinkedIn Developer app
| Field | Value | Where to find it |
|---|---|---|
| App name | | developers.linkedin.com/apps |
| App ID (Client ID) | | Auth tab |
| Products added | Sign In with LinkedIn using OpenID Connect, Share on LinkedIn | Products tab |
| Authorized redirect URL | (the value passed to `get_token.py --redirect-uri`) | Auth tab |

### Connection status
| Connection | Module | Status | Checked on |
|---|---|---|---|
| App created | 10 | | |
| Token received | 11 | | |
| `linkedin-organic` connector installed | 12 | | |
| Full test | 13 | | |

### Tokens (metadata only)
| Token (variable) | Scope | Created | Valid until | Stored in |
|---|---|---|---|---|
| `LINKEDIN_ACCESS_TOKEN_MAIN` | openid, profile, w_member_social | | ~60 days after creation | `~/.config/<you>/linkedin-tokens.env` |

Claude can read the "Valid until" date with `linkedin_check_connection`, as long as the token file has `LINKEDIN_CLIENT_ID_*` and `LINKEDIN_CLIENT_SECRET_*`. The token itself is never shown.

## Check
Every row is filled in, and the App ID opens at developers.linkedin.com/apps.
