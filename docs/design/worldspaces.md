# The three worldspaces

The mainland plays inside 64 cells of its origin (docs/design/world-origin.md). Two isles lie beyond that limit:
Aphon Isle in the west and Skeith Isle in the east. Each isle is a worldspace of its own. The player reaches it by
boat, with a loading screen, and sees the mainland across the water from it. Each worldspace has a border made as
Bethesda makes one (owner, #111, 2026-11-30). No place moves on the ground, and the province's ground stays one base
in one frame.

## The shape

- **One frame for every source.** The database, the place files, the studio, the shards and every stage keep the
  mainland's numbering. An isle's offset is applied only where records are written, through one module,
  `tools/newworld/worldspaces.py`.
  - `to_world(plan, x, y)` gives a position's worldspace and its numbers there.
  - `exterior(x, y)` gives the same with the worldspace's form key. The quest compiler's exterior spots use it.
  - `of_cell` and `of_place` give membership.
  - `homes()` gives every place's worldspace. The travel network and the place build use it.
- **The split follows the origin.** While the origin is the map's own (`frame.SHIFT` 0, 0), the whole province lies
  beyond any limit. In that state the plan is unsplit (`"split": false`), the world is one worldspace, `world.sh isles`
  leaves the file as it is, and the read-back's one worldspaces row says so. Every place is the mainland's, both for
  travel and for the quest compiler. The isles are split on the first build after the origin's move.
- **Membership is data.** `newworld/sources/worldspaces.json` names each isle by its regions (`aphon-isle`,
  `skeith-isle`) and a sea margin of 3 cells.
  - An isle's box is the box round its regions' cells, widened by the margin.
  - A cell is an isle's when it lies in that box and beyond the mainland's limit. Otherwise it is the mainland's.
  - A place belongs to the worldspace of the cell its centre lies in.
  - The plan refuses three things: a place beyond the limit that lies in no isle, two isles that overlap, and more
    than two isles.
- **One relabel step on the finished world file.** The esm stage runs `world.sh isles` after `world.sh map`.
  1. `python -m tools.newworld.worldspaces plan` writes `<plugin>/worldspaces.json` and each isle's `.lod`.
  2. `ArgoniaPlugin newworld worldspaces apply` splits the file.
  3. `newworld worldspaces check` with the file as it was before the step, and `tools.newworld.worldspaces others`,
     prove it. When they do not pass, the file is put back.

  The step is a relabel, never a regeneration. Every cell an isle owns moves to the isle's WRLD and keeps its id, its
  LAND's, and every reference's, actor's and navmesh's id. Its grid, every position, the navmesh's vertices and
  bounds, and its NAVI entries change by exactly the isle's offset. Its EDID (the `coc` name) moves with it.
  Persistent references whose position lies in an isle (map markers) move to the isle's persistent cell. A navmesh
  edge link, or a NAVI merge, that would point across a worldspace's edge is cut and counted. The province's straits
  are water, so it cuts none there.
- **Scenery, both ways.** The mainland keeps each isle's cells as scenery. Each isle's WRLD holds, as scenery, the
  mainland's cells within `scenery_cells` (32) of its box. A scenery cell is a copy under a new id, and it holds only
  three things:
  - its LAND,
  - its water,
  - copies of the references whose base makes LOD (the LOD plan's `tree`, `object`, `lodmodel` and `own` bases).

  It holds no actors, critters, harvestables, navmesh, markers, regions or small clutter. Measured on the built
  province at the chosen origin, the scenery copies are:

  | Copied | Into | References |
  |---|---|---|
  | Mainland LOD references | Aphon's worldspace | 46,986 |
  | Mainland LOD references | Skeith's worldspace | 37,416 |
  | Aphon's references | The mainland | 516 |
  | Skeith's references | The mainland | 1,384 |

  So the coast seen across the strait carries its trees, both ways.
- **Borders, as Bethesda's, measured with our reader.**
  - Skyrim.esm's `BorderRegionSkyrim` is one REGN with major flag 0x40 (Border Region), WNAM Tamriel, edge 0 and one
    RPLD polygon of 173 points. Dragonborn's `DLC2SolstheimBorderRegion` is the same with 8 points.
  - Counted by each cell's centre, 5,775 of Tamriel's 11,187 cells lie beyond its border. Every one has LAND, and between them they hold 5,375 REFR
    (2% of the world's), 7 ACHR and 720 NAVM, all near the edge.
  - Counted the same way, 33,831 of Solstheim's cells lie beyond its border, with LAND, 1,644 REFR, 44 ACHR and 391 NAVM.

  Ours follow the same pattern: one border REGN for each worldspace.
  - **The mainland's** polygon is the 64-cell square, pulled in so that it stops `clear_cells` (3) short of any
    isle's land. Where Skeith's west shore lies 1 to 2 cells past the limit, the wall stands in open water with the
    isle still off.
  - **An isle's** polygon is its box, pulled in the same way short of the mainland's land.

  Measured at the chosen origin, at least 4 cells of open water are left on every side.
- **Borders in the cells.** The game knows where a border is only from the cells: each exterior cell lists its
  worldspace's border region in its region list (XCLR) when the cell's square meets the inside of the border's
  polygon, that is, when the two share some area. A cell whose square only touches the line from outside does not
  list it, nor does any cell beyond it. Measured with `nwborders bethesda`:
  - Tamriel lists `BorderRegionSkyrim` in exactly the 5,610 of its 11,186 grid cells that meet the inside, and in no
    other cell. Solstheim lists `DLC2SolstheimBorderRegion` in exactly 599 of 34,557.
  - The wider rule, "meets the inside or touches the line", names the same cells for both, because neither line runs
    along a cell edge. Our lines do run along cell edges, so the rule is "meets the inside": a cell beyond our wall is
    never listed.
  - A cell that does not list its border is outside it to the game. The player cannot move there ("You cannot go
    that way") and a move into it is refused. The border has no part in the world map's cloud (below).

- **The world map's cloud.** The map draws one model of cloud, the worldspace's cloud model (WRLD `MODL`), at the
  world's origin, unscaled and unmoved; the border and the cells play no part in it. A worldspace with none gets the
  game's own `Meshes\Sky\SkyrimWorldMapCloudBank.nif` (named in the game's executable; Tamriel has no `MODL`).
  Measured: that model, and Solstheim's `DLC02\Sky\DLC2WorldMapCloudBank_Low.nif`, are each a disc of cloud 111 cells
  in radius round the origin, thick out to about 95 cells and cut clear only over their own world's land (Skyrim's
  outline, about cells -55 to 45 east and -30 to 30 north). Our mainland spans cells -108 to 106 and -92 to 88 round
  the same origin (since the origin was moved onto the province), so Skyrim's model drew thick cloud over most of it.
  A model is a path and nothing else: it cannot be moved or fitted to another world. Each of our worldspaces names
  `sky\blankworldmapcloudbank.nif`, King of the Murkmire's empty model (a lone node, no shape), loose in the
  NewWorld profile, as that mod's own Black Marsh worldspace does: the map shows our land with no cloud. Cloud round
  the map's edge alone would need a cloud model made for our outline, which is new art and the owner's call.

  The rebuild's `border` stage does two things: the border in the cells and the map's cloud model. It writes these
  lists and the blank cloud model into the world file as it stands (`python -m
  tools.newworld.border apply`, ArgoniaPlugin `nwborders apply`), after `esm`. It is a patch: run again, it changes
  nothing, and it touches no other record. Scenery cells that meet a border list it too: 31 do. The mainland lists
  its border in 16,342 cells, Aphon in 452 and Skeith in 361. The stage's check (`border check`, its output
  `border-check.txt`):
  - every cell of each worldspace lists its border by the rule, and no other cell does;
  - every worldspace names the blank cloud model, and an enabled mod of the NewWorld profile lays that file loose;
  - every marker the game moves a player to lies inside its worldspace's border and bounds: the start, the travel
    power's targets and the map markers;
  - the rule still names exactly Bethesda's cells on Skyrim.esm and Dragonborn.esm.

  A plugin over the world file that overrides a cell carries the cell's region list with it, and its override wins.
  The place layer copies each exterior cell it overrides from the world file, so a place build after the `border`
  stage carries the border. `nwborders check <esm> <plugin>...` holds the overrides of the plugins named to the rule.
- **Ids.** `tools/newworld/idspace.py` has a row `worldspaces`, 0xE00000..0xEFFFFF. The water registry gives up that
  range: it uses ids only to 0x801F46.

  | Id | What |
  |---|---|
  | 0xE00000 | The mainland's border |
  | 0xE00010 + 4i | Isle i's WRLD |
  | that + 1 | Isle i's persistent cell |
  | that + 2 | Isle i's border |
  | 0xE40000 + 0x60000 i, + 2k | Scenery cell k copied for isle i (both its own and the mainland's copies) |
  | the same, + 2k + 1 | That scenery cell's LAND |
  | from 0xE40000 + 0x60000 i + 0x30000 | Isle i's scenery references |

  Each isle's region copies are its regions' registry names with `@<isle>` added, in the region block. Ids that
  shipped never move. A copy is new, and the original keeps everything.
- **Regions.** A REGN names one worldspace. Every region that a cell owned by an isle uses is copied for that isle:
  `aphon-isle`, `skeith-isle`, and the parts of `topal-bay` or `padomaic-ocean` inside a box. The copy keeps its
  weather, sounds, music and map name, and its WNAM is the isle. The read-back reads the copy under its source's name.
- **The WRLD.** Each isle's WRLD is a copy of the mainland's. It shares the climate, water, LOD water and its height,
  land defaults and music. It is not parented: a child shares its parent's land at the parent's numbers, and the
  isle's numbers are relabelled. It has its own MNAM box (its box), its own object bounds (its scenery box), its own
  map markers and its own `.lod`.
- **Travel.** The crossings are rows of `newworld/sources/travel/network.json`. A route whose ends lie in different
  worldspaces is a crossing (`worldspaces.crossings`): Olvani to Bramman's Watch, and Arorha's quay to the beach below
  Hollow Tide. `travel.py` never gives a place an approach from a stop in another worldspace. Fast travel works
  only inside a worldspace, so an isle is reached only by its crossing, as the owner asked.

  The travel power's first page has a button for each isle, and that button opens the isle's places. A place's
  button moves the player to its named cell, as `coc` does, across the loading screen. The power moves the player
  alone, with no followers, as it always has, because it is the owner's tool for walking the world.
- **The boats (owed by the place layer, nw-09).** At each end of a crossing, the moored boat is itself usable and
  offers the same crossing for the same fare, whether or not its crew lives. There is one path to prove, and a player
  who has killed or angered the crew is never stranded.
  - It is one block: an activator on the boat's mooring with the generic script the operator's travel line already
    uses (`papyrus/TIF_ARG_BoatTravel.psc`'s move to the far end's arrival marker, with followers).
  - For quest markers, a quest's target across a crossing points at the near end's boat or operator. This is
    Bethesda's own way with the Northern Maiden: the compass follows load doors, and a move to a marker is not one.
  - The read-back is to show each crossing end's usable boat linked to the far end's arrival marker. The boats do not
    exist until the crossing places are built.
- **Places.** The place build refuses, by name, a place whose centre lies in an isle. The layer plugin writes only
  the mainland's cells until its writes go through `worldspaces.to_world` (docs/phases/nw-09-build-quest-places.md).
  No isle place is drafted today.
- **Maps.** `nwmap apply` and `nwmap check` read a split file in the mainland's frame. A second `nwmap apply` on a
  split file (`lod.sh map`, after the far-off models) applies only the LOD plan. `world.sh map` leaves a split file as
  it is. The Atlas has a layer, Worldspaces, that shows each border, and each place card names its worldspace.
- **LOD.** `lod.sh` reads the worldspaces from the plan and has each tool make all three in one run
  (`lod.ps1 -World A,B,C`). xLODGen ticks all three, and DynDOLOD's preset holds all three at 1. Each step's key
  covers every `.lod`. The mainland's own LOD is the same grid as before. The isles add their scenery boxes (82 by 90
  cells for Aphon, 82 by 86 for Skeith), so the run is longer by a few small worlds, not by the province twice.

## Rejected

- **Regenerating each isle's stages at its own origin.** It is not shift-exact (world-origin.md measured 30% of cells
  scattered), and it would mean three bases.
