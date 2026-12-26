---
name: world-build
description: The map of the world skills, and the rebuild itself - change the new world and rebuild it with one command that runs only the stages a change made stale, each check straight after its stage. The province's ground (relief, water, land, landcover, paint), the world's plants and the world's creatures are a fixed base that is never regenerated; every change of any of them is a local patch over it, each kind with its own skill. Holds the rules that keep a change from breaking what stands on the ground, what goes stale on the other machines, and how lanes work beside a build. Open it first for any change to the new world's generated content or world file, for any change of ground, and whenever the world is rebuilt.
---

# Change and rebuild the new world

The new world is built by stages under `out/newworld/` into one world file, `ArgoniaNewWorld.esm`. One command
knows the stages, their order and what each reads: `tools/newworld/rebuild.sh`. A stage runs only when something it
reads has changed. Nothing that is current is built again, here or on the other machines.

## The fixed base, and the patches over it

The province's ground, the world's plants and its creatures are a **fixed base**: the stages that make them (`scope`,
`regions`, `terrain`, `water`, `land`, `landcover`, `cells`, `paint`, `place` for the trees, plants, rocks and road
dressing, and `ecology` for the creatures, critters and harvestables) are never run. Their outputs are held to the identity
recorded in `newworld/sources/ground_base.json`, and the rebuild refuses to run while any of them differs. Every change after
the base is a **local patch** laid over it in a bounded area. A patch is run again alone, and its staleness never reaches the
base. What a place needs of the ground (its footprint, a pad, a bank, a sap hollow, a path's paint) is the place's own patch, and a change
to a place's record (its position, footprint, whether it stands on water, its terrain needs) never reshapes the base.

| What changes | Stage | Skill |
|---|---|---|
| A place's own ground, paint and paths | its place build, in the place layer over the cells it covers | `place-site`, `place-change`; a kit's, `place-kit-ground` |
| Ground outside any place; the relief layer; a thing laid by hand in the wilds | `ground-patch`, `relief-layer`, `relief-paint`, `caches` | [world-ground](../world-ground/SKILL.md) |
| A road's paint, pieces, bed, crossings and verge | `road-paint`, `road-pieces`, `road-kit`, `road-levels`, `road-verge` | [world-roads](../world-roads/SKILL.md) |
| Trees, plants, rocks, road dressing, water plants | `flora-patch`, `edits` | [world-plants](../world-plants/SKILL.md) |
| Creatures, hostile people, critters, the names they show | `ecology-patch` | [world-creatures](../world-creatures/SKILL.md) |
| Signposts at junctions | `signposts` | the Signposts row of [changes.md](changes.md) |
| A map marker | `markers` | [world-markers](../world-markers/SKILL.md) |
| An isle, a border, a pan box | `esm`, `border` | [world-spaces](../world-spaces/SKILL.md) |
| The far view of all of it | on the play machine | [world-lod](../world-lod/SKILL.md) |
| The base itself, or the origin: only on the owner's word | every base stage | [world-base](../world-base/SKILL.md) |

A mod added to the stack, or taken out of it, is [mod-stack](../mod-stack/SKILL.md)'s. Anything else (weathers, music, a tool) is a row of
[changes.md](changes.md).

## The order of work

| Step | What | Where |
|---|---|---|
| 1 | Measure before you set a rule; check the change against what stands on the ground | sections 1 and 2 |
| 2 | Make the change at its source, by the skill above that owns its kind | section 3, and [changes.md](changes.md) |
| 3 | Read the plan: the base fixed, which stages are stale and why, which patches are owed | section 4 |
| 4 | Run the stale stages on the small world, and mend what it finds | section 5 |
| 5 | The full run, which nobody starts before the redesign | section 5, The full run |
| 6 | Mend a red check at its cause and run again | section 6, and [checks.md](checks.md) |
| 7 | Commit what the run rewrote; bring the play machine's copy, the built places and the LOD level, in that order | section 7 |
| 8 | What the owner looks at himself | [owner-checklist](../owner-checklist/SKILL.md) |

The order of the stages is the command's, never yours: no stage is run by hand, and no check is saved for the end.
Lanes working beside a build: section 8. Ground moved under a place, and weighing a review's findings: section 6. Costs: section 9. A stage that reads or
redoes too much, or a change that leaves a stage's output as it was: [keys.md](keys.md).

## 1. Measure first

A threshold, a profile or a limit comes from a measurement of Skyrim's own data (decision 0034), taken before the
rule is written and kept with its number in `docs/research/` or `docs/design/`. A rule with no measurement behind
it is not ready to build. Every distance and height in it, and in any finding or report, is in game units with
its metres beside it ([place-system](../place-system/SKILL.md), The working method).

- The reference ground is `out/newworld/terrain_ref/tamriel_h.npy`; `python3 -m tools.newworld.terrain_quality`
  and `python3 -m tools.newworld.terrain_character` measure Skyrim beside ours.
- Banks and the water's edge: the navmesh walks ground up to 45 degrees. A patch that shapes a bank keeps it within
  that limit, against Skyrim's shores ([relief research](../../../docs/research/world/nw-02-walk5-relief.md): held
  ground and banks).
