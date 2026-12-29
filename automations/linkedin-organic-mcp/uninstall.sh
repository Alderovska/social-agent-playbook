#!/bin/bash
# Removes linkedin-organic from Claude Code and the Claude desktop app. Tokens file is left untouched.
NAME="${MCP_NAME:-linkedin-organic}"
command -v claude >/dev/null 2>&1 && claude mcp remove --scope user "$NAME" || true
CFG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
[ -f "$CFG" ] && /usr/bin/python3 - "$CFG" "$NAME" <<'PYEOF'
import json, sys
cfg, name = sys.argv[1:3]
d = json.load(open(cfg)); d.get("mcpServers", {}).pop(name, None)
json.dump(d, open(cfg, "w"), indent=2, ensure_ascii=False)
PYEOF
rm -rf "$HOME/.local/share/linkedin-organic-mcp"
echo "Removed $NAME."
