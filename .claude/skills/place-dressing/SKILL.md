---
name: place-dressing
description: A place's dressing - each room furnished by hand for its household (furniture, clutter, tableware, things seated on real surfaces, no floaters, bleeders or lone things), lights with their fixtures, lights on what we add, rope lanterns hung from the Hist and its trees, each living Hist's sap pool and its torchbugs, crafting stations added by their workers, a promised shrine's Hist, the signs and banners that say whose a place, a locale or a thing is (the palette, found by the piece index), and the source's collision boxes and triggers. Use when a room is furnished or refurnished, and when a light, lantern, sap pool, station or invisible wall is judged, missing or wrong, including a lantern floating in the air.
---

# Furnishing, lights, lanterns, sap and stations

Step 9 of the place path ([place-system](../place-system/SKILL.md)). Stages: `lights`, `hang`, `sap`, `stations`,
`primitives`. Each runs on the place as it stands (`draft <stage> <place_id>`) and is then looked at; what the
baseline carried from the source (its lights with fixtures, its lanterns, its collision boxes) stays as it came.

## Lights

- A light belongs to its fixture: the nearest lantern, sconce, window or fire within 128 units in the source. It
  stands at its source offset and goes when the fixture goes; `draft check` fails a light more than 16 units off.
- What we add is lit as Skyrim lights it: an added forge carries LightForgeFire01 in its own frame (`draft check`
  fails an unlit added forge); an added smelter or alchemy lab carries none. A town's streets on a way in are lit as
  [town-approaches](../../../docs/design/town-approaches.md) says (a lamp post, brazier or lantern every 30 m at most,
  and at each threshold and junction); other added walks and steps at the rate the source lit its own, usually none.
