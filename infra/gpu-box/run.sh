#!/usr/bin/env bash
# Drive a Windows game machine from the build VM over SSH (chunk 0.0 §b).
#   run.sh [--machine argonia-play-N] <cmd> ...   or ARGONIA_PLAY=argonia-play-N; default argonia-play
#   run.sh machine                  print the machine's name and instance id (no SSH): the dry run
#   run.sh ip                       print its private IP
#   run.sh ps '<powershell>'        run a command
#   run.sh setup [stage]            copy infra/gpu-box/*.ps1 over and run setup.ps1, rebooting when it asks
#   run.sh put <local>... <remote>  copy files or directories to the machine (several: one scp, <remote> a directory)
#   run.sh get <remote> <local>     copy a file or directory back
#   run.sh desktop '<powershell>'   run in the logged-in desktop session (GUI apps, display settings); waits
#   run.sh start | stop             start or stop the instance
#   run.sh up                       start it whatever its state: waits out a stop still in progress first
#   run.sh streaming                read-only: print streaming | idle | stopped (unknown if unreadable); exit 0
set -euo pipefail
# Wait N seconds without CPU: read on a private FIFO opened read-write blocks until the timeout (a read on /dev/zero spun a core).
idle_wait() { local f; f=$(mktemp -u); mkfifo "$f" && { read -r -t "$1" <> "$f" 2>/dev/null || true; rm -f "$f"; }; return 0; }
case "${1:-}" in --machine) export ARGONIA_PLAY=$2; shift 2 ;; --machine=*) export ARGONIA_PLAY=${1#--machine=}; shift ;; esac
M=${ARGONIA_PLAY:-argonia-play}
case "$M" in argonia-play|argonia-play-[0-9a-z]*) ;; *) echo "no such game machine: $M" >&2; exit 2 ;; esac
export PATH="$HOME/.local/bin:$PATH"
here=$(cd "$(dirname "$0")" && pwd)
KEY="$HOME/.argonia/keys/argonia-play"
# Region and address from machines.conf (#27).
read -r R ADDR < <(awk -v m="$M" '$1==m {print $2, $3; f=1} END {if (!f) print "eu-west-2 private"}' "$here/machines.conf")
[ "$ADDR" = public ] && IPQ=PublicIpAddress || IPQ=PrivateIpAddress
# The address is cached for 5 min (a describe-instances is ~1.5 s, and an agent makes hundreds of calls); start, stop
# and up drop it, since a public address changes at every start.
C="$HOME/.argonia/cache"; mkdir -p "$C"
# A public-address machine allows SSH only from the build VM, whose public IP changes at every start (no Elastic
# IP): open port 22 to today's address on the machine's security group (idempotent; a duplicate is refused).
open_ssh() {
  [ "$ADDR" = public ] || return 0
  local me sg; me=$(curl -s -m 5 https://checkip.amazonaws.com) || return 0
  # the rule read from AWS stands for 10 minutes for this address (two AWS calls, 4.5 s, were paid by every command:
  # a hand action of six commands spent 27 s here); any failed connection drops it (ps), so a stale one costs one retry
  if [ "$(cat "$C/sg-ok-$M" 2>/dev/null)" = "$me" ] && [ -n "$(find "$C/sg-ok-$M" -mmin -10 2>/dev/null)" ]; then return 0; fi
  sg=$(aws ec2 describe-instances --region $R --filters Name=tag:Name,Values="$M" \
    --query 'Reservations[0].Instances[0].SecurityGroups[0].GroupId' --output text)
  # The cache alone is not trusted: a recreated machine with the same name kept the old marker and no rule was added
  # (2026-11-05, Phase 0: SSH closed for 15 min while the group held 31 stale addresses).
  if [ "$(cat "$C/sg-$M" 2>/dev/null)" = "$me" ] && aws ec2 describe-security-groups --region $R --group-ids "$sg" \
       --query 'SecurityGroups[0].IpPermissions[?FromPort==`22`].IpRanges[].CidrIp' --output text | grep -q "^$me/32$\|	$me/32\|$me/32"; then
    echo "$me" > "$C/sg-ok-$M"; return 0; fi
  # one rule per build-VM address, the previous one revoked first: a spot build VM changes address at every reboot and the
  # group's rule limit was reached after 55 of them (2026-11-04 18:0x: SSH timed out for 30 min while AWS called the machine healthy)
  local prev; prev=$(cat "$C/sg-$M" 2>/dev/null || true)  # no file yet for a new machine: not an exit under set -e (the clone, 19:32)
  if [ -n "$prev" ] && [ "$prev" != "$me" ]; then
    aws ec2 revoke-security-group-ingress --region $R --group-id "$sg" --ip-permissions "IpProtocol=tcp,FromPort=22,ToPort=22,IpRanges=[{CidrIp=$prev/32}]" >/dev/null 2>&1 || true
  fi
  aws ec2 authorize-security-group-ingress --region $R --group-id "$sg" \
    --ip-permissions "IpProtocol=tcp,FromPort=22,ToPort=22,IpRanges=[{CidrIp=$me/32,Description=build-vm}]" >/dev/null 2>&1 || true
  echo "$me" > "$C/sg-$M"
}

ip() {
  local f="$C/ip-$M" a
  if [ -n "$(find "$f" -mmin -5 2>/dev/null)" ]; then cat "$f"; return; fi
  a=$(aws ec2 describe-instances --region $R --filters Name=tag:Name,Values="$M" \
    Name=instance-state-name,Values=pending,running,stopping,stopped \
    --query "Reservations[0].Instances[0].$IPQ" --output text)
  [[ "$a" =~ ^[0-9]+(\.[0-9]+){3}$ ]] && echo "$a" > "$f"
  echo "$a"
}
id() {
  aws ec2 describe-instances --region $R --filters Name=tag:Name,Values="$M" \
    Name=instance-state-name,Values=pending,running,stopping,stopped \
    --query 'Reservations[0].Instances[0].InstanceId' --output text
}
# one shared connection per machine, kept 10 minutes after its last use: a new SSH handshake cost 0.6 s, a command on
# the shared one 0.3 s, and a hand action makes five
SSH_OPTS=(-i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=8 -o BatchMode=yes -o ServerAliveInterval=30
  -o ControlMaster=auto -o "ControlPath=$HOME/.argonia/cache/cm-%C" -o ControlPersist=600)
# Every command refreshes the machine's busy flag, so idle-stop.ps1 never stops it between an agent's commands;
# ARGONIA_PEEK=1 (a read-only look: is anyone streaming, a log line) leaves it, so a status check never keeps an idle
# machine up (1.8: each 20-min check held Paris busy for 15 min).
ps() {  # a connection failure (255) with a cached address re-reads it once: the machine was restarted elsewhere
  # A command also holds the machine while it runs (C:\argonia\state\hold-<pid>, removed when it ends): one long
  # command (BM&V's 21 GB unpack, 2026-11-06 11:00) outlived the 15-minute busy flag and idle-stop shut the machine
  # down mid-command. idle-stop.ps1 ignores a hold older than 4 hours (a dropped SSH session leaves its file).
  local rc=0 touch='New-Item -ItemType File -Force C:\argonia\state\busy | Out-Null; $argHold = "C:\argonia\state\hold-$PID"; New-Item -ItemType File -Force $argHold | Out-Null; try { ' end=' } finally { Remove-Item -Force $argHold -EA SilentlyContinue }'
  [ -z "${ARGONIA_PEEK:-}" ] || { touch=""; end=""; }
  ssh "${SSH_OPTS[@]}" "Administrator@$(ip)" "$touch$*$end" || rc=$?
  if [ $rc = 255 ] && [ -f "$C/ip-$M" ]; then rm -f "$C/ip-$M"
    [ -f "$C/sg-ok-$M" ] && { rm -f "$C/sg-ok-$M"; open_ssh; }
    rc=0; ssh "${SSH_OPTS[@]}" "Administrator@$(ip)" "$touch$*$end" || rc=$?; fi
  return $rc
}
wait_ssh() {
  local i; for i in $(seq 1 24); do ps 'hostname' >/dev/null 2>&1 && return 0; idle_wait 10; done
  echo "no SSH after 4 minutes" >&2; return 1
}

case "${1:-}" in
  start|stop|up) rm -f "$C/ip-$M" "$C/sg-ok-$M" "$C"/cm-* ;;
