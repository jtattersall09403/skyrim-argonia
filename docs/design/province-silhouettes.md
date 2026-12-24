# How every place of the province is told apart

The owner, #131 (2026-12-23): "Every place (city, town, fort, ruin etc) must look and feel unique inside and out ...
distinguishable from other places by silhouette alone". On the minor places: "You have full freedom to change them
completely including their type, as long as you obey all my rulings and work towards achieving all my goals and update
all the records and data correctly." On what may be written: "we need to only promise things that are deliverable with
our new kit-based approach".

What makes a minor place worth finding is [minor-places](minor-places.md), and its measure is the ten in
[minor-places-models](minor-places-models.md). This page says what makes a place recognisable, what each people builds, what a settlement in the water can be, how the
difference between places is measured, and which kits the designs need. The design of each place is one row of
[place_designs.jsonl](../../newworld/sources/styles/place_designs.jsonl), and nothing about how a place is built is
written anywhere else: the database takes its building style, its "look" and its "built from" from that row. The row's
`interiors` says about how many interiors the place has and of what kinds, and what sets them apart, as a set, from other
places'. They are laid out when the place is built, and the count is then what the place needs.

## 1. The rule

**A place is recognised by its largest masses against the sky, from as far away as a player first sees it.** The mass
comes first, the roof line second, and ornament does not count. Two places may share a kit, a people and a family.
They may not share an outline.

Each design gives, in this order:

1. **Shape**: one word for the whole mass (a drum, a crescent, a stair, a hull, a cleft).
2. **Crown**: the one thing highest against the sky.
3. **Stance**: what the place stands on.
4. **Outline**: the masses drawn to scale in metres, in the short notation of `tools/newworld/outlines.py`.
5. **What a player finds**, field by field in [FORMAT](../../newworld/sources/research/FORMAT.md): the headline, the one odd
   thing, how large it is above ground and how large under it, how it is come upon, how it is built, its water, plants and
   ground, why these people built it so, their custom, what has gone wrong now, the surprise, the sense, what is
   carried away, and the trick that no other place shares.
6. **Story needs**, where a quest uses something the form does not already say: the rooms, cellars and landings that have to be
   there when the place is built. What the main quest and the lines need of a minor place is `quest_needs`.
7. **Grounding**: the lore page or place record that the design rests on, or the word "extrapolation" with the fact it extends.
8. **Kit**: the kits it is built from, each a row of [kits.jsonl](../../newworld/places/kits.jsonl).

A minor place's kind is only a rough word for how large it is above ground. It is changed where the design wants another, among
the kinds the database has, and what is under a place may be of any size.

## 2. How the difference is measured

`python3 -m tools.newworld.place_designs check` draws every outline and compares each pair.

- **What a player can see from far off.** Everything thinner than 1.25 metres is removed before the comparison: poles,
  chimes, flags and rails cannot make two places different. At 300 metres 1.25 metres is a quarter of a degree, which is
  about six pixels on a screen 1,920 pixels wide with an 80 degree view (1,920 / 80 x 0.24).
- **Decks.** Each pair is compared twice, once as drawn and once with the open space under every deck filled, and
  the higher likeness counts. Two rows of huts on decks are therefore compared by their masses and not by their posts.
- **Likeness.** The two outlines are brought to the same area, slid over each other, and tried mirrored. The likeness is
  the area they share divided by the area they cover together: 1.00 is the same outline. Size is removed on purpose,
  because size cannot be judged at a distance.

| Pass mark | Pairs it applies to | Why |
|---|---|---|
| at most 0.80 | every pair in the province | In the first draft of these outlines 81 pairs were above it, and read side by side they were the same place twice. Below it the mass or the roof line differs plainly. |
| at most 0.70 | each place and its eight nearest | These are seen on one journey, one after the other, so they are held to more. |

**Result on 2026-12-23**: 259 places, 33,411 pairs. None is above 0.80 (81 were in the first draft of the outlines), 49 are above 0.75 and 215 above
0.70. Of the 1,228 pairs of near neighbours none is above 0.70 and 29 are above 0.65. The villages of small huts on a
deck, compared with each other with their posts and rails removed: Oju and Truowa 0.75, Oju and Toklea 0.71, Toklea and
Truowa 0.69, Karketa and Nundi 0.54, every other pair below 0.50. The whole table is
[province-silhouettes-table](province-silhouettes-table.md).

