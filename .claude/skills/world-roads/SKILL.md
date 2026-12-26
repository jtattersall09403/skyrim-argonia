---
name: world-roads
description: The new world's roads as they stand on the ground - the paint that keeps grass off a road and blends its edge, the pieces each road is laid in by who built it (bodies, chunks, bridges, docks), the Imperial roads laid by the city kit's roadway with their levels and bed, and the plants along their verge. Use when a road's look, line, pieces, crossing, bed, paint or verge is made, judged or changed outside a place; a road added to the map included; world-build holds the edit command.
---

# The world's roads

A road is changed by one edit of that road ([world-build](../world-build/SKILL.md)): `tools/newworld/edit.sh road --road <id> --why "..."` lays its
bed, pieces, paint, verge and walking mesh, and leaves every other road as it stands, one that crosses it included (Moving a road). Which roads there
are is the database's (A road added); a place's own streets are `place-streets`' and its road to the world's is `place-kit-ground`'s.

Who built each road and its class are rows of `newworld/sources/roads/builders.jsonl`, each with its lore line; each
builder's pieces and skins are in `newworld/sources/roads/pieces.json`, and a builder another layer lays is named there under
`elsewhere` ([roads by builder](../../../docs/design/roads-by-builder.md)). A road that joins places has class `place` and is laid on
the ground of the places it joins.

| Part | Layer | Section |
|---|---|---|
| A road the map or a record gives and the world lacks | the database, then the layers below | A road added |
| A road's paint and its bare core | `road-paint` | The paint |
| The pieces of every road but the Imperial ones | `road-pieces` | The pieces |
| The Imperial roads: levels, bed, pieces | `road-kit`, `road-levels`, `ground-patch` | The Imperial roads |
| Ground cover along the kit roads' edges | `road-verge` | The verge |

## A road added

1. **The source.** A road the map shows is the map's own drawing, read once: `minor` and `connect` in `newworld/sources/road_corrections.json`, then
   `python3 -m tools.newworld.roads`. A road the map leaves out and a record tells of (a fort's road to its city, a mine's cart road) is a
   `link` row there: `from`, `to` or `to_road` and `at`, `via` points on dry ground of least slope, `why`, `cite`.
2. **The database.** `tools.newworld.build_db`, which keeps every standing road's id.
3. **Who lays it.** Each link takes its row in `newworld/sources/roads/builders.jsonl`, whose class gives it its ground: `main`, the road layers' own
   pieces, bed and paint (its level line committed: `roadkit` or `roadpieces levels`); `place`, laid whole on the ground of the places it
   joins. A `trail` is only paint in the fixed base, so no link is one.
4. **Where a kit place lays its own road**, a row of `newworld/sources/roads/ends.jsonl` stops the world's road at the point the place's begins, never two
   roads on one line.
5. **The check.** `python -m tools.newworld.roadnet check` (two seconds; it runs in the lane check and whenever the database is written): every settlement and fort with people has a
   road, a travel stop or a marked way (`newworld/sources/roads/ways.jsonl`: boat, path or roadless, with its reason), and two neighbours within
   300 m are joined or a row says why not.
6. **What stood beside it.** A thing of a place that stands on ground the road's bed changed, outside the ground the place keeps (a plant, a rock), is
   set back on its ground in the same change: the place's draft check lists it (`not seated`), and it is lowered or raised by hand
   (`place-look`). The same holds for every later change of a road's line or bed.

7. **The edit.** `tools/newworld/edit.sh road --road <id>` once the rows are on main.

## Moving a road

The world remembers where each road stands (`out/newworld/built/road_lines.json`), so a road is moved by changing its line in the source
(A road added, step 1; the database), landing it and making its edit. The edit (`tools/newworld/road_move.py`) does all of this for that road alone:

- **From the old line** it takes up the road's bed, pieces, paint, fences, rocks and roadside shrubs. The strip gets the country's own plants back, by
  the placer's rules, clear of everything that stands; trees up to 4 m past the old edge, the rest to the edge.
- **On the new line** it clears what stands there, lays the bed, the pieces, the paint and the roadside, and turns the signposts' arms at its ends.
- **Beside both** everything rides with the ground where the bed moves it, and the walking mesh is laid again.

