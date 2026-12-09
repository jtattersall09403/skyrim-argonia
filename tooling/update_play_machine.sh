#!/usr/bin/env bash
# Update the play machine: copy the newest ready version of main onto it, start the game, and say what went on.
#
#   tooling/update_play_machine.sh            update the play machine now
#   tooling/update_play_machine.sh --dry-run  say what an update would do now; copy nothing, start nothing
#
# The lead runs it once per turn of the loop, when nothing is being fixed and main is ready (tools/ingame/walklist.py
# wakes it: "a full update is ready"), then one session walks every card on it. Main is kept ready by a background
# job started whenever a change reaches main (tooling/ready_build.sh): it makes the game files for what changed and
# checks them; this command builds nothing unless no version has ever been ready. In order:
#   1. It refuses while the owner is watching the play machine (a connected Moonlight or DCV viewer).
#   2. It takes the newest ready version, and says which changes on main are not in it yet.
#   3. Our SKSE plugins, compiled on the play machine, packed and recorded on main, when their source differs from
#      what the recorded pack was built from (infra/gpu-box/skse_source.py); then the mods and the game profile, when
#      the mod list changed since the play machine's last update.
#   4. The world file and its map, when the world file changed since the map was last made: the map made again on it (the
#      map alone, never the far landscape), then the world file sent (lod.sh send: each file only when the machine's
#      copy differs); the places' copy reads the world file back from the game's Data folder.
#   5. The places, quests, scenes, scripts and faces of the ready version (only files that differ), then the game is
#      started and checked to reach its main menu, each of our SKSE plugins read from the game's SKSE log as loaded.
#   6. The far landscape (LOD) is never built or copied here: it is made once at the very end.
# It ends with one summary: what went on, what was skipped and why, what failed.
set -uo pipefail
# the play machine waits on this: its heavy steps go ahead of every waiting lane step (tools/places/heavy_lock.py)
export ARGONIA_HEAVY_PRIORITY=1
self=$(readlink -f "$0")   # this file, read for --help before the cd below moves the relative path elsewhere
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}; cd "$repo" || exit 1
gpu=$repo/infra/gpu-box
state=${ARGONIA_STATE:-$HOME/.argonia/state}
dry=0; [ "${1:-}" = --dry-run ] && dry=1
case "${1:-}" in -h|--help) sed -n '2,/^set -uo/p' "$self" | sed '$d'; exit 0 ;; esac
log=$(mktemp); summary=()
say() { summary+=("$1"); }
finish() { echo; echo "Summary:"; for s in "${summary[@]}"; do echo "  - $s"; done; rm -f "$log"
  if [ $dry = 0 ]; then rm -f "$state/play-machine-updating"; python3 "$repo/tooling/board_refresh.py" poke "update ended" || true; fi
  exit "$1"; }
mods_key() { git show "${ready:-HEAD}:mods/dependencies.json" | sha256sum | cut -c1-16; }   # the ready commit's list
world_key() { [ -f out/newworld/plugin/ArgoniaNewWorld.esm ] && sha256sum < out/newworld/plugin/ArgoniaNewWorld.esm | cut -c1-16; }
mods_moved() { [ "$(cat "$state/play-machine-mods.key" 2>/dev/null)" != "$(mods_key)" ]; }   # no record yet: sent once
map_moved() { [ "$(cat "$state/play-machine-map.key" 2>/dev/null)" != "$(world_key)" ]; }
ready_field() { python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])' "$state/ready.json" "$1" 2>/dev/null; }

# 1. the owner watching
. "$gpu/stream_guard.sh"
if [ $dry = 0 ]; then
  stream_guard || { say "Nothing changed: the owner is watching the play machine. Run again when he stops."; finish 4; }
  # the dashboard's board says the play machine is being updated while this runs (tooling/board_refresh.py)
  touch "$state/play-machine-updating"; python3 "$repo/tooling/board_refresh.py" poke "update started" || true
else
  say "The owner watching the play machine: $( [ "$(stream_state 2>/dev/null)" = streaming ] && echo yes || echo no)."
fi

