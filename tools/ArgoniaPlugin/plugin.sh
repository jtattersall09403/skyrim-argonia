#!/usr/bin/env bash
# Argonia.esp from plugin/Argonia (Spriggit YAML is the source; decision 0018).
#   plugin.sh build    plugin/Argonia -> out/Argonia.esp (Spriggit deserialize, then the conditions fixup, which
#                      needs the game data and staged profile), plugin/Argonia.ini -> out/Argonia.ini
#   plugin.sh check    build, then serialize it back and diff with plugin/Argonia (round trip clean), then read the
#                      ESP back (tools/ArgoniaPlugin list): every override carries its change; writes the records table

#   plugin.sh questcheck  build, then ask of every ARG_ quest whether it can happen: walks, starts, shapes, reachable stages,
#                      endings, zones, people, offers, doors (QuestCheck.cs; --selftest runs its rules on hand-made models)
#   plugin.sh placecheck build, then check every actor and object the plugin places against the winning navmesh, the
#                      surface under it and the statics round it (PlaceCheck.cs)
#   plugin.sh questform-read <dir>  build, then turn every quest of ours built from a quest form back into its form,
#                      from the ESP alone (QuestFormRead.cs): <dir>/<quest id>.json
#   plugin.sh pg-test [station...|changed]  the proving ground's stations seeded alone over the new world (seed-forms), read back,
#                      compared with their forms, checked and held to the proven set (docs/design/block-test.md)
#   plugin.sh scenes [place...]  every place's town and arrival scenes (tools.questform.scenes) and its people's talk
#                      (newworld/story/talk) and the quests' rumours, both in ARG_PlaceTalk and read back to zero (the rumours'
#                      start windows from out/questform-windows.json, which the seed writes), seeded alone by the forms-only
#                      seed over the new world's load order (their speakers are ArgoniaNWPlaces.esp's people, so they
#                      build into a plugin after it, out/ArgoniaScenes.esp), read back, compared with their forms to zero,
#                      checked and questchecked; their form ids are kept in newworld/story/scenes/formids.json;
#                      ARGONIA_PLACES_DIR names the places plugin's folder (default the main tree's)
#   plugin.sh quests [quest id...]  the new world's quests (their YAML views) seeded alone over the new world's load
#                      order into out/ArgoniaQuests.esp (ids in newworld/story/quests/formids.json), its SEQ, read back,
#                      compared with their forms to zero, checked, questchecked and placechecked
#   plugin.sh questform-test  the generic builder end to end, off game: the example opening's
#                      pier copy (tools/tests/data/questform) seeded into a scratch plugin, read back, compared with the
#                      forms (apart from resolved positions), the read-back forms checked, questcheck run on it
#   plugin.sh markers [--check]  the world map's markers the built world file lacks, or holds with another type, into
#                      plugin/ArgoniaMapMarkers (Spriggit YAML of ArgoniaMapMarkers.esp, laid after the world file;
#                      NewWorldMarkers.cs): the map data made fresh from the places in a scratch copy (as
#                      tooling/map_check.sh makes it), the plugin written over the world file (keyed on its sha256),
#                      serialized, round-tripped clean, and the world file and it checked together (nwmap check);
#                      --check writes nothing: the committed YAML built and checked over today's world file, exit 1
#                      when it is not that file's or a marker is owed (the rebuild's proof of its markers stage);
#                      ARGONIA_NW_ROOT names the tree whose out/newworld it reads (default this one, else the main tree)
#   plugin.sh seed [--refused-ok]  regenerate plugin/Argonia from shutdown.json, the load order's winners and the
#                      quest forms (every quest record that fits, compiled fresh to out/questform); game data
#                      needed: $ARGONIA_GAME_ROOT/Data or ~/games/skyrimse/Data, the staged profile ~/.argonia/stack/MO2;
#                      a form the builder refuses is left out and listed only when its quest is on $rewriting (quests being
#                      rewritten whole), any other refusal fails the seed; --refused-ok leaves out every refused form;
#                      then builds the seeded plugin and runs questcheck and placecheck: either failing fails the seed
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd); cd "$repo"
export DOTNET_ROOT="$HOME/.dotnet" PATH="$HOME/.dotnet:$PATH" DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
spriggit=("$HOME/.argonia/spriggit/0.41.0/Spriggit.CLI")  # pinned in infra/build-vm/toolchain.lock
spr=(-p Spriggit.Yaml -v 0.41.0)
yaml=plugin/Argonia; esp=${ARGONIA_ESP:-out/Argonia.esp}; bin=""   # the tool's folder, found at its first call (bin.sh)
py=$(ls "$HOME/.argonia/venv/bin/python" 2>/dev/null || echo python3)
rewriting=  # quests being rewritten whole (comma-separated ids): the seed may leave these out
forms() { rm -rf out/questform; "$py" -m tools.questform compile --all --out out/questform --owed-ok >/dev/null; }  # every record that fits
# the load-order readers (seed-forms, questform-read, questcheck, placecheck, queststarts, coreholds: 2 to 5 GB unbounded) start only when
# their measured memory is free (tools/places/heavy_lock.py); workstation GC, conserving memory, the heap bounded to
# the kind's measured floor and a quarter (heap_floor.json; ARGONIA_SEED_HEAP overrides): an unbounded heap let a seed's garbage
# reach 4 to 6 GB over live data of 1.3 to 2.5 GB (ARGONIA_MEMLOG=gc); one that outgrows the bound runs once more unbounded, and says so
. "$(dirname "${BASH_SOURCE[0]}")/heap_bound.sh"
# one line of a `many` list (Many.cs): many_row <output file> <command and its arguments...>
many_row() { python3 -c 'import json,sys; print(json.dumps({"out": sys.argv[1], "args": sys.argv[2:]}))' "$@"; }
many_rc() { cat "$1.rc" 2>/dev/null || echo 1; }   # a command's return code; one that never ran failed
# the tool is the build of this tree's own sources, made once per content of them and found again by every call
# (bin.sh): no call builds, and no tree runs another tree's build
tool() { [ -n "$bin" ] || bin=$(bash "$(dirname "${BASH_SOURCE[0]}")/bin.sh") || { bin=""; echo "plugin.sh: the build failed (above)" >&2; return 1; }
  case "$1" in seed-forms|questform-read|questcheck|placecheck|queststarts|coreholds|many) ;; *) dotnet "$bin/ArgoniaPlugin.dll" "$@"; return ;; esac
  mkdir -p "$HOME/.argonia/state/seed-phases"
  local err; err=$(mktemp); trap 'rm -f "${err:-}"' RETURN
  run() { env DOTNET_gcServer=0 DOTNET_GCConserveMemory=7 ${1:+DOTNET_GCHeapHardLimit=$1} \
      ARGONIA_PHASES="${ARGONIA_PHASES:-$HOME/.argonia/state/seed-phases/$(basename -- "$3" .esp).jsonl}" \
      python3 -m tools.places.heavy_lock run --kind "$2 $(basename -- "$3" .esp)${UNBOUND:+ unbounded}" -- dotnet "$bin/ArgoniaPlugin.dll" "${@:2}" 2> >(tee "$err" >&2); }
  # questcheck and placecheck hold under 1.5 GB of live data and run unbounded
  local bound; bound=$(heap_bound "$1" "$2")   # heap_bound.sh: the kind's measured floor and a quarter
  local rc=0; run "$bound" "$@" || rc=$?
  if [ "$rc" != 0 ] && [ -n "$bound" ] && grep -qE "OutOfMemory|Out of memory" "$err"; then
    echo "plugin.sh: $1 outgrew its heap bound (ARGONIA_SEED_HEAP): run again unbounded (measure it: ARGONIA_MEMLOG=gc)" >&2
    # booked as its own kind, so an unbounded rerun's peak never becomes the bounded run's charge (2026-12-15: three
    # reruns at 6.6 to 9.6 GB held every later seed in the queue for 7.5 GB it never used)
    rc=0; UNBOUND=1 run "" "$@" || rc=$?
  fi
  rm -f "$err"; return $rc; }