- Ground and roads: [ground research](../../../docs/research/world/nw-02-walk5-ground.md). Water's look and seams:
  [water research](../../../docs/research/world/nw-02-walk5-water.md). Air and mist:
  [the atmosphere design](../../../docs/design/atmosphere.md). Far view and teleports:
  [far-view research](../../../docs/research/world/nw-02-walk5-L.md).

## 2. What a change may not break

- **A change of ground is local.** A patch changes the cells it reaches and nothing else: the `ground-patch`
  stage writes a patched row beside the base's (`out/newworld/plugin/patch/land/`), byte for byte the base's
  outside the patched cells, and its check proves it. The world file's writer reads a patched row in place of the
  base's, and the file's own check holds a patched cell to its patch and every other cell to the base.
- **The ground under a place never moves**: section 6, Ground moved under a place.
- **The owner's water stands.** The waterline, the water kinds and the owner's water edits are the base's. A
  patch never moves the waterline; a change to the water itself is a new base (`world-base`).
- **One frame.** Every raster and position is the picture's own pixels and world units, whatever the grid's
  size: a tool finds a sample through the game files' origin (`build.json`, the landcover legend, `units.Grid`),
  never by an index it kept. A new consumer of the grid gets a row and a test in the
  [frame audit](../../../docs/research/world/nw-02-walk5-water-frame.md).
- **The same inputs build the same bytes.** Noise, rounding and seeds are anchored to the picture's grid, so a
  wider scope moves no ground, and a stage run twice on the same inputs writes the same output: the placement
  places the same references, a patch applied again writes the same rows. The world file comes out the same bytes
  however often its map data is applied.
- **Ids stay.** Form ids are registered, never renumbered: `newworld/sources/world_formids.json` holds the id of
  every land texture, water type, blend, region and copied base by its name, a new one takes the next id of its
  kind's block, and an entry is never edited or removed. Cells and atmosphere records are placed by formula, and
  a placed reference's id follows from its lasting identity (the cell the rules put it in, its base and place
  there), so an edit or a re-place of its neighbours leaves it. The rebuild commits the ids the esm stage gives
  the moment its commands end (`record_adds`); a run that prints `NOT COMMITTED` is followed at once by
  `tooling/lane_commit.sh -- newworld/sources/world_formids.json`, before anything levels the main tree.
- **Every allocator keeps to its range.** `tools/newworld/idspace.py` is the one table of the world file's form
  ids: each allocator's range, sized for the province, none overlapping. A new kind of record takes a new row
  there and gives ids inside it alone; a range is never moved once a build has shipped its ids.
  `python3 -m tools.newworld.idspace` prints the table and judges what is built.

## 3. Make the change at its source

