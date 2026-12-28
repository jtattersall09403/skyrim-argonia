---
name: place-kit-ground
description: Our ground under and round a kit-built place - the kit's heights blended in as rows of land, yards and paving set right, banks, road ends and spikes cured, its ground paint without grass through the paving, its road joined to the world's, the wild animals and plants off its cells, and the country brought back up to its walls. Use after a kit's outside is placed or moved, when land stands through paving or before a wall, a shore is a cliff, a road ends in the air, grass grows in a street, or a city stands in a bare circle.
---

# The ground under a kit-built place

Part of step 2a of the place path ([place-system](../place-system/SKILL.md)), once the kit's pieces are placed
(`place-kit-intake`, Placements). The kit's ground is written only where the kit's own patch reaches, with the kit's heights there,
falling to our untouched ground inside that patch; outside it not one vertex changes, and the province's base is never touched. Places whose
ground meets (Gideon, Castle Giovesse, South Watch) read one grid, so one formula gives every place the same value at a shared vertex.

## The order

Each tool below takes all the places whose ground meets in one run (`<places>`: `place[,place]`; `kit_ground` takes a `--pin` a place instead). Without `--write` it is its own
check, and its section says what clean reads as. Run them in this order for a place being made. For a piece that has moved or changed since,
run a step only where its check, without `--write`, finds something at that piece: read the rows it would write, and that they lie there.

| # | Step | Command | Section |
|---|---|---|---|
| 1 | Compare, then lay the kit's heights | `kit_ground --write`, `seat` | The heights |
| 2 | No yard lies in a hollow; yards, lanes and squares lie under their paving | `kit_land --level`, then `kit_land --write` | The yards |
| 3 | No road ends in the air | `kit_ends --write` | Edges and ends |
| 4 | No land stands in teeth before a wall | `kit_spikes --write` | Edges and ends |
| 5 | Every shore is a bank | `kit_banks --shore --write`, `kit_banks --write`, then its check | Banks |
| 6 | The paint, bare under paving | `paint_rows`, `draft bare`, `ground-paint` | The paint |
| 7 | The kit's road meets the world's | rows, `ends.jsonl` | The road to the world's |
| 8 | The ground held; wild animals and plants off the place's cells; the kit's plants on the new ground; the country up to the walls | the `terrain_held.json` row, `patch lane --over`, `kit_plants --ground`, `openpad` | The wilds round it |
| 9 | The place's edit, which makes the ground and the walking mesh of the cells that changed | `place-change`, Making the change into what is built | |

Steps 1 to 5 come before the walking mesh. After a change of the ground later than step 8, the plants that stood on that ground are looked at (step 8).

## The heights

    python -m tools.places.kit_ground [<Delta>/terrain-applied.npz] --land <ProjectDraft>/LAND.npz
        --pin <place> X Y [--pin <place> X Y ...] --feet-of <place> [<place> ...] [--band N] [--feet <file.json>] [--write]

`X Y` is the place's pin in world units; without `--feet-of` no foot is read; a light kit has no `terrain-applied.npz`.

**What is read.**

- `ProjectDraft/LAND.npz`: `z` and a blend `weight` on the world's 128-unit samples, `x` and `y` world units, row zero north, one
  file for every kit place. The kit's pieces stand on these heights, so they are the body of the patch, blended by the weight;
  on `Delta/terrain-applied.npz` the aprons float.
- The region: the vertices where `Delta/terrain-applied.npz` (the kit's `tools/terrain_delta.py`: the required footprint and its
  skirt) changes the ground by at least one 8-unit step. LAND.npz's weight is 1 far past it, so LAND is never laid wherever its weight is 1. A light kit's LAND.npz is a fine grid with no weight, and
  `heights.json` beside it is the ground it was drawn on: the region is where the two differ (`fine_change`), never where LAND differs
  from our live ground.