esac
case "${1:-}" in
  machine|stop|streaming) ;;
  *) open_ssh ;;
esac
# No address (no such machine in its region, or stopped with a public address) fails here by name, not as ssh's
# "Could not resolve hostname none" (paris-card2, 2026-10-31).
case "${1:-}" in
  ps|put|get|desktop|setup) a=$(ip); [[ "$a" =~ ^[0-9]+(\.[0-9]+){3}$ ]] || { echo "run.sh: $M has no address in $R (got '$a'): not running, or not named so" >&2; exit 3; } ;;
esac
case "${1:-}" in
  machine) echo "$M $(id)" ;;
  streaming) . "$here/stream_guard.sh"; stream_state ;;
  ip) ip ;;
  ps) shift; ps "$*" ;;
  desktop)
    # DESKTOP_JOB names the job (default "job"): its task, script, log and done flag are its own, so a long GUI job
    # and short ones run side by side (game-12).
    shift; j=${DESKTOP_JOB:-job}
    case "$j" in *[!a-z0-9-]*|'') echo "DESKTOP_JOB: [a-z0-9-] only" >&2; exit 2 ;; esac
    printf '%s\n' "$*" > "${TMPDIR:-/tmp}/argonia-desktop-$M-$j.ps1"
    # launched through wscript with window style 0: powershell.exe -WindowStyle Hidden still flashed its console over
    # the game, into the stills and clips (1.12-chart, 2026-11-01); a terminating error is written into the job's log
    # with its line, never lost (the redirection inside the try does not carry it)
    printf 'CreateObject("WScript.Shell").Run "powershell.exe -ExecutionPolicy Bypass -WindowStyle Hidden -Command ""try { & C:\\argonia\\desktop-%s.ps1 *> C:\\argonia\\logs\\desktop-%s.log } catch { ('"'"'TERMINATING ERROR: '"'"' + $_ + '"'"' '"'"' + $_.InvocationInfo.PositionMessage) | Add-Content C:\\argonia\\logs\\desktop-%s.log } finally { New-Item C:\\argonia\\logs\\desktop-%s.done -Force }""", 0, True\r\n' "$j" "$j" "$j" "$j" > "${TMPDIR:-/tmp}/argonia-desktop-$M-$j.vbs"
    scp "${SSH_OPTS[@]}" "${TMPDIR:-/tmp}/argonia-desktop-$M-$j.ps1" "${TMPDIR:-/tmp}/argonia-desktop-$M-$j.vbs" "Administrator@$(ip):C:/argonia/" >/dev/null
    # one command moves the job in, starts it and waits for its done flag (a quarter second at a time)
    ps 'Move-Item -Force C:\argonia\argonia-desktop-'"$M-$j"'.ps1 C:\argonia\desktop-'"$j"'.ps1; Move-Item -Force C:\argonia\argonia-desktop-'"$M-$j"'.vbs C:\argonia\desktop-'"$j"'.vbs
