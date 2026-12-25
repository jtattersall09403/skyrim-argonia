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
# Its game files green (every place and quest row): state/copyable.json names the commit and its checked game files,
# with what the pass owes beside them (a red's lesson, a unit test red, a map marker off): the update copies that and
# says each owed thing loudly, never stopping for one. All of it green, owing nothing: state/ready.json names the commit
# too, main is ready. A commit already marked is passed again when its checked game files no longer hold the files they
# checked (the world file rewritten since): the mark is of those files, never of the commit alone.
# READY_PIN=<commit> (the update): the pass judges that commit, never origin's moving tip, and leaves any change that
# arrives meanwhile to the background job. Whoever waits blocks on `job_guard.sh wait ready-build`. It wakes the lead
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
  # the blackout trial (tooling/blackout.py): no background pass and no red wake; the update's own pass still runs
  if [ -f "$state/blackout" ] && [ -z "${ARGONIA_BLACKOUT_AUDIT:-}" ]; then
    python3 "$repo/tooling/blackout.py" status >/dev/null 2>&1
    python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import blackout; blackout.log("ready_build", "shared test", [sys.argv[2], "--start"], ref="", cwd=sys.argv[3]); print(blackout.banner(1))' \
      "$repo/tooling" "$repo/tooling/ready_build.sh" "$repo" 2>/dev/null || true
    exit 0
  fi
  # a pass running, the background job's or the update's own (state/ready-build.running): it runs once more after
  if { [ -f "$HOME/.argonia/jobs/ready-build.pid" ] && kill -0 "$(cat "$HOME/.argonia/jobs/ready-build.pid")" 2>/dev/null; } \
     || { [ -f "$state/ready-build.running" ] && kill -0 "$(cat "$state/ready-build.running")" 2>/dev/null; }; then
    mkdir -p "$state"; touch "$again"
    # the job's pass at work judges what main no longer holds (something a pass reads has moved since it started, the
    # judge's own code among it): it is stopped and a pass of the newest main starts now, the steps it finished kept
    # by their keys. Never the update's own pass. (Owner, chat, 2026-12-15: a pass of the old judge ran over two hours
    # while the new one waited behind it: "that is so dumb that you let it go rather than stopping it and using the
    # new one".)
    if [ -f "$state/ready-build.final" ] && kill -0 "$(cat "$state/ready-build.final")" 2>/dev/null; then exit 0; fi
    git -C "$repo" fetch -q origin main 2>/dev/null || true
    ( cd "$repo" && python3 tooling/judged.py stale "$state/ready-build.pass" origin/main --world "$repo/out/newworld/plugin/ArgoniaNewWorld.esm" --keys "$tree/out/deploy-keys" ) || exit 0
    echo "ready-build: the pass at work judges what main no longer holds: stopped, a pass of the newest main starts"
    old=$(cat "$HOME/.argonia/jobs/ready-build.pid" 2>/dev/null)
    "$repo/tooling/job_guard.sh" stop ready-build --keep-machine >/dev/null 2>&1 || true
    # gone before the new one is asked for: a job still ending is refused as "already running", and then no pass ran at all
    [ -z "$old" ] || timeout 10 tail -s 0.1 --pid="$old" -f /dev/null || true
  fi
  # a start made from inside a pass (its own commits, the update's handover) is a new job: it takes the lock itself
  # started from the state folder, never the main tree: a job whose folder is the main tree stops that tree being
  # levelled until it ends (tooling/level_main.py), and the pass works only in its own tree (2026-12-15: a pass of
  # three hours left the tree the studio serves four commits behind)
  mkdir -p "$state"; cd "$state" || exit 1
  exec env -u READY_LOCKED -u READY_IN_TREE READY_BG=1 "$repo/tooling/job_guard.sh" run ready-build -- "$repo/tooling/ready_build.sh"