**Compare first**, corner to corner, the heights of LAND.npz (`numpy.load`) with our live ground, and run the command without `--write` to read what it would change: a kit drawn on an older ground lacks a hill or a bank of ours, and its
road can end in one. The patch falls from the kit's feet to our ground (`--band` widens the fall where it would be steep), and a road
that ends short is carried on by `--feet <file.json>`, a list of grid vertices `[gx, gy]` along a line the heights show is easy.

**What the tool computes** (`tools.places.kit_ground`):

1. The feet (`grounded_feet`): the corners of every 128-unit square holding a cell of a kit piece's underside (the footing check's
   per-model field, `shape.posed`) that stands within 200 units of LAND's height there, so a terrace's or a house's whole footprint
   and not a deck, a wall top or a pile in water. All the kit places' pieces go together. It is
   the footprint's corners and not only its leg points, or the ground falls away under a terrace and what stands on it sinks off the
   walking mesh.
2. The change (`land_change`): LAND's height blended by its weight, `w * z + (1 - w) * ours`, at the feet, falling linearly to our
   untouched ground over 8 vertices from the nearest foot, rounded to the 8-unit step. `ours` is the world file's ground with its road
   beds in it (`tools.navmesh.world.Land.finished()`): the build lays our rows over that file, so a height read before the road beds
   were laid (`Land.heights()`) leaves a hill or a hollow wherever a road crosses.
3. The faces (`faces`). On the top edge of a raised piece (a podium, a quay, a terrace whose wall runs down to the ground below) a
   foot whose LAND stands more than 128 units (`FACE`) over a grid neighbour's takes the lowest of those neighbours' heights, so the raised ground stays inside the wall. The top's
   height at the face's vertex would slope out past the face across the 128-unit step and stand in front of the wall as spikes. A
   slope gentler than that keeps LAND's height at every foot, and so does a dyke (`dykes`): the kit's bank of earth between two growing
   beds (paddies, soil beds), which no piece covers. Lowered, it leaves the upper bed's edge in the air over the lower one.

**Whose cell.** `python -m tools.places.kit_ground` gives each cell to the one place whose kit rows already hold it, else to the
place whose pin is nearest its middle (a cell that has been given stays its holder's, whatever pin is set or moved). A
vertex on the edge of two cells is written in both with its one value; no other place writes in a cell it does not hold. A cell that
a kit place outside the run holds is left to it, our edge takes its heights there, and the run prints each such cell. Where a
piece of ours stands in one, the cell becomes ours before anything is furnished: its holder's rows there leave its `land.jsonl` and
enter ours as they are, `by: agent` with `why` `landshare.MOVED`, in one commit, and our own change is laid over them. That settles
whose land a cell is. Which place's name a cell carries in the game is worked out apart from it: of two places that share a cell, the one
with more doors into its rooms there, so that a way out and the room behind it read their own place, and with as many the nearer
(`mapdata.place_locations`).

**Write.** `--write` writes into each place's `land.jsonl` only the kit rows whose vertices change (rewritten where they stand, a
new cell appended, a cell gone dropped); every other line stays byte for byte, and it prints the count per place. Then
`python -m tools.places seat <place>` for each place whose rows changed, so what stands on the moved ground keeps its seat rule, and
`tooling/check_my_place.sh <place>` for each; a thing that dropped far was dressing ground that is gone, and is looked at and moved or
deleted by the place's agent.

