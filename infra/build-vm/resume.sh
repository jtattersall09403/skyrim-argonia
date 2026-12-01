#!/usr/bin/env bash
# Run once at every boot by argonia-resume.service (chunk 0.0 §a). Opens tmux session `argonia` in the repo and
# decides what Claude Code does there, from the clean-stop marker:
#
#   no marker, work was live     the session did not stop itself cleanly (idle-stop or the CPU alarm while an agent
#                                waited, a manual stop, Claude Code dying): resume; prompts/resume.md says only that
#   no marker, nothing for 15 min the machine stopped while idle (the CloudWatch CPU alarm, a manual stop): as marker
#   marker + a new owner comment woken by a reply: read the owner's comments and act on them
#   marker, nothing new          the owner started the machine: Claude waits at its prompt, nothing resumes
#
# A resume or a wake starts a fresh session with its prompt, which reads the handover (tooling/handover.py) and the
# session start of CLAUDE.md; it continues the last conversation only while its prompt cache is warm (the lead's
# transcript written within WAKE_RESUME_WARM_MIN minutes, default 50, set in the environment or in
# state/wake-resume-warm-min).
#
# A studio start never resumes: the play switch tags the instance argonia-studio-start=<time> just before it starts
# it for the owner opening the studio's address, and a boot within 10 minutes of that tag is a studio start. Work a
# resume was owed is kept in state/resume-owed and resumed at the next start that is not the studio's. An owner
# comment still wakes the agent (wake), as it would through owner-wake.sh a minute later.
#
# An agent that stops on purpose writes the marker with tooling/agent_stop.sh; idle-stop.sh writes it when the
# machine goes idle; the UserPromptSubmit hook in .claude/settings.json clears it when any work starts.
#   resume.sh --dry   print the mode, the session kind and the command it would run, start nothing
#   STUDIO_TAG=<utc>  the tag's value instead of asking AWS (tests)
set -euo pipefail
DRY=0; [ "${1:-}" = "--dry" ] && DRY=1

REPO="$HOME/skyrim-argonia"
STATE="$HOME/.argonia/state"
export PATH="$HOME/.local/bin:$PATH"
mkdir -p "$STATE"
[ $DRY = 1 ] || rm -f "$STATE/last-active"

# A plugin-* or deploy-* job of today with a log but no rc was cut off (spot reclaim): name it for the planner,
# which relaunches it (the land build resumes from its kept rows). Never relaunched here.
JOBS="${JOBS_DIR:-$HOME/.argonia/jobs}"
today=$(date +%F)
for log in "$JOBS"/plugin-*.log "$JOBS"/deploy-*.log; do
  [ -f "$log" ] || continue
  n=$(basename "$log" .log)
  [ -f "$JOBS/$n.rc" ] || [ "$(date -r "$log" +%F)" != "$today" ] || echo "interrupted: $n"
done

# One lead session at a time: dead windows (no Claude under them, no client attached) are closed first, so a session
# left behind by a Claude that ended does not block this start or pile up (tooling/session_tidy.sh).
[ $DRY = 1 ] || "$(dirname "$0")/../../tooling/session_tidy.sh" >/dev/null
if [ $DRY = 0 ] && tmux has-session -t argonia 2>/dev/null; then exit 0; fi