fi
# One pass at a time in the test's tree, by a lock on the tree's own lock file, held by this process and none of its
# children: the tree and its out/ have one writer (2026-12-15: two passes started a minute apart both ran in it, each
# building the same files, 1,752 s and 2,048 s; the pid file the start reads had missed the first). The background
# job that finds a pass running leaves its mark and ends: that pass judges the newest main when it ends. A pass
# somebody waits on (the update's) waits its turn.
if [ -z "${READY_LOCKED:-}" ]; then
  mkdir -p "$state"; lock=$state/ready-build.lock
  if [ -n "${READY_BG:-}" ]; then
    # the mark first, then a short wait for the lock: a pass in its last seconds, past its look for the mark, ends
    # inside the wait and this one runs; a pass still at work sees the mark at its end
    touch "$again"
    flock -w "${READY_LOCK_WAIT:-10}" -o -E 75 "$lock" env READY_LOCKED=1 bash "$0" "$@"; rc=$?
    [ $rc != 75 ] || { echo "ready-build: a pass is running in $tree: it judges the newest main when it ends"; exit 0; }
    exit $rc
  fi
  exec flock -o "$lock" env READY_LOCKED=1 bash "$0" "$@"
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

# the test's own tree: made once, then set to origin/main's newest commit at each pass, or to the update's pinned one
# (its own out/ is kept)
target=${READY_PIN:-origin/main}
if [ -z "${READY_IN_TREE:-}" ]; then
  git -C "$repo" fetch -q origin 2>/dev/null || true
  [ -d "$tree/.git" ] || [ -f "$tree/.git" ] || git -C "$repo" worktree add -q --detach "$tree" origin/main || exit 1
  git -C "$tree" fetch -q origin 2>/dev/null || true
  git -C "$tree" reset -q --hard "$target" || exit 1
  exec env READY_IN_TREE=1 bash "$tree/tooling/ready_build.sh"
fi
cd "$tree" || exit 1
mkdir -p "$state"; echo $$ > "$state/ready-build.running"
trap 'rm -f "$state/ready-build.running" "${ut:-}" "${ut:-}.rc"' EXIT
# the update's own pass says so: a start never stops it
if [ -n "${READY_FINAL:-}" ]; then echo $$ > "$state/ready-build.final"; trap 'rm -f "$state/ready-build.running" "$state/ready-build.final" "${ut:-}" "${ut:-}.rc"' EXIT; fi
# a mark stands only while its checked game files still hold what they checked (tooling/seal_whole.py)
jget() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get(sys.argv[2]) or "")' "$1" "$2" 2>/dev/null || true; }
seal_ok() {   # $1 the checked game files' key
  [ -n "${1:-}" ] || return 1
  # the faces an update bakes into them are its own (places_deploy.sh: SEAL_SKIP); everything else must be as checked
  # asked at every landing: a file not rewritten since it was last read is not read again (the update reads all)
  local quick=$state/seals/.whole-sums.json; [ -z "${READY_FINAL:-}" ] || quick=""
  local why; why=$(SEAL_SKIP=derived/argonia-faces/ SEAL_QUICK=$quick python3 "$tree/tooling/seal_whole.py" "$state/seals/$1" 2>&1) && return 0
  sed 's/^/ready-build: /' <<<"$why"; return 1
}
export DEPLOY_KEY_DIR=$tree/out/deploy-keys
world=$repo/out/newworld/plugin/ArgoniaNewWorld.esm
upy=$HOME/.argonia/venv/bin/python; [ -x "$upy" ] || upy=python3
# READY_BUILD_ONLY=1 (the blackout trial's full update, tooling/update_play_machine.sh): every game file of the set built
# from the pinned commit in this tree by the pass's own steps and step keys, no check (places_deploy.sh
# PLACES_BUILD_ONLY), no unit tests, no map check, no mark: copyable.json and ready.json are never written by it.
# Prints "build-only set: <key>" last when made.
if [ -n "${READY_BUILD_ONLY:-}" ]; then
  head=$(git rev-parse HEAD); export ARGONIA_HEAVY_PRIORITY=1
  logs=$HOME/.argonia/jobs/ready-build-runs; mkdir -p "$logs"; log=$logs/build-only-${head:0:9}.log
  echo "ready-build: built only (blackout): every game file of main at ${head:0:9}, no check"
  python3 -m tools.places.heavy_lock run --kind "shared test" --world read --gb 0 --children -- \
    env PLACES_BUILD_ONLY=1 bash infra/gpu-box/places_deploy.sh --preflight 2>&1 | tee "$log"; rc=${PIPESTATUS[0]}
  key=$(grep -oE "^PLACES GAME FILES BUILT .*build [0-9a-f]{16}" "$log" | tail -1 | awk '{print $NF}')
  [ "$rc" = 0 ] && [ -n "$key" ] || { echo "ready-build: built only: the build failed (log $log)"; exit 1; }
  echo "build-only set: $key"; exit 0
