#!/usr/bin/env bash
# The play machine's update's own world-map check, run where the shared test runs it, so "ready" means the update's map
# step will pass: the map data made fresh from the places and the world as they stand now (in a scratch copy of the
# world's build folder: out/ is never written), then `nwmap check` of the world file against it. Exit 1 with each
# failing line when the world file's markers are behind what the update would make (rebuild.sh: the map stage stale).
# The marker plugin laid after the world file (plugin/ArgoniaMapMarkers, Spriggit YAML of ArgoniaMapMarkers.esp: the
# markers the world file lacks, plugin.sh markers) is built in the scratch copy and read with the world file: a marker
# held by either is present; the plugin's own faults (written over another world file, a record that is not a marker,
# a marker in both files) fail.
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
mesp=()
if [ -d plugin/ArgoniaMapMarkers ]; then
  mkdir -p "$tmp/mk"
  "$HOME/.argonia/spriggit/0.41.0/Spriggit.CLI" deserialize -i plugin/ArgoniaMapMarkers -o "$tmp/mk/ArgoniaMapMarkers.esp" -p Spriggit.Yaml -v 0.41.0 >/dev/null \
    || { echo "map check: plugin/ArgoniaMapMarkers could not be built (spriggit deserialize)"; exit 1; }
  mesp=("$tmp/mk/ArgoniaMapMarkers.esp")
fi
res=$(dotnet out/tools/ArgoniaPlugin/ArgoniaPlugin.dll nwmap check "$esm" "$tmp/map" "${mesp[@]}" 2>&1)
# the markers, the teleports and the map's own fields: what the update's map step makes; the LOD plan's rules (made once,
# at the very end, with the far landscape) read files this scratch copy does not hold and are not judged here. A marker
# of a place the built map data never held (out/newworld/plugin/map/markers.json: what the world's map stage applied),
# or retyped since, that neither file holds is owed to the marker plugin, listed, not failed; one the world file should
# hold and does not still fails
echo "$res" | grep -E 'nwmap check' | sed 's/^/map check: /'
bad=$("$py" tooling/map_owed.py "$plug/map/markers.json" "$tmp/map/markers.json" <<<"$res"); rc=$?
grep -E '^owed:' <<<"$bad" | sed 's/^/map check: /'
bad=$(grep -vE '^owed:' <<<"$bad")
if [ $rc != 0 ]; then sed 's/^/map check: /' <<<"$bad"; else echo "map check: markers and teleports as the update makes them"; fi
[ $rc = 0 ] || echo "  RED map: the world file's map markers, with the marker plugin's, are not what the play machine's update makes from the places now: a marker plugin fault is mended by bash tools/ArgoniaPlugin/plugin.sh markers; a marker the world file should hold, by tools/newworld/rebuild.sh run (its map stage is stale)"
exit $rc
