#!/usr/bin/env bash
# Close dead Claude windows so tmux windows and sessions never build up. A window is dead when no Claude Code process
# runs under its pane AND no client is attached to its session (a person may be using a shell there). A window with a
# live Claude is never touched, whatever its age. A session left with no windows ends with them.
# Run by the watchdog (every 2 min) and by resume.sh before it starts Claude.
#   session_tidy.sh [--dry]      TMUX_SOCKET=<name> uses another tmux server (tests)
set -uo pipefail
DRY=0; [ "${1:-}" = "--dry" ] && DRY=1
T=(tmux); [ -n "${TMUX_SOCKET:-}" ] && T=(tmux -L "$TMUX_SOCKET")
has_claude() {  # a claude process at or under pid $1
  local p
  for p in $1 $(pgrep -P "$1" 2>/dev/null); do
    ps -o args= -p "$p" 2>/dev/null | grep -qE '(^|/)claude( |$)' && return 0
    [ "$p" != "$1" ] && has_claude "$p" && return 0
  done
  return 1
}
"${T[@]}" list-windows -a -F '#{session_name}:#{window_index} #{session_attached} #{pane_pid}' 2>/dev/null |
while read -r win attached pid; do
  [ "$attached" -gt 0 ] && continue
  has_claude "$pid" && continue
  echo "dead window: $win (no claude, no client)"
  [ $DRY = 1 ] || "${T[@]}" kill-window -t "$win" 2>/dev/null
done
exit 0