- Every light source we add carries its light: a candle, chandelier, sconce, brazier, fire, forge, glowing crystal or
  anything else the measured pairing holds (`tools/places/light_pairs.json`: what Skyrim, its DLCs and our source mods
  place with a light beside it, that light and its offset in the thing's own frame). The `lights` stage, `look place`
  and the studio's Add things all add it, seated on the thing; `draft check` fails an added source without it. A thing
  that looks lit but was never placed lit takes the light of the measured thing of its class nearest its size, at the
  flame or glow its own mesh shows; one named an unlit variant, or not a source at all, gets none.
  A new source plugin is measured again (`ArgoniaPlacesBuild lightpairs`, then `python -m tools.places.light_pairs`)
  before its things are added.
- A sconce, torch holder, shelf, sign or banner hangs on a wall: in the studio Hang on a wall and a tap on the face
  (or tap a wall when adding one) puts its back on the wall's real face, turned to face out, seated on that wall.
- Every glow has a fixture in view and every fixture glows: a lit shell, a white streak on a post or a glow at a
  wall's foot with no lamp or fire is a light to move onto its fixture or take out.
- A light shaft (`FXAmbBeam*`, a sunbeam through mist) hangs as Skyrim hangs it: its origin is its bright top, at
  the opening or the canopy, and its faded foot reaches the ground (`probe` gives the foot's height over the ground:
  raise the shaft until it is 0). One sunk with its origin near the ground puts its bright core at eye level, a white
  glare with no source. The studio does not draw it (`look undrawn`): place it by the probe and judge it in the game.
- Daylight in a room comes through a window the player sees: a lit pane in the wall, with its window light; a room
  with no opening (a mud dome, a root cave) is lit by its fixtures alone.
- The mud hut's amber panes (`MudHutWindow01`, `MudHutWindow02`) carry a back-light map and glow by day as by night:
  use them small and sparingly, in a wall, never as a roof dome.
- A guard's torch is stock (`place-stock`).

## Hanging lanterns

A place's Hist and the trees within 15 m carry King of the Murkmire's rope lanterns (`DLC2DarkElfLantern05Rope`,
`04Rope`, self-lit), 1 to 5 per tree (`newworld/sources/dressing/kinds.json`), each on a hang point of the tree's
mesh, seated `on` the tree and switched by the tree's enable parent; a dead twin (enabled opposite to its parent)
carries none, since no one is left to hang them in the ending that shows it. Run `draft hang <place>` (dry run:
`python3 -m tools.places.draft.hang <place>`) after a tree is moved, turned or swapped. A lantern floating in the
air means its tree moved: `look probe` it, then `draft hang`. `draft check` fails a lantern not on a limb of its
tree. A source's own hanging lanterns come with the baseline.

A promised station, stall, pool or shrine is a promise-list row; it turns `built` with the refs placed here. A camp's
fire, its spit and pot, its seats and the stall beside it, and every stack, crate and rack of clutter, stand off the
world's road and the walks (`place-streets`, Walks first): beside the way, near enough that the cook works at her
fire and its light falls on the tents, never in it; moved, they move together with their lights. A
Hist's sap pool, its clutch and its lanterns go on the living tree's enable parent where the place has quest states,
so a dead ending takes them with the tree (`place-story`, Quest states). A sick Hist's pool is fouled: our
`ArgoniaHistSapPoolFoul` (black sap scummed yellow-green) at the amber pool's spot and scale, on the sick state's
parent, the amber pool on the healthy tree's.

## A camp fire

A fire is one set, laid and checked whole (`tools/places/draft/fires.py`):

- **The hearth.** A base that reads as a hearth: a ring of stones, the burner `ALPAFurnWoodBurner01`, or Bethesda's
  `Campfire01LandBurning`, which carries its own rocks, logs and flame.
- **The flame.** On a base with no flame of its own, the flame effect `FXfireWithEmbersLogs01` 46 units over the
  base, at its middle.
- **Stands clear of it.** Every spot a person takes by a fire (a warm-hands or sitting marker, a watch's patrol
  point, a work or routine spot, a quest person's spot) stands 56 units (0.8 m) clear of the hearth's stones and
  logs, measured from its real triangles, never inside the ring; nearer, the game stands them in the fire
  (`fires.stand_faults`, in `draft check`).
- **The light and the embers.** The light at the flame's measured pair offset (`light_pairs.json`), the embers'
  sound at the flame. A fire pit's light or embers with nothing burning is no fire.
- **A cook fire.** The cooking stand with its stones (`CookingStand01WithStoneArgonian`) on the hearth's rim, its
  hook within 40 units of the fire's middle at the flame's height + 20, the pot on the hook: the pot and the stand
  share their origin and turn. The `stations` stage lays exactly this for a cook pot it adds outdoors (on the stand
  over the nearest standing fire, or a whole cook fire where none stands).
- **Under it.** Bare ground (Bare ground, below), never deck planks: a fire on a deck stands on a clay or stone
  hearth piece.

`draft check` fails a flame with no hearth base within 64 units, a flame on planks with no hearth piece under it, a
pot or spit more than 60 units from its fire's middle, a fire with nothing under it (its base more than 24 units
over the ground or a deck), a camp fire's light or embers with no flame beside it, and a standing lamp (a brazier)
with a foot on nothing, by its real triangles. A lamp's own flame is tested by the lamp's feet, not as a fire.

## Bare ground

The game grows grass from the land texture, not from placed plants, so clearing plants never keeps it from growing up
through a deck's planks, a stair's treads, a fire or a bedroll. `python3 -m tools.places draft bare <place>` paints
the place's streets' grassless texture (`paint.jsonl`, rows `stage: bare`, `under: <ref id>`) under every deck,
platform, floor, stair or step run, fire set, brazier, hearth, bedroll and sap pool, from the piece's real triangles projected
to the ground, 1 m beyond them, out to every land vertex that footprint reaches. A deck whose lowest floor stands
higher than the tallest grass the place's land grows (measured from the grass models and their height range) shades
nothing a player sees growing through it and gets none; nor does a piece under paint a hand laid there. Run it after
such a piece is added, moved or swapped; it adds a row for a new piece and keeps every row that stands. Judge it with
grass drawn as the game draws it (the studio and `strip` grow no grass where grassless paint holds the ground).

## Hist sap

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

Small life by day lies along every walk of a place, as round Skyrim's villages: each point of the place's walks has a
calm animal or a day critter spawner within 78 m (Skyrim's median nearest calm animal round its villages). The world's
ecology lays its calm kinds round the ways in and keeps clear of what the place built, so a walled town's streets, its
squares and its landing have only what the place sets itself. Set the region's own day kinds (the ones the ecology lays
round the place's arrival: bees, dragonflies, flesh flies by fish and meat, frogs and mudskippers at water) as exterior
spawner rows beside the walks, on open ground or over water, never in a doorway, seated by their rule (60 over the
ground, or over a deck). `python -m tools.places check <place>`'s wildlife check fails a place with a walk point
farther than that from day life and names the first; night-only spawners count for nothing by day. Each way in of
the place (its arrival and each road's threshold) has a day critter spawner of Skyrim's own within 20.5 m (Skyrim's
median round its villages), the world's or the place's; the same check fails a way in without one, unless the place's
`critters_owed.jsonl` holds it for its agent.

A pool the record's look promises that is not a Hist's (black mud, a still pond) is the same puddle outline with the
water type that reads as it (Skyrim's `WaterPuddle`, `PuddleWater`, near black, for black mud), set by hand as an
exterior row seated `stilts` on a flat low spot between roots, clear of streets, houses and the water line.

## Where people spend the day

People do what the place lets them do: a sandbox uses the idle markers, seats and work furniture within its radius,
and with none there a person stands. Each place carries, per resident (guards apart), at least 1.5 idle markers, 3
seats and 0.7 to 2 pieces of work furniture ([town-life rule 33](../../../docs/research/skyrim/town-life.md)); a third
of a village's or camp's outdoors.

1. `python -m tools.places.life handwork <place>` lists the faults and proposes spots: a warm-hands marker and a seat
   by every fire, a browse marker at every stall or counter, a look-far marker at the end of every jetty.
2. Judge each spot by eye in the studio scene and place it by hand: the marker stands on the walking mesh, inside the
   radius of the sandbox meant to use it, facing what it plays at. Work furniture stands at least half a metre clear
   of a rail or wall beyond it: a worker leans over the bench as they hammer, and a rail at its far edge takes their
   head.
3. An idle marker plays at a thing: warm-hands at a lit fire, spit or brazier within 3.7 m; browse at a stall,
   counter or table; chopping at a block; a lean at a wall. A marker carried without its thing drawn (its fire's
   enable parent left disabled, or the fire pruned) is a person acting at nothing: give it its thing or take it out.
4. The marsh kit: SweepIdleMarker, BrowseIdleMarker, IdleFarmingMarker, WarmHandsIdleMarker (and its stand and
   crouch kin), LookFarMarker, PrayerIdleMarker, King of the Murkmire's PrayCrouchedSandboxMarker at the Hist,
   SitLedgeMarker and SitCrossLeggedMarker, the chopping block and the Cypress block, the tanning rack, the Argonian
   cooking pot and spit, NPCCarpentersWorkbench, HammerTableMarker and HammerWallMarker, the alchemy workbench,
   WoodPileCypress, King of the Murkmire's ALPA rustic chairs, benches and beds, and the fish rack. Net-mending is
   SitCrossLegged with a net beside it; reed-cutting the chopping block; drying fish the tanning rack; boat work the
   carpenter's bench with a boat on its rack beside it (Black Marsh's `01boatracked`); watching the water LookFar.
   A trade the record promises shows its work at its worker's spot: the thing being made or mended lies there, so a
   player who walks up sees the trade before anyone names it.
5. Run `life check` again: the floors met, every marker with its thing.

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

## Banners and signs

Whose a place, a hall or a quarter is, and whether it shows at all, is the design's call (`place-design`, Who
runs it); this section hangs what the call gives.

Signs and banners say who runs a ground and what a door offers. Every piece is hung only for what it was made for:
its palette row's `made_for`, shown in the piece index, says whose it is (one faction, one trade, one kind of house,
or any household). A faction's banner is never a place's general dressing, and a trade's sign never marks another
trade.

- **The faction that runs the place** (the place record's holder, or its `state` influence: the Xeech-Leel at
  Helstrom, the Archwardens at a fort they garrison) flies its banner on the ways in, flanking each gate and on the
  road out, at its seat of power and at the place's civic buildings (a council house, a levy's or guard's post, a
  jail, a keep). A place's guard or levy is its ruler's and flies its ruler's banner; it has none of its own. A small
  ground wholly its holder's (an outpost, a camp, a fort) may fly it anywhere in it, as Skyrim's war camps do at
  their tents.
