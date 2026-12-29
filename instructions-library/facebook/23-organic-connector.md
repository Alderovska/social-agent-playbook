---
module: 23-organic-connector
status: tested on a real account 2026-12-04 (reading, drafts, scheduling, Stories, carousel, Reels, replying to a comment)
time: ~15 min
who: you (installation needs the Mac where the token file is)
---

# 23. Posts connector for Claude: the `meta-organic` server

## Why
Meta's official MCP (module 20) works only with ads. For posts, comments and stats on your page and Instagram, this repository has its own MCP server, `meta-organic`. Once installed, it gives Claude ready-made tools, so Claude doesn't have to build Graph API requests itself.

## Requirements
- Modules 21-22 are done: you have a Meta app and the token file `~/.config/<company>/meta-tokens.env` (permissions 600).
- A Mac with Python 3.9+ (macOS has it; if not, `xcode-select --install`).
- Claude Code and/or the Claude desktop app.
- The server code: the folder `automations/meta-organic-mcp/` in this repository (it contains **no** tokens).

## What it can do (13 tools)
| Tool | What it does | Writes? |
|---|---|---|
| `meta_list_accounts` | Pages and linked Instagram accounts from the token file | no |
| `meta_check_connection` | Token type, lifetime, permissions, Instagram publishing limit | no |
| `meta_list_posts` | Page posts (scheduled ones too) or Instagram posts | no |
| `meta_get_object` | One post, comment or container by id | no |
| `meta_list_comments` | Comments under a Facebook or Instagram post, with replies | no |
| `meta_page_insights` | Page stats (the working metrics from module 33) | no |
| `meta_ig_insights` | Instagram stats for up to 30 days, plus followers | no |
| `meta_post_insights` | Stats for one Facebook or Instagram post | no |
| `meta_fb_create_post` | Facebook post: text, link or photo. Modes: `unpublished` (default), `schedule`, `publish` | yes |
| `meta_fb_delete` | Delete a Facebook post or photo | yes |
| `meta_ig_publish` | Instagram: photo, Stories, carousel (`media_type=CAROUSEL`, 2-10 `media_urls`), Reels (`media_url`, or `media_file` with the path to an MP4/MOV on this computer, up to 1 GB). Without `confirm` it only makes an invisible container, with `confirm` it publishes | yes |
| `meta_reply_comment` | Reply to a Facebook or Instagram comment | yes |
| `meta_hide_comment` | Hide or show a comment | yes |

**Safeguard.** Without `confirm=true`, every tool that writes only shows what it would do (a dry run). Claude has to show you the text, image and time, get your "yes", and only then repeat the call with `confirm=true`. A Facebook post is created **unpublished** by default, so nobody sees it.

## Steps
1. Copy the `meta-organic-mcp` folder to your Mac, for example to `~/Sites/meta-organic-mcp`.
2. Check the token file. Variable names must look like `META_PAGE_TOKEN_<KEY>` (for example `META_PAGE_TOKEN_BRAND`). Page and Instagram IDs are optional, the server finds them itself. Also optional: `META_GRAPH_VERSION=v23.0`.
3. In Terminal:
   ```
   cd ~/Sites/meta-organic-mcp
   bash install.sh ~/.config/<company>/meta-tokens.env <default-key>
   ```
   The script copies the server to `~/.local/share/meta-organic-mcp` and registers it in Claude Code (`claude mcp add`, user level) and in the Claude app (`claude_desktop_config.json`, the old version is kept as `.bak-...`). Tokens aren't copied anywhere, the server reads the file when it starts.
4. Restart the Claude app (Cmd+Q and open again) or start a new Claude Code session.
5. Several brands on one Mac: a separate token file and a separate name:
   `MCP_NAME=meta-organic-<brand> bash install.sh ~/.config/<brand>/meta-tokens.env`
   Or one file with several `META_PAGE_TOKEN_<KEY>` lines. Claude then passes `account`.

## Check
1. Terminal (safe, nothing becomes public):
   ```
   META_TOKENS_FILE=~/.config/<company>/meta-tokens.env python3 ~/.local/share/meta-organic-mcp/selftest.py --account <key>
   ```
   The test reads posts, comments and stats, creates an **unpublished** Facebook post, checks `is_published: false` and deletes it, and creates an Instagram container without publishing it (it disappears within 24 hours). Expected: `failed 0`. For reading only, add `--reads-only`.
2. In Claude: "Show my Meta pages" → `meta_list_accounts` returns the page and Instagram.
3. "Create a post 'Test' on the page" → Claude shows a dry run and asks for permission. Nothing is created without your "yes".

## What this gives Claude
Reading posts, comments and stats, preparing post drafts, scheduling Facebook posts (10 minutes to 30 days ahead), and, after your confirmation, publishing on Facebook and Instagram and replying to comments.

## Safety and limits
- Tokens stay in `~/.config/<company>/meta-tokens.env` (600). The server sends them only in the `Authorization` header, never returns them to Claude and cuts them out of error texts. One exception: `meta_check_connection` sends the token to Meta as a `debug_token` parameter, because the API requires it (HTTPS to graph.facebook.com only).
- Publishing on Instagram can't be undone: an Instagram post can't be deleted through the API.
- Images need a public link (JPEG for Instagram). Video needs a public link or, for Reels, a local file.
- Tested on a real account: Stories, a carousel (including a video from a file), Reels from a link and from a local file, scheduling a Facebook post, replying to a comment. A link to a video on Instagram itself doesn't work for Reels (error 2207076). Use a public MP4 link or `media_file`.
- The server doesn't read messages (Messenger, Direct), see module 32.
- Calendar posting is a separate script, `automations/autopost`. It can use this server's `meta_graph.py`.

## If Meta releases an official MCP for posts
1. Connect it as in module 20 and run module 25 on it.
2. Compare the tools: publishing, scheduling, comments, stats. Keep `meta-organic` for whatever is missing.
3. When everything is covered, run `bash uninstall.sh` (removes the server from Claude Code and the Claude app, leaves the token file alone). Delete the tokens if nothing else needs them and update your setup record.
4. Don't keep both connectors on for the same actions.

## Common errors
| Symptom | Cause | What to do |
|---|---|---|
| "No accounts configured" | Wrong file path or no `META_PAGE_TOKEN_*` | Check the path you gave `install.sh` and the variable names |
| "Several accounts configured, pass account" | Several pages and no default key | Tell Claude which page, or reinstall with the second argument |
| The tools aren't in Claude | The app wasn't restarted | Cmd+Q and open again, `claude mcp list` |
| "Python 3.9+ needed" | Old Python | `xcode-select --install` |
| Error 190 / "Session has expired" | The token is invalid, or 90 days of data access are over | Module 22, update the file |
| "must be a valid insights metric" | Meta retired the metric | Module 33 |
| "scheduled_time must be between..." | Less than 10 minutes or more than 30 days ahead | Another time, with a time zone |
| Instagram container `ERROR` | Image format | JPEG, from 4:5 to 1.91:1 |

## Add to your setup record
Where it's installed (which Mac, whose), server name (`meta-organic` or `meta-organic-<brand>`), account keys, selftest date and result.
