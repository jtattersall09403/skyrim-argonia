# Ecology: creatures, hostile people and harvestables between places

The recipe for what lives in the new world between its places, and how the rebuild puts it there. The phase is
[nw-03b](../phases/nw-03b-ecology-creatures.md); danger bands, every number of theirs and the player each is for are [danger](danger.md) ("The bands"), and the figures below are repeated from it.

## Sources

- `newworld/sources/ecology/regions/<region>.json`: each region's creature rows (kind, size class insect, small,
  game, predator or giant; hostility; habitat; group range; signature; the lore it is cited from) and its lore
  harvestables. A kind is a signature in at most two regions.
- `newworld/sources/ecology/bindings.json`: each kind bound to real NPC_ records of the plugins we hold, weakest
  first (`levels` gives their census levels, a relative order only), or dropped with its reason; each lore-backed
  hostile group of `npc_encounters.json` bound the same way. Never an invented record. Measured: 85 of 97 kinds
  bound to 209 records, 11 bound to critter spawners and swarms (below), the cave bat waiting on its spawner
  (Skyrim's bat activator); no binding is a nearest fit (the roster test below); 38 of 39 people groups bound: the
  Naga, the tribal
  Argonians and the undead to King of the Murkmire and Curse of Cipactli records, every bandit, raider, deserter,
  smuggler, pirate, salvager and slaver group to whole bandit-faction records of the Argonian, Dunmer, Imperial,
  Khajiit, Redguard, Orc, Breton and Bosmer of Skyrim, Dawnguard and Dragonborn (`tools/newworld/ecology/people.py`;
  Skyrim's templated bandit lists are never used, they resolve to Nords). The one left out is the Velothi undead of
  Chixathe Mesa: the held plugins' Dunmer dead are unique ghosts, none a generic actor.
- `newworld/sources/ecology/skyrim_measures.json`: Skyrim's own numbers (decision 0034): creatures per 100 cells
  shore 77, forest 60, mountain 14, open 12, water 8; 38% hostile; mean group 1.56.
  Its `critters` section: per critter spawner base Skyrim places (insects, pond fish, dragonflies, birds) the refs
  per 100 cells of each class, where they stand against water and harvestable plants, and the hours its spawn
  script runs; and how many times denser King of the Murkmire places spawners than Skyrim (`black_marsh.factor`).
- `tools/newworld/ecology/census.py` lists every creature, race, LVLN and harvestable per plugin
  (out/newworld/ecology/census.json); bindings are checked against it.

## The walking dead

Who the dead were decides the body; a draugr is never one of them (0006, point 7). They walk only where the lore gives
a cause: a grave-stake worked loose, a Barsaebic Fenlord's raising, the old kings' priests, the Knahaten Flu's dead and
the drowned. Argonians believe that raising and binding the dead is their own enslavement over again, so no
Argonian settlement has them. Between places a traveller meets animals, not the dead (owner, 2026-12-19).

| The dead | Creature, by its base in the load order | Arms |
|---|---|---|
| a drowned or badly buried Argonian | Bog Blight, `ANW_HTBMCoC_CIPHTBMBogBlight` (0201E2) and `...BogBlightF` (02021F): a withered body with a tail | its own |
| Argonians of the old temples and the Eye's kings, their priests' attendants | Xanmeer Skeleton, `ANW_HTBMCoC_CIPHTBMSkeletonXan1` (02041A), `Xan2` (020CC7), `Xan3` (020428), `Xan7` (020CBF); plain Argonian bones, `ANW_KotM_EncArgonianSkeletonMelee1H` (02055B), `Melee2H` (020576) | their own |
| Naga, and the Fenlords' slaves | Naga Skeleton, `ANW_HTBMCoC_CIPHTBMSkeletonNaga1` to `Naga4` | their own |
| Kothringi | Skyrim's bare skeleton, `EncSkeleton01Melee1H` (02D1DE:Skyrim.esm), with `outfit: none` | Kothringi Scimitar 0203BD, Shortspear 0203B7, War Axe 0203BF, Skull Club 0203B5 (ArgoniaNewWorld.esm) |
| sailors | the same skeleton, `outfit: none` | Cutlass 021314, Saxhleel Fishing Knife 02056A |
| Dunmer of a Velothi house | the same skeleton, `outfit: none` | Bonemold or Chitin arms (020EEB, 020F76) |
| Ayleids and Imperials | the same skeleton, `outfit: none` | Barsaebic Ceremonial Blade 021CC6; Legion Xiphos 021024, Doru 021026 |
| a wraith of a Dunmer house | Skyrim's Dunmer ghost, `TGCrownGhostBase` (084D15:Skyrim.esm), a fixed level and the ghost ability of its own | its own elven arms, or the record's |
| any other ghost that fights | `dunWaywardPassGhost` (0F6768:Skyrim.esm) with an `outfit` of the ghost's own people | the record's |

`outfit: none` takes away the template's whole inventory, which for Skyrim's skeletons is Ancient Nord arms and the
draugrs' loot list; the form check refuses one without it, and any draugr. Curse of Cipactli's Kothringi Skeleton
(`CIPHTBMSkeletonKoth`: the same bones in a rag kilt and wrappings) is the better body for the Kothringi dead, and takes
their place in the quests once the world file carries it.

## The roster test

`tools/newworld/ecology/roster_check.py` holds every region's roster to the owner's "full range, as wide as
possible, rich and alive", and exits 1 on any failure. Per region:

- a. Kinds per size class at least: land tiny (insects and critters) 2, small 3, game 2, predator 3, giant 1; sea
  tiny 1, small 3, game 1, predator 2, giant 1. A region with under a tenth of its cells in D3 or above holds no
  giant: giants are drawn only from D3 (Kotherra's mangroves, Topal Bay, Aphon and Skeith).
- b. On land, a benign and a hostile kind among the tiny, the small and the game (defensive counts as hostile: it
  fights back); predators and monsters are hostile by the lore.
- c. At least 4 kinds no bordering region has, 3 for a sea, which shares the open water's fauna with every sea and
  coast round it (borders: 3 or more shared cell edges in `cell_region.json`), and no two neighbouring regions
  sharing more than half their kinds (Jaccard, the stage's own bound); two regions that do not border are not
  compared.
- d. Each water kind of the region (fresh, brackish, salt; 20,000 m2 or more in `water_classified.json`) has a
  swimmer of that water.
- e. Every kind bound to a true model: records or a critter base; never dropped, never a `why` that says nearest or
  stand-in. A lore name may bind to the same animal under another name (kaj-thux to the giant snakes, haj mota to
  the armoured turtles, death hoppers to large frogs).
- f. Province-wide, distinct actor kinds placed at least the 38 creature races Skyrim.esm places in Tamriel (every
  ACHR resolved through its lists).

A kind no mod models is re-authored: another creature that fills its niche in that region, from the lore or stated
as extrapolation, first from the census's unused creatures, then searched and sourced
([creature-mod-search](../research/mods/creature-mod-search.md)). Measured: 97 kinds over 24 regions, 85 actor kinds
against Skyrim's 38; largest overlap of two regions 0.5. The cave bat is Skyrim's own bat colony activator
(`FXbatGroupACT`) bound as a critter (`bindings.json` `critter_kinds`, function `bats`): it carries no spawn hours, so
the bat is always out, and it stands on the kind's rock ground at Skyrim's rate for it (two refs in Tamriel, in
forest and mountain cells).

### Kinds no model exists for

Each lore kind with no Skyrim Special Edition actor model is either bound to the nearest honest fit, said so and why,
or left out. Searches that found no actor model are listed in the search record's Result section.

| Lore kind | Fit | Why |
|---|---|---|
| sea lion | sea otter (Otters) | a swimming fur-coated shore hunter of the same size class; no sea lion or seal model |
| manta ray | goliath grouper | the lore's big, slow, harmless filter swimmer of the shallows; no ray model |
| barracuda | anglerfish | a fish predator that ambushes from the water; no barracuda model |
| sea snake | anglerfish | the same niche, a fish-shaped predator of the sea; no sea snake or eel model |
| moray | megalania (Megalania) | a lurking ambusher at the water's edge; no eel model |
| osheeja gar | sabretooth salmon | the lore's long-toothed river fish; no gar or pike model |
| hoarvor | swamp leech | a bloodsucker of the standing water; the leech is Giant Leeches' |
| feather-serpent | kaj-thux (giant snakes) | the same snake under another name in the lore |
| death hopper | large frogs | the lore's death hoppers are large frogs: the frog mod models them true |
| mosquito | giant mosquito | the big biting insect; a critter swarm stands for the small ones |
| ibis, heron | shorebird, kingfisher | the nearest wading and fishing birds the load order carries |
| parrot | hummingbird | the nearest small bright bird; no parrot model |

Flying fish and mudskipper are critters (shallow-water fish school, and the nearest the water spawner gives).
A kind with no honest fit in its region is left out of that region's roster: the roster test then holds the region to
its size-class floors with the kinds that remain.

## The stage

`ecology` (tools/newworld/ecology/place.py) runs after `navmesh` and `map`, and only `esm` reads it. It writes
`out/newworld/plugin/ecology/`, beside `refs/` and never in it: everything under `refs/` feeds the navmesh and its
key, and an actor is no obstacle; nothing of it reaches the LOD.

A cell (never a margin cell, nor a cell whose ground a built place carries itself) is filled so. A held cell of a
built place (the country round it) and a teleport landing's cell take benign creatures and critters only, never a
hostile creature or roaming people, each at least 20 m from every exterior thing, person and patrol marker the place
built and from the landing; Skyrim keeps its animals out of its towns, not off the country round them. A built
place's country is filled to Skyrim's benign count for its cells, not a fresh draw a cell: each held cell takes what
the place is owed so far, rounded, less what its earlier cells hold, so a cell with no ground left for a benign kind
hands its share to the next (`country_target`):

1. Its class as Skyrim classed its cells: water (most samples water), shore (some water), mountain (rock habitats
   most), forest (canopy), open. Skyrim's density is measured where the player walks: the Tamriel cells that carry a
   navmesh (`skyrim_measures.json` `wild`; 5,585 cells). Per 100 such cells Skyrim holds benign creatures forest 41.5,
  mountain 32.2, open 19.8, shore 51.6, water 7.9, and hostile ones forest 21.7, mountain 16.4, open 14.5, shore
  32.5,
   water 12.3. A cell takes a Poisson draw of Skyrim's benign creatures for its class in every band (the high
   baseline of prey and small life), and of Skyrim's hostile ones times its band's factor: D0 none, D1 0.5, D2 1,
   D3 1.5, D4 2, D5 2.5.
2. Groups are drawn until each number is met. A group's kind is drawn from the region's rows of that temper whose
  ground the cell holds, signature rows twice as likely, weighted by the band's size weights: low bands mostly
  insects and small
   animals, giants only from D3, predators and giants most of D5. Group size from the row's range, larger in high
   bands. A cell holds at most 4 (D0) to 18 (D5) actors.
3. Ground by habitat: walkers on dry ground under 35 degrees, off road surfaces and place pads; marsh kinds on marsh
   habitats and shallow fresh water; bush kinds within 4 m of a placed understorey, fern or reed; canopy kinds under
   canopy; rock kinds on rock habitats; shore kinds on beach and mangrove or within 15 m of water; swimmers in fresh,
   brackish or salt water of their kind at least 1.5 m deep, at mid-depth; insects of the water over its surface.
   Hostiles keep 30 m off roads, and the cell's band is already lower near roads and towns.
   Torchbugs (place.py `torchbugs`): over and beside inland still water (pond, lake, green marsh, blackwater swamp)
   a cell holds 500 night torchbug spawners per km2 of it, less the torchbug spawners its draw already holds, each
   over the water or on dry ground within 20 m, four times as likely within 6 m of a tree; and every living Hist of
  the wilds without one within 12 m gets a spot 4 to 12 m from its trunk. Every spot is a group of two spawners
  within 3 m, grown
   to a swarm (`swarm.py`, the patch row `swarm`): four spawners in all (twelve bugs), a wild Hist's five (fifteen),
   the added ones 3 to 14 m from the first, within the night spawner's 14 m leash, never bunched. Skyrim.esm, measured
  2026-12-07: a torchbug spawner keeps three bugs, a median 3 within 14 m of one, its top ten spots 8.9 within 14 m
  and
   12.1 within 21 m, at most 12 and 15; before the swarms 92.7% of ours held under 12 within 14 m (median 6), after
   them a median 12 within 14 m and 15 within 21 m. The owner wants large-ish groups (2026-12-07). Spots per km2 are
  unchanged; a cell holds at most 12 spawners of still-water spots, a wild Hist's swarm its own (a Murkwood cell
  holds
   up to five Hists); a spot with no ground left in its leash, or only cells at that cap, keeps what it has and the
   check counts it. A swarm's added spawners count as their spot's one life and one spawner in the country's measures.
   Never a lone bug. Skyrim's spawner
   `critterSpawnInsects_ManyNocturnalOnly` (20 to 23 h, three at most, 14 m leash). Rivers, streams and the sea take
   none beyond the draw. Skyrim.esm, measured 2026-12-05 (with Update and Tropical Skyrim, which add none): 507
   spawners start torchbugs (401 `critterSpawnInsects_Many`, 58 `_Few`, 24 `DragonfliesFireflies24x7`, 15
   `Firefly24x7`, 9 night-only); 436 per km2 of inland still water within 60 m of it (marsh, pools, hot springs),
   245 at rivers, none at sea; a median 1 m from a tree and 115 m from a door. A place's Hists and sap pools take
   theirs by hand (place-grounds, Small life). A torchbug, moth, bee or flesh fly flies to a reference of Skyrim's
   moth plant list (`AAAMothPlantTypes` 0006F3F7: Skyrim's flowers and shrubs and its critter landing marker
   00022201) within 1000 units of its spawner and deletes itself ten seconds after finding none (`FireFly.psc`,
   `critterMoth.psc`). Our plants are not on the list, so every insect spawner has four of Skyrim's landing markers
   150 to 600 units round it, 40 units above it: the world's by the ecology patch row `landing`, a place's by the
   places' writer (`build.py` `landing_markers`). Skyrim's Tamriel has 2,427 of those markers, and 503 of its 507
   insect spawners have a listed plant or marker in reach; `tools.newworld.ecology.landing_check` reads ours from
   the written files.
4. The record by band from the kind's list, weakest in D0 and strongest in D5. Its band copy (one NPC_ per record
   and band, `ANW_Eco_<source>_<band>`) has a fixed level, the band's foe level times the size class's share
   (insect 0.4, small 0.6, game 0.8, predator 1, giant 1.25), never the player's (decision 0035; no PC level
   multiplier, no stats template, no levelled list), health times the band's (0.6 to 2.8), and the mod's own AI.
   Variety comes by chance in direct placement, as Skyrim's fixed placements do.
