#!/usr/bin/env bash
# send skse/ to the game machine and build ArgoniaDodgeBuffer there with MSVC (restored from d269dbf5^, cut to one plugin).
# SKSE_TARGET=<target> (e.g. ArgoniaDodgeBuffer) compiles that one target only (no tests, no install): fast compile-error loops.
#   skse_build.sh [--machine argonia-play-N] [--worktree] [tools|build|all|pack] [windows-dev]   default: build windows-dev
#   on argonia-play (or $ARGONIA_PLAY); the DLL is left in C:\argonia\skse\out\windows-dev\dist\SKSE\Plugins
# Default: the committed tree (git archive HEAD skse), so no lane's half-done edits are built; --worktree tars the
# working tree (tracked and new files, for a lane compiling its own uncommitted change). Commit, or --worktree knowingly.
# Windows' OpenSSH has no rsync, so the tree goes as one tar (tracked and new files under skse/, ignored ones
# left out, file times kept so Ninja rebuilds only what changed) over scp, then skse_build.ps1 unpacks and builds.
# The first run on a fresh machine is `all` (installs VS 2026 Build Tools, MinGit, vcpkg; tens of minutes): run it
# under tooling/job_guard.sh. A Build Tools install that asks for a reboot is rebooted and resumed, as run.sh setup does.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../.." && pwd)
worktree=0
while [ "${1:-}" = --machine ] || [ "${1:-}" = --worktree ]; do
  if [ "$1" = --machine ]; then export ARGONIA_PLAY=$2; shift 2; else worktree=1; shift; fi
done
stage=${1:-build}
preset=${2:-windows-dev}
case "$stage" in tools|build|all|pack) ;; *) sed -n '2,4p' "$0"; exit 2 ;; esac
# nothing is built on the play machine while a walk session is open (the update's own build sets SKSE_ALLOW_LIVE=1)
if [ "$stage" != pack ] && [ -z "${SKSE_ALLOW_LIVE:-}" ] && (cd "$repo" && python3 -c 'import sys; sys.path.insert(0, "tooling"); import projection as P; sys.exit(0 if P.live_record(P.walk_record()) else 1)') 2>/dev/null; then
  echo "skse: not built, nothing sent: a walk is live: compile after it ends" >&2; exit 5
fi
run="$here/run.sh"

# pack: the built player DLLs, ArgoniaDodgeBuffer, ArgoniaDoorNames, ArgoniaSignNames, ArgoniaNaming, ArgoniaLocalMap and ArgoniaCatchUp (and the inis from the tree) fetched back as the tar stack.py lays, ~/.argonia/mods/built-argonia-skse-<sha12>.tar
# (reproducible: sorted, mtime 0, owner 0). Then: stack.py record-built argonia-skse <sha256> (writes this tree's row).
if [ "$stage" = pack ]; then
  work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
  mkdir -p "$work/SKSE/Plugins" ~/.argonia/mods
  "$run" get "C:/argonia/skse/out/$preset/dist/SKSE/Plugins/ArgoniaDodgeBuffer.dll" "$work/SKSE/Plugins/ArgoniaDodgeBuffer.dll"
  "$run" get "C:/argonia/skse/out/$preset/dist/SKSE/Plugins/ArgoniaDoorNames.dll" "$work/SKSE/Plugins/ArgoniaDoorNames.dll"
  "$run" get "C:/argonia/skse/out/$preset/dist/SKSE/Plugins/ArgoniaSignNames.dll" "$work/SKSE/Plugins/ArgoniaSignNames.dll"
  "$run" get "C:/argonia/skse/out/$preset/dist/SKSE/Plugins/ArgoniaNaming.dll" "$work/SKSE/Plugins/ArgoniaNaming.dll"
  "$run" get "C:/argonia/skse/out/$preset/dist/SKSE/Plugins/ArgoniaLocalMap.dll" "$work/SKSE/Plugins/ArgoniaLocalMap.dll"
  "$run" get "C:/argonia/skse/out/$preset/dist/SKSE/Plugins/ArgoniaCatchUp.dll" "$work/SKSE/Plugins/ArgoniaCatchUp.dll"
  cp "$repo/skse/ArgoniaDodgeBuffer/ArgoniaDodgeBuffer.ini" "$work/SKSE/Plugins/"
  cp "$repo/skse/ArgoniaSignNames/ArgoniaSignNames.ini" "$work/SKSE/Plugins/"
  # named by its content hash, beside every other pack: main's recorded pack is never overwritten by a lane's
  tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner -cf "$work/pack.tar" -C "$work" SKSE
  sha=$(sha256sum "$work/pack.tar" | cut -d' ' -f1)
  mv "$work/pack.tar" ~/.argonia/mods/built-argonia-skse-"${sha:0:12}".tar
  # the source the packed DLLs were built from, as their build wrote it on the machine (skse_source.py reads it)
  src=$("$run" ps "Get-Content C:\\argonia\\skse\\out\\$preset\\skse.source -EA SilentlyContinue" 2>/dev/null | tr -d '\r\n ' || true)
  if [ -n "$src" ]; then printf '%s\n' "$src" > ~/.argonia/mods/built-argonia-skse-"${sha:0:12}".from
  else echo "skse: the machine's build wrote no source key (skse.source): this pack will be built again by the next update" >&2; fi
  echo "packed ~/.argonia/mods/built-argonia-skse-${sha:0:12}.tar $sha"
  echo "record it in this tree: python3 infra/gpu-box/stack.py record-built argonia-skse $sha"
  exit 0