CLAUDE="claude --permission-mode auto --model claude-fable-5-2 --effort medium"
mode=idle
# No marker is not proof of an interrupted task: the CloudWatch backstop alarm (an hour under 3% CPU) and a manual
# stop from the console write none (2026-11-05 19:31: an idle stop by the alarm read as a cut-off). The build VM is
# on demand (0008), so there are no spot reclaims. Work counts as live only if a transcript or a job log was written
# within 15 minutes of the previous boot's end; otherwise the stop was idle and is treated as a clean one.
if [ ! -f "$STATE/clean-stop" ]; then
  # the previous boot's last entry: "... Thu 2026-11-05 19:31:48 UTC" -> "2026-11-05 19:31:48"
  prev_end=$(journalctl --list-boots --no-pager 2>/dev/null | tail -2 | head -1 | awk '{print $(NF-2)" "$(NF-1)}')
  pe=$(date -u -d "$prev_end" +%s 2>/dev/null || echo 0)
  newest=$(find "$HOME/.claude/projects" "$HOME/.argonia/jobs" -type f \( -name '*.jsonl' -o -name '*.log' \) -printf '%T@\n' 2>/dev/null | cut -d. -f1 | awk -v pe="$pe" '$1 <= pe' | sort -n | tail -1)
  if [ "$pe" -gt 0 ] && [ -n "$newest" ] && [ $(( pe - newest )) -gt 900 ]; then
    idle_min=$(( (pe - newest) / 60 ))
    [ $DRY = 1 ] && echo "previous stop: idle for $idle_min min before it (no marker)"
    [ $DRY = 1 ] || printf '{"at": "%s", "reason": "stopped while idle (no activity for %s min before the stop)"}\n' \
      "$(date -u -d "@$newest" +%FT%TZ)" "$idle_min" > "$STATE/clean-stop"
  else
    mode=resume
  fi
fi
if [ -f "$STATE/clean-stop" ] && [ "$mode" != resume ]; then
  since=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["at"])' "$STATE/clean-stop" 2>/dev/null || echo "")
  # Wait briefly for the network, then look for owner comments on owner issues since the stop.
  for _ in 1 2 3 4 5 6; do gh api rate_limit >/dev/null 2>&1 && break; sleep 5; done
  if [ -n "$since" ] && python3 -I "$REPO/tooling/owner_inbox.py" --new-since "$since" --quiet; then
    mode=wake
  fi
fi

# Did the studio's address start this machine? Its tag's time, at most 10 minutes before this boot (tagged, then
# started; a minute of clock skew allowed).
studio_start() {
  local t tok id region ts boot
  t=${STUDIO_TAG-}
  if [ -z "${STUDIO_TAG+x}" ]; then
    tok=$(curl -sf -m 3 -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60') || return 1
    id=$(curl -sf -m 3 -H "X-aws-ec2-metadata-token: $tok" http://169.254.169.254/latest/meta-data/instance-id) || return 1
    region=$(curl -sf -m 3 -H "X-aws-ec2-metadata-token: $tok" http://169.254.169.254/latest/meta-data/placement/region) || return 1
    for _ in 1 2 3 4 5 6; do
      t=$(aws ec2 describe-tags --region "$region" --filters "Name=resource-id,Values=$id" Name=key,Values=argonia-studio-start \
        --query 'Tags[0].Value' --output text 2>/dev/null) && break
      sleep 5
    done
  fi
  [ -n "$t" ] && [ "$t" != None ] || return 1
  ts=$(date -u -d "$t" +%s 2>/dev/null) || return 1
  boot=$(date -d "$(uptime -s)" +%s)
  [ $(( boot - ts )) -le 600 ] && [ $(( ts - boot )) -le 60 ]
}
start=agent
if studio_start; then
  start=studio
  if [ "$mode" = resume ]; then
    mode=idle
    [ $DRY = 1 ] || printf '{"at": "%s", "reason": "a studio start found part-way work and did not resume it"}\n' \
      "$(date -u +%FT%TZ)" > "$STATE/resume-owed"
  fi
elif [ "$mode" = idle ] && [ -f "$STATE/resume-owed" ]; then
  mode=resume
fi
[ $DRY = 1 ] || [ "$mode" = idle ] || rm -f "$STATE/resume-owed"

# Fresh or continued (owner, #117): continuing an old conversation reads its whole context back, at uncached price once
# the prompt cache has lapsed (a resume of the lead cost 340k to 800k tokens of cache write). So a resume or a wake
# starts a fresh session that reads the handover (tooling/handover.py, written here first), unless the lead's
# transcript was written within WAKE_RESUME_WARM_MIN minutes (default 50; the cache lives an hour): then --continue.
H="$(dirname "$0")/../../tooling/handover.py"
[ $DRY = 1 ] || python3 -I "$H" write >/dev/null 2>&1 || true
read -r session why < <(python3 -I "$H" decide --mode "$mode" 2>/dev/null || printf 'fresh\thandover.py failed\n')
case "$mode" in
  resume) prompt=infra/build-vm/prompts/resume.md ;;
  wake)   prompt=infra/build-vm/prompts/wake.md ;;
  idle)   prompt="" ;;
