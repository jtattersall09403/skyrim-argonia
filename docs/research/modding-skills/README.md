# Claude Code skills and toolkits for Skyrim modding: what they hold, what we took (#108 row D2)

Study 2026-11-29. Each repo was cloned shallow into a scratch folder and its files read (paths below are inside each
repo); nothing of theirs was run except the code we adopted, after reading it. The earlier look
(`docs/research/skyrim/skyrim-tooling.md` section 0, universal-modder notes) concluded "write records as data,
budget in-game iterations, build our own bridge"; that still stands, and this study adds what the newer toolkits
hold. "As built" marks a thing we already have.

## Adopted, with the proof

| What | Where it lands | Proof |
|---|---|---|
| Crash-log reader: Crash Logger SSE parser and about 115 diagnosis rules (Phostwood's, ported by Ciltress) | `tools/crashlog/` (`vendor/` verbatim but for `.js`->`.ts` imports; `report.ts` our entry; `python3 -m tools.crashlog <log>` or `--play` to fetch the play machine's newest) | `tools/tests/test_crashlog.py`: a DLL crash names `LanternGlow.dll` first (rule `first-line-module`) and reads the game state and load order; the log is Crash Logger 1.27 on game 1.7.104, our runtime |
| Sound files on Linux: WAV/XWM/FUZ read and checked, FUZ pack and unpack, WAV made for the game (mono for a sound placed in the world) | `tools/audio.py` | `tools/tests/test_audio.py` (4 tests): vanilla `music/town/mus_village_03.xwm` reads 44.1 kHz stereo 48 kbps, packets 2230, decodes clean; a vanilla voice FUZ unpacks and repacks byte for byte (3777-byte LIP); a stereo WAV is refused as positional |
| Kit-piece measurement (openings, grid phase, cells, pivot; a piece's position and world openings at a heading) | `tools/places/kit/` (`python3 -m tools.places.kit`) | `tools/tests/test_kit.py`: Skyrim's Imperial small halls give 1Way ±Y, 2Way -X +Y, 3Way, 4Way, DeadEnd as named, grid 128, pivot [128,128]; a 4Way at (0,0) and a 1Way at corner (256,256) heading 90 meet on x=256; the half-length `ImpHall1Way64Short01` is flagged off the module |
| Building rooms and dungeons from kits | new skill `.claude/skills/place-kit-rooms`, routed from `place-system` (step 5, jobs table) and `place-rooms` | rests on the kit test above and the room machinery as built |
| Engine facts on sound (SNDR holds files, SOUN is what Papyrus plays; mono for 3D; channels 1, 2 or 6; a missing file plays silence) | `tools/audio.py` docstring, the sound lanes' one tool | facts from WingedGuardian `KNOWLEDGEBASE.md:1119-1147,1557-1567`; the channel and format checks are tested |

Licence scope (lead's ruling): the GPL code we vendor or port stays in its own tool directory with its licence file and
a credit (`tools/crashlog/vendor/LICENSE`, `tools/places/kit/LICENSE`, `mods/sourcing-register.json`) and is build-VM
tooling only. Nothing GPL goes into the plugin we ship or our SKSE plugin; from DevBench we take the shape only,
written fresh.

Measured negative: ffmpeg's `wmav2` encoder output wrapped as RIFF XWMA does not decode ("Invalid last frame bit
offset" on every packet; ffmpeg's xWMA reader assumes the bit reservoir and variable block lengths that
xWMAEncode.exe writes and ffmpeg's encoder does not). No Linux XWM encoder exists; music and ambience ship as WAV,
which the game plays. The cost is size: 16-bit 44.1 kHz stereo WAV is 10.6 MB a minute against 0.36 MB for the game's
own 48 kbps XWM (about 29 times); an hour of music is about 635 MB as WAV against 22 MB. Our soundtrack already ships
as WAV (`tools/newworld/music/soundtrack.py build`), so the city and town music and the soundscape beds add to that
at the same rate. Verdict for the sound lane's design doc (`docs/design/music.md`): ship WAV; positional sounds
(creature and alarm calls on emitters) mono, beds and music stereo; check every file with `python3 -m tools.audio info`
(`--positional` for emitters); encoding to XWM needs Microsoft's xWMAEncode.exe on the play machine, a later
size saving and not a blocker. Credits: `mods/sourcing-register.json` (three rows).

## Per toolkit

**WingedGuardian/skyrim-ai-assistant-toolkit** (MIT; 880 files). Also the Nexus "Skyrim--Claude Code Modding
Toolkit": its README (`README.md:128-187`) and the owner's quoted Nexus text are the same project (VR-built, "every
footgun protected"). Read: 20 skills under `.agents/skills/` (`skyrim-audio`, `skyrim-mcm`, `skyrim-nif`, `devbench`,
`triage-and-conflicts`, `inspect-esp`, `xelib`...), `KNOWLEDGEBASE.md` (3127 lines), `tools/crash-triage.py`,
`tools/missing-textures.py`, `tools/automod-cli.sh`. Quality: the knowledge base is first-rate, measured and dated;
the skills are thin wrappers over SpookyPirate's AutoMod CLI (`skyrim-audio/SKILL.md` is 28 lines naming four
commands; `skyrim-mcm` 25). Tools assume Windows, MO2/Vortex and VR (DevBench headless VR, ReSaver). Overlap: its
Spriggit guidance (`KNOWLEDGEBASE.md:697-783`: round trip compare YAML not bytes; unknown fields dropped silently)
is as built in our readback (`quest-build` round-trips and reads back to zero). Its `.pex` lesson (`:1946-1968`:
a recompiled script loads only at game start, instances are baked into saves) is as built in `docs/design/blocks.md`
("a changed quest needs a new game"). Its missing-textures check is as built (`tools/newworld/assets_audit.py`). Its
`crash-triage.py` matches only `crash-*` and a small known table; Ciltress's port is wider, so we took that.
Adopted: sound facts. Rejected: the AutoMod wrappers (Windows .NET tool, no Linux XWM), MCM (we ship no MCM), VR,
save editing.

