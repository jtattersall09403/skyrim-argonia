#!/usr/bin/env bash
# Every 2 minutes (argonia-watchdog.timer): if no Claude Code process is alive and no clean-stop marker is set,
# the work died without a reboot (2026-10-29: two OOM kills took the whole tmux scope), so start as at boot.
set -euo pipefail
STATE="$HOME/.argonia/state"
"$(dirname "$0")/../../tooling/session_tidy.sh" >/dev/null || true   # close dead windows: no Claude, no client
# While Claude runs, the handover is kept at most 10 minutes old, so a death or an idle stop loses nothing it holds.
if pgrep -u "$(id -u)" -f '(^|/)claude( |$)' >/dev/null; then
  python3 -I "$(dirname "$0")/../../tooling/handover.py" write --if-older 10 >/dev/null 2>&1 || true
  exit 0
fi
[ -f "$STATE/clean-stop" ] && exit 0
tmux kill-session -t argonia 2>/dev/null || true
logger -t argonia-watchdog "no claude process and no clean-stop marker: resuming"
printf '%s watchdog\n' "$(date -u +%FT%TZ)" >> "$STATE/boots.log"
exec "$(dirname "$0")/resume.sh"