It prints how many things it took up, cleared, laid and gave back; `--trial` prints the same and changes nothing. A road taken out of the database is
taken out of the world the same way. A main road's level line is committed first (The pieces, The line; The Imperial roads, step 2).

## The paint

`road-paint` (`tools/newworld/world/roadpatch.py`) lays its own rows of quadrants beside the base's.

1. **The ground broken as Skyrim's is** (`tools/newworld/world/groundmosaic.py`; measured in docs/research/skyrim/roads.md and
   place-ground.md). The road's edge wanders, never past a road vertex (`road_vertex_opacity`) where grassy ground stays
   beside it. The verge gives way in spots to the ground at each vertex, and a one-texture area over 2,000 m2 takes spots of a
   companion ground.
2. **No grass on a road.** Any opacity above zero grows a layer's grass at full density, however heavy the road layers over
   it (0.02 grows dense reeds on a road painted whole); only an exact 0 leaves the ground bare, as Skyrim.esm leaves its
   grassy layers on its road cores.
   - Every grass-bearing layer is exactly 0 on every land vertex of every triangle a road's or a walk's walked corridor
     touches, to the water's edge: its half width plus the widest land grass's sideways reach (`roadpatch.GRASS_REACH_M`: OBND half
     extent x (1 + height range), held by `grasscheck`), then every vertex sharing a triangle with it (`roadpatch.tri_ring`, the SE-NW split).
     That is about 6 to 7 m bare on a minor road.
   - The weight the grass held moves to its texture set's grassless twin (our `ANW_Ground_<id>~nograss`, the same set with no
     grass, given a material index the base never paints: `roadpatch.twins`, `twins.json`), as Skyrim has its NoGrass twins, so the verge keeps
     its colour and the road's edge is no stripe. Where a quadrant has no free slot for a twin, the heaviest grassless layer
     there takes it.
   - A quadrant a road reaches stands on a grassless base, since the base's grass grows over the whole quadrant
     (`GroundTextures.cs`, `tools/newworld/world/groundtex.py`, `newworld/sources/ground_textures.json`, whose
     `grass_on_road_max` is 0).
3. **Under laid pieces** the paint follows them (`roadpatch.Ways`, read from `refs/roadkit/paint.json` and the chunks in
   `refs/roads`): a kit route's paint ramps out at `KIT_SCALE` of a major road's, so the ground's own cover comes back to the
   kerb, and under the kit and round each chunk the road's weight is the mud (`mud_track`), so no other track shows between pieces.

**Checks.** `roadclear paint` fails on any byte of grassy weight on those vertices, in the paint the world file writes; the
layer's check holds every quadrant it did not touch to the base and counts the world file's own road grass rule over the patched
rows (`roadpatch.road_vertex_faults`) before the file is written.

**Changing it.** Each choice is made from the vertex's owner quadrant's weights, ties by material index, so a vertex shared by
quadrants comes out the same in each. Judge a change by the seams of the patched rows against the base patch's, never by look alone, and
prove it narrow by a `paint` edit's trial over one road, listing every changed quadrant's cell against the pieces' cells
(none may lie away from them). A changed rule reaches the roads an edit names, and no other.

## The pieces

`road-pieces` (`tools/newworld/roadpieces.py`) lays them into `refs/roads`. A skin (other textures on
a held piece) is put on its own copy of the piece's record, so two skins never share one. Its skirt is the ground its stones are set in: stones
and skirt take the pair of textures a mod's own record of the piece names, or the model's stone-by-stone cut shows as steps.