# 1b. the staged mods whole: a file the game reaches missing from them is said loudly in the summary, never a refusal
# (no tool refuses an update: owner, 2026-12-08); the shared test is red on it too (places_deploy.sh)
if ! sr=$(python3 "$repo/tooling/stack_record.py" check 2>&1); then
  say "WARNING: $(tail -1 <<<"$sr" | cut -d' ' -f1) files of the staged mods are missing from the disk: the game may draw nothing where they are used. Stage those mods again: python3 infra/gpu-box/stack.py stage --again \$(python3 tooling/stack_record.py rows). By mod: $(head -3 <<<"$sr" | tr '\n' ';')"
  echo "$sr" | head -20
fi

# 2. a pass of the shared test on the exact commit copied: main's newest. A ready version of an earlier commit is never
# copied: a pass running in the background ends first, then main's newest commit is checked at the top class
ready=$(ready_field commit); build=$(ready_field build)
git fetch -q origin 2>/dev/null; tip=$(git rev-parse origin/main 2>/dev/null)
if [ $dry = 0 ] && [ -n "$tip" ] && [ "$ready" != "$tip" ]; then
  while [ "$(cat "$HOME/.argonia/jobs/ready-build.state" 2>/dev/null)" = running ]; do
    "$repo/tooling/job_guard.sh" wait ready-build >/dev/null 2>&1 || true
  done
  ready=$(ready_field commit)
  if [ "$ready" != "$tip" ]; then
    echo "== Checking main at ${tip:0:9}, the commit this update copies (the last ready version was ${ready:0:9})"
    READY_FINAL=1 "$repo/tooling/ready_build.sh" | tee "$log"
    ready=$(ready_field commit); build=$(ready_field build)
    [ "$ready" = "$tip" ] || { say "Nothing changed on the play machine: main at ${tip:0:9} failed its checks (above; the notice names the faults)."; finish 1; }
  fi
  build=$(ready_field build)
elif [ $dry = 1 ] && [ -n "$tip" ] && [ "$ready" != "$tip" ]; then
  say "The ready version is main at ${ready:0:9}, not its newest commit ${tip:0:9}: the update would check ${tip:0:9} first and copy only that."
fi
if [ -z "$ready" ] || [ ! -d "$state/seals/$build" ]; then
  if [ $dry = 1 ]; then say "No version of main is ready yet: the update would make one first (about 5 to 15 minutes)."; ready=""
  else
    echo "== No version of main is ready yet: making one now"
    "$repo/tooling/ready_build.sh" | tee "$log"
    ready=$(ready_field commit); build=$(ready_field build)
    [ -n "$ready" ] || { say "Nothing changed on the play machine: main failed its checks (above; the notice names the faults)."; finish 1; }
  fi
fi
if [ -n "$ready" ]; then
  missing=$(git log --format='%h %s' "$ready..HEAD" -- newworld plugin papyrus tools mods infra 2>/dev/null | cut -c1-90)
  say "Ready version: main at ${ready:0:9}, checked $(ready_field at). What it was judged on:"
  # the table inside the game files: every place, each check, the game files each was run against; a row not green,
  # or judged against other game files, and nothing is copied
  if ! table=$(python3 "$repo/tooling/ready_table.py" "$state/seals/$build"); then
    while IFS= read -r l; do say "$l"; done <<<"$table"
    say "Nothing changed on the play machine: the ready version's table is not all green against its own game files."; finish 1
  fi
  while IFS= read -r l; do say "$l"; done <<<"$table"
  if [ -n "$missing" ]; then
    say "Changes on main not in it yet ($(grep -c . <<<"$missing"); the background check is making them ready or found faults in them):"
    while IFS= read -r l; do say "    $l"; done < <(head -5 <<<"$missing")
  else say "Every change on main is in it."; fi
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
    cp "$rt/mods/dependencies.json" "$state/play-machine-deps.json"
    (cd "$rt" && python3 infra/gpu-box/stack.py fetch && cmp -s mods/dependencies.json "$state/play-machine-deps.json" \
        && python3 infra/gpu-box/stack.py stage --ready && python3 infra/gpu-box/stack.py push) \
      || fail "The mods could not be copied (above); nothing else was copied, so the machine is as it was."
    git worktree remove --force "$rt" 2>/dev/null
    sha256sum < "$state/play-machine-deps.json" | cut -c1-16 > "$state/play-machine-mods.key"
    say "Mods: the changed mods and the game profile were copied."
    if [ $rebuilt = 1 ]; then
      # main records the pack the machine now holds, so the next update finds it current
      (cd "$repo" && python3 infra/gpu-box/stack.py record-built argonia-skse "$sha" \
        && tooling/lane_commit.sh -m "Our SKSE plugins built on the play machine from main at ${ready:0:9} and recorded (pack ${sha:0:12})" -- mods/dependencies.json) \
        && say "Our SKSE plugins: compiled on the play machine from main at ${ready:0:9}, packed (${sha:0:12}), copied and recorded on main." \
        || say "Our SKSE plugins: compiled, packed (${sha:0:12}) and copied, but main's record of the pack was not committed: run python3 infra/gpu-box/stack.py record-built argonia-skse $sha, then tooling/lane_commit.sh -- mods/dependencies.json."
    fi
  fi
