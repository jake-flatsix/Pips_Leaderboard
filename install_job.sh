#!/bin/bash
# Install (or reinstall) the launchd agent that runs refresh.sh daily.
# Runs at login and at 06:30, 12:30 and 18:30; if the Mac was asleep, launchd runs it on wake.
# Uninstall: launchctl bootout gui/$(id -u)/com.pips-leaderboard.refresh && rm <plist>
set -euo pipefail
label=com.pips-leaderboard.refresh
dir="$(cd "$(dirname "$0")" && pwd)"
plist="$HOME/Library/LaunchAgents/$label.plist"
log="$HOME/Library/Logs/pips-leaderboard.log"

cat > "$plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$label</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$dir/refresh.sh</string></array>
  <key>RunAtLoad</key><true/>
  <key>StartCalendarInterval</key>
  <array>
    <dict><key>Hour</key><integer>6</integer><key>Minute</key><integer>30</integer></dict>
    <dict><key>Hour</key><integer>12</integer><key>Minute</key><integer>30</integer></dict>
    <dict><key>Hour</key><integer>18</integer><key>Minute</key><integer>30</integer></dict>
  </array>
  <key>StandardOutPath</key><string>$log</string>
  <key>StandardErrorPath</key><string>$log</string>
</dict>
</plist>
PLIST
launchctl bootout "gui/$(id -u)/$label" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$plist"
echo "Installed $label (log: $log)"