**Feet over water.** At the feet of every kit piece the ground meets the foot or stands over it. A foot that stands clear of a bed under the
water is met by stone, never by raised ground, which would turn the water's edge dry: a course of the kit's own long blocks
(Gideon's `ARGGidProcessionSeat`, 406 by 84 by 47 units) along the wall's outer foot, its top 3 units into the foot, course under
course until the lowest lies in the bed, every top under the water, so the look from the bank is unchanged. Each block is a row of the
place's `refs.jsonl` with its `why`, looked at from the bed (`at x,y --stand x,y --eye --plain --height -20`).

**Round a Hist's pool.** The `sap` stage digs no cell that the kit's patch writes, so shape the bowl in rows of your own
(`by: "agent"`) after the heights: the floor under the sheet, the bank over it at every point of the sheet's outline, raised where the
land falls away; then the eggs, nests and plants go on the new ground (`place-grounds`). The test is the sheet's outline against the land, no point
of it in the open, and a still from the low side.

## What the ground rows may not do

- **No step over 1,016 units** between two vertices: the game's land record holds no more, and one steeper stops the build of every
  place beside it. A drop that deep is graded over more vertices. The ground tools stay inside it and refuse to write past it; after
  ground written any other way, `python -m tools.places draft check <place> --only land` finds none.
- **No vertex across the water.** The tools refuse to write a row that newly takes a vertex across the waterline, by the draft
  check's own rule (`kit_land.crossings`), which adds up every row on the vertex. A run that stops there prints the vertices: change
  the ground beside them, never the rule. The rule lets `by: "kit"` rows cross, since the kit lays its quays and canals by design;
  `kit_banks` and `kit_land` rows may take ground raised out of the province's water back under it, and `kit_ends` rows may stand
  where they raised water at a road's end.
- **One value a vertex.** The draft check (`tools.places.draft.landshare`) refuses a vertex with two values, within a place or between
  neighbouring places, a cell written by two places, and any separate easing row (`feather_of`): the fall to our ground is part of
  the kit's rows. It bounds `by: "kit"` rows by the kit's own cap (`place.kit.ground_cap`, else 20 m, 1,400 units).
- Read a patch's edges with the neighbour places' rows loaded: each place's studio shows only its own rows, and a neighbour's kit
  cell looks unpatched there.

## The yards

1. **Say the paving.** A new kit's paving is first a row of `OF_KIT` in `tools/places/kit_land.py` (each court, quay, road and gate floor by
   name): the run refuses a kit without one.
