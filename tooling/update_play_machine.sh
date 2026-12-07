#!/usr/bin/env bash
# Update the play machine: copy the newest ready version of main onto it, start the game, and say what went on.
#
#   tooling/update_play_machine.sh            update the play machine now
#   tooling/update_play_machine.sh --dry-run  say what an update would do now; copy nothing, start nothing
#
# A walker runs it at the start of its turn (tooling/walk_queue.py next says so). Main is kept ready by a background
# job started whenever a change reaches main (tooling/ready_build.sh): it makes the game files for what changed and
# checks them; this command builds nothing unless no version has ever been ready. In order:
#   1. It refuses while the owner is watching the play machine (a connected Moonlight or DCV viewer).
#   2. It takes the newest ready version, and says which changes on main are not in it yet. If the walk at the head
#      of the walk queue needs a change that is not in it, it says so and copies nothing.
#   3. The mods and the game profile, when mods/dependencies.json changed since the play machine's last update.
#   4. The world file and its map, when the world file changed since the map was last made: the map made again on it (the
#      map alone, never the far landscape), then the world file sent (lod.sh send: each file only when the machine's
#      copy differs); the places' lay reads the world file back from the game's Data folder.
#   5. The places, quests, scenes, scripts and faces of the ready version (only files that differ), then the game is
#      started and checked to reach its main menu.
#   6. The far landscape (LOD) is never built or copied here: it is made once at the very end.
# It ends with one summary: what went on, what was skipped and why, what failed.
set -uo pipefail
# the play machine waits on this: its heavy steps go ahead of every waiting lane step (tools/places/heavy_lock.py)
export ARGONIA_HEAVY_PRIORITY=1
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}; cd "$repo" || exit 1
gpu=$repo/infra/gpu-box
state=${ARGONIA_STATE:-$HOME/.argonia/state}
dry=0; [ "${1:-}" = --dry-run ] && dry=1
case "${1:-}" in -h|--help) sed -n '2,19p' "$0"; exit 0 ;; esac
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

# 2. the newest ready version
ready=$(ready_field commit); build=$(ready_field build)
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
  # the walk at the head of the queue: a commit it needs must be in the ready version
  need=$(python3 tooling/walk_queue.py need 2>/dev/null || true)
  if [[ "$need" =~ ^[0-9a-f]{7,40}$ ]] && ! git merge-base --is-ancestor "$need" "$ready" 2>/dev/null; then
    say "The walk now due needs main at ${need:0:9}, which is not ready yet: nothing copied. The walk queue's next walker whose change is ready can go first."
    finish 3
  fi
fi

# 3. mods and profile
if mods_moved; then
  if [ $dry = 1 ]; then say "Mods: the mod list changed since the play machine's last update; the changed mods and the game profile would be copied."
  else
    echo "== Mods and the game profile"
    # the mods as the ready commit has them, from a tree of its own at that commit: never the main working tree,
    # which may stand behind or ahead of what the shared test made ready
    rt=$(mktemp -d "$HOME/.argonia/wt/upd-mods.XXXXXX"); rmdir "$rt"
    git worktree add -q --detach "$rt" "$ready" \
      && "$gpu/run.sh" up >/dev/null && (cd "$rt" && python3 infra/gpu-box/stack.py fetch \
        && git diff --quiet -- mods/dependencies.json \
        && python3 infra/gpu-box/stack.py stage --ready && python3 infra/gpu-box/stack.py push) \
      || { git worktree remove --force "$rt" 2>/dev/null; say "The mods could not be copied (above); nothing else was copied, so the machine is as it was."; finish 1; }
    git worktree remove --force "$rt" 2>/dev/null
    mods_key > "$state/play-machine-mods.key"; say "Mods: the changed mods and the game profile were copied."
  fi
else say "Mods: unchanged since the play machine's last update."; fi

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
  # every piece of work that reached main at or before this version is now on the play machine: its step is marked
  while IFS= read -r l; do say "$l"; done < <(cd "$repo" && python3 tooling/work_status.py deployed "$ready" 2>&1 | grep -E "^(deployed|landed with no commit)")
fi

# 6. the far landscape
say "Far landscape (LOD): not copied; it is made once at the very end."
finish 0