esac
# Every start is reachable from the owner's Claude app and browser by Remote Control, named so he can pick it out:
# "argonia <UTC date and time> <mode>", with the owner issue that woke it on a wake.
issue=""
[ "$mode" = wake ] && [ $DRY = 0 ] && issue=$(python3 -I "$REPO/tooling/owner_inbox.py" --unread --peek 2>/dev/null | grep -oE '#[0-9]+' | head -1 || true)
rcname="argonia $(date -u '+%F %H:%M') $mode${issue:+ $issue}"
BASE=$CLAUDE; CLAUDE="$BASE --remote-control \"$rcname\""
case "$session" in
  continue) cmd="$CLAUDE --continue \"\$(cat $prompt)\" || $CLAUDE \"\$(cat $prompt)\"" ;;
  fresh)    cmd="$CLAUDE \"\$(cat $prompt)\"" ;;
  *)        cmd="$CLAUDE" ;;
esac
# Lanes come back only on a continued resume: an owner reply (wake) is one reader's work (#76, 2026-11-17), and a
# fresh lead restarts open lanes from the handover, never by reading their old conversations back.
lanes=off; [ "$mode" = resume ] && [ "$session" = continue ] && lanes=on
if [ $DRY = 1 ]; then echo "start: $start"; echo "mode: $mode"; echo "session: $session ($why)"; echo "lanes: $lanes"; echo "command: $cmd"; exit 0; fi
printf '%s %s %s %s\n' "$(date -u +%FT%TZ)" "$mode" "$start" "$session" >> "$STATE/boots.log"
logger -t argonia-resume "boot mode: $mode ($start start), $session session: $why"
# The tmux server is started in a scope of its own: started inside this unit it dies with it, at once when a timer's
# oneshot (the watchdog, the owner wake) ends, and at boot whenever a later line of this script fails.
scope=(); [ -n "${INVOCATION_ID:-}" ] && scope=(systemd-run --user --scope --quiet --collect)
"${scope[@]}" tmux new-session -d -s argonia -c "$REPO" "bash -lc '$cmd'"

# Parallel lanes (owner, 2026-10-29): --continue resumes only the newest session. On a resume, every other session
# that wrote its transcript within 30 minutes of the newest was working too; each gets its own window. A window closes
# when its Claude exits (no shell is kept behind), so nothing is left to pile up.
if [ "$lanes" = on ]; then
  prompt=infra/build-vm/prompts/resume.md
  dir="$HOME/.claude/projects/$(echo "$REPO" | tr '/' '-')"
  # sorted whole, never cut short by head: a unit ignores SIGPIPE, so a listing cut short fails the script
  newest=$(find "$dir" -maxdepth 1 -name '*.jsonl' -printf '%T@ %p\n' 2>/dev/null | sort -n | tail -1 | cut -d' ' -f2-)
  [ -n "$newest" ] && find "$dir" -maxdepth 1 -name '*.jsonl' ! -path "$newest" -newermt "$(date -u -d "$(stat -c %y "$newest") - 30 min" +%FT%TZ)" |
    while read -r f; do
      id=$(basename "$f" .jsonl)
      tmux new-window -t argonia -n "lane-${id:0:8}" -c "$REPO" "bash -lc '$BASE --remote-control \"$rcname lane-${id:0:8}\" --resume $id \"\$(cat $prompt)\"'"
      logger -t argonia-resume "also resumed session $id"
    done
fi