2. **No walled yard lies in a hollow.** The patch gives the kit's heights at its pieces' feet and falls to our ground between them. Look down
  each open yard; where ours lies under the kit's, `python -m tools.places.kit_land <places> --level <two corners> --land
  <ProjectDraft>/LAND.npz --write` raises it before anything is furnished there. Then walk the main way through each court in pictures (`look
  <place> walk <gate> <gate>`): the paving runs unbroken from gate to gate.
3. **No land stands over the paving.** `python -m tools.places.kit_land <places> --write` lowers the land under every yard, lane and square to
  lie just under it; clean is nought points. Where the province's ground is dry it lowers the land no further than the water, so paving
  less than 4 units above the water stays counted, and the run says so: that spot goes to the kit agents, for the kit's own ground to be
  dug under it, and the heights of that spot are taken from it.

## Edges and ends

- **No road ends in the air.** `python -m tools.places.kit_ends <places> --land <ProjectDraft>/LAND.npz --write` finds paving on
  the rim of the kit's patch, where its ground gives way to ours, that stands over 40 units above the land with no wall between, and raises
  the land to it with a fall of 28 in 100 on every open side, as far as the water's edge, so the city's roads run out onto the
  country. Clean is none printed. A road that ends over water needs a landing or a bridge of the kit's, never raised ground.
- **No land stands in teeth before a wall.** `python -m tools.places.kit_spikes <places> --write`, once the pieces and the ground stand, and at a piece or ground changed since. Land behind a wall that is higher than the land before it climbs through the wall between two vertices 128 units
  apart, and what is on the near side shows as a row of brown spikes. The run lowers the vertex behind it wherever the kit's own floor or
  road covers it and no plant or stone of ours is seated beside it, and lists the rest, where the high ground is open or dressed: look
  at each over 60 units, and bring it down with the yard's own ground (`kit_land --level`) or a bank.

## Banks

The base's own rivers and shores drop straight into the water, which beside a wall or a moat stands as a bare cliff taller than the
city.

1. **The water's edge.** `python -m tools.places.kit_banks <places> --shore --write` draws every stretch of shore that is rougher than 95
   in 100 of Skyrim's own along a smooth line: the bank comes down to it and the bed beside it shelves, no vertex crosses the water, and the
   ground within 256 units of the kit's walls and of our own pieces' feet stands.
   Every place's pieces on the shared cells are seen, so name the place whose file writes the cell; water in a pit or a pool is no shore.
2. **The run.** `python -m tools.places.kit_banks <places> --write` lowers such a hill to a bank rising from the shore at Skyrim's
   pitch, never under water, within 256 units of a piece, or upwards. It wears down the crests at the water (one vertex or a thin dyke over
   its neighbours), which a player sees as shards with their paint drawn out in streaks. A strip one or two vertices wide between two
   waters shows its shore as a dark zigzag: one that our rows raised out of the province's water goes back under it, and one of the
   province's own dry ground stays dry, worn no lower than 48 units over the water.
3. **The check**, the same command without `--write`: no group of 16 squares over 45 degrees, no crest, no strip of ours, and no strip of
   the province's that this tool's own rows wore low (take the entries it prints out of `land.jsonl` and read it once more). It
   also reads how the water's edge runs beside Skyrim's shores, and is red where, clear of the kit's pieces, it runs in teeth or steps as
   only 1 in 100 of theirs do.
4. **A stretch still red** stands at the feet of our own pieces. Set one of the place's own rocks over it with its foot in the bed, or
   accept it in `place.json` `draft.accepted_checks` (check `shore`, ids `["x,y"]`, why).
5. **The look of the bank.** Look at each bank a road or a bridge passes: bare river bed that shows above the water is painted as a bank is, mud at the edge and
   grass above it (`look <place> paint`, clear of the roads).

## The paint

The kit's ground paint is `ProjectDraft/ground-intent.json`, textures by editor id. In this order:

1. **The rows.** `paint_rows(intent, textures, pins)` in `tools/places/kit_intake.py` returns `{place: rows}`, which you write to each place's
   `paint.jsonl` with `tools.places.hands.write_rows`: `intent` is the file read, `pins` each place's `(x, y)`, `textures` the table from
   the kit's names to our keys. It gives each stroke to the place nearest its middle, its breadth its
   `size` in units, each editor id as the world's own land texture key (`ANW_Ground_<id>` is `ltex:<id>` in
   `newworld/sources/world_formids.json`: the kit's earth track is our `earth_track`, its gravel track our `gravel_track`), whether or
   not the place's ground bundle lists it yet: the studio's land table holds every world ground material
   (`tools/places/assets/land.world_ltex`), and the draft check refuses a paint key that table lacks. Only an id the world lacks takes
   our nearest, by its look against the kit's draft. A light kit says its ground in plain words (`want`, `ground`: "trodden dark
   earth"): `textures` then goes from those words to our keys, each chosen by looking at the texture.
2. **Under a floor, a fire and a bed.** `python -m tools.places draft bare <place>` once the pieces and furniture stand
   (`place-grounds`, No grass through it), and for a piece that comes or moves later.
3. **Under paving.** Every land vertex beneath the kit's streets, yards and squares is painted with a grassless texture (its GNAM
   list is empty), as Whiterun's is under its road and stairs (`LDirt01`, `LFieldGrass01NoGrass`; `place-grounds`, No grass through it). Where a square is meant to have flowers or grass all over, paint it with a grassy texture there; it is never plant rows.
4. **In the plugin.** Once the place is built, or the paint's edit is made (`built edit <place> ground`), and the game file is written (`verify`), `python -m tools.places ground-paint <place>`
   (ten seconds), which reads the plugin's own LAND records; a plan or a studio picture that shows the paint is not this proof. The
   plugin holds one LAND a cell, so places whose ground meets, kit-built or not, lay all their paths and paint together
   (`neighbour_land.ground_rows`): an edit of one puts a shared cell as it now is into the record of the place that carries it.
   Never write a plan of one on the other's older rows: the build refuses two plans that disagree on a cell.
5. **By eye.** Read the painted road cold, from above and from eye height beside it with both edges in frame: a track that reads as the
   ground round it, or as a coloured wash, is wrong. Judge it by difference: the same stand with the stroke and without it (a raised
   view from beside the road and one at eye height 6 to 8 m off it, a large structure as the subject so the capture passes). On marsh
   the world's track textures (`mud_track`, `gravel_track`, `verge`) are as dark as the ground and vanish; the kit's earth track
   narrowed to about 5 m with a crisp edge (softness 0.15) reads as a worn track with the marsh's own grassed ground either side.

## The road to the world's

Where the kit's own road meets the world's, the gap between them inside the place's pad is the intake's, never a world patch.

1. Find the world road's last dry point (a road that ends on a map pin in water stops being used where it gets wet) and lay the kit's
   road from its gate to that point, its ground and its paint, inside the footprint.
2. Stop the world's road there with a row of `newworld/sources/roads/ends.jsonl` (`road`, `place`, `at` the point where the kit's
   road begins, `why`), so the world lays none of its own road over the kit's. Once the row has
   landed, the edit `tools/newworld/edit.sh road --road <id> --why "..."` takes it (`world-build`, section 3).
3. A place that is one end of a road between two places (a fort and its city) lays the whole of the road on its own ground, through the
   gates the kit gives it. The road is in the world's database too, or the Atlas and every reader of the network show none: a `link` row
   of class `place` ([world-roads](../world-roads/SKILL.md), A road added), given as the way's `road` in both places'
   `approaches.json`. `python -m tools.newworld.roadnet check` names a neighbour left unjoined.
4. Where a river lies between the road and the gate, the gate stays where the kit built it and the road comes to it by a held
   bridge: its spans meet pier to pier, and the way's row in `approaches.json` lists their ids under `bridge`, so the checks carry the
   road over the water.
5. Prove it once the walking mesh is built: `python -m tools.places reach <place> --from <the world road's dry point, x,y,z>
   --to <the gate, x,y,z>`, and from gate to gate.

## The wilds round it

0. **Hold its ground.** Every built place has its row in `newworld/sources/terrain_held.json`: the terrain build it was
   seated on and the cells its land and its pieces stand on. The world's encounters read it: without a row they take the place's
   streets for open country (`python3 -m pytest tools/tests/test_newworld_held_places.py`).
1. **Off its cells.** The open country's creatures, spawners and harvest plants are taken off the place's ground by `remove` rows
   ([world-creatures](../world-creatures/SKILL.md), The rows, A place newly held). The world's trees, shrubs and rocks stay at the height they were laid at when a place lowers the land, so
   `python -m tools.places draft clearance <place>` follows every change of `land.jsonl`: it clears each one the change left in the air
   (`clear.jsonl`), and the draft check's `clear` line counts any that hang.
2. **The kit's own plants** are stood on our ground where it changed (`place-kit-intake`, The kit's plants).
3. **The country up to the walls.** The base left every place a bare circle (`radius_m`, 300 m for a city) with no plant in it, and a
   kit city fills about a quarter of its circle. When the pieces, the paint and the ground are right,
   `python -m tools.newworld.place.openpad <places> --look <png> --write` (all the places that share the circle; about 90 s) gives the
   rest back: a `flora_patches.jsonl` row for the world's own plants on the untouched ground, which the edit
   `tools/newworld/edit.sh plants --cells <the row's cells> --why "..."` takes once it has landed (`world-build`, section 3), and rows of the place itself (layout "the ground the place moved, outside its walls") on the ground it
   moved. Read the picture: green is country, grey the city, its roads and their foot. It is run once, when the city stands; where the outline or the ground
   changes later, the plants in the way are taken out by hand (4).
4. **Clear of the ways.** `python -m tools.places.approach <place>`: a plant of the place's own that stands before a gate, or on the world road (the
   build's `streets` check), is taken out by its id in place.json `kit.plants_out` and its row deleted, and the next run leaves it out.

## Tested on

`python3 -m pytest tools/tests/test_kit_ground_walked.py tools/tests/test_kit_banks.py tools/tests/test_kit_spikes.py
tools/tests/test_kit_ends.py`, then the place's edit and `draft check` (`place-check`).
