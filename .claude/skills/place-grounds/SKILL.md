---
name: place-grounds
description: The ground a place stands on and what lives and works on it, beyond its buildings - bare ground and the seams at the feet of what stands on it, ground that reads wrong painted, each living Hist's sap pool, the place's small life (insects and birds by day, torchbugs by night), the stations a trade works at and a promised shrine's Hist, and the rules for single things that stand outdoors. Use when a seam, grass through a floor, a sap pool, small life, a station, a shrine or an outdoor thing is placed, judged or missing; its streets and spaces are dressed by place-interiors.
---

# The grounds: bare ground, sap, small life, stations and things outdoors

Stages: `sap`, `stations`. Part of step 9 of the place path ([place-system](../place-system/SKILL.md)); each stage runs on the place as it stands.

Relies on `place-look` (Placing a thing) for whatever is put in by hand. A street, a square, a yard, a stall or an arcade is dressed by
[place-interiors](../place-interiors/SKILL.md) ([streets and spaces](../place-interiors/references/streets-and-spaces.md)).

## Bare ground

What stands on the ground meets it in two ways a player sees, and both are made here: no grass through what is
walked or lit on, and no hard line where a built piece meets the land.

**The seams.** Every seam where a built piece meets the ground (a building's foot, a wall's outer and inner foot,
paving and road edges, stairs, piers, a bridge's landings) is dressed along its full length, so it never reads as a
line drawn on the land. This holds for kit-built and carried places alike: at a kit place, the outside of its curtain
wall, every building's foot and every edge of its kit roads.

1. **What dresses it**: held plants, grasses, mud and dirt decals, stones or rubble chosen for the place's culture and
   ground, varied along the run (never one piece repeated at a fixed spacing), each seated by its triangles on the
   ground and the piece's foot (`place-look`). A kit's own strewn stone (its chips, spoil and litter) dresses the seams
   it lies along, and takes plants among it.
2. **Keep clear**: no piece stands within a walker's width of a walk's line, on a stair's treads or in its mouth at
   either end, or on a door's or gateway's ground. A seam beside a walk is dressed on its far side, a stair's along its
   side walls.
3. **Join the weeds**: a kit place's seam weeds carry `"still": true` on their rows, so the build joins them by squares
   of ground with the other fixed dressing and a hundred of them cost a few draws (`tools/places/joined.py`); without it
   each plant that sways is a draw of its own, and a long wall's foot takes a tenth of what a view may cost.
4. **By water** a seam is dressed at the waterline: reeds and cattails stand where the bed is no more than about 40
   units under the surface, ferns, grass and shrubs only where the land stands above it, measured from the land and water
   heights at the spot (`seat.Ground`: `height` and `water`), never judged from a still. A seam in deeper water (a pile,
   a pier's foot, a wreck) has no ground seam: it is left bare, and `seams` leaves it out.
5. **Dress a stretch at a time**: one `edge` run on one side or stretch (`place-look`, "A run along a seam"), with a
   palette mixed for that stretch (mostly rubble and stone at a ruin, scree or scarp; grass and fern at a hut; grass,
   fern and stone elsewhere), its seed its own so that no two runs repeat; then the next stretch. What `seams` still
   finds bare is laid again with another palette or setting.
6. **Measure**: `python -m tools.places seams <place> --all` walks each structure's seam where its mesh comes out of the
   land (a kit slab, stair or apron runs on under the ground past its plan outline; the seam is the line its triangles
   cross the land on). It leaves out what is kept clear before doors and along walks and every stretch where another built
   piece stands over the land within a metre of it (a seat butting on a grade, an apron on its drum: no land there to
   dress), lists each piece's seam, how much of it has nothing dressed within its reach, and the share, and fails a piece
   whose bare share is over its limit. The bar is a reach of 1 m: a seam passes when no more than a quarter of it has
   nothing dressed within a metre.

**A walked edge meets the land.** Dressing hides a seam's line, never a step: an edge a player walks onto (a paved
court, a deck, an apron) meets the land at its own height. The same `seams` run measures how high each low walked
piece's top stands over the land just outside its seam (median and worst, `--all` lists them) and fails one whose
median is over a step (16, the kit stair's tread rises 12); a flight of steps (its treads at three levels or more,
whatever its name), a scarp, a scree or a bank is meant to stand proud and is left out, as is anything taller than a
person (a wall, a hut) and a block that is worked on, narrower than a walk. Cure a failure before dressing it: bring the land up to the edge with a local grade along each
open side (`place-site`, the land brush, `--grade` level at the edge's top less a few units, its shoulder easing back),
re-seat what stood on the land there, and measure again.

**No grass through it.** The game grows grass and reeds from the ground's own texture, not from placed plants, at full
density wherever a grass-bearing texture weighs anything above 0, up through whatever lies on it (a deck's planks, a
stair's treads, paving, a fire, a crate), and a blade leans out from where it grows. So the cure is always the paint
underneath, never a cleared plant: the grassless twin of the ground (the same look, no grass).

1. **What must read 0**: every grass-bearing texture, at every land vertex of every triangle touched by a walk's
   corridor (its half width plus a grass blade's reach, `roadpatch.GRASS_REACH_M`, 1.06 m), a trodden area (a yard or a
   square painted a grassless texture at half or more) or a kit's street and yard tiles (`walkclear.zero_vertices`).
   Every outside load door's doorstep, from the door to where one steps out of it, is such a walk by itself: the floor
   of a porch or vestibule whose door stands at its back is bare of grass once the door stands where its maker set it,
   with nothing painted by hand.
2. **Walks are painted by the build**, by the world's own rule: a quadrant holding a vertex of the zero set stands on a
   grassless base (the engine grows a base texture's grass over its whole quadrant), every grass-bearing texture there
   is exactly 0, its weight on its grassless twin where the quadrant keeps one, else on the grassless textures it keeps,
   so grass stands beyond the verge and none leans over the walk (`tools/newworld/world/groundtex.py`,
   `build.plan_paths`; the studio previews the walk's paint, `path_paint.js`).
3. **Under pieces**: `python3 -m tools.places draft bare <place>` paints
   the grassless twin of the ground the piece stands on (the same picture, no grass, as Skyrim clears its camps; the
   place's street texture only where the ground has no twin) (`paint.jsonl`, rows `stage: bare`, `under: <ref id>`; a
   kept row of the agent's takes the twin on the next run) under every deck,
   platform, floor, stair or step run, fire set, brazier, hearth, bedroll and sap pool, and every kit piece that one can walk
   inside (a hollow house, a cave's mouth: known by its triangles), from the piece's real triangles projected
   to the ground, 1 m beyond them, out to every land vertex that footprint reaches. A deck whose lowest floor stands
   higher than the tallest grass the place's land grows (measured from the grass models and their height range) shades
   nothing a player sees growing through it and gets none; nor does a piece under paint a hand laid there.
4. **Six textures a quadrant.** A land
   quadrant carries six textures: the stage asks the place build's own land rule, with the ground of every place that meets
   this one laid in, and where a painted texture is pushed out of a quadrant (a corner a row leads at counts), the rows of one of
   the stage's own textures there take together a grassless texture the quadrant must carry anyway; where that frees nothing, the patches under
   goods there are let go. A standing row it would change is named at the end: run it again with `--only` and those ids. A
   line `bare: cell ... still cannot keep` naming a quadrant of this place's own paint is one to repaint by hand with fewer
   textures before anything is landed: the place does not build until it is.
   Run it after such a piece is added, moved or swapped; it adds a row for a new piece and keeps every row that stands. Judge it with
   grass drawn as the game draws it (the studio and `strip` grow no grass where grassless paint holds the ground).
5. **One cell, one ground**: the plugin holds one land record a cell. Places whose ground meets lay all their paths and
   paint together and are planned together (`neighbour_land.ground_group`), so build a place by its own command and its
   neighbours are planned with it; never write a plan of one of them made on the other's older rows (the build refuses
   two plans that disagree on a cell).
6. **Proof**, in this order: the draft check's build check reads the plan (`tools/places/draft/walkclear.py`) and says
   the walk and the texture that grows on it; `python -m tools.places ground-paint <place>` reads the plugin itself once
   it is written (ten seconds; the check `land` runs it); a look with grass drawn as the game draws it (`strip`); the
   walk (`place-walk`).

## Painting the ground

As little as possible is painted (`place-site`, section 4).

- **Ground that reads wrong** (a dry flat still painted as riverbed, a yard that should be bare earth): paint it,
  `look <place> paint textures` for the palette (the land textures the world and the source use here, most used
  first), then `look <place> paint <texture> --polygon x,y;x,y;x,y... [--size 384 --softness 0.6]` for an area,
  `--circle x,y,r` for a patch or `--stroke x,y;x,y;...` along a line, `[--brush soft|hard|scatter] [--strength f]`,
  always `--why "<why>"`; `paint --erase ...` gives the world's own ground back. A texture is named by key, editor id
  or one word of it (`river_mud`, `silt`). Each call is one stroke of the session (`undo` takes it back; `--view
  <view verb>` for a before/after; `commit` writes it to `paint.jsonl`). Choose the source's own texture for what the
  source shows there, else the world's nearest; no more than six textures meet in one 2048-unit quadrant.
- **Rock slabs standing in shallow water** that show a hollow, single-sided back from the bank are not pieces: they
  are the river bottom's underwater rock grass breaking the surface where the water is shallow (no ref of ours stands
  there). Paint the shallows `riverbed_edge`, which grows no grass, with a stroke along the channel kept to the water.
- **In the studio** the owner paints with **Paint ground**: a texture from the palette (pictures and plain names, the most
  used here first), a brush (soft round, hard round, scatter, eraser) with its size, softness and strength, pen pressure widening
  and strengthening the mark. Each stroke is a `paint.add` op, undone and saved like every edit; the land in the studio and in
  `look` captures shows it as the build will lay it.

## Hist sap

Every Hist tree is the held Hist model, living, sick or dead, never a tree made by us or by a kit.

Every living Hist has a still pool of its own amber sap at its roots: our `ArgoniaHistSapPool` (vanilla's round
puddle) carrying our water type `ArgoniaHistSapWater` (tools/places/own_bases.py), in a bowl the `sap` stage digs
(`land.jsonl` rows `by` "sap"): the surface a few units under a level rim, the floor falling smoothly to 64 units at
the middle, so the water has depth to shade. Never on open water: a Hist standing in our water has its pool on the
nearest dry bank at its foot, or none (place.json `sap.none`, and the draft's plan says how the place shows its
sap). A pool placed by hand on the trunk is kept, and so is one at the tree's foot whose sap reaches the trunk (where
roots or rocks hide the trunk's own ground, bring the pool out to the side the player comes from). A Hist built of
a crown over trunk bases is one Hist with one pool. A sap water is never fully opaque (it reads as a flat plate
laid on the ground: keep its opacity below 100, with some reflection), and a Hist whose model carries a flat root
plate is sunk until that plate lies under the ground, measured from its real triangles. Run `sap` after a Hist is added, moved, swapped or dies. `draft
check` fails a living Hist with no pool that `sap.none` does not list. How the pool must read in the game, and which
field to change if it does not: [dressing](../../../docs/design/dressing.md), Hist sap.

A Hist whose minder or sap-seller draws its sap has a tap: Skyrim's `dunSleepingTreeSapSpigot` (Skyrim.esm:0E1FC1),
driven into the trunk or a root over the pool, facing where the minder stands, at about twice its size on a big tree.
Place the vanilla spigot; the build swaps it at every place for our `ArgoniaHistSapSpigot`, which hands out our own
drink, Hist Sap (`own_bases.py` HARVESTS and POTIONS), never the Sleeping Tree's.

Where the record, its people or a quest say eggs are kept or hatched at the Hist (an egg-pool, hatchlings at the
pool), the pool holds them: King of the Murkmire's `ArgonianEgg*01` (Pale, Bronze, Black, Blue, Red) at scale 1.3
to 1.5, tilted on their sides as Seekhat Yol's hatchery lays them (rot x about 2 to 2.7, y up to 1), their middles
at the sap's surface so each shows a dome over the amber, a hand's breadth apart over most of the pool; and on its
rim a few `ArgonianEggNest01` (scale about 1.9) with an egg or two in each. The size of the clutch says whose it
is: a town's egg-pool fills the pool, a small warden's or a camp's clutch keeps to one side of it. Each egg is
probed: one over the pool's deeper middle is sunk until its feet are in the sap. The tree-minder or the egg-tenders
the people rows name are the eggs' keepers (`place-people`), and an ending that kills the Hist takes the eggs with
it (the quest's dead-tree state).

**A pool that is no Hist's** (black mud, a still pond the record promises) is the same puddle outline with the
water type that reads as it (Skyrim's `WaterPuddle`, `PuddleWater`, near black, for black mud), set by hand as an
exterior row seated `stilts` on a flat low spot between roots, clear of streets, houses and the water line.

## Small life

A place's small life is insects and birds, by day and by night, all of it critter spawners set as exterior rows. Calm animals are the countryside's between places, never a
place's (`world-creatures`).

**By day.** Each way in (its arrival and each road's threshold) has a day spawner within 20.5 m, Skyrim's median round its villages
(`newworld/sources/ecology/skyrim_villages.json`), and each point of the place's walks has day life within 78 m, the place's own rows or the world's.

1. The ones a way in or a walk lacks (dragonflies by water, bees elsewhere) are laid by the `idles` run, after the furnishing
   and the build ([setting things](../place-interiors/references/setting-things.md), Where people spend the day).
2. What belongs to one spot goes in by hand (`look <place> place <base> x,y --above 60`, a bird `--above 900`): flies by fish and meat, frogs and mudskippers at water, a pond's
   fish, Skyrim's circling bird. The kinds are the region's own (`bindings.json`, `critter_kinds`). Each stands on open ground or over water, in a walker's view, never in a doorway
   or on the way.
3. `python -m tools.places check <place>` fails a walk point or a way in with none and says the first; a spawner of the night counts for nothing. A way in listed in the place's
   `critters_owed.jsonl` waits for its agent.

**By night.** Every living Hist and every sap pool has torchbugs at night: Skyrim's `critterSpawnInsects_ManyNocturnalOnly`
(Skyrim.esm:0D96C3; torchbugs and luna moths from 20 to 23 h, three each), as a swarm: torchbugs come in large-ish
groups, never a couple. The world gives the wild Hists theirs; a place's Hist stands on ground the world keeps clear, so
its torchbugs are the place's own.

1. **How many.** A Hist or its sap pool has five spawners (fifteen insects, Skyrim's largest firefly gathering within
   21 m), 4 to 12 m from the trunk and spread round it a few metres apart, over the pool or at its rim. Any other
   torchbug spot of a place has four spawners within 12 m (twelve insects, above Skyrim's top spots of about ten).
2. **Place them** by hand as exterior rows, by a root or a tree, never on a street, a walk or a door's threshold. The row
   names Skyrim's spawner and needs nothing more: the places' writer rings each insect spawner with four of Skyrim's
   critter landing markers (torchbugs fly only to a listed plant or a marker within 14 m, and Skyrim's list holds none of
   our plants) and builds every critter spawner as the world file's copy of it that spawns in rain too (Skyrim's own
   starts nothing in rain or snow, and Black Marsh rains a third of the time). The place's `wildlife` check fails a
   spawner left on Skyrim's.
3. **Check.** `draft check` fails every Hist or pool with fewer than five within 12 m, and every torchbug spot with fewer
   than four (`python -m tools.places.draft.torchbugs list <place>` lists them), unless the place's
   `torchbugs_owed.json` lets it stand with a reason (`{"finding": ..., "why": ...}`, for a Hist whose ring holds no free
   spot). A place that adds them runs `owe` to drop the cured row.
4. A torchbug spot is a shape already seen in the game: only one of a new shape gets a card (`place-walk`, The loop).

## Stations and a shrine

- The `stations` stage adds each promised crafting station the source lacks by the person who works it, as Skyrim's
  towns do (the smith's yard as Riverwood's outside the smithy, the alchemy lab with the apothecary, the enchanter
  with the spell trader, the cooking pot at the inn), from bases carrying the station's keyword in the place's style
  (`draft.style_order` for a place of another people). The place's own outdoor station is worked before one added in
  a room. Look at each (`stations.added`); move one with `draft.add` and `draft.roles`.
- In a kit-built place a station stands on the spot its kit left for it (`spots.json`, kind `thing`), as a furniture row
  of the exterior or the room, turned so its worker's side (`use_space.markers` of the model) opens on free floor.
  `draft check --only stations` reads what stands, whoever placed it, and fails each promised station no thing works as.
- A promised shrine blessing is carried by one thing: the source's Hist or shrine, a Hist placed by hand, else a young
  Hist the tools add in the town's middle; never a gland, a root or a dead twin. Where the Hist has quest states (a
  sick and a healed tree are two refs), name the one ref standing in every living state, the tap where its minder
  kneels, as `draft.shrine.ref` and run `draft stations`; the place map then shows one shrine. Look at it.
- The blessing is what the record's shrine-blessing give names (waterbreathing, resist poison, resist fire, fortify
  health and the rest, each for eight hours at vanilla's magnitude; "for an Argonian, ..." gives what follows to that
  race alone and what comes before to every other): the build reads the give's words (`build.blessing_effects`),
  and a give that names none blesses with Resist Disease. Word the give as the blessing it is.

## Things outdoors

- A boat lies at water, afloat or drawn up on the bank's edge, never on dry grass; only a boat on its building rack
  at a boat-wright's bench stands ashore, by the bench.
- Where the place's own ways meet open water (a landing, a fishing spot, the end of a lane at the shore), a jetty
  runs out over the water from the place's own kit, or, for a mud-hut village, King of the Murkmire's mud-hut
  walkways (`MudHutWalkway01`-`04`, `MudHutWalkwayPole`), deck a hand's breadth over the water, its shore end
  meeting the lane. The world's road stages lay no jetty inside a place: its jetties are the place's.
- A tree, palm or plant stands clear of every wall and rim by its trunk's width, read from the wall's real
  triangles, and one through a wall is moved clear.
