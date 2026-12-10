#!/usr/bin/env bash
# Keeps main ready to go onto the play machine. Started after every change reaches main (tooling/ready_build.sh
# --start, called by land.sh); nobody starts it or waits on it by hand.
#
#   tooling/ready_build.sh --start   run as the background job `ready-build`, or, when one is running, ask it to run
#                                    once more when it ends (changes that arrive meanwhile are covered by that run)
#   tooling/ready_build.sh           one pass now, in the foreground
#
# Each pass runs in the test's own tree, ~/.argonia/wt/ready (READY_TREE), never the main tree: that tree is set to
# origin/main's newest commit at the start of the pass and nothing else writes there, so a finished pass is always a
# verdict on the commit it names. Its out/ is its own and made incrementally (its stage keys beside it, DEPLOY_KEY_DIR;
# the heavy caches linked to the main tree's, tools/places/outlink.py). It makes the game files for what changed and
# runs the full place and quest checks (infra/gpu-box/places_deploy.sh --preflight).
# Passed: state/ready.json names the commit now ready to copy onto the play machine (tooling/update_play_machine.sh
# copies the checked game files it names); whoever waits blocks on `job_guard.sh wait ready-build`. It wakes the lead
# only for the loop's full update: once, when nothing is being fixed and cards wait (tools/ingame/walklist.py).
# Failed: one notice, and one wake line (the commit, the red rows, the log), once per new cause, as the job
# `ready-build-red`, which nobody waits on, so a walker waiting on the run never takes the lead's wake; the last
# ready version stands.
set -uo pipefail
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}
state=${ARGONIA_STATE:-$HOME/.argonia/state}
tree=${READY_TREE:-$HOME/.argonia/wt/ready}
again=$state/ready-build.again
case "${1:-}" in -h|--help) sed -n 2,20p "$0"; exit 0 ;; --start|"") ;; *) echo "ready_build.sh: unknown argument $1 (--help)" >&2; exit 2 ;; esac
if [ "${1:-}" = --start ]; then
  if [ -f "$HOME/.argonia/jobs/ready-build.pid" ] && kill -0 "$(cat "$HOME/.argonia/jobs/ready-build.pid")" 2>/dev/null; then
    mkdir -p "$state"; touch "$again"; exit 0
  fi
  exec env JOB_FIRST=1 "$repo/tooling/job_guard.sh" run ready-build -- "$repo/tooling/ready_build.sh"
fi

note() {   # $1 the cause (the fault lines), $2 the whole message (the notice), $3 the one wake line. One notice and one wake per new cause: the same
  # fault found again by a later run says nothing more; the wake names the lanes whose landings brought the commits
  python3 - "$state" "$1" "$2" "${3:-}" <<'PY'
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
    w.write(f"{at} job ready-build-red{to}: {sys.argv[4] if len(sys.argv) > 4 else msg.splitlines()[0]}\n")
PY
}

# the test's own tree: made once, then set to origin/main's newest commit at each pass (its own out/ is kept)
if [ -z "${READY_IN_TREE:-}" ]; then
  git -C "$repo" fetch -q origin 2>/dev/null || true
  [ -d "$tree/.git" ] || [ -f "$tree/.git" ] || git -C "$repo" worktree add -q --detach "$tree" origin/main || exit 1
  git -C "$tree" fetch -q origin 2>/dev/null || true
  git -C "$tree" reset -q --hard origin/main || exit 1
  exec env READY_IN_TREE=1 bash "$tree/tooling/ready_build.sh"
fi
cd "$tree" || exit 1
export DEPLOY_KEY_DIR=$tree/out/deploy-keys
while :; do
  rm -f "$again"
  head=$(git rev-parse HEAD)
  # the shared test yields to the lanes: its run and all its jobs take the background class (memory only when no
  # lane's step waits, each of its steps served as work after BG_AGE_S, tools/places/heavy_lock.py class 3), since a
  # lane's try is minutes and nobody waits on this run but the update; for the update itself (READY_FINAL=1) the top
  # class, as the update waits on it
  if [ -n "${READY_FINAL:-}" ]; then export ARGONIA_HEAVY_PRIORITY=1; cls=top
  else export ARGONIA_HEAVY_PRIORITY=3; cls=background; fi
  # a writer of the world that waits is let in at the pass's next step; the pass then runs again over what it wrote
  yielded=$state/ready-build.yielded; rm -f "$yielded"
  export ARGONIA_HEAVY_YIELD_AGAIN=$yielded
  echo "ready-build: class $cls"
  last=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$state/ready.json" 2>/dev/null || true)
  # commits since the ready one that touch only ledgers (the red lessons, the work status, the progress history) move
  # nothing a pass judges: the ready mark is carried to the new tip, no pass run
  ledger_only=""
  if [ -n "$last" ] && [ "$head" != "$last" ] && git cat-file -e "$last^{commit}" 2>/dev/null; then
    moved=$(git diff --name-only "$last" "$head")
    if [ -n "$moved" ] && ! grep -qvE '^docs/(red-lessons|work-status|asks|owner-items)\.jsonl$|^docs/projection-history|^newworld/places/[^/]+/(walk-faults\.jsonl|walk-trials-[^/]*\.md|timelog\.jsonl)$' <<<"$moved"; then
      ledger_only=1
    fi
  fi
  if [ "$head" = "$last" ]; then echo "ready-build: main at ${head:0:9} is already ready"
  elif [ -n "$ledger_only" ]; then
    python3 - "$state/ready.json" "$head" "$last" <<'PY'