else say "Our SKSE plugins and the mods: unchanged since the play machine's last update."; fi

# 4. the world map
if [ -z "$(world_key)" ]; then say "World map: no world file on this machine; skipped."
elif map_moved; then
  if [ $dry = 1 ]; then say "World map: the world file changed since the map was made; it would be made again and the world file sent."
  else
    echo "== The world map"
    bash "$gpu/lod.sh" map-only || { say "The world map failed (above); the places were not copied."; finish 1; }
    "$gpu/run.sh" up >/dev/null && PLACES_NEXT=1 bash "$gpu/lod.sh" send \
      || { say "The world file could not be sent (above); the places were not copied."; finish 1; }
    world_key > "$state/play-machine-map.key"; say "World map: made again for the new world file, and the world file sent."
  fi
else say "World map: current."; fi

# 5. places, quests, scenes, scripts, faces; the game started
if [ $dry = 1 ]; then
  if [ -n "$build" ] && [ -d "$state/seals/$build" ]; then
    say "Places and plugins: what copying the ready version would do now:"
    while IFS= read -r l; do say "  $l"; done < <(bash "$gpu/places_deploy.sh" --seal="$build" --dry-run 2>&1 | grep -E "^\s+(step|folder)" | sed 's/^ *//')
  fi
else
  echo "== Copying the ready version onto the play machine"
  bash "$gpu/places_deploy.sh" --seal="$build" 2>&1 | tee "$log" || { say "Copying stopped part way (above); run the update again: it carries on where it stopped."; finish 1; }
  say "Places, quests, scenes, scripts and faces of main at ${ready:0:9}: copied (only files that differ); the game reached its main menu."
  # what the play machine now holds, read by the board and the session's list (tooling/projection.py play_machine)
  gf=$(python3 -c 'import json,sys; print((json.load(open(sys.argv[1])).get("judged") or {}).get("game_files", ""))' "$state/ready.json" 2>/dev/null)
  printf '{"commit": "%s", "build": "%s", "game_files": "%s", "at": "%s"}\n' "$ready" "$build" "$gf" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$state/play-machine.json"
  # each of our SKSE plugins as the game loaded it, read from its SKSE log at the start proof (a start of its own when
  # the proof was done for this build already and the plugins were compiled again)
  if ! grep -q "step start-proof: start" "$log" && [ $rebuilt = 1 ]; then python3 "$gpu/stack.py" menu --world NewWorld >> "$log" 2>&1 || true; fi
  if grep -q "loaded correctly" "$log"; then
    got=$(python3 "$gpu/skse_source.py" loaded < "$log"); rc=$?
    while IFS= read -r l; do say "${l^}."; done <<<"$got"
    [ $rc = 0 ] || { say "The game started without one of our SKSE plugins (above): the update is not complete."; finish 1; }
  else say "Our SKSE plugins: the game was not started again (its start proof was done for this build)."; fi
  # the game's load order as it numbers forms: the start states type their form ids by it (tools/questform/startstate.py)
  bash "$gpu/load_order.sh" "$state/loadorder.json" 2>/dev/null || say "The game's load order could not be read: start states keep the last one read."
  # a new game, Done by its key at the race menu, and the game running on after it: reported, never refusing the update
  while IFS= read -r l; do say "$l"; done < <(HAND_ALLOW_BUILD=1 bash "$repo/tools/ingame/newgame_proof.sh" 2>/dev/null | tail -2)
  # every piece of work that reached main at or before this version is now on the play machine: its step is marked
  while IFS= read -r l; do say "$l"; done < <(cd "$repo" && python3 tooling/work_status.py deployed "$ready" 2>&1 | grep -E "^(deployed|landed with no commit)")
fi

# 6. the far landscape
say "Far landscape (LOD): not copied; it is made once at the very end."
finish 0