- **Another faction** hangs its banner on its own hall, post, ship, camp or stall: a room the place's influences give
  it (`hall`), or one whose design row names it as theirs. Where several factions share a place, each area flies
  whoever runs it.
- **A trade's sign** (a woven disc, a trade banner, a board) hangs within 10 m of the door or stall of that trade,
  facing the street: a lodge's mark where someone lets a bed or a mat, an inn board on an inn. Each trader, smith, inn
  and healer by a way's street has one (town-approaches.md; the approach check's A6).
- **No town has a mark of its own**: no disc or banner is hung as "the town's" or "the place's". A state's banner is a
  faction's banner, and a tribe that runs a place flies its own weave as its banner (the Veesa-Teeleel's).
- **A banner carried from a mod** stands for that mod's world, so in general it is replaced by our own version: the
  same held model with our cloth carrying the mark of whoever it hangs for, made by `banner-make` (the Xanmeer banners
  of a xanmeer the Xeech-Leel sit in carry the Xeech-Leel's mark).

Within that, where, which and how many is decided case by case from the record, its people and its stories. Skyrim's
measure is a guide, never a quota (Skyrim.esm, a hold's banner): on the road out 0 to 6 (Whiterun 6, Riften 4);
outside the ruler's hall 0 to 6 a door, 2 at most halls; inside it 2 (Morthal, Dawnstar) to about 55 (Dragonsreach);
a barracks, jail or guard post 1 to 5; the street 0 to 12 (Solitude), none at Windhelm and Markarth; shops, homes and
inns none. A fort flies 0 to 2 at its gate or keep door, 1 to 4 high on its walls and towers, most inside its keep,
none in its yard; a war camp 3 at its tents. A guild or temple flies its own banner on its own hall only (Jorrvaskr,
the Temple of Mara, the Thieves Guild's cistern).

`python -m tools.places owners <place>` prints every hung piece not tied to its owner, and `--list` what each one is
tied to; the place's built check `owners` fails an untied one (a finding owed since the check landed is a row of
the place's `owners_owed.jsonl`; cure it and delete the row in the same commit as the cure). A new owner the records need a banner for (a state, an order, a
company) gets one made by the skill `banner-make`; a piece is never taken over for another owner.

Street name signs are a choice the design makes from what the place should feel like: an ordered city (Gideon,
Archon) may name its streets on posts; an organic, mysterious one (Helstrom) has none, and a walker finds his way by
landmarks, the trades' signs and the local map's door markers, as in Skyrim's cities. No written guide to a place is
hung or handed out. Junction signposts on the world's roads stand whatever the place.

**Finding them.** `python -m tools.places search palette [--kind K]` lists every piece by kind with what it shows;
`search query "<plain words>"` finds one ("smith sign", "inn sign", "Dunmer shop banner", "Argonian sign", "woven
hanging", "faction banner"), and `--kind sign` keeps a query to signs and banners. The palette's records are
`newworld/sources/art/sign-palette.json` and `faction-banners.json`.

**What the crosshair shows.** Every banner and sign hung in a place names what it stands for when the player looks
at it, with no "Activate", as a road sign's board names its town: a faction's banner "Banner of <the faction>"
("Banner of the Xeech-Leel"), a trade's banner or sign its trade ("General trader", "Hunter and trapper"), any other
palette piece its row's `shown_name` ("Weaving of the Veesa-Teeleel", "Xanmeer banner"). A household's
hanging that is no sign (a chime, a totem, bunting, a feathered basket) is marked `dressing` and shows nothing. The
build writes each banner and sign as a named activator with no script (`own_bases.py` `shown_name`; a held piece over
its own model and painted cloth, `NAMED`; the writer's `modelactivator`), the same model and collision as the static
it was, and the walking mesh treats it as that static. The crosshair shows the name alone, with no key and no verb,
since activating a sign does nothing: our SKSE plugin `ArgoniaSignNames` sends the engine's text-only crosshair line
for any activator of the places plugin whose model is in its list (`skse/ArgoniaSignNames/core/signnames.h`: our sign
and banner folders, then each held piece's model). A palette row added without its `shown_name` or `dressing`, or a
model missing from that list, fails `tools/tests/test_sign_names.py`, and a hung one fails the place's `owners`
check (`python -m tools.places owners <place>`). A change to the list is built into the plugin at the next play-machine
update (`infra/gpu-box/skse_build.sh`). Place the palette's piece; the name comes with it.

**The kinds, what each is, and what it tends to say to a player.**

- *Faction banner* (`ArgoniaBanner<Faction>`, ours): a faction's emblem dyed into cloth. Says this ground, hall, camp
  or ship is the faction's. Its index row gives whose it is (`made_for`) and where the faction's story puts it; the
  Xeech-Leel's is the state's. A faction's
  nature is in its story line: the Eelskins and the Chainbreakers are secret and their banner is a scratched mark
  that is found close to; a banner in the open tells the player what the story may want kept hidden. The
  Toh-Reel-Ka and the Shadowscales have no banner.
- *Argonian trade mark on the woven disc*: Mud Mother Grove's round woven disc on a stick frame, a trade's mark
  painted on its weave. A native sign at the door or stall of its trade: here is the smith, the sap seller, the lodge.
  Only the six made discs (`ArgoniaSignDisc<Trade>`) are hung; the held disc with its own spiral
  (`ArgonianLakeHouse.esl:000010`) stands for no trade and is never placed.
- *Trade banner*: a hanging in leather, reed mat, crocodile hide or snakeskin carrying a trade's emblem. Says the
  same as the disc in a heavier, more public way; a market or a busy wharf reads it from further off.
- *Argonian hangings*: the totem, bone chimes and drum of Mud Mother Grove, King of the
  Murkmire's second Saxhleel tapestry, bunting and feathered baskets, the Xanmeer banners of Murkmire and Cipactli.
  Dressing: a household's or a festival's, or the old ruins' own; not a trade and not a place's mark. The clawed hide
  banner and the black-and-gold Saxhleel tapestry are not among them: each has the one meaning below.

**Signs of ours with one meaning.** Each is used for that and for nothing else; a place that needs another meaning
takes another piece from the palette.

| Sign | What it means | Where it hangs | Never used for |
|---|---|---|---|
| Clawed hide banner (`ArgonianLakeHouse.esl:00003F`, Mud Mother Grove's dark hide with a pale claw foot; hung by `signhang --kind flat --rod`: banner, rod, two ties) | The hunters' and trappers' trade: a shop or stall that sells hides, game, snares and feathers (a worker with the trader-hunter service). Shows "Hunter and trapper". | Beside the door or stall of that trade, upright on its rod at its own scale, clear of the wall, where a walker meets it first. | An elders' house, wardens, a way in, a weir, a faction, a test rig. |
| Black-and-gold Saxhleel tapestry (`King of the Murkmire.esp:0157EC`) | The Veesa-Teeleel's weaving: the banner of that tribe where it runs the place (its towns, wardens' posts and weirs). Shows "Weaving of the Veesa-Teeleel". | Where the tribe runs the ground, as a faction's banner hangs (ways in, the wardens' post). | Any other tribe's or household's place. |
- *Dunmer shop banner*: Journey to Baan Malur's Morrowind-style cloth banners (smith, cornerclub, clothier,
  bookseller, alchemist, goods, pawn, welcome, danger, Telvanni), and Raven Rock's two trade banners. A Dunmer
  hall's way of naming a trade: cloth on the wall beside the door.
- *Board sign*: a painted board on a bracket or post, the Imperial and Nordic timber way: the game's trade boards,
  Jokerine's magic board, Dawn of Skyrim's bookshop board, Project AHO's four unlettered boards (cauldron, anvil,
  stag and arrows, quill), and the Topal Bay Company's ship on a blank board.
- *Embroidered banner*: Incaendo's cross-stitch banners, unmarked: a Nordic or Imperial hall's colours. Not
  Argonian cloth: only a foreign-run hall hangs one.

What a piece means is part of the call. The tankard-and-loaf inn board is the one sign a player reads at once as an
inn, so an inn or eating house hangs it, its disc beside it if wanted; an Argonian marker is the disc or a hide or
reed banner; Imperial and Nordic timber places
take boards; a Dunmer hall takes cloth banners. A foreign-run shop in a marsh town may rightly hang its own foreign
sign. A board lettered in English, or naming one Skyrim inn, reads as Skyrim and is passed over.

**Two ways to use them.** A swap: a source's banner or sign that says the wrong thing for our place (another power's
banner, a Nordic shop board) is swapped in place for one that says the right thing, keeping its spot
(`look <place> swap <piece> <key>`, `place-adapt`), or deleted where the place needs nothing there. A banner carried
from a mod is replaced like for like by our own version of it: the same held model with our cloth, exactly where the
carried one hangs, at its position, turn and scale (`swap` keeps them), never moved or rehung; none is added where
the source had none unless the owners rule needs one. Every one of a held banner the palette replaces is swapped,
in every room: the draft check names any left in a place that hangs its palette banner. A piece placed fresh: added where the place, a locale or a
thing needs to be known for what it is. A faction's banners go on, at, by or flanking the building it runs, wherever
a walker on the approach to its door sees them whole and reads the building as theirs: never on a face turned from
the approach, through a wall or rock, or across the doorway a person walks through. A door's mouth or porch mesh is
not that doorway: a banner on the mouth's front beside the door is where it belongs.

**For reference, a comparator.** `python -m tools.places search signs-count <source-bundle> [--space S]` counts a
held place's placed signs and banners by kind and space from its references (Riverwood, Whiterun, Raven Rock, a
camp; any `src.*` bundle). It shows how one comparable place did it; it is a reference, never a number to meet.

