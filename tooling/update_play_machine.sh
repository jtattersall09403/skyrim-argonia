#!/usr/bin/env bash
# Update the play machine: put everything that is ready on main onto the play machine, in one go.
#
#   tooling/update_play_machine.sh            build what changed on main, check it, and copy it onto the play machine (a failed check changes nothing)
#   tooling/update_play_machine.sh --dry-run  say what an update would do now; build nothing, change nothing
#
# Run it when the play machine is free and a walk is next (tooling/walk_queue.py next says so). In order:
#   1. It refuses while the owner is streaming from the play machine.
#   2. The build check: main as it is now is built (only the parts its changes made out of date) and checked. If any
#      check fails it names the faults and the commits that touched them, and changes nothing on the play machine.
#   3. The mods and the game profile, when mods/dependencies.json changed since the play machine's last update.
#   4. The world map, when the world file changed since the map was last made.
#   5. The places, quests, scenes, scripts and faces of the checked build (only files that changed are copied).
#   6. The far landscape (LOD) only when its own build exists for this world; it is never built here.
# It ends with one summary: what went on, what was skipped and why, what failed.
set -uo pipefail
# always the main tree, levelled with main first: the update puts main as it is onto the machine, never a lane's tree
repo=${ARGONIA_MAIN:-/home/ubuntu/skyrim-argonia}; cd "$repo" || exit 1
[ "${1:-}" = --dry-run ] || tooling/level_main.sh >/dev/null 2>&1 || true
gpu=$repo/infra/gpu-box
state=${ARGONIA_STATE:-$HOME/.argonia/state}
dry=0; [ "${1:-}" = --dry-run ] && dry=1
[ "${1:-}" = -h ] || [ "${1:-}" = --help ] && { sed -n '2,16p' "$0"; exit 0; }
log=$(mktemp); summary=()
say() { summary+=("$1"); }
finish() { echo; echo "Summary:"; for s in "${summary[@]}"; do echo "  - $s"; done; rm -f "$log"; exit "$1"; }
mods_key() { sha256sum mods/dependencies.json | cut -c1-16; }
world_key() { [ -f out/newworld/plugin/ArgoniaNewWorld.esm ] && sha256sum < out/newworld/plugin/ArgoniaNewWorld.esm | cut -c1-16; }
mods_moved() { [ "$(cat "$state/play-machine-mods.key" 2>/dev/null)" != "$(mods_key)" ]; }
map_moved() { [ "$(cat "$state/play-machine-map.key" 2>/dev/null)" != "$(world_key)" ]; }

# 1. the owner's stream
. "$gpu/stream_guard.sh"
if [ $dry = 0 ]; then
  stream_guard || { say "Nothing changed: the owner is streaming from the play machine. Run again when he stops."; finish 4; }
else
  say "Streaming: $(stream_state 2>/dev/null || echo unknown) (a real update refuses while the owner streams)."
fi

# 2. the build check
if [ $dry = 1 ]; then
  stale=$("${HOME}/.argonia/venv/bin/python" -m tools.places refresh --dry-run 2>/dev/null | awk -F: '/: to refresh/{print $1}' | tr '\n' ' ' | sed 's/ *$//')
  say "Build check: main is at $(git rev-parse --short HEAD); places to rebuild: ${stale:-none}."
  if [ -f "$state/deploy-keys/refresh-failed.txt" ]; then
    say "Build check: the last attempt failed, and these faults stand until their files change:"
    while IFS= read -r l; do say "    $l"; done < <(grep -E "^FAIL|^ {3,}\S|problem" "$state/deploy-keys/refresh-failed.txt" | grep -v accepted: | cut -c1-160 | head -8)
  fi
  newest=$(ls -1dt "$state"/seals/*/ 2>/dev/null | grep -v '\.part/$' | head -1); newest=${newest%/}
  if [ -n "$newest" ]; then
    built=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"][:9])' "$newest/manifest.json" 2>/dev/null)
    bad=$( [ -f "$newest/bad" ] && echo "; it is marked not to be used: $(cat "$newest/bad")" )
    say "The last checked build was made from main at $built (main is now $(git rev-parse --short HEAD))$bad."
  else
    say "There is no checked build yet: the update would build one first."
  fi
else
  echo "== The build check (main at $(git rev-parse --short HEAD)): building only what changed, then checking it"
  if ! bash "$gpu/places_deploy.sh" --preflight 2>&1 | tee "$log"; then
    say "Nothing changed on the play machine: the build check failed."
    places=$(grep -oE "^(places deploy refused: )?[a-z0-9-]+-?[a-z0-9-]*: (its plan failed|its check|still stale)" "$log" | sed 's/places deploy refused: //' | cut -d: -f1 | sort -u)
    while IFS= read -r l; do [ -n "$l" ] && say "  fault: $l"; done < <(grep -E "^\s*FAIL|refused|problem" "$log" | grep -v '^heavy' | head -12)
    for p in $places; do
      say "  $p: last changed by $(git log -1 --format='%h %s' -- "newworld/places/$p" | cut -c1-100)"
    done
    finish 1
  fi
  say "Build check passed: main at $(git rev-parse --short HEAD) built and checked."
fi

# 3. mods and profile
if mods_moved; then
  if [ $dry = 1 ]; then say "Mods: the mod list changed since the play machine's last update; the changed mods and the game profile would be copied."
  else
    echo "== Mods and the game profile"
    "$gpu/run.sh" up >/dev/null && python3 "$gpu/stack.py" fetch && python3 "$gpu/stack.py" stage && python3 "$gpu/stack.py" push \
      || { say "The mods could not be copied (above); the places were not updated either, so the machine is as it was."; finish 1; }
    mods_key > "$state/play-machine-mods.key"; say "Mods: the changed mods and the game profile were copied."
  fi
else say "Mods: unchanged since the play machine's last update."; fi

# 4. the world map
if [ -z "$(world_key)" ]; then say "World map: no world file on this machine; skipped."
elif map_moved; then
  if [ $dry = 1 ]; then say "World map: the world file changed since the map was made; it would be made again."
  else
    echo "== The world map"
    bash "$gpu/lod.sh" map-only || { say "The world map failed (above); nothing else was copied."; finish 1; }
    world_key > "$state/play-machine-map.key"; say "World map: made again for the new world file."
  fi
else say "World map: current."; fi

# 5. places, quests, scenes, scripts, faces
if [ $dry = 1 ]; then
  if [ -n "${newest:-}" ] && [ ! -f "$newest/bad" ]; then
    say "Places and plugins: what copying the last checked build would do now:"
    while IFS= read -r l; do say "  $l"; done < <(bash "$gpu/places_deploy.sh" --dry-run 2>&1 | grep -E "^\s+(step|folder)" | sed 's/^ *//')
  else say "Places and plugins: would be copied from the new checked build the update makes first."; fi
else
  echo "== Copying the checked build onto the play machine"
  bash "$gpu/places_deploy.sh" 2>&1 | tee "$log" || { say "Copying stopped part way (above); run the update again: it starts where it stopped."; finish 1; }
  say "Places, quests, scenes, scripts and faces: copied (only the files that changed)."
fi

# 6. the far landscape
say "Far landscape (LOD): not copied; it is built once at the very end (the world-lod skill), and nothing here builds it."

if [ $dry = 0 ]; then
  python3 tooling/walk_queue.py list 2>/dev/null | head -1 | sed 's/^/Next walk: /'
fi
finish 0