5. Hostile people: in D2 and over, a land cell holds a roaming group of its region's bound lore groups with chance
   1% (D2) to 4% (D5), 2 to 6 strong by band, on open dry ground, at the band's foe level.
   Each member's look is a flat draw from its people's looks (at least 4 existing NPC_ records of the lore's race
   and both sexes, their own faces; no FaceGen work), and its kit a flat draw from its band's gear tier (low D2,
   mid D3, high D4 and D5; at least 2 sets each): a flat outfit of a plugin we hold, or our own outfit of listed
   armour (the world writer wears it) and weapons and ammunition (it gives them, replacing the record's own items:
   outfits cannot hold weapons), never a levelled list. A look is never Nord: no unique person, no Nord voice type,
   no record whose face comes from a template list. Kit is what that people would own, its value rising with the band:
   Naga from Naga hide to Naga elite (mean value 18, 392, 940); tribal Argonians from Saxhleel leather to An-Xileel
   reel armour (162, 538, 949); Veeskhleel and Hist zealots their robes, mage kit and masks; undead their own bones.
   Outlaws, raiders and prospectors hide, leather and iron, then steel and banded, then steel plate and scale with
   two-handed steel; deserters worn Imperial issue, the officers' plate last; pirates and wreckers leather, scale and
   a captain's elven blade; smugglers light, quick kit and elven at the top; Orc raiders iron then orcish; Dunmer
   slavers leather and bonemold, then chitin, then heavy chitin and improved bonemold. Nothing Nordic. The check
   holds each group to 4 looks and 2 sets a tier, its mean value rising tier on tier, no Nord voice among its looks
   and no Nordic piece in its kit.

