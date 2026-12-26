---
name: world-base
description: The two changes of the new world that only the owner can order, in his own words - the province's base ground, water or paint changed, and the worldspace's origin moved (a relabel of a built world, proved on a copy, with its rehearsal). Use only when he has asked for one of them; every other change of the world is world-build's.
---

# The world's base and its origin

Neither is ever started by a finding, a check, a review or an agent's judgement: each waits for the owner's own words. Every
other change is an edit over the base that stands ([world-build](../world-build/SKILL.md)).

## A change of the base

The base is the province's relief, water, landcover and paint, with its first plants and creatures, held to
`newworld/sources/ground_base.json`. No command makes it again. Where the owner orders a change of it (a lake moved, a region's ground
another colour), it is made as every change is, over the cells he names:

1. **Ground** is a `ground` edit (`world-ground`), whatever its size. The ground of every built place stays as it is.
2. **Water, landcover or paint** gets a layer of its own over the base, with its tool, its row in the tables and its kind of edit
   (`world-build`, section 7), so the base's own files stay as they are and the new layer holds only the cells he named.
3. **The waterline and the water kinds** are shown to him on the Atlas as they would become before anything is laid. His water edits are pulled,
   never typed ([changes.md](../world-build/changes.md)).

## Moving the world's origin

The worldspace's origin is a whole, even number of cells from the map's own (`newworld/sources/world_origin.json`,
read by `tools/newworld/frame.py`). [The design](../../../docs/design/world-origin.md) lists every store and how it
moves. Moving the origin is a relabel of a built world, never a regeneration: every stored world position gains the
offset in units, every cell number gains the offset in cells, and nothing else changes. The writing after it writes
the world file. Seeds, identities, form ids and place ids read the map's frame, so nothing that names a thing
changes with the origin. The offset is the owner's call. It is the one change that touches every cell, and it changes none of them but in number.

1. **Prove it on today's data**, in a scratch folder: `python -m tools.newworld.origin prove DX DY --scratch <dir>
   --autosave out/places/autosave`. It checks the field rules against every store, the stages' outputs included,
   checks that each moved file is the old one moved and nothing else, and moves the copy back. `python -m
   tools.newworld.origin extent DX DY` says what lies within 64 cells after the move.
2. **Bring everything level first**: every lane landed, the owner's studio tabs closed and his notes actioned (his
   autosave moves with the rest), the main tree level with `origin/main`, no edit open, and every file written
   (`tools/newworld/edit.sh settled`). The move refuses otherwise.
3. **The move**, in the main tree, under the job guard: `python -m tools.newworld.origin move DX DY --autosave
   out/places/autosave --scratch <dir> --the-owner-said-go`. In one run it does the following. It checks the field
   rules. It moves every store: the origin, the base, the database, every stage's outputs, the held ground, the
   patches, the places and the studio's files. It proves each moved file against the old one, keeping a hard-linked
   copy of the old in `<dir>` for the proof. It pins the base again (`pin-base --moved-by`). It re-records every
   layer and step it moved, on that proof, with the offset and the old record beside the new. A failed proof stops
   the run before any record is written. The old stores are in `<dir>`, and `python -m tools.newworld.origin apply -DX -DY` moves the world back.
4. **Commit** by path in one commit: the origin, the moved sources, the places, the database tables and the pin.
5. **The walking mesh and the world file.** The walking mesh is the one layer the tool does not relabel: a place joins its own mesh to the
   world's edge for edge, so the mesh is laid at the new numbers by a `mesh` edit over every cell, part of his order. That edit then writes the
   world file.
6. **The places and the far view.** The places' files have moved with the world and nothing of them is laid again; their game files are written out
   with the new numbers and checked. The quests' spots come from the moved place files. The far view's files are named by cell: each is
   renamed by the offset where that offset is a whole number of its tiles ([world-lod](../world-lod/SKILL.md)). Republish the Atlas and the
   story explorer (`owner-pages`). The whole read-back passes last.
7. **Saves**: a save made before the move cannot be loaded into the moved world, and no tool converts one. The owner
   starts a new game.

**The rehearsal.** On the small world, build the block and copy `out/newworld-small` to `<before>`; then `python -m tools.newworld.origin move DX DY --small
--out out/newworld-small --db out/newworld-small/db --repo <a scratch copy of the tree> --scratch <dir>`, then
`tools/newworld/edit.sh small`. Then `python -m tools.newworld.origin compare <before> out/newworld-small DX DY`. Every file and every record of the world file must be the same or differ only by
the offset.