**Practical facts.**
- A disc's picture is upright when its model +Y points up: the disc lies flat in its model, so turned up by hand
  with a pitch of +90 degrees its +Y points down and the picture hangs upside down (the spiral's stem at the top).
  `signhang` turns it right; a disc turned by hand is checked with `xform.matrix(pos, rot)` applied to (0, 1, 0)
  coming out as +Z, and looked at.
- A held piece whose body the game drops at cell load (a woven disc, a jar of eggs, a hanging meat) is placed as its
  still copy, `argonia/still/<held path>` (tools/newart/still.py, listed in `newworld/sources/own/still_models.json`),
  made from the held model on every update. The held model stays staged, as every installed file does, and
  `python -m tools.newart.still build` names `restage <row>` for a listed model the disk lacks, which is cured by
  `infra/gpu-box/stack.py stage --again <row>`.
- A banner hangs plumb as the game draws it. A skinned banner (Incaendo's model and the hide banner `00GV_Banner01`
  are both Skyrim's `GenericBannerRed01`, posed by its bones) hangs plumb with no X or Y turn, as Bethesda places
  it; its stored bind pose leans 27 degrees, and the studio draws that bind pose, so in the studio it leans though
  the game hangs it straight. A record tilt that straightens it in the studio leans it 27 degrees in the game,
  through its post. Any other banner model carries its own lean at rest, measured from its mesh and taken out (a
  Morrowind shop banner, the Whiterun hall banner model, is turned 37 degrees). `--lean` sets another.
- A banner hangs clear of the post or wall it hangs by and of everything else, through its whole sway. How far it
  sways is read from its model's own animation (`signhang.swing_of`): Skyrim's GenericBannerRed01 and every banner
  made from it key each bone to one pose, so it hangs still and its rest pose is all it ever covers; an unskinned
  swaying cloth (an MSTT) swings about 39 degrees either way about its top edge; a cloth whose animation cannot be read
  is taken to swing its full length any way from its top. Its lowest reach stays over the ground, and its sheet passes
  through no wall, roof, stall or brazier beside it. `python -m tools.places signhang rehang <place> [--only <ids>]`
  hangs again plumb, as one agent edit, a banner that hangs by a wall or post of its own; a banner carried by its own
  rod or beam is hung again whole by `signhang --kind flat --rod` or `--kind banner`, never pushed off its rod.
- Every sign is fixed to something by its real triangles, never by a box: a beam's inner end let into the wall or
  post, a rod let into the post's face, the cloth's top band resting on the rod's front, the ties over the rod and the
  cloth, the discs on their ties, a sign's own post sunk in the ground. Where no wall or post is within reach, the
  sign stands on a post of ours from the palette, sunk, beside the door. A blade sign out over the street keeps its
  lowest edge 1.9 m over the ground under it. `draft check` reads all of it from the meshes (`signhang.sign_faults`),
  outside and in every room that holds a sign or banner of ours (a room's walls and floor are its surfaces; the
  source's own hangings in it are its maker's and are not judged; a wall-sized static its maker filed as clutter, as a
  ship's partition wall, is a wall like any other):
  a set whose pieces do not meet, a set touching nothing ("not fixed" within 30 units, "in the air" beyond), a
  blade sign under a walker's head, and a cloth into the ground or through a solid each fail; a finding waiting on a
  call outside the place is owed in its `signs_owed.jsonl` with why.
- A flat hanging's rod is a hand longer than its cloth is wide (`signhang` scales the rod to fit), so the ties go over
  the rod and not past its ends.
- A place's banners are one family of cloth (all hide, all woven reed, all one faction's dyed cloth), and a crest
  that reads near-black or mostly see-through at a distance (Incaendo's 01, 03, 05 and 11) is not used.
- Every sign and banner is hung by `python -m tools.places signhang <place> <key> --kind
  disc|banner|flat|walldisc [--rod] --on <post or wall> --at x,y,z --facing deg --tag <T> --why "<why>" --out
  ops.json`, then `look <place> op ops.json`, looked at and committed. `--on` names the piece it hangs from; `--at`
  is a point on that piece's surface (x, y) and the height of the beam's top (z), about 2.9 m over the ground so the
  lowest edge clears a head (flat and walldisc: the heights below); `--facing` is the
  heading out from the wall (0 north, 90 east). It reads the real triangles of the post or wall and writes every
  piece of the hanging as rows named `<place>.SIGN<T><PART>`:
  - `disc`: the woven disc hangs from a short beam let 3 cm into the post. Two discs hang back to back, 12 cm under
    the beam's outer end, on two ties, with a bone chime under the inner end. The beam reaches out from the
    building toward the street, and the faces look along it, to the walkers coming either way.
  - `banner`: a trade banner hangs as a blade sign, its top on a rod tied under the same beam. It is turned
    upright and its face looks along the street.
  - `flat`: a faction banner or a hanging is turned upright and laid on a wall, its back on the wall's face and its
    top at z. With `--rod` it hangs from a rod let into the wall or into a post's front face, its top on the rod's
    middle at z, its back on the rod's front, and two ties go over the rod at its top corners. A trade banner hung this
    way is the shop's sign where the eave is too low for a beam: on the face of the post beside the door that the
    way in looks at, scaled so its foot is at about waist to chest height.
  - `walldisc`: the woven disc is laid flat on a wall or a post, its painted face out and its picture upright, its
    centre at z (about 1.6 m up), 71 cm across by default. Use it under a low eave, beside the door the walk comes to.
  To find `--at`, cast along the wall's outward line beside the door, off the door's line and the walk; `--facing` is
  the heading the door itself looks out on, so the sign hangs on the door's own wall.
- A building rescaled or moved whole leaves the signs on its walls where they were: hang each again by `signhang` on
  the building as it now stands, and read the sign faults after.
- A sign on its own post (a board sign's post and arm) stands beside the door with its upright by the building
  and its arm projecting out toward the street, the board hanging from the arm's outer end, its face square to the
  building's wall so a walker along the street sees it. It is held at its own scale: a board sign is the size of Skyrim's (the Bannered Mare's board,
  75 by 100 units, scale 1), never scaled up to read farther.
- A sign is judged as a walker meets it, in three steps, in this order. The view: stand on the street's centre line
  20 m off, where a walker first has the door in sight, and clear what stands on the line between (a lamp post
  moved aside, a world tree cleared as a clear row). The place: the sign as the game hangs it (above), with nothing
  in front of it and a lamp whose light falls on the face the walker sees, its lantern beside the board, never in
  front. The size: the held piece's own scale, measured against Skyrim's sign at the same distance. At 20 m a sign
  reads as a sign at a door; its picture reads as the walker comes closer.
- Every shop and hall carries, beside its sign, the largest true thing of its trade at its door, judged the same way
  (a rack of smoked fish, nets on their frame, a hide on its frame, a pot rack or kiln, a nest mound, a boat drawn
  up): a small thing (a pot, an egg basket, a jar) does not say a trade from the street. A thing Skyrim builds of
  parts is laid whole, as Bethesda lays it (a log on its sawhorse, a hide on its frame): read the part's own mesh
  before choosing it, since a cut log alone is a plank on the ground. It stands where the walker on the approach sees
  it whole, in front of the porch, never behind the entrance's walls (`look <place> at <piece> --eye --stand=x,y`
  from the approach).
- A hung sign's model is a fixed body: a model with loose physics is dropped by the game at cell load and lies on the
  ground. Choose a fixed piece, and see it hanging in the game on the walk (`place-walk`).

## Things outdoors

- Nothing stands on its rim or hangs in the air: a disc, a shield or a dish stands against something or lies flat;
  a leaf grows from a stem; a cloth hangs from a bar and a line ends at a post.
- No mirrored pairs: two of one piece either side of a way read as made by a tool; vary the pieces or their turns.
- No even rows: plants, stakes and stacks set in a grid read as planted; scatter them as they would fall or grow.
- A boat lies at water, afloat or drawn up on the bank's edge, never on dry grass; only a boat on its building rack
  at a boat-wright's bench stands ashore, by the bench.
- A trough, a rack or a stack stands against a wall, never through it.
- Every way in shows harmless life by day within Skyrim's median nearest critter to a village (20.5 m,
  `newworld/sources/ecology/skyrim_villages.json`), as Skyrim's villages do: the region's day kinds as the ecology
  binds them (`bindings.json` `critter_kinds`: bees for cicada-chorus, dragonflies for reed-borer, Skyrim's circling
  bird for crow or kingfisher), each placed by hand on dry open ground in a walker's view of the arrival, clear of the
  way and of what the place built (`look <place> place <base> x,y --above 60`, the bird `--above 900`). A place's
  night torchbugs do not count by day. Measure the nearest of each kind from `arrival.json` before and after.
- A porch or vestibule before a door is dressed as its maker dresses that entrance, read from the maker's own uses of
  it (every source bundle that places the piece): Black Marsh leaves its mud dwelling's entrance bare but for its
  door and, in some, a light. Nothing stands on the way from the porch's mouth to the door.

## Furnishing a room

Where a piece (a building, a frame, a leaf, a fixture, a piece of furniture) is used in more than one mod, how and where it is used (its leaf, offset, scale, setting, what stands with it) is read from a mod other than Black Marsh & Valenwood first; Black Marsh & Valenwood's own use of it is followed only when no other mod uses that piece.

Each room is furnished by hand inside it, for the household `place-rooms` gave it, looking from the way in at eye
level (`look <place> in <room> overview`, `at <thing> --eye`, `--lit` to judge shape). The tools are the hands
(`move`, `turn`, `tilt`, `roll`, `sink`, `scale`, `delete`, `duplicate`, `swap`, `place --within`) in a scratch session.
The shell is right first (`place-rooms`, Fitting the building outside): every piece set on a table is set again if
the table moves, so the large pieces are settled before anything goes on them.

1. **Who lives here decides it.** Read the household's people (`place-people`): trade, wealth band, culture, the
   line of story, and how many sleep here and of which sex and age. Lay the large furniture first, to set each
   part's use (beds or mats, the hearth and its pot, the table, the workbench, the store); then the small things on
   the surfaces; then a vignette or two that tells something of them (a net half mended over a stool, two cups and a
   bowl for a visitor, a sick child's mat by the fire, a drinker's jugs by his bed and his tally of debts on the
   table). The furniture says who sleeps here: one bed and two mats is a mother and her young; a double bed and a
   floor mat are a couple and their grown child; a chest of women's clothes beside a smaller one of men's tells a
   house of more women than men. Each household's rooms hold at least one thing of its own trade or story that no
   other room of the place holds, read from its people rows and the place record's `idea` and `look` notes; the
   household's trade reads from the arrival view (a net loft's nets, a trapper's hides, a raftwright's tools), not
   only from a corner the player must walk to.
2. **One set, one band.** One culture's set and one wealth band per room, unless the household gives the reason (a
   trader's one foreign piece, a border family, a servant's cot in a rich house); a poor home may hold one or two
   better pieces, a gift or an heirloom, never a rich man's set. Sleeping follows the dwelling: a hut, a raft or a
   stilt deck over water sleeps on hammocks, mats, hay and bedrolls; over water, hammocks and mats only; a bed is a
   richer house's. Floor covers in a marsh house are reed and grass mats, reeds and woven rugs where we hold
   them, never fur: the swap pass (`place-adapt`) judges floor pelts as it judges fur bedding, with the candidates
   tool. Tableware and soft goods by culture and band: [room goods](../../../docs/design/room-goods.md), one row per culture, each
   piece marked canon, extrapolated or chosen from what we hold; take the row, and what tells that culture apart.
