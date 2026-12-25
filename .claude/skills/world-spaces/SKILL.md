---
name: world-spaces
description: The new world's three worldspaces (the mainland, Aphon Isle, Skeith Isle) - which one holds a thing, an isle's extent and margin, the borders and pan boxes in the cells, and the proof that the split moved every record right. Use when an isle's extent, a border, a map box or a tool that writes positions into records is changed; world-build runs the stages.
---

# The worldspaces

The province is three worldspaces: the mainland, and Aphon Isle and Skeith Isle, each its own
([the design](../../../docs/design/worldspaces.md)). Every source and every stage keeps one frame, the mainland's
numbering. The esm stage's one write (`world.sh write`) applies the map step and the isles' relabel to the world in
memory and writes the file once, leaving the mapped file before the split beside it; `world.sh map` and `world.sh isles`
then prove the file against it. A new step on the world file joins that write (`NewWorld.Write`), never a pass of
its own over the file.

- **Which worldspace holds a thing** is data: `newworld/sources/worldspaces.json` names each isle by its regions.
  `tools/newworld/worldspaces.py` answers it for every tool (`of_cell`, `of_place`, `homes`), and turns a position
  into its worldspace's numbers (`to_world`, `exterior`). A tool that writes a position into a record goes through
  it, and is never given a second copy of the rule.
- **A change to an isle's extent, margin or scenery reach** is a row of that file. The esm stage goes stale and
  writes the file again whole: a split file is never split again.
- **The borders in the cells.** Each worldspace's border region is listed in every cell that meets the border's
  inside, as Bethesda's files do. Without that list the game holds the player outside the border wherever he stands,
  and the map is clouded over. The esm stage's worldspaces step writes the lists, the blank map cloud and the pan
  boxes while it holds the world, so the `border` stage after it reads the file through the overlay, finds
  nothing to do and loads nothing whole; a new border rule goes into `NewWorldBorders.ApplyTo`, which both share. The
  `border` stage is the patch for a file written before a rule (`run --patch border`), and a place
  build after it carries the lists on the cells the place layer overrides.
  `places_deploy.sh` runs `nwborders check` over the world file, the place layer and the proving ground's
  plugin before it sends anything, and refuses when a cell override or a marker misses its border.
- **A pan box** is its border's box with `worldspaces.SOUTH_MARGIN` cells more on the south, as Tamriel's is
  (`worldspaces.pan_box`). A change to one is made there and reaches the world file by `rebuild.sh run --patch border`,
  without the whole file written again; the stage's check fails while a worldspace's map pan box (its MNAM) differs.
- **The step's proof** is `out/newworld/plugin/worldspaces-check.txt`. Every moved record is the original moved by
  exactly the offset, every other record is the same byte for byte, and the province's navmesh has no link across a
  border. A step that does not prove puts the file back as it was.
- **A place on an isle** is refused by `tools.places build` by name until the layer plugin writes isle cells
  through `to_world` (docs/phases/nw-09-build-quest-places.md).
- **The run after a move of the origin** is the design's runbook, "The run, after the origin's move".
- **On the small world** the block's east columns are a test isle (`tools/newworld/small/worldspaces.json`), so
  `rebuild.sh small run` proves the step, its read-back and the map's check on it.
