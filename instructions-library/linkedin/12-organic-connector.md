---
module: 12-organic-connector
status: done on a real account (December 2026)
time: ~10 min
who: profile owner
---

# 12. The `linkedin-organic` connector for Claude

## Why
This registers the MCP server from `automations/linkedin-organic-mcp/` in Claude Code, the Claude app, or both, so Claude can use the `linkedin_*` tools.

## Requirements
Module 11 is done, and the token file exists with permissions 600.

## Steps
1. In the terminal:
   ```
   cd automations/linkedin-organic-mcp
   bash install.sh ~/.config/linkedin/linkedin-tokens.env main
   ```
2. Restart your Claude Code session or quit and reopen the Claude desktop app.

## Check
```
LINKEDIN_TOKENS_FILE=~/.config/linkedin/linkedin-tokens.env python3 \
  ~/.local/share/linkedin-organic-mcp/selftest.py --account main --reads-only
```
You should see `OK whoami: ...`, `OK check_connection: ...` and `passed N, failed 0` at the end. If you see `FAIL`, go to module 61.

## What this gives Claude
Six tools: whoami, connection check, read one post, upload an image, create a post, delete a post. Their limits are in the connector's `README.md` and in module 02.

## Safety and limits
- `install.sh` doesn't copy your token file. It only writes the path into Claude's settings.
- `uninstall.sh` removes the connector and the code in `~/.local/share/linkedin-organic-mcp`. It leaves the token file alone.

## Common errors
| Error | Cause | What to do |
|---|---|---|
| `claude: command not found` during install.sh | Claude Code CLI isn't installed | The script skips it and registers only the Claude app. Fine if you don't use the CLI |
| selftest: `FAIL whoami` with 401 | The token expired or is wrong | Repeat module 11 |
| selftest: `FAIL whoami` with 403 | A product is missing (module 10) | Check Products in LinkedIn Developer |

## Add to your setup record
Install date and the selftest result (date, passed/failed).