**The line.** Main roads take Skyrim's road bodies centre to centre at the line the city kit's own `kits/core/roadway.py` (`settle`) gives the route
(`roadpieces.kit_level`, our measured stock in its `STOCK`, the kit's 8% grade held station to station).

A main road's level line is set once and committed (`levels/p<id>.json`); its bed and its pieces both take it. It stands while
the road's spine, builder and class do, whatever its places are called; where the spine moves, `roadpieces levels` sets the new
line and it is committed with the change, or the pieces lie off the bed cut to the old one.

**Bodies.** The run's length is shared out among them: the lap (or gap) nearest none at which the closing body lies no
further over its neighbour than the others, within what Skyrim's own neighbours show (`LAP_MAX`, `GAP_MAX`). A body in a run too
short to share out lies 4 units lower than the one it laps, so no two like surfaces share a height. A body is laid only where
its whole rim, skirt included, has land under it (beside a landing moved onto the bank, up to one bay): zero hanging rim points is
the check. Where no body fits because ground a place keeps lies past the road's edge (`place_ground.jsonl`), that body's stretch is
paved with the large chunks, which have no skirt; the kept ground is never raised for a skirt. The land is cut to the level under the carriageway and brought 0.05 m (3.5 units) past the skirt beside it, never
raised under the water.

**Crossings.** A crossing stands wherever any of nine samples across the body's 6.9 m lies under the water or 1 m under the
centre. Each deck lies at its lower bank's land plus the lift; each landing at the bank's lip and one bay on, so the end
module lies on the bank. A dock takes a module a bay with a sunk piling under each leg over the bed, never ending in water; a
plank bridge stands where one spans the chord.

**Chunks and paint.** Where no body lies the stretch is paved with the large chunks along the road's line; where none lies
either it stays painted (`bare`). An edge chunk lies wholly inside its run, its steep side on a body and never past the last one.
A main road's end that meets a kit road paves 4 m on over the kit road's end, and a lone body between chunk-paved stretches is
paved too.

**Plants off the pieces.** The layer writes `refs/roads/clear.json`: every thing of the plant patch (plants and the painted
roads' verge shrubs, flowers, rocks and cairns) whose own point lies under a walked piece's top triangles, or three tenths of
whose foot does (its mesh near the road's height, since an undergrowth piece's stems stand up to 7 m from its point). The `edits`
layer drops them where it writes the placed refs. There is no margin off the piece's edge, as Skyrim's roads set their densest shrubs and ferns
right at the edge (docs/research/skyrim/roads.md section 4); `roadclear refs` judges the same rule.

**Walked on.** Decks, a bridge's steps and a road's bodies and paving chunks are marked `floor`: the navmesh walks on their
up-facing faces (`tools/navmesh/floors.py`, each judged against the highest face over its own plan spot, so an arched deck keeps
its low ends) and never cuts round them. The ground under them is the LAND with its patches laid, the road's bed among them
(`tools/navmesh/world.py`, `finished`). A place or road point in a cut-off piece fails the walking mesh's check unless
`tools/navmesh/cutoff_accepted.json` holds it with its measured reason. A deck or span crosses cell lines at any slant: the
stitch splits and links seam edges by height as well as plan (`stitch.STACKED`, on for the world and the places), so a deck
joins only the deck across the line; the seam check counts an overlap as a fault only on the same surface (within SEAM_DZ), and an edge that climbs from the
land to a deck takes the neighbour's point at that point's own height, so both sides share it.

**Checks.** The layer's check seats every piece again on the land's two triangulations, with the roads' bed laid (`finished`),
the land they were seated on. It refuses a deck the land stands over, a deck end standing over 0.6 m (42 units) sheer with no
steps, a bridge over dry land, a torn end (a main road's end outside a place whose last piece lies over 8 m from the meeting
road's nearest piece or kit spine) and an island (a chunk touching no other road piece, each judged by its own real length).
`check --kit <kit refs>` reads the kit spine. Both checks run in the edit before the walking mesh is laid: a buried stretch or a deck end
standing over its bank shows there in a minute. `roadkit check` fails a stretch whose top stands over a step (32 units, the walking mesh's climb) above the
higher land just past either edge, outside spans, water and a joining end, and any wall on dry land.

**By eye.** Read long sections of each route (each crossing zoomed 25 m past its landings) before a route is called laid, then
the pieces in place:

    python -m tools.places look --world x,y [--refs <laid copy>] at x,y --stand x,y --face deg --eye --plain --clear

It draws the world file's ground and plants, less its own road pieces and the plants `clear.json` names, with the layers' rows
and the kit roads' bed over it; the ground is read again whenever the world file, the job or the extractor changes. An eye stood on a kit
piece does not draw that piece: judge a kit road's surface and its joins from `--high`, its edges at eye height from beside it.

## The Imperial roads

They are the owner's city kit's own roadway, built route by route by the `road-kit` layer (`tools/newworld/roadkit.py`), in the kit's order: levels first,
then the bed cut to them, then the pieces laid on the finished ground.

1. **On the land.** A road follows the land and never stands on a walled bank: the kit's walls are off on every route and water
   is crossed by its spans. `roadkit_kit.settle` puts each station, 4 m apart, at the land's level plus the kit's lift, graded to
   the kit's limit by the middle of its highest and lowest allowed profiles, so cut and fill balance and nothing stands over a slope steeper than the limit.
   The land is raised only where a stretch still stands half a step over it (a dip shorter than the grade can follow), never over
   water.
2. **Levels, set once.** A route's first build writes `level.json`; `roadkit levels out/newworld/roadkit` commits it to
   `newworld/sources/roads/levels/<id>.json`, keyed by the route's spine. Every later edit of the route lays it on that line, as the
   kit's surveyed stations with its declared spans. Saved stations stand at least 1.5 m apart (the kit's lane strips need area).
   An end that joins another kit route part-way along it ends at that route's committed level (`joined_level`), so set the
   through road's line first and the joining road's after it. `roadkit check` lists each route whose line is another spine's:
   a place's new radius or an `ends.jsonl` row trims a spine, and that route is built and its line committed with the change.
3. **Crossings.** The lane runs straight 15 m onto each bank, so its abutment and wings meet it in line. The deck stands at its
   banks' level, never lifted towards a far hill, and its span grows by whole bays until both landings stand on the bank, so no
   road is carried down a ravine wall on a made bank.
4. **A route the kit refuses** is tried again with coarser stations and its frame moved 7.3 m a try (the paving chunks then fall
   elsewhere), its ends freed after four tries; the try that built is kept.
5. **The bed.** The tools' ground (`place.World`: the base and the relief) never holds the roads' bed; only the world file
   does. Levels are set on that ground, and pieces seat on it plus the layer (`roadpieces.finished`). The `road-levels` layer
   (`roadkit patches`) works out the edited route's bed from its committed line and the heights over the hills,
   into `out/newworld/roadkit/ground_patches.jsonl`, and `ground-patch` lays it beside the hand rows (`world-ground`). Every other route's bed stays. Under a built place no bed is
   cut: `newworld/sources/roads/place_ground.jsonl` keeps the ground its things and own land stand on, easing into the bed over
   three vertices, except within 4 m of a laid road piece. Where a route runs through kept ground its committed line stands on
   that ground plus the lift, at most the limit steep out of it: a line under it buries the pieces (`roadkit check`, "of its top under
   the land"), and its stations are raised there. After a new line or a place built beside a road, `patches`, then
   `python -m tools.newworld.world.place_ground hold`, and commit its file with the line.
6. **Its ends.** Each end that meets a road of the other layers runs 3 m on into it (`run_on`, only onto dry land within 0.15 m
   of the end's level, never into another kit route, which the kit already joins), so the paving overlaps the meeting road's pieces.
7. **Its wear.** Mud on the road is the kit's `earth`, never its `silt`, which tiles at 600 m and draws one flat colour on a road.

A new route or a moved spine: build it in a folder of the lane's own (`roadkit sites` and `build` with `--only <id>`), `levels`, commit the line, then
the road's edit. A change of the kit's code reaches the routes an edit names. To look at a road before its edit, point `NW_ROADS_LAID` at a copy
of the layer the world file holds: `look --world` draws the difference.

## The verge

`road-verge` dresses each kit road's edges along their length with held ground cover of the world's flora set (`VERGE_DRY`,
`VERGE_WET` where the land is wet), each piece just past the edge found from the road's own triangles, the palette drifting along
the run. Its check fails a route whose edge outside the places is bare past the seams tool's share (`tools/places/seams.py`
MAX_BARE). The painted roads' verge and fences are the plants' (`world-plants`, Road dressing); a place's own roads are dressed
by its agent (`place-grounds`).
