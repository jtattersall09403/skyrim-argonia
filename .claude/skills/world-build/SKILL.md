---
name: world-build
description: The map of the world skills, and how the built world is changed - what has been built stays built, and a change is an edit of the cells or the road it names, made by one command that lays only those, puts everything else back byte for byte, checks it and writes the game's files. Holds the rules that keep an edit from breaking what stands on the ground, what follows on the other machines, and how lanes work beside an edit. Open it first for any change to the new world's ground, roads, plants, creatures, air, map or world file.
---

# Change the built world

What has been built stays built, and a change is an edit of the very thing asked about and nothing beside it. The world stands under `out/newworld/`, layer by layer, and one world file, `ArgoniaNewWorld.esm`,
is written from it. No changed input, rule, table or record makes any of it again. One command does everything:

    tools/newworld/edit.sh state                                    what is built, and which of the game's files are to be written
    tools/newworld/edit.sh <kind> --why "<what for, and who asked>" --cells x,y ... | --place <id> | --road <id>
    tools/newworld/edit.sh undo | finish                            the open edit taken back whole, or written out once mended
    tools/newworld/edit.sh write                                    the game's files from what is built
    tools/newworld/edit.sh check                                    is every layer as it was built

## What is built, and how each part is changed

The **base** (the province's relief, water, landcover and paint, its first plants and creatures) is held to the identity in
`newworld/sources/ground_base.json`. Over it lie the **built layers**, each held cell by cell to its record
(`tools/newworld/built.py`; the records' digests are committed in `newworld/sources/built_world.json`, every edit in
`newworld/sources/world_edits.jsonl`, every layer in the bucket). What a place needs of the ground (a pad, a bank, a sap hollow, a
path's paint) is the place's own, never the world's.

| To change | Kind of edit | Its source and recipe |
|---|---|---|
| A place's own ground, paint and paths | none here: an edit of the place | `place-site`, `place-change`; a kit's, `place-kit-ground` |
| Ground outside any place; the hills; a thing laid by hand in the wilds | `ground`, `hills`, `cache` | [world-ground](../world-ground/SKILL.md) |
| A road: its line, bed, pieces, paint, verge | `road` | [world-roads](../world-roads/SKILL.md) |
| Trees, plants, rocks, road dressing; one placed thing | `plants`, `thing` | [world-plants](../world-plants/SKILL.md) |
| Creatures, hostile people, critters | `creatures` | [world-creatures](../world-creatures/SKILL.md) |
| A signpost; a region's small signature things; the mist; the walking mesh alone; the paint of hills and roads | `signpost`, `dressing`, `mist`, `mesh`, `paint` | [changes.md](changes.md) |
| A map marker; an isle, a border, a pan box; weather, water's look, music, items, the travel menu | none: a record, written out by `write` | [world-markers](../world-markers/SKILL.md), [world-spaces](../world-spaces/SKILL.md), [changes.md](changes.md) |
| The far view and the map's picture | none for what was built since: the update brings it (section 5). By hand only for a change of the plan or a look | [world-lod](../world-lod/SKILL.md) |
| The base itself, or the origin | only on the owner's own words | [world-base](../world-base/SKILL.md) |

A mod added to the stack or taken out of it is [mod-stack](../mod-stack/SKILL.md)'s.

## The order of work

| Step | What | Where |
|---|---|---|
| 1 | Measure before you set a rule; hold the change against what stands on the ground | sections 1 and 2 |
| 2 | Change the source the thing is made from, by the skill that owns its kind | the table above, [changes.md](changes.md) |
| 3 | Try the edit, read what it would change, then make it | section 3 |
| 4 | Mend what is red at its cause | section 4, [checks.md](checks.md) |
| 5 | Bring the play machine its files | section 5 |
| 6 | What the owner looks at himself | [owner-checklist](../owner-checklist/SKILL.md) |

Lanes: section 6. A new layer, or a tool that lays one: section 7. Costs: section 8.

## 1. Measure first

A threshold, a profile or a limit comes from a measurement of Skyrim's own data (decision 0034), taken before the
rule is written and kept with its number in `docs/research/` or `docs/design/`. Every distance and height in it, and in any finding
or report, is in game units with its metres beside it ([place-system](../place-system/SKILL.md), The working method).

- The reference ground is `out/newworld/terrain_ref/tamriel_h.npy`; `python3 -m tools.newworld.terrain_quality`
  and `python3 -m tools.newworld.terrain_character` measure Skyrim beside ours.
- Banks and the water's edge: the walking mesh takes ground up to 45 degrees. An edit that shapes a bank keeps it within
  that limit, against Skyrim's shores ([relief research](../../../docs/research/world/nw-02-walk5-relief.md): held ground and banks).
- Ground and roads: [ground research](../../../docs/research/world/nw-02-walk5-ground.md). Water's look and seams:
  [water research](../../../docs/research/world/nw-02-walk5-water.md). Air and mist: [the atmosphere design](../../../docs/design/atmosphere.md).
  Far view and teleports: [far-view research](../../../docs/research/world/nw-02-walk5-L.md).

## 2. What an edit may not break

- **The ground under a place never moves.** Every built place's own cells and the four round them stand as they are. The `ground`,
  `hills` and `road` edits compare them before anything is seated and stop at a place printed `NOT ORDERED`: section 4.
- **The owner's water stands.** No edit moves the waterline or a water kind; the water itself is the base's (`world-base`).
- **One frame.** Every raster and position is the picture's own pixels and world units: a tool finds a sample through the
  game files' origin (`build.json`, the landcover legend, `units.Grid`), never by an index it kept. A new reader of the grid gets a
  row and a test in the [frame audit](../../../docs/research/world/nw-02-walk5-water-frame.md).
- **Ids stay.** Form ids are registered, never renumbered: `newworld/sources/world_formids.json` holds the id of every land
  texture, water type, blend, region and copied base by its name; a new one takes the next id of its kind's block and no entry is
  edited or removed. A placed thing's id follows its lasting identity, or is the one it was first given (`ref-ids.json`
  beside the world file: mist, road pieces, verges, the isles' far copies), so an edit beside it leaves it. The writing commits new ids
  the moment they are given; where it prints `NOT COMMITTED`, run `tooling/lane_commit.sh -- newworld/sources/world_formids.json` at once.
- **Every allocator keeps to its range.** `tools/newworld/idspace.py` is the one table of the world file's form ids. A new kind of
  record takes a new row there; a range is never moved. `python3 -m tools.newworld.idspace` prints it and judges what is built.

## 3. Make the edit

1. **Change the source** in a lane: a row, a table or a rule, never a file under `out/`. Land it. Until an edit asks for it nothing in the
   world has changed, so a rule may land well before anyone wants it applied.
2. **Name what it is about.** A single thing: its row says it, and `thing` needs no cells. A road: `--road <id>`. Anything else: the cells the change
   lies in, as narrow as it is. `--place` gives the cells a place stands on; a block of cells is `x0,y0:x1,y1`.
3. **Try it**, in the main tree level with `origin/main`:

       tooling/job_guard.sh run nw-edit -- tools/newworld/edit.sh ground --why "..." --cells 33,27 --trial
       tooling/job_guard.sh wait nw-edit

   It prints, layer by layer, how many cells came out different and how many things were taken out, put in or changed, then puts everything
   back. Read the counts: one tree moved is one thing changed, and anything more is looked into before the edit is made.
4. **Make it**: the same command without `--trial`. It copies the layers it touches; lays the kind's layers in order over
   the area, each followed by its checks (what follows from a kind is the table in [changes.md](changes.md); `--also` adds a layer,
   `--not` leaves one alone); puts every cell outside the area back byte for byte; records the layers with your reason;
   writes the game's files and their read-back; and commits the tracked files.

What a printed line means:

- `everything outside it as built (put back)`: today's rules or tables would make other cells differently. They stay as
  built: the rule at work, not a fault to chase.
- `came out different ... Name those cells too`: the walking mesh joins cell to cell, so what changed beside your area must be in the edit. Add
  those cells if the change there is yours; if it is not, find what moved there first.
- `nothing changed`: the source holds nothing new for the area. Check that your row is on main and names these cells.

An edit stopped by anyone or anything is taken back whole, by itself or by `edit.sh undo`. No layer's tool is run by hand in the main tree.

**The pattern of every edit.** The thing asked about changes, with what belongs to it and what depends on it. What it leaves is made good (the strip a road
left gets its plants, a pulled tree's ground its walking mesh). What is in its new spot is cleared or fitted. Its neighbours, in the same cell too, stay to
the byte. An edit whose counts show more is wrong, and its tool is mended before it is made.

**Wide edits.** A rule the owner wants everywhere (a kind of tree seated deeper across the province) is an edit whose area is every cell that holds
the thing. It is made because he asked for it, never because the rule changed.

## 4. When it stops

- **A layer's command or check is red**: everything is back as it was. Read its lines (`out/newworld/rebuild/logs/<layer>.log` is
  the whole output) and what the check proves ([checks.md](checks.md)); mend the source or the tool; make the edit again. The world is
  never bent to pass a check, nor a check loosened to pass a world.
- **The game's files are red after the layers are laid**: the edit stays open and nothing new starts. Mend the cause and run
  `edit.sh finish`, or `edit.sh undo`.
- **`not as built`**: something wrote over a layer with no edit. Nothing is written or edited until it is put back: `edit.sh undo`
  for an open edit, else `edit.sh fetch <layer>` brings it from the bucket as recorded. Then find what wrote it. A record or its pin is
  never written by hand.
- **`NOT ORDERED`**: the edit would move the ground at a built place. Read how many heights, how far, and how many lie under its things. Then
  narrow the edit: cut a ground row back to cells clear of the place; hold the place's ground against a road's bed (`world-roads`, The
  Imperial roads, step 5); leave the hill beside it as it stands. The place's things are never moved to follow the ground. Where the change
  cannot be made without moving it, write down what was tried and give that to the lead, who takes it to the owner; while he is away the
  lead decides (`tooling/lead-guidance.md`, While the owner is away). The lead alone writes the row in
  `newworld/sources/ground_ordered.jsonl`: `place`, `before` (the digest `compare` prints), `vertices` and `up_to_m`, `under_things`
  where its things stand on that ground, and `why` in the owner's words. Nobody orders their own change.
- **A terrain need** is met by the place's own ground (`place-site`). A row is added to `newworld/sources/terrain_needs_accepted.json` only
  where the map gives the place no such ground, with that reason, the judge's own words (`reason`) and the value measured (`bound`).

A review's findings are ranked by what the player would notice. One that breaks the game or is plainly seen is mended; one he would not
notice only where the mend is cheap; any other is one line in the current phase's file.

## 5. After an edit

1. **Its own files** are committed by the edit. That commit starts the shared test.
2. **The play machine's copy.** `tooling/update_play_machine.sh` is the one command that puts the world file there, exactly as the checks
   read it ([play-machine-update](../play-machine-update/SKILL.md)). The world file is changed by this skill's command alone.
3. **The far view and the map** need nothing of you: each full update puts what was built since on both by itself
   (`infra/gpu-box/lod.sh catch-up`).
4. **The pages**: a landing that changed what the Atlas shows records it as owed (`owner-pages`).
5. **Before the owner walks**: `python3 -m tools.newworld.verify` (every group) and `python3 -m tools.newworld.assets_audit` over the world
   file and the places plugin together pass in full.

`tools/newworld/edit.sh settled` exits 0 when the world file cannot change under a long job that reads it: the main tree level with
`origin/main`, every file written, no edit open or running.

## 6. Lanes

- The main tree is the one writer of `out/`. A lane changes code and sources on its own branch; the edit is made in the main tree after
  it lands, by the agent that owns the change.
- **Try it in the lane first.** A changed layer tool is run on the small test world, `tools/newworld/edit.sh small`: one 16 by 16 cell block made
  whole by the same tools and checks under `out/newworld-small/`, about two minutes. It is a test and no part of the world. It
  goes on past a red check, so one run shows every fault. It does not prove the province's connectivity, its counts, memory at its size, or
  the sea, the coast and the margin; nor the layers its `STAGES` leaves out, which their own checks prove. The writing refuses a step whose
  code no green small run holds.
- **An edit on a copy.** A worktree whose `out/newworld` is a real copy (`rsync -a`, no link in it) makes edits there with
  `ARGONIA_OUT_COPY=1`. Everything a tool can write is a copy, never a link: reports and manifests are writes too.
- A lane reads the main tree's outputs through its links (`tools/places/outlink.py`) and writes none of them. What it must
  write goes to a folder of its own (`--out`, `--plugin`).
- A record copied out of a master is read through the writer's `ForeignCopy` (`fc.Plugin`, `fc.InFile`), never by a new
  `CreateFromBinaryOverlay` with no read parameters; an override's template is the last of the world file's masters that holds the form id.
- A test reads nothing of the machine: not `out/`, not a switch such as the blackout file, not the admission's variables. It builds its
  inputs under its tmp path (`tools/tests/conftest.py` points the rest away); one that compiles C# builds into `build/tests/`.
- Scratch is `~/.argonia/scratch/<lane>/`, deleted by name when the lane ends. The lane lands itself: `make land GATE_BASE=origin/main`, then
  `tooling/land.sh <worktree>`.

## 7. A new layer, or a layer's tool

1. A layer is one row of `STAGES` in `tools/newworld/worldfile.py` marked `built=True` (its commands, its checks, what it reads and
   writes, which give the order) and one row of `LAYERS` in `tools/newworld/built.py` (where its cells lie and in what form). Add it to
   the kinds of edit that must carry it (`KINDS` in `tools/newworld/edit.py`). `built accept --first` records it once, when it is first made.
2. Its tool asks `tools/newworld/edited.py` which cells or roads the edit names and works on those alone; whatever it writes elsewhere is
   put back, so it never needs to know what stands there. A new thing takes a form id nothing outside the area holds.
3. Results it keeps between runs are only a saving of time. Nothing decides from them that a cell is made again. A cache whose key holds code
   reads that part through `edited.kept_code`, so changed code misses no cell the edit does not name.
4. A step that writes a file out names all it reads in `reads`: `python -m pytest tools/tests/test_newworld_worldfile.py -k "reads_the_code
   and <step>"` lists what is missing. More in [keys.md](keys.md).

## 8. Costs

Measured on the build machine: the check of every layer 4 to 15 seconds; signposts, caches, mist and dressing under a minute; creatures two and
a half minutes; the world file's writing about six minutes and its read-back four. The world file is written
whole each time: every group of records begins with its size, so a changed cell moves the offsets of all after it. Gather a session's edits of
one kind into one edit. Stop the machine when the work is done (`tooling/agent_stop.sh`).
