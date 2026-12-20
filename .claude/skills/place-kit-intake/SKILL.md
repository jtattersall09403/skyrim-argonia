---
name: place-kit-intake
description: Take a place built whole by the owner's city kit (jtattersall09403/codex-city-kit-builder) into our world - rebuild the kit at its commit and check its counts, take its models, bases, placements and interiors in as statics, doors, refs and rooms of ours, patch our ground under it with the kit's own terrain tool, pair its doors, and match our records to what is built. Use for the first draft of a kit-built place (Gideon, Castle Giovesse, Gideon South Watch) and whenever the kit's commit changes; place-system routes here in place of place-source, place-site and place-adapt.
---

# Taking in a kit-built place

A kit-built place is built whole off the game by the owner's city kit and is barely adapted: its buildings, walls,
roads, bridges, lamps, door leaves and interiors are what the owner wants. This skill puts it into our world as built.
It owns the kit-built place's steps from the kit's commit to place files that build; from there the place takes the
same skills as any other (`place-system`, from step 3a). Decision 0043; the design is
`docs/design/kit-built-places.md`.

Never re-score, re-render or re-design what the kit built, never combine its survey-frame output with its project
output, and never apply its transform twice: use only `work/<City>/ProjectDraft`, at our coordinates already.

## 1. Rebuild the kit

1. Clone the kit's branch beside the main checkout (`/home/ubuntu/codex-city-kit-builder`, never inside the repo)
   and read its `docs/handover.md` (the commit, the commands, the expected counts), `docs/argonia.md`,
   `docs/terrain-delta.md`, `docs/performance.md` and the site's own docs.
2. Tools: Python 3.12 in the kit's `.venv` (`pip install -r requirements.txt`), Blender 4.3 (the release tarball under
   `~/.local/opt`, linked as `~/.local/bin/blender`), ImageMagick 6 and g++. Install everything before the first long
   step, never during one: a system package upgrade under a running Python breaks its standard library mid-run.
3. Link `work/project` to the worktree whose records the kit reads.
4. Run the steps one at a time under `tooling/job_guard.sh`, each through the admission with no world
   (`python3 ~/.argonia/lib/heavy_lock/heavy_lock.py run --world none --declare <GB> -- ...`, so a world rebuild does
   not hold it), each leaving a done marker so a rerun starts at the first step not done: `assets`, `build`,
   `interiors`, `review`, the pack budget, `transfer`. On a fresh work folder the interiors step comes before review:
   review reads `survey/interiors.json`, which the interiors step writes. Measured on the build machine (4 cores):
   build 73 min at 2.5 GB, interiors 29 min at 4.7 GB, review 64 min at 8.9 GB, pack 3.5 min at 1.7 GB, transfer
   29 min at 3.4 GB.
5. Compare `work/<City>/Review/transfer.json`'s `project` counts with the handover's "Expected counts" (placements,
   NIFs, DDS, journeys on both streams, door slots). A failure or a count that differs stops the intake: report it to
   the lead with the file and the numbers. Report any change, since the kit's checked commit, of our place anchors
   (`world_x`, `world_y` in `newworld/story/data/db/place.jsonl`).

## 2. Models and bases

1. `python -m tools.places.kit_intake data <ProjectDraft> --namespace <ns>` copies the kit's models and textures to
   `~/.argonia/derived/argonia-<ns>/` (decision 0014: made on the machine, never committed; the asset resolver and
   the deploy read every derived folder).
2. `python -m tools.places.kit_intake statics <ProjectDraft> --namespace <ns>` writes one row a model to
   `newworld/sources/own/kit_statics.json`: key `ArgoniaOwn.esp:0E....`, model, bounds, signature. A key once given is
   never given to another model, so a rerun after a kit rebuild keeps every id. The build writes a STAT row as a
   static of ours and a DOOR row as a door of ours over the kit's leaf, with the sounds and name of Skyrim's Imperial
   "Wooden Door" (`own_bases.KIT_DOOR_COPY`, as the load order's winner has it).
3. Measure the collision before the refs go in: read every near model with `tools.navmesh.nif.collision` and list
   the models with none. Walls, stairs, bridges, quays and floors carry it; roofs, chimneys, creepers, drains and
   paving laid on the ground need none (the walk over paving is the ground under it). A wall or floor without
   collision is a kit fault for the lead, with its model's name.

## 3. Placements

Each place takes the kit sections the kit's own staging gives it (its `stage.py`: `Giovesse*` to Giovesse, `Watch*`
to South Watch, the rest to the city); `python -m tools.places.kit_intake sections <ProjectDraft>` lists them with
their counts.