3. **Things stand by something.** Floor-standing things stand against a wall or furniture (within about a metre, as
   96% do in Skyrim's houses); small things go in groups of three or more on a surface or a shelf; nothing stands
   alone in the middle of the floor or in a way. Stacks lean and vary: a heap of baskets each turned its own way.
   Shelved books look read: leaning on each other, at different depths, some laid flat, broken by a bookend, a pot
   or a candle of the room's own set, never a row squared to the shelf edge. Hangings: one tapestry or banner
   design in a room, or two alternating; a great hall may hold more; each hung centred on its wall section, its pole
   and cords clear of the beams and ceiling.
4. **Lay each thing as it rests under gravity.** A fish, a blade, a tool or a feather lies on its side, its thinnest
   axis upright; a jar, a bottle or a bundle stands on a face of its own shape that holds its centre over what it
   stands on, never on a point, an edge or its fins. Choose the face from the mesh, never its bounds:
   `python -m tools.places.rest <place> [--space <room>]` names every laid thing that does not rest so, and the draft
   check fails it. A thing set as it is used (a rope, a stake, a woven panel, a book on a shelf) is not laid. Turn a
   thing only to set it as the thing rests, never to make the studio's drawing of it look right: where a model's own
   bounds (OBND, in the catalogue) and its drawn box disagree by a turn, the drawing is at fault; report it to the
   process lane and leave the row as the thing rests in the game.
   **Seat each thing on the real surface.** Choose the spot first: a place on the surface flat enough that the
   thing's whole base rests on one face of it (`look in <room> at <surface> --top` shows the surface's real faces;
   the uneven tops of rough marsh furniture have few such spots). `look place <base> <x,y,z> --within <what it rests
   on>`, then `probe` it: its feet meet the surface with neither gap nor cut. On a sloped or uneven top, `tilt` and
   `roll` in small steps (a degree, then a tenth), dropping it again (`sink` to contact) whenever it floats, until it
   rests flat; then `at <thing> --eye` from close by on two sides: the thing's lower edge meets the surface's edge,
   with no light under it and nothing of it hidden in the surface. Turn it about the vertical last, freely. Practise
   on round and square things before bones and skulls, which need the turn first and all three axes.
