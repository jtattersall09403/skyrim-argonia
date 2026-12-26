---
name: place-grounds
description: A place's outdoors beyond its buildings - the one list its streets, squares, yards and stalls are dressed from (placed, stocked and measured by the command of place-interiors), bare ground at the feet of what stands on it, each living Hist's sap pool and its torchbugs, the stations a trade works at and a promised shrine's Hist, and the things that stand outdoors. Use when an outdoor space is dressed, or a sap pool, a station, a shrine, bare ground or an outdoor thing is placed, judged or missing.
---

# The grounds: sap, stations and things outdoors

Stages: `sap`, `stations`. Part of step 9 of the place path ([place-system](../place-system/SKILL.md)); each stage runs on the place as it stands.

Every thing is put in position as the owner's city kit places: said by its relation to what is there, its place computed from the real triangles, the space judged whole.

## Dressing the outdoors

The outdoor half of "furnish and dress <place>" ([place-interiors](../place-interiors/SKILL.md), Furnish a place, step 7): the same plan, the same command, the same
sample at the end, the same rules for how a thing is set ([setting things](../place-interiors/references/setting-things.md)). One list holds every street and space of a place, and one
run fills them. A space its builder handed over with its own `furnish.json` is placed from that
([from its builder's furniture](../place-interiors/references/from-its-builders-furniture.md)); what stands in the city's own models is known to the run and never placed again.

**Light first**: every outdoor fitting already there is lit (`place-light`, The fittings already there).

**The spaces, planned.** The whole-place plan splits the outdoors into its streets and spaces (a square, a market, a court, a yard, a lane, a landing, a gate's mouth) and
asks of each what it is for, who uses it and when, what stands there for that (stalls, benches, a well, crates of a trade, a cart, a boat), and what frames it
(walls, trees, the seams of what is built). It gives a spot, left free, to each person and thing a quest stands there, to the law's labour with its bedroll and
to where it lets a person go (`place-law`), to a meal at midday and seats in the evening, and to each ride that leaves from it. A kit-built place's spaces and
their uses are the kit's (its zones, `spaces`, arrivals and reserves); its signs, doors and lights stay exactly as the kit built them. A place no kit built says its spaces in
`newworld/places/<place>/yards.json`, in the form of [spaces for dressing](../../../docs/design/spaces-for-dressing.md), and is then dressed by the same list and run.

**Covered and open-sided spaces** (an arcade, an open-sided hall or room, a porch, a market stall under its awning) are a kind of space of their own, each with its own
row. Under the cover it is planned as a room: who uses it, its groups along the back wall and round the posts, its light, what hangs from the
beams. At each open side it is a street: the way past and the way in stay clear. Goods that rain spoils (bread, cloth, paper, salt, spices) are laid only under a
cover. A stall is one group with one holder: the counter on its pitch, that seller's own goods (`place-stock`, Goods on show), the seller's spot behind and the
buyer's before it. A stall the city built whole, taken in as one piece, is stocked by `python -m tools.places.placing stall <place>
<its ref> --person <seller> --at <where he stands, by the stall's axes> --write "<why>"`: its counter, steps and
shelves are found on its triangles and filled from that list; what stood there before goes with `--clears`.

### Placing

The list is `newworld/places/<place>/outdoors.json`; Gideon's is the model. No row holds a position. The command writes, places, measures and stocks (`ground`, `streets`, `view`), and stops where a
row is owed.

1. **A row for all of the ground.** `python -m tools.places.placing stretches <place>` prints each length of street with its area, the zones it passes, the homes and
   trades on it; the kit's zones, or the spaces of `yards.json`, are the rest. A space's row says its `zones`; a length of street its `street` and `between` (metres along it). The run says all ground no row holds.
   No ground is bare by its use: a ring, a stair and a back passage are dressed too. `"bare": true` is only for ground another place's list holds, and `of` says which place.
2. **`why`**, from [how Skyrim's streets are dressed](references/skyrims-streets.md) and its people: who uses it and what for, from the programme and the people. A stranger should be able to tell from the things alone which trade's street this is; two neighbouring rows that would read the same are written again.
3. **`defaults`**: the `palette` (the city's own pieces by word, `tools/places/placing/palettes_outdoors.json`), `"fronts": true` and the `growth`.
4. **`growth` fills the view.** Most of the dressing seen in a Skyrim street is plants: trees in courts and at a pavement's edge, creepers on blank walls and piers, ferns
   at a wall's foot. It is said for the whole place and changed in a row where a space differs: `climb` (share of blank wall
   grown over), `foot` (share of wall foot planted), `trees` (to each 100 m2 of open ground) and `why` (whose neglect or care it is; ground where nothing climbs or nothing
   grows at a wall's foot says 0 and the reason). Its kinds are the
   region's own in the palette, with sizes that suit a street. The run never grows one across a window, a lamp or a doorway, in a way or under a roof. A burial ground is planted at its
   graves, as four in five of Skyrim's are, with the `votive corner` set beside them.
5. **`sets` say who lives there**, by word (`sets_outdoors.json`). A set is one trade's or one person's working spot or heap: bathers' shoes and linen on
   a bench, the watch's fire buckets, a clerk's rolls beside his bread. Prefer what a trade leaves standing (a stall frame, a cart, goods stacked under an arcade)
   to pots, which are too small to fill a street. Where a space's people have no set of their own, write one there: the thing they work at, then two or three small
   things only they would have. A set in over a fifth of the spaces is told, and is replaced by particular ones. `"cargo@crate stack"` stands on the kit's
   pitch of that role. A stall says its `holder`, and its goods are what the traders' list says that person sells. A counter the kit built itself is
   said under `standing` (`{role: ref id}`), and goods are laid on it. In a small open court, goods go where people come in and work, not all into its one dark corner; a narrow pier
   is dressed along one side. Where a space has little wall, what stands against walls goes to its edge by itself.
6. **House fronts are not listed.** `fronts` finds each house whose door opens on the space and who lives there,
   and `fronts.json` gives what a trade leaves at its door; about half of the other houses have one set and half
   have none, as in Skyrim's own cities (`newworld/sources/life/skyrim_fronts.json`). A trade it does not know
   gets a row there, once, for every place. A shop's or a hall's front has the largest true thing of its trade (a rack of smoked fish, nets on their frame, a hide on its frame, a pot
   rack or kiln, a nest mound, a boat drawn up), since a pot, an egg basket or a jar does not say a trade from the street. A thing Skyrim builds of parts is laid whole (a log on its
   sawhorse, a hide on its frame): a cut log alone is a plank on the ground. It stands in front of the porch, where a walker on the approach sees all of it.
7. **Goods to Skyrim's number.** Where a row's sets and fronts leave a space short, the run draws from the place's common goods (`goods` in `defaults`: a set and its share, as `{"casks": 3, "wood store": 2}`; a row of another kind says its own) until as many things are set down to 100 m2 as in
   Skyrim's streets and yards, and as many that open. Casks, sacks and crates nearest the doors open: each has its owner and its stock row, written after the run.
8. **What the run keeps clear**: the cartway, stoops and stairs, a door's ground, the spot of anyone who works or stands there and what the kit keeps clear; it uses a pavement only
   where the way past stays open, and every space's ways are walked after it is filled. Each seller is stood behind the stall as it was placed, facing whoever buys, in a ring of 48.
9. **What was left out** is in the space's `log.txt`, each with why. `python -m tools.places.placing streets <place> <space> --ground` draws what is underfoot, bright where a thing may stand. Cure by class: a set that fits
   nowhere gets a smaller piece or another way to stand, a kind of ground read wrongly is the tool's, and only what is true of this one space is its row's.
10. **The measure** (`view`, or `python -m tools.places.placing bare <place>` alone): a walker every few metres of every street and space, how much of what they see close by is dressing and
   how many looks have none (the world's own plants round it, a kit's living hedge and a works' heaps and hoist are dressing too, as Skyrim's are), against the middle of Skyrim's own five cities, streets and yards apart (`newworld/sources/life/skyrim_streets.json`). A space
   under it gets more growth or another trade's set. A space at it is finished. The lane check holds a changed row to the same.
11. **Its cost.** The build joins every plain static of a 20 m square into one model (`tools/places/joined.py`), so what is fixed costs nothing to add; each fire, fern, shrub, loose good and
   thing that opens is a draw of its own. So casks and crates away from the doors stay statics, and so does always a tool that leans (a loose shovel slides as its cell loads and ends
   inside the sill it leant by). `python -m tools.kits.view_cost <place>` counts it before hand-over ([its whole cost, counted](../place-kit-finish/SKILL.md)).

After the place is built, `python -m tools.places people_mesh <place>` proves that each person still reaches their spots. The outdoors' own checks are the seams and
the grass, below. What a place asks of its builder so that all this works is [spaces for dressing](../../../docs/design/spaces-for-dressing.md). One thing alone outdoors (a story thing, a
sign, a plant at a seam) goes in by the hand's verbs (`place-look`, Placing a thing).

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
that stands in deeper water (a pile, a pier's foot, a wreck) has no ground seam: it is left bare, and `seams` leaves
it out. A kit's own strewn stone (its chips, spoil and litter) dresses the seams it lies along, and takes plants among it. This holds for
kit-built and carried places alike: at a kit place, the outside of its curtain wall, every building's foot and every
edge of its kit roads.
Dress a seam stretch by stretch: one `edge` run on one side or stretch (`place-look`, "A run along a seam"), with a
palette mixed for that stretch (mostly rubble and stone at a ruin, scree or scarp; grass and fern at a hut; grass,
fern and stone elsewhere), its seed its own so that no two runs repeat; then the next stretch. What `seams` still finds bare is laid again with another palette or setting. `python -m tools.places seams <place> --all` walks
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
person (a wall, a hut) and a block that is worked on, narrower than a walk. Cure a failure before dressing it: bring the land up to the edge with a local grade along each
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
- Every way in shows harmless life by day within Skyrim's median nearest critter to a village (20.5 m,
  `newworld/sources/ecology/skyrim_villages.json`), as Skyrim's villages do: the region's day kinds as the ecology
  binds them (`bindings.json` `critter_kinds`: bees for cicada-chorus, dragonflies for reed-borer, Skyrim's circling
  bird for crow or kingfisher), each placed by hand on dry open ground in a walker's view of the arrival, clear of the
  way and of what the place built (`look <place> place <base> x,y --above 60`, the bird `--above 900`). A place's
  night torchbugs do not count by day. Measure the nearest of each kind from `arrival.json` before and after.
- A porch or vestibule before a door is dressed as its maker dresses that entrance, read from the maker's own uses of
  it (every source bundle that places the piece): Black Marsh leaves its mud dwelling's entrance bare but for its
  door and, in some, a light. Nothing stands on the way from the porch's mouth to the door.
