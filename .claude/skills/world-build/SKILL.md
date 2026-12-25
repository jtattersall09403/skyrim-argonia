---
name: world-build
description: Change the new world and rebuild it with one command that runs only the stages a change made stale, each check straight after its stage. The province's ground (relief, water, land, landcover, paint) the world's plants and the world's creatures are a fixed base that is never regenerated; every change of any of them is a local patch over it. Holds the rules that keep a change from breaking what stands on the ground, what goes stale on the other machines, and how lanes work beside a build. Use for any change to the new world's generated content or world file, for any change of ground, and whenever the world is rebuilt.
---

# Change and rebuild the new world

The new world is built by stages under `out/newworld/` into one world file, `ArgoniaNewWorld.esm`. One command
knows the stages, their order and what each reads: `tools/newworld/rebuild.sh`. A stage runs only when something it
reads has changed. Nothing that is current is built again, here or on the other machines.

The province's ground, the world's plants and its creatures are a **fixed base**: the stages that make them (`scope`,
`regions`, `terrain`, `water`, `land`, `landcover`, `cells`, `paint`, `place` for the trees, plants, rocks and road
dressing, and `ecology` for the creatures, critters and harvestables)
are never run. Their outputs are held to the identity recorded in `newworld/sources/ground_base.json`, and the
rebuild refuses to run while any of them differs. Every change after the base is a **local patch** laid over it in a
bounded area:

- a place's own ground (its carried ground, `land.jsonl`, `paint.jsonl`, its paths) is patched by its place build
  (the skills `place-site` and `place-change`), in the place layer, over the cells the place covers;
- ground outside any place (a landing, a bank a walk fault names) is a row of `newworld/sources/ground_patches.jsonl`,
  laid by the `ground-patch` stage over the base's land, only in the cells the row reaches (section 3); a kit road's
  bed is generated from its committed level line, never a committed row (section on the Imperial roads);