6. Critters, the tiny life: Skyrim places insects, fish and birds as refs of critter spawner activators (ACTI with
   the `critterspawn` script: up to a few critters inside a leash, within the hours of its script), not as actors.
  A lore kind that is such a creature binds to one base (`bindings.json`, `critter_kinds`: `critter`, its
  `function`, its `time`; the kind stays dropped as an actor in `kinds`):
   night kinds (torchbugs, moths, fire beetles) to a night-only insect spawner (20 to 23 h), day kinds to the bee,
   dragonfly or shallow-fish spawner (hours as the base runs), kinds of no hours to the swarm record that exists
   (Black Marsh's Flesh Flies, for gnat clouds, midges and flies; a fixed critter, so its kind's time is dropped).
   A kind's `time` is honoured only by choosing the base whose hours fit; a row never takes a spawner of the other
   time. Only bases of Skyrim.esm and Black Marsh.esm, linked as masters with their own script and hours, never
   copied. A cell draws per function (`critter_functions`: insects, dragonflies, pond fish) a Poisson count at
   Skyrim's spawners per cell of its class for that function's bases, times the King of the Murkmire factor, each
   of one of the region's kinds of that function whose ground the cell holds (signature rows twice as likely) on that
   ground: insects over their habitat or the water's surface, fish on water of their kind at the surface. No band
   thins them; at most 8 a cell. Every region whose lore lists such a kind has its spawners.
   They are written to `ecology/critters/cy<+NNN>.jsonl` (one REFR a line) and the world writer places each as a
  REFR of its base, id in the ecology range. A spawner of a master is placed as the world's own copy of it
  (`ANW_CritterRain_<editor id>`), the
  same in all but `bSpawnInPrecipitation` set: Skyrim's critterspawn starts nothing while the weather is rainy or
  snowy
   without it (its IsActiveTime), and Black Marsh rains 17 to 56% of the time by region (median 36%; where the places
   stand 43 to 56%) against Skyrim's usual 10% and its wettest, Falkreath, 55%. Skyrim's own spawners keep their
   weather. The read-back fails a spawner of ours without it, and every script property that does not bind
   (`tools/newworld/world/vmad.py`).

Every draw is seeded by the cell, so a rerun writes the same bytes. Each actor's id is in the `ecology` range of
tools/newworld/idspace.py (0xF00000..0xFDFFFF), its identity's digest (cell, kind, ordinal), probed on a collision.
The world writer (NewWorld.cs `Ecology`) copies each band actor's record whole into the world file (ForeignCopy:
race, skin, armour addons, spells, factions and sounds follow; a link into the source plugin's world or story,
placed references, cells, quests or dialogue, is nulled) and writes each actor as an ACHR.