import json, sys, time
d = json.load(open(sys.argv[1]))
d.update(commit=sys.argv[2], carried_from=sys.argv[3], at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
json.dump(d, open(sys.argv[1], "w"), indent=1)
PY
    echo "ready-build: main at ${head:0:9} is ready: only ledgers moved since ${last:0:9}, its mark carried forward"
  else
    # each run keeps its own log, named for the commit it judged; the newest eight are kept
    logs=$HOME/.argonia/jobs/ready-build-runs; mkdir -p "$logs"; log=$logs/ready-build-${head:0:9}.log; t0=$SECONDS
    ls -1t "$logs"/ready-build-*.log 2>/dev/null | tail -n +8 | xargs -r rm -f
    echo "ready-build: making main at ${head:0:9} ready (only what changed since ${last:0:9})"
    # the pass reads the world whole: admitted once for the world (read, no memory of its own), its place builds and
    # checks then queue for memory alone under its grant; a world rebuild and it never run at once (heavy_lock.py)
    python3 -m tools.places.heavy_lock run --kind "shared test" --world read --gb 0 --children -- \
      bash infra/gpu-box/places_deploy.sh --preflight 2>&1 | tee "$log"; rc=$?
    # the unit tests the changes since the last ready commit reach, uncapped (a test red on main is in the table:
    # 2026-12-10, test_places_draft.py was red for hours while main read ready)
    if [ $rc = 0 ] && [ -n "$last" ] && [ -f tooling/land_gate.py ]; then
      upy=$HOME/.argonia/venv/bin/python; [ -x "$upy" ] || upy=python3
      nice -n 19 "$upy" tooling/land_gate.py --tests-since "$last" 2>&1 | tee -a "$log"; rc=${PIPESTATUS[0]}
    fi
    # the play machine's update's own map check, against the world file the update copies (the main tree's): ready
    # means the update's map step passes (2026-12-10: main read ready while the update failed on six markers)
    if [ $rc = 0 ] && [ -f tooling/map_check.sh ]; then
      bash tooling/map_check.sh "$repo" 2>&1 | tee -a "$log"; rc=${PIPESTATUS[0]}
    fi
    # a pass that gave way to a writer of the world read a world that changed under it: no verdict of it stands, red or
    # green; it runs again at once, and its refresh brings each place the world moved under level (refresh.bring_level)
    # before it builds and checks (2026-12-10: the ecology patch ran at a step boundary and the pass reported every
    # place red, "the world changed", a cause outside its commit, until a person brought them level by hand)
    if [ -f "$yielded" ]; then
      echo "ready-build: the world changed under this pass (a writer ran at one of its steps): no verdict; running again" | tee -a "$log"
      rm -f "$yielded"; touch "$again"; continue
    fi
    # every red of the run is a lesson owed to a skill (tooling/red_lesson.py): recorded, and a red gone green marked
    # main's own promise faults, so a lane's check holds back only the faults the lane brings (land_gate.py)
    "${HOME}/.argonia/venv/bin/python" -c 'import json; from tools.places import promises_all; print(json.dumps(promises_all.all_faults()))' \
      > "$state/main-promise-faults.json.new" 2>/dev/null && mv "$state/main-promise-faults.json.new" "$state/main-promise-faults.json" \
      || rm -f "$state/main-promise-faults.json.new"
    lessons=""
    if [ -f tooling/red_lesson.py ]; then
      rpy=$HOME/.argonia/venv/bin/python; [ -x "$rpy" ] || rpy=python3
      "$rpy" tooling/red_lesson.py record --sha "$head" --log "$log" 2>&1 | tee -a "$log" || true
      if [ -n "$(git status --porcelain -- docs/red-lessons.jsonl)" ]; then
        tooling/lane_commit.sh -m "red lessons: the shared test's reds at ${head:0:9}" -- docs/red-lessons.jsonl >/dev/null 2>&1 \
          || echo "ready-build: the red lessons ledger could not be committed (docs/red-lessons.jsonl)" | tee -a "$log"
      fi
      lessons=$("$rpy" tooling/red_lesson.py gate 2>&1) && lessons=""
    fi
    if [ $rc = 0 ]; then
      built=$(grep -oE "built from main [0-9a-f]+" "$log" | tail -1 | awk '{print $4}')
      key=$(grep -oE "build [0-9a-f]{16} checked at" "$log" | tail -1 | awk '{print $2}')
      # "ready" only when the table inside those game files is green on every row, judged against them
      if [ -n "$lessons" ]; then
        # a red cured without its lesson holds "ready" back: the lane that cured it writes the lesson into its skill
        echo "$lessons" | tee -a "$log"
        note "lessons:$lessons" "main at ${head:0:9} is green, but reds were cured without their lesson in a skill (owner, chat, 2026-12-08: every red fixed updates a skill so it never happens again):
${lessons}" "main at ${head:0:9} green, not ready: $(head -1 <<<"$lessons" | cut -c1-140)"
        echo "ready-build: main at ${head:0:9} NOT ready: reds cured without their lesson (log $log)"
      elif [ -z "$key" ] || ! python3 "$tree/tooling/ready_table.py" "$state/seals/$key" | tee -a "$log"; then
        note "table:$key" "main at ${head:0:9} passed its checks but the table it was judged from is not all green (game files ${key:-none}): not ready; log $log" "main at ${head:0:9} red: its table is not all green; log $log"
        echo "ready-build: main at ${head:0:9} NOT ready: its table is not all green (log $log)"
      else
      python3 - "$state/ready.json" "$(git rev-parse "${built:-$head}" 2>/dev/null || echo "$head")" "$key" "$(( SECONDS - t0 ))" "$state/seals/$key/verdicts.json" "$log" <<'PY'
import json, sys, time
json.dump({"commit": sys.argv[2], "build": sys.argv[3], "seconds": int(sys.argv[4]),
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "log": sys.argv[6],
           "judged": json.load(open(sys.argv[5]))}, open(sys.argv[1], "w"), indent=1)
PY
      rm -f "$state/ready-build.cause"
      echo "ready-build: main at ${head:0:9} is ready to copy onto the play machine ($(( SECONDS - t0 )) s)"
      # the loop's one wake: when nothing is being fixed and cards wait for an update, "a full update is ready"
      (cd "$tree" && "${HOME}/.argonia/venv/bin/python" -m tools.ingame.walklist wake-check 2>&1 | tail -1) || true
      fi
    else
      # the run's one table of reds (places_deploy.sh: every step runs whatever an earlier one found) first
      faults=$( { grep -E "^  RED " "$log"; grep -E "^\s*FAIL|refused|problem|^\s{3,}\S" "$log" | grep -vE "^heavy|accepted:|^  RED "; } | cut -c1-200 | head -30)
      places=$(grep -oE "^\s*[a-z0-9-]+: (its checks failed|its plan has problems|not checked)" "$log" | sed -E 's/^\s*//; s/:.*//' | sort -u)
      # a red run shows its table too: every place as its checks stand now, red rows included
      mkdir -p "$state"; py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
      table=$("$py" -m tools.places.verdicts --commit "$head" --json "$state/ready-build-last-table.json" 2>&1 || true)
      echo "$table" | tee -a "$log"
      who=""; for p in $places; do
        who+=$'\n'"  $p: $(git log -1 --format='%h %s' ${last:+$last..}HEAD -- "newworld/places/$p" | cut -c1-90)"
      done
      red=$(grep -E '^\s+NO ' <<<"$table" | sed -E 's/^\s+NO\s+//; s/\s+[0-9]+ checks\s+/: /' | tr '\n' ';' | sed 's/;$//; s/;/; /g')
      note "$faults" "main at ${head:0:9} is not ready for the play machine: its checks failed ($(( SECONDS - t0 )) s); the last ready version (${last:0:9}) stands.
${faults}${who:+
changed since the last ready version by:$who}
the table it was judged on:
${table}" "main at ${head:0:9} red: ${red:-$(head -1 <<<"$faults" | cut -c1-120)}; log $log"
      echo "ready-build: main at ${head:0:9} failed its checks (notice sent)"
    fi
    # one line a run, never rotated: what the projection tick measures from (the logs keep the newest eight)
    now_ready=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$state/ready.json" 2>/dev/null || true)
    b9=${built:-}; b9=${b9:0:9}   # the failure path never set `built` (set -u)
    if [ "$now_ready" = "$head" ] || { [ -n "$b9" ] && [ "${now_ready:0:9}" = "$b9" ]; }; then verdict=ready
    elif [ $rc = 0 ]; then verdict="checks green, not ready"; else verdict=red; fi
    python3 "$tree/tooling/run_summary.py" "$log" "$head" "$(( $(date +%s) - SECONDS + t0 ))" "${verdict:-unknown}" 2>/dev/null || true
  fi
  [ -f "$again" ] || break
  # changes arrived during the pass: the next pass judges the newest commit
  git fetch -q origin 2>/dev/null || true; git reset -q --hard origin/main || exit 1
  exec env READY_IN_TREE=1 bash "$tree/tooling/ready_build.sh"
done