Change the source file, the rule's code or the database's source, never an output. [changes.md](changes.md) names,
for each kind of change, the source to edit, the stages it makes stale, the stages it leaves alone, and what
follows on the other machines. The plan (next section) is the authority: the table tells you what to expect, the
plan tells you what is so, and it knows only what each stage's `reads` in `tools/newworld/rebuild.py` lists
([keys.md](keys.md), What a stage reads).

- A road the database gains after the base is not in the base's landcover or paint: the plan lists it as an owed patch. How a road
  is added, with what gives it its ground, is [world-roads](../world-roads/SKILL.md), A road added.

## 4. Plan

    tools/newworld/rebuild.sh plan

Its first line names the base: "the province's ground: fixed base, never regenerated", with the base's stages, the
date it was pinned and its terrain build. Then the order (derived from what each stage reads and writes) and each
stage's state:

- `base`: one of the province's ground stages, its outputs the pinned base. It never runs.
- `broken`: a base stage whose outputs on disk are not the pinned base. The run refuses until they are restored
  (from the bucket or a copy), never rebuilt.
- `current`: what it reads is what its last green run read. It will not run.
- `stale`, with the reason: the inputs that changed, a missing output, or an output that names another build. It
  runs.
- `follows` a stale stage: it runs only if that stage changes something it reads. A stage whose inputs come out
  the same bytes is skipped at its turn.
- `proved`: the rebuild has no record of the stage, and its own tool proves its output was made from today's
  inputs. Its checks alone run, and the run marks it; from then on it goes stale by everything it reads.

Last come the owed patches: ground the database names that the base does not hold (a road added since), each with
where its patch belongs.

A small change costs a small run. The plan prints, under each stale stage, what it redoes (`redoes:` a counter's
cells, or the whole province). Before saying, or accepting, that a stage must run whole, read that line and the plan's reason for
each stale stage, and ask whether the changed input reaches that stage's output. Where it does not, or reaches only some cells, the stage's
reads or its key are cured first ([keys.md](keys.md)). Only then is a whole run said to be needed, with the measured reason (the
world file is written whole: section 9 gives its seconds).

The rebuild keeps one record for each stage (`out/newworld/rebuild/<stage>.json`), written only by a run: that the
stage's commands have started, that they are done, and, when its checks are green, the key of everything the stage
read. A run that was killed or went red part-way through a stage leaves that stage stale, whatever is done to its
inputs afterwards. A stage with no record is current only when its own tool proves it: the record the tool left
beside its output, computed again from today's inputs, is the same (the placed refs, the cells). Matching build ids
are not proof. A stage that cannot prove it runs. Never write a record by hand, nor the base's pin.

## 5. Run

The small world first, before any full run:

    tools/newworld/rebuild.sh small

It cuts one 16 by 16 cell block of the real build (`tools/newworld/small`: three regions, still and flowing water,
forest, rocky upland with cliffs, a road with a junction, a place at the water) and runs the stages from `land` to
`readback` on it under `out/newworld-small/`: the same commands and checks, each tool's paths pointed at the small
world, nothing under `out/newworld/` written (the run ends by proving it). On the block the ground stages run: the
block's base is made from the cut, and its own patches (`out/newworld-small/ground_patches.jsonl`, absent until a
test writes rows) are laid over it as over the province's. From nothing it takes about two minutes; a
stage whose inputs stand is not run again.

- A red check marks its stage and the run goes on, so one run shows every fault. Mend each at its cause and run
  it again until it is green.
