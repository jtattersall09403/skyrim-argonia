#!/usr/bin/env bash
# The bench: a place's rooms or exterior shown in the play machine's running game for a look by hand, never checked and
# never the owner's (docs/design/agent-walks.md, Bench; tools/places/bench.py).
#   bench_deploy.sh <place> --live [--tree DIR]        the files' changes since the game last took them, applied in the
#                                                       running game by the hand plugin: moves, turns, scales, deletes,
#                                                       adds, swapped bases; what it cannot show is listed (a build)
#   bench_deploy.sh <place> [--room S ...] [--tree DIR] [--coc CELL] [--reload]
#                                                       a bench plugin built and laid: by default the game is closed,
#                                                       the plugin swapped and the game started again into CELL (else
#                                                       the cell the player stands in, else the place's arrival marker);
#                                                       --reload instead keeps the game running and reloads the plugin
#                                                       in it (`coc qasmoke`, `fcf`, `hlp ArgoniaNWPlaces`, the cell
#                                                       entered again). The engine's own reload: Papyrus quests of the
#                                                       plugin are restarted, and a reload with one of the plugin's
#                                                       cells loaded crashes the game
#   bench_deploy.sh --restore                           the game closed and the checked plugin laid back
# A bench game holds the hand plugin and, beside it, the recorded argonia-skse pack's plugins (door names, dodge
# buffer and its ini), each proved by hash (hand_plugin.sh); --restore takes them off with it.
# Refuses unless `run.sh streaming` says idle or stopped. Leaves the game open for the walker; the machine stays up
# for the bench session and stops itself when idle. A bench plugin is never the owner's: every `stack.ps1 on` (each of
# his cards) lays the checked plugin back, and a card closes a bench game it finds running.
# Each step's seconds are printed ("step <name> <s>"), and the still's path last.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd); cd "$repo"
run="${HAND_RUN:-$here/run.sh}"; hand="$repo/tools/ingame/hand.sh"
py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
state="${ARGONIA_BENCH_STATE:-$HOME/.argonia/bench}"; mkdir -p "$state/loaded"
place=""; rooms=(); tree=""; coc=""; mode=relaunch
while [ $# -gt 0 ]; do case "$1" in
  --room) rooms+=(--room "$2"); shift 2 ;; --tree) tree=$2; shift 2 ;; --coc) coc=$2; shift 2 ;;
  --live) mode=live; shift ;; --reload) mode=reload; shift ;; --restore) mode=restore; shift ;;
  -*) sed -n '2,16p' "$0"; exit 2 ;; *) place=$1; shift ;; esac; done
