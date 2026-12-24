# Kit-built places: design note (lane gideon, #131 items 32 and 34)

A kit-built place is one built whole off the game by the owner's city kit (`jtattersall09403/codex-city-kit-builder`),
then put into our world through our own place pipeline. The Opus 5.6 kit agents may change any kit (decision 0043);
a change is made there, never on our copy, and taken in again. Gideon, Castle Giovesse and Gideon South Watch are the first.
This note is the plan; the kit-built skills are written from it step by step as each step is proven.

## Where each kit output enters our pipeline

| Kit output (`work/Gideon/ProjectDraft`) | Enters as |
|---|---|
| `Data/meshes/Argonia/Gideon/*.nif`, `Data/textures/Argonia/Gideon/*.dds` | Made files under `~/.argonia/derived/argonia-gideon/` (decision 0014: generated on the machine, never committed). `tools/places/assets/resolve.py` already reads every derived folder, so the studio and the build find them; `places_deploy.sh` sends the folder as it sends the banners. |
| `bases.json` | One STAT base of ours a model: rows of `newworld/sources/own/kit_statics/<namespace>.json` (`ArgoniaOwn.esp:<key>` -> model, bounds), read by `own_bases.py` as the pack statics are; the build writes each as a `modelstatic` record under the place's own form ids. |
| `refs/cy*.jsonl`, `placements.json` | Place refs in `newworld/places/<place>/place.json`, our minted ids (`<place>.<ulid>`), split by which of the three places' footprint holds them. |
| `interactions.json` | DOOR refs: load doors paired to the kit's interiors by place-doors' pair rows; the four `swing` rows as same-cell door refs, default open. |
| `reservations.json` | Reserved spots in the place files (no object made); Part C's agents fill them. |
| `LAND.npz` + `tools/terrain_delta.py` on our real ground | `land.jsonl` rows (`dz` per vertex, `by: "kit"`) of each place: the place layer's own ground patch, never the province's base. |
| `ground-intent.json` via `src/paint_ground.py` against our LTEX catalogue | `paint.jsonl` rows. |
| `LOD/` + `lod.json` | `tools/newworld/world/lod_models.json` own-LOD rows; the LOD meshes in the derived folder; built at the very end by `world-lod`. |
| `Review/lamps.json` | Light refs on the lamps (radius, shadow), by place-light. |
| `survey/interiors.json`, `atlas/rooms` (the kit's matched interiors) | Interior cells of the place: each room's shell and pieces as the cell's refs, its arrival marker and its pair with the exterior door, by place-rooms' cell rows; proven on South Watch's one interior first. |
| Collision | Measured before bulk ingest: each kit NIF's bhkCollisionObject read by our NIF reader; our navmesh builder and `reach` read that collision. |
| Navmesh | The build's generated navmesh, hand-finished at the arena west slot and the wicket doors. |

## Form ids

Every record and ref through the place allocator (`tools/places/formids.py`): base records under the place's ids
(`stat:own:<key>`), refs under their minted keys. Nothing existing is renumbered; the three places are new, so no save
holds any of their ids.

## The ground

The live ground is `out/newworld/relief/read/heightmap.npy` (relief layer on), not the base heightmap the kit's
docs name; the window is cut from it. The patch is the tool's `required` footprint plus its skirt, as dz rows.

## The skill system

The place skills as they stand are copied to `docs/archive/place-skills-carried-source/` (not loaded). `place-system`
routes two kinds of first draft: the kit-built place (new skill `place-kit-intake`: rebuild, check counts, ingest,
ground, doors, navmesh) and the carried source place (`place-plan`, `place-source`, `place-site`, `place-adapt` as
now). From doors onward both share the same skills (doors, streets, people, story, light, dressing, stock, check, walk).

## Order

The whole chain is proven on South Watch first, end to end (refs, a door pair, ground patch, paint, navmesh, draft
check, a studio look read by an inspector), then Giovesse and Gideon.

## Memory

A whole kit rebuild, made once at a place's first intake, runs alone, step by step under `heavy` with each step's peak measured (`~/.argonia/scratch/gideon/chain.sh`).

## Open calls, leaning

1. Giovesse pin: move by (15.08, 1.40) m to the built castle (a slight move of an unbuilt place, no road under it).
2. Gideon on_water: measured at the pin after the ground patch; drop if the pin stands on the patched island.
3. South Watch and Giovesse records: rewritten to what is built (kit's `south-watch.md` table).
4. East Bridge: accepted unless the real river line measured by `terrain_delta.py` needs a longer span.
