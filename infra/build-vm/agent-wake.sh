#!/usr/bin/env bash
# The one wake a job may ask for: a background chain started with a wake asked of it calls this at its end, good or
# bad, with its job name. The line in state/agent-wake-pending wakes the session (owner-wake.sh), unless a session is
# waiting on that job in the foreground (job_guard.sh wait). Any other notice (level_main, a landing, the tidy, a
# finalise step) goes to state/notices.jsonl, which the tick reads (tooling/tick_jobs.py), and wakes no one.
#   agent-wake.sh <job name> [what happened]
job="${1:-}"; shift || true
[ -n "$job" ] || { echo "usage: agent-wake.sh <job name> [what happened]" >&2; exit 2; }
msg="${*:-ended}"
mkdir -p "$HOME/.argonia/state"; echo "$(date -u +%FT%TZ) job $job: $msg" >> "$HOME/.argonia/state/agent-wake-pending"
logger -t argonia-agent-wake "job $job: $msg"; echo "agent-wake: queued in state/agent-wake-pending"
