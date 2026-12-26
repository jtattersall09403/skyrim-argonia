---
name: world-ground
description: The new world's ground changed outside any place, by edits over the fixed base - a row that raises or lowers land, a hill of the relief layer with its cover, and a thing laid by hand on the open world (a landmark's reward). Use when ground outside a place is shaped, a landing or a bank is mended, a hill is added or changed, or a cache is laid in the wilds; world-build holds the edit command.
---

# The open world's ground

Each change here is an edit of the built world ([world-build](../world-build/SKILL.md): measure first, what an edit may not break, how it is
made). A place's own ground is `place-site`'s and `place-change`'s; a road's bed and paint are `world-roads`'.

## A row of ground

Ground outside any place (a landing, a bank a walk fault names) is one row of `newworld/sources/ground_patches.jsonl`,
in a place's `land.jsonl` form with an id and a reason:

    {"id": "patch.0001", "by": "agent", "why": "...", "cell": [cx, cy], "verts": [[row, col, dz], ...]}

`row` counts from the cell's south edge and `col` from its west edge (0 to 32); `dz` is in game units added to the base's
height with the hills'. Then:

    tools/newworld/edit.sh ground --why "..." --cells <cx,cy>

It lays the row in its cell and the ring whose slopes it changes, with the paint, the mist and the walking mesh of those cells, and carries
what stands there up or down with it: the same trees, rocks and creatures, on the new ground. To take a change back, remove the row and edit the same cells: they return to what they were.

## The hills

The hills over the province are one added layer of height, never negative, lying on the base under the ground rows. They stand as made
(`newworld/sources/relief/kept.json` holds their heights' digest and what they were shaped round).

- **A hill is changed** by the thing that shapes it: of an unbuilt place its `world_x`, `world_y`, `footprint_radius_m`, `siting` and `on_water`; of
  a road its class, its two ends and its line; or its own form in `newworld/sources/relief/forms.jsonl`. Then
  `tools/newworld/edit.sh hills --cells <the hill's reach>` (its size and 200 m of join). Every height outside those cells stays.
- **A built place stands on the hills as they are.** It shapes its own ground by its `land.jsonl`, whose rows are changes to
  the ground beneath, so no vertex of its own cells or core moves for its being built, its size, or a road beside it.
- **First try it** (`--trial`): it prints how many cells move. The layer's check fails on a vertex under a built place or a step over the engine's.
- **The ground under a built place never moves**: `world-build`, section 4, `NOT ORDERED`.
- **A form reaching many regions** (`landforms.json`) is the owner's order alone, and the cells he means are named in the edit.
- **Its cover.** What stood there rides with the ground. A hill whose sides want cliffs, boulders or other plants asks for them:
  `--also flora-patch --also edits`, which lays the plants of those cells anew. The rules of its cover:
  1. The heights, slope, micro relief and habitat (`relief/read/`, with `cliff_face` where the slope calls for it) are worked out from the ground as
     it now stands. Every height reader opens them through `relief_read.path`, `lc` or `heightmap_of`.
  2. The plants: a row of `flora_patches.jsonl` with `steep_cover_deg` offers a cliff piece on every sample over that slope and a
     boulder on every third (on every sample of a face of `SMALL_FACE` samples or fewer).
  3. The paint (`tools/newworld/world/relief_paint.py`), by the base's painter. Every face over 45 degrees is dark rock alone (`rock`,
     `rock2`): the base's own rock mix carries `rock_grass`, a red-brown clay that reads as dirt on a steep face, so a rock count names only
     the bare rocks.
  4. The creatures of those cells, with `--also ecology-patch`, where the new ground no longer suits them.
- **Measuring the paint.** Read the final rows (`plugin/patch/tex/`, the base's `plugin/tex/` only where no patch row
  exists), decoded with the quadrant rows flipped to north-up; the base's rows show the base's ground.
- **What its cover must show:** the rock share on relief vertices over 45 degrees is at least the unchanged ground's own;
  grass-bearing paint there stays within the paint rule's bound (1 less the rock rule's share) but at the water's edge;
  every relief-made face over 45 degrees has a rock piece on it or a neighbour cell's within 4.5 m (315 units).

## The ground's textures

Every ground texture set names a real normal map; a source's set that names its colour texture there (BM&V's) takes the one that file gives
it. No quadrant is written with an alpha layer that weighs nothing anywhere: xLODGen bakes such a layer over the whole quadrant, a hard
square of its texture in the far terrain and on the map. `python -m tools.newworld.world.groundtex` checks both, and the grassless base under
roads (`world-roads`, The paint), on the written world file and with the places plugin.

## A thing laid by hand in the wilds

A thing outside any place and outside the plants' rules (a landmark's reward, its cover of the cell's own boulders and
shrubs, a bare top dressed as its neighbours) is a row of `newworld/sources/caches.jsonl`
([landmark rewards](../../../docs/design/landmark-rewards.md)), laid by `tools/newworld/edit.sh cache --cells <its cell>`
(`tools/newworld/caches.py`) into `refs/caches`, its form ids in idspace's `caches` range.

- Each reference carries the mesh the navmesh reads of it: a loose find none, a container its source's; a piece whose mesh
  the stack lacks is not laid.
- A container is a record of ours made by the writer from a marsh container's model, with the row's fixed goods, worth
  within the cell band's tier, nothing Nordic.
- `python -m tools.newworld.caches check` judges the laid rows; `caches readback` reads them back from the world file.
