#!/usr/bin/env bash
# Keeps main ready to go onto the play machine. Started after every change reaches main (tooling/main_check.sh
# --start, called by land.sh); nobody starts it or waits on it by hand.
#
#   tooling/ready_build.sh --start   run as the background job `ready-build`, or, when one is running, ask it to run
#                                    once more when it ends (changes that arrive meanwhile are covered by that run)
#   tooling/ready_build.sh           one pass now, in the foreground
#
# Each pass makes the game files for only what changed on main since the last pass and runs the full place and
# quest checks (infra/gpu-box/places_deploy.sh --preflight; heavy steps wait for memory, tools/places/heavy_lock.py).
# Passed: state/ready.json names the commit now ready to copy onto the play machine
# (tooling/update_play_machine.sh copies it). Failed: one notice and a wake naming the faults and the commits since the
# last ready version that touched those places, so the lane that broke it fixes it; the last ready version stands.
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}
state=${ARGONIA_STATE:-$HOME/.argonia/state}
again=$state/ready-build.again
if [ "${1:-}" = --start ]; then
  if [ -f "$HOME/.argonia/jobs/ready-build.pid" ] && kill -0 "$(cat "$HOME/.argonia/jobs/ready-build.pid")" 2>/dev/null; then
    mkdir -p "$state"; touch "$again"; exit 0
  fi
  # always the main tree's own copies: a lane's worktree that started it is deleted when it lands
  exec "$repo/tooling/job_guard.sh" run ready-build -- "$repo/tooling/ready_build.sh"
fi

note() {   # $1 the cause (the fault lines), $2 the whole message. One notice and one wake per new cause: the same
  # fault found again by a later run says nothing more; the wake names the lanes whose landings brought the commits
  python3 - "$state" "$1" "$2" <<'PY'
import hashlib, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
s = Path(sys.argv[1]); s.mkdir(parents=True, exist_ok=True)
cause = "\n".join(sorted(re.sub(r"\d+ s\b", "", ln).strip() for ln in sys.argv[2].splitlines() if ln.strip()))
sig = hashlib.sha256(cause.encode()).hexdigest()[:16]
seen = s / "ready-build.cause"
if seen.exists() and seen.read_text().strip() == sig:
    print("ready-build: the same faults as the last failed run: no new notice"); sys.exit(0)
seen.write_text(sig + "\n")
msg = sys.argv[3]
lanes = []
try:
    lands = [json.loads(ln) for ln in open(s / "landings.jsonl")]
except OSError:
    lands = []
for sha in re.findall(r"^  [a-z0-9-]+: ([0-9a-f]{7,}) ", msg, re.M):
    for ld in lands:   # the first landing whose pushed head holds the commit is the lane that brought it
        if subprocess.run(["git", "merge-base", "--is-ancestor", sha, ld["sha"]], capture_output=True).returncode == 0:
            lanes.append(ld.get("branch", "?")); break
at = f"{datetime.now(timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
to = f" (to {', '.join(dict.fromkeys(lanes))})" if lanes else ""
with open(s / "notices.jsonl", "a") as w:
    w.write(json.dumps({"at": at, "by": "ready_build", "lanes": list(dict.fromkeys(lanes)), "what": msg}) + "\n")
with open(s / "agent-wake-pending", "a") as w:
    w.write(f"{at} job ready-build{to}: {msg.splitlines()[0]}\n")
PY
}