- A lane runs it in its own worktree: it reads the main tree's build and writes `out/newworld-small/`.
- `rebuild.sh run` refuses a stale stage whose code is not the code of a green small run, and names it. Every
  green small stage of every tree (a lane's worktree or the main tree) writes its code's digests to
  `~/.argonia/state/small-green.jsonl`, and each tree's small stamps are read too: a lane's green small run of the
  same code proves the stage on main, so main never runs the small world again for it. A stage whose code stands is
  not asked to be proven again; the small run itself runs only the stages its stamps call stale.
- An input a stage or its checks read that is not there, and that no stage of the run makes, refuses the run before
  anything starts, on the small world and in `preflight` alike, naming the file and the stage that writes it.
- The stages that never run on the block (`STAGES` in `tools/newworld/small/__init__.py` lists those that do: not `road-kit`,
  `road-levels`, `road-verge`, `caches`, `signposts`, `ecology-patch` or `markers`) are proved by their own checks, or the lane
  command of the skill that owns them.
- What the block does not prove, so what a full run still risks: memory and time at the province's size; the
  province's connectivity (settlement paths, landings, the walk checks' anchors); the rows that count the province
  (mist densities, regions read apart); and every rule on ground the block does not hold (sea, coast, the margin,
  the cells beyond the picture).

### The full run

**No world run is started, by anyone, for any change, until the redesign of the world's building is done** (`run`, `run --to`,
`run --force` and `run --patch` alike): "after this world run we won't have to do another one again ever because the redesign will
happen first right? That's what I want". A change to the world before then waits, or is made as an edit of what stands. The recipe below
is only what the redesign replaces.

    tools/newworld/rebuild.sh preflight
    tooling/job_guard.sh run nw-rebuild -- tools/newworld/rebuild.sh run
    tooling/job_guard.sh wait nw-rebuild

- A world rebuild runs only when the owner has asked for one; `run --patch` (below) ships one patch without waiting for that. Run it in the main tree, level with `origin/main`.
  One rebuild at a time, never beside a place build or a studio finalise: they read and write the world file and the
  places it rewrites (a dependency, not a memory limit; memory is admitted by measurement, `tools/places/heavy_lock.py`). `preflight` proves all of that, the base
  against its pin, the inputs, the accepted records, the small world's proof of every stale stage's code, the disk
  and the memory, and that every stale stage's tool starts; `run` runs it first and starts nothing if it is red.
- Before a run that reaches a long stage (`navmesh`, `esm`), clear what can be cleared first: `make check`, and
  the navmesh's fast test for a change to the placement or the navmesh ([checks.md](checks.md)).
- The run waits its turn and never refuses for it, and holds nothing while it waits
  ([how a world run waits](../../../docs/machine-moves.md), What the heavy tools need). The places stood on the old world are then
  brought level (section 7, step 4) before anything else reads them.
- The run starts each stale stage as soon as the stages it reads from are done, side by side where the machine's
  memory allows. Every cheap check (the needs, the relief rows, the teleports' landings, the placement check, the
  edits' check, the patches' check) is green before the navmesh starts, and the read-back of the written file is
  the run's own last stage.
- A stopped run is resumed by the same command: stamped stages are current, the stage that was stopped runs
  again, and the long stages keep the rows and cells they had built for it.
- `run --to <stage>` runs only what that stage needs. `run --force <stage>` runs a current stage again; it refuses
  a base stage.
- `run --patch <stage>` runs a patch stage over its output as it stands: the stage, the stages it waits for (the
  tools) and the stages that read what it writes (the read-back, the upload). The stages it reads from are left as
  they are, stale or not. The one exception is a stale stage whose output the shared test checks the world file
  against, made fresh from the places (`map`: `REMADE_ELSEWHERE` in `rebuild.py`): it runs with the patch when it
  feeds a stage the run makes again (the world file), so the file carries today's markers. A stage's output is computed from every file
  and module its `reads` name in `rebuild.py`, and `rebuild.sh plan` names, for each stale stage, the inputs that
  changed (a change to `tools/newworld/teleports.py` makes `map` stale, as the landings and markers are computed
  there). The patch stages are those marked `patch` in
  `rebuild.py`. The small world takes the same flag (`rebuild.sh small run --patch border`) and proves the
  stage's code first, as for any run. A change to a patch stage's own code is shipped this way, without waiting for a
  world rebuild.