5. **Soft things give, hard things never.** A sack or a pillow sinks a little into what it leans on or lies on, as a
   filled sack would, but never along its sewn seam and never into the floor so its seam vanishes; a cushion sinks
   into nothing and nothing sinks into it but a sack or a pillow. Clothing laid on a chest or a bed may sink a little,
   and its underside (seldom textured) never shows from any angle: look from below eye height. A thick rug sinks
   into the floor, a fringed one until its fringe barely clears it; nothing on a rug sinks into it, and furniture
   stands wholly on or wholly off a rug. A round-bottomed bowl or pot is first set level by its own base, then sunk
   the same small depth everywhere in the room, never so deep the surface shows through its bottom. A thing that
   lies on another for real (a pelt over a chair, a net over a rail) is placed lying, never left to fall.
6. **Scale.** A thing a player can pick up keeps scale 1 (dropped again, it comes back at 1); crates, barrels,
   chests and strongboxes are never scaled; furniture not under 0.9; baskets, urns and jars 0.9 to 1.1; sacks not
   under 0.75 (a small sack is its own piece); plants and rocks freely. To fit a rug or floor cover to its room,
   move it first, then swap it for a held one of the right size (`look swap`, the candidates tool); only a cover
   that neither move nor swap can fit is scaled by hand (`look scale <piece> <s>`, which refuses furniture, standard
   containers and what a player picks up), and within Skyrim's own range so the weave does not stretch: 0.9 to
   1.5 (nine in ten of the 295 rugs in Skyrim's interiors we hold; never past 2.1, its largest). A source's cover
   already scaled past that is drawn back toward it, never further out.
7. **Lights in a room.** The room's own fixtures carry its light (Lights, above). Light many small sources rather
   than one strong one, so every piece of furniture is lit by at least one: a hanging lantern lights the room, a
   candle its table, a lamp the gaps between; a settled room is warm, a ruin or a cave is lit sparingly and left
   dark between lights, for the player's torch. A hearth has its fuel and its flame: logs or peat under a lit fire,
   the pot on a hook or an arm over it, never a pot over a glow disc or kindling stacked above the flame. Keep a thing a hand's breadth off a flame or a lamp's glass (a pot
   pressed to a candle reads as burning). Skyrim's own rooms light sparingly: a median six lights in a room, two of
   them casting shadows, and never more than four shadow-casting lights or six lights in all reaching one spot (63
   vanilla interiors measured); a room of ours keeps within that, and `interiors check` names a spot past it. The room's ambient
   light and fog are its lighting template (`place-rooms`, Cell settings); judged lit in the studio's night view,
   light itself is the owner's in-game call.
8. **Keep it walkable.** The way from the door to every bed, seat and work spot stays open (`in <room> walk door
   <thing>`, `playwalk --rooms`); a moved piece that blocks the room's walking mesh is moved again (`place-streets`,
   A room's walking mesh).
9. **Settle the seats.** Place each piece by hand where it belongs, near enough; then `python -m tools.places
   interiors <place> settle --space <room> [--ids <id> ...]` finishes every seat at once from the meshes' real
   triangles: each piece drops (or comes up out of a sink) onto the surface truly under it (floor, table top, shelf
   board) and moves the least distance out of a wall or a neighbour, keeping its heading, never through a wall and
   never off its surface. Only a surface meant to bear the piece holds it: the room's floor bears anything; a
   table, shelf, counter, desk, cupboard, chest, crate, barrel or bench bears small things on it, and an open
   basket, bowl, tub, trough or nest bears small things in it, never furniture (no
   chair on a table, no bed on a bed); a thing merely underneath bears nothing. It never chooses a spot: a piece it
   cannot clear stays exactly where you put it and is reported with what it still cuts, and is yours to move. A pot, cauldron or spit over its fire or stand is left as you set it, and
   the fire is never an obstacle to it; a thing standing on a table rides on it. It leaves alone the room's shell,
   walls, frames, beams and doors, a thing set on a wall (flat, upright, its face against the wall; a flat thing lying level is on a surface: a mat, a hide, a
   runner, a net, hung game), a lantern or rope with no surface under its foot (a lantern on a table is seated), a piece whose
   fault is accepted (`draft.accepted_faults`) and a row the owner placed. With no `--ids` it settles the hand's own
   furnishing of the room. Its moves are one stroke in the look session: look, `look undo` what you do not keep,
   then `look commit`; `--dry` only reports, `--commit "<why>"` writes it as your draft edit at once.
10. **Check, then look.** `python -m tools.places interiors <place> check --space <room> --session` names every
   floater, every hard thing cut into another or into a wall, every loose thing alone, every ruled row, every
   piece scaled against the rule of 6, every furniture piece half on a rug, two copies of one book or more than
   three books in a home, more than two tapestry designs, a kit's shell piece off its grid, and a light whose spot too many lights reach;
   mend each. It also
   says whether the room holds more pieces than nine in ten of Skyrim's own interiors (`over_refs`: then thin it, or
   split a great room in two cells) and whether it has a north marker. `interiors <place> alike` confirms the room
   is no copy of another. Then the hand-over look for a room (`place-look`, The hand-over look: a room); commit the
   session (`look commit`) room by room.

