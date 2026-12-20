#!/bin/bash

# Start Flask if it's not already running
if ! lsof -i :8080 > /dev/null 2>&1; then
  cd "/Users/jamesbolton/Claude Code/Dashboard Project"
  source venv/bin/activate
  nohup python app.py > /tmp/dashboard.log 2>&1 &
  sleep 3
fi

# Wake the Render server (free tier sleeps) and wait until it responds
for i in $(seq 1 20); do
  curl -s -o /dev/null -m 10 --fail https://dashboard-pgc5.onrender.com && break
  sleep 3
done

# Focus existing tab or open a new one
osascript <<'EOF'
tell application "Google Chrome"
  set dashURL to "https://dashboard-pgc5.onrender.com"
  set found to false
  repeat with w in windows
    repeat with t in tabs of w
      if URL of t starts with dashURL then
        set active tab index of w to tab index of t
        set index of w to 1
        activate
        set found to true
        exit repeat
      end if
    end repeat
    if found then exit repeat
  end repeat
  if not found then
    if (count windows) = 0 then
      make new window
    end if
    tell front window to make new tab with properties {URL:dashURL}
    activate
  end if
end tell
EOF
