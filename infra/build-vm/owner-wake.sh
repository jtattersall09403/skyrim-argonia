#!/usr/bin/env bash
# Every 2 minutes (argonia-owner-wake.timer): an owner comment nobody has read wakes the agent, whatever it armed.
# 2026-11-02: the owner's reply on #37 sat 50 minutes because the session's 30-minute reply watcher (a Monitor)
# had lapsed at the hand-over and nothing else on the build VM reads GitHub while a session is alive.
#   claude alive   the wake prompt is typed into the tmux session's first window (queued behind a running turn)
#   none           resume.sh (its own rules: resume, or wake when the clean-stop marker is set and the owner wrote)
# One wake per comment: the newest unread comment's time is kept in state/owner-wake-sent.
#   owner-wake.sh --dry   print what it would do, send nothing
set -euo pipefail
DRY=0; [ "${1:-}" = "--dry" ] && DRY=1
REPO="${OWNER_WAKE_REPO:-$HOME/skyrim-argonia}"; STATE="${OWNER_WAKE_STATE:-$HOME/.argonia/state}"
JOBS="${JOBS_DIR:-$HOME/.argonia/jobs}"; INBOX="${OWNER_WAKE_INBOX:-python3 -I tooling/owner_inbox.py --unread --peek}"
export PATH="$HOME/.local/bin:$PATH"
cd "$REPO"
# Two things wake, nothing else: a new comment or issue of the owner's own (owner_inbox.py: his login, not our posts,
# not an edit, not a bot), and the end of a job chain that asked for a wake when it was started (agent-wake.sh: a
# "job <name>:" line in state/agent-wake-pending), unless a session is waiting on that job in the foreground
# (job_guard.sh wait marks <name>.waited). Every other notice is in state/notices.jsonl, read by the tick.
line=$($INBOX 2>/dev/null | grep -E '^--- ' | sort -t'(' -k2 | tail -1 || true)
latest=$(printf '%s' "$line" | grep -oE '\(20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9:]{8}Z\)' | tr -d '()' || true)
why=$(printf '%s' "$line" | grep -oE 'https://[^ ]+' | tail -1 || true)
kind=owner
pl=$(grep -E '^20[0-9-]{8}T[0-9:]{8}Z job [^ :]+:' "$STATE/agent-wake-pending" 2>/dev/null | tail -1 || true)
if [ -n "$pl" ]; then
  pt=${pl:0:20}; job=$(printf '%s' "$pl" | sed -E 's/^[^ ]+ job ([^ :]+):.*/\1/')
  w="$JOBS/$job.waited"
  if [ -f "$w" ] && [ $(( $(date +%s) - $(stat -c %Y "$w") )) -lt 300 ]; then
    : # a session waits on it in the foreground: it sees the end itself
  elif [ "$pt" \> "$latest" ]; then latest=$pt; why="job ${pl#* job }"; kind=job; fi
fi
sent=$(cat "$STATE/owner-wake-sent" 2>/dev/null || echo "")
if [ -z "$latest" ] || [ ! "$latest" \> "$sent" ]; then [ $DRY = 1 ] && echo "nothing new (latest '$latest', sent '$sent')"; exit 0; fi
# a job's end, to a live session, is one line to act on; the start-up block goes with an owner's comment, and to a
# fresh session (resume.sh), which needs it
prompt="Woken by: $why. $(tr '\n' ' ' < infra/build-vm/prompts/wake.md)"
[ "${kind:-}" = job ] && prompt="Woken by: $why. (state/agent-wake-pending holds it; delete the file once read.)"
[ $DRY = 1 ] && { echo "would wake: $why"; [ -n "${OWNER_WAKE_SHOW_PROMPT:-}" ] && echo "prompt: $prompt"; exit 0; }
if pgrep -u "$(id -u)" -f '(^|/)claude( |$)' >/dev/null && tmux has-session -t argonia 2>/dev/null; then
  what="wake prompt typed into tmux argonia:0"
  if [ $DRY = 0 ]; then
    tmux send-keys -t argonia:0 -l "$prompt"; tmux send-keys -t argonia:0 Enter
  fi
else
  what="no Claude Code: resume.sh"
  [ $DRY = 0 ] && "$REPO/infra/build-vm/resume.sh"
fi
[ $DRY = 0 ] && echo "$latest" > "$STATE/owner-wake-sent"
logger -t argonia-owner-wake "$why ($latest): $what"
echo "$why ($latest): $what"