build() {
  mkdir -p out; "${spriggit[@]}" deserialize -i "$yaml" -o "$esp" "${spr[@]}" >/dev/null
  loadorder; tool fixup "$esp" "${lo[@]}"  # the conditions Spriggit's YAML cannot carry (shutdown.json)
  cp plugin/Argonia.ini out/Argonia.ini      # the plugin's own ini, loaded beside it
  tool seq "$esp" out/SEQ/Argonia.seq        # its start-game quests, started before a new game's first frame (Seq.cs)
  echo "built $esp ($(stat -c %s "$esp") bytes), out/Argonia.ini and out/SEQ/Argonia.seq"
  # the race menu opens on the player's base race, Argonian (owner #128 item 8; Combat.cs sets it in every seed)
  grep -qx 'Race: 013740:Skyrim.esm' "$yaml/Npcs/Player - 000007_Skyrim.esm.yaml" \
    || { echo "plugin.sh: the player's base race is not ArgonianRace 013740 ($yaml/Npcs): seed from Combat.cs" >&2; return 1; }
}
loadorder() {  # the staged profile's plugins after the game's, as stack.py lays them
  local data="${ARGONIA_GAME_ROOT:-$HOME/games/skyrimse}/Data" mo2="$HOME/.argonia/stack/MO2" p f c
  lo=("$data"/{Skyrim,Update,Dawnguard,HearthFires,Dragonborn}.esm)
  for c in ccBGSSSE001-Fish.esm ccQDRSSE001-SurvivalMode.esl ccBGSSSE037-Curios.esl ccBGSSSE025-AdvDSGS.esm _ResourcePack.esl; do
    [ -f "$data/$c" ] && lo+=("$data/$c"); done
  while read -r p; do p=${p#\*}; [ -n "$p" ] || continue
    # the copy that wins in MO2: modlist.txt lists the highest priority first (rim-parry-ctd-fix's
    # RimExecutionHitSA.esp over rim-parry's; a glob took the alphabetical first)
    f=""; while read -r m; do [ -f "$mo2/mods/$m/$p" ] && { f="$mo2/mods/$m/$p"; break; }; done < <(tr -d '\r' < "$mo2/profiles/Argonia/modlist.txt" | sed -n 's/^+//p')
    [ -n "$f" ] || { echo "not staged: $p" >&2; exit 1; }; lo+=("$f")
  done < <(tr -d '\r' < "$mo2/profiles/Argonia/plugins.txt" | grep -v -i '^\*\?argonia\.esp$')
  # the new world's file, an ESM above Argonia.esp in the game: the magic patch's summons copy its creatures
  # (ARGONIA_WORLD_ESM, else this tree's build, else the main tree's)
  local w="${ARGONIA_WORLD_ESM:-out/newworld/plugin/ArgoniaNewWorld.esm}"
  [ -f "$w" ] || w="$HOME/skyrim-argonia/out/newworld/plugin/ArgoniaNewWorld.esm"
  [ -f "$w" ] && lo+=("$w")
  return 0
}
markers() {  # plugin.sh markers [--check]
  local root="${ARGONIA_NW_ROOT:-$repo}"; [ -f "$root/out/newworld/plugin/ArgoniaNewWorld.esm" ] || root="$HOME/skyrim-argonia"
  local plug="$root/out/newworld/plugin" myaml=plugin/ArgoniaMapMarkers mesp=out/ArgoniaMapMarkers.esp t
  t=$(mktemp -d); trap 'rm -rf "$t"' RETURN
  mkdir -p "$t/nw" "$t/rt" out
  for f in "$plug"/*; do [ "$(basename "$f")" = map ] || ln -s "$f" "$t/nw/"; done
  cp -r "$plug/map" "$t/nw/map"   # copied, never linked: the map data's build writes there
  ln -s "$t/nw" "$t/plugin"; [ ! -d "$plug/../relief" ] || ln -s "$(cd "$plug/.." && pwd)/relief" "$t/relief"   # the height reader looks beside the plugin folder (plugin/land, relief/read)
  (cd "$root" && "$py" -m tools.newworld.world.mapdata build --plugin "$t/nw" >/dev/null) || { echo "markers: the map data could not be made (above)"; return 1; }
  # the worldspace plan beside the world file says which isle a marker stands in (NewWorldWorldspaces.cs)
  if [ "${2:-}" != --check ]; then
    tool nwmarkers write "$plug/ArgoniaNewWorld.esm" "$t/nw/map" "$mesp" "$myaml.formids.json"
    rm -rf "$myaml"; "${spriggit[@]}" serialize -i "$mesp" -o "$myaml" -g SkyrimSE "${spr[@]}" >/dev/null
  fi
  "${spriggit[@]}" deserialize -i "$myaml" -o "$t/rt/ArgoniaMapMarkers.esp" "${spr[@]}" >/dev/null
  "${spriggit[@]}" serialize -i "$t/rt/ArgoniaMapMarkers.esp" -o "$t/y" -g SkyrimSE "${spr[@]}" >/dev/null
  diff -r "$myaml" "$t/y" >/dev/null || { echo "markers: the YAML's round trip is not clean"; diff -r "$myaml" "$t/y" | head; return 1; }
  [ "${2:-}" = --check ] || cp "$t/rt/ArgoniaMapMarkers.esp" "$mesp"
  echo "markers: round trip clean, $(find "$myaml" -name '*.yaml' | wc -l) yaml files"
  tool nwmap check "$plug/ArgoniaNewWorld.esm" "$t/nw/map" "$t/rt/ArgoniaMapMarkers.esp" > "$t/check.txt" || true
  grep -E 'nwmap check' "$t/check.txt"
  local rc=0; "$py" tooling/map_owed.py "$plug/map/markers.json" "$t/nw/map/markers.json" < "$t/check.txt" | tee "$t/owed.txt" || rc=1
  # --check: the plugin is current only when it owes nothing either (the rebuild's proof of the stage)
  if [ "${2:-}" = --check ] && grep -q '^owed:' "$t/owed.txt"; then rc=1; fi
  [ $rc = 0 ] && echo "markers: the world file and the marker plugin hold every marker as the places give it"
  return $rc
}
# The quests against the built places, read from the compiled forms (out/questform-nw), the place files and the built
# plans, never from the quests plugin: quests_world <verdicts file> marks each check's row there; 1 when one fails
quests_world() {
  local qv=$1 bad=0
  wmark() { printf '{"quest": "", "check": "%s", "ok": %s}\n' "$1" "$2" >> "$qv"; }
  set +e
  # a hostile a stage switches on stands out of reach of the place's friendly people (tools/questform/worldcheck.py)
  "$py" -m tools.questform.worldcheck --only hostiles | grep -E "^(FAIL|hostiles)"
  [ "${PIPESTATUS[0]}" = 0 ] && wmark "hostiles at switch-on" true || { wmark "hostiles at switch-on" false; bad=1; }
  # every quest thing and person reached on foot from the place's way in, a thing taken and seen from a standing point
  "$py" -m tools.questform.worldcheck --only reach ${ARGONIA_PLACES_DIR:+--out "$(dirname "$ARGONIA_PLACES_DIR")"} | grep -E "^(FAIL|reach)"
  [ "${PIPESTATUS[0]}" = 0 ] && wmark "reach" true || { wmark "reach" false; bad=1; }
  # every price a quest asks is within the gold the quests before it and its own stages give (tools/questform/startstate.py)
  "$py" -m tools.questform.startstate --check --forms out/questform-nw | grep -E "^ *(NO|start states)"
  [ "${PIPESTATUS[0]}" = 0 ] && wmark "start states" true || { wmark "start states" false; bad=1; }
  set -e
  return $bad
}
case "${1:-}" in
  quests-world)   # the quests' checks against the built places alone, their rows in out/questform-nw-verdicts-world.jsonl
    : > out/questform-nw-verdicts-world.jsonl
    quests_world out/questform-nw-verdicts-world.jsonl || { echo "quests: hostiles at switch-on, reach or start states failed (above)" >&2; exit 1; } ;;
  build) build ;;
  markers) markers "$@" ;;
  markers-esp)   # the marker plugin built from its YAML alone, for the places deploy to check and send (nothing rewritten)
    mkdir -p out && "${spriggit[@]}" deserialize -i plugin/ArgoniaMapMarkers -o out/ArgoniaMapMarkers.esp "${spr[@]}" >/dev/null \
      && echo "markers-esp: out/ArgoniaMapMarkers.esp built from plugin/ArgoniaMapMarkers" ;;
  seq) tool seq "$2" "$3" ;;   # seq <esp> <out.seq>: a plugin's SEQ file (Seq.cs), its start-game quests
  check)
    build
    rt=$(mktemp -d); trap 'rm -rf "$rt"' EXIT
    "${spriggit[@]}" serialize -i "$esp" -o "$rt/y" -g SkyrimSE "${spr[@]}" >/dev/null
    diff -r "$yaml" "$rt/y" && echo "round trip clean: $(find "$yaml" -name '*.yaml' | wc -l) yaml files"
    tool list "$esp" docs/research/skyrim/argonia-esp-records.md "${lo[@]}" ;;
  magicstudy) loadorder; [ -f "$esp" ] && lo+=("$esp"); tool magicstudy "$2" "${lo[@]}" ;;  # the spells, effects, quests, books and people the magic patch reads (MagicStudy.cs)
  surface) loadorder; tool surface "$2" "$3" "${lo[@]}" ;;
  havokstudy) loadorder; tool havokstudy "${lo[0]}" "${lo[1]}" ;;  # how Bethesda places the loose things a quest names (HavokStudy.cs): Skyrim.esm and Update.esm
  inspect) loadorder; [ -f "$esp" ] && lo+=("$esp"); tool inspect "$2" "${lo[@]}" ;;  # the load order, our built ESP last
  questcheck) build; tool questcheck "$esp" papyrus "${lo[@]}"
    "$py" -m tools.questform proven out/questform ;;  # each quest's shapes against the proven set (block-test.md)
  placecheck) build; tool placecheck "$esp" "${lo[@]}" ;;
  questform-read) build; tool questform-read "$esp" "$2" "${lo[@]}" ;;
  questform-test)
    loadorder
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    cp plugin/questform-formids.json "$tmp/ids.json"
    QUESTFORM_DIRS=tools/tests/data/questform QUESTFORM_IDS="$tmp/ids.json" tool seed "$tmp/Argonia.esp" "${lo[@]}" | grep -E "^questform|^mortality"
    tool questform-read "$tmp/Argonia.esp" "$tmp/read" "${lo[@]}"
    for f in tools/tests/data/questform/*.json; do "$py" -m tools.questform diff "$f" "$tmp/read/$("$py" -c "import json,sys; print(json.load(open(sys.argv[1]))[\"quest\"][\"id\"])" "$f").json" || diffs=1; done; [ -z "${diffs:-}" ] || echo "questform-test: the designed and built forms differ (above)"
    "$py" -m tools.questform check "$tmp"/read/*.json
    tool questcheck "$tmp/Argonia.esp" papyrus "${lo[@]}" | tail -3 ;;
  pg-test)
    export ARGONIA_HEAVY_PRIORITY="${ARGONIA_HEAVY_PRIORITY:-1}"   # the play machine waits on it: ahead of waiting jobs (a measurement passes 2)
    # the proving ground's stations (docs/design/block-test.md): seeded alone over the new world's load order by the
    # forms-only seed, read back, compared with their forms, checked, and their shapes held to the proven set; the
    # plugin is out/ArgoniaProvingGround.esp, deployed only for a walk
    mapfile -t lo < <("$py" -m tools.questform.provingground.loadorder)
    # the places' talk loads before the stations, as before the quests: a place's own person in a station's core
    # exchange has his place talk held while it is open (CoreHolds.cs)
    scenes=${ARGONIA_SCENES:-$("$py" -c "from tools.questform.provingground import loadorder as l; print(l.MAIN / 'out/ArgoniaScenes.esp')")}
    [ -f "$scenes" ] || { echo "pg-test: no $scenes (plugin.sh scenes first): its talk is held during core exchanges"; exit 1; }
    lo+=("$scenes")
    PG_SEEDING=1 PG_PARTIAL=$([ $# -gt 1 ] && echo 1 || true) "$py" -m tools.questform.provingground.stations check
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    pg=tools/questform/provingground
    # pg-test [station... | changed]: only those stations (pg05; pg11 is its three forms), or only the forms changed
    # since the last green run; with none, every station (the full run before a lane returns)
    "$py" -m tools.questform.provingground.stations ready "$tmp/forms" "${@:2}"
    ls "$tmp"/forms/*.json >/dev/null 2>&1 || { echo "pg-test: no station to build"; exit 0; }
    tool seed-forms out/ArgoniaProvingGround.esp "$pg/formids.json" "$tmp/forms" "${lo[@]}" | grep -E "^questform|^wrote|^mortality|^empty script"
    tool questform-read out/ArgoniaProvingGround.esp "$tmp/read" "${lo[@]}"
    rm -rf out/pg-read; cp -r "$tmp/read" out/pg-read   # the read-back forms, kept for a look
    for f in "$tmp"/forms/*.json; do "$py" -m tools.questform diff "$f" "$tmp/read/$("$py" -c "import json,sys; print(json.load(open(sys.argv[1]))[\"quest\"][\"id\"])" "$f").json" || diffs=1; done
    [ -z "${diffs:-}" ] || { echo "pg-test: the designed and built forms differ (above)"; exit 1; }
    "$py" -m tools.questform check "$tmp"/read/*.json
    tool questcheck out/ArgoniaProvingGround.esp papyrus "${lo[@]}" | grep -E "^(FAIL|questcheck|mortal)"
    tool speaksfirst out/ArgoniaProvingGround.esp | grep -E "^(FAIL|speaks-first)"
    [ "${PIPESTATUS[0]}" = 0 ] || { echo "pg-test: a station's openings or exchange order fail on its built records (above)"; exit 1; }
    # each built station's records and scripts keyed on this builder, so its proof holds while they stay the same
    "$py" -m tools.questform proven --note-build out/ArgoniaProvingGround.esp $(ls "$tmp"/forms/*.json | xargs -n1 basename | sed 's/[a-z]*\.json$//; s/\.json$//' | sort -u)
    "$py" -m tools.questform proven "$tmp"/read
    "$py" -m tools.questform.provingground.stations green "$tmp/forms" ;;
  scenes-forms)   # scenes-forms <forms dir> <rumour forms dir>: the scenes' forms and the quest forms their rumours read, compiled
    # alone (seconds, no load order): the game files check keys the seed and its checks on these forms' content, so a
    # change of the story's records that compiles to the same forms seeds nothing
    rm -rf "$2" "$3"; mkdir -p "$2" "$3"
    "$py" -m tools.questform.scenes build --out "$2"
    "$py" -m tools.questform compile --all --out "$3" --owed-ok >/dev/null ;;
  quests-forms)   # the quests' forms and the gated scenes' into out/questform-nw, compiled alone (as scenes-forms)
    rm -rf out/questform-nw; mkdir -p out/questform-nw
    "$py" -m tools.questform compile --world --out out/questform-nw | grep -v "^  " || true
    "$py" -m tools.questform.scenes build --gated --out out/questform-nw | grep -E "[1-9][0-9]* forms|^SCENE" || true ;;
  scenes)
    mapfile -t lo < <("$py" -m tools.questform.provingground.loadorder ${ARGONIA_PLACES_DIR:+--places "$ARGONIA_PLACES_DIR"})
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    # SCENES_FORMS and SCENES_RUMOURS: the forms already compiled (scenes-forms), read in place of a compile here
    if [ -n "${SCENES_FORMS:-}" ] && [ -n "${SCENES_RUMOURS:-}" ]; then
      mkdir -p "$tmp/forms" "$tmp/quests"; cp -r "$SCENES_FORMS/." "$tmp/forms/"; cp -r "$SCENES_RUMOURS/." "$tmp/quests/"
      ls "$tmp"/forms/*.json >/dev/null 2>&1 || { echo "scenes: no scene to build"; exit 0; }
    else
    "$py" -m tools.questform.scenes build --out "$tmp/forms" "${@:2}"
    ls "$tmp"/forms/*.json >/dev/null 2>&1 || { echo "scenes: no scene to build"; exit 0; }
    rm -rf "$tmp/quests"; "$py" -m tools.questform compile --all --out "$tmp/quests" --owed-ok >/dev/null
    fi
    # SCENES_STAND=1 (the quest check): the plugin stands while all it is made of does, and only a scene whose own inputs
    # moved is read back (tools/questform/scenes_key.py)
    whole() { "$py" -m tools.questform.scenes_key whole "$tmp/forms" "$tmp/quests" "$ARGONIA_PLACES_DIR/ArgoniaNWPlaces.esp" out/ArgoniaScenes.esp "${lo[@]}"; }
    if [ -n "${SCENES_STAND:-}" ] && [ -f out/ArgoniaScenes.esp ] && [ -f out/SEQ/ArgoniaScenes.seq ] \
        && [ "$(cat out/ArgoniaScenes.key 2>/dev/null)" = "$(whole)" ]; then
      echo "scenes: nothing they are made of moved: the plugin and its checks stand"; exit 0
    fi
    rm -f out/ArgoniaScenes.key
    [ -f out/questform-windows.json ] || echo "scenes: no out/questform-windows.json (plugin.sh seed writes it): no rumours built"
    TALK_DIR=newworld/story/talk RUMOUR_FORMS="$tmp/quests" QUEST_WINDOWS=out/questform-windows.json tool seed-forms out/ArgoniaScenes.esp newworld/story/scenes/formids.json "$tmp/forms" "${lo[@]}" | grep -E "^questform|^wrote|^mortality|^talk"
    [ "${PIPESTATUS[0]}" = 0 ] || { echo "scenes: the seed or the talk read-back failed (above)"; exit 1; }
    tool seq out/ArgoniaScenes.esp out/SEQ/ArgoniaScenes.seq   # ARG_PlaceTalk and the scenes are Start Game Enabled: no SEQ, no talk on a new game
    tool talkreach out/ArgoniaScenes.esp --seq out/SEQ/ArgoniaScenes.seq | grep -E "^(FAIL|talkreach)"
    [ "${PIPESTATUS[0]}" = 0 ] || { echo "scenes: talk the engine would not offer (above)"; exit 1; }
    # the plugin is written: its read-back, its questcheck and its start check only read it and the load order, so
    # one process runs the three in turn over one opening of the plugins (Many.cs), admitted once
    designed=$tmp/forms
    if [ -n "${SCENES_STAND:-}" ] && "$py" -m tools.questform.scenes_key each "$tmp/forms" \
        "$ARGONIA_PLACES_DIR/ArgoniaNWPlaces.esp" out/ArgoniaScenes.esp "$tmp/each.json" > "$tmp/owed.txt"; then
      export QUESTFORM_READ_ONLY=$tmp/owed.txt; designed=$tmp/owed; mkdir -p "$designed" "$tmp/read"
      while read -r s; do [ -z "$s" ] || cp "$tmp/forms/$s.json" "$designed/"; done < "$tmp/owed.txt"
    fi
    many_row "$tmp/read.txt" questform-read out/ArgoniaScenes.esp "$tmp/read" "${lo[@]}" > "$tmp/ArgoniaScenes-checks"
    many_row "$tmp/questcheck.txt" questcheck out/ArgoniaScenes.esp papyrus "${lo[@]}" >> "$tmp/ArgoniaScenes-checks"
    many_row "$tmp/starts.txt" queststarts out/ArgoniaScenes.esp "${lo[@]}" >> "$tmp/ArgoniaScenes-checks"
    tool many "$tmp/ArgoniaScenes-checks" >/dev/null || true
    grep -E "^(FAIL|questform-read)" "$tmp/read.txt" || true
    [ "$(many_rc "$tmp/read.txt")" = 0 ] || { echo "scenes: a built scene did not read back (FAIL above)"; exit 1; }
    # every scene against its read-back in one process (diff --each: each pair as its own call would compare it)
    if ls "$designed"/*.json >/dev/null 2>&1; then
      "$py" -m tools.questform diff --each --quiet-zero "$designed" "$tmp/read" || diffs=1
      [ -z "${diffs:-}" ] || { echo "scenes: the designed and built forms differ (above)"; exit 1; }
      "$py" -m tools.questform check "$tmp"/read/*.json | grep -v ": passes$" || true
    fi
    [ ! -s "$tmp/each.json" ] || "$py" -m tools.questform.scenes_key keep "$tmp/each.json"
    grep -E "^(FAIL|questcheck)" "$tmp/questcheck.txt" || true
    grep -v "^heavy: " "$tmp/starts.txt" || true
    [ -z "${SCENES_STAND:-}" ] || [ "$(many_rc "$tmp/starts.txt")$(many_rc "$tmp/questcheck.txt")" != 00 ] || whole > out/ArgoniaScenes.key
    exit "$(many_rc "$tmp/starts.txt")" ;;
  quests)
    # the new world's quests (their YAML views, newworld/story/quests): every one that fits the form, or the ids given,
    # seeded alone by the forms-only seed over the new world's load order into out/ArgoniaQuests.esp (its form ids kept
    # in newworld/story/quests/formids.json), read back, compared with the forms to zero, checked, questchecked and
    # placechecked, their shapes held to the proven set; out/questform-nw keeps the forms and out/questform-nw-read
    # the read-back ones
    mapfile -t lo < <("$py" -m tools.questform.provingground.loadorder ${ARGONIA_PLACES_DIR:+--places "$ARGONIA_PLACES_DIR"})
    # the places' talk loads before the quests: the seed holds its responses during each core exchange (CoreHolds.cs)
    scenes=${ARGONIA_SCENES:-out/ArgoniaScenes.esp}; [ -f "$scenes" ] || { echo "quests: no $scenes (plugin.sh scenes first): its talk is held during core exchanges"; exit 1; }
    lo+=("$scenes")
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    # QUESTS_FORMS_READY=1: out/questform-nw is already compiled (quests-forms), read as it stands
    [ -n "${QUESTS_FORMS_READY:-}" ] || rm -rf out/questform-nw
    rm -rf out/questform-nw-read
    # each check's verdict as it is reached, for the table the game files are judged on (tools/questform/quest_table.py)
    qv=out/questform-nw-verdicts.jsonl; : > "$qv"
    mark() { printf '{"quest": "%s", "check": "%s", "ok": %s}\n' "$1" "$2" "$3" >> "$qv"; }
    if [ -n "${QUESTS_FORMS_READY:-}" ]; then :
    else
    if [ $# -gt 1 ]; then "$py" -m tools.questform compile "${@:2}" --out out/questform-nw || { echo "quests: a named quest does not fit (above)"; exit 1; }
    else "$py" -m tools.questform compile --world --out out/questform-nw | grep -v "^  " || true; fi
    # the places' scenes that follow a quest (an overheard scene, a hearing of the main quest), built with the quests
    # since their plugin loads after the scenes' (tools/questform/scenes.py build --gated)
    "$py" -m tools.questform.scenes build --gated --out out/questform-nw | grep -E "[1-9][0-9]* forms|^SCENE" || true
    fi
    ls out/questform-nw/*.json >/dev/null 2>&1 || { echo "quests: no quest fits the form"; exit 1; }
    "$py" -m tools.questform check --set out/questform-nw | grep -v ": passes$" || true
    # QUESTS_FAST=1 (the fast update, tooling/fast_places.sh --quests): the set check stops it on a red
    [ -z "${QUESTS_FAST:-}" ] || "$py" -m tools.questform check --set out/questform-nw >/dev/null \
      || { echo "quests: the set check is red (above)"; exit 1; }
    # every quest's refusal named in one pass before anything is written, then the seed in the same load (SEED_DRY:
    # SeedForms.cs)
    set +e
    SEED_DRY=1 QUEST_TALK=1 SERVICE_GATES=newworld/story/data/service_gates.json tool seed-forms out/ArgoniaQuests.esp newworld/story/quests/formids.json out/questform-nw "${lo[@]}" | tee "$tmp/seed.txt" | grep -E "^questform|^wrote|^mortality|^empty script|^form ids"; seedrc=${PIPESTATUS[0]}
    set -e
    if grep -q "NOT GIVEN" "$tmp/seed.txt"; then
      owes=$(git log -1 --format='%h %s' "$(git log -1 --format=%H -- newworld/story/quests/formids.json)..HEAD" -- newworld/story/quests story/data/quest_lines tools/questform | cut -c1-80)
      mark "" "form ids" false; echo "quests: form ids missing from newworld/story/quests/formids.json, owed by ${owes:-a change since its last commit}"; exit 1
    fi
    mark "" "form ids" true
    [ "$seedrc" = 0 ] || { mark "" seed false; echo "quests: the seed failed or refused forms (above): fix each in its record"; exit 1; }
    if grep -qE "^questform: dry seed, [1-9]" "$tmp/seed.txt"; then   # QUESTS_GO_ON=1: the rest are read back all the same
      mark "" seed false; ok=1; echo "quests: refused forms (above): the others are read back"
    else mark "" seed true; ok=0; fi
    tool seq out/ArgoniaQuests.esp out/SEQ/ArgoniaQuests.seq
    # from here every check runs and marks its row, a red one included, so one run lists every red (the shared test's
    # table): only the seed above stops the run, since nothing after it has a plugin to read without it
    set +e
    tool talkreach out/ArgoniaQuests.esp --seq out/SEQ/ArgoniaQuests.seq | grep -E "^(FAIL|talkreach)"
    [ "${PIPESTATUS[0]}" = 0 ] && mark "" talk true || { mark "" talk false; ok=1; echo "quests: talk the engine would not offer (above)"; }
    # the read-back, questcheck, placecheck, queststarts and coreholds read only the written plugin, the forms and the
    # load order: one process runs them in turn over one opening of the plugins (Many.cs), admitted once, their lines
    # printed and marked in order after (the fast update runs the read-back alone)
    many_row "$tmp/rd.txt" questform-read out/ArgoniaQuests.esp out/questform-nw-read "${lo[@]}" > "$tmp/ArgoniaQuests-checks"
    if [ -z "${QUESTS_FAST:-}" ]; then
      many_row "$tmp/qc.txt" questcheck out/ArgoniaQuests.esp papyrus "${lo[@]}" >> "$tmp/ArgoniaQuests-checks"
      # the placement check again only when what it reads moved (tools/questform/placecheck_key.py): else its last
      # output and verdict, kept beside its key
      pck=$("$py" -m tools.questform.placecheck_key out/ArgoniaQuests.esp "$(bash "$(dirname "${BASH_SOURCE[0]}")/bin.sh")" "${lo[@]}" 2>/dev/null || echo none)
      pcd=out/questform-nw-placecheck
      if [ "$pck" != none ] && [ "$(cat "$pcd/key" 2>/dev/null)" = "$pck" ] && [ -f "$pcd/pc.txt.rc" ]; then
        cp "$pcd/pc.txt" "$pcd/pc.txt.rc" "$tmp/"; echo "quests: placecheck: what it reads unchanged ($pck): its last verdict kept"
      else many_row "$tmp/pc.txt" placecheck out/ArgoniaQuests.esp "${lo[@]}" >> "$tmp/ArgoniaQuests-checks"; fi
      many_row "$tmp/qs.txt" queststarts out/ArgoniaQuests.esp "${lo[@]}" >> "$tmp/ArgoniaQuests-checks"
      many_row "$tmp/ch.txt" coreholds --check out/ArgoniaQuests.esp "${lo[-3]}" out/questform-nw "${lo[@]}" out/ArgoniaQuests.esp >> "$tmp/ArgoniaQuests-checks"
    fi
    tool many "$tmp/ArgoniaQuests-checks" >/dev/null
    if [ -z "${QUESTS_FAST:-}" ] && [ "$pck" != none ] && [ "$(cat "$pcd/key" 2>/dev/null)" != "$pck" ] && [ -f "$tmp/pc.txt.rc" ]; then
      mkdir -p "$pcd"; cp "$tmp/pc.txt" "$tmp/pc.txt.rc" "$pcd/"; echo "$pck" > "$pcd/key"; fi
    grep -E "^FAIL|read back" "$tmp/rd.txt"
    # each quest against its read-back in one process (diff --each: each pair as its own call would compare it)
    "$py" -m tools.questform diff --each out/questform-nw out/questform-nw-read --results "$tmp/diff.txt" || diffs=1
    while read -r q rb m; do
      [ "$rb" = 1 ] && mark "$q" "read back" true || mark "$q" "read back" false
      [ "$m" = 1 ] && mark "$q" "matches its design" true || mark "$q" "matches its design" false
    done < "$tmp/diff.txt"
    [ -z "${diffs:-}" ] || { echo "quests: the designed and built forms differ (above)"; ok=1; }
    # the fast update's chosen checks end here: the seed's round-trip and each quest read back to its design
    [ -z "${QUESTS_FAST:-}" ] || { [ -z "${diffs:-}" ] || exit 1; echo "quests: fast: seeded, read back, matches its design; the other quest checks skipped"; exit 0; }
    "$py" -m tools.questform check out/questform-nw-read/*.json | grep -v ": passes$" || true
    o=$ok; qrc=$(many_rc "$tmp/qc.txt"); grep -E "^(FAIL|questcheck|mortal)" "$tmp/qc.txt" || ok=1; [ "$qrc" = 0 ] || ok=1
    [ "$ok" = "$o" ] && mark "" "quest records" true || mark "" "quest records" false
    o=$ok; prc=$(many_rc "$tmp/pc.txt"); grep -E "^ *(FAIL|placecheck)" "$tmp/pc.txt" || ok=1; [ "$prc" = 0 ] || ok=1
    [ "$ok" = "$o" ] && mark "" placements true || mark "" placements false
    # will each quest start: every alias that is not Optional fills from what the plugin loads with (QuestStarts.cs)
    o=$ok; [ "$(many_rc "$tmp/qs.txt")" = 0 ] || ok=1; grep -v "^heavy: " "$tmp/qs.txt"
    [ "$ok" = "$o" ] && mark "" "every quest starts" true || mark "" "every quest starts" false
    "$py" -m tools.questform proven out/questform-nw | grep -E "^(FAIL|proven)"
    chrc=$(many_rc "$tmp/ch.txt"); grep -E "^core holds check" "$tmp/ch.txt"
    [ "$chrc" = 0 ] && mark "" "core holds" true || { mark "" "core holds" false; ok=1; }
    tool speaksfirst out/ArgoniaQuests.esp | grep -E "^(FAIL|speaks-first)"
    [ "${PIPESTATUS[0]}" = 0 ] && mark "" "speaks first" true || { mark "" "speaks first" false; ok=1; }
    # the checks of the quests against the built places (quests_world): here, or as their own step when the caller
    # runs `plugin.sh quests-world` (QUESTS_WORLD_APART=1: the game files check, which keys them on what they read)
    [ -n "${QUESTS_WORLD_APART:-}" ] || quests_world "$qv" || ok=1
    set -e
    [ "$ok" = 0 ] || { echo "quests: talk, read-back, questcheck, placecheck, core holds, speaks-first, hostiles at switch-on, reach or start states failed (above)" >&2; exit 1; }
    # a clean seed and read-back: each quest built marks its step on the work dashboard
    "$py" tooling/work_status.py quests built $(basename -s .json -a out/questform-nw/*.json) \
      --evidence "plugin.sh quests: seeded, read back to zero, checked" || true ;;
  seed)
    forms; loadorder
    tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
    export QUESTFORM_REFUSED_OK="$rewriting"
    for a in "${@:2}"; do case "$a" in
      --refused-ok) QUESTFORM_REFUSED_OK=1 ;; *) echo "seed: unknown option $a" >&2; exit 2 ;; esac; done
    tool seed "$tmp/Argonia.esp" "${lo[@]}"
    "${spriggit[@]}" serialize -i "$tmp/Argonia.esp" -o "$tmp/y" -g SkyrimSE "${spr[@]}" >/dev/null
    rm -rf "$yaml"; mkdir -p plugin; mv "$tmp/y" "$yaml"; echo "seeded $yaml"
    build; ok=0  # a seed is done only when the built plugin's quest and placement checks find nothing
    tool questcheck "$esp" papyrus "${lo[@]}" | grep -E "^(FAIL|questcheck|mortal)" || ok=1
    tool placecheck "$esp" "${lo[@]}" | grep -E "^(FAIL|placecheck)" || ok=1
    "$py" -m tools.questform proven out/questform | grep -E "^(FAIL|proven)"
    "$py" -m tools.questform proven out/questform >/dev/null || ok=1
    [ "$ok" = 0 ] || { echo "seed: questcheck or placecheck failed (above): the seed is not done" >&2; exit 1; } ;;
  *) sed -n '2,25p' "$0"; exit 2 ;;
esac
