---
name: world-plants
description: The new world's trees, plants, rocks and road dressing changed by local patches over the fixed base - cells placed again by the placer's rules, a changed rule or dressing carried onto the base, one placed tree moved at a place, the seat of a kind of tree, and plants that grow in water posed by its surface. Use when a wild plant stands wrong, floats, sinks or is missing, when a placement rule or a flora set changes, or when a place's edge needs its country back; world-build runs the stages.
---

# The world's plants

One of the patches over the fixed base that [world-build](../world-build/SKILL.md) runs (its sections 1, 2 and 5 hold here). What each change
makes stale, and how one placed thing is edited by hand, is [changes.md](../world-build/changes.md), What dresses the ground. The plants a
place sets itself are `place-grounds`' and, for a kit's own pots and beds, `place-kit-intake`'s.

## Cells placed again

The plants follow a changed placement rule only where a row of `newworld/sources/flora_patches.jsonl` names the cells:

    {"cells": [[cx, cy], ...], "why": "...", "by": "..."}

The `flora-patch` stage (`tools/newworld/place/patch.py`) places those cells' natural things again by the placer's rules, keeps
their road dressing, keeps the identity and form id of every thing that lands where the base had it, and copies every other row of
the base to the byte into `out/newworld/plugin/patch/flora`, which the `edits` stage reads.

- With no rows the patched placement is the base byte for byte, and so is every output after it: a change to the placer's code
  alone moves no plant.
- Each stratum of a cell (region, habitat, shore, verge or open ground) and each candidate thing draws from a random stream of
  its own (`place.stream`), so a rule that changes one kind in one cell moves nothing else.
- Before it writes, the stage prints each patched cell's count of things kept, added and removed;
  `python -m tools.newworld.place patch plan` prints the same without writing.
- A row names the province's cells; a world that holds only some of them (the small world's block) places those it holds
  (`patch.holds`). A new or changed row lands only after `tools/newworld/rebuild.sh small` has run green in the lane.
- A row with `open` (made by `python -m tools.newworld.place.openpad <places>`: `place-kit-ground`, The country up to the walls)
  lifts a place's bare circle where the place is not: a mask and the stands' canopy per cell, all the stage needs, so no plant
  waits on a place's files.
- The relief layer's row is `world-ground`'s.

**A new op.** The later stages know the rows changed only by the manifest's `shard_sha256` (`PATCHED` in `rebuild.py`), so every
path of `patch.apply` that writes a row, a fence turn or a verge plant alone among them, ends in `patch.seal`, which hashes the
shards as written. A new op that writes rows does the same, and its stage's `reads` list every module its code runs (`patch.py`,
`seat.py`, `hollow.py`).

## Road dressing

A change to how road dressing is laid is made twice in one commit: in the placer, and as a row with an `op` that carries it onto
the base's dressing in the cells it names:

- `road-fence-turn`: every road fence laid along its road. The check fails while under 90% of road fences lie end to end with
  their nearest piece. Before a turn rule is written, the piece's long axis is read from its bounds and the turn from the
  convention (Skyrim turns z clockwise from above: +x goes to (cos rz, -sin rz); `place.fence_rz`).
- `road-verge` (this row's op, not the stage of that name): the verge's shrubs and flowers, from the bases each cell grows, clear of fences and signposts, each then seated by step 7 of the placer (the docstring of
  `tools/newworld/place/place.py`) from its own mesh as its base's natural class, an understorey shrub by its trunk's foot ring, as the read-back judges it. The
  check fails on any verge plant the seat audit faults (`patch.verge_seat_faults`).

The edges of the Imperial roads are `world-roads`' (The verge).

## A world plant moved at a place

A tree or plant the world placed is moved at a place by the place, never by the world: the place clears the world's
placement there (`clear.jsonl`, `veg.clear`) and carries the same base as its own row at the new pose (`world: {base, pos}` naming
where the world had it). A rebuild of the world keeps placing the tree there and the place keeps clearing it, so the move is never
undone.

## How deep a tree stands

A tree's depth is set by how the placer seats its kind (step 7, `audit.seat`, from the base's own mesh): a trunk tree stands with
its foot ring at the ground; a canopy tree whose trunk is closed all round above root arches or buttresses stands with the
trunk's base there (the lowest level where every sector of the cross-section holds surface, `audit._trunk`), the arches below it
going into the ground.

- A depth the owner corrects on trees of one such type is a change to that rule, read from the mesh's real triangles and proved by
  a before and after table of the seat of every base placed (only bases with real roots move).
- The sink window is the seat only of a kind step 7 leaves to it (the "low" measure: plants without a trunk).
  `python -m tools.places tree_rules` lists his sent tree notes by type with the window each would set and how many placed trees
  the next rebuild reseats; `--apply` sets `flora_base` `sink_lo_m`, `sink_hi_m` and `sink_m`.
- Neither reaches the world except in the cells a `flora_patches.jsonl` row names, so a rule or window change comes with the row
  naming the cells that hold the changed bases.

## Plants that grow in water

A plant that grows in water is posed by the water's surface as well as by its bed: one `water` row a flora family in
`newworld/sources/placed_edits.jsonl`, laid by the `edits` stage (`tools/newworld/place/surface.py`):

    {"op": "water", "family": <flora_family id>, "to": {"pose": "under" | "on"}, ...}

- `under`: a weed scaled down until its mesh's highest point lies below the surface at its own depth.
- `on`: a pad with its pivot on the surface.
- No row: a plant its maker lets break the surface (kelp, reeds).

The placer sets a plant's height and size from the bed alone. So when a flora set gains a water plant, read its mesh's height at the
scales its maker placed it (its share out of the water, its pivot against the surface) and compare with ours over the depths our
beds give; where its maker keeps it under or on the water, its family gets its row in the same commit. The stage's check fails on
any plant of a named family off its pose, and the read-back judges a pad by the surface, never by the bed.