fi
while :; do
  [ -n "${READY_PIN:-}" ] || rm -f "$again"
  head=$(git rev-parse HEAD); t0=$SECONDS
  # The pass's heavy steps queue for memory in turn with the lanes' jobs (the ordinary class); for the update itself
  # (READY_FINAL=1) the top class, as the update waits on it. A pass runs only when something a pass reads has moved
  # and each step only when its own inputs have, so main's judge is short work that the next update and every lane's
  # "already red on main" wait on (2026-12-15: in the background class each of its steps waited the class's ten
  # minutes behind every lane job: 711 s to start, then 802 s, 1,080 s and 640 s for three seeds, with 10 GB free)
  if [ -n "${READY_FINAL:-}" ]; then export ARGONIA_HEAVY_PRIORITY=1; cls=top
  else unset ARGONIA_HEAVY_PRIORITY; cls=ordinary; fi
  # a writer of the world that waits is let in at the pass's next step; the pass then runs again over what it wrote
  yielded=$state/ready-build.yielded; rm -f "$yielded"
  export ARGONIA_HEAVY_YIELD_AGAIN=$yielded
  echo "ready-build: class $cls"
  last=$(jget "$state/ready.json" commit)
  whole=""; [ -n "$last" ] && seal_ok "$(jget "$state/ready.json" build)" && whole=1
  [ -n "$last" ] && [ -z "$whole" ] && echo "ready-build: the ready mark's checked game files no longer hold what they checked: a pass"
  if [ "$head" = "$last" ] && [ -n "$whole" ]; then echo "ready-build: main at ${head:0:9} is already ready"
  else
    # each run keeps its own log, named for the commit it judged; the newest eight are kept
    logs=$HOME/.argonia/jobs/ready-build-runs; mkdir -p "$logs"; log=$logs/ready-build-${head:0:9}.log
    ls -1t "$logs"/ready-build-*.log 2>/dev/null | tail -n +8 | xargs -r rm -f
    ls -1t "$logs"/ready-build-*.trace 2>/dev/null | tail -n +8 | xargs -r rm -f
    # every command of the pass with its start time (places_deploy.sh), summed by script line into the run's row:
    # a pass that does little work says where its wall seconds went
    export ARGONIA_STEP_TRACE=$logs/ready-build-${head:0:9}.trace; : > "$ARGONIA_STEP_TRACE"
    # every step's row of this run: ran or kept, why, wall and processor seconds (tooling/steps.py, deploy_keys.sh)
    export ARGONIA_STEPS_LOG=$state/ready-build.steps.jsonl; : > "$ARGONIA_STEPS_LOG"
    # The unit tests the changes reach, uncapped (a test red on main is in the table: 2026-12-10, test_places_draft.py
    # was red for hours while main read ready), beside the pass, since they read none of its outputs: judged from the
    # commit they were last judged at, with the tests still red then, never from the last ready commit (while main
    # was not ready that set grew with every landing)
    tj=$state/tests-judged.json; tsince=$(jget "$tj" commit)
    { [ -n "$tsince" ] && git cat-file -e "$tsince^{commit}" 2>/dev/null; } || tsince=$last
    ut=$(mktemp); utpid=""
    if [ -n "$tsince" ] && [ -f tooling/land_gate.py ]; then
      # a test still red runs again when something a pass reads has moved, or the changes reach it; else its red is
      # said again with no run (2026-12-15: a pass that carried its verdict took 174 s running one red test again)
      how=--tests-also
      [ "$(python3 tooling/judged.py digest HEAD --world "$world" 2>/dev/null)" != "$(jget "$state/judged.json" digest)" ] || how=--tests-carry
      also=(); while IFS= read -r t; do [ -n "$t" ] && also+=("$how" "$t"); done \
        < <(python3 -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1])).get("red", [])))' "$tj" 2>/dev/null)
      # the tests write no row into the pass's step log (a test of a key once left its own step there)
      ( env -u ARGONIA_STEPS_LOG -u ARGONIA_STEP_TRACE "$upy" tooling/land_gate.py --tests-since "$tsince" "${also[@]}" > "$ut" 2>&1; echo $? > "$ut.rc" ) & utpid=$!
    fi
    # The pass is keyed by content: the digest of every tracked file a pass can read, with the world file's size and
    # time (tooling/judged.py). A commit that moves none of it (a ledger row, a document, a skill, a test) takes the
    # verdict of the commit last judged, green or red, with no pass, no admission and no lock but the tree's own
    # (2026-12-15: sixty landings in two hours, most of them ledger rows, each started a whole pass while main was red)
    digest=$(python3 tooling/judged.py digest HEAD --world "$world" 2>/dev/null) || digest=""
    [ -n "${READY_FINAL:-}" ] || echo "$digest $head" > "$state/ready-build.pass"   # what this pass judges, for a later start
    jd=$state/judged.json; carried=""; built=""; key=""
    if [ -n "$digest" ] && [ "$(jget "$jd" digest)" = "$digest" ]; then
      jgame=$(jget "$jd" game); key=$(jget "$jd" build)
      if [ "$jgame" = red ] || { [ "$jgame" = green ] && seal_ok "$key"; }; then carried=$(jget "$jd" commit); fi
    fi
    # the digest has moved: which steps read what changed (tooling/judged.py selects, from what each step recorded of its
    # own reads). None, and every place current: every step of a pass would be kept, so the green verdict stands. Asked
    # only of a green verdict whose world file has not moved: a step that ended red keeps no whole record of its reads
    narrow=""
    if [ -z "$carried" ] && [ -n "$digest" ] && [ "$(jget "$jd" game)" = green ]; then
      jc=$(jget "$jd" commit); key=$(jget "$jd" build)
      if [ -n "$jc" ] && [ "$(python3 tooling/judged.py digest "$jc" --world "$world" 2>/dev/null)" = "$(jget "$jd" digest)" ] && seal_ok "$key"; then
        sel=$("$upy" tooling/judged.py selects "$jc" HEAD --keys "$DEPLOY_KEY_DIR" --places --verdict "$jd" 2>/dev/null); src=$?
        [ -z "$sel" ] || echo "$sel" | sed 's/^/ready-build: /'
        if [ $src = 0 ]; then
          carried=$jc; jgame=green; narrow=1
          echo "ready-build: no step reads what changed since ${jc:0:9}: $(git diff --name-only "$jc" HEAD | head -4 | tr '\n' ' ')"
        fi
      fi
      [ -n "$carried" ] || key=""
    fi
    if [ -n "$carried" ]; then
      echo "ready-build: nothing a pass reads moved since ${carried:0:9} (judged $jgame): its verdict stands for ${head:0:9}, no pass" | tee "$log"
      if [ "$jgame" = green ]; then rc=0; else rc=1; fi
    else
      echo "ready-build: making main at ${head:0:9} ready (only what changed since ${last:0:9})"
      # the pass reads the world whole: admitted once for the world (read, no memory of its own), its place builds and
      # checks then queue for memory alone under its grant; a world rebuild and it never run at once (heavy_lock.py)
      python3 -m tools.places.heavy_lock run --kind "shared test" --world read --gb 0 --children -- \
        bash infra/gpu-box/places_deploy.sh --preflight 2>&1 | tee "$log"; rc=$?
    fi
    # what the pass owes that is no fault of the game files: main is not ready while any is owed, and the update copies
    # the game files all the same and says each one first (owner, 2026-12-08: "no tool refuses an update")
    owed=()
    if [ -n "$utpid" ]; then
      wait "$utpid" || true; tee -a "$log" < "$ut"
      [ "$(cat "$ut.rc" 2>/dev/null)" = 0 ] || owed+=("a unit test red: $(grep -m1 -E '^(FAILED|ERROR) |FAIL|RED unit test' "$ut" | cut -c1-200)")
      python3 - "$tj" "$head" "$ut" <<'PY'