- Never run a stage's tool by hand in the main tree to move the game files on: the plan cannot tell what it read.
- The run ends with a summary: stages run, stages skipped, checks passed and failed, what went stale beyond
  this build, and the tracked files it rewrote.

## 6. A red check, and a review's findings

A red command or check stops the run there: nothing new starts, the stages already running finish, and the
check's own lines are printed (`out/newworld/rebuild/logs/<stage>.log` has the whole output). Every check of a stage
runs, red or not, so the lines name every failing row in one pass.

1. Read what the check proves in [checks.md](checks.md). A check reads the written output, never the plan that
   made it.
2. Mend the cause in the stage that owns it (a rule, a source, a tool, a patch). The world is never bent to pass a
   check and a check is never loosened to pass a world; a limit changes only with a new measurement (section 1). A
   fault in the ground is mended by a patch over the cells that hold it.
   - **A terrain need** (`terrain_needs` judges every place's on the base) is met by the place's own ground (`place-site`), never waved through. A
     row is added to `newworld/sources/terrain_needs_accepted.json` only when the map gives the place no such ground, with that
     reason, the judge's own words for the failure (`reason`) and the value it was measured at (`bound`).
   - **A thing another part of the world or another place already has right** is done here as it is there
     ([place-change](../place-change/SKILL.md), How a fault of a place is cured).
3. Run the same command again. Only the mended stage and what follows it run; if the stage's commands stood and
   only a check's code or reading changed, that check alone runs, and in the read-back only the mended group.

### Ground moved under a place

The ground of every built place, its own cells and the four round them, stays as the world file before had it.
`python -m tools.newworld.world.place_ground compare` sets the two files side by side, place by place: in the `ground-patch` stage, before
anything is seated, and as the run's last step. It stops the run at a place it prints as `NOT ORDERED`, and that ground is put back:

1. Read the line `place_ground compare` prints for the place: how many heights moved, how far, and how many of them lie under its things.
2. Put the ground back at the change that moved it. The place's things are never moved to follow it.
   - A row of `ground_patches.jsonl`: cut it back to cells clear of the place, or take it out (`world-ground`, A row of ground).
   - A road's bed: hold the place's ground against it (`world-roads`, The Imperial roads, step 5).
   - The hills: put back the place's or road's row that shapes them, and the kept hills stand there again (`world-ground`, The relief layer).
3. Run the same command again. The ground is back when the place has no line.
4. Where putting it back proves impossible, write down what was tried and what stopped it, and give that to the lead. The lead takes it to
   the owner; while he is away the lead decides, as [place-system](../place-system/SKILL.md), Planner sessions, says. The lead alone then writes
   the place's row in `newworld/sources/ground_ordered.jsonl`: `place`, `before` (the digest `compare` prints), `vertices` and `up_to_m`
   (the most that may move, and how far), `under_things` where the order covers the ground its things stand on, and in `why` the owner's
   words that allow it, with the reason where the lead decided. The agent whose run made the change never writes it: nobody approves their
   own change for their own check. A row serves one run. After that run the place's things are brought level and the place is left playable
   (`place-change`, After a world rebuild).

### A review's findings

A review of the world or its LOD ranks each finding by what the player would notice in the game.

- A fault that breaks the game or is plainly seen is mended, whatever it reruns.
- A fault the player would not really notice is mended only when the mend is cheap and reruns no long stage or
  step. Otherwise it is written as one line in the current phase's file in `docs/phases/`, and the work goes on.
- A mend is proved on the small world (section 5, and the skill `world-lod`, section 4) before any long job is
  run for it.

## 7. After a green run

What stands on the world file is brought level in this order, steps 1 and 2 after every green run, steps 3 to 6 only for
what the run's summary lists as stale beyond this build. The order keeps every long job on a world file that is settled.

1. The tracked files the summary lists (every stage's tracked output: the marker plugin's YAML and form ids,
   `mods/dependencies.json`, tables under `newworld/story/data/db/`, `newworld/sources/world_formids.json`) are
   committed the moment the run ends: a green run in the main tree commits them itself with `tooling/lane_commit.sh`
   and says so, and a run that ends before the world file (`--to`, a red stage) commits what its green stages wrote.
   After a red run that wrote the world file, or where it prints `NOT COMMITTED`, commit them by path at once, before
   anything else: the next run waits until every file it reads is `origin/main`'s. That commit starts the shared test,
   so no pass judges main's old copies against the new world file. A run that stopped at ground marked `NOT ORDERED` is the exception:
   its files wait until the ground is put back (section 6).
2. Prove the world file settled: `tools/newworld/rebuild.sh settled` exits 0 when the main tree is level with
   `origin/main`, no stage is stale, no rebuild runs and no lane's worktree holds a change to a source of the
   world file (of a built place's files, a change to the fields the world reads: [changes.md](changes.md)).
   Otherwise it names what is owed: land or wait for that lane, bring the tree level, rebuild.
   Nothing below starts on a world file that is not settled.
3. **The play machine's copy.** `tooling/update_play_machine.sh` is the one command that puts the world file on the
   play machine, and nothing else writes the world file but this skill's runs. A run that wrote it starts the shared
   test as it ends, which checks main against the new file (a ready mark is of the files its checks read); the update
   sends the world file exactly as those checks read it, under the world's lock, or sends nothing when it was
   rewritten since. The update's build reads main's committed files and the world file's own output, and nothing else: it holds no
   ground or rows of its own, writes no place row, and stops with nothing built at a place that is behind the world or a row that is not as committed,
   which it prints. Cure that place in the main tree (step 4), commit it, and start the update again. Never make the map or apply anything to the world file by hand or on the play machine's side
   (`lod.sh map`): a world file changed outside a run is one no check has read, and the places' copy refuses it. The
   map markers it lacks travel in the marker plugin beside it (`world-markers`, How it reaches the play machine).
4. **Each built place with something under it that an ordered change moved** is brought level before any LOD is built over it and before
   any place lane meets it, by [place-change](../place-change/SKILL.md), After a world rebuild.
5. **The LOD**, and with it the deploy of the place layer and the stack: the skill `world-lod`, sections 4 to 8.
6. **The whole read-back**, once the other machines are level: `python3 -m tools.newworld.verify` (every group,
   the LOD's, the deploy's and the places' rows included), then `python3 -m tools.newworld.assets_audit` over the
   world file and the places plugin together (the rebuild's own read-back audits the world file alone, because the
   places plugin is built after it). Both must pass in full before the owner is asked to walk.

A built place carries a stamp of the world records it stands on, and each LOD step a key read from the world
file's records. Both are read from the file by record, so each stands while what it reads stands, whatever else
of the file a rebuild rewrites; after step 3 the file changes only by a rebuild.

The Atlas shows the world and its places: a landing that changed what it shows records it as owed, and it is published by
`owner-pages`, never by a lane.

## 8. Lanes in worktrees

- The main tree is the one writer of `out/`. A lane in its own worktree changes code and sources and commits on
  its own branch; the rebuild runs in the main tree after the lane has landed. Any change a stage reads (a
  `tools/ArgoniaPlugin/NewWorld*.cs` file and what it calls, `newworld/sources/`, a tool under `tools/newworld/`;
  `tools/newworld/rebuild.sh plan` in the lane lists the stages it makes stale) lands only after
  `tools/newworld/rebuild.sh small` has run green in the lane on exactly those files, as well as its unit tests: a
  test reads a source, the small world runs the code against the real masters, and only the run meets what the
  game's files hold (a localized string, a record another plugin overrides). A lane that skips it hands its red to
  whoever runs the world next, and `rebuild.sh run` refuses every patch until someone mends it.
- A record copied out of a master (an override, or a template duplicated) is read through the world writer's
  `ForeignCopy` (`fc.Plugin`, `fc.InFile`), which reads the master with its own string tables, never by a new
  `CreateFromBinaryOverlay` with no read parameters; an override's template is the last of the world file's masters
  (Skyrim.esm, Update.esm) that holds the form id.
- A lane reads the game files' outputs and writes none of them: each entry of its `out/newworld` is a link to the
  main tree's, except the folders its own tools write (the Atlas page build `map`, `place_renders`, `roads_check`),
  which are its own (`tools/places/outlink.py` lays out a worktree's `out/` on every run), so a file a lane's run would rewrite is
  copied to a folder of the lane's own first and the tool pointed at the copy (`--out`, `--plugin`); in a worktree
  `rebuild.sh run` refuses, no stage tool is run on its default paths, and nothing is driven through
  `tools.newworld.rebuild` from Python.
- A rehearsal, or any run of a tool that can write (the world file's writer, a place build, a move of the origin),
  works on real copies, never links, of everything that tool can write. Its reports and digests are writes too:
  `world.sh write` writes `water_blend.json` beside the world file, and a tool's digest of its own shards rewrites its
  manifest. Which files a tool writes is found by reading the tool, never assumed. `python -m tools.newworld.origin`
  copies what it moves and refuses a store that another name shares.
- What may run in a worktree: `tools/newworld/rebuild.sh plan` (it writes nothing there), `tools/newworld/rebuild.sh
  small` (it reads the main tree's build and writes `out/newworld-small/`; it needs no link), and a tool told to
  write to another folder (`--out`, `--plugin`).
- A test reads nothing of the machine: not the tree's `out/`, not a state switch such as the blackout file, not the
  admission's variables. It builds its own inputs under its tmp path; `tools/tests/conftest.py` points every module's
  `out/` path at a tmp folder and the blackout switch at a file that never exists, and a stage that comes to read a
  new machine switch or variable gets it pointed away there in the same change. A test that fakes a tree of modules gives every
  reader the code under test imports: a change that adds an import runs, before it lands, each test that fakes that
  module (`grep -rln <module> tools/tests tooling/tests`). A test that compiles the C# tools builds them into its
  tree's `build/tests/`, never `out/tools/`: a worktree's `out/tools` is a link to the main tree's, and `out/tools` is
  the `tools` stage's own output. That stage keeps its binaries' digests in its record, so binaries another build
  wrote over make it stale and it builds them again before any stage uses them.
- A lane's scratch is a folder of its own, `~/.argonia/scratch/<lane>/`, deleted by name when the lane ends; the
  session's shared scratchpad is never swept (the shell guard refuses a recursive or globbed delete there). A tracked file a rehearsal rewrote is restored or committed before the lane returns.
- A lane ends committed and clean: `git commit -m "<message>" -- <paths>` on its branch, no uncommitted or
  untracked file. It lands itself: `make land GATE_BASE=origin/main` in the worktree, then `tooling/land.sh <worktree>`
  (rebase, push, the main tree brought level, the worktree and branch removed). `tooling/lane_commit.sh` is the main tree's command and
  refuses in a lane's worktree.
- A lane that changes a rule says, in its hand-over, which row of [changes.md](changes.md) its change is, so the
  rebuild after it is planned before it lands.

## 9. Costs

- The rebuild runs on the build VM. With the base fixed, everything else stale is about half an hour of stage time
  (the navmesh about 17 minutes of it); a change late in the order a few minutes; a patch that leaves the walking mesh current under ten; the small world about two minutes. The plan prints the stale stages' time
  and largest memory peak. Stop the VM when the work is done (`tooling/agent_stop.sh`).
- The world file is written whole by every `esm` run (236 to 366 s measured, of it 72 to 124 s the writer itself):
  each group of records begins with its size (the plugin format's GRUP header, UESP "Mod File Format"), so a
  changed cell changes the sizes of every group round it and the offsets of all after; this is the one stage whose
  whole run a small change needs.
- The play machine's cost and care are in the skill `world-lod`, section 9. It is started only once the world
  file is settled here (section 7).