Never copy a whole arrangement from another room or source (take single pieces, never a set laid out); clutter
only as the household needs, judged by eye against Skyrim's comparable rooms, never to a count. Never build a piece
we lack out of others (chairs bled through a wall to make a shelf, a heap of small rocks for a stair): take another
held piece that does the job, or name the gap to the lead.

## Walls of one colour

No wall, floor or ceiling a player sees is one plain colour, and one plain board laid over every wall is one plain
colour too. The cheapest cure is the plan: before carrying, take the candidate plan with the least glaze and stone
that suits the household (`place-rooms`, The plan); a room that needs no facing is an hour's work, a faced one
two to three. A carried plan whose shell has glazed plaster (`interiors <place> surfaces --space <room> --planes`
lists every glazed wall plane: which way it faces, where it stands, its extent and area) has each field faced so
that no open glaze wider than a hand shows from anywhere a player stands, and faced as a builder frames a wall:

- **The frame.** A post at each corner and at each panel's end, and a horizontal rail along every join between
  rows of facing (Murkmire's cypress beams and platform pillars), the rows meeting or overlapping behind it so no
  seam of plaster shows above or below the rail. The rail and posts make a wall read as built and are where things
  hang.
- **Below the rail**, boards as a dado.
- **Above the rail**, by the household's trade, and no two walls of a room alike: woven reed and mat panels for a
  healer; hides and feather strings for a hide or feather trader; carved and half-finished boards, hides stretched to
  dry, tool racks and a woven mat for carvers; cloth and loom hangings for weavers; nets for a net loft; a wall left
  as reed or daub. A side room or alcove takes a facing other than its hall's. The plain board is used least where
  the eye lands first from the door.
- **Breaks.** Inside one wall, break a long run where the household would: shelves with bowls and jars, hung strings
  of fish, peppers and herbs, a net, a hide, a banner, each hung from a peg, the rail or a post.

A woven reed or mat facing shows the glaze through its weave, so it hangs over boards, never straight on the glaze.
Murkmire's plank walls are one flat face a few units off their origin: measure the face against the wall's plane,
so it stands in front of the glaze, never in it or behind it. Each facing piece stands upright 3 off the wall on its
glazed side.

**The door surround first.** A door is the first thing a player sees of a room, and the wall round it is boarded
before any other: boards on both sides up to the frame's outer edge, from the floor, and a board over the frame's
head, all behind the frame's face so the door still sits in its wall as it sat in the bare one, never across the
leaf. Where furniture stands too near a jamb for a board, a post (a platform pillar) closes the strip between the
frame and the furniture.

**Then every field, and every seam.** `interiors <place> surfaces --space <room> --open [--session]` lists every
patch of glaze still seen from straight on and from a slant: its side, where it stands, its extent and area, and
`door` on a patch in a door's surround. Cover each one: a field with boards; a seam between rows of facing, or a
strip at the floor or under a ceiling, with a thin board flat over it (a rail in front of a seam frames it, but the
seam still shows above and below the rail from a slant); a door's reveal with a frame. A facing piece never stands
inside furniture: set the board behind it 3 off the wall and move the furniture forward against the facing, or use
a post.

**Then the doors and the look.** `python -m tools.places.draft.doors <place>` reads every door again. A door it
now reads proud of its wall or sunk in it is judged against a facing piece near it (a board on the next wall can be
taken for the wall round the door): take the pieces near it out one at a time until the reading clears, and set
that one back or leave it out. Look at every door of every faced room from the room at eye height, straight on and
from a slant (`look <place> in <room> at <door> --eye --stand x,y --face deg --lit`), and at the room from its far
corners; read each still for bare plaster before calling the room faced.

The draft check holds every room of ours to this: a patch of open glaze over 1.5 m2 fails it (a faced wall leaves
only edge patches under that), and so does any open glaze in a door's surround, however small. A glazed room
carried before it is faced is listed in the place's `glaze_owed.jsonl` with its open area, held there and never
worse, and its row goes the day it is faced; a room a player can see is never left owed once its facing is begun.

## Point sounds

The place record (`look`, `economy`) and its people's stations say where the place is heard. Lay Skyrim's own sound markers there
(vanilla `SOUN` records, placed refs, no art), the kinds Skyrim's towns use most (`newworld/sources/life/skyrim_towns.json`,
`sound_bases`): boats lapping at a landing or jetty (`AMBWaterBoatLapExteriorSmallLP`), water through a weir or over
rapids (`AMBWaterfallRapidsSmall`), the inn's bed at its door and inside (`AMBTavernExteriorLP`,
`AMBTavernInteriorA2DLP`), embers at a fire (`FXFireEmbers02LP`). Skyrim's cities place 13 to 72, its towns 3 to 54;
a camp needs two or three. A forge or a market is heard from its people at work, never from a marker. The region's
bed and the music are the world's and the sound design's (`docs/design/soundscape.md`, `docs/design/music.md`): a
place's music cells set the place's music themselves, so a town plays its own music inside its streets; the walk
listens for it (`place-walk`).

## Collision boxes and triggers

The baseline carries the source's collision boxes; `draft primitives` keeps one that touches a kept piece (a
balcony wall, a doorway plug) and drops one that met only the source's ground or a pruned piece (look with
`--helpers`). A wall for a ledge people would fall from is added with its own reason. A trigger whose script reaches no kept piece is dropped; a trap's trigger
stays with its trap. The build's `primitives` check enforces both.