- new hills over the whole province (the owner's ask of 2026-12-15) are one added layer of height, never negative, laid by the
  `relief-layer` stage (`tools/newworld/world/relief_layer.py`) from `newworld/sources/relief/` and added to the base by
  `ground-patch` under its rows, only in the cells it lifts. It keeps every built place's ground and every water edge to
  the byte, solves each road's height before the land beside it, and is switched by `newworld/sources/relief/layers.json`
  (`enabled` false: the base alone). Its forms are rows of `forms.jsonl`, edited by hand, never rewritten by a build;
  its proofs are `python -m tools.newworld.world.relief_layer check`. The new ground carries its cover by the base's
  own rules, each a local patch over the changed cells: `ground-patch` derives `relief/read/` (heights, slope, micro
  relief, habitat with cliff_face where the slope now calls for it), which every height reader opens through
  `relief_read.path`/`lc`/`heightmap_of`; `flora-patch` places the cells again from the relief row of
  `flora_patches.jsonl`, whose `steep_cover_deg` offers a cliff piece on every sample over that slope and a boulder
  on every third (every sample of a face of `SMALL_FACE` samples or fewer); `relief-paint`
  (`tools/newworld/world/relief_paint.py`) paints the cells again with the base's painter, every face over 45 degrees
  turned to dark rock alone (`rock`, `rock2`; the base's own rock mix carries `rock_grass`, a red-brown clay that reads
  as dirt on a steep face, so a rock count names only the bare rocks), in windows of at most 16
  cells, rows of its own under `patch/relief-tex/`, which `road-paint` starts from; `ecology-patch` places the
  creatures again on the new heights. A copy of `out/newworld` used to try it rewrites `plugin/land/manifest.json`
  `heightmap` to the copy, or the readers read the real world. Measure the paint from the final rows
  (`plugin/patch/tex/`, the base's `plugin/tex/` only where no patch row exists), decoded with the quadrant rows
  flipped to north-up; the base's rows show the base's ground. Its cover proofs: rock share on relief vertices over
  45 degrees at least the unchanged ground's own; grass-bearing paint there within the paint rule's bound
  (1 - the rock rule's share) but at the water's edge; every relief-made face over 45 degrees with a rock piece on it
  or a neighbour cell's within 4.5 m;
- a thing laid on the world by hand outside any place and outside the plants' rules (a landmark's reward, its
  cover of the cell's own boulders and shrubs, a bare top dressed as its neighbours) is a row of
  `newworld/sources/caches.jsonl`, laid by the `caches` patch stage (`tools/newworld/caches.py`, each reference carrying the mesh the navmesh reads of it: a loose find none, a container its source's, a piece whose mesh the stack lacks not laid;
  docs/design/landmark-rewards.md; `run --patch caches`) into `refs/caches`, form ids in idspace's `caches` range; a
  container is a record of ours made by the writer from a marsh container's model with the row's fixed goods, worth
  within the cell band's tier, nothing Nordic; read back from the world file by `python -m tools.newworld.caches check`;
- the road's paint over the base's paint follows one rule, laid by the `road-paint` stage
  (`tools/newworld/world/roadpatch.py`): every grass-bearing texture is exactly 0 on every land vertex of every
  triangle a road's walked corridor touches (its half width plus a grass blade's reach, `GRASS_REACH_M`, then
  `tri_ring`), to the water's edge, its weight moved to the texture set's grassless twin (`twins.json`), in rows
  of quadrants of its own beside the base's; its check holds every other quadrant to the base and reads every such
  vertex to the byte (`roadclear paint`). Before that, the same stage breaks the ground as Skyrim's is broken
  (`tools/newworld/world/groundmosaic.py`, measured in docs/research/skyrim/roads.md and place-ground.md): the road's
  edge wanders (never past a road vertex, road_vertex_opacity, where grassy ground stays beside it: a road vertex
  carries no grass), the verge gives way in spots to the ground at each vertex, and a one-texture area over 2,000 m2
  takes spots of a companion ground. The stage's check counts the world file's own road grass rule over the
  patched rows (`roadpatch.road_vertex_faults`) before the world file is written. Each choice is made from the vertex's owner quadrant's weights, ties by
  material index, so a vertex shared by quadrants comes out the same in each; a change to these steps is judged by
  the seams of the patched rows against the base patch's, never by look alone. Where the road stages laid pieces the
  paint follows them (`roadpatch.Ways`, read from `refs/roadkit/paint.json` and the chunks in `refs/roads`): a kit
  route's paint ramps out at `KIT_SCALE` of a major road's, so the ground's own cover comes back to the kerb, and under
  the kit and round each chunk the road's weight is the mud (`mud_track`), so no other track shows between pieces.
  Prove such a change narrow by planning the stage before and after on one base and listing every changed quadrant's
  cell against the pieces' cells (none may lie away from them).

- the pieces a road is laid in follow its builder and class, laid by the `road-pieces` patch stage
  (`tools/newworld/roadpieces.py`; docs/design/roads-by-builder.md) into `refs/roads`: who built each road and its
  class are rows of `newworld/sources/roads/builders.jsonl` (each with its lore line), each builder's pieces and
  skins `newworld/sources/roads/pieces.json` (a skin is put on its own copy of a base, so two skins never share a base; its skirt is the ground its stones are
  set in, the pair read from a mod's own record of the piece, or the model's stone-by-stone cut shows as steps;
  a builder another stage lays is named under `elsewhere`). Main roads take Skyrim's road bodies centre to centre at
  the line the kit's own `roadway.settle` gives the route (`roadpieces.kit_level`, our measured stock in
  `roadway.STOCK`, the kit's 8% grade held station to station; docs/design/roads-by-builder.md section 3): a crossing
  wherever any of nine samples across the body's 6.9 m lies under the water or 1 m under the centre; each deck at its
  lower bank's land plus the lift, each landing at the bank's lip and one bay on, so the end module lies on the bank;
  a dock module a bay, a sunk piling under each leg over the bed (never ending in water), a plank bridge where one
  spans the chord. The bodies go centre to centre on the settled line, the run's length shared out among them: the
  lap (or gap) nearest none at which the closing body lies no further over its neighbour than the others, within what
  Skyrim's own neighbours show (`LAP_MAX`, `GAP_MAX`); a body in a run too short to share out lies 4 units lower than
  the one it laps, so no two like surfaces share a height. A body is laid only where the whole rim, skirt included,
  has land under it (beside a landing moved onto the bank up to one bay; zero hanging rim points is the check); the
  land is cut to the level under the carriageway and brought 0.05 m past the skirt beside it, never raised under the
  water. Where no body lies the stretch is paved with the large chunks along the road's line; where none lies either
  it stays painted (`bare`). An edge chunk lies wholly inside its run, its steep side on a body and never past the
  last one. The stage's check judges the pieces on the land with the roads' bed laid (`finished`), the land they were
  seated on. Long sections per route (each crossing zoomed 25 m past its landings) are read before
  a route is called laid. Nothing of the plant layer stands on a laid piece: the stage writes `refs/roads/clear.json`,
  every thing of the plant patch (patch/flora: plants and the painted roads' verge shrubs, flowers, rocks and cairns)
  whose own point lies under a walked piece's top triangles, or three tenths of whose foot does (its mesh near the
  road's height: an undergrowth piece's stems stand up to 7 m from its point), and the `edits` stage drops
  them where it writes the placed refs; the margin off the piece's edge is none, as Skyrim's roads set their densest
  shrubs and ferns right at the edge (docs/research/skyrim/roads.md section 4); `roadclear refs` judges the same rule. A main road's end that meets a kit road paves 4 m on over the kit road's end, and a
  lone body between chunk-paved stretches is paved too. The check refuses a deck the land stands over, a deck end
  standing over 0.6 m sheer with no steps, a bridge over dry land, a torn end (a main road's end outside a place
  whose last piece lies over 8 m from the meeting road's nearest piece or kit spine) and an island (a chunk touching
  no other road piece, each judged by its own real length); `check --kit <kit refs>` reads the kit spine.
  `roadpieces count` lays in memory and compares each road's rows with the standing output's: the roads and cells the
  stages after it must redo. Judge a stage's pieces in place by eye with
  `python -m tools.places look --world x,y [--refs <laid copy>] at x,y --stand x,y --face deg --eye --plain --clear`
  (the world file's ground and plants, less its own road pieces and the plants `clear.json` names, with the stages' rows and the road-kit's patches drawn
  over it; the ground is read again whenever the world file, the job or the extractor changes). An eye still stood on a
  kit piece does not draw that piece: judge a kit road's surface and its joins from `--high`, its edges at eye height
  from beside it. Decks, a bridge's steps and a road's bodies and paving chunks are marked `floor`: the
  navmesh walks on their up-facing faces (`tools/navmesh/floors.py`, each judged against the highest face over its own
  plan spot, so an arched deck keeps its low ends) and never cuts round them. The ground under them is the LAND with its
  patches laid, the road's bed among them (`tools/navmesh/world.py`, `finished`). A place or road point in a cut-off piece
  fails the navmesh stage unless `tools/navmesh/cutoff_accepted.json` holds it with its measured reason. A deck or span
  crosses cell lines at any slant: the stitch splits and links seam edges by height as well as plan (`stitch.STACKED`,
  on for the world and the places), so a deck joins only the deck across the line, and the seam check counts an
  overlap as a fault only on the same surface (within SEAM_DZ); an edge that climbs from the land to a deck takes the
  neighbour's point at that point's own height, so both sides share it. The stage's check
  seats every piece again on the land's two triangulations. A change to a rule or a table here runs this stage, then
  `navmesh` and the world file.
- the Imperial roads are the owner's city kit's own roadway, built route by route by the `road-kit` stage
  (`tools/newworld/roadkit.py`); a road lies on the land, never a walled bank: the kit's walls are off on every route
  and water is crossed by its spans; a crossing's lane runs straight 15 m onto each bank so its abutment and wings
  meet the lane in line; the road follows the land (`roadkit_kit.settle`: each station 4 m apart at the land's level
  plus the kit's lift, graded to the kit's limit by the middle of its highest and lowest allowed profiles, so cut
  and fill balance and nothing stands over a slope steeper than the limit); the land is raised only where a stretch
  still stands half a step over it (a dip shorter than the grade can follow), never over water. The kit's order holds:
  levels first, then the bed cut to them, then the pieces laid on the finished ground. A route's levels are set once:
  its first build writes `level.json`, `roadkit levels out/newworld/roadkit` commits it to
  `newworld/sources/roads/levels/<id>.json` (keyed by the route's spine), and every later build lays the route on
  that line as the kit's surveyed stations with its declared spans. A crossing's deck stands at its banks' level
  (never lifted towards a far hill) and its span grows by whole bays until both landings stand on the bank, so no
  road is carried down a ravine wall on a made bank; saved stations stand at least 1.5 m apart (the kit's lane strips
  need area). A route the kit refuses is tried again with coarser stations and its frame moved 7.3 m a try (the
  paving chunks then fall elsewhere), its ends freed after four tries; the try that built is kept. The stages'
  ground (`place.World`: the base and the relief) never holds the roads' bed, only the world file does: levels are
  set on that ground, and pieces seat on it plus the layer (`roadpieces.finished`). The `road-levels` stage
  (`roadkit patches`) derives each route's bed from its committed line into a generated layer,
  `out/newworld/roadkit/ground_patches.jsonl` (never committed; a route's rows go stale only with its line);
  `ground-patch` lays it beside the hand patches. To look at roads before the world run, point `NW_ROADS_LAID` at a
  copy of the layer the world file holds: `look --world` draws the difference. A new route or a moved spine: build,
  `levels`, commit the line, then the world run. Each route end that meets a road of the other stages runs 3 m on into it
  (`run_on`, only onto dry land within 0.15 m of the end's level; never into another kit route, which the kit already
  joins), so the paving overlaps the meeting road's pieces. The kit's wear takes earth for mud (its silt tiles at 600 m
  and draws one flat colour on a road); a route's markers hold the shim's key, so a change of the shim rebuilds every
  route and nothing else. `roadkit check` fails a stretch whose top stands over a step (32 units, the walking
  mesh's climb) above the higher land just past either edge, outside spans, water and a joining end, and any wall on
  dry land: run it before `navmesh`. The `road-verge` stage then dresses each kit road's edges along their length
  with held ground cover of the world's flora set (`VERGE_DRY`, `VERGE_WET` where the land is wet), each piece just
  past the edge found from the road's own triangles, the palette drifting along the run; its check fails a route whose
  edge outside the places is bare past the seams tool's share (`tools/places/seams.py` MAX_BARE). The places' own
  roads are dressed by their agents.
- the world's plants follow a changed placement rule only where a row of `newworld/sources/flora_patches.jsonl`
  names the cells (`{"cells": [[cx, cy], ...], "why": ..., "by": ...}`): the `flora-patch` stage
  (`tools/newworld/place/patch.py`) places those cells' natural things again by today's rules, keeps their road
  dressing, keeps the identity and form id of every thing that lands where the base had it, and copies every other
  row of the base to the byte into `out/newworld/plugin/patch/flora`, which the `edits` stage reads. The later
  stages know the rows changed only by the manifest's `shard_sha256` (`PATCHED` in `rebuild.py`), so every path
  of `patch.apply` that writes a row, a fence turn or a verge plant alone among them, ends in `patch.seal`, which
  hashes the shards as written; a new op that writes rows does the same, and its stage's `reads` list every module
  its code runs (`patch.py`, `seat.py`, `hollow.py`). Before it
  writes, it prints each patched cell's count of things kept, added and removed;
  `python -m tools.newworld.place patch plan` prints the same without writing. A row names the province's cells; a world that holds only some of them (the small world's block) places only those it holds (`patch.holds`). A new or changed row lands only after `tools/newworld/rebuild.sh small` has run green in the lane, as for any change a stage reads (section 8). Each stratum of a cell (region,
  habitat, shore, verge or open ground) and each candidate thing draws from a random stream of its own
  (`place.stream`), so a rule that changes one kind in one cell moves nothing else. With no rows the patched
  placement is the base byte for byte, and so is every output after it: a change to the placer's code alone
  moves no plant. A row with `open` (made by `python -m tools.newworld.place.openpad <places>`, the skill
  `place-kit-intake`) lifts a place's bare circle where the place is not: a mask and the stands' canopy per cell, all
  the stage needs, so no plant waits on a place's files. A change to how road dressing is laid is made twice in one commit: in the placer, and as a row
  with an `op` that carries it onto the base's dressing in the cells it names (`road-fence-turn`: every road fence
  laid along its road; `road-verge`: the verge's shrubs and flowers, from the bases each cell grows, clear of fences
  and signposts, each then seated by step 7 from its own mesh as its base's natural class, an understorey shrub by
  its trunk's foot ring, as the read-back judges it); the check fails while under 90% of road fences lie end to end
  with their nearest piece, and on any verge plant the seat audit faults (`patch.verge_seat_faults`).
  Before a turn rule is written, the piece's long axis is read from its bounds and the turn from the convention
  (Skyrim turns z clockwise from above: +x goes to (cos rz, -sin rz); `place.fence_rz`).
- a plant that grows in water is posed by the water's surface as well as by its bed, one `water` row a flora family in
  `newworld/sources/placed_edits.jsonl` (`{"op": "water", "family": <flora_family id>, "to": {"pose": "under" | "on"},
  ...}`), laid by the `edits` stage (`tools/newworld/place/surface.py`): `under`, a weed scaled down until its mesh's
  highest point lies below the surface at its own depth; `on`, a pad with its pivot on the surface. The placer sets a
  plant's height and size from the bed alone, so when a flora set gains a water plant, read its mesh's height at the
  scales its maker placed it (its share out of the water, its pivot against the surface) and compare with ours over the
  depths our beds give; where its maker keeps it under or on the water, its family gets its row in the same commit.
  A plant its maker lets break the surface (kelp, reeds) gets none. The stage's check fails on any plant of a named
  family off its pose, and the read-back judges a pad by the surface, never by the bed.

- the world's creatures change only by a row of `newworld/sources/ecology_patches.jsonl`, laid by the
  `ecology-patch` stage (`tools/newworld/ecology/patch.py`) from the base (`out/newworld/plugin/placed/ecology`) into
  `out/newworld/plugin/ecology`, which everything after it reads. A row is one of: `{"op": "swap", "from": SRC, "to":
  SRC}`, every creature of one record made another in place (position, rotation, identity and form id kept, the band
  actor copied with the new record's own toughness); `{"op": "remove", "base": SRC}`, every creature of one record,
  or every critter spawner of one base with its landing markers, taken out with nothing in its place; `{"op": "replace", "cells": [[cx, cy], ...]}`, those cells placed again by
  today's rules (the cells a place change touched), after which every earlier row is applied again inside those
  cells (outside them it may only add what was not there); every thing keeps the form id the ledger
  (`out/newworld/ecology-fids.json`, by shard kind and id, first filled from the last run's output) gave it, so a
  form id in a save names the same thing from run to run, and a new thing never takes an id once given;
  `{"op": "landing", "marker": SRC, "spawners": [SRC, ...], "per": N}`, N landing markers round every critter of
  those spawner records, each its `lift` above the ground at its own spot (over water, above the surface), in
  `ecology/landing` (flying insects die at once without a plant of Skyrim's list or a
  landing marker in reach: docs/design/ecology.md, Torchbugs); `{"op": "swarm", "per": 4, "hist": 5, "ring": [3, 14], "cap": 12}`, every torchbug spot of
  the wilds grown to a swarm within the night spawner's leash (`tools/newworld/ecology/swarm.py`); `{"op": "thicken"}`, the countryside's calm animals at
  the province's own density: each cell short of Skyrim's calm animals per cell of its like class times its habitat's
  ratio is given groups of its region's own calm kinds, every creature kept, clear of roads and places
  (`tools/newworld/ecology/thicken.py`; docs/design/ecology.md, The countryside's density), and the stage's check fails
  a region or habitat under nine tenths of its target; every calm walking kind stands where a walker sees it, on open ground of its habitat lower than
  itself (`unhide` and `thicken`, `tools/newworld/ecology/seen.py`; its bindings row's measured `stands`, read for
  every kind; the rule reads the grass's median blade, as the tall blades of our grass would empty the grass country of
  its animals onto bald patches), and the check fails a region's kind, or a built place's country's, more than half hidden; every calm kind a region's plan gives is placed there at least
  once (`thicken`); `{"op": "approach", "places": "built"}`, a
  built place's own wild life, its insects and birds as critter spawners only, a bird critter at every way in (no
  actor a place's people would fight; no wild animal inside a town; its domestic animals are its own files'), round its ways in and along the roads near it, at the surrounding country's density carried in as
  Skyrim's villages carry theirs (Skyrim's counts the floor), and no hostile near a way in or on any held cell of a place held since the creatures were laid (`tools/newworld/ecology/approach.py`, `foes.own_ground`; docs/design/ecology.md, Round a built place); `{"op": "foes"}`, the main quest's ways through D1 and D2 given D1 encounters of animals and minor monsters (a ford, a nest; people or the dead only from a lore group whose `npc_encounters.json` row gives `on_ways` with its local reason) within reach of the way at Skyrim's number a km along its roads, 69 m from anything a place built, and the check fails a way short of them (`tools/newworld/ecology/foes.py`; docs/design/ecology.md, Encounters on the ways): a hostile counts only where its record attacks and its reach covers the way: its attack radius whenever its aggro radius behaviour is on, whatever its aggression (Skyrim's wolf is aggression 0 with a 21 m radius), and a kind a `relabel` row calls calm never counts; read each record's AI data before counting a kind as one the player meets. `{"op": "foes", "mode": "spacing"}`, every road, path and stretch of open land of bands D1 to D5 given encounters of the same kinds at the cell's band, so a traveller meets one at the band's spacing (`newworld/sources/encounter_spacing.json`; docs/design/ecology.md, Encounter spacing); a change to how dense the world's hostiles are is judged by `python -m tools.newworld.ecology.spacing measure --eco <the lane's ecology>` against that section's targets, before and after. A foes row always stands last in ecology_patches.jsonl and its laying stays in `tools/newworld/ecology/waylay.py`, never in a module an earlier row reads, so the stage's prefix cache serves every row before it and a foes change reruns the foes rows alone. `{"op": "relook"}`, every placed hostile person drawn from a look whose winning record (the load order's last override) is Unaggressive or is a test actor of Skyrim's redrawn from its group's looks in place (`tools/newworld/ecology/looks.py`); a look added to a people group in `bindings.json` is checked first by `python3 -m tools.newworld.ecology.looks audit` (aggression above 0, no `Warehouse*`/`Test*` editor id), as the patch check fails one that is not. The
  approach row stands before the landing row, so its insects get their landing markers. It reads each built place's
  arrival, ways in, walks, own ground and own critters, so a place's change to those makes the stage stale; the
  stage's check fails a built place with a hostile nearer its arrival than Skyrim's median, or a point of its walks or
  a way in without a day insect or bird near (the place check's own small-life test, run here over the world being
  made, so a row that thins a place's life fails in the lane), any approach actor,
  and any other wild creature on a place's carried ground. Every creature
  behaves as its author made it, as a carried building keeps what its maker gave it: the writer copies its record's
  aggression, confidence, assistance, ring, factions and packages and changes none of them; a kind the plan calls calm
  is bound only to records its authors made Unaggressive (an aggressive record left out and its copies swapped for a
  calm record of the same animal), a kind whose records all attack is hostile (`relabel`), and any other behaviour is a
  `behaviour.override` in the kind's bindings row with its `why`; read each author's record before binding a kind, and
  the world's read-back fails a copy unlike its author's without an override (`verify.py` `behaves_as_authored`;
  docs/design/ecology.md, Behaviour as its author made it).
  A swap or remove may name `cells` to act there only; every row names `why` and `by`. Before it writes, the stage
  prints each row's count (swapped, removed; kept, added, removed per replaced cell); `python -m
  tools.newworld.ecology.patch plan` prints the same without writing. With no rows the patched ecology is the base
  byte for byte. Its checks are the creatures' own: the patch check (every row no patch touches the base's to the
  byte, form ids given once), the placement and harvest checks, the roster and the animation audit (a mod's
  creature on a vanilla race whose gait and voice are jarring for the animal fails unless reviewed onto its allow
  list), the loot check among them, which reads each kind's shown name from the same bindings row the stage writes. A
  lane that changes a row, an op, a kind's name or a rule the ecology reads (a region's roster in
  `newworld/sources/ecology/regions/` among them) runs `python -m tools.newworld.ecology.patch lane` under
  `tooling/job_guard.sh` before it lands: the stage and every one of those checks over its rows, into a scratch
  plugin folder beside main's, main's game files untouched; it lands only on all PASS. A new `remove` row stands just before the first `foes` row, below every row
  that shares animals out (above one it moves the animals of cells far off, and the lane fails it), and one that takes
  nothing out is named wrong and fails too. New `remove` rows alone are proved with no lay: `lane --removes` runs every check on main's standing
  output less those creatures and fails on any fault main's output has not already (about three minutes). A region's roster also names
  the soundscape's insects and birds, so the same lane runs `python -m tools.newworld.soundscape design` and commits
  `newworld/sources/soundscape/regions.json` with the roster. A count of what was
  laid proves nothing the checks hold (bands, caps, the prey gap, the roster). An op that lays or moves a creature
  tries each spot by the placer's own test (`place.RowJudge`, the check's `row_faults`), gives it the band actor of
  the cell it lands in, and counts every actor of that cell against the band's cap.

  A creature's shown name is one row: `shown_name` (and `shown_replaces`, the author's word it replaces) on the
  kind in `newworld/sources/ecology/bindings.json`. The `ecology-patch` stage writes it on the kind's band copies
  (the base's actors are never placed again, so a rename reaches them only there), the places
  writer on the world file's records, and the loot check reads the same row: a renamed kind's copies must carry that
  name and fail with the author's. A lane that renames a kind runs `pytest tools/tests/test_newworld_ecology_loot.py`
  and the small world, whose esm stage runs the loot check, before it lands.

A patch is re-run alone, and its staleness never reaches the base. The base is made again only when the owner asks
for it in so many words (section 11).

## The order of work

| Step | What | Where |
|---|---|---|
| 1 | Measure before you set a rule; check the change against what stands on the ground | sections 1 and 2 |
| 2 | Make the change at its source: a change of ground is a patch | section 3, and [changes.md](changes.md) |
| 3 | Read the plan: the base fixed, which stages are stale and why, which patches are owed | section 4 |
| 4 | Run the stale stages on the small world, and mend what it finds | section 5 |
| 5 | Run the rebuild once, under the job guard | section 5 |
| 6 | Mend a red check at its cause and run again | section 6, and [checks.md](checks.md) |
| 7 | Commit what the run rewrote; bring the play machine's copy, the built places and the LOD level, in that order | section 7 |
| 8 | The owner's walk check | section 9 |

The order of the stages is the command's, never yours: no stage is run by hand, and no check is saved for the end.
Lanes working beside a build: section 8. Weighing a review's findings: section 6. Costs: section 10. A new base,
only on the owner's word: section 11.


## A world plant moved at a place

A tree or plant the world placed is moved at a place by the place, never by the world: the place clears the world's
placement there (`clear.jsonl`, `veg.clear`) and carries the same base as its own row at the new pose (`world: {base,
pos}` naming where the world had it). A rebuild of the world keeps placing the tree there and the place keeps
clearing it, so the move is never undone. A tree's depth is set by how the placer seats its kind (step 7, `audit.seat`,
from the base's own mesh): a trunk tree stands with its foot ring at the ground, and a canopy tree whose trunk is
closed all round above root arches or buttresses stands with the trunk's base there (the lowest level where every
sector of the cross-section holds surface, `audit._trunk`), the arches below it going into the ground. A depth the
owner corrects on trees of one such type is therefore a change to that rule, read from the mesh's real triangles and
proved by a before and after table of the seat of every base placed (only bases with real roots move). The sink
window (`python -m tools.places tree_rules` lists his sent tree notes by type with the window each would set and how
many placed trees the next rebuild reseats; `--apply` sets `flora_base` `sink_lo_m`, `sink_hi_m` and `sink_m`) is the
seat only of a kind step 7 leaves to it (the "low" measure: plants without a trunk). Neither reaches the world
except in the cells a `flora_patches.jsonl` row names, so a rule or window change comes with the row naming the cells
that hold the changed bases.

## 1. Measure first

A threshold, a profile or a limit comes from a measurement of Skyrim's own data (decision 0034), taken before the
rule is written and kept with its number in `docs/research/` or `docs/design/`. A rule with no measurement behind
it is not ready to build. Every distance and height in it, and in any finding or report, is in game units with
its metres beside it ([place-system](../place-system/SKILL.md), The working method).

- The reference ground is `out/newworld/terrain_ref/tamriel_h.npy`; `python3 -m tools.newworld.terrain_quality`
  and `python3 -m tools.newworld.terrain_character` measure Skyrim beside ours.
- Banks and the water's edge: the navmesh walks ground up to 45 degrees. A patch that shapes a bank keeps it within
  that limit, against Skyrim's shores ([relief research](../../../docs/research/world/nw-02-walk5-relief.md): held
  ground and banks).
- Ground and roads: [ground research](../../../docs/research/world/nw-02-walk5-ground.md). Water's look and seams:
  [water research](../../../docs/research/world/nw-02-walk5-water.md). Air and mist:
  [the atmosphere design](../../../docs/design/atmosphere.md). Far view and teleports:
  [far-view research](../../../docs/research/world/nw-02-walk5-L.md).

## 2. What a change may not break

- **The base stands.** No change regenerates the province's ground or the world's plants: the base stages are never stale, whatever a
  place, a road, a person or a note says, and `rebuild.sh plan` says so on its first line ("the province's ground:
  fixed base, never regenerated"). A base output that differs from its pin is shown as `broken` and the run
  refuses: it is restored (from the bucket or a copy), never rebuilt.
- **A change of ground is local.** A patch changes the cells it reaches and nothing else: the `ground-patch`
  stage writes a patched row beside the base's (`out/newworld/plugin/patch/land/`), byte for byte the base's
  outside the patched cells, and its check proves it. The world file's writer reads a patched row in place of the
  base's, and the file's own check holds a patched cell to its patch and every other cell to the base.
- **The owner's water stands.** The waterline, the water kinds and the owner's water edits are the base's. A
  patch never moves the waterline; a change to the water itself is a new base (section 11).
- **One frame.** Every raster and position is the picture's own pixels and world units, whatever the grid's
  size: a tool finds a sample through the game files' origin (`build.json`, the landcover legend, `units.Grid`),
  never by an index it kept. A new consumer of the grid gets a row and a test in the
  [frame audit](../../../docs/research/world/nw-02-walk5-water-frame.md).
- **The same inputs build the same bytes.** Noise, rounding and seeds are anchored to the picture's grid, so a
  wider scope moves no ground, and a stage run twice on the same inputs writes the same output: the placement
  places the same references, a patch applied again writes the same rows. The world file comes out the same bytes
  however often its map data is applied.
- **A change proved to leave a stage's output as it was** is recorded, not rerun: one row a read in
  `newworld/sources/rebuild_same_output.jsonl` (the stage, the read, the digest its record holds, the proof). The
  proof is one of: the stage run on a copy of main's output and its files compared, every one the same; the stage's
  command run in the lane's own tree over a tracked output (the database: `build_db`, then `git status` clean); or
  the changed lines guarded by a value no input of the stage holds (a `floor` key no shard carries, found by grep).
  Then `rebuild.sh rekey` in the main tree takes the record as current under today's digests and fills the narrow
  runs' stores from the standing output. A lane that commits a stage's tracked output it rebuilt by hand (the
  database) writes this row in the same commit. A change with no such proof runs its stage.
- **Ids stay.** Form ids are registered, never renumbered: `newworld/sources/world_formids.json` holds the id of
  every land texture, water type, blend, region and copied base by its name, a new one takes the next id of its
  kind's block, and an entry is never edited or removed. Cells and atmosphere records are placed by formula, and
  a placed reference's id follows from its lasting identity (the cell the rules put it in, its base and place
  there), so an edit or a re-place of its neighbours leaves it. The rebuild commits the ids the esm stage gives
  the moment its commands end (`record_adds`); a run that prints `NOT COMMITTED` is followed at once by
  `tooling/lane_commit.sh -- newworld/sources/world_formids.json`, before anything levels the main tree.
- **Every allocator keeps to its range.** `tools/newworld/idspace.py` is the one table of the world file's form
  ids: each allocator's range, sized for the province, none overlapping. A new kind of record takes a new row
  there and gives ids inside it alone; a range is never moved once a build has shipped its ids.
  `python3 -m tools.newworld.idspace` prints the table and judges what is built.
  Commit the file after a run that added ids (section 7).
- **Roads carry no grass, and the ground lights true.** Any opacity above zero grows the layer's grass at full
  density: the engine grows a grass-bearing texture's grass wherever its weight on a land triangle's vertices is
  above 0, however heavy the road layers over it (0.02 grows dense reeds on a road painted whole); only an exact 0
  leaves the ground bare, as Skyrim.esm leaves its grassy layers exactly 0 on its road cores. So every grass-bearing
  layer is exactly 0 on every land vertex of every triangle a road's or a walk's walked corridor touches: its half
  width plus the widest land grass's sideways reach (`roadpatch.GRASS_REACH_M`: OBND half extent x (1 + height
  range), held by `grasscheck`), then every vertex sharing a triangle with it (`roadpatch.tri_ring`, the SE-NW
  split), about 6 to 7 m bare on a minor road. What the grass held there moves to its texture set's grassless twin
  (Skyrim's NoGrass twins: our own `ANW_Ground_<id>~nograss`, the same texture set with no grass, given a material
  index the base never paints, `roadpatch.twins`), so the verge keeps its colour and the road's edge is no stripe;
  where a quadrant has no free slot for a twin, the grassless layer heaviest there takes it. A quadrant a road
  reaches stands on a grassless base (the base's grass grows over the whole quadrant; `GroundTextures.cs`,
  `tools/newworld/world/groundtex.py`, `newworld/sources/ground_textures.json`, whose `grass_on_road_max` is 0).
  The road paint patch lays it and `roadclear paint` fails on any byte of grassy weight there, on the paint the
  world file writes; a change of the rule is the `road-paint` stage and the world file after it, then a places build
  over the new world file. Every ground texture set names a real normal map; a source's set
  that names its colour texture there (BM&V's) takes the one that file gives it. No quadrant is written with an
  alpha layer that weighs nothing anywhere: xLODGen bakes such a layer over the whole quadrant, a hard square of
  its texture in the far terrain and on the map. `python -m tools.newworld.world.groundtex` checks all three, on
  the world file after the `esm` stage and with the places plugin.
- **A terrain need is mended by a patch, not waved through.** `terrain_needs` judges every place's need on the
  base and fails on a failure that `newworld/sources/terrain_needs_accepted.json` does not name. A failing need at
  a drafted place is met by the place's own ground (the skill `place-site`); a row is added to the accepted file
  only when the map gives the place no such ground, with that reason, the judge's own words for the failure
  (`reason`) and the value it was measured at (`bound`).

## 3. Make the change at its source

Change the source file, the rule's code or the database's source, never an output. [changes.md](changes.md) names,
for each kind of change, the source to edit, the stages it makes stale, the stages it leaves alone, and what
follows on the other machines. The plan (next section) is the authority: the table tells you what to expect, the
plan tells you what is so, and it knows only what each stage's `reads` in `tools/newworld/rebuild.py` lists. So a
change that makes a stage's tool read a file or import a module it did not before (a new table, a `stylesdb.py`)
adds that file to the stage's `reads` in the same commit, every module it imports at any depth (a read-back's
`esm.py` too, a shared helper imported inside a function too, such as `tools/places/draft/rowcache.py`). After any
edit to a stage's tool, and for a new stage, run `python -m pytest tools/tests/test_newworld_rebuild.py -k
"reads_the_code and <stage>"` (half a minute): it names each file the `reads` leaves out. A stage's tool never imports another stage's code: the
code both need moves into a module each stage reads.

A change of ground is a patch, never a change to a base stage's rule or source:

- **At a place**: the place's own files, by its place build (the skills `place-site`, `place-change`). A place's
  footprint, a pad, a bank, a sap hollow, a path's paint: all are the place's patches, built into the place layer
  over the cells the place covers. The world rebuild does not read them as ground.
- **Outside any place** (a landing, a bank a walk fault names): one row of
  `newworld/sources/ground_patches.jsonl`, in a place's `land.jsonl` form with an id and a reason:

      {"id": "patch.0001", "by": "agent", "why": "...", "cell": [cx, cy], "verts": [[row, col, dz], ...]}

  `row` from the cell's south edge and `col` from its west edge (0 to 32), `dz` in game units added to the base's
  height. Every row is applied to the base each time, never over another patch's output, so removing a row returns
  its cells to the base. The `ground-patch` stage, then `esm`, run; nothing before them.
- **A road the database gains** after the base is not in the base's landcover or paint: the plan lists it as an
  owed patch. Its row in `newworld/sources/roads/builders.jsonl` says what gives it its ground: the road stages
  (class `main`) or the places it joins (class `place`). How a road is added, and the check that every settlement
  has one, is the Roads row of [changes.md](changes.md).

The province's magic table (`newworld/sources/magic/magic.json`) is read by no stage: the place skills read it,
and what it gives a place reaches the world as that place's research-record gives (`db` stale). A magic mod is a
stack change like any other (a row, its shutdown quests in `mods/allowed-quests.json`, the stack's checks); its
spells reach the game by the magic patch in `plugin/`, never by the world file.

A change to a place's record (its position, footprint, whether it stands on water, its terrain needs) never
reshapes the base: the place's ground is met by its own patch.

Which places have a world map marker, and of what type, is `tools/newworld/world/mapdata.py` (`MARKER_TYPE` by kind,
`MARKER_TYPE_OF` by place). A change there reaches the game without a world rebuild, by the marker plugin laid after
the world file, as Dawnguard and Dragonborn add markers to Tamriel: ArgoniaMapMarkers.esp, kept as Spriggit YAML in
`plugin/ArgoniaMapMarkers`. It holds only what the built world file lacks: a new marker as a reference of its own, a
changed type as an override of the world file's reference by its form id, each in an override of its worldspace and
persistent cell copied from the world file, and nothing else. Its description carries the world file's sha256, so it
stands over that file alone. After the change, in the lane:

    tooling/job_guard.sh run markers -- bash tools/ArgoniaPlugin/plugin.sh markers   (ARGONIA_NW_ROOT=<main tree> in a worktree)
    tooling/job_guard.sh wait markers

It makes the map data fresh from the places in a scratch copy, writes the plugin, serializes it into the YAML,
round-trips it clean and checks the world file and the plugin together; it ends "the world file and the marker plugin
hold every marker as the places give it". Commit `plugin/ArgoniaMapMarkers` and `plugin/ArgoniaMapMarkers.formids.json`
(a place's form id there is never changed or removed) with the change. Then `bash tooling/map_check.sh <the lane's
tree>` exits 0 with no `owed:` line. A line `FAIL` left is a marker the world file already holds that the change
moved or dropped, a fault to mend in the change. The rebuild's `markers` stage writes the plugin again over every new
world file, so a rebuild that gives the file every marker leaves the plugin with no record. A record of ours that names
a world-file marker by form id is written by that stage too: the settings page's lists, the FormLists
ARG_CitiesOnMap and ARG_MapMarkersRetired (`python3 -m tools.newworld.settings_cities fix`, then `check`), since a new
world file numbers its markers afresh; any other such record is added to the stage the same way, never left to a seed
run by hand. A script never takes a list of world markers as a property: a save keeps the values a property was first
given, so a game already running would keep an old list. The script reads the list as a FormList record by
`Game.GetFormFromFile(<id>, "Argonia.esp")` each time it runs. The flags a save holds of a marker (its visible flag
among them) outlast any list that dropped it, so a marker a list once showed goes in the retired list, which the
script passes to `ArgoniaLocalMap.HideIfUnfound` to hide it again unless the player found it.

## 4. Plan

    tools/newworld/rebuild.sh plan

Its first line names the base: "the province's ground: fixed base, never regenerated", with the base's stages, the
date it was pinned and its terrain build. Then the order (derived from what each stage reads and writes) and each
stage's state:

- `base`: one of the province's ground stages, its outputs the pinned base. It never runs.
- `broken`: a base stage whose outputs on disk are not the pinned base. The run refuses until they are restored.
- `current`: what it reads is what its last green run read. It will not run.
- `stale`, with the reason: the inputs that changed, a missing output, or an output that names another build. It
  runs.
- `follows` a stale stage: it runs only if that stage changes something it reads. A stage whose inputs come out
  the same bytes is skipped at its turn.
- `proved`: the rebuild has no record of the stage, and its own tool proves its output was made from today's
  inputs. Its checks alone run, and the run marks it; from then on it goes stale by everything it reads.

Last come the owed patches: ground the database names that the base does not hold (a road added since), each with
where its patch belongs.

A small change costs a small run. The plan prints, under each stale stage, what it redoes (`redoes:` a counter's
cells, or the whole province). Before saying, or accepting, that a stage must run whole, read that line and the
plan's reason for each stale stage and ask whether the changed input reaches that stage's output:

- The stage reads more of a file than it uses: name only what it uses. A field list (`refs.jsonl#pos`), the cells a
  position falls in (`#cells:pos`, for a stage that works per cell), which files exist (`#exists`), the columns of a
  table (`db:place[id,world_x]`), or another stage's output by its content digest (`relief/read/done.json#content,off`,
  never a record of that stage's inputs), the fields of every row of a set of shards (the creatures read the plants'
  `refs/flora/cy*.jsonl#x,y,cls,base,cell,key`, so a re-seat leaves them current), what the reader's own functions return from a file
  (`map/teleports.json#fn=tools.newworld.ecology.place:landings,held_cells`: the ecology and dressing take the
  landings and named cells, never the creature spots those functions leave out), or a check of the read-back by the
  code of the groups it runs (`verifygroups:relief`, which `check_code_specs` gives a `verify --only/--skip` check), or the
  named definitions of a module and all they reach across modules (`defs:tools.newworld.place.seat:mesh_points`:
  the dressing runs that one function of the seating code, so a change to the seat rules beside it leaves it current).
  Add the old name to `WIDER` in `rebuild.py` and run `rebuild.sh rekey` once in the main tree: it records again,
  under the narrower names, every stage that was current, and runs nothing.

- The changed thing does not reach the output (a constant of the navmesh's shard reading in a file the plants'
  placing also imports): the stage's reads are too wide. Cure it in the stage table before running: move what the
  stage uses into a file of its own (`tools/navmesh/pose.py` holds the pose geometry the placement uses, apart
  from `placed.py`'s shard reading), point the stage's reads at it, and add the stage to the test that holds the
  reads narrow (`tools/tests/test_flora_patch_keys.py`). Never wait a whole run out.
- The change reaches only some cells: the stage keys each cell on what that cell reads and redoes only the cells
  whose key moved (the flora patch: `patch.cell_key`, its common reads, the cell's own base rows and the ground in
  a window round it, results in `out/newworld/cache/flora-patch-cells`; the navmesh: `placed.row_key`; the relief's
  paint: windows round the wanted cells; the road pieces: `roadpieces.road_key`, one road's spine, builder row and junction
  cut over a common key, each road's pieces kept in `out/newworld/roadpieces-roads`; the mist: `mist.row_key`, one cell row's
  samples, cells and flora counts, rows kept in `out/newworld/cache/mist-rows`; the road paint: one row of cells' paint
  and the next row's, its fields and swathes and the laid ways within reach, rows and the province's swathe lattice kept
  in `out/newworld/plugin/patch/tex-cache`). Such a stage is given its counter in the same commit (`redo=` in the stage
  table, a command printing `{"redo", "of", "unit"}` that builds nothing: `tools.navmesh count`, `roadpatch count`), so
  the plan says its units, never "the whole province"; a new cache is filled once in the main tree before the run that
  first uses it (its plan or count run there), so that run pays only the changed units. A whole-province read in the common part of such a key (the place table:
  `patch.common_key` leaves it out, as the placing reads places only through the road dressing a patched cell takes
  from the base) misses every cell at once (so does a record whose key carries another stage's inputs, as the relief read's
`done.json` does: the cell keys hash the heights and layers themselves), so before a world run, for each stage the plan calls stale by a table
  or a code change, name which part of its key that input enters and how many cells it moves: one cell's or a
  window's rows only, never the common part unless every cell's output truly depends on it. A stage that redoes the
  province for a one-cell change is given such a key, proved bytes equal to a whole run's on a copy (its shards
  against main's with `cmp`), with a test (`tools/tests/test_flora_patch_place_key.py`). When the keyed stage starts reading the world (`P._init()`, the ground, the keys), every existing test that runs it gives it a world of its own in the same commit (`own_world` in `tools/tests/test_newworld_flora_patch.py`: the plan's ground, `_init`, `common_key` and `cell_key` set by the test): the tests run on a tree whose `out/` is empty, so a test reaching the real world reads files a clean tree has not got. The code part of a
  per-cell or per-row key is the definitions that make the kept bytes and all they reach (`codekey.defs_code`: the
  navmesh's stitch salt over `stitch.run`, its rows over `placed._row_job,row_key`, its check memos over
  `checks._cell` and `province.seam_open_edges`), never a whole file's bytes: an edit to a reader or a check beside
  them keeps every cell (`tools/tests/test_navmesh_code_keys.py`). When a key's code part is narrowed, the kept
  cells are carried over, not rebuilt: build a sample of cells with the old and new code, compare bytes, then take
  a cell kept under the old key computed from the old code's revision (`navmesh/memo.py` `LEGACY_REV`) and write
  it back under the new key.
- A file that holds none of the fields a stage reads is no file to it: a new place's `place.json` with no `fit` yet
  leaves the readers of `place.json#fit.anchor,radius_m` current, as their code passes such a place by. Code that only
  refuses a wrong interpreter (`tools/venv_guard.py`, imported by a package's `__init__`) is no code of a stage's
  (`codekey.GUARD`); a new module of that kind is named there in the commit that adds it, or every stage goes stale.
- Only then is a whole run said to be needed, with the measured reason (the world file is written whole: section
  10 gives its seconds).

The rebuild keeps one record for each stage (`out/newworld/rebuild/<stage>.json`), written only by a run: that the
stage's commands have started, that they are done, and, when its checks are green, the key of everything the stage
read. A run that was killed or went red part-way through a stage leaves that stage stale, whatever is done to its
inputs afterwards. A stage with no record is current only when its own tool proves it: the record the tool left
beside its output, computed again from today's inputs, is the same (the placed refs, the cells). Matching build ids
are not proof. A stage that cannot prove it runs. Never write a record by hand, nor the base's pin.

The placed refs and the world file each skip, or resume by row, on a key of their own that covers less than their
stage reads. The rebuild hands each its own key for the stage (`tools/newworld/keyed.py`, `world.sh`), so a stage
the plan calls stale is always built again and a stopped run resumes where it stopped. Run by hand, each tool keeps
its own key.

Each check has a key of its own: the game files it judges, what the stage's checks alone read, and its own code (the
module it runs, what that module loads and the modules it calls inside a function, `code:<module>`:
`tools/newworld/codekey.py`). A changed check runs alone on the standing output; a check whose key stands is not run
again. The read-back's `verify` goes further: it is told the game files it judges, and each of its groups is keyed by that
build, the dump and the group's own rows and what they use, so a row mended in one group runs that group alone (the
others give their kept rows, `out/newworld/verify/groups.json`), and the dump of the world file is made again only
when the file or the dumper changes. The compiled tools are known by the digest of the sources they were compiled
from, which every build of them writes beside them (`sources.sha256`): a build of the same sources anywhere leaves the
`tools` stage current. A result kept by the place build's row cache (`tools/places/draft/rowcache.py`) holds only
what the step makes, never its timings or anything else that differs run to run: the shared test makes every kept
result again and compares, and the cache refuses a result holding a `times` key.

A tool that hashes its own file into its key (`place/place.py`) goes stale with any edit to that file, a comment
included: its whole output is built again, and everything after it. Put what is not the rule itself in another file
(`tools/newworld/proofs.py` and `tools/newworld/keyed.py` hold those tools' proofs and the rebuild's key for that
reason).

`plan` reads each file once and remembers its digest while the file is untouched; `run` reads every file it
decides on. A read names exactly what its tool reads: the fields of a file (`<path>#<field>,<field>`, a dotted name
for a field inside a field, each row's fields of a `.jsonl`), the columns of a table (`db:<table>[col,col]`, or
`[-col]` for all but those), or some rows of a table (`db:<table>{col=value|value}`): the stage then goes stale by
those alone. A note, a person's words or a record's prose never marks a stage stale that does not read it.

## 5. Run

The small world first, before any full run:

    tools/newworld/rebuild.sh small

It cuts one 16 by 16 cell block of the real build (`tools/newworld/small`: three regions, still and flowing water,
forest, rocky upland with cliffs, a road with a junction, a place at the water) and runs the stages from `land` to
`readback` on it under `out/newworld-small/`: the same commands and checks, each tool's paths pointed at the small
world, nothing under `out/newworld/` written (the run ends by proving it). On the block the ground stages run: the
block's base is made from the cut, and its own patches (`out/newworld-small/ground_patches.jsonl`, absent until a
test writes rows) are laid over it as over the province's. Twelve stages from nothing take about two minutes; a
stage whose inputs stand is not run again.

- A red check marks its stage and the run goes on, so one run shows every fault. Mend each at its cause and run
  it again until it is green.
- A lane runs it in its own worktree: it reads the main tree's build and writes `out/newworld-small/`.
- `rebuild.sh run` refuses a stale stage whose code is not the code of a green small run, and names it. Every
  green small stage of every tree (a lane's worktree or the main tree) writes its code's digests to
  `~/.argonia/state/small-green.jsonl`, and each tree's small stamps are read too: a lane's green small run of the
  same code proves the stage on main, so main never runs the small world again for it. A stage whose code stands is
  not asked to be proven again; the small run itself runs only the stages its stamps call stale.
- An input a stage or its checks read that is not there, and that no stage of the run makes, refuses the run before
  anything starts, on the small world and in `preflight` alike, naming the file and the stage that writes it.
- What the block does not prove, so what a full run still risks: memory and time at the province's size; the
  province's connectivity (settlement paths, landings, the walk checks' anchors); the rows that count the province
  (mist densities, regions read apart); and every rule on ground the block does not hold (sea, coast, the margin,
  the cells beyond the picture).

Then the full run:

    tools/newworld/rebuild.sh preflight
    tooling/job_guard.sh run nw-rebuild -- tools/newworld/rebuild.sh run
    tooling/job_guard.sh wait nw-rebuild

- A world rebuild runs only when the owner has asked for one. Run it in the main tree, level with `origin/main`.
  One rebuild at a time, never beside a place build or a studio finalise: they read and write the world file and the
  places it rewrites (a dependency, not a memory limit; memory is admitted by measurement, `tools/places/heavy_lock.py`). `preflight` proves all of that, the base
  against its pin, the inputs, the accepted records, the small world's proof of every stale stage's code, the disk
  and the memory, and that every stale stage's tool starts; `run` runs it first and starts nothing if it is red.
- Before a run that reaches a long stage (`navmesh`, `esm`), clear what can be cleared first: `make check`, and
  the navmesh's fast test for a change to the placement or the navmesh ([checks.md](checks.md)).
- The run waits its turn and never refuses for it, and holds nothing while it waits. It waits while a stage tool or
  another rebuild works in the main tree, and while a file its stale stages read is not `origin/main`'s (the main
  tree levelled by `tooling/level_main.sh`; the rest of the tree, a ledger line or another lane's work, is no concern
  of it); then its preflight; then one admission (`tools/places/heavy_lock.py`) grants it its largest stale stage's
  measured memory and the world alone, together, in turn by age. Memory and the world are one decision for every heavy
  job: a place build or check, a database build and the shared test's pass declare that they read the world, a studio's
  look daemon that it reads none, and none of them is admitted while a rebuild writes; a rebuild is not admitted while
  any reads, and no reader is admitted after an older rebuild that waits and fits for memory. The shared test's pass is
  admitted once for the world and its place builds and checks then queue for memory alone under its grant: a step of
  the pass goes past a waiting rebuild as soon as its memory fits, so a run that waits for the pass waits only for the
  pass to end, and `heavy_lock status` says "queue cycle" only of a step that fits for memory and still waits. A stage of
  the installed mods (`python3 infra/gpu-box/stack.py stage`, and `stage --again <mods>` to lay a mod with a file
  missing whole again) is a writer too: it takes the world for writing itself, so it never runs while the shared test
  reads the staged plugins and models; it is started under `tooling/job_guard.sh`, and the mods are never thinned. Admitted,
  the run checks once more that its files are `origin/main`'s and gives both back for another turn if not. The places
  stood on the old world are then brought level (section 7, step 5) before anything else reads them.
- The run starts each stale stage as soon as the stages it reads from are done, side by side where the machine's
  memory allows. Every cheap check (the needs, the relief rows, the teleports' landings, the placement check, the
  edits' check, the patches' check) is green before the navmesh starts, and the read-back of the written file is
  the run's own last stage.
- A stopped run is resumed by the same command: stamped stages are current, the stage that was stopped runs
  again, and the long stages keep the rows and cells they had built for it.
- `run --to <stage>` runs only what that stage needs. `run --force <stage>` runs a current stage again; it refuses
  a base stage.
- `run --patch <stage>` runs a patch stage over its output as it stands: the stage, the stages it waits for (the
  tools) and the stages that read what it writes (the read-back, the upload). The stages it reads from are left as
  they are, stale or not. The one exception is a stale stage whose output the shared test checks the world file
  against, made fresh from the places (`map`: `REMADE_ELSEWHERE` in `rebuild.py`): it runs with the patch when it
  feeds a stage the run makes again (the world file), so the file carries today's markers. A stage's output is computed from every file
  and module its `reads` name in `rebuild.py`, and `rebuild.sh plan` names, for each stale stage, the inputs that
  changed (a change to `tools/newworld/teleports.py` makes `map` stale, as the landings and markers are computed
  there). The patch stages are those marked `patch` in
  `rebuild.py`: `border`, which lists each worldspace's border region in its cells and gives each worldspace the
  blank map cloud and its map pan box (docs/design/worldspaces.md, Borders in the cells, The world map's cloud). A
  pan box is its border's box with `worldspaces.SOUTH_MARGIN` cells more on the south, as Tamriel's is
  (`worldspaces.pan_box`); a change to a pan box is made there and reaches the world file by this patch, never by a
  rebuild, and the stage's check fails while a worldspace's MNAM differs. The small world takes the same flag (`rebuild.sh small run --patch border`) and proves the
  stage's code first, as for any run. A change to a patch stage's own code is shipped this way, without waiting for a
  world rebuild.
- Never run a stage's tool by hand in the main tree to move the game files on: the plan cannot tell what it read.
- The run ends with a summary: stages run, stages skipped, checks passed and failed, what went stale beyond
  this build, and the tracked files it rewrote.

## 6. A red check, and a review's findings

A red command or check stops the run there: nothing new starts, the stages already running finish, and the
check's own lines are printed (`out/newworld/rebuild/logs/<stage>.log` has the whole output). Every check of a stage
runs, red or not, so the lines name every failing row in one pass.

1. Read what the check proves in [checks.md](checks.md). A check reads the written output, never the plan that
   made it.
2. Mend the cause in the stage that owns it (a rule, a source, a tool, a patch). The world is never bent to pass a
   check and a check is never loosened to pass a world; a limit changes only with a new measurement (section 1). A
   fault in the ground is mended by a patch over the cells that hold it.
3. Run the same command again. Only the mended stage and what follows it run; if the stage's commands stood and
   only a check's code or reading changed, that check alone runs, and in the read-back only the mended group.

A review of the world, its LOD or a place ranks each finding by what the player would notice in the game.

- A fault that breaks the game or is plainly seen is mended, whatever it reruns.
- A fault the player would not really notice is mended only when the mend is cheap and reruns no long stage or
  step. Otherwise it is written as one line in the current phase's file in `docs/phases/`, and the work goes on.
- A mend is proved on the small world (section 5, and the skill `world-lod`, section 4) before any long job is
  run for it.

## 7. After a green run

What stands on the world file is brought level in this order, each step only when the run's summary lists it as
stale beyond this build. The order keeps every long job on a world file that can no longer change.

1. The tracked files the summary lists (every stage's tracked output: the marker plugin's YAML and form ids,
   `mods/dependencies.json`, tables under `newworld/story/data/db/`, `newworld/sources/world_formids.json`) are
   committed the moment the run ends: a green run in the main tree commits them itself with `tooling/lane_commit.sh`
   and says so; after a red run, or where it prints `NOT COMMITTED`, commit them by path at once, before anything
   else. That commit starts the shared test, so no pass judges main's old copies against the new world file.
2. The Atlas is the lead's to republish, never a lane's: a landing that changed what it shows records it as owed,
   and at the next tick, which prints it as owed, the lead runs `python3 tooling/pages.py owed --out <a new folder in the scratchpad>` on the levelled main
   tree, which builds it once and prints the changed files, the url and the version to publish over; then publishes and marks it (below). A change to the page's own code is checked in the lane like this before it lands; the publish stays the
   lead's. A row written of the Atlas's sources gives each path as it stands in the repository (the worldspaces plan
   is `out/newworld/plugin/worldspaces.json`; `tooling/tests/test_dead_paths.py` refuses one that does not exist).
   The Atlas is a page and its files (index.html, js/, css/, places/, stills/, tiles/, the water files):
   - build: `~/.argonia/venv/bin/python -m tools.newworld.map_page` (it refuses water rings that are open or off
     the map); `pytest tools/tests/test_atlas_*.py tools/tests/test_newworld_atlas_state.py` (the page's script
     parses);
   - look: serve `out/newworld/map` with a static server and open it in the browser tools: no console error, the
     places and search work, the water layer on at several zooms;
   - publish (the lead) with `publish_files` exactly what `owed` printed: the files (frozen copies, so a later build
     changes none of them), the `base_version`, and `remove` for what the build no longer has. The server refuses the
     publish when anyone published in between; then read what is live before anything else;
   - mark: `python3 tooling/pages.py mark atlas --version <the version the publish answered>` records that build as
     published and commits `tools/newworld/atlas.json`; where main moved since the build, the page is owed again for
     what is newer.
   The page names the terrain build it shows (its id, date and heightmap checksum, with the height under the pointer) and the builder refuses a heightmap that is not that
   build's own.
3. Prove the world file settled: `tools/newworld/rebuild.sh settled` exits 0 when the main tree is level with
   `origin/main`, no stage is stale, no rebuild runs and no lane's worktree holds a change to a source of the
   world file (of a built place's files, a change to the fields the world reads: [changes.md](changes.md)).
   Otherwise it names what is owed: land or wait for that lane, bring the tree level, rebuild.
   Nothing below starts on a world file that is not settled.
4. **The play machine's copy.** `tooling/update_play_machine.sh` is the one command that puts the world file on the
   play machine, and nothing else writes the world file but this skill's runs. A run that wrote it starts the shared
   test as it ends, which checks main against the new file (a ready mark is of the files its checks read); the update
   sends the world file exactly as those checks read it, under the world's lock, or sends nothing when it was
   rewritten since. Never make the map or apply anything to the world file by hand or on the play machine's side
   (`lod.sh map`): a world file changed outside a run is one no check has read, and the places' copy refuses it. The
   shared test's map check (`tooling/map_check.sh`) makes the map data fresh from the places and reads the world file
   and the marker plugin (section 3) together against it: a marker held by either is present. A marker neither holds
   is listed as `owed:` to the marker plugin, never a fault, and `plugin.sh markers` writes it. The plugin's own faults
   fail: written over another world file (its key), a record that is not a worldspace, a cell or a map marker, an
   override that is not the world file's own record, and a marker in both files. The update carries the marker plugin
   with the places' game files: the shared test builds it from its YAML (`plugin.sh markers-esp`), puts it into the
   checked game files only when `plugin.sh markers --check` passes against the world file it sends, and the copy lays
   it at `ours/newworld/ArgoniaMapMarkers.esp`, straight after the world file (stack.ps1). A plugin added to or moved
   in that load order (`$OursPlugins`, and start_check's copy) is changed together with every test that pins the list,
   run whole before landing: `pytest $(grep -rl stack.ps1 tools/tests tooling/tests)`. A marker the built map data holds
   and the world file lacks or has wrong is a fault, said first by the update: cure it with `run --patch` over the
   stage that moved it, never by hand.
5. **Each built place whose ground the run moved, brought level by the run**, before any LOD is built over it and
   before any place lane meets it: whoever moves the world cures what it moves. A green run in the main tree does it
   itself after step 1 (`rebuild.level_places`): each drafted place whose ground stamp moved (`python3 -m tools.places
   worldparts <place_id>`: the world refs in its footprint, its cleared list, what is seated on a world thing) has its
   ground bundle extracted again and its `clearance` stage run, and the place files that changed are committed with
   the run (`world run: places brought level with it`). A place it names under `NOT ALL`, and every place after a run
   outside the main tree, is brought level by the run's owner at once: `python3 -m tools.places refresh <place_id> ...`
   under the job guard (the skill `place-change`, After a world rebuild), then commit the place files it changed.
   A place lane never inherits this work: its lane check prints anything left as main's, and the run's owner cures
   it. `python3 -m tools.places ground-check <place_id>` passes once step 4 has sent the world file.
   Then `streets` and the refresh again where pieces or doors moved or the `streets` check names a point off the
   network. Commit the place files a stage changed.
6. **The LOD**, and with it the deploy of the place layer and the stack: the skill `world-lod`, sections 4 to 8.
7. **The whole read-back**, once the other machines are level: `python3 -m tools.newworld.verify` (every group,
   the LOD's, the deploy's and the places' rows included), then `python3 -m tools.newworld.assets_audit` over the
   world file and the places plugin together (the rebuild's own read-back audits the world file alone, because the
   places plugin is built after it). Both must pass in full before the owner is asked to walk.

A built place carries a stamp of the world records it stands on, and each LOD step a key read from the world
file's records. Both are read from the file by record, so each stands while what it reads stands, whatever else
of the file a rebuild rewrites; after step 4 the file changes only by a rebuild.

## 8. Lanes in worktrees

- The main tree is the one writer of `out/`. A lane in its own worktree changes code and sources and commits on
  its own branch; the rebuild runs in the main tree after the lane has landed. Any change a stage reads (a
  `tools/ArgoniaPlugin/NewWorld*.cs` file and what it calls, `newworld/sources/`, a tool under `tools/newworld/`;
  `tools/newworld/rebuild.sh plan` in the lane lists the stages it makes stale) lands only after
  `tools/newworld/rebuild.sh small` has run green in the lane on exactly those files, as well as its unit tests: a
  test reads a source, the small world runs the code against the real masters, and only the run meets what the
  game's files hold (a localized string, a record another plugin overrides). A lane that skips it hands its red to
  whoever runs the world next, and `rebuild.sh run` refuses every patch until someone mends it.
- A record copied out of a master (an override, or a template duplicated) is read through the world writer's
  `ForeignCopy` (`fc.Plugin`, `fc.InFile`), which reads the master with its own string tables, never by a new
  `CreateFromBinaryOverlay` with no read parameters; an override's template is the last of the world file's masters
  (Skyrim.esm, Update.esm) that holds the form id.
- A lane reads the game files' outputs and writes none of them: each entry of its `out/newworld` is a link to the
  main tree's, except the folders its own tools write (the Atlas page build `map`, `place_renders`, `roads_check`),
  which are its own (`tools/places/outlink.py` lays out a worktree's `out/` on every run), so a file a lane's run would rewrite is
  copied to a folder of the lane's own first and the tool pointed at the copy (`--out`, `--plugin`); in a worktree
  `rebuild.sh run` refuses, no stage tool is run on its default paths, and nothing is driven through
  `tools.newworld.rebuild` from Python.
- A rehearsal, or any run of a tool that can write (the world file's writer, a place build, a move of the origin),
  works on real copies, never links, of everything that tool can write. Its reports and digests are writes too:
  `world.sh write` writes `water_blend.json` beside the world file, and a tool's digest of its own shards rewrites its
  manifest. Which files a tool writes is found by reading the tool, never assumed. `python -m tools.newworld.origin`
  copies what it moves and refuses a store that another name shares.
- What may run in a worktree: `tools/newworld/rebuild.sh plan` (it writes nothing there), `tools/newworld/rebuild.sh
  small` (it reads the main tree's build and writes `out/newworld-small/`; it needs no link), and a tool told to
  write to another folder (`--out`, `--plugin`).
- A test reads nothing of the machine: not the tree's `out/`, not a state switch such as the blackout file, not the
  admission's variables. It builds its own inputs under its tmp path; `tools/tests/conftest.py` points every module's
  `out/` path at a tmp folder and the blackout switch at a file that never exists, and a stage that comes to read a
  new machine switch or variable gets it pointed away there in the same change. A test that fakes a tree of modules gives every
  reader the code under test imports: a change that adds an import runs, before it lands, each test that fakes that
  module (`grep -rln <module> tools/tests tooling/tests`). A test that compiles the C# tools builds them into its
  tree's `build/tests/`, never `out/tools/`: a worktree's `out/tools` is a link to the main tree's, and `out/tools` is
  the `tools` stage's own output. That stage keeps its binaries' digests in its record, so binaries another build
  wrote over make it stale and it builds them again before any stage uses them.
- A lane's scratch is a folder of its own, `~/.argonia/scratch/<lane>/`, deleted by name when the lane ends; the
  session's shared scratchpad is never swept (the shell guard refuses a recursive or globbed delete there). A tracked file a rehearsal rewrote is restored or committed before the lane returns.
- A lane ends committed and clean: `git commit -m "<message>" -- <paths>` on its branch, no uncommitted or
  untracked file. It lands itself: `make land GATE_BASE=origin/main` in the worktree, then `tooling/land.sh <worktree>`
  (rebase, push, the main tree brought level, the worktree and branch removed). `tooling/lane_commit.sh` is the main tree's command and
  refuses in a lane's worktree.
- A lane that changes a rule says, in its hand-over, which row of [changes.md](changes.md) its change is, so the
  rebuild after it is planned before it lands.

## 9. The owner's walk check

- What the owner judges: look and feel in the game (relief, water, ground, plants, air, the far view, the map).
  What a file proves is never asked of the owner.
- The walk list is `docs/phases/nw-02-walk.md`: one check per bullet, the place named, how to
  get there, what to look for, how to reply. Each check starts with a console teleport from
  `out/newworld/plugin/map/teleports.md` (`coc ANW<Place>` for every place, `coc ANWWalk<Water>` for each kind of
  water, `coc ArgoniaNWStart`); never a cell number.
- The lead posts it on the owner's issue it belongs on (`tooling/owner_inbox.py --post check --on N`) only when the whole read-back has passed and the play machine
  holds this world file, its LOD, the place layer and the stack.

## 10. Costs

- The rebuild runs on the build VM. With the base fixed, everything else stale is about half an hour of stage time
  (the navmesh about 17 minutes of it); a change late in the order a few minutes; a patch alone (`ground-patch`,
  then `esm` and `readback`) under ten; the small world about two minutes. The plan prints the stale stages' time
  and largest memory peak. Stop the VM when the work is done (`tooling/agent_stop.sh`).
- The world file is written whole by every `esm` run (236 to 366 s measured, of it 72 to 124 s the writer itself):
  each group of records begins with its size (the plugin format's GRUP header, UESP "Mod File Format"), so a
  changed cell changes the sizes of every group round it and the offsets of all after; this is the one stage whose
  whole run a small change needs.
- The play machine's cost and care are in the skill `world-lod`, section 9. It is started only once the world
  file is settled here (section 7).

## 11. A new base, only on the owner's word

The base is made again only when the owner asks, in his own words, for the province's ground to be regenerated.
No finding, check, review or agent's judgement is that word. Then, and only then:

1. **Held ground.** Every folder under `newworld/places/` has a row in `newworld/sources/terrain_held.json`: the
   terrain build it was seated on and its cells. A row added since the creatures were laid moves none of them: its place
   is not in that file's `country_laid`, which changes only when the owner has the creatures laid again; what stands on
   the place's ground goes by `remove` rows (section 3). Inside them the beds are that build's, sample for sample, and the
   land is that build's plus a lift that ramps from nothing at the old waterline.
2. **The terrain is tried first.** `tooling/job_guard.sh run nw-rebuild -- tools/newworld/rebuild.sh run
   --regenerate-the-provinces-ground-because-the-owner-asked --to needs` builds the terrain, runs `terrain check`
   (held ground exact, each water kind's waterline triangles over 45 degrees within Skyrim's share) and judges every
   place's needs. With `ARGONIA_TERRAIN_PROBE=<place>,<place>` set, the terrain build logs the ground at those places
   after each of its steps.
3. **The waterline** does not move without the owner: `water_kinds` fails when a kind's bodies or area leave the
   accepted classification (`newworld/sources/water_accepted.json`); show him the new classification on the Atlas,
   and only on his word run `python3 -m tools.newworld.water_kinds --accept`. The owner's water edits are pulled,
   never typed ([changes.md](changes.md)).
4. **The whole run** with the same override. When it is green, it pins the new base itself
   (`newworld/sources/ground_base.json`): commit it by path with the run's other tracked files. Every built place
   is then brought level (section 7, step 5, with `seating` for the moved relief).

Without the override, `run --force` of a base stage, a second `rebuild.sh pin-base` and a run over a broken base
all refuse, naming the owner as the only one who can ask.

## 12. Moving the world's origin, only on the owner's word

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
   the run before any record is written. The old stores are in `<dir>`, and `apply -DX -DY` moves the world back.
4. **Commit** by path in one commit: the origin, the moved sources, the places, the database tables and the pin.
5. **The navmesh and the world file** (section 5): `plan` shows only `navmesh`, `esm`, `readback` and `upload`
   stale. The navmesh is remade at the new origin, never moved: a place's build joins its own mesh to the world's
   edge for edge, which needs the world's mesh to be the one the navmesh tool makes at those numbers. Run them under
   the job guard.
6. **The places, the LOD, the read-back** (section 7, steps 2 to 7). Republish the Atlas. Extract every built
   place's ground bundle again from the moved world file, then build and check the place; its files have already
   moved, so nothing is re-laid. Seed the quests again; their spots come from the moved place files. Make the LOD
   again whole on the play machine: its steps key on the world file's records, so all of them are stale. Regenerate
   the story explorer.
7. **Saves**: a save made before the move cannot be loaded into the moved world, and no tool converts one. The owner
   starts a new game.

**The rehearsal.** On the small world, build the block, then `python -m tools.newworld.origin move DX DY --small
--out out/newworld-small --db out/newworld-small/db --repo <a scratch copy of the tree> --scratch <dir>`, then
`rebuild.sh small run` (only `navmesh`, `esm` and `readback` run). Then `python -m tools.newworld.origin compare <the block as
it was> out/newworld-small DX DY`. Every file and every record of the world file must be the same or differ only by
the offset.

## 13. The worldspaces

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
  boxes while it holds the world (`--boxes`), so the `border` stage after it reads the file through the overlay, finds
  nothing to do and loads nothing whole; a new border rule goes into `NewWorldBorders.ApplyTo`, which both share. The
  `border` stage is the patch for a file written before a rule (`run --patch border`), and a place
  build after it carries the lists on the cells the place layer overrides.
  `places_deploy.sh` runs `nwborders check` over the world file, the place layer and the proving ground's
  plugin before it sends anything, and refuses when a cell override or a marker misses its border.
- **The step's proof** is `out/newworld/plugin/worldspaces-check.txt`. Every moved record is the original moved by
  exactly the offset, every other record is the same byte for byte, and the province's navmesh has no link across a
  border. A step that does not prove puts the file back as it was.
- **A place on an isle** is refused by `tools.places build` by name until the layer plugin writes isle cells
  through `to_world` (docs/phases/nw-09-build-quest-places.md).
- **The run after a move of the origin** is the design's runbook, "The run, after the origin's move".
- **On the small world** the block's east columns are a test isle (`tools/newworld/small/worldspaces.json`), so
  `rebuild.sh small run` proves the step, its read-back and the map's check on it.
