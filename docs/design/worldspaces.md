# The three worldspaces

The mainland plays inside 64 cells of its origin (docs/design/world-origin.md). Two isles lie beyond that limit, Aphon
Isle in the west and Skeith Isle in the east. Each isle is a worldspace of its own, reached by boat with a loading
screen, and each worldspace has a border made as Bethesda makes one (owner, #111, 2026-11-30). No place moves on the
ground, and the province's ground stays one base in one frame.

## The shape

- **One frame for every source.** The database, the place files, the studio, the shards and every stage keep the
  mainland's numbering. An isle's offset is applied in one place only: where records are written.
- **One relabel step on the finished world file.** `ArgoniaPlugin newworld worldspaces apply <esm> <plan>` runs after
  `world.sh map` as `world.sh isles`. It reads the plan that `python -m tools.newworld.worldspaces plan` writes
  (`<plugin>/worldspaces.json`), and the plan is made from `newworld/sources/worldspaces.json` and the regions by cell.
  This step is a relabel, never a regeneration. Every record it moves is the original with its cell grid, positions,
  navmesh vertices and bounds, and NAVI locations changed by exactly the isle's offset, and with every id kept.
- **Membership is data.** `newworld/sources/worldspaces.json` names each isle by its regions (`aphon-isle`,
  `skeith-isle`) with a margin of sea. The isle's play box is the box round those regions' cells, in the map's own
  numbering, widened by the margin. A cell belongs to exactly one worldspace: an isle's when it lies in that isle's
  play box and beyond the mainland's limit, otherwise the mainland's. A place belongs to the worldspace of the cell its
  centre lies in. `tools/newworld/worldspaces.py` answers this (`of_cell`, `of_place`, `to_world`) for every tool
  that reads a position. The plan refuses when a place beyond the mainland's limit lies in no isle, or when the boxes
  overlap.
- **What moves.** Every cell an isle owns goes to the isle's WRLD under a new id, with its LAND, every reference and
  actor (their ids kept), its navmesh (NAVM ids kept, NAVI entries re-parented and moved) and its EDID (the `coc`
  name). Persistent references in the box (map markers) move to the isle's persistent cell. A navmesh edge link or a
  NAVI link that points across to a cell left behind is refused. On the province there are none, because the strait
  is water.
- **Scenery, both ways (lead's ruling).** The mainland keeps each isle's cells as scenery. Each isle's WRLD holds the
  mainland's cells within `scenery_cells` (32) of its play box as scenery. A scenery cell is its LAND and water, plus
  copies of the references whose base makes LOD (the LOD plan's `tree`, `object`, `lodmodel` and `own` bases) under
  new ids. It carries nothing else: no actors, critters, harvestables, navmesh, markers, regions or small clutter.
  Measured on the built province at the chosen origin: 46,986 mainland LOD references copied into Aphon's worldspace
  and 37,416 into Skeith's, and 516 and 1,384 isle references copied back into the mainland.
- **Regions.** A REGN names one worldspace. Every region that a cell owned by an isle uses (`aphon-isle`,
  `skeith-isle`, and the parts of `topal-bay` or `padomaic-ocean` inside a box) is copied for that isle under a new
  id, with its weather, sounds, music and map name and its WNAM set to the isle. The isle's cells point at the copy.
  The read-back judges music and weather per worldspace.
- **Borders.** These are Bethesda's, as measured. Skyrim.esm's `BorderRegionSkyrim` is one REGN with major flag 0x40
  (Border Region), WNAM Tamriel, one RPLD polygon of 173 points and edge 0. Dragonborn's
  `DLC2SolstheimBorderRegion` is the same with 8 points. Beyond Tamriel's border lie 5,775 of its 11,187 cells: every
  one has LAND, and between them they hold 5,375 REFR (2% of the world's), 7 ACHR and 720 NAVM, all near the edge.
  Beyond Solstheim's lie 33,831 cells with LAND, 1,644 REFR, 44 ACHR and 391 NAVM. Bethesda leaves the land and a
  little object scenery beyond a border, and almost no life. Ours: one border REGN per worldspace. The mainland's is
  the square of its limit, 64 cells from the origin each way. An isle's is its play box. The player meets "You cannot
  go that way" at the polygon.
- **Ids** (`tools/newworld/idspace.py` row `worldspaces`, 0xE00000..0xEFFFFF, which the water registry gives up; it
  uses ids only to 0x801F46). The mainland's border REGN is 0xE00000. Isle i's WRLD is 0xE00010 + 4i, its persistent
  cell +1 and its border +2. The mainland's scenery copies run from 0xE01000 to 0xE3FFFF. Isle i's block starts at
  0xE40000 + 0x60000 i: its cells take +2k and their LAND +2k+1, its copied references start at +0x30000, and its
  region copies are its regions' registry names with the isle as a suffix. Ids that shipped never move: references,
  actors and navmeshes keep theirs. A cell id that the isle takes anew is held only by new games, and the origin's
  move already needs a new game.
- **The WRLD.** Each isle's WRLD is a copy of the mainland's (climate, water, LOD water and its height, land defaults,
  music). It is not parented: a child shares its parent's land at the parent's numbers, and the isle's numbers are
  relabelled. Its own MNAM box and object bounds are the isle's worldspace extent, and its map markers are the
  markers of the places it owns. Each worldspace has its own `.lod` file and its own LOD run.
- **Travel.** The boat routes are rows of `newworld/sources/travel/network.json`: Olvani to Bramman's Watch for
  Aphon, and Arorha to Hollow Tide Camp for Skeith (the merchants line, quest 7, lands the player there). A route whose
  ends lie in different worldspaces is a crossing, and `travel.py` names it so. The travel power's root page gains
  "Aphon Isle" and "Skeith Isle" pages, and each isle place's `coc` cell moves with its cell.
- **Places.** The place build refuses, by name, a place whose centre lies in an isle until the place layer writes
  isle cells through `worldspaces.to_world` (docs/phases/nw-09-build-quest-places.md). No isle place is drafted
  today.

## Rejected

- **Regenerating each isle's stages at its own origin.** This is not shift-exact (world-origin.md measured 30% of
  cells scattered), and it would mean three bases.
- **Parenting the isles to the mainland.** A parented worldspace uses its parent's land at the same numbers.
- **Land-only scenery.** A bald coast does not read as the jungle mainland (the lead's ruling).

## Worked example: Aphon

The source cells of `aphon-isle` run x -72..-61 and y -196..-177. With a margin of 3 the play box is x -75..-58 and y
-199..-174 in the map's numbering, which is x -83..-66 and y -33..-8 at the chosen origin. That lies beyond the
mainland's x >= -64 only from -83 to -65. The box is cut to the cells beyond the limit, so Olvani's coast stays the
mainland's. The isle's origin is the centre of the cut box, rounded to even: (-74, -20). Its offset is (+74, +20)
cells, so Bramman's Watch at (-77, -18) is (-3, 2) in `ArgoniaAphonIsle`. The border polygon is the cut box in the
isle's numbers. The scenery reaches 32 cells beyond the box, which takes in Olvani and the Kotherra coast.

## Open calls, with my leaning

- Scenery reach: 32 cells, which is DynDOLOD Medium's LOD8 reach. Reaching further costs references and LOD time
  for nothing that can be seen.
- Skeith's landing: Hollow Tide Camp, as provisional, until the story lane rules. It is one row.