import json, os, re, sys
red = sorted(set(re.findall(r"^  RED unit test (\S+?):", open(sys.argv[3]).read(), re.M)))
json.dump({"commit": sys.argv[2], "red": red}, open(sys.argv[1] + ".new", "w"))
os.replace(sys.argv[1] + ".new", sys.argv[1])
PY
    fi
    rm -f "$ut" "$ut.rc"
    # the map check against the world file the update sends (the main tree's): each marker found against expected
    # (2026-12-10: main read ready while the update failed on six markers). Run only when what it reads has moved
    # (the world file, its map folder, the marker plugin, the files the map data's build read last time, which places
    # exist): its lines and its verdict are kept with its key, so a red one is said again without a run
    if [ $rc = 0 ] && [ -f tooling/map_check.sh ]; then
      mt=$state/map-check.out
      if [ -f tooling/steps.py ]; then
        python3 tooling/steps.py run map-check --version map-check --in "$world" --dir "$(dirname "$world")/map" \
          --tree plugin/ArgoniaMapMarkers --names newworld/places --reads -- \
          bash -c 'bash tooling/map_check.sh "$1" > "$2" 2>&1; echo $? > "$2.rc"' _ "$repo" "$mt" 2>&1 | tee -a "$log"
      else bash tooling/map_check.sh "$repo" > "$mt" 2>&1; echo $? > "$mt.rc"; fi
      tee -a "$log" < "$mt"
      if [ "$(cat "$mt.rc" 2>/dev/null)" != 0 ]; then
        while IFS= read -r l; do owed+=("the world map: $l"); done < <(grep -E 'FAIL|RED map' "$mt" | cut -c1-220 | head -6)
        [ -n "$(grep -E 'FAIL|RED map' "$mt")" ] || owed+=("the world map: its check failed ($(tail -1 "$mt" | cut -c1-160))")
      fi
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
    # (a verdict that stands over a changed source asks again: seconds, and the promises read the travel routes)
    if [ -z "$carried" ] || [ -n "$narrow" ]; then
      "$upy" -c 'import json; from tools.places import promises_all; print(json.dumps(promises_all.all_faults()))' \
        > "$state/main-promise-faults.json.new" 2>/dev/null && mv "$state/main-promise-faults.json.new" "$state/main-promise-faults.json" \
        || rm -f "$state/main-promise-faults.json.new"
    fi
    lessons=""
    if [ -f tooling/red_lesson.py ]; then
      if [ -z "$carried" ]; then
        "$upy" tooling/red_lesson.py record --sha "$head" --log "$log" 2>&1 | tee -a "$log" || true
        if [ -n "$(git status --porcelain -- docs/red-lessons.jsonl)" ]; then
          tooling/lane_commit.sh -m "red lessons: the shared test's reds at ${head:0:9}" -- docs/red-lessons.jsonl >/dev/null 2>&1 \
            || echo "ready-build: the red lessons ledger could not be committed (docs/red-lessons.jsonl)" | tee -a "$log"
        fi
      fi
      lessons=$("$upy" tooling/red_lesson.py gate 2>&1) && lessons=""
      while IFS= read -r l; do [ -n "$l" ] && owed+=("a red cured without its lesson in a skill: $l"); done <<<"$lessons"
    fi
    game=red
    if [ $rc = 0 ]; then
      if [ -z "$carried" ]; then
        built=$(grep -oE "built from main [0-9a-f]+" "$log" | tail -1 | awk '{print $4}')
        key=$(grep -oE "build [0-9a-f]{16} checked at" "$log" | tail -1 | awk '{print $2}')
      fi
      # the game files are copyable only when the table inside them is green on every row, judged against them
      if [ -z "$key" ] || ! python3 "$tree/tooling/ready_table.py" "$state/seals/$key" | tee -a "$log"; then
        note "table:$key" "main at ${head:0:9} passed its checks but the table it was judged from is not all green (game files ${key:-none}): not ready; log $log" "main at ${head:0:9} red: its table is not all green; log $log"
        echo "ready-build: main at ${head:0:9} NOT ready: its table is not all green (log $log)"
      else
      mark() {   # $1 the mark file; the owed lines after it
        local f=$1; shift
        python3 - "$f" "$(git rev-parse "${built:-$head}" 2>/dev/null || echo "$head")" "$key" "$(( SECONDS - t0 ))" "$state/seals/$key/verdicts.json" "$log" "$@" <<'PY'
import json, os, sys, time
tmp = sys.argv[1] + ".new"
json.dump({"commit": sys.argv[2], "build": sys.argv[3], "seconds": int(sys.argv[4]),
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "log": sys.argv[6], "owed": sys.argv[7:],
           "judged": json.load(open(sys.argv[5]))}, open(tmp, "w"), indent=1)
os.replace(tmp, sys.argv[1])
PY
      }
      game=green
      mark "$state/copyable.json" "${owed[@]}"
      echo "ready-build: main at ${head:0:9}: its game files are green and may be copied onto the play machine"
      if [ ${#owed[@]} -gt 0 ]; then
        # owed, main is not ready: the lane that owes it pays it (a lesson in its skill, the test, the map patch)
        printf '%s\n' "${owed[@]}" | sed 's/^/ready-build: owed: /' | tee -a "$log"
        note "owed:$(printf '%s\n' "${owed[@]}" | sed -E 's/[0-9]+ s\b//')" "main at ${head:0:9}'s game files are green, but it owes (the update copies it and says these first; owner, chat, 2026-12-08: every red fixed updates a skill so it never happens again):
$(printf '%s\n' "${owed[@]}")" "main at ${head:0:9} game files green, not ready: $(cut -c1-140 <<<"${owed[0]}")"
        echo "ready-build: main at ${head:0:9} NOT ready: it owes ${#owed[@]} (log $log)"
      else
      mark "$state/ready.json"
      rm -f "$state/ready-build.cause"
      echo "ready-build: main at ${head:0:9} is ready to copy onto the play machine ($(( SECONDS - t0 )) s)"
      # the loop's one wake, only while the owner has asked for a walk session (walklist asked; owner, chat, 2026-12-13):
      # when nothing is being fixed and cards wait for an update, "a full update is ready"; without his ask the log says so once
      (cd "$tree" && "${HOME}/.argonia/venv/bin/python" -m tools.ingame.walklist wake-check 2>&1 | tail -1) || true
      fi
      fi
    elif [ -n "$carried" ]; then
      echo "ready-build: main at ${head:0:9} is red as ${carried:0:9} was: nothing a pass reads has moved since (its notice stands; log $(jget "$jd" log))"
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
    # what was judged, by content: the next commit that moves nothing a pass reads takes this verdict
    if [ -n "$digest" ]; then
      python3 - "$jd" "$head" "$digest" "$game" "${key:-}" "$([ -n "$carried" ] && jget "$jd" log || echo "$log")" "${carried:+$(jget "$jd" judged_at)}" <<'PY'
import json, os, sys, time
f, head, digest, game, build, log, judged_at = sys.argv[1:8]
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
json.dump({"commit": head, "digest": digest, "game": game, "build": build, "log": log, "judged_at": judged_at or now, "at": now},
          open(f + ".new", "w"), indent=1)
os.replace(f + ".new", f)
PY
    fi
    # one line a run, never rotated: what the projection tick measures from (the logs keep the newest eight)
    now_ready=$(jget "$state/ready.json" commit)
    b9=${built:-}; b9=${b9:0:9}   # the failure path never set `built` (set -u)
    if [ "$now_ready" = "$head" ] || { [ -n "$b9" ] && [ "${now_ready:0:9}" = "$b9" ]; }; then verdict=ready
    elif [ $rc = 0 ]; then verdict="game files green, not ready"; else verdict=red; fi
    python3 "$tree/tooling/run_summary.py" "$log" "$head" "$(( $(date +%s) - SECONDS + t0 ))" "${verdict:-unknown}${carried:+ (carried)}" 2>/dev/null || true
  fi
  [ -f "$again" ] || break
  # the update's pinned pass leaves what arrived meanwhile to the background job, started as it ends
  if [ -n "${READY_PIN:-}" ]; then rm -f "$state/ready-build.running" "$state/ready-build.final"; trap - EXIT; rm -f "$again"; bash "$repo/tooling/ready_build.sh" --start >/dev/null 2>&1 & break; fi
  # changes arrived during the pass: the next pass judges the newest commit
  git fetch -q origin 2>/dev/null || true; git reset -q --hard origin/main || exit 1
  exec env READY_IN_TREE=1 bash "$tree/tooling/ready_build.sh"
done