**The second check, when a place is built.** The design's outline is a promise, and the finished place is compared with
it by the same measure. The models of the place are projected onto the vertical plane from the side that
the design draws, parts thinner than 1.25 metres are removed, and the shape is compared with the design's own outline and
with every other place's. `python3 -m tools.newworld.place_designs built <place> --mesh <file>` does it from one mesh
file of the laid-out place (a Wavefront `.obj`, which the kits' generators and Blender both write). The built place has to
be more like its own design than like any other place's, and no more than the two pass marks like any other.

## 3. What each people builds

One people's places share a material and a way of building. Within a people each place has a different mass.

| People | They build with | So their places are | The lore |
|---|---|---|---|
| Root-Folk of the inner swamp | living root, hollow trunks, decks and hung rooms | grown: a trunk, a root-arch, a crown full of decks | the Hist shape Argonian life and house it |
| Sedge-Wardens | reed woven over bent poles | very large and very light: baskets, humps, screens, bridges | thatch and woven reed is the common Argonian material |
| Three Waters | rafts, boats, floating beds of rice | flat, wide and moored, with one tall thing | river peoples who live by boats |
| Spray-Folk | cliff ledges, net frames, shell | vertical: on, in or down a cliff | the sea coast of Seafalls |
| Clay-Mound People | the ground itself | earthworks: rings, stairs, a pit, a wave, one great hill | red-clay mound country of Aroxhu |
| Stone-Sleepers | squared stone taken from xanmeers | one stone building each: a stair, a wall, a gate, a city of blocks | descendants who live on the old stone |
| Mine-Burners | scorched mine timber | the shapes of a mine above ground: trestle, headframe, kiln | the burnt country |
| Chime-Keepers | Kothringi fieldstone drums | round stone below and reed above, with chimes | they live on Kothringi footings |
| Agaceph | painted screens, hooped tents, book houses | coloured planes standing in the water | painters and record-writers |
| Naka-Desh | humped reed roofs near the ground | low round backs | turtle-people of the washes |
| Hutan-Tzel | stakes, totems, black wamasu bone | spiked: masts, leaning stakes, split posts | wamasu bones "hold a charge for years" |
| Blackrose | very tall stilts over drowned fox-folk domes | high and thin above, round below | the drowned Lilmothiit city |
| Lilmoth and the Murkmire coast | decks piled on drowned villas | heaps, half ruin and half village | "Imperial houses built on the same soil sank" |
| Soulrest and Topal Bay | ships | upturned hulls, sterns, masts | the harbour trade |
| Gideon's frontier | Cyrodiilic brick and gables on Argonian platforms | gabled and long-roofed | the Imperial border |
| Stormhold and the north | Dunmer stone, mud walls, causeways | blocks and terraces | Dres and Shadowfen border |
| The Empire's forts | grey stone | a different plan each: a drum, a star of walls, three steps, one square box | built one by one over seven hundred years |
| Naga | spears, hide, bone | camps under one large natural thing | raiders without towns |
| Sarpa | poles, perches, feathers | roosts | winged hunters |
| Tumnatu | reed and leviathan bone | ribs and reed walls in the lake | "swamp-leviathan skeletons" |

The materials rest on the lore's own pages (`story/lore/topics/material-culture.md`, `story/lore/regions/` and the
[state of Argonia in 4E 201](../../story/lore/extrapolation/argonia-4e201-state.md)). The step from a people's material
to one place's mass is our extrapolation, and each design's grounding says so.

