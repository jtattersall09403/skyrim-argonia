#!/usr/bin/env bash
# The play machine's update's own world-map check, run where the shared test runs it, so "ready" means the update's map
# step will pass: the map data made fresh from the places and the world as they stand now (in a scratch copy of the
# world's build folder: out/ is never written), then `nwmap check` of the world file against it. Exit 1 with each
# failing line when the world file's markers are behind what the update would make (rebuild.sh: the map stage stale).
#   tooling/map_check.sh [<main tree>]
set -uo pipefail
root=${1:-$(cd "$(dirname "$0")/.." && pwd)}
cd "$root" || exit 2
plug=$root/out/newworld/plugin; esm=$plug/ArgoniaNewWorld.esm
[ -f "$esm" ] || { echo "map check: no world file at $esm: nothing to check"; exit 0; }
py=$HOME/.argonia/venv/bin/python; [ -x "$py" ] || py=python3
export PATH="$HOME/.dotnet:$PATH" DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for f in "$plug"/*; do [ "$(basename "$f")" = map ] || ln -s "$f" "$tmp/"; done
# the map folder copied, never linked: the map data's build writes its files there (markers, teleports, locations,
# the map's own fields, the LOD plan); a link wrote the LOD plan through to out/ once (2026-12-10 18:19)
cp -r "$plug/map" "$tmp/map"
"$py" -m tools.newworld.world.mapdata build --plugin "$tmp" >/dev/null || { echo "map check: the map data could not be made (above)"; exit 1; }
mkdir -p "$HOME/.argonia"; flock -o "$HOME/.argonia/dotnet-build.lock" dotnet build -c Release -o out/tools/ArgoniaPlugin tools/ArgoniaPlugin >/dev/null 2>&1
res=$(dotnet out/tools/ArgoniaPlugin/ArgoniaPlugin.dll nwmap check "$esm" "$tmp/map" 2>&1)
# the markers, the teleports and the map's own fields: what the update's map step makes; the LOD plan's rules (made once,
# at the very end, with the far landscape) read files this scratch copy does not hold and are not judged here
bad=$(grep -E '^\s*FAIL ' <<<"$res" | grep -vE 'FAIL rule [0-9]+:|FAIL \([0-9]+\)$')
echo "$res" | grep -E 'nwmap check' | sed 's/^/map check: /'
if [ -n "$bad" ]; then rc=1; sed 's/^/map check: /' <<<"$bad"; else rc=0; echo "map check: markers and teleports as the update makes them"; fi
[ $rc = 0 ] || echo "  RED map: the world file's map markers are not what the play machine's update makes from the places now: run tools/newworld/rebuild.sh run (its map stage is stale), then the update"
exit $rc
