#!/bin/bash
# Stops and removes the autopost timer. Calendar and logs stay.
LABEL="com.agency.autopost"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
echo "Removed $LABEL"
