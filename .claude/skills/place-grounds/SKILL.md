---
name: place-grounds
description: A place's outdoors beyond its buildings - each outdoor space planned for its use and dressed by place-interiors' loop, bare ground at the feet of what stands on it, each living Hist's sap pool and its torchbugs, the stations a trade works at and a promised shrine's Hist, and the things that stand outdoors. Use when an outdoor space is dressed, or a sap pool, a station, a shrine, bare ground or an outdoor thing is placed, judged or missing.
---

# The grounds: sap, stations and things outdoors

Stages: `sap`, `stations`. Part of step 9 of the place path ([place-system](../place-system/SKILL.md)); each stage runs on the place as it stands and is then looked at.

Every thing is put in position as the owner's city kit places: said by its relation to what is there, its place computed from the real triangles, the space judged whole.

## Dressing the outdoors

The ledger ([rulings-ledger](../rulings-ledger/SKILL.md)) of whoever dresses has the list's sections on kit exteriors and on furnishing and dressing.

One space is finished before the next is begun: its ground, what is built on it, its furniture, its loose things and its
growth. The surfaces of anything we build for it come finished from the kit's library of solved materials
([what the brief orders](../place-kit-session/SKILL.md)). Nobody is shown a yard before its real pieces are in it.

A space of a kit-built place that its builder handed over with its `furnish.json` is placed, filled, proved and drawn in
one run ([from its builder's furniture](../place-interiors/references/from-its-builders-furniture.md)); what stands in
the city's own models is known to the run and never placed again. What follows is for every other space.

In a kit-built place what is fixed costs nothing to add: the build joins every plain static of a 20 m square into one model
(`tools/places/joined.py`). So fill a space first with held statics (crates, racks, baskets, benches, tied goods), and
choose a static over a movable or taken twin where no player would pick it up, and always for a tool that leans (a loose shovel slides as
its cell loads and ends inside the sill it leant by). Each fire, fern, shrub and loose good is drawn by
itself: set those where they are seen, and count the space with
`python -m tools.kits.view_cost <place>` before it is handed over ([its whole cost, counted](../place-kit-finish/SKILL.md)).

A place's outdoors is dressed by the loop of `place-interiors` (whole place, each space's plan, held pieces, studies
where they serve, design, place as one layout, inspect, loop, pictures to the lead), with the same rules for how a
thing is set (its setting-things reference). What differs outside:

- **The studies.** The fewest pictures that cover the outdoors, one for each kind of space the place has (its way in, a
  street, a selling court, the water's edge: seldom more than four), each generated over a still of the place as it is
  built, so that walls and ground stay and only what people leave there is added. The place's `design.md` says which spaces
  each picture is the benchmark for and what to take from it; a space with no picture is brought to the detail of its
  kind's. A picture that adds nothing beyond the kit's own studies is not made. Gideon's `design.md` is the model.
- **The spaces.** The whole-place plan splits the outdoors into its spaces (a square, a market, a court, a yard, a
  lane, a landing, a gate's mouth, the ground before each door) and asks of each what it is for, who uses it and
  when, what stands there for that (stalls, benches, a well, crates of a trade, a cart, a boat), and what frames it
  (walls, trees, the seams of what is built). Before anything is dressed, the plan gives a spot, left free, to each
  person and thing a quest stands there, to the law's labour with its bedroll and to where it lets a person go
  (`place-law`), to a meal at midday and seats in the evening, and to each ride that leaves from it. A kit-built
  place's spaces and their uses are the kit's (its zones, `spaces`, arrivals and reserves); its signs, doors and
  lights stay exactly as the kit built them.
- **Covered and open-sided spaces** (an arcade, an open-sided hall or room, a porch, a market stall under its awning)
  are a kind of space of their own, each with its own row in the outdoor list (Placing, below). Under the cover it is
  planned as a room: who uses it, its groups along the back wall and round the posts, its light, what hangs from the
  beams. At each open side it is a street: the way past and the way in stay clear, and it is judged from outside as
  well as from under the cover. Goods that rain spoils (bread, cloth, paper, salt, spices) are laid only under a
  cover. A stall is one group with one holder: the counter on its pitch, that seller's own goods (`place-stock`,
  Goods on show), the seller's spot behind and the buyer's before it.
  A stall the city built whole, taken in as one piece, is stocked by `python -m tools.places.placing stall <place>
  <its ref> --person <seller> --at <where he stands, by the stall's axes> --write "<why>"`: its counter, steps and
  shelves are found on its triangles and filled from that list; what stood there before goes with `--clears`.
- **The views** are the ways a player walks, at eye height: each way in from its arrival, each space from where
  its ways enter it, each door's ground from the way to it (`look <place> at <x,y> --eye`, `stand --for`); several
  at once, and a before beside an after, by `look <place> stills` (`place-look`, Many stills and one sheet).
- **Placing.** One list for the whole place, `newworld/places/<place>/outdoors.json`, and one run that fills every
  space of it. No row holds a position.
  1. **Write the list.** `defaults` says the `palette` (the city's own pieces by word,
     `tools/places/placing/palettes_outdoors.json`) and `"fronts": true`. Then a row a space: its `zones` (the kit's
     names), `why` (who uses it and what for, from the programme and the people) and its `sets` by word
     (`sets_outdoors.json`). A set is one trade's or one person's working spot or heap, and it says whose: bathers'
     shoes and linen on a bench, the watch's fire buckets, a clerk's rolls beside his bread. Where a space's people have no
     set of their own, write one there: the thing they work at, then two or three small things only they would have,
     each a held piece looked at first in a still. The run says which set stands in over a fifth of the spaces, and
     that set is replaced by particular ones. `"cargo@crate stack"` stands on the kit's pitch of that role. A stall says its `holder`, and its goods are what the traders' list says that person sells. A
     counter the kit built itself is said under `standing` (`{role: ref id}`), and goods are laid on it. A space left
     as it is says `"bare": true` and why. The run names every zone no row holds.
  2. **House fronts are not listed.** `fronts` finds each house whose door opens on the space and who lives there,
     and `fronts.json` gives what a trade leaves at its door; about half of the other houses have one set and half
     have none, as in Skyrim's own cities (`newworld/sources/life/skyrim_fronts.json`). A trade it does not know
     gets a row there, once, for every place.
  3. **Run it.** `python -m tools.places.placing streets <place>` under `tooling/job_guard.sh`: a minute or two of
     processor a space, and only spaces whose row, sets or pieces changed are placed again (`--again` after a change of the
     code). Each thing is placed by its real shape against the walls and ground that are there. It never stands in a
     cartway, on a stoop or a stair, on a door's ground or on what the kit keeps clear, and it stands on a pavement
     only where the way past stays open. Every space's ways are walked after it is filled.
  4. **Read what was left out.** The space's `log.txt` says for each thing why it found no room. `streets <place>
     <space> --ground` draws what is underfoot there, bright where a thing may stand. Cure by class: a set that fits
     nowhere gets a smaller piece or another way to stand, a kind of ground read wrongly is the tool's, and only what
     is true of this one space is its row's.
  5. **Apply and look.** `look <place> op out/places/outdoors/<place>/ops.json`, one still of each space from where
     its people come in, each read cold, then `look <place> commit`. `streets <place> <space> --people` stands each
     seller behind the stall as it was placed, facing whoever buys, in a ring of 48: run with it whenever a stall is in
     the space, and read in the still that the stall's front looks at the open ground its buyers come over (the run
     turns a pitch whose front looks into a wall).
- **What a place asks of its builder** so that this works is [spaces for dressing](../../../docs/design/spaces-for-dressing.md).
- **One thing alone outdoors** (a story thing, a sign, a plant at a seam) goes in by the hand's verbs (`place-look`,
  Placing a thing).
- **Inspecting** adds the outdoor measures: `seams <place> --all` (below) and `draft bare` for grass through what
  is built.
- **Light** first: every outdoor fitting already there lit (`place-light`, The fittings already there).
- **Studies** outdoors: `study <place> in exterior --view "eye x,y,z:target x,y,z"` from one eye-height stand on a
  way into the space (the first exterior render of a session takes about ten minutes); the still must frame the
  space with what is built filling most of it: from a still of mostly bare ground or sky the edit invents the whole
  place (huts, stairs, trees) and is no study. A good one serves for grouping (what stands by a door, along a path,
  at a seam), never for what is built.

## Bare ground

What stands on the ground meets it in two ways a player sees, and both are made here: no grass through what is
walked or lit on, and no hard line where a built piece meets the land.

**The seams.** Every seam where a built piece meets the ground (a building's foot, a wall's outer and inner foot,
paving and road edges, stairs, piers, a bridge's landings) is dressed along its full length, so it never reads as a
line drawn on the land: held plants, grasses, mud and dirt decals, stones or rubble chosen for the place's culture and
ground, varied along the run (never one piece repeated at a fixed spacing), each seated by its triangles on the ground
and the piece's foot (`place-look`). No piece stands within a walker's width of a walk's line, on a stair's treads or
in its mouth at either end, or on a door's or gateway's ground: a seam beside a walk is dressed on its far side, a
stair's along its side walls. The weeds of a kit place's seams carry `"still": true` on their rows: the build joins them by squares of ground with
the other fixed dressing, so that a hundred of them cost a few draws (`tools/places/joined.py`); without it each plant
that sways is a draw of its own, and a long wall's foot takes a tenth of what a view may cost. By water a seam is dressed at the waterline: reeds and cattails stand where the bed is no
more than about 40 units under the surface, ferns, grass and shrubs only where the land stands above it, measured
from the land and water heights at the spot (`seat.Ground`: `height` and `water`), never judged from a still; a seam
that stands in deeper water (a pile, a pier's foot, a wreck) has no ground seam and is left bare. This holds for
kit-built and carried places alike: at a kit place, the outside of its curtain wall, every building's foot and every
edge of its kit roads.
Dress a seam stretch by stretch: one `edge` run on one side or stretch (`place-look`, "A run along a seam"), with a
palette mixed for that stretch (mostly rubble and stone at a ruin, scree or scarp; grass and fern at a hut; grass,
fern and stone elsewhere); then look at the run from eye height; where it reads as a row or a piece stands
wrong, change the palette or the run's settings and lay that stretch again; then the next stretch. `python -m tools.places seams <place> --all` walks
each structure's seam where its mesh comes out of the land (a kit slab, stair or apron runs on under the ground past
its plan outline; the seam is the line its triangles cross the land on), leaves out what is kept clear before doors
and along walks and every stretch where another built piece stands over the land within a metre of it (a seat
butting on a grade, an apron on its drum: no land there to dress), and lists each piece's seam, how much of it has nothing dressed within its reach, and the share; it fails a piece whose
bare share is over its limit. The bar is a reach of 1 m: a seam passes when no more than a quarter of it has nothing
dressed within a metre.

**A walked edge meets the land.** Dressing hides a seam's line, never a step: an edge a player walks onto (a paved
court, a deck, an apron) meets the land at its own height. The same `seams` run measures how high each low walked
piece's top stands over the land just outside its seam (median and worst, `--all` lists them) and fails one whose
median is over a step (16, the kit stair's tread rises 12); a flight of steps (its treads at three levels or more,
whatever its name), a scarp, a scree or a bank is meant to stand proud and is left out, as is anything taller than a
person (a wall, a hut). Cure a failure before dressing it: bring the land up to the edge with a local grade along each
open side (`place-site`, the land brush, `--grade` level at the edge's top less a few units, its shoulder easing back),
re-seat what stood on the land there, and measure again.

**No grass through it.** The game grows grass from the land texture, not from placed plants, so clearing plants never keeps it from growing up
through a deck's planks, a stair's treads, a fire or a bedroll. `python3 -m tools.places draft bare <place>` paints
the grassless twin of the ground the piece stands on (the same picture, no grass, as Skyrim clears its camps; the
place's street texture only where the ground has no twin) (`paint.jsonl`, rows `stage: bare`, `under: <ref id>`; a
kept row of the agent's takes the twin on the next run) under every deck,
platform, floor, stair or step run, fire set, brazier, hearth, bedroll and sap pool, and every kit piece that one can walk
inside (a hollow house, a cave's mouth: known by its triangles), from the piece's real triangles projected
to the ground, 1 m beyond them, out to every land vertex that footprint reaches. A deck whose lowest floor stands
higher than the tallest grass the place's land grows (measured from the grass models and their height range) shades
nothing a player sees growing through it and gets none; nor does a piece under paint a hand laid there. A land
quadrant carries six textures: the stage asks the place build's own land rule, and where a twin would push a painted
texture out of a quadrant (a corner it leads at counts), that row takes a grassless texture the quadrant must carry
anyway, else the street texture; a line `bare: cell ... still cannot keep` after a run is a quadrant to repaint by
hand with fewer textures before the place is built. Run it after
such a piece is added, moved or swapped; it adds a row for a new piece and keeps every row that stands. Judge it with
grass drawn as the game draws it (the studio and `strip` grow no grass where grassless paint holds the ground).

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

Every living Hist and every sap pool has torchbugs at night: Skyrim's `critterSpawnInsects_ManyNocturnalOnly`
(Skyrim.esm:0D96C3; torchbugs and luna moths from 20 to 23 h, three each), as a swarm: torchbugs come in large-ish
groups, never a couple. A Hist or its sap pool has five spawners (fifteen insects, Skyrim's largest firefly gathering
within 21 m), placed by hand as exterior rows 4 to 12 m from the trunk and spread round it a few metres apart, over the
pool or at its rim, by a root or a tree, never on a street, a walk or a door's threshold; any other torchbug spot of a
place has four spawners within 12 m (twelve insects, above Skyrim's top spots of about ten). The world gives the wild Hists theirs; a place's Hist stands on ground the world keeps clear, so
its torchbugs are the place's own. `draft check` fails every Hist or pool with fewer than five within 12 m, and every torchbug spot with fewer than four
(`python -m tools.places.draft.torchbugs list <place>` lists them) unless the place's `torchbugs_owed.json` lets it
stand with a reason (`{"finding": ..., "why": ...}`, for a Hist whose ring holds no free spot); a place that adds
them runs `owe` to drop the cured row. The places' writer rings each insect spawner with four of Skyrim's critter
landing markers (torchbugs fly only to a listed plant or a marker within 14 m, and Skyrim's list holds none of our
plants), and builds every critter spawner as the world file's copy of it that spawns in rain too (Skyrim's own starts
nothing in rain or snow, and Black Marsh rains a third of the time); the row names Skyrim's spawner, the writer does the
rest, and the place's `wildlife` check fails a spawner left on Skyrim's. So a spawner row needs nothing more. Each Hist and pool given torchbugs goes on the place's `STATE.md`
in-game list, seen at night as `place-walk` says for night critters.

A place's small life by day is insects and birds: Skyrim's own critter spawners of the region's day kinds (bees,
dragonflies, flesh flies by fish and meat, Skyrim's circling bird; frogs and mudskippers at water), set as exterior
spawner rows on open ground or over water, never in a doorway, seated by their rule (60 over the ground, or over a
deck; a bird 900 over it). `python -m tools.places idles <place> --write` sets the ones a way in or a walk lacks (dragonflies by water, bees
elsewhere), with the idle markers and point sounds; flies by meat, a bird and a pond's fish go in by hand. Calm animals are not a place's: they are the countryside's between places, laid by the
world's ecology (`world-creatures`). Each point of the place's walks has day life within 78 m, and each way in (its arrival
and each road's threshold) a day critter spawner within 20.5 m (Skyrim's median round its villages), the place's own
rows or the world's; `python -m tools.places check <place>`'s wildlife check fails a walk point or a way in without,
names the first, and counts night-only spawners for nothing by day; a way in the place's `critters_owed.jsonl` holds
waits for its agent.

A pool the record's look promises that is not a Hist's (black mud, a still pond) is the same puddle outline with the
water type that reads as it (Skyrim's `WaterPuddle`, `PuddleWater`, near black, for black mud), set by hand as an
exterior row seated `stilts` on a flat low spot between roots, clear of streets, houses and the water line.

## Stations and a shrine

- The `stations` stage adds each promised crafting station the source lacks by the person who works it, as Skyrim's
  towns do (the smith's yard as Riverwood's outside the smithy, the alchemy lab with the apothecary, the enchanter
  with the spell trader, the cooking pot at the inn), from bases carrying the station's keyword in the place's style
  (`draft.style_order` for a place of another people). The place's own outdoor station is worked before one added in
  a room. Look at each (`stations.added`); move one with `draft.add` and `draft.roles`.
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
- Every way in shows harmless life by day within Skyrim's median nearest critter to a village (20.5 m,
  `newworld/sources/ecology/skyrim_villages.json`), as Skyrim's villages do: the region's day kinds as the ecology
  binds them (`bindings.json` `critter_kinds`: bees for cicada-chorus, dragonflies for reed-borer, Skyrim's circling
  bird for crow or kingfisher), each placed by hand on dry open ground in a walker's view of the arrival, clear of the
  way and of what the place built (`look <place> place <base> x,y --above 60`, the bird `--above 900`). A place's
  night torchbugs do not count by day. Measure the nearest of each kind from `arrival.json` before and after.
- A porch or vestibule before a door is dressed as its maker dresses that entrance, read from the maker's own uses of
  it (every source bundle that places the piece): Black Marsh leaves its mud dwelling's entrance bare but for its
  door and, in some, a light. Nothing stands on the way from the porch's mouth to the door.
