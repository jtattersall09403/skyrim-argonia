#!/usr/bin/env bash
# To put work on the play machine, run tooling/update_play_machine.sh, which calls this script.
# The place layer onto the game machine's NewWorld profile (docs/design/place-studio.md, Build): the plugin
# out/places/plugin/ArgoniaNWPlaces.esp (over ArgoniaNewWorld.esm, which lod.sh send copies), its SEQ file (the boatman's
# dialogue quest is Start Game Enabled: the engine starts the quests a SEQ lists before a new game's first frame, as
# Argonia.seq does for Argonia.esp) and the compiled scripts it names (TIF_ARG_BoatTravel.pex, TIF_ARG_NoSurrender.pex, compiled with the rest
# of papyrus/ by records_jobs.sh papyrus into out/gpu/papyrus), then stack.ps1 -World NewWorld on.
#   places_deploy.sh --preflight [--dry-run]   every build-VM step (stale places, plugins, scenes, quests, made files,
#                                  checks); green, it saves the checked game files: every file the update sends copied to
#                                  ~/.argonia/state/seals/<build key>/ with manifest.json (each file's sha256, the main
#                                  commit it was built from, the checks' lines); the machine untouched
#   places_deploy.sh [--seal=<key>]   the update: ships the newest checked game files (or the named one) as it is, whatever main has done
#                                  since; it builds nothing and only checks that every checked file still has its hash
#                                  (seconds); no checked game files, or a changed file, refuses. Each machine step is stamped with the
#                                  build it copied (deploy_keys.sh lay_step): a rerun after a failure starts at that step
#   places_deploy.sh --seal=<key> --dry-run   what the update would do: each machine step run or skipped, each folder's
#                                  files to send and delete (read against this machine's last send; nothing sent)
#   A quest-only change is a game files check (its keys rerun only the stale stages: quests, and scenes when their inputs
#   moved; each stale stage names the inputs that moved) and an update of its checked game files (only changed files and steps).
# Refuses a place whose world records (those it stands on: tools/places/worldparts.py) are no longer
# out/newworld/plugin's world file's, or a place whose check read another
# build (PLACES_FORCE=1 overrides). Rerunnable: every file is replaced, nothing else is touched.
#   C:\argonia\ours\newworld\ArgoniaNWPlaces.esp   stack.ps1's NewWorld ours plugins (after ArgoniaNewWorld.esm)
#   C:\argonia\ours\newworld\ArgoniaScenes.esp     after the places plugin: their town and arrival scenes (plugin.sh scenes)
#   C:\argonia\ours\newworld\SEQ\ArgoniaNWPlaces.seq  copied into Data\SEQ in the NewWorld profile only
#   C:\argonia\ours\scripts\TIF_ARG_*.pex  copied into Data\Scripts (deploy.sh sends all of out/gpu/papyrus too)
set -euo pipefail
# the play machine waits on this deploy: its heavy steps go first (tools/places/heavy_lock.py); the shared test while cards
# are being fixed says otherwise (ready_build.sh: the background class)
export ARGONIA_HEAVY_PRIORITY=${ARGONIA_HEAVY_PRIORITY:-1}
# the shared test's whole run makes every kept result afresh and compares (tools/places/draft/rowcache.py): a kept
# result a lane reused that differs is a red of the cache, listed and dropped
# PLACES_BUILD_ONLY=1 with --preflight (the blackout trial's full update, tooling/ready_build.sh READY_BUILD_ONLY): every
# game file of the set built by the same steps and step keys, every check step skipped and logged (tooling/blackout.py);
# kept: each build's own success and its read-back; the set's checks line says it was built, never checked
bonly=""; [ -n "${PLACES_BUILD_ONLY:-}" ] && bonly=1
skip() { echo "blackout: skipped $1"; python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import blackout; blackout.log("places_deploy", sys.argv[2], sys.argv[3])' "$repo/tooling" "$1" "$2" 2>/dev/null || true; }
for a in "$@"; do [ "$a" = --preflight ] && [ -z "$bonly" ] && { export ARGONIA_ROWCACHE_VERIFY=1 ARGONIA_ROWCACHE_REDS="${TMPDIR:-/tmp}/rowcache-reds-$$.txt"; rm -f "$ARGONIA_ROWCACHE_REDS"; }; done
here=$(cd "$(dirname "$0")" && pwd); repo=$(cd "$here/../.." && pwd); cd "$repo"
# every command's start time and script line, when asked (ARGONIA_STEP_TRACE=<file>; the shared test asks for every
# pass): tooling/step_trace.py sums the wall seconds by line, so a pass that does little work says where its time went
if [ -n "${ARGONIA_STEP_TRACE:-}" ]; then
  exec {trace_fd}>>"$ARGONIA_STEP_TRACE"; BASH_XTRACEFD=$trace_fd; PS4='+ $EPOCHREALTIME ${BASH_SOURCE##*/}:$LINENO '; set -x
fi
dry=0
preflight=0
seal_key=""
for a in "$@"; do case "$a" in --dry-run) dry=1 ;; --quests-only) echo "places deploy: --quests-only is retired (it copied a build no checked game files held): run --preflight, then update the play machine with its checked game files" >&2; exit 2 ;; --preflight) preflight=1 ;; --early-quests) early=1 ;; --seal=*) seal_key=${a#--seal=} ;; *) sed -n '2,17p' "$0"; exit 2 ;; esac; done
# each step's time, as deploy.sh prints its "== N s" lines
mark_t=$SECONDS; mark() { echo "== $1: $(( SECONDS - mark_t )) s"; mark_t=$SECONDS; }
# each part of a mark, timed: its own work apart from its waits for memory, and each heavy job's peak and charge
# (heavy_lock writes ARGONIA_HEAVY_STEPLOG as each job ends)
own_steplog=""; [ -n "${ARGONIA_HEAVY_STEPLOG:-}" ] || { ARGONIA_HEAVY_STEPLOG=$(mktemp); own_steplog=1; }   # one a caller gave is the caller's to delete
export ARGONIA_HEAVY_STEPLOG
trap '[ -z "$own_steplog" ] || rm -f "$ARGONIA_HEAVY_STEPLOG" "$ARGONIA_HEAVY_STEPLOG.times"' EXIT
step_t=$SECONDS; step() {
  local w jobs; w=$(python3 -c 'import json,sys; print(sum(json.loads(l)["wait_s"] for l in open(sys.argv[1]) if l.strip()))' "$ARGONIA_HEAVY_STEPLOG" 2>/dev/null || echo 0)
  jobs=$(python3 -c 'import json,sys; print("; ".join(f"{r["kind"]} {r["run_s"]} s, peak {r["peak_gb"]} GB, charged {r["charge_gb"]} GB" for r in map(json.loads, filter(str.strip, open(sys.argv[1])))))' "$ARGONIA_HEAVY_STEPLOG" 2>/dev/null)
  # the processor seconds of everything this part ran and waited for (the shell's own `times`): what the part costs
  # whatever else the machine is doing, where its wall seconds stretch with the load
  local c; times > "$ARGONIA_HEAVY_STEPLOG.times"; c=$(awk 'NR==2{split($1,a,/[ms]/); split($2,b,/[ms]/); printf "%d", a[1]*60+a[2]+b[1]*60+b[2]}' "$ARGONIA_HEAVY_STEPLOG.times")
  echo "-- $1: $(( SECONDS - step_t )) s, of them ${w:-0} s waiting for memory, $(( c - step_c )) s of processor, at $(date +%T)${jobs:+ [$jobs]}"
  : > "$ARGONIA_HEAVY_STEPLOG"; step_t=$SECONDS; step_c=$c; }
step_c=0
# every red of the run, gathered: no step stops the run for an earlier step's red; the reds come out in one table at
# the end, and nothing is saved as checked game files (nothing copied, nothing marked ready) unless there are none
reds=(); red() { reds+=("$1"); echo "RED: $1" >&2; }
reds_out() {
  [ ${#reds[@]} = 0 ] && return 0
  echo "GAME FILES CHECK RED: ${#reds[@]} reds; every step ran; no checked game files saved:" >&2
  printf '  RED %s\n' "${reds[@]}" >&2; return 1
}
esp=out/places/plugin/ArgoniaNWPlaces.esp; esm=out/newworld/plugin/ArgoniaNewWorld.esm; scenes=out/ArgoniaScenes.esp; quests=out/ArgoniaQuests.esp
seq=out/places/plugin/SEQ/ArgoniaNWPlaces.seq; pex=()
held=""   # the places whose plan failed (the refresh below sets it): the quests say so
hs_py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
# the places plugin and every place's check current for main's place files, before anything reaches the play machine:
# what the refresh names stale (a check of another plugin, place files changed since) is built and checked here
plugdir=out/places/plugin
. "$(dirname "$0")/deploy_keys.sh"
# Argonia.esp, the map markers, the scenes and the quests over the places plugin $esp: run by the early run
# (--early-quests, started by the refresh as soon as the plugin is written, beside the place checks, and waited for by
# it) and again in turn, where each part whose inputs did not move since is kept (2026-12-14: Helstrom's check 164 s
# and the quests 257 s ran one after the other)
quests_part() {
# Argonia.esp (spells, books, the generic quests' records the scenes and quests plugins name) built from its YAML
# whenever its source or builder moved, so the scenes and quests below are built over it and the checked game files carries it
argonia=out/Argonia.esp
# keyed by what its build reads: the YAML, the tool's files its `fixup` and `seq` reach (tooling/argonia_seed_files.py),
# and the load order `fixup` reads (the staged profile's lists, each staged row's stamp, the world file); a quest-only
# C# file moves nothing (#131: 35 of 223 tool commits, 1 to 19 Dec)
mo2p="$HOME/.argonia/stack/MO2/profiles/Argonia"
mapfile -t argonia_in < <(python3 tooling/argonia_seed_files.py; echo "$mo2p/plugins.txt"; echo "$mo2p/modlist.txt"
  echo "${ARGONIA_WORLD_ESM:-$esm}"; ls "$HOME"/.argonia/stack/staged/*.json 2>/dev/null | grep -v '\.files\.json$')
argonia_key=$(input_key @argonia "${argonia_in[@]}" -- plugin/Argonia "${KEY_BUILD_NOISE[@]}")
if [ -f "$argonia" ] && key_fresh argonia "$argonia_key"; then echo "argonia: sources unchanged, $argonia kept"; else
  if bash tools/ArgoniaPlugin/plugin.sh build; then key_mark argonia "$argonia_key"
  else red "Argonia.esp: plugin.sh build failed (above)$( [ -f "$argonia" ] && echo ": the steps below read the last one built")"; fi
fi
# every loading screen not ours held off by the never-true condition alone (one OR-ed with a record's own still showed)
[ ! -f "$argonia" ] || python3 -m tools.newart.loading_check "$argonia" >/dev/null \
  || red "Argonia.esp: python -m tools.newart.loading_check $argonia (a loading screen not ours can still show)"
step "Argonia.esp"
# the world map's marker plugin (plugin/ArgoniaMapMarkers, laid after the world file): built from its YAML, and sent only
# when it is keyed to the world file this update sends and owes no marker (plugin.sh markers --check)
markers=out/ArgoniaMapMarkers.esp
if [ -d plugin/ArgoniaMapMarkers ]; then
  # built again only when its YAML moved; checked again only when the YAML, the world file, its map folder, a file the
  # map data's build read last time, or which places exist has moved (2026-12-15: 31 s of processor every pass)
  keyed markers-esp --version markers --tree plugin/ArgoniaMapMarkers --in "$markers" -- bash tools/ArgoniaPlugin/plugin.sh markers-esp \
    || red "ArgoniaMapMarkers.esp: plugin.sh markers-esp failed (above)"
  if [ -n "$bonly" ]; then skip "map markers check" "bash tools/ArgoniaPlugin/plugin.sh markers --check"; else
  keyed markers-check --version markers --tree plugin/ArgoniaMapMarkers --in "$esm" --dir "$(dirname "$esm")/map" \
    --names newworld/places --reads -- bash tools/ArgoniaPlugin/plugin.sh markers --check \
    || red "ArgoniaMapMarkers.esp: plugin.sh markers --check failed (above): its key is not the world file's sha256, or a marker is owed"
  fi
fi
# the scenes and the quests read of the places plugin only what tools/questform/places_view.py digests (every form, every
# actor, each placed thing's base, and everything placed round their own placements): a place change that moves none
# of it rebuilds neither (2026-12-14: every place change rebuilt both, about 330 s); their tools' code by declared
# version alone (tools/output_versions.json)
# a view that cannot be read keys the step on the whole plugin, never on nothing
# (the records they and their forms name, followed through; their cells and squares whole; the places' talk; which
# record has which editor id; the cells' headers), and each quest's own slice of it beside (quests-slices.json), so a
# reseed says which quests moved
# (made again only when one of the files it reads changed size or time since it was last made: the scenes' and the
# quests' keys both ask for it)
view() { local st; st=$(stat -c '%n %s %Y' "$esp" "$scenes" "$quests" out/questform-nw/* "$forms_dir"/scenes/* "$forms_dir"/rumours/* 2>/dev/null | sha256sum || true)
  if [ ! -s "$KEY_DIR/places-view.txt" ] || [ "$st" != "$(cat "$KEY_DIR/places-view.stat" 2>/dev/null)" ]; then
    "$hs_py" -m tools.questform.places_view "$esp" "$scenes" "$quests" --forms out/questform-nw --forms "$forms_dir/scenes" \
      --forms "$forms_dir/rumours" --per-quest "$KEY_DIR/quests-slices.json" > "$KEY_DIR/places-view.txt" \
      && echo "$st" > "$KEY_DIR/places-view.stat" || { sha256sum < "$esp" > "$KEY_DIR/places-view.txt"; rm -f "$KEY_DIR/places-view.stat"; }
  fi
  echo "$KEY_DIR/places-view.txt"; }
hs_py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
# and of Argonia.esp only its records (tools/questform/argonia_view.py): never its header, never a loading screen
# (2026-12-15: the header's author line alone rebuilt 74 scenes and every quest); a view that cannot be read keys the
# step on the whole plugin
argonia_view() { "$hs_py" -m tools.questform.argonia_view "$argonia" > "$KEY_DIR/argonia-view.txt" 2>/dev/null || sha256sum < "$argonia" > "$KEY_DIR/argonia-view.txt"
  echo "$KEY_DIR/argonia-view.txt"; }
# The scenes and the quests are compiled to their forms first, alone (seconds, no load order), and the seed with its
# read-back and checks is keyed on those forms' content: a change of the story's records or a place's files that
# compiles to the same forms seeds nothing (2026-12-15: a building style's row, a stock container's and a place's
# owed-cooks ledger each remade 74 scenes and every quest, 150 to 2,900 s). The compile runs again when a file it
# read, a folder it listed, or which files the story and the places hold has moved. Beside the forms the seed and
# its checks read: the two plugins as views, the world file, the talk, the form ids (the story's and each place's),
# the magic patch, the scripts, and what their Python checks opened the last time they ran green (kept by
# with_reads, summed by reads_of; plugins apart, which enter by view)
forms_dir=$KEY_DIR/forms
forms_of() { tree_manifest "$1" "${@:3}" > "$KEY_DIR/$2-forms.manifest" 2>/dev/null || : > "$KEY_DIR/$2-forms.manifest"; echo "$KEY_DIR/$2-forms.manifest"; }
reads_of() { python3 tooling/steps.py reads-sum "$1" > "$KEY_DIR/$1-reads.txt"; echo "$KEY_DIR/$1-reads.txt"; }
with_reads() {   # <step> <command...>: the command with its Python processes' reads and the places' form ids its seed
  # looked up recorded (Talk.PlaceIds); both kept when it ends green
  local n=$1 rc=0; shift; : > "$KEY_DIR/$n.reads.new"; : > "$KEY_DIR/$n.ids.new"
  env ARGONIA_READ_LOG="$KEY_DIR/$n.reads.new" ARGONIA_IDS_LOG="$KEY_DIR/$n.ids.new" PYTHONPATH="$repo/tooling/importlog${PYTHONPATH:+:$PYTHONPATH}" "$@" || rc=$?
  if [ $rc = 0 ]; then python3 tooling/steps.py reads-keep "$n" "$KEY_DIR/$n.reads.new"
    python3 -m tools.questform.ids_used keep "$KEY_DIR/$n.ids.new" "$KEY_DIR/$n.ids"; fi
  rm -f "$KEY_DIR/$n.reads.new" "$KEY_DIR/$n.ids.new"
  return $rc; }
# the places' form ids a seed reads: the values of the keys its last green run looked up, never every place's
# formids*.json whole (2026-12-15: a renumbering of the places' refs, 2,135 files, reseeded both, 1,566 s); with no
# kept list yet, every one
ids_of() { python3 -m tools.questform.ids_used of "$KEY_DIR/$1.ids" > "$KEY_DIR/$1-ids.txt"; echo "$KEY_DIR/$1-ids.txt"; }
# what the C# seed and checks read beside the forms (Talk.cs, ServiceGate.cs, QuestForm.cs, QuestCheck.cs)
QUEST_DATA=(newworld/story/talk newworld/sources/magic/patch.json
  newworld/story/data/service_gates.json newworld/story/data/db/place_give.jsonl tools/questform tools/ArgoniaPlugin papyrus
  story/data/db/faction.jsonl story/data/db/item.jsonl story/data/db/item_asset_record.jsonl)   # QuestKit.cs Rows
# never newworld/sources/people whole: people_of
# of the people sources a seed takes each person's shown name, to find it in the lines it builds (Talk.cs PeopleNames,
# Says; QuestForm.cs HeardRows) or, by the person's id, to head the topic about them: people_of <step> <texts...> writes
# the id and name of each person whose name, or topic, is in those texts (a folder's files), and nobody else's. It errs
# wide (a name counts when each of its words is anywhere in them); a source that cannot be read gives every source's bytes
people_of() { local n=$1; shift
  python3 - newworld/sources/people "$@" > "$KEY_DIR/$n-people.txt" 2>/dev/null <<'PY' || sha256sum newworld/sources/people/*.json > "$KEY_DIR/$n-people.txt"
import json, sys
from pathlib import Path
said = []
def strings(v):
    if isinstance(v, str):
        said.append(v)
    elif isinstance(v, (dict, list)):
        for x in v.values() if isinstance(v, dict) else v:
            strings(x)
for d in sys.argv[2:]:
    for f in sorted(p for p in Path(d).rglob("*") if p.is_file()):
        text = f.read_text(encoding="utf-8")
        strings(json.loads(text)) if f.suffix == ".json" else said.append(text)
said = "\n".join(said)
for f in sorted(Path(sys.argv[1]).glob("*.json")):
    doc = json.loads(f.read_text(encoding="utf-8"))
    for p in doc.get("people", []) if isinstance(doc, dict) else []:
        pid, name = p.get("id"), p.get("name")
        if not isinstance(name, (str, type(None))):
            sys.exit(1)      # the C# stops on such a name: the sources whole, so the seed runs and says it
        if pid and name and name != "Guard" and (all(w in said for w in name.split()) or f"talk.name:{pid}" in said):
            print(json.dumps([f.stem, pid, name]))
PY
  echo "$KEY_DIR/$n-people.txt"; }
# the key on its way out, its listing given the people sources by their folder alone (`digested`, never a moved input): what
# the seed reads of them is in the key by people_of, and tooling/judged.py, which asks the listing which files a step
# reads, still finds each of them there, one added since the seed last ran among them
people_listed() { local k; k=$(cat); echo "digested newworld/sources/people/" >> "$KEY_DIR/inputs/$k.txt"; echo "$k"; }
# the places plugin by its content alone: the early run reads it where it was built and the run in turn as its staged copy,
# and `--in` of the file holds that path (2026-12-25: every pass that made a place ran this check twice on the same bytes)
plugin_sum() { file_sum "$esp" > "$KEY_DIR/places-plugin.sum"; echo "$KEY_DIR/places-plugin.sum"; }
ls "$forms_dir"/scenes/*.json >/dev/null 2>&1 || rm -f "$KEY_DIR/scenes-forms.step.json"   # the forms gone: compiled again
scenes_forms_ok=1
# compiled over the very places plugin the scenes and quests are built over: a form states where a place's person stands,
# and one read from the main tree's older plugin differs from its read-back (2026-12-26)
forms_over=$(cd "$(dirname "$esp")" 2>/dev/null && pwd)
ARGONIA_PLACES_DIR=$forms_over keyed scenes-forms --version scenes --in "$(plugin_sum)" --names newworld/story --names newworld/places --reads -- \
  bash tools/ArgoniaPlugin/plugin.sh scenes-forms "$forms_dir/scenes" "$forms_dir/rumours" || scenes_forms_ok=""
scenes_in() { input_key @scenes "$(view)" "$esm" "$(argonia_view)" out/questform-windows.json "$scenes" "$(forms_of "$forms_dir" scenes scenes rumours)" "$(reads_of scenes)" "$(ids_of scenes)" "$(people_of scenes "$forms_dir/scenes" newworld/story/talk)" \
  -- newworld/story/scenes/formids.json "${QUEST_DATA[@]}" "${KEY_BUILD_NOISE[@]}" "${PG_CHECK_ONLY[@]}" | people_listed; }
scenes_key=$(scenes_in)
if [ -z "$scenes_forms_ok" ]; then red "scenes: their forms did not compile (above)$( [ -f "$scenes" ] && echo ": the quests below are built over the last scenes built")"
elif key_fresh scenes "$scenes_key"; then echo "scenes: inputs unchanged, $scenes kept"; else
  if ARGONIA_PLACES_DIR="$(cd "$(dirname "$esp")" && pwd)" SCENES_FORMS="$forms_dir/scenes" SCENES_RUMOURS="$forms_dir/rumours" \
       with_reads scenes bash tools/ArgoniaPlugin/plugin.sh scenes; then
  key_mark scenes "$(scenes_in)"
  else red "scenes: plugin.sh scenes failed (above)$( [ -f "$scenes" ] && echo ": the quests below are built over the last scenes built")"; fi
fi
step "SKSE stage, papyrus, scenes"
[ -f "$scenes" ] || red "scenes: no $scenes: plugin.sh scenes built none"
# the new world's quests (plugin.sh quests; DEPLOY_QUESTS="<ids>" names the ones this deploy carries), built over this places plugin, read back to zero and checked, with their SEQ
quests=out/ArgoniaQuests.esp; quests_seq=out/SEQ/ArgoniaQuests.seq; scenes_seq=out/SEQ/ArgoniaScenes.seq
[ -f "$scenes_seq" ] || red "scenes: no $scenes_seq: plugin.sh scenes writes it (ARG_PlaceTalk is Start Game Enabled: no SEQ, no place talk)"
# the quests' forms compiled first, as the scenes' (a deploy of named quests, DEPLOY_QUESTS, compiles its own)
quests_forms_ok=1; quests_ready=(); quests_named=()
[ -z "${DEPLOY_QUESTS:-}" ] || quests_named=(newworld/story newworld/places newworld/sources/people)   # its own compile reads the records, and makes the forms people_of would read
if [ -z "${DEPLOY_QUESTS:-}" ]; then
  ls out/questform-nw/*.json >/dev/null 2>&1 || rm -f "$KEY_DIR/quests-forms.step.json"
  ARGONIA_PLACES_DIR=$forms_over keyed quests-forms --version quests --in "$(plugin_sum)" --names newworld/story --names newworld/places --reads -- \
    bash tools/ArgoniaPlugin/plugin.sh quests-forms || quests_forms_ok=""
  quests_ready=(QUESTS_FORMS_READY=1)
fi
quests_in() { input_key @quests "$(view)" "$esm" "$(argonia_view)" "$scenes" "$quests" "$(forms_of out/questform-nw quests)" "$(reads_of quests)" "$(ids_of quests)" "$(people_of quests out/questform-nw)" -- newworld/story/quests/formids.json "${QUEST_DATA[@]}" "${KEY_BUILD_NOISE[@]}" "${PG_CHECK_ONLY[@]}" "${quests_named[@]}" | people_listed; }
quests_key=$(quests_in)
if [ -z "$quests_forms_ok" ]; then red "quests: their forms did not compile (above)"
elif key_fresh quests "$quests_key"; then echo "quests: inputs unchanged, $quests kept"
  [ -f out/questform-nw-verdicts.prev ] && mv out/questform-nw-verdicts.prev out/questform-nw-verdicts.jsonl
else
  # run whatever the places found: on the last good plan of a place whose plan failed (held above), and said so
  [ -z "${held// }" ] || echo "quests: built over the places plugin with the last good plans of:$held"
  # which quests' own slice of the places plugin moved since the last green seed (the rest moved by forms or shared reads)
  "$hs_py" -m tools.questform.places_view --moved "$KEY_DIR/quests-slices.kept.json" "$KEY_DIR/quests-slices.json" || true
  if [ ! -f "$scenes" ]; then red "quests: not built: no scenes plugin to build them over"
  elif ! FORMIDS_FROZEN=1 ARGONIA_PLACES_DIR="$(cd "$(dirname "$esp")" && pwd)" ARGONIA_SCENES="$scenes" with_reads quests env "${quests_ready[@]}" ${bonly:+QUESTS_FAST=1} QUESTS_WORLD_APART=1 bash tools/ArgoniaPlugin/plugin.sh quests ${DEPLOY_QUESTS:-}; then
    red "quests: plugin.sh quests failed (above; each quest's row in the table)"
  else
  # built only (QUESTS_FAST): never marked, so the next pass with its checks seeds and checks them in full
  [ -n "$bonly" ] || { key_mark quests "$(quests_in)"; cp -f "$KEY_DIR/quests-slices.json" "$KEY_DIR/quests-slices.kept.json" 2>/dev/null || true; }
  rm -f out/questform-nw-verdicts.prev
  fi
fi
# The quests against the built places (hostiles at switch-on, reach, start states): they read the forms, the place
# files, the built plans and the story's records, never the quests plugin, so they are their own step, keyed on what
# they read: a story row that moves no form runs these checks alone, never the seed (2026-12-15)
qw=out/questform-nw-verdicts-world.jsonl
[ -s "$qw" ] || rm -f "$KEY_DIR/quests-world.step.json" "$KEY_DIR/quests-world.red.json"
if [ -n "$bonly" ]; then skip "quests against the built places (hostiles, reach, start states)" "bash tools/ArgoniaPlugin/plugin.sh quests-world"
elif ls out/questform-nw/*.json >/dev/null 2>&1; then
  ARGONIA_PLACES_DIR="$(cd "$(dirname "$esp")" && pwd)" keyed quests-world --version quests --in "$(forms_of out/questform-nw quests)" --in "$(plugin_sum)" \
    --names newworld/places --reads -- bash tools/ArgoniaPlugin/plugin.sh quests-world \
    || red "quests: hostiles at switch-on, reach or start states failed (above; each row in the table)"
  # the table's rows of these checks are this step's, whichever of the two steps ran
  if [ -f out/questform-nw-verdicts.jsonl ] && [ -f "$qw" ]; then
    { grep -vE '"check": "(hostiles at switch-on|reach|start states)"' out/questform-nw-verdicts.jsonl || true; cat "$qw"; } > out/questform-nw-verdicts.new
    mv out/questform-nw-verdicts.new out/questform-nw-verdicts.jsonl
  fi
fi
step "quests (seed, read back, diff, checks)"
}
if [ "${early:-0}" = 1 ]; then
  echo "early: the scenes and quests over the plugin just written, beside the place checks"
  quests_part; reds_out || true; exit 0
fi
from_seal=0
fc_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-faces"
shared_fc=$fc_dir   # the faces folder every game-files check builds from; a bake made during an update goes back into it
if [ $preflight = 0 ]; then
  # the update: the checked game files, shipped as the game files check that made it left it
  seal=$(seal_pick "$seal_key") || { echo "places deploy refused: no checked game files${seal_key:+ $seal_key}: run places_deploy.sh --preflight" >&2; exit 1; }
  lay_key=$(basename "$seal")
  t=$SECONDS
  if key_fresh lay-bake "$lay_key"; then SEAL_SKIP=derived/argonia-faces/ seal_verify "$seal"; else seal_verify "$seal"; fi \
    || { echo "places deploy refused: the checked game files $lay_key no longer holds the files it checked: run places_deploy.sh --preflight" >&2; exit 1; }
  # a set of checked game files whose faces fall short of its people is refused before the machine is touched
  python3 - "$seal" <<'PY' || { echo "places deploy refused: the checked game files $lay_key's faces fall short of its people (above)" >&2; exit 1; }
import json, sys
from pathlib import Path
s = Path(sys.argv[1])
f = json.loads((s / "faces.json").read_text()) if (s / "faces.json").exists() else None
nifs = sum(1 for p in (s / "derived/argonia-faces").rglob("*.nif")) if (s / "derived/argonia-faces").is_dir() else 0
if f is None:
    sys.exit(print("the checked game files records no faces count (made before faces.json): game files check again") or 1)
need = f["people"] - f["to_bake"]
print(f"checked game files faces: {nifs} heads for {f['people']} people ({f['to_bake']} to bake after the update)")
sys.exit(1 if nifs < need else 0)
PY
  seal_commit=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["commit"])' "$seal/manifest.json")
  echo "places deploy: shipping the checked game files $lay_key (main ${seal_commit:0:9}), its files checked in $(( SECONDS - t )) s"
  from_seal=1; stg=$seal
  esp=$seal/places/plugin/ArgoniaNWPlaces.esp; seq=$seal/places/plugin/SEQ/ArgoniaNWPlaces.seq
  argonia=$seal/Argonia.esp; markers=$seal/ArgoniaMapMarkers.esp; scenes=$seal/ArgoniaScenes.esp; scenes_seq=$seal/SEQ/ArgoniaScenes.seq
  quests=$seal/ArgoniaQuests.esp; quests_seq=$seal/SEQ/ArgoniaQuests.seq
  pex=("$seal"/scripts/*.pex)
  live_derived="${ARGONIA_DERIVED:-$HOME/.argonia/derived}"   # where the kits' models are made: sent from there (send_kits)
  export ARGONIA_DERIVED=$seal/derived
  export FACES_ESP=$esp   # tools/places/faces.py reads the people of the plugin it bakes and lays, never this tree's own build
  fc_dir=$ARGONIA_DERIVED/argonia-faces
fi
if [ $preflight = 1 ]; then
  # a set of checked game files is of a commit: refused while the tree holds edits not committed (the game files check's own files excepted)
  foreign=$(tree_foreign)
  [ -z "$foreign" ] || { echo "places game-files check refused: the tree is not its commit; commit or clear these first:" >&2; echo "$foreign" >&2; exit 1; }
  built_from=$(git rev-parse HEAD)   # the commit the build reads; the seal names it, whatever lands meanwhile
  # the quests' verdicts are this run's: a run that stops before its quest step shows every quest check not reached,
  # never an earlier run's verdicts as if this commit's (put back only when the quest step finds its inputs unchanged)
  [ -f out/questform-nw-verdicts.jsonl ] && mv out/questform-nw-verdicts.jsonl out/questform-nw-verdicts.prev
fi
if [ $from_seal = 0 ]; then
stale=$("$hs_py" -m tools.places refresh --dry-run | awk -F: '/: to refresh/{print $1}')
held=""   # places whose plan failed: every step below runs on their last good plan, and says so
if [ -n "$stale" ] || [ ! -f "$esp" ]; then
  echo "places deploy: refreshing first: ${stale:-the plugin is missing}"
  # a failed plan is remembered by its inputs and reported red again, unplanned, until they move; the other places
  # are still made and checked, and every later step still runs (every red of a run in one table, never one a run)
  # shellcheck disable=SC2086
  fail_key=$(input_key -- $(for p in $stale; do echo "newworld/places/$p"; done) tools/places "${KEY_NOISE[@]}" "${KEY_BUILD_NOISE[@]}")
  if [ -f "$KEY_DIR/refresh-failed.key" ] && [ "$(cat "$KEY_DIR/refresh-failed.key")" = "$fail_key" ] && [ -s "$KEY_DIR/refresh-failed.places" ]; then
    cat "$KEY_DIR/refresh-failed.txt" >&2
    held=$(cat "$KEY_DIR/refresh-failed.places")
    red "refresh: the plans of ${held% } stopped on the same faults as last time (above; their files have not changed since)"
  fi
  todo=$(for p in $stale; do [[ " $held " == *" $p "* ]] || echo "$p"; done | tr '\n' ' ')
  # the scenes and quests start as soon as the refresh has written the plugin, beside its place checks, and the refresh
  # waits for them before it returns (refresh.after_write; each heavy step still admitted by the heavy lock); a later
  # rewrite of the plugin moves their keys and they run again in turn below
  [ -z "$bonly" ] || { export ARGONIA_REFRESH_NO_CHECKS=1; skip "place checks of the refreshed places" "python -m tools.places refresh $stale"; }
  export ARGONIA_REFRESH_AFTER_WRITE="bash $here/places_deploy.sh --early-quests" ARGONIA_EARLY_LOG="$KEY_DIR/early-quests.log"
  first=1; failed=0; redp=""; : > "$KEY_DIR/refresh-failed.new"
  while [ -n "${todo// }" ] || { [ $first = 1 ] && [ -z "$stale" ]; }; do
    first=0; rout=$(mktemp); rrc=0
    # shellcheck disable=SC2086
    "$hs_py" -m tools.places refresh $todo 2>&1 | tee "$rout" || rrc=$?   # pipefail: the refresh's own code
    if [ "$rrc" -ge 128 ]; then
      # killed (a signal), not failed: nothing to remember, the next run makes it again
      echo "places deploy: the refresh was stopped by a signal (rc $rrc): run again" >&2; rm -f "$rout"; exit 1
    fi
    if [ "$rrc" = 3 ]; then
      # refresh.STOPPED: a place behind the world, or a place row not as committed. Nothing is levelled or built here
      echo "places deploy: STOPPED, nothing built (the reasons above): bring main level and commit, then run again" >&2; rm -f "$rout"; exit 1
    fi
    [ "$rrc" != 0 ] || { rm -f "$rout"; break; }
    failed=1
    awk '/^FAIL /{n=3} n>0{print; n--} /^[a-z0-9-]+: /{print} /problems?$/{print}' "$rout" | grep -vE "^heavy:" | head -40 >> "$KEY_DIR/refresh-failed.new" || true
    # only the places that failed, each with its red checks (a plan with problems, or checks short of all green)
    why=$(awk '/^FAIL /{f = f (f ? ", " : "") $2 " " $3} /^check [a-z0-9-]+: [0-9]+\/[0-9]+ green/{split($3, n, "/"); if (n[1] < n[2]) print $2 " its checks failed: " f; f = ""} /^build [a-z0-9-]+: planned .* [1-9][0-9]* problems?$/{print $2 " its plan has problems (rows above)"} /^refresh: [a-z0-9-]+.s plan failed/{sub(/^refresh: /, ""); sub(/.s plan failed/, " its plan failed"); print}' "$rout")
    echo "$why" >> "$KEY_DIR/refresh-failed.new"
    while IFS= read -r w; do [ -n "$w" ] && red "refresh: $w"; done <<<"${why:-the refresh failed (above)}"
    redp="$redp $(awk '{sub(":", "", $1); print $1}' <<<"$why" | tr '\n' ' ')"   # red already: not checked again below
    # a place whose plan failed stops the build at it: the rest are made again without it, its last good plan kept
    planfail=$(awk '/^build [a-z0-9-]+: planned .* [1-9][0-9]* problems?$/{sub(":", "", $2); print $2}' "$rout" | tr '\n' ' '); rm -f "$rout"
    was=$todo
    todo=$(for p in $todo; do [[ " $planfail " == *" $p "* ]] || echo "$p"; done | tr '\n' ' ')
    # nothing more held back (checks red, or a plan failed outside the named places): the plugin stands as written
    [ "$todo" != "$was" ] || break
    held="$held $planfail"
  done
  if [ $failed = 1 ]; then
    mv "$KEY_DIR/refresh-failed.new" "$KEY_DIR/refresh-failed.txt"; echo "$fail_key" > "$KEY_DIR/refresh-failed.key"
    echo "$held" > "$KEY_DIR/refresh-failed.places"
  else
    rm -f "$KEY_DIR/refresh-failed.new"
    [ -n "${held// }" ] || rm -f "$KEY_DIR/refresh-failed.key" "$KEY_DIR/refresh-failed.txt" "$KEY_DIR/refresh-failed.places"
  fi
  # places checked against the plugin before this refresh changed it are checked again once, against the new one
  # (those this refresh made, and those it found red or held, are not: they were judged against it just now)
  left=$("$hs_py" -m tools.places refresh --dry-run | awk -F: '/: to refresh/{print $1}' | while read -r p; do [[ " $held $redp $(echo $stale) " == *" $p "* ]] || echo "$p"; done | tr '\n' ' ')
  [ -z "$bonly" ] || left=""   # built only: no place is checked again
  if [ -n "${left// }" ]; then
    echo "places deploy: checking again against the new game files: $left"
    # shellcheck disable=SC2086
    "$hs_py" -m tools.places refresh $left || red "refresh: checking $left again failed (above)"
    left=$("$hs_py" -m tools.places refresh --dry-run | awk -F: '/: to refresh/{print $1}' | while read -r p; do [[ " $held $redp $(echo $stale) " == *" $p "* ]] || echo "$p"; done | tr '\n' ' ')
  fi
  [ -n "$bonly" ] || [ -z "${left// }" ] || red "refresh: still out of date after checking again: $left"
  unset ARGONIA_REFRESH_AFTER_WRITE
  [ -z "${held// }" ] || echo "places deploy: the steps below run on the last good plans of:$held (the plugin holds them as they were before their change)"
fi
[ -f "$esp" ] || { reds_out; echo "places deploy: no places plugin at all ($esp): no later step can run" >&2; exit 1; }
# the tests of the refresh stop here (PREFLIGHT_REFRESH_ONLY=1): every later step needs the real tools and machines
[ -z "${PREFLIGHT_REFRESH_ONLY:-}" ] || { reds_out || exit 1; exit 0; }
step "refresh (plan, write, dump, checks of the places that changed)"
# our own SKSE pack (argonia-skse: door and sign names, the dodge buffer) staged here at its recorded sha256, pushed
# below before the stack is copied, so a deploy of the places carries the pack main records
# fetched again only when the packs' rows or the folder that holds them moved
keyed skse-fetch --version packs --in mods/dependencies.json --in "$HOME/.argonia/mods" -- bash -c 'python3 "$1" fetch --only argonia-skse >/dev/null' _ "$(dirname "$0")/stack.py" \
  || red "SKSE pack: stack.py fetch argonia-skse"
# every pack of ours the update will copy (argonia-skse, argonia-soundtrack) is here or cached by its recorded hash:
# a version is never called ready while a pack its update needs is absent
# asked again only when the packs' rows or the folder that holds them moved
keyed packs-present --version packs --in mods/dependencies.json --in "$HOME/.argonia/mods" -- python3 "$(dirname "$0")/stack.py" packs-present \
  || red "packs: a pack of ours the update copies is missing (stack.py packs-present)"
# staged again only when the pack or its row changed (the push below sends that row alone)
stage_key=$(cat <(python3 "$(dirname "$0")/stack.py" list-key) "$HOME/.argonia/mods/built-argonia-skse-$(python3 -c 'import json; print(next(m["sha256"][:12] for m in json.load(open("mods/dependencies.json"))["mods"] if m["id"] == "argonia-skse"))').tar" "$(dirname "$0")/stack.py" | sha256sum | cut -c1-16)
if [ "$(cat "$HOME/.argonia/state/places-deploy-stage.key" 2>/dev/null)" != "$stage_key" ]; then
  if python3 "$(dirname "$0")/stack.py" stage >/dev/null; then
    mkdir -p "$HOME/.argonia/state"; echo "$stage_key" > "$HOME/.argonia/state/places-deploy-stage.key"
  else red "SKSE stage: stack.py stage"; fi
fi
# and every compiled script of ours the world file's records name (ANW_*: the travel, unlock and light powers ...),
# so the start proof's Papyrus read finds them bound before a full deploy has run
# asked only when a script's content moved since the compiled copies were last found whole: never by a file's time,
# which a checkout sets to now (2026-12-15: a fresh tree read every script as newer than its compiled copy)
pap_key=$(input_key @papyrus -- papyrus)
pap_ok=""; [ "$(cat "$KEY_DIR/papyrus.key" 2>/dev/null)" != "$pap_key" ] || pap_ok=1
for s in papyrus/*.psc; do   # the quests plugin names the generic quest scripts and MQ101's opening too   # a script with no compiled copy, or an older one, is compiled first
  c=out/gpu/papyrus/$(basename "$s" .psc).pex; [ -f "$c" ] && { [ "$c" -nt "$s" ] || [ -n "$pap_ok" ]; } && continue
  # the compiler is on the play machine: records_jobs.sh starts it when off (and stops it after), never while the owner streams
  # a replay on a scratch tree never compiles: the compiler is on the play machine, which a replay never starts
  [ -z "${PREFLIGHT_REPLAY:-}" ] || { echo "replay: $s is newer than its compiled copy: not compiled here"; break; }
  # built only (blackout): the play machine is never started from here; a script changed since the last compile stops
  # the build, and the lead runs the compile session first (infra/gpu-box/records_jobs.sh papyrus)
  [ -z "$bonly" ] || { red "papyrus: $s changed since its compiled copy: the compile session is owed first (infra/gpu-box/records_jobs.sh papyrus, the lead's to start)"; continue; }
  echo "papyrus: $s not compiled: records_jobs.sh papyrus"
  "$(dirname "$0")/records_jobs.sh" papyrus || red "papyrus: not compiled (above; out/gpu/compile.log): the steps below read the last compiled scripts"
  break
done
if [ ${#reds[@]} = 0 ] || ! printf '%s\n' "${reds[@]}" | grep -q '^papyrus:'; then key_mark papyrus "$pap_key"; fi
for f in out/gpu/papyrus/*.pex; do [ -f "papyrus/$(basename "$f" .pex).psc" ] && pex+=("$f"); done
# the update copies a copy taken now, with its build.json: a landing that rebuilds out/places meanwhile changes neither
# what is copied nor what the record names (the record is this copy, whose readback must match)
stg=$(mktemp -d); trap 'rm -rf "$stg"; [ -z "$own_steplog" ] || rm -f "$ARGONIA_HEAVY_STEPLOG" "$ARGONIA_HEAVY_STEPLOG.times"' EXIT; checks=$stg/checks.txt
mkdir -p "$stg/places/plugin"; cp "$plugdir/ArgoniaNWPlaces.esp" "$plugdir/build.json" "$stg/places/plugin/"
ln -s "$(pwd)/out/places/shards" "$stg/places/shards"
esp="$stg/places/plugin/ArgoniaNWPlaces.esp"
python3 -c 'import hashlib,json,sys; b=json.load(open(sys.argv[2])); sys.exit(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest() != b["esp_sha256"])' "$esp" "$stg/places/plugin/build.json" \
  || { echo "places deploy refused: out/places/plugin changed while it was copied (a build ran): run again" >&2; exit 1; }
for p in "${pex[@]}"; do [ -f "$p" ] || { echo "no $p: run infra/gpu-box/records_jobs.sh papyrus" >&2; exit 1; }; done
# the places' scenes are built over exactly this places plugin, read back to zero and checked, or nothing is sent
# built again only when an input changed: the two plugins under it, the rumours' windows, the scene, talk and quest
# sources, and the builder's own code (deploy_keys.sh); the same inputs build the same plugin, already checked
. "$(dirname "$0")/deploy_keys.sh"
# Argonia.esp, the map markers, the scenes and the quests (quests_part, above): already made by the early run beside
# the place checks when their inputs have not moved since
quests_part
# the quests held to the proven set: a check alone, rerun when the ledger, the stations or the quest forms move
proven_key=$(input_key @proven out/questform-nw/*.json -- tools/questform/provingground)
if [ -n "$bonly" ]; then skip "quests held to the proven set" "python -m tools.questform proven out/questform-nw"
elif ! key_fresh proven "$proven_key"; then
  "$hs_py" -m tools.questform proven out/questform-nw | grep -E "^(FAIL|proven)" || true
  key_mark proven "$proven_key"
fi
step "quests held to the proven set"
if [ -n "$bonly" ]; then skip "deploy faults of the plugin (every place's checks green against it)" "places_deploy.sh --preflight"
  echo "BUILT ONLY (blackout trial, tooling/blackout.py): every file built from main ${built_from:-?}; no check ran" > "$checks"; fi
[ -n "$bonly" ] || VERDICTS_OUT="$stg/verdicts.json" VERDICTS_COMMIT="${built_from:-}" python3 - "$esm" "$esp" > "$checks" <<'PY' || { cat "$checks"; [ -n "${PLACES_FORCE:-}" ] && echo "PLACES_FORCE: deployed past the faults above" >> "$checks"; } || red "places: the plugin's places are not all green (the lines above)"
import json, os, sys
sys.path.insert(0, "")
from pathlib import Path
esm, esp = Path(sys.argv[1]), Path(sys.argv[2])
b = json.loads((esp.parent / "build.json").read_text())
from tools.places import refresh, worldparts
from tools.places.plugin_places import all_places
# this process only reads, and asks the same thing of each place three times (the faults, the rows, the table): a
# place's files are walked and summed once (2026-12-15: 657 walks of the place folders, 59 s of processor a pass)
from tools.places import build as _B
def _once(f):
    kept = {}
    def g(*a, **k):
        key = (a, tuple(sorted(k.items())))
        if key not in kept:
            kept[key] = f(*a, **k)
        return dict(kept[key]) if isinstance(kept[key], dict) else kept[key]
    return g
_B.built_files, _B.checked_files, refresh.current = _once(_B.built_files), _once(_B.checked_files), _once(refresh.current)
bad = refresh.deploy_faults(esp.parent.parent)   # a check of exactly this plugin, nothing else (owed or not)
from tools.places import variant
bad += [f"{pid}: not in the plugin (its plan reads world records that moved): python -m tools.places refresh {pid}"
        for pid in sorted(set(variant.game_places(Path("newworld/places"))) - set(all_places(b)))]
# every place the plugin holds (all_places), never only those remade in this run: a place carried over keeps its
# records and its check, and both must be green against these game files
for pid in all_places(b):
    bad += [f"{pid}: {w}" for w in worldparts.stale(pid, esm.resolve())]
    c = Path("out/places/shards") / pid / "check.json"
    r = json.loads(c.read_text()) if c.exists() else {}
    if r and refresh.stands(esp.parent.parent, pid):   # this plugin, or the place's own inputs unchanged
        red = [f"{k} {v['n']}" for k, v in sorted(r["results"].items()) if not v["ok"]]
        print(f"{pid}: {len(r['results']) - len(red)}/{len(r['results'])} checks green" + (f" (red: {', '.join(red)})" if red else ""))
        # every red check holds the game files back (accepted findings are already green): a place with red checks
        # was once let through here, and game files with Helstrom's people and streets red were called ready
        if red:
            bad.append(f"{pid}: its checks failed: {', '.join(red)} (python -m tools.places check {pid})")
    else:
        bad.append(f"{pid}: not checked against these game files (python -m tools.places refresh {pid})")
# the table this verdict was judged from, kept with the game files so anyone can check "ready" in one look
from tools.places import verdicts
Path(os.environ.get("VERDICTS_OUT", "/dev/null")).write_text(json.dumps(
    verdicts.table(esp.parent.parent, os.environ.get("VERDICTS_COMMIT", "")), indent=1) + "\n")
if bad:
    print("\n".join(bad))
sys.exit(1 if bad else 0)
PY
[ -f "$checks" ] && cat "$checks"
step "deploy faults of the plugin"
# every cell the place layer (and the proving ground's stations) override lists its worldspace's border as the world
# file does, and every marker a player is moved to lies inside its border and bounds (docs/design/worldspaces.md,
# Borders in the cells): a cell override without its border holds the player there ("You cannot go that way")
borders=("$esm" "$esp"); [ -f out/ArgoniaProvingGround.esp ] && borders+=(out/ArgoniaProvingGround.esp)
# checked once per set of plugins: the same files passed before need no second read
# keyed by what each check reads of the plugins (tools/places/plugin_parts.py: borders the worlds, regions, outside
# cells and the markers a player is moved to; vmad the records' types and scripts; seq the quests), never their whole
# bytes: a moved reference or a person's package leaves all three standing; the world file by its bytes; the tool by
# the files the command reaches (tooling/argonia_seed_files.py --entry)
parts_of() { local kind=$1; shift; local f="$KEY_DIR/parts-$kind.txt"; mkdir -p "$KEY_DIR"
  { "$HOME/.argonia/venv/bin/python" -m tools.places.plugin_parts "$kind" "$@" || echo "unread $*"; } > "$f"; echo "$f"; }
mapfile -t border_code < <(python3 tooling/argonia_seed_files.py --entry NewWorldBorders.cs)
border_key=$(input_key @borders "$esm" "$(parts_of borders "${borders[@]:1}")" -- "${border_code[@]}" "${KEY_BUILD_NOISE[@]}")
if [ -n "$bonly" ]; then skip "borders" "dotnet ArgoniaPlugin.dll nwborders check"
elif ! key_fresh borders "$border_key"; then
  DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH" dotnet "$(bash tools/ArgoniaPlugin/bin.sh)/ArgoniaPlugin.dll" nwborders check "${borders[@]}" \
    && key_mark borders "$border_key" \
    || [ -n "${PLACES_FORCE:-}" ] || red "borders: a plugin's cells or markers miss their border (above)"
fi
step "borders"
# every script property of the world file, the place layer and our plugin binds in the game: the newer script layout,
# its form held, of the type it takes (tools/newworld/world/vmad.py); read here, never first at the start proof
vm_files=("${borders[@]}"); [ -f out/Argonia.esp ] && vm_files+=(out/Argonia.esp)
vmad_key=$(input_key @vmad "$esm" "$(parts_of vmad "${vm_files[@]:1}")")
if [ -n "$bonly" ]; then skip "script properties" "python -m tools.newworld.world.vmad"
elif ! key_fresh vmad "$vmad_key"; then
  "$HOME/.argonia/venv/bin/python" -m tools.newworld.world.vmad "${vm_files[@]}" \
    && key_mark vmad "$vmad_key" \
    || [ -n "${PLACES_FORCE:-}" ] || red "script properties: a script property binds to no form of its kind (above)"
fi
step "script properties"
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
bin=$(bash tools/ArgoniaPlugin/bin.sh)   # this tree's own build of the tool, made once per content of its sources
mapfile -t seq_code < <(python3 tooling/argonia_seed_files.py --entry Seq.cs)
seq_key=$(input_key @seq "$(parts_of seq "$esp")" "$seq" -- "${seq_code[@]}" "${KEY_BUILD_NOISE[@]}")
key_fresh seq "$seq_key" || { dotnet "$bin/ArgoniaPlugin.dll" seq "$esp" "$seq" || { echo "no start-game quest in $esp: no SEQ needed"; rm -f "$seq"; }
  key_mark seq "$(input_key @seq "$(parts_of seq "$esp")" "$seq" -- "${seq_code[@]}" "${KEY_BUILD_NOISE[@]}")"; }
hs_py=$(command -v "$HOME/.argonia/venv/bin/python" || command -v python3)
# every person's face (tools/places/faces.py, docs/design/appearances.md section 5, decision 0014): the copies of an
# unchanged source face made here, and the made files checked before anything is sent; the people's own findings (no
# face, one face, look or set of clothes for two, a look the race does not allow, a record not its people row) are each
# place's check `faces`, judged at its landing and read above; the people whose own look needs a bake are baked after
# the update below
# a folder with no baked face stamped (lost or new) is first restored from the newest bake kept in the bucket: each
# face stands by its own signature, so only the people whose face inputs changed are baked again
if ! grep -q '"bake:' "$fc_dir/stamps.json" 2>/dev/null; then
  last=$(aws s3 ls s3://argonia-private-050977237313/nw/faces/ | sort | tail -1 | awk '{print $4}')
  [ -n "$last" ] && mkdir -p "$(dirname "$fc_dir")" && aws s3 cp --only-show-errors "s3://argonia-private-050977237313/nw/faces/$last" - \
    | tar -C "$(dirname "$fc_dir")" -xf - && echo "faces: restored the bake of $last"
fi
step "seq, faces restore"
mark "preflight (refresh, scripts, SKSE stage, scenes, checks, borders)"
# a made file's step runs again only when what it reads moved: the files it made (its folder), the places plugin and
# the place files where it reads them, its spec, and the code it imported last time (traced); about 160 s a run before
# (faces 50, the banners' check 68, the signs' 44) though nothing they read had changed (2026-12-08)
made_key() { local name=$1 dir=$2 a files=() dirs=() seen=0; shift 2; tree_manifest "$dir" > "$KEY_DIR/$name.manifest" 2>/dev/null || true
  for a in "$@"; do if [ "$a" = -- ]; then seen=1; elif [ $seen = 1 ]; then dirs+=("$a"); else files+=("$a"); fi; done
  input_key "@$name" "$KEY_DIR/$name.manifest" "${files[@]}" ${dirs[@]:+--} "${dirs[@]}"; }
export MADE_FACES="faces faces-check faces-whole"
# of the places' files, never a walk's ledger, a time log or a rulings ledger: no face reads one (2026-12-15: seven walk
# fault ledgers made every face stale)
# the key that judges the step is the key that marks it: one function (2026-12-15: the mark was made without the
# exclusions, so no key ever matched and the faces, with their dump of the plugin, ran every pass: 181 to 657 s)
# reads only what the faces read (tools/places/faces.py inputs): the plugin's records of people and faces, the world file,
# each place's people in its plan and its people rows; never a place's other files (2026-12-18: any place's refs, owed
# lists or form ids remade every face) nor the plugin's other records (2026-12-25: any piece of any place did;
# docs/design/staleness.md)
faces_in() { FACES_ESP="$esp" "$hs_py" -m tools.places.faces inputs > "$KEY_DIR/faces-people.txt" 2>/dev/null || echo "unread $(date +%s%N)" > "$KEY_DIR/faces-people.txt"
  MADE_TRACES=$MADE_FACES made_key faces "$fc_dir" "$esm" "$KEY_DIR/faces-people.txt"; }
faces_key=$(faces_in)
if key_fresh faces "$faces_key" && [ -s "$KEY_DIR/faces.json" ]; then
  echo "faces: inputs unchanged, the faces kept"; cp "$KEY_DIR/faces.json" "$stg/faces.json"
else
  faces_ok=1
  trace_imports faces "$hs_py" -m tools.places.faces build || { faces_ok=0; red "faces: python -m tools.places.faces build failed (above)"; }
  if [ -n "$bonly" ]; then skip "faces check and the bake's dry check" "python -m tools.places.faces check --before-bake"; else
  frc=0; trace_imports faces-check "$hs_py" -m tools.places.faces check --before-bake > "$stg/faces-check.txt" || frc=$?
  tail -40 "$stg/faces-check.txt"; [ $frc = 0 ] || { faces_ok=0; red "faces: the findings above"; }
  # the checked game files is whole or not made: every person of every place the plugin holds has a face (a few new ones baked after
  # the update); a build that saw no people, or lost a folder, stops here (2026-12-06: a checked game files of 0 faces for 132 people)
  # the bake's selection and link check, dry (no Creation Kit): only people, nothing pointing into the world file,
  # so a fault of the bake's copy shows here and never first in the update's bake step
  "$hs_py" -c 'import sys; from tools.places import build; build._build_tool(); build.tool("faces", sys.argv[1], "-", str(build.WORLD_ESM))' "$esp" \
    || { faces_ok=0; red "faces: the bake's copy of the plugin failed its dry check (above)"; }
  fi
  trace_imports faces-whole "$hs_py" -m tools.places.faces whole > "$stg/faces.json" || { faces_ok=0; red "faces: not whole: $(tr '\n' ' ' < "$stg/faces.json" | cut -c1-200)"; }
  # built only: never marked, so the next pass with its checks runs the faces' checks
  [ $faces_ok = 0 ] || [ -n "$bonly" ] || { cp "$stg/faces.json" "$KEY_DIR/faces.json"; key_mark faces "$(faces_in)"; }
fi
cat "$stg/faces.json"
echo "stage: $esp ($(stat -c %s "$esp") bytes), ${seq} ($( [ -f "$seq" ] && stat -c %s "$seq" || echo none)), ${pex[*]}"
[ $dry = 1 ] && { reds_out || exit 1; echo "dry run: nothing sent"; exit 0; }
# the made files, built and checked here before anything reaches the machine: the Hist's sick and dead textures
# (tools/places/hist_states.py), the factions' banners (tools/newart/banners.py), the trade signs (tools/newart/signs.py)
# and the still and swaying copies (tools/newart/still.py), each painted or copied from the player's own files
# (decision 0014) and copied by stack.ps1 over every mod from ours\derived-NewWorld\<name>
hs_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-hist-states"
bn_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-banners"
mn_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-menus"
sg_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-signs"
mk_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-mapmarkers"
st_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-still"
ey_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-eye"
sw_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-sway"
rd_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-roads"   # the Imperial roads' models (tools/newworld/roadkit.py)
mc_dir="$repo/mcm"   # the player's settings page (MCM Helper's MCM/Config/Argonia), our own committed files
"$hs_py" -m tools.places.hist_states build || red "Hist states: python -m tools.places.hist_states build failed (above)"
"$hs_py" -m tools.newart.banners build || red "banners: python -m tools.newart.banners build failed (above)"
bn_key=$(made_key banners "$bn_dir" newworld/sources/art/faction-banners.json)
if [ -n "$bonly" ]; then skip "banners check" "python -m tools.newart.banners check"
elif key_fresh banners "$bn_key"; then echo "banners: the made banners and their check unchanged: kept"
elif trace_imports banners "$hs_py" -m tools.newart.banners check >/dev/null; then key_mark banners "$(made_key banners "$bn_dir" newworld/sources/art/faction-banners.json)"
else red "banners: python -m tools.newart.banners check"; fi
"$hs_py" -m tools.newart.signs build || red "signs: python -m tools.newart.signs build failed (above)"
sg_key=$(made_key signs "$sg_dir" newworld/sources/art/trade-marks.json)
if [ -n "$bonly" ]; then skip "signs check" "python -m tools.newart.signs check"
elif key_fresh signs "$sg_key"; then echo "signs: the made signs and their check unchanged: kept"
elif trace_imports signs "$hs_py" -m tools.newart.signs check >/dev/null; then key_mark signs "$(made_key signs "$sg_dir" newworld/sources/art/trade-marks.json)"
else red "signs: python -m tools.newart.signs check"; fi
"$hs_py" -m tools.newart.still build >/dev/null && { [ -n "$bonly" ] || "$hs_py" -m tools.newart.still check >/dev/null; } \
  || red "still copies: python -m tools.newart.still build, then check"
# the Eye of Argonia's made models (tools/newart/eye.py, nw-art A9): the glass Eye and the setting the quests carry
"$hs_py" -m tools.newart.eye build >/dev/null && { [ -n "$bonly" ] || "$hs_py" -m tools.newart.eye check >/dev/null; } \
  || red "eye models: python -m tools.newart.eye build, then check"
# the main menu and the loading screens (tools/newart/menus.py): the plates, the planes, the fonts and the loading menu
keyed menus-build --version menus --tree newworld/sources/art --dir "$mn_dir" --reads -- "$hs_py" -m tools.newart.menus build \
  || red "menus: python -m tools.newart.menus build failed (above)"
# the map markers (tools/newart/mapmarkers.py): SkyUI's own mapmarkerart.swf patched with our glyphs by FFDec on this
# machine, laid as a derived folder like the menus (never committed)
keyed mapmarkers-build --version mapmarkers --tree newworld/art/map-markers --dir "$mk_dir" --reads -- "$hs_py" -m tools.newart.mapmarkers build \
  || red "map markers: python -m tools.newart.mapmarkers build failed (above)"
mn_key=$(made_key menus "$mn_dir" newworld/sources/art/menus.json)
if [ -n "$bonly" ]; then skip "menus check" "python -m tools.newart.menus check"
elif key_fresh menus "$mn_key"; then echo "menus: the made menus and their check unchanged: kept"
elif trace_imports menus "$hs_py" -m tools.newart.menus check >/dev/null \
  && "$hs_py" -m tools.newart.menus shapes --out "$HOME/.argonia/cache/menus-shapes" >/dev/null; then key_mark menus "$(made_key menus "$mn_dir" newworld/sources/art/menus.json)"
else red "menus: python -m tools.newart.menus check, then shapes (the picture covers every screen shape, the fact shows)"; fi
mark "faces, banners, signs, still copies (build VM)"
if [ -n "${ARGONIA_ROWCACHE_REDS:-}" ] && [ -s "$ARGONIA_ROWCACHE_REDS" ]; then
  while IFS= read -r l; do red "kept result: $l"; done < "$ARGONIA_ROWCACHE_REDS"
fi
# a cache a lane's check reuses is read afresh by this whole run: a difference is a red of the cache (and drops it)
[ -z "$bonly" ] || skip "doors cache read afresh" "python -m tools.places.draft.doors --cache-verify"
[ -n "$bonly" ] || keyed doors-cache --version doors-cache --reads -- "$hs_py" -m tools.places.draft.doors --cache-verify >/dev/null \
  || red "doors cache: a kept source reading differs from a fresh one (python -m tools.places.draft.doors --cache-verify)"
# the one table of every red this run found: any red, and nothing is saved, copied or marked ready
reds_out || exit 1
# the game files this update carries: every machine step below is stamped with it, so a rerun of the same build starts at the
# first step not done, and any change of what is copied copies it all again
lay_key=$(input_key "$esm" "$esp" "$argonia" "$markers" "$scenes" "$scenes_seq" "$seq" "$quests" "$quests_seq" "${pex[@]}" "$fc_dir/bake.json" "$fc_dir/stamps.json" \
  -- infra/gpu-box tools/places/hist_states.py tools/newart mcm)
if [ $preflight = 1 ]; then
  # the checked game files: only a green game files check writes one, of exactly the files it built and checked
  ds=(); for d in "$fc_dir" "$hs_dir" "$bn_dir" "$mn_dir" "$sg_dir" "$st_dir" "$sw_dir" "$ey_dir" "$rd_dir"; do ds+=("derived/$(basename "$d")=$d"); done
  ds+=("derived/argonia-mcm=$mc_dir")
  # the kits' models the plugins draw, whatever folder a place's kit is in
  mkdir -p "$stg/set/derived"; for d in "${ds[@]}"; do mkdir -p "$stg/set/${d%%=*}"; done
  kits_list "$stg/set" "$esp" "$esm" "$scenes" "$quests" "$argonia" > "$stg/kits.list" \
    || { echo "places game-files check: the kits' folders could not be read" >&2; exit 1; }
  "$hs_py" -m tools.places.plugin_places links-into "$esp" - "$stg/links.json" "$argonia" "$markers" "$scenes" "$quests" \
    || { echo "places game-files check: a plugin names a record of the places plugin that is another thing (above)" >&2; exit 1; }
  # a placed thing a list of ours names, or one of a persistent group, without the persistent flag crashes a new game
  # (2026-12-26): no set is made with one, the blackout trial included
  "$hs_py" -m tools.places.placed_links "$esm" "$argonia" "$markers" "$esp" "$scenes" "$quests" \
    || { echo "places game-files check: a placed thing is not flagged as its group and our lists need it (above): a new game would crash" >&2; exit 1; }
  ps=(); for p in "${pex[@]}"; do ps+=("scripts/$(basename "$p")=$p"); done
  # the files the game files check wrote (form ids) committed by path, so the checked game files' commit is exactly what was built
  gen=$(tree_generated)
  # a replay on a scratch tree (tooling/shared_test_replay.py) commits and pushes nothing
  [ -z "${PREFLIGHT_REPLAY:-}" ] || { [ -z "$gen" ] || echo "replay: form ids left uncommitted: $gen"; gen=""; }
  if [ -n "$gen" ]; then
    foreign=$(tree_foreign)
    [ -z "$foreign" ] || { echo "places game-files check refused: the tree changed under the game files:" >&2; echo "$foreign" >&2; exit 1; }
    # shellcheck disable=SC2086
    tooling/lane_commit.sh -m "places preflight: the form ids its build gave" -- $gen \
      || { echo "places game-files check: its form ids could not be committed" >&2; exit 1; }
    # the form ids must be on origin by the end of this step, or the main tree drifts from origin and every later
    # check runs from a stale tree
    git fetch -q origin && git diff --quiet origin/main -- $gen \
      || { echo "places game-files check: its form ids were committed here but are not on origin/main" >&2; exit 1; }
  fi
  seal_make "$lay_key" "$built_from" "$checks" places/plugin/ArgoniaNWPlaces.esp="$esp" \
    places/plugin/build.json="$(dirname "$esp")/build.json" places/plugin/SEQ/ArgoniaNWPlaces.seq="$seq" \
    Argonia.esp="$argonia" ArgoniaMapMarkers.esp="$markers" faces.json="$stg/faces.json" links.json="$stg/links.json" kits.list="$stg/kits.list" verdicts.json="$stg/verdicts.json" ArgoniaScenes.esp="$scenes" SEQ/ArgoniaScenes.seq="$scenes_seq" ArgoniaQuests.esp="$quests" SEQ/ArgoniaQuests.seq="$quests_seq" \
    "${ps[@]}" "${ds[@]}" "world@$esm" || { echo "places game-files check: the checked game files could not be written" >&2; exit 1; }
  [ -z "$bonly" ] || { echo "PLACES GAME FILES BUILT (blackout, not checked): build $lay_key at $SEAL_DIR/$lay_key (built from main ${built_from:0:9}${gen:+; its form ids committed after})"; exit 0; }
  echo "PLACES GAME FILES CHECK OK: build $lay_key checked at $SEAL_DIR/$lay_key (built from main ${built_from:0:9}${gen:+; its form ids committed after}); nothing sent"; exit 0
fi
fi   # the build-VM part: a lay ships a seal and builds nothing
hs_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-hist-states"
bn_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-banners"
mn_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-menus"
sg_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-signs"
mk_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-mapmarkers"
st_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-still"
ey_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-eye"
sw_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-sway"
rd_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-roads"   # the Imperial roads' models (tools/newworld/roadkit.py)
mc_dir="${ARGONIA_DERIVED:-$HOME/.argonia/derived}/argonia-mcm"; [ -d "$mc_dir" ] || mc_dir="$repo/mcm"
# the dry run of an update: what it would do, read against what this machine last sent (no call to the play machine):
# each machine step run or skipped for this build, and each folder's files to send and to delete, with the delete
# share a real update refuses
lay_plan() {
  local n plan nold ndel
  for n in plugins hist-states banners menus mapmarkers signs still eye kits sway roads mcm faces stack bake start-proof record; do
    key_fresh "lay-$n" "$lay_key" 2>/dev/null && echo "  step $n: done for this build, skipped" || echo "  step $n: runs"
  done
  for n in "argonia-hist-states=$hs_dir" "argonia-banners=$bn_dir" "argonia-menus=$mn_dir" "argonia-mapmarkers=$mk_dir" "argonia-signs=$sg_dir" "argonia-still=$st_dir" \
           "argonia-eye=$ey_dir" "argonia-sway=$sw_dir" "argonia-roads=$rd_dir" "argonia-mcm=$mc_dir" "argonia-faces=$fc_dir"; do
    local tmp; tmp=$(mktemp); [ -d "${n#*=}" ] && tree_manifest "${n#*=}" > "$tmp" || : > "$tmp"
    plan=$(sync_plan "$KEY_DIR/sent/${n%%=*}.manifest" "$tmp" 2>/dev/null || true)
    nold=$(grep -c . "$KEY_DIR/sent/${n%%=*}.manifest" 2>/dev/null || true); ndel=$(grep -c '^del ' <<<"$plan" || true)
    echo "  folder ${n%%=*}: $(grep -c '^put ' <<<"$plan" || true) to send, $ndel to delete of ${nold:-0}$( \
      [ "${nold:-0}" -gt 0 ] && [ $(( ndel * 100 )) -gt $(( ${nold:-0} * ${SYNC_MAX_DEL_SHARE:-25} )) ] && echo ': REFUSED by the delete share')"
    rm -f "$tmp"
  done
}
if [ $dry = 1 ]; then echo "dry run of the update of build $lay_key: nothing sent"; lay_plan; exit 0; fi
# never under the owner's stream: the update restarts the stack. It waits for the stream to end (up to 4 hours),
# re-reading every 5 minutes, unless DEPLOY_STREAM_WAITED=1 says the caller already waited.
if [ $dry = 0 ] && [ $preflight = 0 ] && [ -z "${DEPLOY_STREAM_WAITED:-}" ]; then
  . "$here/stream_guard.sh"
  for _ in $(seq 48); do
    live=$(stream_verdict "$(stream_raw)")
    [ "$live" = streaming ] || break
    echo "places deploy: a stream session is live; waiting for it to end"
    f=$(mktemp -u); mkfifo "$f"; read -r -t 300 <> "$f" || true; rm -f "$f"
  done
  [ "$live" = streaming ] && { echo "places deploy refused: the stream is still live after 4 hours" >&2; exit 3; }
fi
run="$here/run.sh"
"$run" up
mark "machine up"
t0=$(date +%s%3N); mt=$("$run" ps '[DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()' | tr -dc 0-9); t1=$(date +%s%3N)
echo "clock: the machine is $(( ${mt:-0} - (t0 + t1) / 2 )) ms ahead of the build VM (read within $(( t1 - t0 )) ms)"
put_plugins() {
  "$run" ps 'New-Item -ItemType Directory -Force C:\argonia\ours\newworld\SEQ, C:\argonia\ours\scripts, C:\argonia\infra | Out-Null' &&
  "$run" put "$esp" C:/argonia/ours/newworld/ArgoniaNWPlaces.esp &&
  { [ ! -f "$markers" ] || "$run" put "$markers" C:/argonia/ours/newworld/ArgoniaMapMarkers.esp; } &&   # after the world file (stack.ps1)
  "$run" put "$scenes" C:/argonia/ours/newworld/ArgoniaScenes.esp &&   # laid after the places plugin by stack.ps1
  { [ ! -f "$argonia" ] || "$run" put "$argonia" C:/argonia/ours/Argonia.esp; } &&   # the plugin the quests and scenes name (stack.ps1 OursPlugins)   # laid after the places plugin by stack.ps1
  "$run" ps 'Remove-Item C:\argonia\ours\newworld\SEQ\*.seq -Force -EA SilentlyContinue' &&
  { [ ! -f "$seq" ] || "$run" put "$seq" C:/argonia/ours/newworld/SEQ/; } &&
  { [ ! -f "$quests" ] || "$run" put "$quests" C:/argonia/ours/newworld/ArgoniaQuests.esp; } &&
  "$run" put "$scenes_seq" C:/argonia/ours/newworld/SEQ/ &&
  { [ ! -f "$quests_seq" ] || "$run" put "$quests_seq" C:/argonia/ours/newworld/SEQ/; } &&
  "$run" put "${pex[@]}" C:/argonia/ours/scripts/
}
lay_step plugins "$lay_key" put_plugins
# each made folder is sent by what changed since its last send (deploy_keys.sh sync_dir): an unchanged file keeps its
# time on the machine, so stack.ps1 copies only the files that changed
lay_step hist-states "$lay_key" sync_dir "$hs_dir" C:/argonia/ours/derived-NewWorld/argonia-hist-states argonia-hist-states textures
lay_step banners "$lay_key" sync_dir "$bn_dir" C:/argonia/ours/derived-NewWorld/argonia-banners argonia-banners textures
lay_step menus "$lay_key" sync_dir "$mn_dir" C:/argonia/ours/derived-NewWorld/argonia-menus argonia-menus textures meshes interface
[ ! -d "$mk_dir" ] || lay_step mapmarkers "$lay_key" sync_dir "$mk_dir" C:/argonia/ours/derived-NewWorld/argonia-mapmarkers argonia-mapmarkers interface
lay_step signs "$lay_key" sync_dir "$sg_dir" C:/argonia/ours/derived-NewWorld/argonia-signs argonia-signs textures
lay_step still "$lay_key" sync_dir "$st_dir" C:/argonia/ours/derived-NewWorld/argonia-still argonia-still meshes
[ ! -d "$ey_dir" ] || lay_step eye "$lay_key" sync_dir "$ey_dir" C:/argonia/ours/derived-NewWorld/argonia-eye argonia-eye meshes textures
lay_step kits "$lay_key" send_kits "$seal/kits.list" "$live_derived"
lay_step sway "$lay_key" sync_dir "$sw_dir" C:/argonia/ours/derived-NewWorld/argonia-sway argonia-sway meshes
[ ! -d "$rd_dir" ] || lay_step roads "$lay_key" sync_dir "$rd_dir" C:/argonia/ours/derived-NewWorld/argonia-roads argonia-roads meshes
lay_step mcm "$lay_key" sync_dir "$mc_dir" C:/argonia/ours/derived-NewWorld/argonia-mcm argonia-mcm MCM
send_faces() { sync_dir "$fc_dir" C:/argonia/ours/derived-NewWorld/argonia-faces argonia-faces meshes textures; }
lay_step faces "$lay_key" send_faces
# the one update and read-back (readback.sh): the Data copy of each plugin must equal the game files'
. "$here/readback.sh"
lay_stack() {
  "$run" put "$here/stack.ps1" C:/argonia/infra/ &&
  python3 "$here/stack.py" pscheck stack.ps1 &&   # parsed on the machine before it runs: a fault stops here by file and line
  "$run" ps 'Get-Process SkyrimSE, skse64_loader -EA SilentlyContinue | % { $_.Kill(); $_.WaitForExit(60000) | Out-Null }' &&   # a game left open holds Data
  python3 "$here/stack.py" push --only argonia-skse &&
  stack_on_world NewWorld && readback_all "$esm" "$esp"
}
mark "lay the plugins, scripts and made files"
lay_step stack "$lay_key" lay_stack
mark "SKSE pack and the stack laid, read back"
# the bake: the Creation Kit exports the faces of everyone still listed from the plugin just copied (records_jobs.sh
# facegen: keyed per person, so a rerun bakes only the rest), then the faces are copied again and checked in full
bake() {
  local todo; todo=$("$hs_py" -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$fc_dir/bake.json")
  [ "$todo" != 0 ] || return 0   # with nothing to bake, the check before the bake above is the one check
  FACES_BUILT=1 FACES_ESP="$esp" "$here/records_jobs.sh" facegen &&   # the faces were built above: not built twice
  send_faces && stack_on_world NewWorld &&   # the plugins were read back above and are unchanged
  "$hs_py" -m tools.places.faces check | tail -40 &&
  # the faces baked here go back into the folder the next game-files check builds from, each with its signature, so
  # the next checked game files carry them and the next update neither deletes them nor bakes them again
  { [ "$fc_dir" = "$shared_fc" ] || "$hs_py" -m tools.places.faces share "$fc_dir" "$shared_fc"; }
}
# a fast update leaves the bake owed and says whose face it is: the walk starts at once, and the bake follows it
# (PLACES_NO_PROOF=1 PLACES_BAKE=1 places_deploy.sh --seal=<set>: only the bake and what follows it run)
if [ -n "${PLACES_NO_PROOF:-}" ] && [ -z "${PLACES_BAKE:-}" ]; then
  echo "step bake: left for after the walk (fast update); people with no baked face yet:"
  "$hs_py" - "$fc_dir/bake.json" "$stg/places/plugin/ArgoniaNWPlaces.esp" <<'PY' || true
import json, sys
from tools.places import build as B, plugin_places as PP
todo = set(json.load(open(sys.argv[1])))
b = json.loads((B.OUT / "plugin" / "build.json").read_text())
for pid in PP.all_places(b):
    npcs = (json.loads((B.OUT / "shards" / pid / "plan.json").read_text()).get("people") or {}).get("npcs", [])
    names = sorted(str(n.get("name") or n.get("edid")) for n in npcs if n.get("fk") in todo)
    if names:
        print(f"unbaked: {pid}: {', '.join(names)}")
PY
else lay_step bake "$lay_key" bake; fi
mark "face bake (only faces whose inputs changed) and faces laid again"
# the start proof (stack.py menu): the owner's card reaches the main menu with no DLL refused, no popup, no crash (#117)
# a fast update (update_play_machine.sh --fast, on the owner's ask) leaves it unstamped: the next full update runs it
[ -n "${PLACES_NO_PROOF:-}" ] && echo "step start-proof: left for the next full update (fast update)" ||
lay_step start-proof "$lay_key" python3 "$here/stack.py" menu --world NewWorld --coc ANWHelstrom
# the deploy's record (tools/ingame/faults.py DEPLOYS): the walks' stills of this game prove its build from any worktree
mark "start proof"
lay_step record "$lay_key" "$hs_py" -m tools.ingame.faults deployed --out "$stg" ${seal_commit:+--commit "$seal_commit"}
[ -z "${DEPLOY_QUESTS:-}" ] || python3 tooling/work_status.py quests deployed $DEPLOY_QUESTS \
  --evidence "places_deploy.sh: PLACES DEPLOY OK" || true
echo "PLACES DEPLOY OK"