[ -n "$place" ] || [ $mode = restore ] || { sed -n '2,16p' "$0"; exit 2; }
t0=$(date +%s.%N); tl=$t0
step() { local n; n=$(date +%s.%N); printf 'step %s %.1f\n' "$1" "$(echo "$n - $tl" | bc)"; tl=$n; }
s=$("$run" streaming)
case "$s" in idle|stopped) ;; *) echo "bench: the play machine is $s: refused (only idle or stopped)" >&2; exit 3 ;; esac
treearg=(); [ -n "$tree" ] && treearg=(--tree "$tree")
outd=out; [ -n "$tree" ] && [ -f "$tree/tools/places/bench.py" ] && outd="$tree/out"   # where the place verbs write
# the timelog of a place verb is never written for a bench (the place files may be another tree's, read only)
# A lane's place files are planned and written by that lane's own tools (its bases of our own, its writer), never by
# this tree's against them: the place verbs run in the tree, and write the plugin into the tree's own out/ (each
# tree's out/ is its own, tools/places/outlink.py): it is sent from there, and only with the stamp of this place and
# this tree made by this run.
places() {
  # a tree older than the bench (no tools/places/bench.py) is built by this tree's tools, said once
  if [ -n "$tree" ] && [ ! -f "$tree/tools/places/bench.py" ]; then
    [ -n "${told_old:-}" ] || { echo "bench: $tree has no bench of its own (older than it): built by this tree's tools" >&2; told_old=1; }
    ARGONIA_PLACES_DIR=/nonexistent "$py" -m tools.places "$@"
  elif [ -n "$tree" ]; then
    (cd "$tree" && ARGONIA_PLACES_DIR=/nonexistent "$py" -m tools.places "$@")
  else ARGONIA_PLACES_DIR=/nonexistent "$py" -m tools.places "$@"; fi
}
game_cell() {   # the cell the player stands in, by editor id, from the last still's state line
  local j; j=$(ls -t "$HOME"/.argonia/state/ingame-check/*.json 2>/dev/null | head -1) || return 0
  [ -n "$j" ] && "$py" -c 'import json,sys; s=json.load(open(sys.argv[1])).get("state") or {}; c=(s.get("cell") or "").split(" ")[0]; print(c if s.get("inside") else "")' "$j"
}
# console lines are typed with the console and every menu closed first, by the state the hand plugin reports (a start
# leaves the console open at the main menu; a ~ before an open console closes it and the letters reach the game as
# keys, P opening the Magic menu)
which_open() { "$py" -c 'import json,sys; s=json.load(open(sys.argv[1])).get("state") or {}; print("TILDE" if s.get("console") else "TAB" if s.get("menu") and not s.get("loading") else "")' "${1%.jpg}.json"; }
clear_ui() {
  local k; k=$(which_open "$("$hand" bench-clear -Settle "${1:-0.5}" 2>/dev/null | tail -1)")
  for _ in 1 2 3 4; do [ -n "$k" ] || return 0; k=$(which_open "$("$hand" bench-clear -Keys "$k" -Settle 0.8 2>/dev/null | tail -1)"); done
}
con() { clear_ui; "$hand" "$1" -Console "$2" -Settle "${3:-1}" >/dev/null; }
enter_cell() { clear_ui "${1:-0.5}"; "$hand" bench-coc -Console "coc $coc" -Wait -Settle 1 >/dev/null; }
# every still comes with six enlarged tiles beside it; a still of place files that are not a commit's says so on it
look() {
  local note=""
  if [ -n "$tree" ] && [ -n "$(git -C "$tree" status --porcelain -- . 2>&1 | head -1)" ]; then note="TEST CHANGES IN THIS STILL: place files not committed ($tree)"; fi
  if [ -f "$state/bench-world" ]; then note="${note:+$note; }far views: the far terrain (LOD) is the deployed world's, older than this world file"; fi
  "$py" -m tools.ingame.tiles "$1" ${note:+--note "$note"} >/dev/null
}
load_order() {   # the game's load order as it numbers forms: {plugin: [index, light]}, from Plugins.txt and headers
  "$run" ps '$g="C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data"; $names=@("Skyrim.esm","Update.esm","Dawnguard.esm","HearthFires.esm","Dragonborn.esm"); if (Test-Path "$g\..\Skyrim.ccc") { $names += @(Get-Content "$g\..\Skyrim.ccc" | ? { Test-Path "$g\$_" }) }; $names += @(Get-Content "$env:LOCALAPPDATA\Skyrim Special Edition\Plugins.txt" | ? { $_ -like "[*]*" } | % { $_.Substring(1) }); $seen=@{}; $rows=@(); foreach ($n in $names) { if ($seen[$n.ToLower()] -or -not (Test-Path "$g\$n")) { continue }; $seen[$n.ToLower()]=1; $fs=[IO.File]::OpenRead("$g\$n"); $b=New-Object byte[] 12; [void]$fs.Read($b,0,12); $fs.Close(); $f=[BitConverter]::ToUInt32($b, 8); $rows += ,@($n, (($f -band 1) -or $n -match "\.es[ml]$"), (($f -band 0x200) -or $n -match "\.esl$")) }; $o=[ordered]@{}; $i=0; $l=0; foreach ($r in @($rows | ? { $_[1] }) + @($rows | ? { -not $_[1] })) { if ($r[2]) { $o[$r[0]]=@($l,$true); $l++ } else { $o[$r[0]]=@($i,$false); $i++ } }; $o | ConvertTo-Json -Compress' \
    | tr -d '\r' > "$state/loadorder.json"
}
if [ $mode = restore ]; then
  "$run" up >/dev/null
  "$run" ps 'Stop-Process -Name SkyrimSE, skse64_loader -Force -EA SilentlyContinue; Start-Sleep 3; & C:\argonia\infra\stack.ps1 on -World NewWorld | Select -Last 3' | tr -d '\r'
  # the proof: Data holds the deployed pair again, byte for byte (the owner's card starts a consistent game)
  pair=$("$run" ps '$d="C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data"; foreach ($n in "ArgoniaNewWorld.esm","ArgoniaNWPlaces.esp") { if ((Get-FileHash "$d\$n").Hash -eq (Get-FileHash "C:\argonia\ours\newworld\$n").Hash) { "same $n" } else { "DIFFERS $n" } }' | tr -d '\r')
  echo "$pair"
  echo "$pair" | grep -q DIFFERS && { echo "bench: --restore did not lay the deployed pair back" >&2; exit 1; }
  rm -f "$state"/loaded/*
  rm -f "$state/bench-world"
  step restore; exit 0
fi
[ "$s" = idle ] || "$run" up >/dev/null; step up
if [ $mode = live ]; then
  places bench "$place" "${treearg[@]}" --live | tail -1
  step diff
  "$run" put "$outd/places/bench/live/hand-edit.txt" C:/argonia/logs/hand-edit.txt >/dev/null; step send
  # one hand action: the plugin applies the edit file on the game's main thread, then the still once it has settled
  still=$("$hand" bench-live -Cmd 'edits=1' -Wait -Settle 2 | tail -1); step edit-and-still   # past the refs' fade-in
  "$run" ps 'Get-Content C:\argonia\logs\hand-edit-result.txt -Tail 1' | tr -d '\r'
  places bench "$place" "${treearg[@]}" --live --applied >/dev/null
  look "$still"
  printf 'total %.1f\n%s\n' "$(echo "$(date +%s.%N) - $t0" | bc)" "$still"; exit 0
fi
# a bench plugin: built under the machine-wide build lock (bench.py takes it as the build does)
if [ -z "${BENCH_NO_BUILD:-}" ]; then places bench "$place" "${rooms[@]}" "${treearg[@]}" | { grep -v "^write: \|^foreign copy: \|^items ladder" || true; }; fi; step build
esp="$outd/places/bench/plugin/ArgoniaNWPlaces.esp"
# the plugin sent is this run's of this place and tree, never another's left in an out/ (a stale plugin of another
# place was sent for every bench of walk 3, and its stills showed none of the lanes' cures)
"$py" -c '
import json, sys, datetime
s = json.load(open(sys.argv[1])); place, tree, t0, built = sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5] == "1"
sp, st, made = s.get("place"), s.get("tree"), s.get("made") or "1970-01-01T00:00:00"
why = ("no bench stamp" if not s.get("bench") else f"made for {sp}, not {place}" if sp != place
       else f"made from {st}, not {tree}" if tree and st != tree
       else "made before this run" if built and datetime.datetime.fromisoformat(made).timestamp() < t0 - 5 else "")
sys.exit(f"bench: {sys.argv[1]}: {why}: refused" if why else 0)' "${esp%/*}/bench.json" "$place" "${tree:+$tree/newworld/places}" "$t0" "$([ -z "${BENCH_NO_BUILD:-}" ] && echo 1 || echo 0)"
[ -n "$coc" ] || coc=$(game_cell || true)
[ -n "$coc" ] || coc=ANW$("$py" -c "import sys; print(''.join(w.title() for w in sys.argv[1].split('-')))" "$place")   # the place's marker, as places_deploy.sh enters it
[ -n "$coc" ] || { echo "bench: no cell to enter: give --coc" >&2; exit 2; }
"$run" ps 'New-Item -ItemType Directory -Force C:\argonia\bench | Out-Null' >/dev/null
"$run" put "$esp" C:/argonia/bench/ArgoniaNWPlaces.esp >/dev/null; step send
if [ $mode = reload ]; then
  # the plugin is reloaded from a vanilla cell: `hlp` with one of its own cells loaded crashes the game (measured twice,
  # an access violation in the loaded room), from qasmoke it reloads and the room is entered again after
  con bench-out 'coc qasmoke' 8
  ok=""
  for _ in 1 2 3; do   # a cell the game loads can lock the plugin again: fcf once more
    con bench-fcf 'fcf'
    "$run" ps 'Copy-Item C:\argonia\bench\ArgoniaNWPlaces.esp "C:\Program Files (x86)\Steam\steamapps\common\Skyrim Special Edition\Data\ArgoniaNWPlaces.esp" -Force -EA Stop; Set-Content C:\argonia\stack-state\bench C:\argonia\bench\ArgoniaNWPlaces.esp' >/dev/null 2>&1 && { ok=1; break; }
  done
  [ -n "$ok" ] || { echo "bench: the game still holds the plugin after three fcf" >&2; exit 1; }
  step swap
  con bench-hlp 'hlp ArgoniaNWPlaces' 5; step hlp
  enter_cell 1
else
  "$run" ps 'Stop-Process -Name SkyrimSE, skse64_loader -Force -EA SilentlyContinue' >/dev/null
  "$here/hand_plugin.sh" >/dev/null
  "$run" put "$here/stack.ps1" "$here/hand.ps1" C:/argonia/infra/ >/dev/null
  "$run" ps 'Remove-Item C:\argonia\logs\hand-cmd.txt, C:\argonia\logs\hand-state.json -EA SilentlyContinue' >/dev/null
  step stage
  # the start enters the cell itself, as the deploy's start proof does (the console typed once the main menu has
  # settled, the Survival Mode box answered No, the world proved by a save): a console line the hand plugin sends at
  # the main menu is not taken, and the game stood at the menu through two three-minute waits
  # the bench plugin is written against this tree's world file: when the deployed one differs, today's is laid with it
  # for the session (sent to C:\argonia\bench once per change), and `--restore` (any `on`) lays the deployed pair back
  bw=""
  wesm=out/newworld/plugin/ArgoniaNewWorld.esm; wsha=$(sha256sum "$wesm" | cut -c1-64)
  msha() { "$run" ps "(Get-FileHash '$1' -Algorithm SHA256 -EA SilentlyContinue).Hash" | tr -d '\r' | tr 'A-F' 'a-f' | tail -1; }
  if [ "$(msha 'C:\argonia\ours\newworld\ArgoniaNewWorld.esm')" != "$wsha" ]; then
    [ "$(msha 'C:\argonia\bench\ArgoniaNewWorld.esm')" = "$wsha" ] || "$run" put "$wesm" C:/argonia/bench/ArgoniaNewWorld.esm >/dev/null
    bw=' -BenchWorld C:\argonia\bench\ArgoniaNewWorld.esm'; echo "bench: today's world file laid with the plugin (the deployed one differs; far LOD stale)"
    echo "world $wsha" > "$state/bench-world"
  else rm -f "$state/bench-world"; fi
  step world
  # the derived pieces the plugin's records name (the still and swaying copies of held models, the painted signs and
  # banners: places_deploy.sh makes and sends them for a deploy) are laid as that deploy lays them, each folder sent
  # when its content differs from the stamp the last send left on the machine: a sign disc names
  # argonia/still/...wallhanging01.nif, and a bench without it shows the disc's ties and no disc
  "$py" -m tools.newart.still build >/dev/null || echo "bench: tools.newart.still build failed: the still copies are not laid" >&2
  # and the player's settings page (MCM Helper's MCM/Config/Argonia), our own committed files under mcm/
  for d in argonia-still argonia-sway argonia-signs argonia-banners argonia-mcm; do
    src="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/$d"; [ "$d" = argonia-mcm ] && src="$repo/mcm"; [ -d "$src" ] || continue
    dsha=$(cd "$src" && find . -type f ! -name .stamp -print0 | sort -z | xargs -0 sha256sum | sha256sum | cut -c1-64)
    [ "$("$run" ps "Get-Content C:\\argonia\\ours\\derived-NewWorld\\$d\\.stamp -EA SilentlyContinue" | tr -d '\r' | tail -1)" = "$dsha" ] && continue
    "$run" ps "Remove-Item C:\\argonia\\ours\\derived-NewWorld\\$d -Recurse -Force -EA SilentlyContinue; New-Item -ItemType Directory -Force C:\\argonia\\ours\\derived-NewWorld\\$d | Out-Null" >/dev/null
    for sub in meshes textures MCM; do [ -d "$src/$sub" ] && "$run" put "$src/$sub" "C:/argonia/ours/derived-NewWorld/$d/" >/dev/null; done
    "$run" ps "Set-Content C:\\argonia\\ours\\derived-NewWorld\\$d\\.stamp $dsha" >/dev/null; echo "bench: $d laid"
  done
  step derived
  out=$(DESKTOP_WAIT=600 "$run" desktop '$env:ARGONIA_KEEP = "1"; & C:\argonia\infra\stack.ps1 menu -World NewWorld -Hand -Bench C:\argonia\bench\ArgoniaNWPlaces.esp'"$bw"' -Coc '"$coc" | tr -d '\r')
  echo "$out" | grep -E "bench:|MAIN-MENU OK|STANDING|survival|data loaded|POPUP|CRASH|SAVE" || true
  echo "$out" | grep -q "MAIN-MENU OK" || { echo "bench: the game did not reach the main menu" >&2; exit 1; }
  echo "$out" | grep -q "MAIN MENU still standing" && { echo "bench: the start's coc did not take (the game stands at the main menu): run the bench again" >&2; exit 1; }
  echo "$out" | grep -q "SAVE HEADER" || echo "bench: the start made no save in the world (see the start proof's still)" >&2
  step launch
  # god mode, once per started game (tgm toggles): a fall or a creature never ends the session in a reload
  con bench-god 'tgm'
fi
still=$("$hand" bench-ready -Cmd 'view=first' -Wait | tail -1); step enter-and-still
# the bench is ready only in a settled world: a still refused here (a console left open over `hlp`, the test cell, a
# frozen frame) stops the bench loudly, never hands the walker a game that takes no move
if ! "$py" -c 'import json,sys; d=json.load(open(sys.argv[1])); s=d.get("state") or {}; sys.exit(1 if d.get("refused") or not s.get("worldspace") and str(s.get("cell","")).startswith("QASmoke") else 0)' "${still%.jpg}.json"; then
  echo "bench: NOT READY: the ready still ($still) was refused or stands in the test cell; relaunch without --reload" >&2; exit 4
fi
places bench "$place" "${treearg[@]}" --snapshot "$outd/places/bench/shards/$place/plan.json" >/dev/null
load_order; step load-order
look "$still"
printf 'total %.1f\n%s\n' "$(echo "$(date +%s.%N) - $t0" | bc)" "$still"