**Ciltress/skyrim-modding-tools-core and -mcp** (GPL-3.0-only; TypeScript plus a C# Mutagen helper). Read:
`docs/adr/0011` (crash rules ported from Phostwood), `0014` (navmesh made with Recast from the meshes' collision,
proved in game on the Sleeping Giant Inn and Riverwood), `src/backend/skyrim/crash/*`, `skills/Domain/skills/
skyrim-modding-world/SKILL.md` (newCell "like" a vanilla room, door pairs, Blender export/import of a cell),
`blender/skyrim_cell.py`. Quality: the best of the set, every rule with its own test and real logs as fixtures. -mcp
is the server wrapper over -core. Adopted: the crash module. As built: interior navmesh from collision
(`tools/places/build.py:1942 finish_navmesh`, `tools/navmesh`), copying a room's cell from a source (`place-rooms`).
Rejected: the Blender cell round trip (our studio is the 3D bench), MO2 and LOOT tooling.

**tel-0s/SehtMCP** (GPL-3.0; C#, Mutagen 0.54.4, DotRecast). Read: `docs/NAVMESH.md`, `docs/VALIDATION.md`,
`src/SehtMcp/Navmesh*.cs`, `NifDocument.cs`. Interior and isolated-exterior navmesh baked from placed render
geometry with seeds at door arrivals; door links write NAVM door triangles and NAVI. Structural tests only, "no
in-game pathfinding test" (`NAVMESH.md` last section). As built here, and ours is proved in game. Rejected.

**dickeyf/SkyrimDungeonPlanner** (GPL-3.0; Svelte/TS, Python prototypes). Read: `docs/design/arch/04-catalogue.md`,
`05-grid-and-editing.md`, `tools/kit_geometry.py`, `tools/r5_module_pivots.py`. A browser editor laying Imperial and
Nordic kit tiles, the catalogue computed from the user's meshes: welded vertices, open edges, openings on the bound
planes, grid phase, cells, pivot, face profiles grouped into connection types, a 16-unit fine step for the game's
shifted pieces. Quality: careful, every threshold measured on the kit. Adopted: the footprint method (`tools/places/kit/`).
Left: face-profile grouping into connection types (worth adding when a kit of ours mixes door sizes).

**alandtse/devbench** (GPL-3.0; C++ SKSE plugin, REST plus MCP on 127.0.0.1:8920). Read: `README.md`,
`default_recordings/*.json`, `tests/ScenarioPolicy_test.cpp`, `InspectLogic_test.cpp`; and WingedGuardian's
`devbench/SKILL.md` and `KNOWLEDGEBASE.md:1715-1860` (liveness is not ping; `game save` can deadlock; paused-menu
semantics). Tools: console with output, `inspect quests|refs|vm|player`, Papyrus call with return value, scenarios
with `waitFor`/`waitUntil`, record and replay. **Vhodnoylogin/skyrim-world-observer** (MIT) and
**ApocryphaRealm/InputBench** (MIT) are small plugins registering extra tools into DevBench. Not installed in this
lane (no in-game work); its shape is the verdict below.

**SenjuWoo/SkyrimForge** (MIT; Python, 723 files). `skyrim_forge/pex.py` (PEX reader, one diagnostics format for
the official compiler and Caprica), `papyrus.py` (lexical source checks, compile through the configured compiler).
Windows-first (PowerShell installers). The tool is not adopted; its knowledge is: its dialogue-authoring skill,
quest-objective notes and Papyrus references gave 278 items, judged one by one in [AUDIT](AUDIT.md) (the text rule,
the compile check and the spell-gated check came from it and its siblings).

**Not adopted as tools** (each one's knowledge is read item by item in [AUDIT](AUDIT.md); "no substance" was
wrong for zsliwoski, whose quest and dialogue skills hold 200 items with the minor repos, and for 14manj01, whose
notes hold the 64-cell world limit, [WORLD-ORIGIN](WORLD-ORIGIN.md)): PyramAccess/SkyrimCK-MCP (no licence; a C# ESP reader and two scripts),
zsliwoski/skyrim-mcp-tools (MPL-2.0; Python record dumps and GUIs), Gerkinfeltser/SkyrimPatcherMCP (GPL-3.0;
Mutagen patch recipes), FacundoSu1986/skyrim-creation-kit-agent (MIT; research proofs of a CK IPC), Pra-Moon
skills (MIT; one Chinese-language design skill with a regex `papyrus_lint.py`), WhisperDealer/oculory (MIT; skills
wrapping Spriggit, BSA extract, Papyrus compile: as built), servaltullius starter (MIT; a CommonLibSSE `main.cpp`
template: our `skse/` is past it), 14manj01/creationkit-mcp (a worldspace generator with measured in-game findings), Syvit/
Dungeonform (MIT; a scaffold, "not a working plugin yet"), joedmartin/Skyrim-DDW (a mod's own sources), houseCARL
(GPL-3.0: the play machine's checker; its own skills, read in AUDIT, hold the measured dialogue-order and face-file
rules). The skills the owner named (`skyrim-skse`, `skyrim-papyrus`, `skyrim-mcm`, `skyrim-nif`, the audio skill) are
SpookyPirate's spookys-automod-toolkit (no licence: knowledge only), which WingedGuardian's wrap; both are read in
AUDIT, with BB-84C's bgs-modding-superpowers.

## Interiors and dungeons from kits: the method

Measure the kit (`tools.places.kit`), keep the room on one grid, give each piece a quarter-turn heading and the
position `corner + Rz(-heading)·pivot` (our studio's rotation convention, `docs/design/place-studio.md:88`), join
opening to opening, close every side with the kit's own piece, then make it a room by the machinery as built
(door pairs and arrivals, a source room's lighting and sound, the build's room navmesh with one island reaching
every arrival, `probe --all`, `playwalk --rooms`). Bethesda's kit rules (GDC 2013) are in
`docs/research/new-art/buildings.md` section C. Recipe: `.claude/skills/place-kit-rooms/SKILL.md`. Proved on the marsh's own kit: King of the Murkmire places the Ayleid kit on one lattice (in Feren Tarn
(`FerenTarnInt01`) 158 of 165 large-hall pieces sit at the same residue modulo 128, every heading a quarter turn); the
measured large halls are a 512 module with a 64 phase. `test_loreisian_entrance_grown_by_the_ayleid_kit` takes
Loreisian's own entrance and first small hall where KotM placed them (they meet), grows them east by
`AYLDIntLrgHallTransNarrow01WS`, `AYLDIntLrgHall01` and `AYLDIntLrgHallDeadEnd01`, and `kit.unjoined` finds nothing
open (without the dead end, the hall's end at x=1568).

The scratch run (a throwaway place `scratch-kit`, deleted after): a door into a copy of `LoreisianInt01` cut to its
entrance and first small hall (`room.cut` box [-900, 2700, 600, 3300]), grown by the three kit pieces as `draft.add`
rows in the room; `draft add` wrote the room (8 refs). `look scratch-kit in ScratchKitRuin overview` drew 19 pieces,
none failed: from above the entrance, small hall, transition, large hall and dead end run on one line with no gap,
and from the door at eye height the hall runs straight to the arch. `probe --all` found no hole in what was laid; its
one "opening onto the void" is the cut box's own east edge at x=600 seen from inside (the copied hall continues
there into our transition), and its two other faults are the source's own stair entrance and door, as KotM built
them. One place build (job_guard, 385 s planning) planned the room's navmesh: "the source has no navmesh over the
kept room; generated (54 triangles)", one mesh of 64 vertices spanning x -771 to 1757 (the entrance to the dead
end), floor height 86 to 165, linked to its one door. The build's later assembly step stopped on a plugin the lane's
worktree does not hold (`1AncArgArm.esp`), after the plan; the plan is the proof. Room bounds and portals: none of the toolkits covers them; our rooms are small cells that do without, and a large dungeon is the
case to measure from Skyrim.esm first (decision 0034).

## The block test: redundant or not (for row A2)

Not redundant. Papyrus validation (SkyrimForge, the CK compiler) and our compile, read-back and `questcheck` prove a
block is built as designed; only a run in the engine proves it behaves, and the engine-side failures are the ones the
knowledge bases record (a forced alias that will not fill, a reused vanilla effect with its own gating conditions,
`KNOWLEDGEBASE.md:2000-2019`, a script instance baked into a save). Combine them so a block proven once stays
proven when an agent builds with it:

1. Each block-test stage carries machine-readable expected state: the stage done, the objective shown, each alias
   filled with the right reference, item counts, an actor's package.
2. The one owner walk runs on a new game (scripts load only at start) with a DevBench-style bridge reading that state
   at each step (`inspect quests`, `waitUntil` the stage rather than a guessed wait), so the proof is a recorded
   state list, not memory. The owner plays; no agent drives the game (CLAUDE.md).
3. A quest built later uses only proven blocks, checked statically: `questcheck` refuses a block not in the proven set
   and compares each built block's engine shape with the proven one (same builder output, same scripts and
   properties); its owner walk check reuses the block's state assertions as its own checklist.
4. A changed block (its builder output or generic script) leaves the proven set until the block test is walked again.

## A room made new from a kit (as built)

A room made new is an empty copy of a source cell of the kit: its header (lighting template, sound, flags) and none
of its refs; every piece, its way in among them, is ours. Recipe: `.claude/skills/place-kit-rooms/SKILL.md`, and
`place-rooms` (when to make one rather than carry one).

- `room.cut` `{"empty": true}`: `build.in_cut` keeps nothing, `draft/interiors.kept` keeps nothing, and through them
  `draft_bundle.copy_space` and the build's `rooms` check expect no source refs.
- The way in: `room.door` names the key (or id) of an added door row standing in the room (`space`, `pos`, `rot_z`,
  `base`, `arrival`); `draft/adds.py room()` pairs it with the outer door both ways, persistent, landing facing
  away from the door; the build's `doors` check reads it as any pair.
- The navmesh: the build meshes the room from our pieces' collision (no source mesh), one island.
- The look tools: the room's floor is its laid pieces' highest walked surface (`look/room.pieces_floor`), never the
  source cell's navmesh; a kit hall counts as the room's shell (`look/capture.shell`: never a blocker in a capture,
  and measured by its real walls and floor in `interiors check`'s bleed test); the walk's eye is never stepped out
  through a one-sided wall, and in a room the walk stops on the room's floor.
- Sealed: `python -m tools.places.kit leaks <place> <room>` casts rays from every floor point a player stands at
  (clear of the walls) and lists any that meet no geometry; `unjoined` proves openings meet, this proves the eye sees
  no void.
- Tests: `tools/tests/test_places_room_new.py` (an empty copy keeps the header and no refs; a room whose only door
  is added is paired both ways and needs one; the rooms and doors checks pass on it; the floor from the pieces; a kit
  hall is shell; a thing bleeds only into a hall's real walls), `test_kit.py` (a closed box is sealed, a box with a
  wall gone leaks), `test_look_next_id.py` (a hand id in a room never takes one of another space).

The proof (a scratch place `scratch-kit`, deleted after): "Sunken Ayleid Ruin", a copy of `LoreisianInt01` made
empty, entered from a door outside by an added Ayleid door (`AYLDLDoor02`) at the top of King of the Murkmire's own
stair entrance. Four rooms, laid by hand from the Ayleid kit and its mossy and wet-stone variants: the entrance stair
and passage; a four-way crossing with a south alcove; a burial room 320 units down a large-hall stair (a hall and a
dead end: the catacomb-wall piece was dropped when the leak check found it open at its side); a shrine of Auriel 320
units up a stair past a gate frame. `kit.unjoined` empty and `kit leaks` "sealed" (13 pieces); welkynd clusters with
their paired lights in each room, a sarcophagus and grave jars, the sun pedestal and candle plates, fallen stone and
tiles along the passages; `interiors check` found no floater, bleeder or lone thing. The build planned the room's
navmesh: "the source has no navmesh over the kept room; generated (297 triangles)".

## Our bridge today, for a waitUntil recorder (row A2)

Our shipped SKSE plugin today is `skse/ArgoniaDodgeBuffer` only (`src/main.cpp`, `core/buffer.h`, `core/backstab.h`):
it reads no quest state. The in-game bridge of the first week (`skse/ArgoniaBridge`, removed at the pivot, last at
commit `d269dbf52^`) had: `player` (position, cell, health), `console <line>` with its output, `save`/`load`,
`camera`, and an event ring (`src/ep_events.cpp`: quest stage events, hits, animation events, menus, each with a
sequence number and game time) with `events <since>` and `wait_event <kind> <match> <timeout>`. So it could already
wait on a stage being set. Missing for a recorder of the block test's expected state: an objective's displayed and
completed state, an alias's filled reference, a reference's item count and an actor's current package (all
CommonLibSSE reads on the main thread), a `wait_until <condition> <timeout>` over those reads rather than over events,
and a writer that appends each step's state to a log the walk check keeps. Written fresh (DevBench's shape, not its
code).

## Before the final rebuild and deploy

Nothing here changes the world, the places plugin or the game files: no stage is made stale.