- **Parenting the isles to the mainland.** A parented worldspace uses its parent's land at the same numbers.
- **Land-only scenery.** A bald coast does not read as the jungle mainland.
- **New ids for the moved cells.** The playable cell is what every other record names, so it keeps its id and the
  copy takes the new one.

## Worked example: Aphon

1. The cells of `aphon-isle` run x -80..-69 and y -30..-11 at the chosen origin.
2. With the margin of 3, the box is x -83..-66 and y -33..-8. All of it lies past the limit at x = -64.
3. The isle's origin is the centre of the box rounded to even, (-74, -20), so its offset is (+74, +20) cells.
   Bramman's Watch, at cell (-77, -18), is at (-3, 2) in `ArgoniaAphonIsle`.
4. The border is the box less the cells within 3 of Olvani's coast, a polygon of 12 points. The scenery reaches 32
   cells beyond the box, which takes in Olvani and the Kotherra coast.

The proof on the small world's test isle, where the block's east ten columns stand for an isle
(`tools/newworld/small/worldspaces.json`), gave these results:
- 160 cells, 4,139 references and 126 navmeshes moved by exactly the offset, every position exact.
- 96 cells and 2,946 references unchanged, and every other record byte for byte the same.
- 2,275 LOD references copied as scenery.
- 118 navmesh links cut at the test isle's seam, because there the test isle is joined land.
- In the read-back, every teleport cell is named in its own worldspace and every row is as before.

