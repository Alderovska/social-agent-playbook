#!/bin/bash
# Installs the linkedin-organic MCP server for the current macOS user and registers it
# in Claude Code (user scope) and in the Claude desktop app.
# Usage: ./install.sh <path-to-tokens-file> [default-account]
#   e.g. ./install.sh ~/.config/linkedin/linkedin-tokens.env main
# Tokens are NOT copied anywhere: the server reads the file at start.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
TOKENS="${1:?Usage: ./install.sh <tokens-file> [default-account]}"
TOKENS="${TOKENS/#\~/$HOME}"
DEFAULT_ACC="${2:-}"
NAME="${MCP_NAME:-linkedin-organic}"
DEST="$HOME/.local/share/linkedin-organic-mcp"
PY="$(command -v python3 || echo /usr/bin/python3)"

[ -f "$TOKENS" ] || { echo "Tokens file not found: $TOKENS"; exit 1; }
chmod 600 "$TOKENS"
"$PY" -c 'import sys; assert sys.version_info >= (3, 9)' || { echo "Python 3.9+ needed (xcode-select --install)"; exit 1; }

mkdir -p "$DEST"
cp "$SRC/server.py" "$SRC/linkedin_graph.py" "$SRC/selftest.py" "$SRC/get_token.py" "$DEST/"
echo "Installed to $DEST"

# Claude Code (if the CLI is installed)
if command -v claude >/dev/null 2>&1; then
  claude mcp remove --scope user "$NAME" >/dev/null 2>&1 || true
  ENVARGS=(-e "LINKEDIN_TOKENS_FILE=$TOKENS")
  [ -n "$DEFAULT_ACC" ] && ENVARGS+=(-e "LINKEDIN_DEFAULT_ACCOUNT=$DEFAULT_ACC")
  claude mcp add "$NAME" --scope user "${ENVARGS[@]}" -- "$PY" "$DEST/server.py"
  echo "Registered in Claude Code as '$NAME' (user scope)."
else
  echo "Claude Code CLI not found: skipped."
fi

# Claude desktop app
CFG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"
if [ -d "$(dirname "$CFG")" ]; then
  [ -f "$CFG" ] && cp "$CFG" "$CFG.bak-$(date +%Y%m%d%H%M%S)"
  "$PY" - "$CFG" "$NAME" "$PY" "$DEST/server.py" "$TOKENS" "$DEFAULT_ACC" <<'PYEOF'
import json, os, sys
cfg, name, py, server, tokens, default = sys.argv[1:7]
data = {}
if os.path.exists(cfg):
    with open(cfg) as f:
        data = json.load(f)
env = {"LINKEDIN_TOKENS_FILE": tokens}
if default:
    env["LINKEDIN_DEFAULT_ACCOUNT"] = default
data.setdefault("mcpServers", {})[name] = {"command": py, "args": [server], "env": env}
with open(cfg, "w") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
PYEOF
  echo "Registered in Claude desktop app (restart the app to load it)."
fi
echo "Test (reads only, safe): LINKEDIN_TOKENS_FILE=$TOKENS $PY $DEST/selftest.py --reads-only"
echo "Full test (creates and deletes one REAL public post for a few seconds): add --account <key>, drop --reads-only."
