#!/usr/bin/env bash
# The folder of the C# tool (ArgoniaPlugin.dll) built from THIS tree's sources: prints it, building it first when no
# build of these very sources exists.
#
#   bin=$(bash tools/ArgoniaPlugin/bin.sh) && dotnet "$bin/ArgoniaPlugin.dll" <verb> ...
#
# A build is kept by the content of its sources (~/.argonia/plugin-bin/src-<digest>): every tree with the same
# sources runs the same build, a tree with other sources never runs it, and a tool call costs no `dotnet build`
# (measured 2026-12-15: 3 s for each of about twenty calls in a pass when nothing had changed, all behind one lock,
# and 19 s whenever another tree had built its own sources over the one shared out/tools/ArgoniaPlugin, whose
# binary a tool could then start on between its build and its run). ARGONIA_PLUGIN_BIN names a folder to use as it
# is. A build nobody has used for three days is deleted when a new one is made.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); repo=$(cd "$here/../.." && pwd)
if [ -n "${ARGONIA_PLUGIN_BIN:-}" ] && [ -f "$ARGONIA_PLUGIN_BIN/ArgoniaPlugin.dll" ]; then echo "$ARGONIA_PLUGIN_BIN"; exit 0; fi
root=${ARGONIA_PLUGIN_BINS:-$HOME/.argonia/plugin-bin}
# what the build compiles and copies: the sources, the project, the tables it copies beside the binary
src=(':(glob)tools/ArgoniaPlugin/*.cs' ':(glob)tools/ArgoniaPlugin/*.csproj' ':(glob)tools/ArgoniaPlugin/*.json'
  ':(exclude)tools/ArgoniaPlugin/heap_floor.json')
digest=$(cd "$repo" && { git ls-files -s -- "${src[@]}"; git diff HEAD -- "${src[@]}"
  git ls-files -o --exclude-standard -- "${src[@]}" | xargs -r sha256sum; } | sha256sum | cut -c1-16)
bin=${ARGONIA_PLUGIN_BIN:-$root/src-$digest}
if [ "$(cat "$bin/.built" 2>/dev/null)" = "$digest" ]; then touch -c "$bin"; echo "$bin"; exit 0; fi
export DOTNET_ROOT="${DOTNET_ROOT:-$HOME/.dotnet}" PATH="$HOME/.dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
mkdir -p "$HOME/.argonia" "$bin"
(
  # the one lock every build of the project takes: builds of one tree share its obj/ folder
  flock 9
  [ "$(cat "$bin/.built" 2>/dev/null)" = "$digest" ] && exit 0   # built while this one waited
  rm -f "$bin/.built"
  out=$(mktemp)
  if ! (cd "$repo" && dotnet build -c Release -o "$bin" tools/ArgoniaPlugin) > "$out" 2>&1; then
    grep -E " error " "$out" | sort -u >&2; echo "bin.sh: the C# tool did not build (above)" >&2; rm -f "$out"; exit 1
  fi
  rm -f "$out"; echo "$digest" > "$bin/.built"
  find "$root" -mindepth 1 -maxdepth 1 -type d -mtime +3 ! -path "$bin" -exec rm -rf {} + 2>/dev/null || true
) 9>"$HOME/.argonia/dotnet-build.lock" >&2
echo "$bin"
