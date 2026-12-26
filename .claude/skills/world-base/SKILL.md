---
name: world-base
description: The two changes of the new world that only the owner can order, in his own words - the province's ground made again as a new base, and the worldspace's origin moved (a relabel of a built world, proved on a copy, with its rehearsal). Use only when he has asked for one of them; every other change of the world is world-build's.
---

# The world's base and its origin

Neither is ever started by a finding, a check, a review or an agent's judgement: each waits for the owner's own words. Every
other change is a patch over the base that stands ([world-build](../world-build/SKILL.md), whose sections are named here by number).

## A new base

The base is made again only when the owner asks, in his own words, for the province's ground to be regenerated.
No finding, check, review or agent's judgement is that word. Then, and only then:

1. **Held ground.** Every folder under `newworld/places/` has a row in `newworld/sources/terrain_held.json` (`place-kit-ground`, The wilds round it): the
   terrain build it was seated on and its cells. A row added since the creatures were laid moves none of them: its place
   is not in that file's `country_laid`, which changes only when the owner has the creatures laid again; what stands on
   the place's ground goes by `remove` rows (`world-creatures`). Inside them the beds are that build's, sample for sample, and the
   land is that build's plus a lift that ramps from nothing at the old waterline.
2. **The terrain is tried first.** `tooling/job_guard.sh run nw-rebuild -- tools/newworld/rebuild.sh run
   --regenerate-the-provinces-ground-because-the-owner-asked --to needs` builds the terrain, runs `terrain check`
   (held ground exact, each water kind's waterline triangles over 45 degrees within Skyrim's share) and judges every
   place's needs. With `ARGONIA_TERRAIN_PROBE=<place>,<place>` set, the terrain build logs the ground at those places
   after each of its steps.
3. **The waterline** does not move without the owner: `water_kinds` fails when a kind's bodies or area leave the
   accepted classification (`newworld/sources/water_accepted.json`); show him the new classification on the Atlas,
   and only on his word run `python3 -m tools.newworld.water_kinds --accept`. The owner's water edits are pulled,
   never typed ([changes.md](../world-build/changes.md)).
4. **The whole run** with the same override. When it is green, it pins the new base itself
   (`newworld/sources/ground_base.json`): commit it by path with the run's other tracked files. Every built place
   is then brought level (world-build, section 7, step 4, and `python -m tools.places draft seating <place_id>` where the relief moved).

Without the override, `run --force` of a base stage, a second `rebuild.sh pin-base` and a run over a broken base
all refuse, naming the owner as the only one who can ask.

## Moving the world's origin

The worldspace's origin is a whole, even number of cells from the map's own (`newworld/sources/world_origin.json`,
read by `tools/newworld/frame.py`). [The design](../../../docs/design/world-origin.md) lists every store and how it
moves. Moving the origin is a relabel of a built world, never a regeneration: every stored world position gains the
offset in units, every cell number gains the offset in cells, and nothing else changes. The rebuild after it writes
the world file alone. Seeds, identities, form ids and place ids read the map's frame, so nothing that names a thing
changes with the origin. The offset is the owner's call.

1. **Prove it on today's data**, in a scratch folder: `python -m tools.newworld.origin prove DX DY --scratch <dir>
   --autosave out/places/autosave`. It checks the field rules against every store, the stages' outputs included,
   checks that each moved file is the old one moved and nothing else, and moves the copy back. `python -m
   tools.newworld.origin extent DX DY` says what lies within 64 cells after the move.
2. **Bring everything level first**: every lane landed, the owner's studio tabs closed and his notes actioned (his
   autosave moves with the rest), the main tree level with `origin/main`, and the world rebuilt so that `plan` shows
   every stage current. The move refuses a stage that is not current, so the rebuild that brings the world level
   always comes before the move, never after it.
3. **The move**, in the main tree, under the job guard: `python -m tools.newworld.origin move DX DY --autosave
   out/places/autosave --scratch <dir> --the-owner-said-go`. In one run it does the following. It checks the field
   rules. It moves every store: the origin, the base, the database, every stage's outputs, the held ground, the
   patches, the places and the studio's files. It proves each moved file against the old one, keeping a hard-linked
   copy of the old in `<dir>` for the proof. It pins the base again (`pin-base --moved-by`). It re-records every
   stage whose outputs it moved, on that proof, with the offset and the old key in the record. A failed proof stops
   the run before any record is written. The old stores are in `<dir>`, and `python -m tools.newworld.origin apply -DX -DY` moves the world back.
4. **Commit** by path in one commit: the origin, the moved sources, the places, the database tables and the pin.
5. **The navmesh and the world file** (world-build, section 5): `plan` shows only `navmesh`, `esm`, `readback` and `upload`
   stale. The navmesh is remade at the new origin, never moved: a place's build joins its own mesh to the world's
   edge for edge, which needs the world's mesh to be the one the navmesh tool makes at those numbers. Run them under
   the job guard.
6. **The places, the LOD, the read-back** (world-build, section 7, steps 2 to 6). Republish the Atlas
   (`owner-pages`). Extract every built
   place's ground bundle again from the moved world file, then build and check the place; its files have already
   moved, so nothing is re-laid. Seed the quests again; their spots come from the moved place files. Make the LOD
   again whole on the play machine: its steps key on the world file's records, so all of them are stale. Republish
   the story explorer.
7. **Saves**: a save made before the move cannot be loaded into the moved world, and no tool converts one. The owner
   starts a new game.

**The rehearsal.** On the small world, build the block and copy `out/newworld-small` to `<before>`; then `python -m tools.newworld.origin move DX DY --small
--out out/newworld-small --db out/newworld-small/db --repo <a scratch copy of the tree> --scratch <dir>`, then
`rebuild.sh small run` (only `navmesh`, `esm` and `readback` run). Then `python -m tools.newworld.origin compare <before> out/newworld-small DX DY`. Every file and every record of the world file must be the same or differ only by
the offset.