$o="C:\argonia\logs\desktop-'"$j"'.log"; Remove-Item $o -EA SilentlyContinue
$a=New-ScheduledTaskAction -Execute wscript.exe -Argument "//B //Nologo C:\argonia\desktop-'"$j"'.vbs"
Remove-Item C:\argonia\logs\desktop-'"$j"'.done -EA SilentlyContinue
Register-ScheduledTask -TaskName argonia-desktop-'"$j"' -Action $a -User Administrator -RunLevel Highest -Force | Out-Null
Start-ScheduledTask argonia-desktop-'"$j"'
for ($i=0; $i -lt 4 * '"${DESKTOP_WAIT:-240}"' -and -not (Test-Path C:\argonia\logs\desktop-'"$j"'.done); $i++) { Start-Sleep -Milliseconds 250 }
Get-Content $o -EA SilentlyContinue' ;;
  # put and get refresh the busy flag too: a push of 1 GB parts by scp alone ran 15 min without a ps, and
  # idle-stop.ps1 shut the machine down mid-push (2026-11-05 20:20).
  get) ps 'New-Item -ItemType File -Force C:\argonia\state\busy | Out-Null' >/dev/null || true; scp "${SSH_OPTS[@]}" -r "Administrator@$(ip):$2" "$3" ;;
  stream)   # a file of the machine to stdout, never written on this disk (scp's own older protocol writes in order, as a pipe needs)
    ps 'New-Item -ItemType File -Force C:\argonia\state\busy | Out-Null' >/dev/null || true; scp -O -q "${SSH_OPTS[@]}" "Administrator@$(ip):$2" /dev/stdout ;;
  put) shift; dst=${!#}; ps 'New-Item -ItemType File -Force C:\argonia\state\busy | Out-Null' >/dev/null || true; scp "${SSH_OPTS[@]}" -r "${@:1:$#-1}" "Administrator@$(ip):$dst" ;;
  setup)
    stage="${2:-all}"
    ps 'New-Item -ItemType Directory -Force C:\argonia\infra | Out-Null'
    scp "${SSH_OPTS[@]}" "$here"/*.ps1 "$here"/*.json "$here"/*.txt "Administrator@$(ip):C:/argonia/infra/" >/dev/null
    for pass in 1 2 3; do
      out=$(ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\setup.ps1 -Stage $stage" 2>&1) || { echo "$out"; exit 1; }
      echo "$out"
      grep -q REBOOT-NEEDED <<<"$out" || exit 0
      echo "rebooting (pass $pass)"; ps 'Restart-Computer -Force' >/dev/null 2>&1 || true
      idle_wait 45; wait_ssh
    done ;;
  up)
    for i in $(seq 1 60); do
      s=$(aws ec2 describe-instances --region $R --instance-ids "$(id)" --query 'Reservations[0].Instances[0].State.Name' --output text)
      [ "$s" = running ] && { wait_ssh; echo "running at $(ip)"; exit 0; }
      [ "$s" = stopped ] && break
      idle_wait 10
    done
    # A spot instance reads "stopped" a few seconds before its spot request settles; a start in that gap fails
    # with IncorrectSpotRequestState (seen 2026-10-29), so retry for a minute.
    # No spot capacity is said at once (exit 3), not after 4 minutes waiting for SSH (1.8, 2026-10-31).
    for i in $(seq 1 12); do
      out=$(aws ec2 start-instances --region $R --instance-ids "$(id)" 2>&1) && break
      grep -q InsufficientInstanceCapacity <<<"$out" && { echo "$M: no spot capacity in $R now" >&2; exit 3; }
      idle_wait 5
    done
    wait_ssh; echo "running at $(ip)" ;;
  start) aws ec2 start-instances --region $R --instance-ids "$(id)" >/dev/null; wait_ssh; echo "running at $(ip)" ;;
  # stop names its machine first: GPU_NAME=... (not ARGONIA_PLAY) once stopped argonia-play silently (1.8, 2026-10-31)
  stop)
    # a job queued for this machine starts it again at once: leave it up (a batch's closing stop, then the next
    # lane's `up`, cost a stop and boot and risked spot capacity, 1.12 look 1, 2026-11-01)
    for q in "$HOME"/.argonia/jobs/*.log; do n=$(basename "$q" .log)
      if head -1 "$q" 2>/dev/null | grep -q "^queued for $M " && [ ! -f "${q%.log}.started" ] && [ ! -f "${q%.log}.rc" ] \
         && kill -0 "$(cat "${q%.log}.pid" 2>/dev/null || echo 0)" 2>/dev/null; then
        echo "not stopping $M: job $n is queued for it"; exit 0; fi; done
    echo "stopping $M ($R)"; "$here/saves.sh" backup || echo "saves backup failed" >&2; aws ec2 stop-instances --region $R --instance-ids "$(id)" >/dev/null
    # the state reads "running" for a moment after the call: an `up` issued in that second (a chained round's first
    # step, 2026-11-03 09:41) deployed onto a machine that was going down, so wait until the state has moved
    for i in $(seq 1 12); do
      s=$(aws ec2 describe-instances --region $R --instance-ids "$(id)" --query 'Reservations[0].Instances[0].State.Name' --output text 2>/dev/null)
      [ "$s" != running ] && break; idle_wait 2
    done
    echo "stopping $M" ;;
  *) sed -n '2,11p' "$0"; exit 2 ;;
esac
