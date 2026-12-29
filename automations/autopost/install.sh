#!/bin/bash
# Installs the timer (launchd) that runs autopost.py every 5 minutes.
# Safe: settings.env starts in MODE=dry-run, so nothing is published until you switch to live.
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="com.agency.autopost"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PY="/usr/bin/python3"
"$PY" -c 'import zoneinfo' || { echo "Python 3.9+ needed (xcode-select --install)"; exit 1; }
mkdir -p "$DIR/logs" "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array>
    <string>$PY</string><string>$DIR/autopost.py</string><string>run</string>
  </array>
  <key>StartInterval</key><integer>300</integer>
  <key>RunAtLoad</key><true/>
  <key>StandardOutPath</key><string>$DIR/logs/launchd.out.log</string>
  <key>StandardErrorPath</key><string>$DIR/logs/launchd.err.log</string>
</dict></plist>
PL
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Installed $LABEL (every 5 min). Mode: $(grep '^MODE=' "$DIR/settings.env")"
echo "Log: $DIR/logs/autopost.log"