`python -m tools.places.kit_intake refs <ProjectDraft> <place> --sections <prefix>... [--exclude <prefix>...]` writes
the place's `spaces/exterior/refs.jsonl`: an id minted from the kit's own identity (stable across rebuilds), the kit
key's base, the staged pose as it stands, seated `free` (the ground is patched to the kit's heights, never the kit
to the ground). `place.json` holds `source_id: "kit.<place>"`, `kind: "kit"` and `kit` (repo, branch, commit,
namespace, sections), and the place has empty `people`, `paths`, `clear` and `ledger` files from the start.

Before the first plan, extract the place's ground bundle wide enough for its land rows
(`python -m tools.places extract --ground <place> --radius-m <m>`: the farthest land cell's corner from the pin). The
source bundle `src.kit.<place>` is then made on demand by the tools that read it, from the kit table and that ground
(`kit_intake.ensure_bundle`, the studio page among them); nothing is extracted for it.

Every row keeps its `kit` field: by it the checks take the kit's pieces as built. Two pieces the kit placed together
(ivy on a wall, a stair cheek in its flight) are never an overlap, and a door with a kit `slot` stands as the kit
hung it in its building. A piece of ours laid into a kit piece is still judged, so never copy a `kit` field onto a
row you add.

## 4. Interiors

The kit's rooms are not in `ProjectDraft`: each is exported as a game folder from `work/<City>`,
`python src/roomset.py RoomBuild-<tag> --export $PWD/RoomDraft-<tag> --only <Shell>...` (both folders new). Then

`python -m tools.places.kit_intake room <RoomDraft-<tag>/<Shell>> <place> <space> --door <our exterior door id>
--name "<the room's name>" --copy-of <source_id>/<cell edid>`

writes the room as an empty copy of the header cell (its lighting template, sound and flags; `cut: {empty: true}`),
every kit piece a row in the room's frame, and the room's door paired with the exterior door both ways, the arrival
where the kit set it. The exterior door is the one whose kit slot (`interactions.json` `slot`) the room's
`room.json` names. Choose the header cell by what the room is, from a Skyrim.esm cell whose editor id is read from the
plugin first (a name that is not there fails the plan): an Imperial cellar, gaol or hold `AbandonedPrison01` or
`RiftenRatway01`, a home `WhiterunAmrensHouse`, an inn `WhiterunBanneredMare`, a shop or smithy the Whiterun one of
its trade, a temple `MarkarthTempleofDibella` or `SolitudeTempleoftheDivines`, a hall of rule
`WindhelmPalaceoftheKings` or `SolitudeCastleDour`. A kit place's rooms are taken in by one loop over
`work/<City>/atlas/rooms/*/room.json`, each room's door found by its slot's kit id among the places' exterior rows.

The kit's `reserves` (a bed, a chest, a seat, a sentry's or a follower's spot, a cell's gate) and `lights` in
`room.json` are the kit's spots for things of ours; they make nothing by themselves. `python -m tools.places.kit_intake
spots <room dir>` lists a room's spots, read only: each role, where the thing's underside stands (the kit's reserve
height is an underside, never an origin), its turn and its extent. Each spot is filled by hand, one thing at a time,
by `place-dressing` (beds, chests, seats), `place-stock` (what is in them), `place-light` and `place-story`, as any
room of ours is furnished. Every door, hatch and gate leaf the kit built (its DOOR rows and their slots) is the
kit's, never placed, moved, swapped or fitted by us, and an opening it left without a leaf stays as built
(`place-doors`, rule 3).

## 5. The ground

1. The ground is the one the kit's pieces stand on: `ProjectDraft/LAND.npz`, the kit's staged LAND (the city's
   heights `z` on the world's 128-unit samples, `x` and `y` world units, row zero north, and a blend `weight`). Each
   vertex's change is `w * z + (1 - w) * ours - ours`, where `ours` is the height of our live ground
   (`tools.newworld.world.relief_read.path(out, "heightmap")`, never the base heightmap), rounded to the 8-unit step.
   The kit's `tools/terrain_delta.py` and its `terrain-applied.npz` are its estimate of the smallest patch, not the
   ground its pieces were seated on. Measured at South Watch's 19 kit pieces: on LAND.npz no foot stands above the
   ground (the apron's meets it within 1 unit); on terrain-applied the apron floats 180 units, the drum 83 and two
   seats 36 and 110. The two files differ by a median of 107 units at South Watch's kit vertices, and by up to 801.
2. Test the ground before writing it. At the feet of the place's kit pieces (their lowest geometry, not their
   boxes), the ground meets each foot or stands over it, and no foot is left in the air.
3. `python -m tools.places.kit_ground <npz> --pin <place> X Y ... --write [--only <place>...]` gives each cell the
   patch reaches to the one place whose pin is nearest its middle and writes its `land.jsonl` rows `by: "kit"`. It
   reads an npz of `X`, `Y` (world units) and `applied` (metres), so LAND.npz's change goes in as that. A vertex on
   the edge of two cells is written in both with one change. The province's base is never touched.

4. The kit's ground paint (`ProjectDraft/ground-intent.json`, textures by editor id) goes to each place's
   `paint.jsonl` by `kit_intake.paint_rows`: each stroke to the place nearest its middle, each editor id resolved to the
   land texture key of the same id in the world (`ANW_Ground_<id>` is `ltex:<id>` in
   `newworld/sources/world_formids.json`: the kit's earth track is our `earth_track`, gravel track our `gravel_track`),
   whether or not the place's ground bundle lists it yet (the studio's land table holds every world ground material,
   `tools/places/assets/land.world_ltex`, and the draft check refuses a paint key that table lacks); only an id the
   world lacks takes our nearest, chosen by its look against the kit's draft. Then read the painted road cold, from
   above and from eye height beside it with both edges in frame: a track that reads as the ground round it, or as a
   coloured wash, is wrong. Judge it by difference: the same stand with the stroke and without it (a raised view from
   beside the road and one at eye height 6 to 8 m off it, a large structure as the subject so the capture passes). On
   marsh the world's track textures (`mud_track`, `gravel_track`, `verge`) are as dark as the ground and vanish; the
   kit's earth track narrowed to about 5 m with a crisp edge (softness 0.15) reads as a worn track with the marsh's
   own grassed ground either side.
5. The draft check bounds `by: "kit"` rows by the kit's own cap (`place.kit.ground_cap`, else 20 m) and lets them
   cross the waterline, since the kit lays its quays and canals by design.
6. Read the patch's edges with the neighbour places' land rows loaded (each place's studio shows only its own rows,
   so a neighbour's kit cell looks unpatched there: a false cliff). Every vertex has one value in every cell and
   every place that writes it; the draft check (`tools.places.draft.landshare`) refuses two. Where two kit places
   disagree, LAND.npz's value (step 1) wins. Each place's own agent writes it in that place's rows.
7. Where the patch still ends in a dry cliff against the world's ground, feather it in rows of the place's own,
   marked `feather_of: "kit-edge"` and `by: "agent"`. Write them only in cells no other place holds, within 12
   vertices of the kit's edge, and never across the waterline (a vertex that would cross stops a step short of the
   water on its own side). Each vertex takes, at most, its nearest edge vertex's own change falling linearly to
   nothing 13 vertices away, in the same direction. No step between neighbours may exceed 1,000 units, the most a
   LAND record's 127 height steps hold; a feather vertex that would make one is moved toward zero until it fits. A kit vertex copied into a cell of the place
   takes the kit's value exactly. The draft check holds feather rows to exactly this and every other row to the
   plain patch bound. A cliff that remains is the world's own (the ground round it is as steep) or a bank at the
   water's edge; report it with its measure.

## 6. Records to what is built

Read the kit's own list of differences (its site docs) and our records of each place; where they disagree, the
record changes to what is built and says so where the record is (`docs/design/consistency.md`). A pin moves only to
stand on what is built, by its measured distance, with its reason.

## 7. What the kit built for its services

`python -m tools.places kit_services table <place> --draft <ProjectDraft>` writes the place's `kit_services.json`
and prints it: one row per kit building or outdoor piece with its door slots, its reserved spots by role (a smith's,
a weaver's, a seat, a strongbox), its outdoor stations (moored boats, rafts and canoes for boat travel, stalls,
pitches, carts and coach stops) and the signs and banners the kit hung on it; then every kit sign with its pose.
Read it with the building names before the cast is designed (`place-design`, The cast, which also needs the
place's call of who runs it and its `the_state` entries first): it is the place's list of services, each staffed,
and its things are given out by `place-design`, Built things first (an empty pitch is made up from the kit's own
pieces there); a travel server stands at the boat or stop the kit built. The kit's signs are kept as it
placed them (`place-signs`, A kit-built place's signs), and the draft check `kitsigns` judges them against this file.
Make it again whenever the kit's commit changes.

## 8. Findings on what the kit built

A check's finding that comes from the kit as it was built (a hatch named in camel case, a hostile band's sentry with
no bed or patrol, a place with no source of its own) is settled once by a rule in the check that knows the kit's
case, with its test, never accepted row by row; the kit place's source bundle (`src.kit.<place>`) is made from the
kit table and the place's ground on demand, so every tool reads a kit place as it reads a carried one.

## Tested on

`python3 -m pytest tools/tests/test_kit_intake.py tools/tests/test_kit_services.py`; then the place's build and `draft check` (`place-check`).
