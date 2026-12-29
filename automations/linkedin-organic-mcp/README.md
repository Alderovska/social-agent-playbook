# linkedin-organic: MCP connector for a personal LinkedIn profile

The LinkedIn counterpart of `automations/meta-organic-mcp/`. It publishes posts on your **personal profile** (not a company page) through LinkedIn's official Posts API ("Share on LinkedIn").

**Status: partly tested on one account (December 2026).** whoami, the connection check and text posts work. `linkedin_get_post` returns 403. Images, link cards and deleting are not tested. Because of the 403, the full `selftest.py` shows FAIL at "get after create". After running it, look at your profile to make sure the test post is really gone.

## The main difference from the Facebook connector

By default `meta-organic` creates an **unpublished** post or an invisible container, so a test risks nothing. **LinkedIn has no such state.** Its Posts API either creates nothing or publishes at once. So:
- without `confirm=true`, no write tool creates anything on LinkedIn (a pure dry run, no hidden draft)
- with `confirm=true`, the post is visible to everyone right away, or to your connections if `visibility=CONNECTIONS`
- you can delete it (`linkedin_delete_post`), but it was public for a moment

## Tools (6)
| Tool | What it does | Writes? |
|---|---|---|
| `linkedin_whoami` | Person URN and name from the token (OpenID userinfo) | no |
| `linkedin_check_connection` | Token validity, expiry and scopes (needs client id and secret in the file) | no |
| `linkedin_get_post` | One of your posts by URN. **Returns 403 on a self-serve app** | no |
| `linkedin_upload_image` | Upload an image (file or public URL) for a post | yes (not public) |
| `linkedin_create_post` | Create a post: text, image or link card | yes |
| `linkedin_delete_post` | Delete your own post by URN | yes (can't be undone) |

**Missing on purpose:** a list of your posts and analytics. LinkedIn requires the Community Management API for that, which is partner access approved by hand. Details: `instructions-library/linkedin/62-limits-and-api-changes.md`.

## Requirements
- A LinkedIn Developer app with "Sign In with LinkedIn using OpenID Connect" and "Share on LinkedIn" (module 10).
- A token from `get_token.py` (module 11) in `~/.config/<you>/linkedin-tokens.env`, permissions 600.
- A Mac with Python 3.9+.

## Install
```
cd automations/linkedin-organic-mcp
bash install.sh ~/.config/<you>/linkedin-tokens.env main
```
Restart the Claude app or start a new Claude Code session.

## Check
```
LINKEDIN_TOKENS_FILE=~/.config/<you>/linkedin-tokens.env python3 \
  ~/.local/share/linkedin-organic-mcp/selftest.py --account main --reads-only
```
This is safe: it only reads and does a dry run. The full test (without `--reads-only`) publishes a real post and deletes it right away. Read the warning in `selftest.py` first.

Step by step: `instructions-library/linkedin/00-map.md`.