**The families** (the last column of the table page's rows) are structure systems that a kit can build once and
recombine: living root 7, canopy and spore tree 9, woven reed 15, floating 12, stilt and reed 20, sculpted earth 13,
stone and mud 8, terraced stone 10, palisade 8, tribal camp 13, wreck timber 8, bone and shell 2, lived-in shell 7,
half-drowned 4, foreign city 8, foreign fort 17, work place 15, Kothringi ruin 9, Velothi ruin 12, Ayleid ruin 7, Imperial
ruin 12, dead village 8, burrow 8, drowned xanmeer 7, wild place 9, wreck 11. The plain stilt village is one
family of 26 and the baseline that the others are different from.

## 4. Places in the water

Measured from the records of the base game and the mods we have, 2026-12-23 (form ids are the evidence):

| Measured | Where |
|---|---|
| The base game has flooded halls 2 to 7 metres deep and tens of metres wide with walking mesh on their beds. | `NchuandZel02` 055215 (74 metres wide), `IlinaltasDeep01` 015258, `BrokenOarGrotto01` 0BA599 |
| Water in a room is a placed sheet of water, at any height, and one room may have several. 175 rooms of the base game have one; 65 have it at more than one height. | the ACTI records with a water type |
| Dry floors and flooded floors stand side by side in one room. | `DLC2Fahlbtharz01` 0142FA |
| Load doors stand in water up to the waist, and a player arrives in water up to the waist. | `RiftenJail02`, `FortSnowhawk02`; one door on a deep flooded floor, `FortNeugrad02` 025094 |
| No outdoor door of the base game is below the sea. | 2,204 load doors read |
| Argonians have water breathing from their race, the player's Argonian among them. Potions last 15 to 60 seconds and the spell 60. | RACE 013740, SPEL 0AA01B, ALCH 03AC2E to 03AC31, SPEL 05D175 |
| The base game's people cannot fight in water. In our load order the player and people of the playable races may, because an underwater mod we depend on clears the flag that stops them. Ancient Argonians, Naga and wamasu still cannot. | race flag "No Combat In Water", cleared by `SinkOrSwim.esp` |
| Without water breathing a swimmer has 10 seconds of breath and swims at least 1.1 metres in each. | `fActorSwimBreathBase`, `NPC_Swimming_MT` |
| No resident, bed, chair or shop of the base game is in water deeper than the waist. | placed actors and furniture read against the water sheets |
| Chests, pearls and egg nests under water are common: 96 containers. | `PurewaterRun01` 0C9AA1 |

**What a design may promise:**

1. People live, sleep, eat and trade in dry rooms and on dry decks. A resident may wade.
2. The part of a settlement that is under the water is a cellar, a store, a shrine, a street or a hatchery: somewhere to swim
   through, with things to find and no one at work in it.
3. A room that is entered by water has its door above the water or in water up to the waist, and the flooded part lies
   beyond the door, inside, where the water is a placed sheet.
4. A pocket of air is a dry room or ledge inside. There is none in the open sea.
5. There is always a dry way for a player who cannot breathe water to whatever a main quest needs, or the quest gives a potion.
6. Fish, crocodiles, leeches and dreugh are the danger in the water. A fight there is never the only way on, and there is a dry
   ledge or a way past. A dive that everyone has to make is at most 10 metres from air to air.
7. The sea is at one height always, no water rises or drains, and no raft, bell, winch or bridge moves.

What may be promised of levers, sounds, lights, climbs, gaps, worn things and people behind doors is measured in
[minor-place-promises](../research/skyrim/minor-place-promises.md), with the words to use.

**Who builds with the water, by this rule**: Lilmoth and Truowa (streets over drowned houses), Lujei, Zul-Etha,
Tailhollow and Ovezza (half under), the twelve floating villages, Archon's harbour, which its people swim across to
work, and Blackrose over its drowned domes. In each the dry part is where a stranger is received, and the wet part is
where the people of the place put what they do not want a stranger to reach. That is the difference between an
Argonian town and a town that happens to be wet.

**Tried before it is built**: the wrecks and spires on the sea floor (the seven spires, the Silt Bride, the Brindle Gull,
the Resolute Crest, the Kelp Lantern, the Grey Heron, the Pale Harvest) want a door that a player opens while swimming in
the sea. The first of them to be built tries that door in the game before the others follow. If it fails, the way in is
a hole into a hull or a tower open to the sea, with the chest and the fight in the open part.

## 5. The kits this needs

The pieces, sets and counts are in [kits-audit](kits-audit.md), and the places of each kit are in
[kits.jsonl](../../newworld/places/kits.jsonl), written from the designs by `python3 -m tools.newworld.place_designs
kits`.

| Structure system | Kit | Places | What it has to make that the present plan does not |
|---|---|---|---|
| Stone towns, forts and their ruins | Imperial frontier | 48 | the fort set as parts that make fifteen different plans (drums, long curtains, stepped blocks), the ruin set, the drowned set |
| Stilts, reed and stakes | Argonian stilt and reed | 69 | a very high deck, houses on one post, fish-rack walls, stake walls that lean; the Mine-Burner, Storm Mast, Lamp-Line, Leviathan, Chime-Keepers', cliff and tribal sets; a rotted and a drowned range |
| Woven reed | Woven reed (new) | 28 | reed over bent poles in four curves (dome, hump, cone, tunnel), screens, turf skins, the shell set |
| Rooms in trees | Canopy and hung rooms (new) | 13 | round and ring decks, ball and basket rooms, trunk houses, the roost set |
| Rafts | Floating villages (new) | 12 | raft bases in five sizes that lie still, floating beds, moorings, the painted screen set |
| Ships as houses | Wreck timber (new) | 26 | upturned hulls in three sizes with doors, a stern front, rib frames; whole ships are cut from the ship models we have |
| Earth | Red-clay mound | 19 | rings, a stair, a pit, a wave; earth walls to stand on the real ground |
| Xanmeer stone | Xanmeer stone (the Tsonac kit) | 19 | the quarry, silted and broken sets |
| Kothringi fieldstone | Kothringi stone | 19 | ring, ship hall, tomb and column; the chime set |
| Fox-folk dens | Lilmothiit den | 10 | turf mounds, spirals, leaf roofs |
| Living root | Root and Sap | 13 | root arches and buttresses out of doors, beside its tunnels |
| Black Velothi stone | Velothi stone (new) | 12 | twelve ruins of twelve plans, each with halls of its own |
| White Ayleid stone | Ayleid white stone (new) | 9 | an amphitheatre, a sunken court, broken colonnades, joined to the pieces we have |
| Under the ground and the sea | Drowned Xanmeer 8, Kothringi Deep 8, Imperial Workings 20, Wild Deep 25, Spore Tree 1 | 62 | as planned; the Fire-Vein set for Percar Scar and Ashfall Cut |

Nenria and Urvyn Farm are custom built or made from a source place, decided when each is reached. A place counts once for each kit it uses.

**In what order**: the kit that makes the most places different comes first. That is stilt and reed with its sets, then
woven reed and wreck timber, then the fort and ruin sets, then canopy and floating, then the stone kits.

## 6. What would change in the places already drafted

These were not redrafted. Each passes both pass marks as it stands; this is what would make it stronger.

| Place | As drafted | What would change, if it is opened again |
|---|---|---|
| Helstrom | one enormous tree with a city in its roots | Nothing. Its mass is its own and no design comes near it. |
| Jal-Veesa | a broad tree on a low mound with reed cones on both sides | The cones on one side made one long communal hall, so that the village is heavy on one side of its tree. |
| Reed-Sill Weir | two small reed cones and a low fence | The weir's fence raised into the tallest thing there, as at Sedgeweir, but straight. |
| Ashgate Landing | square and round roofs beside a barge | The barge given a mast with a brazier, so that it is found at night in the fire country. |
| Teel-Fen Weir | two huts with a tree between them | One hut moved up into the tree. |
| Karsh-Naal Camp | two tall watch platforms and a longhouse | The two platforms joined by a hide bridge. |
| Calvian Waystation | one arch between broken walls | Nothing. |

Gideon, Giovesse, Gideon South Watch, Tsonac and Thorn are the owner's own designs. They were compared with the rest
only, and nothing comes near them.

## 7. Changing a design

1. Settle what the place is first ([what a minor place is authored to](minor-places.md)): the design leads, and the outline
   and any picture made for it are a start that changes with it. Then edit the place's row in `place_designs.jsonl`, the mass
   before the words.
2. Run `python3 -m tools.newworld.place_designs check`. A pair that is too alike is cured by changing the mass, height or
   roof line of one of them; ornament does not cure it.
3. Run `python3 -m tools.newworld.place_designs kits` if its kits changed.
4. Change the place's research record where it says something the new design makes untrue: who lives there, what they do,
   where a thing is. A place that becomes kit-built leaves the match of source places, but a source one of its rooms is
   copied from keeps its row: `python3 -m tools.places.sources_in_use`. Then build the database (`python3 -m tools.newworld.build_db`) and run
   `python3 -m tools.newworld.consistency --place <id>`.