cd "$repo" || exit 1
while :; do
  rm -f "$again"
  # only from a main tree level with origin, and only with origin's own copy of this script
  git fetch -q origin 2>/dev/null || true
  if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main 2>/dev/null)" ]; then
    echo "ready-build: the main tree is not level with origin ($(git rev-parse --short HEAD) against $(git rev-parse --short origin/main 2>/dev/null)): levelling it first"
    READY_HOLD_OK=1 "${READY_LEVEL:-$repo/tooling/level_main.sh}" >/dev/null 2>&1 || true
  fi
  if [ "$(git rev-parse HEAD)" != "$(git rev-parse origin/main 2>/dev/null)" ]; then
    note "unlevel:$(git rev-parse --short HEAD)" "ready-build refused: the main tree ($(git rev-parse --short HEAD)) could not be levelled with origin ($(git rev-parse --short origin/main)); nothing was judged. Level it with tooling/level_main.sh."
    echo "ready-build: refused: the main tree is not level with origin"; exit 1
  fi
  if ! git show origin/main:tooling/ready_build.sh 2>/dev/null | cmp -s - "${BASH_SOURCE[0]}"; then
    [ -z "${READY_REEXEC:-}" ] || { echo "ready-build: refused: this script is not origin's and could not be replaced"; exit 1; }
    echo "ready-build: this script is older than origin's: running origin's"
    exec env READY_REEXEC=1 bash "$repo/tooling/ready_build.sh"
  fi
  head=$(git rev-parse HEAD)
  # the run holds the main tree at $head: tooling/level_main.py waits for it, and tooling/lane_commit.sh refuses to
  # commit files the game files read while it holds
  hold=$state/ready-build.hold; mkdir -p "$state"; echo "$$ $head" > "$hold"; trap 'rm -f "$hold"' EXIT
  export READY_HOLDER=1
  last=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$state/ready.json" 2>/dev/null || true)
  if [ "$head" = "$last" ]; then echo "ready-build: main at ${head:0:9} is already ready"
  else
    # each run keeps its own log, named for the commit it judged; the newest eight are kept
    logs=$HOME/.argonia/jobs/ready-build-runs; mkdir -p "$logs"; log=$logs/ready-build-${head:0:9}.log; t0=$SECONDS
    ls -1t "$logs"/ready-build-*.log 2>/dev/null | tail -n +8 | xargs -r rm -f
    echo "ready-build: making main at ${head:0:9} ready (only what changed since ${last:0:9})"
    bash infra/gpu-box/places_deploy.sh --preflight 2>&1 | tee "$log"; rc=$?
    # the run judged exactly $head: the tree may move only by the game files' own form-ids commit
    # a commit that touches none of the files the game files read (a ledger, a document, a walk's record: the makers'
    # own list of what they do not read, deploy_keys.sh KEY_NOISE and KEY_BUILD_NOISE) changes nothing judged
    mapfile -t noise < <(bash -c 'source infra/gpu-box/deploy_keys.sh >/dev/null 2>&1; printf "%s\n" "${KEY_NOISE[@]}" "${KEY_BUILD_NOISE[@]}"' 2>/dev/null)
    moved=$(for c in $(git rev-list "$head..HEAD" 2>/dev/null); do
      git log -1 --format='%s' "$c" | grep -q 'places preflight: the form ids its build gave' && continue
      [ -n "$(git diff-tree --no-commit-id --name-only -r "$c" -- newworld story tools plugin papyrus infra mods "${noise[@]}")" ] \
        && git log -1 --format='%h %s' "$c"; done)
    if [ "$(git merge-base --is-ancestor "$head" HEAD 2>/dev/null; echo $?)" != 0 ] || [ -n "$moved" ]; then
      note "moved:$head" "main at ${head:0:9} was not judged: the tree moved under the run (to $(git rev-parse --short HEAD)): ${moved:-history rewritten}; log $log"
      echo "ready-build: FAILED: the tree moved under the run from ${head:0:9} to $(git rev-parse --short HEAD); nothing is ready"
      [ -f "$again" ] || exit 1; continue
    fi
    if [ $rc = 0 ]; then
      built=$(grep -oE "built from main [0-9a-f]+" "$log" | tail -1 | awk '{print $4}')
      key=$(grep -oE "build [0-9a-f]{16} checked at" "$log" | tail -1 | awk '{print $2}')
      # "ready" only when the table inside those game files is green on every row, judged against them
      if [ -z "$key" ] || ! python3 "$repo/tooling/ready_table.py" "$state/seals/$key" | tee -a "$log"; then
        note "table:$key" "main at ${head:0:9} passed its checks but the table it was judged from is not all green (game files ${key:-none}): not ready; log $log"
        echo "ready-build: main at ${head:0:9} NOT ready: its table is not all green (log $log)"
        [ -f "$again" ] || break; continue
      fi
      python3 - "$state/ready.json" "$(git rev-parse "${built:-$head}" 2>/dev/null || echo "$head")" "$key" "$(( SECONDS - t0 ))" "$state/seals/$key/verdicts.json" "$log" <<'PY'
import json, sys, time
json.dump({"commit": sys.argv[2], "build": sys.argv[3], "seconds": int(sys.argv[4]),
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "log": sys.argv[6],
           "judged": json.load(open(sys.argv[5]))}, open(sys.argv[1], "w"), indent=1)
PY
      rm -f "$state/ready-build.cause"
      echo "ready-build: main at ${head:0:9} is ready to copy onto the play machine ($(( SECONDS - t0 )) s)"
    else
      faults=$(grep -E "^\s*FAIL|refused|problem|^\s{3,}\S" "$log" | grep -vE "^heavy|accepted:" | cut -c1-200 | head -12)
      places=$(grep -oE "^\s*[a-z0-9-]+: (its checks failed|its plan has problems|not checked)" "$log" | sed -E 's/^\s*//; s/:.*//' | sort -u)
      # a red run shows its table too: every place as its checks stand now, red rows included
      mkdir -p "$state"; py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
      table=$("$py" -m tools.places.verdicts --commit "$head" --json "$state/ready-build-last-table.json" 2>&1 || true)
      echo "$table" | tee -a "$log"
      who=""; for p in $places; do
        who+=$'\n'"  $p: $(git log -1 --format='%h %s' ${last:+$last..}HEAD -- "newworld/places/$p" | cut -c1-90)"
      done
      note "$faults" "main at ${head:0:9} is not ready for the play machine: its checks failed ($(( SECONDS - t0 )) s); the last ready version (${last:0:9}) stands.
${faults}${who:+
changed since the last ready version by:$who}
the table it was judged on:
${table}"
      echo "ready-build: main at ${head:0:9} failed its checks (notice sent)"
    fi
  fi
  [ -f "$again" ] || break
done