fi

tarball=$(mktemp --suffix=.tar)
filelist=$(mktemp)
stagedir=$(mktemp -d)
trap 'rm -rf "$tarball" "$filelist" "$stagedir"' EXIT
if [ "$worktree" = 1 ]; then
  tree="$repo/skse"
  (cd "$tree" && git ls-files -co --exclude-standard -z . > "$filelist")
else
  # committed files only: another lane's half-done edits never reach the build
  (cd "$repo" && git archive HEAD skse | tar -x -C "$stagedir")
  tree="$stagedir/skse"
  (cd "$repo" && git ls-tree -r -z --name-only HEAD:skse > "$filelist")
  # git archive stamps every file with the commit time, which a new commit would make newer than every .obj:
  # a fixed old time instead, so only the hash-changed files (touched to now below) can ever look newer
  (cd "$tree" && xargs -0 touch -d 2001-01-01 -- < "$filelist")
fi
# Content-aware times: a file whose hash differs from the last good build for this machine and preset gets mtime=now,
# so Ninja never skips an edit that carries a time older than its .obj; unchanged files keep their time.
manifest="$HOME/.argonia/skse-manifest.${ARGONIA_PLAY:-argonia-play}.$preset"; mkdir -p "$(dirname "$manifest")"
python3 "$here/skse_manifest.py" touch "$tree" "$manifest" "$filelist"
(cd "$tree" && tar --null -cf "$tarball" -T "$filelist")
echo "skse: $(tar -tf "$tarball" | wc -l) files, $(du -h "$tarball" | cut -f1)"

"$run" ps 'New-Item -ItemType Directory -Force C:\argonia\skse,C:\argonia\infra | Out-Null'
"$run" put "$tarball" C:/argonia/skse/src.tar >/dev/null
"$run" put "$here/skse_build.ps1" C:/argonia/infra/skse_build.ps1 >/dev/null

# No automatic reboot (the old script rebooted the machine on REBOOT-NEEDED): another lane may be using it.
out=$("$run" ps "powershell -ExecutionPolicy Bypass -File C:\\argonia\\infra\\skse_build.ps1 -Stage $stage -Preset $preset${SKSE_TARGET:+ -Target $SKSE_TARGET}" 2>&1) \
  || { echo "$out"; exit 1; }
echo "$out"
grep -q REBOOT-NEEDED <<<"$out" && echo "skse: the Build Tools asked for a reboot; not done here" || true
# the source this machine compiled cleanly, kept on the build VM: the lane check reads it for a change to our C++
compiled() { [ "$worktree" = 0 ] || [ -z "$(cd "$repo" && git status --porcelain -- skse)" ] || return 0
  mkdir -p "$HOME/.argonia/state"
  echo "{\"skse\": \"$(cd "$repo" && git rev-parse HEAD:skse)\", \"target\": \"${SKSE_TARGET:-all}\", \"at\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\"}" >> "$HOME/.argonia/state/skse-compiled.jsonl"; }
if [ -n "${SKSE_TARGET:-}" ]; then  # a compile-only pass: the manifest stays as the last full build left it
  grep -q "SKSE-TARGET OK" <<<"$out" && { compiled; exit 0; } || { echo "no SKSE-TARGET OK line" >&2; exit 1; }
fi
grep -q "SKSE-BUILD OK" <<<"$out" || [ "$stage" = tools ] || { echo "no SKSE-BUILD OK line" >&2; exit 1; }
[ "$stage" = tools ] || python3 "$here/skse_manifest.py" save "$tree" "$manifest" "$filelist"
[ "$stage" = tools ] || compiled
# the stamp deploy.sh reads to skip an unchanged build: written only after success, and only for a clean skse/ tree
if [ "$stage" != tools ] && { [ "$worktree" = 0 ] || [ -z "$(cd "$repo" && git status --porcelain -- skse)" ]; }; then
  "$run" ps "Set-Content -NoNewline -Path C:\\argonia\\skse\\out\\$preset\\skse.stamp -Value '$(cd "$repo" && git rev-parse HEAD:skse):$preset'" >/dev/null
  # the packed plugins' source key (infra/gpu-box/skse_source.py), which `pack` copies beside the pack
  [ -n "${SKSE_TARGET:-}" ] || "$run" ps "Set-Content -NoNewline -Path C:\\argonia\\skse\\out\\$preset\\skse.source -Value '$(cd "$repo" && python3 "$here/skse_source.py" key HEAD)'" >/dev/null
fi