7. The walk's promises (`walk_spots.json`): every kind the owner's walk names at a travel-menu spot stands within 200 m
   of the spot's landing. Where the draw left one short, two groups (or two spawners) of it go in the nearest cells
   within reach that hold its ground, by those cells' own region, band and cap. A spot never lands in a margin cell or
   past the map, where nothing lives.

Flying birds are critters, as Skyrim's are: Skyrim's `FXbirdOPreyNoNestACT` (its script flies a path above the ground
and scatters near the player), function `birds`, at Skyrim's rates. Tropical Skyrim's bird actors walk on a chicken's
skeleton and flutter through the land, so only its walking marsh birds are actors.

## Toughness by band

A creature's hardest blow is its race's unarmed damage (plus any fortify-unarmed ability its record carries) times the
largest damage multiplier of its race's attacks (`toughness.py measure` -> `blows.json`, numbers only). Measured from
Skyrim.esm: wolf, skeever and mudcrab 7.5, so a level 1 character's 100 health loses 7.5 a blow to what it meets first;
fox and deer 10, goat 15, horker 22.5, bears 45 and 52.5, sabre cat and troll 52.5, giant 90, mammoth and frost troll
97.5. A size class's blow is the median of its Skyrim races: insect and small 7.5, game 18.75, predator 52.5, giant
97.5. The mods' records hit far harder (the hackwing 60, the otter 33, the dreugh 67.5, the megalodon 300), so their own
numbers never stand: each band copy carries our ability on the unarmed damage (`ANW_Eco_UnarmedDamage<n>`, or
`...M<n>` for a negative magnitude, on the effect of Skyrim's `AbFortifyUnarmedDamage`), sized so its hardest blow is
its band's: in D0 and D1 Skyrim's first animals' 7.5 whatever the kind, above them its size class's blow times the
band's factor (D2 1, D3 1.4, D4 2, D5 2.8: a D5 predator lands 147, a giant 273). Health rises with the band by
BAND_HEALTH. People hit with the weapons of their kit tier; a copy given a kit no longer takes its inventory from a
template, so the kit is what it carries and drops. Nothing reads the player's level.
The check (`toughness.py check`, in the stage's check) recomputes each actor's blow from its record's measured
numbers: every record measured, its ability its band's, its blow within one attack multiplier of its band's, no D1
creature over 15, blows rising band on band, no player-level multiplier, template or list. It judges the blows against the
player each band is for, with their armour ([danger](danger.md), "The player each band is for"), never against 100 health: a
predator or giant of D2 and over kills that player in two to six blows (four or five for a predator, three for a giant, counted on the stamina-first build). The one figure for
a level 1 character is that a D5 predator kills them in one.

## Animations

`tools/newworld/ecology/anim_audit.py` (in the stage's check) follows every placed record to its race and resolves on
the New World card what the game needs to move it: the skeleton, the behaviour project and its clips, a skinned body
mesh whose bones the skeleton names, the rig's bones against the skeleton's, the source plugin and masters laid, and
the world file's race copy unchanged. A placed kind that fails fails the stage. Bound away for it: King of the
Murkmire's giant snakes (a snake skeleton under the ice wraith's behaviour, so they glided rigid) for Curse of
Cipactli's serpent; Black Marsh's swamp wyvern and centipede (body meshes no laid mod holds); Curse of Cipactli's shine
(an unskinned body) for Skyrim's wisp.

## Behaviour as its author made it

Every creature behaves as its author made it, as a carried building keeps what its maker gave it (owner, 2026-12-10:
"Should behavior be what the mod creator authored for it? ... check what the mod author's behavior was and then make
that choice intentionally, not unintentionally"). Its copy keeps the record's aggression, confidence, assistance, aggro
ring, factions, packages and combat style as the record stands in the load order; the world writer adds and changes
none of them. So an otter flees at its author's 14 m, a mudcrab bites inside Skyrim's 7 m, a fellrunner inside HTBM's
3.5 m.

- **A kind's temper is its records'.** A kind the plan calls calm is bound only to records its authors made
  Unaggressive; an aggressive record of the same animal is left out of the binding and its placed copies swapped for a
  calm record of the same animal (`swap` rows: KotM's ALPAGwar guars to its ALPAGwarWild01, the Fish mudcrabs to
  Skyrim's). A kind whose every record attacks is hostile, in the plan's rows and by a `relabel` row over the fixed
  base (the goliath grouper), placed by the rules for hostiles ("if author made it attack then we could just have it
  attack too", owner, 2026-12-10).
- **An override is a row a reader can see.** Where the plan needs other behaviour than the author's, the kind's
  bindings row says so (`behaviour.override`: aggression, confidence, ring, with its `why`); the patch stage puts it
  on the actor as `ai` and the writer applies only that. No kind carries one today.
- **The check.** The writer keeps each author's values beside the actors (`eco_authored.tsv`); the world's read-back
  fails a copy that differs from them without an override (`tools/newworld/verify.py` `behaves_as_authored`).

## The walked country

The country a player walks between places holds at least what Skyrim's does, measured by `python3 -m
tools.newworld.ecology.country skyrim|ours` (`newworld/sources/ecology/skyrim_country.json`). Skyrim's road cells are
those painted with a path texture, and its country is every other cell with a navmesh. Ours are the road cells within
6 km of a built place and 300 country cells drawn within 2 km of one.

| Per cell (Skyrim) | Road | Country |
|---|---|---|
| Calm animals, mean | 0.38 | 0.22 |
| Critter spawners, mean | 0.26 | 0.36 |
| Calm animals within 80 m, quartiles | 1 / 2 / 3 | 0 / 1 / 2 |
| Calm animals and critter spawners within 80 m, quartiles | 1 / 3 / 5 | 0 / 2 / 5 |

Four rules hold the country to that:

- **Marsh is shore.** A cell over `MARSH_SHORE` (30%) marsh ground is classed shore, as Skyrim classes a cell with
  water. Waterlogged land takes Skyrim's shore rates, never its tundra's.
- **Marsh critters everywhere.** Every region holds the province's marsh critters on its own ground, beside its lore
  rows (`marsh_critters.json`: reed-borer, torchbug, cicada-chorus, mudskipper and kingfisher). Each of these kinds
  comes from the lore rows of some region, and a region's own row of a kind wins.
- **Denser where the player walks.** The walked country, within `WALKED_KM` (2 km) of a built place's held ground,
  takes its class's calm rate times Skyrim's road-to-country ratio (`walked_factor`, 1.73).
- **No swarm.** Critter spawners stand at `CRITTER_FACTOR` (2.1) times Skyrim's rate for their class. A road cell
  takes that times Skyrim's road-to-country critter ratio (`road_critter_factor`, 0.72). The walked country's
  floor and ceiling are judged on the province alone: the small world's few road cells are no sample of it.
- **Prey kept from predators.** A hostile kind keeps `PREY_GAP_M` (30 m) from the calm animals of its own cell and of
  the cells beside it, so no prey is dead before the player arrives. Skyrim keeps 8.7% of its calm creatures within
  30 m of a hostile one.

The ecology check fails in four cases:

- when the share of calm animals within 30 m of a hostile one is over 8.7% (`prey_faults`);
- when the road or country cells hold fewer critter spawners a cell than Skyrim's;
- when their median of calm animals within 80 m is under Skyrim's;
- when their median of calm life (animals and spawners) within 80 m is under Skyrim's;
- when their critter spawners a cell are over three times Skyrim's, or their upper quartile of calm life within 80 m
  is over twice Skyrim's: a swarm (`country_faults`).

The in-game proof is `python3 -m tools.newworld.ecology.country proof`, run with the bench loaded. It reads six road
spots and six country spots (`proof_spots.json`, written by `country spots` from the build). Each spot fails under one
calm animal or spawner, or under Skyrim's lower quartile if that is more. The six spots of a kind fail together under
Skyrim's median.

## The countryside's density

Black Marsh is lusher than Skyrim, so its countryside holds more calm animals than Skyrim's, cell by cell, by the
cell's own climate and ecology (owner, 2026-12-10). The ecology patch's `thicken` row (`tools/newworld/ecology/thicken.py`)
fills each cell short of its target over the fixed base:

- **A cell's class is its land's habitat** as the landcover was painted, the majority of its samples, never whether
  it holds water: a reed marsh is marsh.
- **Its target** is Skyrim's calm animals per cell of the nearest like class (`skyrim_measures.json` `wild`: forest
  0.41, shore 0.52, open 0.20, mountain 0.32, water 0.08) times the habitat's ratio:

| Habitat | Like Skyrim class | Ratio | Why |
|---|---|---|---|
| rainforest floor, Hist grove | forest | 2.0 | dense tropical jungle: the most niches, the most cover and food |
| mangrove fringe | shore | 2.0 | a mangrove is the richest edge between land and water |
| cypress swamp, drowned forest, riverine forest | forest | 1.75 | swamp and riverbank forest: water, cover and food together |
| reed marsh, swamp hummock | shore | 1.75 | open wetland: birds, frogs, turtles and rats in numbers |
| beach shore, lake bed | shore | 1.5 | lake and sea shore: rich at the waterline, bare above it |
| coastal grassland, dry hammock | open | 1.25 | open grass and wash: warmer and wetter than Skyrim's, little cover |
| upland scrub, rocky outcrop, cliff face | mountain | 1.0 | upland and bare rock: as sparse as Skyrim's |
| open still water, seabed | water | 1.25 | open water, by its own swimming kinds |

- **What fills it:** groups of the region's own calm kinds whose ground the cell holds (the plan's rows, never a kind
  the plan does not give the place), group sizes from the row's range, every creature already there kept, at most the
  band's cap a cell. A region's shortfall runs on from cell to cell, so a cell with no ground for a kind hands its
  share to the next. Because the shortfall runs on, one animal more or fewer moves cells far off, so a sharing row reads
  nothing added since the creatures were laid: a new `remove` row stands below every sharing row, just before the first
  `foes` row (the lane refuses it elsewhere), and a place given a row in `terrain_held.json` since holds its ground alone
  (`country_laid` there lists the places the creatures were laid round; it changes only when the owner has them laid again).
- **Where never:** on a road's centre line, within 20 m of what a built place set or carried, in a cell whose ground a
  place carries itself, within 30 m of a hostile animal (across a cell's edge too), past its band's cap of every
  actor in the cell, or in the country round built places: the walked country (2 km) and the cells within two of the
  road cells the country rule judges (6 km of an arrival), whose calm life within 80 m already stands at that rule's
  ceiling of twice Skyrim's (The walked country, above); those keep the approach's numbers. Each spot is tried by the
  ecology check's own test of a placed row (`place.row_faults`) and given the band actor of its cell.
- **The check** (`thicken.shortfall`, run by the patch stage's check) fails a region or a habitat whose calm animals fall
  under nine tenths of its target, outside that country; a target under ten animals is allowed one animal more, as on
  so few one animal is noise; and a region with no creature of a calm kind its plan gives.

## Seen, not only there

A small calm animal stands where a walker's eye reaches it (owner, 2026-12-10: "couldn't find the benign animals").
On 2026-12-10, 1,607 of the 1,716 small calm animals (marsh turtles, hist frogs, swamp rats, marsh birds, otters)
stood in grass taller than themselves, so a walker passed them unseen.

- **Every calm walking kind's height** is its smallest record's standing height, in its bindings row (`stands`):
  measured from the mesh times the scale where read so (the young marsh turtle 58 units, its author's scale 0.20 on a
  291-unit mesh, kept; the swamp rat 29; the green hist frog 12; the kingfisher 14; the otter 32), else the record's
  bounds top times its scale (the young spike-ox 78, the frog-toad 20). A kind taller than the grass where it stands
  needs no move.
- **The grass at a sample** is the median blade the engine grows on its painted ground (not its tall blades: by them
  1,632 of 5,344 calm walkers stand hidden, and moving them empties the grass country round the places onto bald
  patches; an animal part-hidden in tall-grass country is as Skyrim's deer are): each painted material's
  grasses, weighted by opacity and density, each blade between its mesh's top and that times one plus its height
  range (`newworld/sources/ecology/grass_heights.json`, measured from the meshes; `tools/newworld/ecology/grass.py`).
  Marsh ground grows a median of 70 to 150 units.
- **Open ground first.** A small kind's group is laid on the samples of its own habitat whose grass is lower than it
  (the water's edge, mudflat, bare bank, a road's verge), and a cell with none takes none of it (`seen.prefer`, used
  by `thicken`);
  the patch row `unhide` moves each small animal of the fixed base that stands hidden to such ground within 500 m of
  where it stood, the nearest first, in its own region, its identity and form id kept, given the band actor of the
  cell it lands in,
  under that cell's cap and clear of hostiles; on the roads the country rule judges it moves only among them, so
  their life stays as many; one in a built place's country stays; and a kind the walk promises at a travel spot
  stays within the promise's reach; one with none near stays.
- **The check** (`seen.faults`, run by the patch stage's check) fails a region's calm kind, and each built place's
  country's (where a walker arrives), of which more than half stands in grass taller than itself. In a place's
  country `unhide` moves a hidden animal only within that country, so the place's country count stands. A place's
  country is judged for a kind it holds at least five of, where a twentieth of its ground is open to the kind's
  height: a country of tall grass all through (the proving ground's, 0.5% open) has nowhere to show a frog.

With `unhide` and `thicken` over the fixed base (trial, 2026-12-10), 66 of 2,277 small calm animals stand in grass
taller than themselves, against 1,607 of 1,716 before.

## Round a built place

A place's own wild life is its insects and birds; there are no wild animals inside a town (owner, 2026-12-10: "there
aren't supposed to be wild animals inside towns and cities? (Can be some domesticated of course if appropriate)";
"Calm animals - I never said I need to see them at each place! Insects and birds yes fine"). A place's domestic
animals are its own files' people and pieces, not the ecology's. The countryside's calm animals come from the
regional rows and the `thicken` row (The countryside's density), never from a place.

The ecology patch's `approach` row (`tools/newworld/ecology/approach.py`) lays a built place's insects and birds over
the fixed base: at its arrival, at each threshold of its ways in (`approaches.json`) and along the roads that bring a
traveller, at the numbers Skyrim keeps round its villages (`python3 -m tools.newworld.ecology.country villages`,
`newworld/sources/ecology/skyrim_villages.json`; twelve villages and towns, each the exterior doors of its named
cells, its edge the 90th percentile of the doors' distance from their mean):

| Beyond a village's edge (Skyrim.esm) | Median | Fewest | Most |
|---|---|---|---|
| Critter spawners within 100 m | 6.5 | 2 | 16 |
| Critter spawners within 200 m | 26.5 | 7 | 49 |
| Nearest critter spawner, m | 20.5 | 5 | 53 |
| Nearest hostile creature, m | 69 | 27 | 141 |
| Critter spawners a road cell within 600 m | 0.30 | 0.04 | 0.57 |

For each built place the rule takes every hostile creature or roaming person from within 69 m of a way in, and fills
each ring round the ways in (100 m, then 200 m) and the road cells its routes cross within 600 m with critter
spawners of its region's insect and bird critters, at the surrounding country's own density times Skyrim's village
ratio, never under Skyrim's medians, and gives every way in one of its region's bird critters (Skyrim's
`FXbirdOPreyNoNestACT`) within twice Skyrim's nearest-critter distance. It lays no actor: Skyrim's birds and insects
round its villages are critters, which no one fights, where an actor bird beside a camp of fighters is fought
(Karsh-Naal's guards on its starlings, 2026-12-10). Each thing is laid as the stage lays it: the cell's region rows and band, its record's band
actor at a fixed level, a group round its first, on its habitat's ground; never on water, a road surface or a slope
for a walker; 20 m (`CLEAR_M`) from everything the place built and from its walks; 8 m from a road; 30 m from a
hostile; within the cell's caps. A place's own carried ground is read at the world's height plus its `land.jsonl`
lift. The ecology check fails any `approach/<place>/...` actor, any other wild
creature on a place's carried ground, and anything nearer what is built than 20 m; the patch check fails a built place
with a hostile within 69 m of its arrival.

The place's own files never place wildlife round its ways in (place-streets); its critters are its dressing (a Hist's
torchbugs, a pool's), counted here.

## Encounters on the ways

The country round a built place takes no hostile, so a way between built places close together would run its whole
length with nothing to fight (owner #128 item 32: the first four quests' ways ran 87 to 100% through held cells and
carried ground, 0 to 4 hostiles within 100 m a leg). The patch row `{"op": "foes"}` (tools/newworld/ecology/foes.py)
gives each walked leg of the main quest's routes through D1 and D2 (never a swim) its encounters, as Skyrim sets them
along its roads.

Skyrim.esm, measured (`python3 -m tools.newworld.ecology.foes measure`, skyrim_roads.json): placed aggressive actors
(guards, soldiers, corpses and tame beasts left out) within 100 m of the line between two towns, 250 m clear of each,
over eleven roads, a median 8.6 a km (0 to 26.5: Riverwood to Whiterun 0, Ivarstead to Riften 16.1); its people stand
a median 51 m off the line (lower quartile 36 m), its creatures 51 m (19 m).

1. A leg wants Skyrim's 8.6 a km in groups of two, at least two encounters, no more than fit 60 m apart on its stretch
   in D1 and D2 beyond 69 m (Skyrim's median nearest hostile to a village edge) of anything a place built, its ways in
   and its landings; none where that stretch is under 60 m.
2. An encounter is met only when its reach covers the way: its record's attack radius (AIDT, aggro radius behaviour
   on), or, for a record that attacks on detection, Skyrim's people distance off a road (36 m). It stands within 0.8
   of its reach and at least 3 m off the line and off a road surface. A record its author made Unaggressive never
   counts (the kotu-gava is calm by the `relabel` row).
3. Kinds are animals and minor monsters (owner #131: "I would expect these to all be animals and minor monsters, not
   raiders and skeletons, unless there's a good local reason for them"): a ford (the region's hostile water kind in
   water within reach), a nest (its other hostile kinds, any size but a giant, never the dead or a kind a `relabel`
   row calms); people or the dead only from a lore group whose `npc_encounters.json` row gives `on_ways` with its
   local reason (none does today). The least used kind on the leg goes first. Encounters are spread along the leg and stand 60 m apart; a
   base hostile 30 m off.
4. Every encounter is D1's whatever the cell's band (D1 or D2): Skyrim's first animals' blow (7.5), level 1 people in
   the band's lowest kit, no group spell (the groups' strongest, Firebolt and Ice Spike, land 25, over D1's 15). The
   placer lets a `foes/` row stand in held ground and on a place's carried ground, and one band under its cell's.
5. The patch check fails a leg under its number in reach, naming the nearest hostiles, and an encounter within 69 m of
   a place.

### Encounter spacing

Every band's traveller meets hostiles more often than Skyrim's (owner #131 item 41: "increase the frequency of hostile
creature encounters in all danger bands, including along roads and paths and in general"). The measure is
`python -m tools.newworld.ecology.spacing measure [--eco DIR]`: per band, hostile groups a km2 on the road corridors
(60 m of a major road, of a minor road, which is a path) and on open land; and, along the road between each place and
its two nearest and along straight lines between them, the metres and minutes (Skyrim.esm NPC_Default_MT: walk 1.14
m/s, run 5.29 m/s) between one group's reach and the next, wild ground only (69 m clear of a place's footprint).

Skyrim.esm, measured the same way (reach 36 m, groups at 30 m): 42 hostiles and 21 groups a km2 of Tamriel; along
its town-to-town lines a median 140 m between encounters, the longest 515 m. Breath of the Wild holds about 58 to 78
enemies a km2 (some 4,850 enemies over 62 to 84 km2; derived from players' counts, no designer figure published); its
designers' "smallest triangles serve the tempo" (CEDEC 2017) gives no distance.

A foe's body is held to its band as well as its level: none is longer than 5.0 m in D1 or 8.3 m in D2, the lengths of Skyrim's
first giant spider and of its mammoth (`tools/newworld/ecology/bodies.py`; the skill world-creatures, "How big a foe may be").

The targets, by band (D0 is inside a town and stays empty; D1 is the safest open band, with half D3's groups):

| band | road and path: median, longest | open land: groups a km2 |
|---|---|---|
| D1 | 110 m, 450 m | 40 |
| D2 | 100 m, 400 m | 60 |
| D3 | 90 m, 350 m | 85 |
| D4 | 80 m, 300 m | 140 |
| D5 | 70 m, 250 m | 150 |

The patch row `{"op": "foes", "mode": "spacing"}` lays them as the main quest's ways are laid (rules 2 to 5 above,
the same kinds: animals and minor monsters only, never the dead or a giant, at the cell's own band), from
newworld/sources/encounter_spacing.json: on every road and path of the world one encounter every `lay_gap_m`
of wild way less those already in reach; on open land, in squares of four game cells, groups until the square holds
`open_groups_per_km2` of its wild area, each at a random wild spot of the square. A spot more than a body under the
ground, within 69 m of what a place built, on a road surface or over the cell's cap is refused, and so is one that
would put any 5x5 window of game cells over Skyrim's most hostiles in one window (33, `worst_5x5_actors`: Skyrim.esm's
placed aggressive actors, its worst window at cells 40 to 44, -21 to -17), so the game never loads more hostiles round
a player than Skyrim's own worst stretch. Laying numbers sit under the targets, since a laid group merges with a
neighbour and some spots find no habitat; the measure is the judge, and it also gives each band's worst window and,
for the added groups within 60 m of a road, the share standing within 25 m of its line (in the traveller's way) against
those set back.

The foes rows come after every other row of ecology_patches.jsonl, and their laying lives apart from the rest in
tools/newworld/ecology/waylay.py: the patch stage keeps the state the rows before them leave in a prefix cache
(`out/newworld/ecology-prefix/`, keyed on every read of the stage but waylay.py, spacing.py, encounter_spacing.json
and the rows themselves), so a change to the foes rows, their numbers or their laying reruns only the foes rows
(`python -m tools.newworld.ecology.patch count` says which).

### The looks of the hostile people

A hostile people group's looks are records that attack, as their authors made them: the winning record of each look
(the load order's last override, Update.esm's among them, its template followed) has aggression above Unaggressive,
and none is a test actor of Skyrim's (editor ids Warehouse*, Test*, zzz*, dummies: `foes tests` lists them with their
measured aggression; WarehouseNPCWebActorSit attacks, aggression 2, and is still a test actor). Measured
(`python3 -m tools.newworld.ecology.looks audit`): Skyrim.esm WE17Bandit1, WE17Bandit2, WE17Bandit3, MS10Haldyn,
King of the Murkmire's LilmothBandit03, KeelSakkaBridgeBandit01-05 and TOSAnXileelEnchanter01 are aggression 0.
`looks repair` replaces each failing look in place in bindings.json (same race and sex, the group's other looks kept;
the Lilmoth and Keel Sakka bandits, all of whose looks never attack, take the Black Marsh tribal Argonians and the
Dawnguard Argonian bandit); `people.eligible` refuses them for any new group. The base's placed people drawn from the
old looks are redrawn by the patch row `{"op": "relook"}` (place, tier, gear and form id kept). The patch check fails,
naming the group, the look and its aggression, a group holding such a look and a placed hostile person drawn from one
(`foes.look_faults`).

## Checks

The stage's check (fails the stage): every walk spot's promised kinds within its distance; every actor on ground or water of its kind; none in a margin cell or on a place's
carried ground; in a held or landing cell only benign kinds, 20 m clear of what is built (3 m slack for the sample); every
region with banded land holding benign creatures; the country of every built place holding Skyrim's benign count for its
cells' classes less three Poisson deviations; no cell over its band's cap; no hostile in D0; levels as the band's; ids in range and once; no two neighbouring regions
sharing more than half their kinds; creatures per class within 0.5 to 1.6 of Skyrim's measure times band density
where 20 or more are expected. For critters: every spawner on ground or water of its kind, on the base its kind
binds, a night or day kind on a spawner of that time, 20 m clear of what a place built, ids once and in range, at most 8 a cell,
no class over 1.6 times its rate, every region expected to hold critters holding some; and each critter base placed as
Skyrim places its own (`critter_audit.py`): a spawner whose script Skyrim places as bare references, our reference
lacking no field or flag all of Skyrim's carry; a critter a spawner starts (Black Marsh's Flesh Flies, a `Firefly`) is
placed through a copy of Skyrim's critterSpawnInsects_Bees listing it alone, at every hour. The readback (`verify.py`, part `ecology`) proves each actor is in the written file
at its id, place and cell, and each band actor's level is fixed and its band's; each actor of a benign kind is built
Unaggressive with its own AI data and an aggro radius only when Cowardly (below); and each critter a REFR of its
base at its id, place and cell.

Measured on the small world (16 x 16 cells; arnesian-jungle, chixathe-mesa, valley-of-storms): 106 actors (D1 6,
D2 44, D3 56), 68 band actors, Dunmer slavers among the people; hostile blows by band, mean D1 6.6, D2 20.4, D3 28.7,
peak 11, 35, 91; forest 28 against 32 expected, shore 37 against 40,
open 10 against 13, mountain 10 against 7; largest overlap of two regions' kinds 0.08. The province, at the same
rates over its cells, holds about 25 per 100 land cells at D2, twice that at D5.

## Harvestables

Skyrim counts as harvestable every placed FLOR or TREE that yields an ingredient (17,307 refs). Per 100 cells of each
habitat class it holds: shore 460, forest 386, mountain 79, water 75, open 12.5 (`skyrim_measures.json`). The flora stage
places King of the Murkmire FLOR bases and ingredient-bearing trees with the plants of each region's habitats;
`tools/newworld/ecology/harvest.py` (the second command of the `ecology` stage) binds each region's lore plants to records
and brings every region to Skyrim's density for its classes. It writes `ecology/harvest/`, never `refs/`: the flora stage,
the LOD plan and the navmesh are not touched.

- `newworld/sources/ecology/harvestables.json`: the kinds (each a list of real FLOR, TREE or ACTI records of Skyrim and its
  DLC, King of the Murkmire and the Cipactli jungle; never a Nordic name), the lore map (each lore ingredient of the
  regions'
  tables is a kind, or a creature's drop with the reason), the class pools (Skyrim's own variety per class,
  `skyrim_bases_by_class_top`: barnacles, fish-egg nests and clams in the water; fungi, moss and roots on shore and in
  forest) and the new records. `harvest_bases.json` lists every ingredient-bearing FLOR and TREE of the plugins we
  hold and
  the two Nirnroot activators (`harvest.py catalogue` rewrites it from the game files); the check holds every kind
  to it.
- New records, where no record of ours had the plant: Marshweed, Flower Buds yielding Dried Flower Buds, Rootland Mushroom,
  and a Sugar Cane plant yielding Skyrim's Moon Sugar. Each is a FLOR or TREE copied from a mesh we hold under a
  Black Marsh
  name, yielding a new INGR (or Skyrim's) whose effects are existing ingredients' effects nearest the lore's
  (ingredients-alchemy.md); the world writer makes them (`NewWorld.cs` `Harvest`). Of the lore's 53 harvestables 18
  are
  plants, fungi, eggs or shells and are bound; the other 35 are creature or daedra drops, taken from the creature,
  not placed.
  Kelp yields no ingredient in Skyrim, so none is placed.
- Placement: a region's target is Skyrim's rate for each of its cells' classes (classed as the creatures are); what the flora
  stage placed counts toward it. Each bound lore plant gets at least 2 per 100 cells (never under 6), net of the flora
  stage's, on the ground its lore row names, spread by that ground's area in each cell. The rest of the target is
  Skyrim's
  variety for the cell's class, the region's lore plants twice as likely, in the cells short of their class's rate.
  Grounds:
  the stage's masks (marsh, shore, canopy, bush, open, rock) and: a bank (dry within 6 m of water: Nirnroot), and a
  bed
  0.5 to 10 m under fresh, salt or brackish water of its kind (clams, oysters, barnacles, pearl oysters, fish-egg
  nests; the
  bed stands at the ground height). No two within 128 units; at most 60 a cell; never a margin, held or landing cell.
- The stage's check: every ref on ground of its habitat, in its region and cell, its base a record of the catalogue or ours,
  its id in the ecology range and given once; every region at or over Skyrim's class density; every bound lore plant
  of the
  region present at its quota; every lore ingredient bound or a drop. The readback (`verify.py`, part `ecology`)
  proves each
  ref stands in the written file at its id, place, cell and base.

Per region over the province's cells (`harvest.py run`): the flora stage's refs per 100 cells, the refs this stage adds,
the total per 100 cells, Skyrim's density for the region's classes, and its bound lore plants.

| region | cells | flora per 100 | added | total per 100 | Skyrim's | lore plants |
|---|---|---|---|---|---|---|
| althii-archipelago | 481 | 98.1 | 719 | 247.6 | 228.8 | small-pearl, dried-flower-buds, marshweed |
| aphon-isle | 143 | 21.0 | 234 | 184.6 | 164.1 | small-pearl |
| arnesian-jungle | 889 | 252.3 | 276 | 283.4 | 279.8 | hanging-moss, somnalius-frond, fly-amanita |
| aunike-ridge | 456 | 236.0 | 34 | 243.4 | 109.0 | giant-lichen, thistle-branch, birds-nest, white-cap, imp-stool, lavender |
| banujha-basin | 912 | 190.5 | 989 | 298.9 | 285.6 | nirnroot, marshweed, swamp-fungal-pod |
| barsaebica | 517 | 668.9 | 22 | 673.1 | 221.2 | swamp-fungal-pod, hanging-moss |
| benthic-yobesh | 400 | 32.5 | 186 | 79.0 | 75.5 | small-pearl |
| blackwood | 213 | 306.1 | 12 | 311.7 | 310.7 | - |
| cape-percar | 567 | 148.7 | 256 | 193.8 | 188.1 | thistle-branch |
| chixathe-mesa | 556 | 106.1 | 341 | 167.4 | 160.1 | giant-lichen, birds-nest, white-cap, imp-stool |
| hatandros-bight | 377 | 139.5 | 362 | 235.5 | 224.9 | lavender, moon-sugar, thistle-branch |
| kotherra-mangroves | 195 | 154.4 | 415 | 367.2 | 339.6 | marshweed |
| lake-ulaish | 391 | 204.1 | 16 | 208.2 | 184.3 | nirnroot, marshweed |
| murkwood | 1234 | 363.9 | 100 | 372.0 | 297.0 | rootland-mushroom, swamp-fungal-pod, hanging-moss, somnalius-frond |
| nha-enasa | 505 | 328.5 | 33 | 335.0 | 202.9 | nirnroot, marshweed, dried-flower-buds |
| nushara-bayou | 765 | 466.4 | 16 | 468.5 | 268.4 | marshweed |
| okuwun-rahei | 1081 | 255.5 | 66 | 261.6 | 253.2 | dried-flower-buds, nirnroot, marshweed, thistle-branch |
| padomaic-ocean | 588 | 115.1 | 12 | 117.2 | 78.1 | small-pearl |
| sea-of-mists | 526 | 109.9 | 11 | 112.0 | 79.8 | small-pearl |
| skeith-isle | 149 | 65.8 | 130 | 153.0 | 142.2 | small-pearl, giant-lichen |
| topal-bay | 491 | 2.0 | 388 | 81.1 | 76.3 | small-pearl |
| tulmek-washes | 1279 | 96.6 | 2528 | 294.2 | 269.5 | nirnroot, slaughterfish-egg, marshweed |
| ultherus-swamp | 304 | 484.5 | 28 | 493.8 | 314.2 | dragons-tongue, swamp-fungal-pod, somnalius-frond, marshweed |
| valley-of-storms | 666 | 142.5 | 56 | 150.9 | 135.6 | nirnroot, marshweed, dried-flower-buds, swamp-fungal-pod |

Small world (arnesian-jungle, chixathe-mesa, valley-of-storms): 66 added, all three regions over Skyrim's density (243, 195
and 220 per 100 cells against 166, 97 and 219), every lore plant present, check and readback green.