## The run, after the origin's move

The lead runs these in the main tree, on a world already moved to the new origin (world-base, Moving the world's origin), after
this lane and the story lane have landed.

1. `tools/newworld/rebuild.sh plan` shows `db` stale (the travel network), plus `navmesh`, `esm`, `readback` and
   `upload` from the move. `esm` is stale for its new reads: the worldspaces config, the code and the row.
2. `python -m tools.newworld.travel_menu generate` takes the isles' pages from the plan once it is made. Run it again
   after step 4 and commit `newworld/sources/travel/menu.json`. The esm stage reads the menu, so `esm` runs once more,
   for seconds of the step and the write.
3. `tooling/job_guard.sh run nw-rebuild -- tools/newworld/rebuild.sh run`, then `tooling/job_guard.sh wait
   nw-rebuild`. The navmesh's time is as world-origin.md gives it. The esm stage is the write (about 10 minutes and
   6 GB), the map, then `isles`: the apply loads and writes the file once more (about 10 to 15 minutes, 6 to 8 GB),
   its check reads two files (about 5 minutes) and `others` takes 4 s. Read `out/newworld/plugin/worldspaces-check.txt`:
   every row must pass, with 0 navmesh links cut on the province.
4. `python -m tools.newworld.worldspaces show` gives the three worldspaces, their places (ten on the isles once the
   Grey Heron is the mainland's) and the open water left at each border.
5. The read-back (`readback`) includes the group `worldspaces`, whose rows are:
   - the plan's worldspaces;
   - one border each;
   - every teleport cell named in its own worldspace;
   - both isles reached by a crossing;
   - the travel power's isle buttons.
6. The Atlas (`tools/newworld/atlas_state.py`) and the story explorer are republished.
7. LOD: `tooling/job_guard.sh run --gpu nw-lod -- infra/gpu-box/lod.sh selftest` first, because the LOD scripts
   changed and the stage's preflight refuses unproven code. Then `tooling/job_guard.sh run --gpu nw-lod --
   infra/gpu-box/lod.sh stage`. The preflight's DynDOLOD preset row must list the three worldspaces at 1.
8. Deploy once. A new game is needed.
