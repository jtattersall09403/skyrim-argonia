#!/usr/bin/env bash
# Update the play machine: copy the newest ready version of main onto it, start the game, and say what went on.
#
#   tooling/update_play_machine.sh            update the play machine now
#   tooling/update_play_machine.sh --dry-run  say what an update would do now; copy nothing, start nothing
#   tooling/update_play_machine.sh --build-only   with the blackout switch on: build every game file of main's newest
#                                             commit and read it back, list each file; the play machine untouched
#   tooling/update_play_machine.sh --fast [--dry-run]  a fast update, only when the owner asks for one (below)
#   tooling/update_play_machine.sh --fast --places=helstrom[,other] [--dry-run]  a fast update that also carries those
#                                             places, built from main's newest commit with only the checks chosen (below)
#
# The lead runs it once per turn of the loop, when nothing is being fixed and main is ready, and only when the owner has
# asked for a walk session (tools/ingame/walklist.py `asked`; its wake "a full update is ready" fires only then; owner,
# chat, 2026-12-13); then one session walks every card on it. Main is kept ready by a background
# job started whenever a change reaches main (tooling/ready_build.sh): it makes the game files for what changed and
# checks them; this command builds nothing unless no version has ever been ready. It stops only for what would put a
# broken or unchecked file on the play machine; anything else the checks owe (a lesson, a unit test, a map marker) is
# said first in its summary, and the update goes on (owner, 2026-12-08: "no tool refuses an update"). In order:
#   1. It refuses while the owner is watching the play machine (a connected Moonlight or DCV viewer).
#   2. It takes main's newest commit and the game files checked from it, checking them first when they are not, and
#      copies exactly that commit whatever reaches main meanwhile. Should main's newest commit fail a place or quest
#      check, it copies the newest version whose game files passed, and says which changes are not in it.
#   3. Our SKSE plugins, compiled on the play machine, packed and recorded on main, when their source differs from
#      what the recorded pack was built from (infra/gpu-box/skse_source.py); then the mods and the game profile, when
#      the mod list changed since the play machine's last update.
#   4. The world file and its map, when the world file changed since the last update: sent exactly as the checks read it
#      (its map is the one the world file's writing applied; this command never writes the world file), only after the
#      checked game files are found still to hold it, and under the world's lock, so nothing writes it meanwhile
#      (lod.sh send: each file only when the machine's copy differs); the places' copy reads it back from Data.
#   5. The places, quests, scenes, scripts and faces of the ready version (only files that differ), then the game is
#      started and checked to reach its main menu, each of our SKSE plugins read from the game's SKSE log as loaded.
#   6. The far landscape and the world map brought level with what was copied (lod.sh catch-up): a place built or changed
#      since is given its far view and its buildings on the map by an edit of its own tiles; nothing else is touched. An
#      edit that cannot be made is said first as owed and never undoes the update. A fast update that carries places does the same.
# It ends with one summary: what went on, what was skipped and why, what failed.
# --fast, only on the owner's ask for a fast update (owner, chat, 2026-12-13: "make it as fast as possible, can override
# all usual ways we do updates and override checks"), for small changes he tries himself one after another:
#   the stream guard stays; no wait for and no run of the shared test; main's newest commit's SKSE plugins and their inis
#   (compiled only when the machine holds no build of exactly that source: skse_source.py key), and the settings page
#   (mcm/); only the argonia-skse mod fetched, staged and pushed when the mod list moved in that row alone (else every
#   changed mod, as a full update); the checked game files only when a ready version of that very commit exists, else
#   the places and plugins stay as they are and it says so; no game start, no start proof, no new-game proof; his saves
#   untouched. It prints each step's seconds and what it skipped, and writes the records a full update writes; the
#   next full update runs every proof (the start proof's step is left unstamped).
# --fast --places=a,b (owner, #126, 2026-12-14: "skip most checks apart from those that you intentionally decide are
#   necessary for this work specifically"): as --fast, and the named places are built from main's newest commit in the
#   main tree (tooling/fast_places.sh: written from what is built of them, nothing of a place or the world made; the world file sent as it stands when
#   the machine holds another; the kits' models they draw sent with them), checked by the door check, the
#   plugin's links, the studio-to-game check and each one's draft check alone (a red stops it), and copied with the rest
#   of the last game files (those the machine holds, or the last checked when newer); the copy is read back from Data. No other place's checks, no quest checks, no shared
#   test; that version is never called ready, and the next full update checks and proves everything.
# --fast --quests (with or without --places): the quests too, built from main's newest commit with every form id kept,
#   checked by the set check, the round trip and each quest read back against its design alone.
set -uo pipefail
# the play machine waits on this: its heavy steps go ahead of every waiting lane step (tools/places/heavy_lock.py)
export ARGONIA_HEAVY_PRIORITY=1
self=$(readlink -f "$0")   # this file, read for --help before the cd below moves the relative path elsewhere
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}; cd "$repo" || exit 1
gpu=$repo/infra/gpu-box
state=${ARGONIA_STATE:-$HOME/.argonia/state}
dry=0; fast=0; places=""; quests=0; bonly=0
for a in "$@"; do case "$a" in --dry-run) dry=1 ;; --build-only) bonly=1; dry=1 ;; --fast) fast=1 ;; --places=*) places=${a#--places=} ;; --quests) quests=1 ;; esac; done
{ [ -z "$places" ] && [ $quests = 0 ]; } || [ $fast = 1 ] || { echo "--places and --quests go only with --fast" >&2; exit 2; }
carry=""; [ -z "$places" ] || carry="the places $places"; [ $quests = 0 ] || carry="${carry:+$carry and }the quests"
qarg=(); [ $quests = 0 ] || qarg=(--quests)
case "${1:-}" in -h|--help) sed -n '2,/^set -uo/p' "$self" | sed '$d'; exit 0 ;; esac
log=$(mktemp); trap 'rm -f "$log"' EXIT; summary=(); owed=()
# the blackout trial (tooling/blackout.py; owner, chat, 2026-12-15): a full update builds main's newest commit's game
# files and reads them back, and skips every other check (the shared test's pass, the table, the save check, the world
# file's check before sending, the start proof, the plugins' load check, the new-game proof), each logged; the stream
# guard, the machine's own stop and his saves untouched as always
bo=""; [ -f "$state/blackout" ] && [ -z "${ARGONIA_BLACKOUT_AUDIT:-}" ] && [ $fast = 0 ] && bo=1
[ $bonly = 0 ] || [ -n "$bo" ] || { echo "--build-only goes only with the blackout switch on (tooling/blackout.py status)" >&2; exit 2; }
bon=0; bolog() { bon=$((bon + 1)); python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import blackout; blackout.log("update_play_machine", sys.argv[2], sys.argv[3], ref=sys.argv[4])' "$repo/tooling" "$1" "$2" "${tip:-}" 2>/dev/null || true; }
say() { summary+=("$1"); }
# what the checks owe that is no fault of the files copied: said first, loudly, and never a reason to stop
finish() { echo; echo "Summary:"
  [ ${#owed[@]} = 0 ] || { echo "  OWED, said first and not stopping this update ($(( ${#owed[@]} )); main is not ready until each is paid):"
    for s in "${owed[@]}"; do echo "    ! $s"; done; }
  for s in "${summary[@]}"; do echo "  - $s"; done; rm -f "$log"
  if [ $dry = 0 ]; then rm -f "$state/play-machine-updating" "$state/update-lays" "$state/hold-main/$$"; python3 "$repo/tooling/board_refresh.py" poke "update ended" || true; fi
  exit "$1"; }
# the ready commit's list, by what reaches the play machine (stack.py list-key): a row's note or reason moves nothing
mods_key() { git show "${ready:-HEAD}:mods/dependencies.json" | python3 "$gpu/stack.py" list-key -; }
world_key() { [ -f out/newworld/plugin/ArgoniaNewWorld.esm ] && sha256sum < out/newworld/plugin/ArgoniaNewWorld.esm | cut -c1-16; }
# the commit and the game files the update copies: the newest whose game files passed (ready.json is the same mark with
# nothing owed; before the first copyable mark, it alone)
mark=$state/copyable.json; [ -f "$mark" ] || mark=$state/ready.json
# whole: the checked game files still hold what they checked, but the faces an update baked into them (SEAL_SKIP)
whole() { [ -n "${build:-}" ] && SEAL_SKIP=derived/argonia-faces/ python3 "$repo/tooling/seal_whole.py" "$state/seals/$build"; }
# a shader whose include no staged mod holds: said loudly, never a refusal (stack.py includes)
includes_said() { local i; i=$(python3 "$gpu/stack.py" includes 2>&1) || say "WARNING: the staged mods lack a file a shader includes, so that shader fails at every frame and slows the game: $(sed -n '/^SHADER INCLUDE MISSING/,$p' <<<"$i" | tail -n +2 | tr '\n' ';' | cut -c1-600)"; }
mods_moved() { [ "$(cat "$state/play-machine-mods.key" 2>/dev/null)" != "$(mods_key)" ]; }   # no record yet: sent once
map_moved() { [ "$(cat "$state/play-machine-map.key" 2>/dev/null)" != "$(world_key)" ]; }
# the world file and its map sent under the world's lock, so nothing writes it meanwhile, only from a world that stands as
# it was built (every layer against its record, tools/newworld/built.py: about 5 s) and only while the set <key>
# still names it as it is (path: the checked game files); [bo] skips that read, logged by its caller
send_world() {
  python3 -m tools.places.heavy_lock run --kind "play machine update: the world file sent" --world read --gb 0 -- \
    bash -c '"$1/tools/newworld/edit.sh" check || { echo "the world is not as it was built (above): nothing sent; tools/newworld/edit.sh state says what to put back" >&2; exit 3; }
             [ -n "$3" ] || SEAL_SKIP=derived/argonia-faces/ python3 "$1/tooling/seal_whole.py" "$2" || { echo "the world file changed since the checks read it: nothing sent" >&2; exit 3; }
             PLACES_NEXT=1 bash "$1/infra/gpu-box/lod.sh" send' _ "$repo" "$state/seals/$1" "${2:-}" || return $?
  world_key > "$state/play-machine-map.key"
}
# rooms of a kit place taken in before their reading (tools/places/kit_provisional.py): they are taken
# and their open pictures said loudly; one whose mark says a player is stranded or dropped (`strands`) stops the update. provisional_rooms <commit> [place...]
provisional_rooms() { local got rc; got=$(cd "$repo" && python3 -m tools.places.kit_provisional --update --at "$@" 2>&1); rc=$?
  while IFS= read -r l; do [ -z "$l" ] || owed+=("$l"); done <<<"$got"; return $rc; }
ready_field() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$mark" "$1" 2>/dev/null; }

# 1. the owner watching
. "$gpu/stream_guard.sh"
if [ $dry = 0 ]; then
  stream_guard || { say "Nothing changed: the owner is watching the play machine. Run again when he stops."; finish 4; }
  # the main tree stays at this run's commit until it ends (tooling/level_main.py held)
  mkdir -p "$state/hold-main"; : > "$state/hold-main/$$"
  # the dashboard's board says the play machine is being updated while this runs (tooling/board_refresh.py)
  touch "$state/play-machine-updating"; python3 "$repo/tooling/board_refresh.py" poke "update started" || true
else
  if [ $fast = 1 ]; then say "The owner watching the play machine: not read in a dry run; a fast update refuses while he watches."
  else say "The owner watching the play machine: $( [ "$(stream_state 2>/dev/null)" = streaming ] && echo yes || echo no)."; fi
fi

# 6. the far landscape and the map: every built place on them (owner, chat, 2026-12-28), after a full update and after a
# fast one that carried places. far_level <the set of game files copied> <commit>
far_level() {
  if [ $dry = 1 ]; then say "Far landscape and map: whatever was built or changed since the last edit would be put on them (lod.sh catch-up)."; return 0; fi
  local rc t=$SECONDS
  echo "== The far landscape and the map"
  LOD_PLACES="$state/seals/$1/places/plugin/ArgoniaNWPlaces.esp" bash "$gpu/lod.sh" catch-up "main at $2" 2>&1 | tee "$log"; rc=${PIPESTATUS[0]}
  if [ $rc = 0 ] && grep -q "nothing to edit" "$log"; then say "Far landscape and map: every built place was on them already."
  elif [ $rc = 0 ] && ! grep -q "^  FAIL\|^world map: .* [1-9][0-9]* faults" "$log"; then say "Far landscape and map: what was built or changed is on them ($(sed -n 's/^built places: //p' "$log" | tail -1))."
  else owed+=("the far landscape and the map are not level with the places copied: $(grep -E "FAIL|refused|lod.sh|farland" "$log" | tail -1 | cut -c1-200). Mend it and run infra/gpu-box/lod.sh catch-up (skill world-lod, section 10)"); fi
  times+=("the far landscape and the map: $(( SECONDS - t )) s")
}

# fast (--fast, on the owner's ask): the SKSE plugins, their inis, the settings page and argonia-skse alone; no proof
if [ $fast = 1 ]; then
  T=$SECONDS; times=()
  tick() { times+=("$1: $(( SECONDS - T )) s"); T=$SECONDS; }
  say "Fast update (on the owner's ask): no shared test, no start proof, no new-game proof, no game start; the next full update runs every proof."
  [ -n "${FAST_TIP:-}" ] || git fetch -q origin 2>/dev/null
  tip=${FAST_TIP:-$(git rev-parse origin/main 2>/dev/null)}
  [ -n "$tip" ] || { say "Nothing changed: origin/main could not be read."; finish 1; }
  # the game files: copied only when a ready version of this very commit exists and still holds its files
  [ -f "$state/copyable.json" ] && mark=$state/copyable.json
  ready=$(ready_field commit); build=$(ready_field build); seal=0
  [ "$ready" = "$tip" ] && [ -n "$build" ] && [ -d "$state/seals/$build" ] && whole 2>/dev/null && seal=1
  # everything that can stop it, read before anything is built (tooling/update_preflight.py); the machine is started
  # beside the build: it stops itself after 15 idle minutes, and its boot would stand between the build and the copy
  mstate=${FAST_MACHINE_STATE:-$(timeout 60 "$gpu/run.sh" streaming 2>/dev/null)}
  fbase=$(python3 "$repo/tooling/update_base.py" base 2>/dev/null)
  pf=$("$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)" "$repo/tooling/update_preflight.py" \
    ${fbase:+--base "$state/seals/$fbase"} --machine "$mstate" ${places//,/ }); pfrc=$?
  while IFS= read -r l; do [ -z "$l" ] || say "before anything is built: $l"; done <<<"$pf"
  if [ $pfrc != 0 ]; then say "Nothing changed on the play machine: a step above would stop the update."; finish 1; fi
  [ -z "$places" ] || provisional_rooms "$tip" ${places//,/ } || { say "Nothing changed on the play machine: a place asked for has a fault that strands or drops a player (above)."; finish 1; }
  if [ $dry = 0 ]; then "$gpu/run.sh" up >/dev/null 2>&1 & fi
  # the named places, built from this commit with only the checks chosen for them (tooling/fast_places.sh)
  if [ -n "$carry" ]; then
    [ -z "$places" ] || say "SKIPPED for the places ${places}: the shared test, every other place's checks, and their own checks but the door check, the plugin's links, the studio-to-game check and the draft check."
    if [ $quests = 1 ]; then say "SKIPPED for the quests: every quest check but the set check, the round trip and the read-back against each design (no talk reach, quest records, placements, starts, reach or start states)."
    else say "SKIPPED: the quest checks (the quests stay as last checked)."; fi
    if [ $dry = 1 ]; then
      fp=$(bash "$(dirname "$self")/fast_places.sh" "$tip" "${places:--}" "${qarg[@]}" --dry-run 2>&1); rc=$?
      while IFS= read -r l; do say "${l#fast places: }"; done <<<"$fp"
      [ $rc = 0 ] || finish 1
    else
      bash "$(dirname "$self")/fast_places.sh" "$tip" "${places:--}" "${qarg[@]}" 2>&1 | tee "$log"
      [ "${PIPESTATUS[0]}" = 0 ] || { say "Nothing changed on the play machine: ${carry} stopped at a chosen check or their build (above)."; finish 1; }
      build=$(sed -n 's/^fast set: //p' "$log" | tail -1); seal=1
      while IFS= read -r l; do times+=("$l"); done < <(sed -n 's/^fast places: \(.*: [0-9]* s\)$/\1/p' "$log")
    fi
    times+=("the carried places and the set, all the steps above from \"plans\" to \"new set\": $(( SECONDS - T )) s"); T=$SECONDS
  fi
  # the SKSE plugins: compiled only when the machine holds no build of exactly this source (skse_source.py key)
  want=$(python3 "$gpu/skse_source.py" key "$tip")
  stale=$(python3 "$gpu/skse_source.py" stale "$tip") && stale=""
  have=${FAST_MACHINE_SKSE_KEY:-}
  # the mods: argonia-skse alone when the mod list moved in that row alone since the last update
  rows=$(python3 - "$state/play-machine-deps.json" "$tip" <<'PY'
import json, subprocess, sys
try:
    old = {m["id"]: m for m in json.load(open(sys.argv[1]))["mods"]}
except (OSError, ValueError):
    print("all")
    sys.exit()
new = {m["id"]: m for m in json.loads(subprocess.run(["git", "show", f"{sys.argv[2]}:mods/dependencies.json"],
                                                     capture_output=True, text=True, check=True).stdout)["mods"]}
print("all" if {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)} - {"argonia-skse"} else "skse")
PY
)
  tick "plan"
  if [ $dry = 1 ]; then
    say "Commit: main at ${tip:0:9}."
    if [ -z "$stale" ]; then say "SKSE plugins: the recorded pack is of this source ($want): nothing compiled or packed."
    elif [ -n "$have" ] && [ "$have" = "$want" ]; then say "SKSE plugins: the machine's build is of this source ($want): packed, compile skipped."
    else say "SKSE plugins: ${stale#stale: }; compiled once on the machine unless its build is of source $want, then packed."; fi
    if [ "$rows" = skse ]; then say "Mods: argonia-skse alone fetched, staged and pushed; the other rows are not checked."
    else say "Mods: the mod list moved beyond argonia-skse since the last update: every changed mod fetched, staged and pushed."; fi
    say "Settings page (mcm/) and the inis: copied (only files that differ); the stack laid again; the game not started."
    if [ -n "$places" ] && map_moved; then say "World file: the machine holds another than the places are built over; it would be sent as it stands, nothing rebuilt."; fi
    if [ -n "$carry" ]; then say "Game files: the last version with ${carry} of ${tip:0:9} in it, copied and read back from Data; its start proof left for the next full update."
    elif [ $seal = 1 ]; then say "Game files: the ready version of ${tip:0:9} copied (build $build), its start proof left for the next full update."
    else say "Game files: no ready version of ${tip:0:9} (ready: ${ready:0:9}): the places and plugins stay as they are on the machine."; fi
    say "Proofs: none (no start proof, no new-game proof); his saves untouched."
    finish 0
  fi
  touch "$state/play-machine-updating"
  # mods to lay that are read here (stack.py plan's `read`; what the game alone reads bars nobody): lanes' runs that
  # read them wait from here until they are laid, never the update behind one of them
  lays_read() { [ "$(python3 "$1/infra/gpu-box/stack.py" plan 2>/dev/null | python3 -c 'import json,sys; print(len(json.load(sys.stdin)["read"]))' 2>/dev/null)" != 0 ]; }
  { [ -n "$stale" ] || lays_read "$repo"; } && echo $$ > "$state/update-lays"
  rt=$(mktemp -d "$HOME/.argonia/wt/upd-fast.XXXXXX"); rmdir "$rt"
  fail() { git worktree remove --force "$rt" 2>/dev/null; for t in "${times[@]}"; do say "  $t"; done; say "$1"; finish 1; }
  git worktree add -q --detach "$rt" "$tip" && "$gpu/run.sh" up >/dev/null || fail "The play machine could not be started; nothing was copied."
  tick "machine up"
  sha=""
  if [ -n "$stale" ]; then
    have=$("$gpu/run.sh" ps 'Get-Content C:\argonia\skse\out\windows-dev\skse.source -EA SilentlyContinue' 2>/dev/null | tr -d '\r\n ')
    if [ "$have" = "$want" ]; then say "SKSE plugins: the machine's build is of this source ($want): packed, not compiled."
    else
      (cd "$rt" && SKSE_ALLOW_LIVE=1 infra/gpu-box/skse_build.sh build >&2) \
        || fail "Our SKSE plugins did not compile on the play machine (C:\\argonia\\logs\\skse-build.log); nothing was copied."
      say "SKSE plugins: compiled once from main at ${tip:0:9}."
    fi
    tick "SKSE compile"
    pk=$(cd "$rt" && infra/gpu-box/skse_build.sh pack); sha=$(sed -n 's/^packed .* \([0-9a-f]\{64\}\)$/\1/p' <<<"$pk")
    [ -n "$sha" ] && (cd "$rt" && python3 infra/gpu-box/stack.py record-built argonia-skse "$sha") \
      || fail "Our SKSE plugins were not packed ($pk); nothing was copied."
    tick "SKSE pack"
  else say "SKSE plugins: the recorded pack is of this source: nothing compiled."; fi
  # staged from the one commit this run took at its start (ARGONIA_COPY_COMMIT): a landing since is the next update's
  export ARGONIA_COPY_COMMIT=$tip
  if [ "$rows" = skse ]; then
    (cd "$rt" && python3 infra/gpu-box/stack.py fetch --only argonia-skse && python3 infra/gpu-box/stack.py stage --ready \
      && python3 infra/gpu-box/stack.py push --only argonia-skse) || fail "argonia-skse could not be copied (above)."
    say "Mods: argonia-skse alone fetched, staged and pushed; the other rows not checked."
  else
    (cd "$rt" && python3 infra/gpu-box/stack.py fetch --owed) || fail "The mods could not be copied (above)."
    lays_read "$rt" || rm -f "$state/update-lays"   # the archives are here now, and what they hold is known
    (cd "$rt" && python3 infra/gpu-box/stack.py stage --ready && python3 infra/gpu-box/stack.py push) || fail "The mods could not be copied (above)."
    say "Mods: the mod list moved beyond argonia-skse: every changed mod copied."
    includes_said
  fi
  rm -f "$state/update-lays"
  cp "$rt/mods/dependencies.json" "$state/play-machine-deps.json"   # only now: a run stopped before the push owes them still
  sha256sum < "$state/play-machine-deps.json" | cut -c1-16 > "$state/play-machine-mods.key"
  tick "mods"
  if [ -n "$places" ] && map_moved; then
    # the places plugin stands on this machine's world file: the machine's older copy would leave it over other records
    send_world "$build" || fail "The world file the places were built over could not be sent (above); the places were not copied."
    say "World file: the machine held another; the one the places were built over was sent as it stands (nothing rebuilt)."
    tick "world file"
  fi
  if [ $seal = 1 ]; then
    PLACES_NO_PROOF=1 DEPLOY_STREAM_WAITED=1 bash "$gpu/places_deploy.sh" --seal="${build}" 2>&1 | tee "$log" \
      || fail "Copying the game files stopped part way (above)."
    say "Game files of main at ${tip:0:9}: copied (only files that differ); the start proof left for the next full update."
    tick "game files"
  else say "Game files: no ready version of ${tip:0:9}: the places and plugins stay as they are on the machine."; fi
  # the settings page, then the stack laid with the new pack into Data; the game is not started
  ( . "$gpu/deploy_keys.sh"; run="$gpu/run.sh"; . "$gpu/readback.sh"
    sync_dir "$rt/mcm" C:/argonia/ours/derived-NewWorld/argonia-mcm argonia-mcm MCM &&
    "$run" ps 'Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % { $_.Kill(); $_.WaitForExit(60000) | Out-Null }' &&
    stack_on_world NewWorld ) || fail "The settings page or the stack could not be laid (above)."
  say "Settings page and inis: copied; the stack laid; the game not started."
  tick "settings page and stack"
  git worktree remove --force "$rt" 2>/dev/null
  if [ -n "$sha" ]; then
    (python3 infra/gpu-box/stack.py record-built argonia-skse "$sha" \
      && tooling/lane_commit.sh -m "Our SKSE plugins built on the play machine from main at ${tip:0:9} and recorded (pack ${sha:0:12}, fast update)" -- mods/dependencies.json) \
      && say "Our SKSE plugins: pack ${sha:0:12} recorded on main." \
      || say "Our SKSE plugins: pack ${sha:0:12} copied, not recorded on main: python3 infra/gpu-box/stack.py record-built argonia-skse $sha, then tooling/lane_commit.sh -- mods/dependencies.json."
  fi
  python3 - "$state/play-machine.json" "$tip" "$seal" "$build" <<'PY'
import json, sys, time
p, tip, seal, build = sys.argv[1:]
try:
    d = json.load(open(p))
except (OSError, ValueError):
    d = {}
if seal == "1":
    d.update(commit=tip, build=build)
d.update(skse_commit=tip, fast=True, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
json.dump(d, open(p, "w"))
PY
  if [ -n "$carry" ]; then say "Cards: not marked deployed by this fast update (only ${carry} went); the next full update marks them."
  elif [ $seal = 1 ]; then
    while IFS= read -r l; do say "$l"; done < <(python3 tooling/work_status.py deployed "$tip" 2>&1 | grep -E "^(deployed|landed with no commit)")
  else say "Cards: not marked deployed (the game files were not copied); the SKSE plugins and settings page of ${tip:0:9} are on the machine."; fi
  [ -z "$places" ] || far_level "$build" "${tip:0:9}"
  say "Seconds by step:"; for t in "${times[@]}"; do say "  $t"; done
  finish 0
fi

# 1b. the staged mods whole: a file the game reaches missing from them is said loudly in the summary, never a refusal
# (no tool refuses an update: owner, 2026-12-08); the shared test is red on it too (places_deploy.sh)
if ! sr=$(python3 "$repo/tooling/stack_record.py" check 2>&1); then
  say "WARNING: $(tail -1 <<<"$sr" | cut -d' ' -f1) files of the staged mods are missing from the disk: the game may draw nothing where they are used. Stage those mods again: python3 infra/gpu-box/stack.py stage --again \$(python3 tooling/stack_record.py rows). By mod: $(head -3 <<<"$sr" | tr '\n' ';')"
  echo "$sr" | head -20
fi

# 2. the commit copied: main's newest, pinned as this update starts (a landing meanwhile changes nothing here), with
# the game files checked from it; checked first, at the top class, when its mark is of another commit or its checked
# game files no longer hold what they checked (the world file rewritten since)
mark_read() { [ -f "$state/copyable.json" ] && mark=$state/copyable.json; ready=$(ready_field commit); build=$(ready_field build); }
mark_read
git fetch -q origin 2>/dev/null; tip=$(git rev-parse origin/main 2>/dev/null)
# read before anything is built, of the commit that would be copied; an older version copied in its place is read below
stranded() { say "Nothing changed on the play machine: a place has a fault that strands or drops a player (above); once it is cured its agent takes the word off (skill place-kit-intake, A fault that strands a player)."; finish 1; }
[ -z "$tip" ] || provisional_rooms "$tip" || stranded
if [ -n "$bo" ] && { [ $dry = 0 ] || [ $bonly = 1 ]; } && [ -n "$tip" ]; then
  # every game file of the set (the places, Argonia.esp with its loading screens and menus' records, the map markers,
  # the scenes, the quests, the scripts compiled, the faces, the made textures and meshes, the settings page) built
  # from main's newest commit by the shared test's own build steps and step keys in its tree, every check skipped and
  # logged (ready_build.sh READY_BUILD_ONLY); kept: each build's own success and the read-back below
  echo "== BLACKOUT: building every game file of main at ${tip:0:9}, no check (ready_build.sh READY_BUILD_ONLY)"
  bolog "shared test pass of the copied commit" "READY_FINAL=1 READY_PIN=$tip tooling/ready_build.sh"
  READY_BUILD_ONLY=1 READY_FINAL=1 READY_PIN=$tip "$repo/tooling/ready_build.sh" 2>&1 | tee "$log"; brc=${PIPESTATUS[0]}
  build=$(sed -n 's/^build-only set: //p' "$log" | tail -1)
  [ "$brc" = 0 ] && [ -n "$build" ] || { say "Nothing changed on the play machine: main at ${tip:0:9}'s game files did not build (above; a script changed since its compile needs the compile session first)."; finish 1; }
  same=(); grep -q "^checked game files $build: already whole, kept as it is" "$log" && same=(--same)
  grep -q "built from main ${tip:0:9}" "$log" || { say "Nothing changed on the play machine: the build's log does not say it built main at ${tip:0:9}."; finish 1; }
  python3 "$repo/tooling/blackout.py" readback "$state/seals/$build" "$tip" "${same[@]}" --list 2>&1 | tee -a "$log"; rrc=${PIPESTATUS[0]}
  [ "$rrc" = 0 ] || { say "Nothing changed on the play machine: the set $build built from main at ${tip:0:9} does not read back (above)."; finish 1; }
  ready=$tip
  say "BLACKOUT: every game file of main at ${ready:0:9} built and read back (set $build); no check ran on them."
  [ $bonly = 0 ] || { say "Built only (--build-only): the play machine untouched; the update copies set $build."; finish 0; }
elif [ $dry = 0 ] && [ -n "$tip" ] && { [ "$ready" != "$tip" ] || ! whole 2>/dev/null; }; then
  while [ "$(cat "$HOME/.argonia/jobs/ready-build.state" 2>/dev/null)" = running ]; do
    "$repo/tooling/job_guard.sh" wait ready-build >/dev/null 2>&1 || true
  done
  mark_read
  if [ "$ready" != "$tip" ] || ! whole 2>/dev/null; then
    echo "== Checking main at ${tip:0:9}, the commit this update copies (the last version checked was ${ready:0:9})"
    READY_FINAL=1 READY_PIN=$tip "$repo/tooling/ready_build.sh" | tee "$log"
    mark_read
    if [ "$ready" != "$tip" ]; then
      # main's newest failed a place or quest check: the newest version that passed is copied, if its files are whole
      whole 2>/dev/null || { say "Nothing changed on the play machine: main at ${tip:0:9} failed its place or quest checks (above; the notice names the faults), and no earlier checked version still holds its files."; finish 1; }
      owed+=("main's newest commit ${tip:0:9} failed its place or quest checks (above): main at ${ready:0:9}, the newest that passed, is copied instead")
    fi
  fi
elif [ $dry = 1 ] && [ -n "$tip" ] && [ "$ready" != "$tip" ]; then
  say "The ready version is main at ${ready:0:9}, not its newest commit ${tip:0:9}: the update would check ${tip:0:9} first and copy only that."
fi
# what the checks of the copied version owe, said first
while IFS= read -r l; do [ -n "$l" ] && owed+=("$l"); done < <(python3 -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1])).get("owed", [])))' "$mark" 2>/dev/null)
[ -z "$ready" ] || [ "$ready" = "$tip" ] || [ $dry = 1 ] || provisional_rooms "$ready" || stranded
if [ -z "$bo" ] && { [ -z "$ready" ] || [ ! -d "$state/seals/$build" ]; }; then
  if [ $dry = 1 ]; then say "No version of main is ready yet: the update would make one first (about 5 to 15 minutes)."; ready=""
  else
    echo "== No version of main is ready yet: making one now"
    "$repo/tooling/ready_build.sh" | tee "$log"
    mark_read
    [ -n "$ready" ] || { say "Nothing changed on the play machine: main failed its checks (above; the notice names the faults)."; finish 1; }
  fi
fi
if [ -n "$bo" ] && [ -n "$ready" ]; then
  bolog "the version's table" "python3 tooling/ready_table.py $state/seals/$build"
  bolog "his save checked against the game files" "python3 -m tools.savecarry.update_check --seal $state/seals/$build"
elif [ -n "$ready" ]; then
  missing=$(git log --format='%h %s' "$ready..HEAD" -- newworld plugin papyrus tools mods infra 2>/dev/null | cut -c1-90)
  say "Ready version: main at ${ready:0:9}, checked $(ready_field at). What it was judged on:"
  # the table inside the game files: every place, each check, the game files each was run against; a row not green,
  # or judged against other game files, and nothing is copied
  if ! table=$(python3 "$repo/tooling/ready_table.py" "$state/seals/$build"); then
    while IFS= read -r l; do say "$l"; done <<<"$table"
    say "Nothing changed on the play machine: the version's table is not all green against its own game files."; finish 1
  fi
  while IFS= read -r l; do say "$l"; done <<<"$table"
  if [ -n "$missing" ]; then
    say "Changes on main not in it yet ($(grep -c . <<<"$missing"); the background check is making them ready or found faults in them):"
    while IFS= read -r l; do say "    $l"; done < <(head -5 <<<"$missing")
  else say "Every change on main is in it."; fi
  # his playthrough (#128 item 5): his newest save copied, never written, and checked against these game files;
  # it only says, never stops the update (docs/design/save-carry.md)
  while IFS= read -r l; do say "$l"; done < <(cd "$repo" && timeout 300 python3 -m tools.savecarry.update_check --seal "$state/seals/$build" 2>&1 | tail -5)
fi

# 3. our SKSE plugins, the mods and the profile, from a tree of the ready commit's own: never the main working tree,
# which may stand behind or ahead of what the shared test made ready
skse_why=""; [ -n "$ready" ] && ! skse_why=$(python3 "$gpu/skse_source.py" stale "$ready") || skse_why=""
rebuilt=0
if mods_moved || [ -n "$skse_why" ]; then
  if [ $dry = 1 ]; then
    [ -z "$skse_why" ] || say "Our SKSE plugins: ${skse_why#stale: }; they would be compiled on the play machine, packed, recorded on main and copied."
    mods_moved && say "Mods: the mod list changed since the play machine's last update; the changed mods and the game profile would be copied."
  else
    echo "== Our SKSE plugins, the mods and the game profile"
    echo $$ > "$state/update-lays"     # lanes' runs that read the mods wait from here until they are laid
    rt=$(mktemp -d "$HOME/.argonia/wt/upd-mods.XXXXXX"); rmdir "$rt"
    fail() { git worktree remove --force "$rt" 2>/dev/null; say "$1"; finish 1; }
    git worktree add -q --detach "$rt" "$ready" && "$gpu/run.sh" up >/dev/null || fail "The play machine could not be started; nothing was copied."
    if [ -n "$skse_why" ]; then
      # compiled on the machine from the ready commit's skse/ (the build writes the source key), packed beside the
      # other packs, recorded in the tree the mods are copied from, then on main
      echo "== Compiling our SKSE plugins (${skse_why#stale: })"
      pk=$(cd "$rt" && SKSE_ALLOW_LIVE=1 infra/gpu-box/skse_build.sh build >&2 && infra/gpu-box/skse_build.sh pack) \
        || fail "Our SKSE plugins did not compile on the play machine (C:\\argonia\\logs\\skse-build.log); nothing was copied."
      sha=$(sed -n 's/^packed .* \([0-9a-f]\{64\}\)$/\1/p' <<<"$pk")
      [ -n "$sha" ] && (cd "$rt" && python3 infra/gpu-box/stack.py record-built argonia-skse "$sha") \
        || fail "Our SKSE plugins compiled but were not packed ($pk); nothing was copied."
      rebuilt=1
    fi
    cp "$rt/mods/dependencies.json" "$state/play-machine-deps.next"   # the record itself only once they are pushed
    (cd "$rt" && python3 infra/gpu-box/stack.py fetch --owed && cmp -s mods/dependencies.json "$state/play-machine-deps.next" \
        && ARGONIA_COPY_COMMIT=${bo:+$ready} python3 infra/gpu-box/stack.py stage --ready && python3 infra/gpu-box/stack.py push) \
      || fail "The mods could not be copied (above); nothing else was copied, so the machine is as it was."
    git worktree remove --force "$rt" 2>/dev/null
    rm -f "$state/update-lays"
    mv "$state/play-machine-deps.next" "$state/play-machine-deps.json"
    sha256sum < "$state/play-machine-deps.json" | cut -c1-16 > "$state/play-machine-mods.key"
    say "Mods: the changed mods and the game profile were copied."
    includes_said
    if [ $rebuilt = 1 ]; then
      # main records the pack the machine now holds, so the next update finds it current
      (cd "$repo" && python3 infra/gpu-box/stack.py record-built argonia-skse "$sha" \
        && tooling/lane_commit.sh -m "Our SKSE plugins built on the play machine from main at ${ready:0:9} and recorded (pack ${sha:0:12})" -- mods/dependencies.json) \
        && say "Our SKSE plugins: compiled on the play machine from main at ${ready:0:9}, packed (${sha:0:12}), copied and recorded on main." \
        || say "Our SKSE plugins: compiled, packed (${sha:0:12}) and copied, but main's record of the pack was not committed: run python3 infra/gpu-box/stack.py record-built argonia-skse $sha, then tooling/lane_commit.sh -- mods/dependencies.json."
    fi
  fi
else say "Our SKSE plugins and the mods: unchanged since the play machine's last update."; fi

# 4. the world file and its map, sent as the checks read it: never written here (2026-12-10: the map step wrote the map
# into it after the checks, and the places' copy then refused); found whole and sent under the world's lock, so a
# rebuild waits for the send, and a file rewritten since the checks is never sent (path: the checked game files)
if [ -z "$(world_key)" ]; then say "World file: none on this machine; skipped."
elif map_moved; then
  if [ $dry = 1 ]; then say "World file: changed since the last update; it would be sent as the checks read it."
  else
    echo "== The world file and its map"
    "$gpu/run.sh" up >/dev/null || { say "The play machine could not be started; the world file and the places were not copied."; finish 1; }
    [ -z "$bo" ] || bolog "the world file is the one the checks read" "python3 tooling/seal_whole.py $state/seals/$build"
    send_world "$build" "$bo"; rc=$?
    [ $rc = 3 ] && { say "Nothing more was copied: the world file was rewritten after the checks read it (above); the next update checks it first."; finish 1; }
    [ $rc = 0 ] || { say "The world file could not be sent (above); the places were not copied."; finish 1; }
    say "World file and its map: sent as the checks read them."
  fi
else say "World file: unchanged since the last update."; fi

# 5. places, quests, scenes, scripts, faces; the game started
if [ $dry = 1 ]; then
  if [ -n "$build" ] && [ -d "$state/seals/$build" ]; then
    say "Places and plugins: what copying the ready version would do now:"
    while IFS= read -r l; do say "  $l"; done < <(bash "$gpu/places_deploy.sh" --seal="$build" --dry-run 2>&1 | grep -E "^\s+(step|folder)" | sed 's/^ *//')
  fi
else
  echo "== Copying the ready version onto the play machine"
  [ -z "$bo" ] || bolog "start proof" "bash infra/gpu-box/places_deploy.sh --seal=$build"
  env ${bo:+PLACES_NO_PROOF=1} bash "$gpu/places_deploy.sh" --seal="$build" 2>&1 | tee "$log" || { say "Copying stopped part way (above); run the update again: it carries on where it stopped."; finish 1; }
  say "Places, quests, scenes, scripts and faces of main at ${ready:0:9}: copied (only files that differ); the game reached its main menu."
  # what the play machine now holds, read by the board and the session's list (tooling/projection.py play_machine)
  gf=$(python3 -c 'import json,sys; print((json.load(open(sys.argv[1])).get("judged") or {}).get("game_files", ""))' "$mark" 2>/dev/null)
  printf '{"commit": "%s", "build": "%s", "game_files": "%s", "at": "%s"}\n' "$ready" "$build" "$gf" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$state/play-machine.json"
  # each of our SKSE plugins as the game loaded it, read from its SKSE log at the start proof (a start of its own when
  # the proof was done for this build already and the plugins were compiled again)
  if ! grep -q "step start-proof: start" "$log" && [ $rebuilt = 1 ]; then python3 "$gpu/stack.py" menu --world NewWorld >> "$log" 2>&1 || true; fi
  if [ -n "$bo" ]; then bolog "our SKSE plugins loaded" "python3 infra/gpu-box/skse_source.py loaded"
  elif grep -q "loaded correctly" "$log"; then
    got=$(python3 "$gpu/skse_source.py" loaded < "$log"); rc=$?
    while IFS= read -r l; do say "${l^}."; done <<<"$got"
    [ $rc = 0 ] || { say "The game started without one of our SKSE plugins (above): the update is not complete."; finish 1; }
  else say "Our SKSE plugins: the game was not started again (its start proof was done for this build)."; fi
  # the game's load order as it numbers forms: the start states type their form ids by it (tools/questform/startstate.py)
  bash "$gpu/load_order.sh" "$state/loadorder.json" 2>/dev/null || say "The game's load order could not be read: start states keep the last one read."
  # a new game, Done by its key at the race menu, and the game running on after it: reported, never refusing the update
  if [ -n "$bo" ]; then bolog "new-game proof" "HAND_ALLOW_BUILD=1 bash tools/ingame/newgame_proof.sh"
  else while IFS= read -r l; do say "$l"; done < <(HAND_ALLOW_BUILD=1 bash "$repo/tools/ingame/newgame_proof.sh" 2>/dev/null | tail -2); fi
  # every piece of work that reached main at or before this version is now on the play machine: its step is marked
  while IFS= read -r l; do say "$l"; done < <(cd "$repo" && python3 tooling/work_status.py deployed "$ready" 2>&1 | grep -E "^(deployed|landed with no commit)")
fi

# the play machine's C: tidied: installers, temp, old logs; the SKSE build tree under the 30 GB floor (infra/gpu-box/tidy.ps1)
while IFS= read -r l; do say "$l"; done < <(bash "$gpu/run.sh" ps 'powershell -ExecutionPolicy Bypass -File C:\argonia\infra\tidy.ps1' 2>&1 | tr -d '\r' | grep -E '^tidy: (C:|STILL)')
far_level "$build" "${ready:0:9}"
[ -z "$bo" ] || say "BLACKOUT: skipped $bon checks, kept: assets guard, build (python3 tooling/blackout.py off restores them)"
finish 0
