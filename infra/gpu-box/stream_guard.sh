#!/usr/bin/env bash
# The one stream guard of every step that writes game files on the play machine or starts a program there
# (deploy.sh, places_deploy.sh, lod.sh). Sourced, never run. The machine's Get-StreamActivity (stream-activity.ps1)
# says whether the owner is streaming; this reads it without keeping an idle machine awake (ARGONIA_PEEK=1).
#   stream_verdict <raw>   pure: the machine's last line "True" -> streaming, "False" -> idle, anything else -> unknown
#   stream_state           streaming | idle | stopped | unknown (not running, or no answer over SSH)
#   stream_guard           returns 0 when nothing is streaming (or the machine is stopped); otherwise prints one
#                          plain line and returns STREAM_REFUSED_RC (4) for a live stream, 5 when it cannot be read.
#                          Never waits or polls.
STREAM_REFUSED_RC=4
STREAM_UNKNOWN_RC=5
_sg_here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

stream_verdict() {
  local last; last=$(printf '%s\n' "$1" | tr -d '\r' | sed '/^[[:space:]]*$/d' | tail -1)
  case "$last" in True) echo streaming ;; False) echo idle ;; *) echo unknown ;; esac
}

stream_raw() {  # the machine's own answer; read-only
  ARGONIA_PEEK=1 "$_sg_here/run.sh" ps '. C:\argonia\infra\stream-activity.ps1; (Get-StreamActivity).streaming' 2>/dev/null || true
}

stream_instance_state() {  # the instance's state name from AWS (no SSH)
  local m=${ARGONIA_PLAY:-argonia-play} r
  r=$(awk -v m="$m" '$1==m {print $2; f=1} END {if (!f) print "eu-west-2"}' "$_sg_here/machines.conf")
  aws ec2 describe-instances --region "$r" --filters Name=tag:Name,Values="$m" \
    Name=instance-state-name,Values=pending,running,stopping,stopped \
    --query 'Reservations[0].Instances[0].State.Name' --output text 2>/dev/null || true
}

stream_state() {
  local s; s=$(stream_instance_state)
  case "$s" in running) ;; stopped|stopping|None|"") echo stopped; return 0 ;; *) echo unknown; return 0 ;; esac
  stream_verdict "$(stream_raw)"
}

stream_guard() {
  case "$(stream_state)" in
    streaming) echo "the owner is streaming: nothing sent; run again when the stream has ended" >&2; return $STREAM_REFUSED_RC ;;
    unknown) echo "the stream state cannot be read: nothing sent; run again when the machine answers" >&2; return $STREAM_UNKNOWN_RC ;;
  esac
  return 0
}
