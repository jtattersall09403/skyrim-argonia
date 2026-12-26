---
name: world-ground
description: The new world's ground changed outside any place, by local patches over the fixed base - a row that raises or lowers land, the relief layer of new hills with its cover, and a thing laid by hand on the open world (a landmark's reward). Use when ground outside a place is shaped, a landing or a bank is mended, hills are added or changed, or a cache is laid in the wilds; world-build runs the stages.
---

# The open world's ground

One of the patches over the fixed base that [world-build](../world-build/SKILL.md) runs (its sections 1, 2 and 5 hold here: measure
first, what a change may not break, the small world before the run). A place's own ground is `place-site`'s and
`place-change`'s; a road's bed and paint are `world-roads`'.

## A row of ground

Ground outside any place (a landing, a bank a walk fault names) is one row of `newworld/sources/ground_patches.jsonl`,
in a place's `land.jsonl` form with an id and a reason:

    {"id": "patch.0001", "by": "agent", "why": "...", "cell": [cx, cy], "verts": [[row, col, dz], ...]}

`row` counts from the cell's south edge and `col` from its west edge (0 to 32); `dz` is in game units added to the base's
height with the relief layer's. The `ground-patch` stage lays every row afresh each time, never over an earlier run's output, and only in the
cells the row reaches, so removing a row returns its cells to what they were. No base stage runs; `rebuild.sh plan` names the stages that
follow (the road bed, the relief's paint and the walking mesh read the patched land, then `esm`).

## The relief layer

The hills over the whole province are one added layer of height, never negative, added to the base by `ground-patch` under
its rows, only in the cells it lifts. The hills as made are kept, as the base is: `newworld/sources/relief/kept.json` holds
their heights' digest and what they were shaped round.

- **What shapes a hill** is, of an unbuilt place, its `world_x`, `world_y`, `footprint_radius_m`, `siting` and `on_water`; of a
  road, its class, its two ends and its line. The `relief-layer` stage (`tools/newworld/world/relief_local.py`) starts from
  the kept hills and lays again only the reach of a place or road where one of these changed; every other vertex is the kept
  one to the byte, and a change of anything else moves none.
- **A built place stands on the hills as they are.** It shapes its own ground by its `land.jsonl`, whose rows are changes to
  the ground beneath, so no vertex of its own cells or core moves for its being built, its size, or a road beside it.
- **Before a run**, `python -m tools.newworld.world.relief_layer build --out <a scratch folder with links to plugin/land and
  landcover>` says how many vertices move and round what; each is an ordered change or it is not made. Its `check` fails on a
  vertex outside the reach, one under a built place, or a step over the engine's.
- **The ground under a built place never moves**, for a row of ground and a road's bed as for the hills. A change that moved it is put back, and the
  place's things are moved only where putting it back proves impossible: [world-build](../world-build/SKILL.md), section 6, Ground moved
  under a place.
- **The layer's own forms** (`landforms.json` and `forms.jsonl` in `newworld/sources/relief/`, edited by hand; the base's landforms are
  `world-base`'s) reach the whole province: a change of them is the
  owner's order alone (`build --again-because-the-owner-asked`, its `check`, then `keep`, which writes `kept.json` and stores
  the heights). The ground of every built place stays as it was.
- **Its cover** comes by the base's own rules, each a local patch over the changed cells:
  1. `road-levels` derives `relief/read/` (heights, slope, micro relief, habitat with `cliff_face` where the slope calls
     for it), which every height reader opens through `relief_read.path`, `lc` or `heightmap_of`. They refuse while the hills
     are newer than it, so a new stage that reads heights declares `RELIEF_CONTENT` and runs after it.
  2. `flora-patch` places the cells again from the relief row of `flora_patches.jsonl`, whose `steep_cover_deg` offers a
     cliff piece on every sample over that slope and a boulder on every third (on every sample of a face of
     `SMALL_FACE` samples or fewer).
  3. `relief-paint` (`tools/newworld/world/relief_paint.py`) paints the cells again with the base's painter, in windows of
     at most 16 cells, rows of its own under `patch/relief-tex/`, which `road-paint` starts from. Every face over 45
     degrees is dark rock alone (`rock`, `rock2`): the base's own rock mix carries `rock_grass`, a red-brown clay that reads
     as dirt on a steep face, so a rock count names only the bare rocks.
  4. `ecology-patch` places the creatures again on the new heights.
- **Trying it on a copy.** In a copy of `out/newworld`, rewrite `heightmap` in `plugin/land/manifest.json` to the copy, or the
  readers read the real world.
- **Measuring the paint.** Read the final rows (`plugin/patch/tex/`, the base's `plugin/tex/` only where no patch row
  exists), decoded with the quadrant rows flipped to north-up; the base's rows show the base's ground.
- **What its cover must show:** the rock share on relief vertices over 45 degrees is at least the unchanged ground's own;
  grass-bearing paint there stays within the paint rule's bound (1 less the rock rule's share) but at the water's edge;
  every relief-made face over 45 degrees has a rock piece on it or a neighbour cell's within 4.5 m (315 units).

## The ground's textures

Every ground texture set names a real normal map; a source's set that names its colour texture there (BM&V's) takes the one that file gives
it. No quadrant is written with an alpha layer that weighs nothing anywhere: xLODGen bakes such a layer over the whole quadrant, a hard
square of its texture in the far terrain and on the map. `python -m tools.newworld.world.groundtex` checks both, and the grassless base under
roads (`world-roads`, The paint), on the world file after the `esm` stage and with the places plugin.

## A thing laid by hand in the wilds

A thing outside any place and outside the plants' rules (a landmark's reward, its cover of the cell's own boulders and
shrubs, a bare top dressed as its neighbours) is a row of `newworld/sources/caches.jsonl`
([landmark rewards](../../../docs/design/landmark-rewards.md)), laid by the `caches` patch stage
(`tools/newworld/caches.py`, `run --patch caches`) into `refs/caches`, its form ids in idspace's `caches` range.

- Each reference carries the mesh the navmesh reads of it: a loose find none, a container its source's; a piece whose mesh
  the stack lacks is not laid.
- A container is a record of ours made by the writer from a marsh container's model, with the row's fixed goods, worth
  within the cell band's tier, nothing Nordic.
- `python -m tools.newworld.caches check` judges the laid rows; `caches readback` reads them back from the world file.
