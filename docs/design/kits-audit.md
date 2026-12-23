# Kits: every place by building style, the eighteen kits, and how kits are steered and tracked

Owner #128, item 78 (2026-12-18). His words: "audit our proposed full set of places. How many different architectural
styles do we have, and therefore what is the list of kits we think we will eventually need? What other places could
be built from the Gideon kit(s) ...? How will we keep track of and appropriately steer agents towards these kits? How
will we keep track of which are built, which are being built, and which are still to be built ...? Which places are
actually just very well served by an existing source place and therefore don't need a new kit - and how much could
that cut down the number of kits we need to create?"

Owner #131, items 11 to 15 (2026-12-19): the delves, the Kothringi, the wonders, the Tsonac kit as the xanmeer kit,
and every kit "up to and beyond" the Gideon kit's level. The delves are planned in [underground](underground.md), the
wonders in [wonders](wonders.md), the Kothringi in [their dossier](../../story/lore/topics/kothringi.md).

A **kit** here is a set of building pieces made to fit together (walls, roofs, gates, stilts, quays, paving, rooms),
with the rules for joining them, from which many different places are laid out. His repo
[codex-city-kit-builder](https://github.com/jtattersall09403/codex-city-kit-builder) (read at commit `8906367`) is the
first: it holds Gideon, Castle Giovesse and Gideon South Watch as data and the pieces they are made of. A **source
place** is a whole place from Skyrim or a mod that we carry over and adapt (decision 0041).

Owner #131, item 55 (2026-12-23): every place is told apart by its silhouette alone. The design of each place, its outline
and the kits it is built from are in [province-silhouettes](province-silhouettes.md) and its data; the six kits that those
designs add are kits 13 to 18 below, and each kit's list of places is written from the designs into
`newworld/places/kits.jsonl`.

## How this was measured

- The places: all 260 rows of `newworld/story/data/db/place.jsonl`.
- Each place's building style: the one style row it resolves to in `newworld/sources/styles/building_styles.jsonl`
  (its own row, else its kind's, else its culture's, else its region's; `python -m tools.places style <place>`).
- Each place's source candidates: `newworld/story/data/db/place_source.jsonl` (up to four ranked candidates per place,
  each scored for kind, size, water, interiors and culture). A candidate "matches the culture" when its culture
  score is at least 0.8 and its whole score at least 0.75.
- The repo: README.md, AGENTS.md, docs/argonia.md, docs/survey.md, docs/south-watch.md, docs/register.md,
  docs/site-kit.md, docs/new-settlement.md, docs/porting.md, cities/gideon (plan.json, district.py, streets.json,
  spaces.json, castle.py, interiors.json, work.json, index/summary.json), kits/core, kits/blackwood, kits/materials,
  skills/build-with-gideon, skills/derive-architecture-kit. Read only; none of its code was run.

## 1. How many styles, and which places are in each

The records hold 18 cultures and 10 kinds of ruin or wild place, each with a style row. Read for what is actually
built (materials and form), they fold into **nine architectural styles** and one group with no architecture:

| Style | What is built | Places | Of them, cities and other major places |
|---|---|---|---|
| Imperial frontier | Imperial brick, ashlar and plaster towns, curtain walls, forts, keeps, towers and their ruins | 41 | Gideon, Thorn, Blackrose Prison |
| Imperial and Argonian together | a stone core or quarter (company halls, merchants' houses, a government quarter) with stilt villages round it | 39 | Archon, Blackrose, Lilmoth, Soulrest, Truowa |
| Argonian stilt and reed | stilt houses, reed huts, platforms, walks over water, rafts, palisades, tiered stilt halls | 71 | Helstrom, Jarecai, Seafalls, Uluo |
| Chime-Keepers (stilts on Kothringi stone footings, chimes on every eave) | as above on stone footings, round quays | 8 | none |
| Red-clay mound | clay-walled thatched houses on raised red mounds, kilns, terraces | 14 | Aroxhu, Alten Corimont, Arorha, Inoja |
| Xanmeer stone | stepped pyramids, raised plazas and terraces | 9 | Tsonac |
| Kothringi ruin | low stone footings and fallen round houses | 9 | Orestheia |
| Lilmothiit den | low domed dens of turf and leaf | 9 | none |
| Dunmer and Argonian (the Shadowfen border) | ornate Dunmer stone beside mud huts, stone causeways | 15 | Stormhold |
| Ruins with a held kit or source | Velothi ruins (12), Ayleid ruins (7) | 19 | none |
| No architecture | caves, peaks, sea spires, shipwrecks | 26 | none |

The cultures behind each style (the colour is the culture's id in the records): Imperial frontier is the Gideon
Frontier (pale-green, 8), the Warden Marches (crimson-red, 19), the Imperial ruins (12), Fort Swiftmoth and
Rainbreaker Keep. Imperial and Argonian together is Soulrest and the Topal Coast (umber, 16), Lilmoth and the Murkmire
Coast (rose, 16), Blackrose (olive, 6) and Archon (gold, 1). Argonian stilt and reed is the Root-Folk of Helstrom (21),
the Mine-Burners (8), the Spray-Folk of Seafalls (5), the Three Waters Tribe (6), the Sedge-Wardens (7), the
Agaceph (4), the Hutan-Tzel (3), the Naka-Desh (7), the abandoned stilt villages (8) and two outlaw camps of Skeith
Isle. 

Each style above ground has its kit (kits 1 to 6 in section 3); the Ayleid and Velothi ruins and the wild places
rest on held sources. 

## 2. The bar every kit is held to, measured from the Gideon kit

The owner, #131 (2026-12-19), on the kit descriptions of #130: "frankly quite boring and unambitious. Look at the
Gideon kit ... it is fantastic and so varied and detailed. Lift our ambition for these other new kits up to and
beyond that level."

What the Gideon kit is, measured from his repo codex-city-kit-builder (branch `claude/peaceful-feynman-lbjgmr`, read
2026-12-19; `kits/`, `cities/gideon/index/summary.json`):

| Measure | The Gideon kit | The xanmeer kit for Tsonac (claude-city-kit-builder) |
|---|---|---|
| Generator modules | 147 (74 for its own style, 48 shared core, 25 materials) | 4 tools and one skill |
| Distinct pieces | 529 | 45 (8 base pieces, 26 edge and corner variants of the platform, 2 carved gates, 3 door walls, parapets, riprap) |
| Placements | 3,740 over three places | 1,061 over one |
| Districts and zones | a walled city of five gates, a market, a civic quarter, an arena with a hidden fight ring beneath it, a harbour, an Argonian water district, a castle with its hamlet and undercroft, a leaning watch tower with its cellar and landing, an Ayleid ruin under the city | one terraced temple city |
| Interiors | 61, each matched to its building's door | none |
| Services, signs and marks | 19 services, 14 carved motifs, 125 banners, 21 sign emblems | light rules from sockets |
| Detail tiers | two mesh levels and far-view models; material and dirt presets | full and far-view models; weathering from pristine to abandoned; moss and plants from bare to wholly overgrown, chosen by a slider |
| Kinds of boat | 17 | none |

So every kit below is held to at least: **four zones**; **ten piece families** with counts; **three set pieces** a
player would screenshot; **interiors of its own**; a **weathering and overgrowth range** like the xanmeer kit's; and
**one thing no other Skyrim kit has**. The counts are the design's; each kit's maker measures them when it is built.

## 3. The kits

Eighteen kits: six for the styles of the places above ground (kits 1 to 6), five for the delves
([underground](underground.md); kits 7 to 11), one for a wonder that is a building in itself (kit 12,
[wonders](wonders.md)) and six that the places' own outlines need (kits 13 to 18).

### Kit 1. Imperial frontier (the Gideon kit, in his repo)

**Zones**: the walled town (curtain, five kinds of gate, wall homes built into the wall); the civic quarter (mansion,
courthouse, records hall, jail and gaol, temple, bathhouse, arena); the trades (smithy, market floor, shop floors);
the harbour (quays, cranes, slips, 17 boats); the castle and its undercroft; the watch tower and its cellar; the
Argonian water district; the Ayleid ruin under the town. **Pieces**: 529, as measured. **Set pieces**: the arena with
the Ruction Ring under it; the East Bridge of eight arches; the leaning South Watch. **Interiors**: 61.
**Unlike any other kit**: an Imperial city that has given up on the marsh: brick and plaster patched with reed,
drainage everywhere, the water district built against its walls. **To add for the other places**: a **fort set**
(square towers, a curtain with a wall-walk, a gatehouse, a keep, barracks; 40 pieces) for the eight forts and three
keeps; a **ruin set** (each Imperial piece in three states of collapse, with roots through it; about 90 pieces made
by breaking the existing ones) for the twelve Imperial ruins; a **drowned set** (houses and villas standing in water to
the upper windows, a roof-walk, the Organ Lord's shrine with its pipes; 30 pieces) for Lilmoth's old quarter and
Truowa. **Serves**: 48 places.

### Kit 2. Argonian stilt and reed

**Zones**: the water-town (stilt houses over water on walks); the root-town (houses among the roots of a Hist, on
platforms at three heights); the market raft (house-rafts lashed together, moving with the water); the tribal post
(palisade, totems, the canoe shed); the fishing edge (weirs, fish racks, eel traps). **Piece families and counts**:
stilts and piles (24: single, braced, crossed, rotted, sunk at an angle); platforms (30: square, round, stepped,
cantilevered, with edge variants as the xanmeer kit's platform has); walks (28: straight, bending, rising, rope-hung,
broken, plank and woven); houses (36 shells in four sizes, round and long, reed, mud-and-reed, hide); roofs (24:
thatch cones, ridged, layered, holed); stairs and ladders (14); rafts and house-rafts (12); palisades and totems (20,
the totems carved with the tribes' marks); fishing works (18: weirs, racks, traps, drying frames); boats (10:
dugouts, reed canoes, a barge); hearths and smoke-hoods (8). About **224 pieces**. **Sets** from
[wonders](wonders.md): the **Leviathan set** (20 bone pieces: ribs, spine, jaw landing, skull hall) for Tumnatu Reed
Camp; the **Storm Mast set** (12: black-bone masts, bone door-frames, a strike-scorched roof) for the Hutan-Tzel posts;
the **Lamp-Line set** (8: torchbug lamp-poles, the wardens' cages, the great lamp) for Ixu-Maan; the **Chime-Keepers'
set** (stone footings, round quays, chimes on every eave; 16) for their eight towns. **Set pieces**: a tiered stilt
hall four floors high round a living Hist; a market of house-rafts; the Leviathan Ribs. **Interiors**: one-room and
two-room interiors of each house shell, joined to the Argonian room kit we hold (nw-art A15, A22). **Weathering**: new
reed to black rot; dry season to flood (the water line on every pile). **Unlike any other kit**: a town that is never
on the ground: everything is reached by walks, ladders and boats, at three heights. **Serves**: 69 places.

### Kit 3. Red-clay mound

**Zones**: the mound-top (houses round a central court); the terraced slope (stepped clay terraces with stairs cut in
them); the kiln ground (kilns, clay pits, drying floors); the flood edge (stilted houses where the mound meets the
water). **Piece families**: mounds and retaining edges (20); clay-walled houses with thatch (24 in three sizes); stairs
cut in clay (12); kilns, from a family kiln to a long kiln (10); clay pits and drying floors (8); flood stilts (12);
painted walls (the wall carries painted bands by family; 16 patterns); granaries on posts (6); courts and wells (8).
About **116 pieces**. **Set pieces**: Aroxhu's great mound with houses climbing it in rings; a long kiln firing at
night, red light from its mouths; a flood season with the lower ring standing in water. **Interiors**: clay rooms with
niches cut in the walls, sleeping platforms and storage jars (three sizes of house, two plans each). **Weathering**:
fresh red clay to cracked and rain-washed. **Unlike any other kit**: buildings shaped from the ground they stand on;
red against the green marsh, visible from far off. **Serves**: 14 places, four of them major towns.

### Kit 4. Xanmeer stone: the Tsonac kit, and what it gains

The owner, #131: "For Xanmeer stone kit, we have this one built for Tsonac, that can be used for Tsonac and others in
that culture and expanded for whatever else needs this kit". So kit 4 **is** his claude-city-kit-builder kit, as built:
45 pieces on Skyrim's 256-unit grid (the platform block and its 26 edge and corner variants, stair and stair cheek,
wall, door wall in three carvings, column with its mask capital, roof and roof rim, ring tier, two carved gates,
parapet and post, riprap in two kinds, door, door steps, door stone), its weathering layer, its moss and plant layer,
and its light rules. Tsonac is laid with it as its repo lays its jungle city, and nothing in it is redone.

**What it gains for the other places**, each a set grown by the repo's own Part B ("grow the kit with the fewest new
pieces"):
- **The Calendar set** (from [wonders](wonders.md)): the stone ring on a pyramid top, its rim stones, its Vakka
  sockets; 8 pieces. For Tsonac's great xanmeer.
- **The Broken set**: each pyramid piece in two states of collapse, onyx stones set in the cracks; 20 pieces, made by
  cutting the existing ones. For Bucalos and the other Sithis xanmeers.
- **The Silted set**: tiers half buried in silt and half drowned, the water line marked; 14 pieces. For the seven
  spires above the water, Soulrest's and Badal's xanmeers and the rest that nw-art A13 lists.
- **The root-overgrown pieces** of nw-art A13 (six, mossy and silted), made at the first xanmeer place's draft, as
  scheduled there.
- **Houses of the xanmeer towns**: small stone houses with flat roofs and parapets, doorways and windows; the kit
  already holds wall, door wall and roof; it gains a corner, a window wall and a roof stair (3 pieces).
- **Interiors**: the chambers inside, which the kit does not have: a tier chamber, a shrine room, a stair hall and a
  sealed upper chamber, each from the kit's own wall and roof pieces and 6 new inner pieces (niche, altar, inner
  door, carved column, floor grate, light well).

About **105 pieces** when grown. **Set pieces**: Tsonac's great xanmeer with the Hist on its top; the calendar ring
with a storm over it; a broken Sithis pyramid. **Unlike any other kit**: the only stepped pyramid architecture in
Skyrim's world, and it has the right to be: it is the Argonians' own. **Serves**: 9 places in its own style, the 7
spires above water and every place whose notes name a xanmeer.

### Kit 5. Kothringi stone (Orestheia's kit)

Its people and what each building is for: [the Kothringi dossier](../../story/lore/topics/kothringi.md), sections 6
to 8. **Zones**: the lower town (round houses, bead-houses, a moonstone yard); the chime-tower climb; the knights'
square (long hall, drum-hall); the great ring and the royal hall on its terrace; the round quays and boat-houses; the
cairn fields. **Piece families**: round house walls of fieldstone in four sizes, whole and in three states of
collapse (32); domed thatch roofs whole and fallen (16); chimneys (6); chime-towers, columns with iron arms, standing
and fallen, and the chimes themselves (18); the drum-hall and its great drum (6); the knights' long hall, columns and
barracks wing (14); the great ring's standing stones and altar (10); the royal hall on its stepped terrace with its
chime-locked door (12); round quays and boat-houses (12); metal-strand rope-ways and their anchor stones (8); cairns
and bead-scattered mounds (10); moonstone statues, worn faceless (8); triskelion boulders and carved stones (8); the
horn-gate with its silver-blue horn (4). About **164 pieces**. **Set pieces**: Orestheia's skyline of chime-towers;
the royal hall's door that opens to a played tune; the great ring. **Interiors**: round rooms in four sizes with
hearths under the chimneys, the drum-hall, the long hall, the royal hall. **Weathering**: the town as the flu left it
(tables laid, a boat half built) to overgrown and fallen. **Unlike any other kit**: a ruined town that is an
instrument: it sounds in the wind, and its doors answer music. **Serves**: 9 Kothringi ruins, Orestheia, and the 8
Chime-Keepers' towns' footings (17).

### Kit 6. Lilmothiit den

**Zones**: the dome field (grassed domes in a cluster round a crocodile pool); the den mouths (carved doorposts and
lintels, paper charms); the warren (low passages and hearth chambers below); the kit-warren (the hidden rooms behind
false walls). **Piece families**: domes in four sizes, whole and fallen (16); den mouths with carved posts and lintels
(the Tailfall carvings, nw-art A11; 8); turf and leaf roofing (8); warren passages, straight, bending, climbing,
narrow (16); hearth chambers (6); false walls and trap pieces (8); paper charm strings (6); small things of the fox-folk:
toys, bowls, beds (12). About **80 pieces**. **Set pieces**: a dome field at dusk with orange charms fluttering at
every mouth; the kit-warren's hidden cache. **Interiors**: the warren, made from the passage and chamber pieces.
**Unlike any other kit**: buildings for a people smaller than the player, so the player stoops in them. **Serves**: 9
places.

### Kit 7. Root and Sap (the Root-Roads)

For the Root-Road delves and the rootworm stations ([underground](underground.md), [wonders](wonders.md)).
**Zones**: the living road (tubes of root, ribbed, pulsing); the dead road (grey, cracked, hollow, as at Tseli-Oon);
the root-knot (a cavern where three roots braid, cast in glowing amber); the station (where a rootworm surfaces in a
pool of bubbles). **Piece families**: root-tube straights, bends, forks, climbs and drops, each living and dead (40);
root-knot chamber walls and floors (12); amber-cast walls with things caught in them (10); sap streams and pools that
glow (10); root-fingers that curl from light (6); sap-moss and amber growths (12); the station pool and its spire of
bubbles (4); the tunnel-mouths where a road meets a cave, a xanmeer or a cellar (8). About **102 pieces**. **Set
pieces**: the root-knot; a rootworm passing behind a thin root wall, seen as a shape; the dead road where the sap has
gone grey. **Unlike any other kit**: a dungeon that is alive: it is the inside of the Hist. **Serves**: the Root-Road of
Murkwood, Meris-Keth, Vesh-Aneel, the stations at Helstrom and Gideon.

### Kit 8. Drowned Xanmeer

Grown from kit 4's stone, for the insides below the water line. **Zones**: the stair-down (tiers stepping into black
water); the flooded halls (half full, swum through); the air pockets (dry rooms under the stone, reached by swimming);
the deep chambers (the Root's chamber, the star-tables). **Piece families**: tier halls going down (16); flooded
doorways and light shafts (12); air-pocket ceilings and rooms (10); egg-niches (6); star-table floors (4); stone
causeways roofed under the sea floor (8); silt drifts and collapses (12); slime curtains and pale water reeds (10).
About **78 pieces**. **Set pieces**: green light through a flooded doorway onto carved heads; a star-table in an air
pocket; the causeway between spires. **Unlike any other kit**: a dungeon that is mostly swum. **Serves**: the
Undermarsh of the Seven Spires, the spires' own insides, Gaxu-Reet's hatchery.

### Kit 9. Kothringi Deep

Kit 5's stone below ground, laid round the Ayleid pieces we hold. **Zones**: the chime-galleries (round passages round
a shaft); the cairn halls; the bier halls; the galleries round the Ayleid halls. **Piece families**: round gallery
runs, bends and spirals (20); shaft pieces (6); chimes hung in passages (6); cairn hall vaults with beads in the walls
(10); bier halls (6); joint pieces where Kothringi fieldstone meets an Ayleid wall, with welkynd light through cracks
(12); collapses and flooded runs (10); silver lichen (6). About **76 pieces**. **Set pieces**: the gallery whose inner
wall is an Ayleid hall; the cairn hall glittering in torchlight; the chime-gallery that opens to a tune. **Unlike any
other kit**: two peoples' building in one wall, the younger wrapped round the older. **Serves**: the Orestheia Deep,
Meliton, Aithros, Gandranen, Eurydike, Kyrenos, Dorianth, Calyphe.

### Kit 10. Imperial Workings

Grown from kit 1's cellars. **Zones**: the drifts (timbered mine tunnels); the vaults (brick cisterns, powder rooms,
cells); the breaks (where the marsh came in: roots through the ceiling, water down the steps); the seals (where the
Empire walled off what it found). **Piece families**: timbered drifts and props, whole and rotten (20); brick vaults
and cisterns (14); cells and gates (10); ore chutes, winches and carts (10); broken walls and root breaks (12); the
seals, walls of new brick across old tunnels (4); fungus on props, rust bloom (8). About **78 pieces**. **Set
pieces**: a sealed wall, broken open from the other side; a cistern with a stair down into it; the drowned cells of
Blackrose Prison. **Unlike any other kit**: the Empire's work, losing to the marsh as you watch. **Serves**: 10 mines,
the forts' and keeps' cellars, Blackrose Prison, Dry-Fang Camp, Gideon South Watch.

### Kit 11. Wild Deep

Natural caverns, with no builder. **Zones**: the sinkhole (a shaft of light onto water); the underground river; the
flooded cave with air pockets; the mesa karst (chimneys, shelves, rope bridges); the sea caves; the fire-veins (old
channels of the Great Burn, still alight). **Piece families**: cave runs, chambers and forks in three widths (30);
sinkhole shafts with their light (6); river channels and falls (12); flooded runs and air-pocket ceilings (10);
chimneys and shelves (10); root curtains and hanging root cliffs (8); glow-cap shelves, cave orchids, blind fish
pools (14); coral and sea-cave rock (10); fire-vein channels with burning gas (8). About **108 pieces**. **Set pieces**:
a sinkhole lake with a waterfall coming out of a cliff of roots; a fire-vein lighting a cavern blue; a wamasu nest
flickering with lightning. **Unlike any other kit**: a cave set that is a jungle under the ground, not grey rock.
**Serves**: the Chixathe Underways, Echo Deep, Hokal-Ush, Hutan-Ketu, Salt-Tooth Camp, Mud-Croak Camp, Kelp-Mouth
Cave, Sahlpesh Cave and the lower layers of Kharraluhl and the Cape Percar mines.

### Kit 12. Spore Tree

A building that is a living thing ([wonders](wonders.md), the spore-tree halls). **Zones**: the root floor (the
tree's feet, with doorways between roots); the trunk halls (rooms in the hollow trunk at four heights); the shelf
stairs (shelf-fungus growing out as steps, inside and out); the cap (the crown in the mist). **Piece families**: the
trunk in three sections, outer and inner (12); root arches and doorways (8); shelf-fungus steps and platforms (14);
grown doorways, open and closed (6); inner rooms in the grain (8); spore lights (6); the cap and its far-view model
(4). About **58 pieces**, at a scale no other piece in the game has (each tree as tall as a mountain's shoulder).
**Set pieces**: three trees on the skyline; a doorway that the tree grows shut. **Unlike any other kit**: buildings
that are alive and let people in. **Serves**: Orji-Hael.

### Kits 13 to 18: what the places' own outlines need

Each is held to the bar of section 2 when its maker writes its brief; the counts here are the design's.

- **13. Woven reed.** **Zones**: the great house, the bridge and weir, the field of reed stooks, the screens. A frame of
  bent poles with a skin of thatch in four curves (dome, hump, cone, tunnel), open screens and leaves, turf skins, and
  the **Shell set** (white shell heaped over a timber room) for Shalaia. About 70 pieces and one inside for each curve.
  **Set pieces**: Luntoc's great house; Sakeepa's bridge; Fort Gysilla's thatched keep. **Unlike any other kit**: buildings as
  large as a hall and as light as a basket.
- **14. Canopy and hung rooms.** **Zones**: the deck in a crown, the hung rooms, the trunk house, the perches. Trunks and
  boughs to stand things on, round and ring decks, ball and basket rooms with a door and a floor inside, rope bridges
  and ladders, and the **Roost set** (a giant nest of sticks, perch poles, hung tents) for the Sarpa. About 70 pieces.
  **Set pieces**: Guxal, whose houses hang; the Hanaxi roost. **Unlike any other kit**: a village with nothing on the ground.
- **15. Floating villages.** **Zones**: the raft street, the ring of rafts, the rice beds, the screens, the ferry. Raft
  bases in five sizes that lie still at the height of the water, reed and timber houses to stand on them, floating beds
  of rice, moorings, a ferry house, and the **screen set** (painted screens, hooped tents, book shelves) for the Agaceph.
  About 75 pieces. **Set pieces**: Uluo from the water; the library tent of Xibcan; the lantern house of Xi-Inou.
- **16. Wreck timber.** **Zones**: the hull as a house, the stern as a house, the ribs as a house, the deck camp. Upturned
  hulls in three sizes with doors, a stern front, rib frames with sailcloth and reed, masts, lamps and rails; whole
  ships and wrecks are cut and weathered from the ship models we have. About 60 pieces. **Set pieces**: Natai's
  upturned hulls; Chasepoint's stern; the five chained hulks of Marque Landing.
- **17. Velothi stone.** **Zones**: the keep, the circle of tombs, the terraces, the causeway hold. Black stone walls,
  scalloped tops, stepped domes, buttresses, doors and stairs, each whole and in two states of collapse, with halls
  inside. About 110 pieces for twelve ruins of twelve plans.
- **18. Ayleid white stone.** **Zones**: the arch and colonnade, the amphitheatre, the sunken court, the halls. White
  arches, columns whole and broken, curved tiers of seats and light wells that join the Ayleid pieces we have. About 60 pieces.

### The kits at a glance

| Kit | Pieces (design) | Zones | Set pieces | Interiors | Places |
|---|---|---|---|---|---|
| 1 Imperial frontier | 529 measured, about 690 with the fort, ruin and drowned sets | 8 | 3+ | 61 and more | 48 |
| 2 Stilt and reed | about 280 with its sets | 5 | 3 | per house shell | 69 |
| 3 Red-clay mound | about 116 | 4 | 3 | 6 plans | 19 |
| 4 Xanmeer stone (the Tsonac kit) | 45 built, about 105 grown | 4 | 3 | 4 chambers | 19 |
| 5 Kothringi stone | about 164 | 6 | 3 | 7 | 19 |
| 6 Lilmothiit den | about 80 | 4 | 2 | the warren | 10 |
| 7 Root and Sap | about 102 | 4 | 3 | it is all inside | 13 |
| 8 Drowned Xanmeer | about 78 | 4 | 3 | it is all inside | 8 |
| 9 Kothringi Deep | about 76 | 4 | 3 | it is all inside | 8 |
| 10 Imperial Workings | about 78 | 4 | 3 | it is all inside | 20 |
| 11 Wild Deep | about 108 | 6 | 3 | it is all inside | 25 |
| 12 Spore Tree | about 58 | 4 | 2 | 8 | 1 |
| 13 Woven reed | about 70 | 4 | 3 | one for each curve | 28 |
| 14 Canopy and hung rooms | about 70 | 4 | 2 | each hung room | 13 |
| 15 Floating villages | about 75 | 5 | 3 | each house | 12 |
| 16 Wreck timber | about 60 | 4 | 3 | each hull | 26 |
| 17 Velothi stone | about 110 | 4 | one for each ruin | halls | 12 |
| 18 Ayleid white stone | about 60 | 4 | one for each ruin | halls | 9 |

## 4. What else the Gideon kit could build

The Gideon kit is the repo's `kits/blackwood` on `kits/core` and `kits/materials`. Read from the repo, it holds: a
curtain wall with towers and gate arches (`curtain`, `Throat`, `Belvedere`, `Bastion`), Imperial houses in ashlar,
brick, ochre render and plaster with tiled roofs (`homestead`, `housing`, `terrace_row`, `roofing`), civic buildings
(the Governor's Mansion, courthouse, records hall, jail and gaol, temple, bathhouse, smithy, market), an arena, an
Imperial ruined castle and wall remains (`breach`, `keep_parts`), a leaning signal tower and its cellar
(`southwatch`, `southcellar`), stone quays, cranes, slips and seventeen kinds of boat (`quaywork`, `port`, `boats`),
Argonian reed lodges on piles with rope walks (`estuary`, `reed_set`, `reedrooms`), paving, roads, stairs, the East
Bridge and the south causeway, Ayleid white-stone ruin pieces (`twyllbek`), signs with 21 emblems and lights.

So, by name and why:

- **The Gideon Frontier's villages** (Gul-Tej, Slough Point, Umpholo, Armanias, Hixinoag, Olvani): Argonian huts on
  raised plank platforms with a few Imperial gables and old stone; the reed lodges, platforms and a few Imperial house
  pieces cover them. Hixinoag's house-rafts and Gul-Tej's plank market use the boats and rope walks.
- **The Legion forts and keeps** (Forts Chalkmoth, Reedmoth, Rustmoth, Shellmoth, Silvermoth, Swiftmoth, Thornmoth,
  Willowmoth and Gysilla, Southwatch Keep, Rainbreaker Keep, Marshgate Watch, Thornway Watch, Zeeraxun Roost,
  Bell Station, Mistfall Light, Coldbrine Mine, Echo Deep, Cutbank Camp): square stone forts with towers and curtain
  walls are what the wall, tower, gate, keep and jail pieces make.
- **The Imperial ruins** (Calvian Waystation, Aldanus Watchtower, Agia Nero, Brackwater Waystation, Nine Reeds
  Waystation, Aphon Signal Tower, Mistwatch, Mudmoth, Wrackmoth, Forts Lowmoth and Sallowmoth): the ruined castle,
  wall remains and leaning tower pieces, weathered.
- **Blackrose and Blackrose Prison**: a walled stone core on an island and a prison; the wall, gaol and quay pieces,
  with stilt villages round it.
- **Archon**: stone company halls on the quays with landing stages; the quay, crane, customs and Topal Bay Company
  house pieces.
- **Soulrest**: an Imperial government quarter of stone on a harbour; the civic, house, quay and boat pieces.
- **Lilmoth and Truowa**: rose-washed plaster on the merchants' houses and drowned Imperial villas below; the
  plaster houses and ruin pieces, with stilt houses above.
- **Thorn's Imperial quarter**, "a walled keep town" in its style row: the walls and keep pieces beside its Dunmer
  and Imperial source (Baan Malur and Cormaris, as he ruled on #125).
- **The stone parts of the coast's farms, estates, quarries and mines** (Dunhallow Plantation, Mereweather Estate,
  Silt-Orrel Estate, Redbank and Stonecut Quarries, Old Goldseam, Ninth Shaft).

## 5. How agents are steered to the kits

A place is built custom from kits; a source place is used only where the owner allows it for that place (owner, #131,
2026-12-23). The skill `place-source`, section 0, settles which. The design:

1. **One register of kits**, `kits/register.json` on the kit repository's main, with a row for every kit: families of
   buildings, cities, furnishing and roads. `newworld/places/kits.jsonl` is our copy (section 6). Each family's row
   lists the places it serves, from their designs.
2. **One column for the choice.** A place's way of being built is a kit, or a source place where the owner allows it
   (carried whole, or placed by hand from its components). The `JUDGED` table gets a third kind, `kit:<kit id>`, so the place's record, the match and the
   checks all read the same answer. The test that no two cities share a base source
   (`test_major_cities_never_share_a_source`) then ignores kit-built places. Until that is made, Gideon's and South
   Watch's pins keep their old source ids with a reason that says they are kit-built (`sources_match.py`), so the
   match does not choose another base.
3. **`place-source` routes first to a kit.** Its first step reads the place's style and the kit ledger. The answer is
   "built from kit X" and no source search is run; where the kit is still to build or lacks what the place's own
   silhouette needs, the kit is made or grown for it.
4. **The skill `place-kit-intake`** owns taking a place laid out from a kit into our world: read the kit's own recipe in its repo
   (for the Gideon kit, the repo's `skills/build-with-gideon` and `docs/argonia.md`), bring its staged output
   (`ProjectDraft`: placed pieces by cell, door slots, furniture and container reservations, a height suggestion) into
   the place files, pair every door with its room, and hand on to the same skills a carried place uses: people,
   stock, signs, light, dressing, streets and the walk. `place-system`'s map gets one row pointing to it.
   `place-kit-structures` and `place-kit-rooms` stay as they are, for single structures and rooms from the stone and
   dungeon pieces we already hold.
5. **Making a new kit is the repo's own work**, by its skill `skills/derive-architecture-kit`; our side writes the
   brief from the style row and the place records, and reads the result back.

## 6. How kit work is tracked

**The register** `kits/register.json` in the kit repository, shown with pictures on its page `docs/kits.md`. One row a kit:

| Field | What it holds |
|---|---|
| `id`, `name`, `kind` | the kit's id and plain name; `family`, `city`, `furnishing` or `roads` |
| `state` | `planned`, `in work`, `exported` (its files are handed over), `taken in` (they are in our place files), `in game` (a place built from it has passed its walk), `retired` |
| `look`, `picture` | what it looks like, in one line and one picture |
| `family`, `parts` | the families it belongs to; for a family, the folders its own kits may share |
| `branch`, `folders`, `session` | where its code is and who works on it |
| `own` | what gives its places their outline and character, which no other kit may use |
| `held` | what it uses as it is, never made (every Hist tree, every loose thing) |
| `cost` | measured on its exported files |
| `owed` | old copies of shared code it has still to convert |
| `places`, `first_place`, `must_contain`, `styles` | the places it serves, the one that proves it, the zones and piece families of section 3, the style rows it builds |
| `updated`, `by`, `evidence` | when, who, and what shows it |

**Six levels of sharing**: code that every kit uses, recipes with a kit's own settings, methods, parts inside one
family, a place's own pieces, and held pieces. What a kit takes at the first three is read from its code, never
declared. In the kit repository, `python tools/register.py check` fails when a kit writes its own copy of shared code,
uses another kit's own piece or has no whole row; `uptake` lists what it still makes itself that a shared recipe
does; `show <kit>` prints a row with what the kit takes; `page` writes the page.

**Who updates it**: whoever changes a kit writes its row there, in the same push. After a change of our designs,
`python tools/register.py places <our place_designs.jsonl>` writes each family's places. On our side
`python3 -m tools.newworld.place_designs kits` writes our copy again, at each intake and after each change of the
designs; nobody edits the copy. The intake sets `taken in`, and the first place's passed walk sets `in game`.

**Where he sees it**: the page `docs/kits.md` in the kit repository, and a card for each kit on the work board,
`kit:<id>`, with the steps designed, built, first place in the game.

**His repo's own tracker** is `cities/gideon/work.json`: 56 items at three levels (materials and pieces, modular
kits, Gideon itself), each `queued`, `active`, `retest`, `paused`, `blocked` or `verified`. At commit `8906367`:
level 1 has 17 items (12 active, 5 retest), level 2 has 15 (all active), level 3 has 24 (14 paused, 6 retest, 3
queued, 1 blocked); none is verified. The register never repeats those items.

## 7. Places made from a source place

Nenria and Urvyn Farm if the lead so decides when each is reached (2026-12-23), and the places already drafted from one (Helstrom, Jal-Veesa,
Karsh-Naal Camp, Ashgate Landing, Reed-Sill Weir, Teel-Fen Weir, the Calvian Waystation). Every other place is built
custom from its kits, and the match of source places (`newworld/sources/source_match/`) has no row for it.

## 8. What the Gideon repo cannot yet do (read at 8906367)

- Nothing from it is in the game yet: "The exterior and matched interior prototypes are drafts awaiting review.
  Skyrim integration and runtime testing remain open" (README). Its staging guide: "No ESP is emitted"; records,
  form ids, furniture, containers, people, locks, lighting, the walking mesh and the far view are left to us
  (docs/argonia.md).
- None of its 1,519 review subjects is approved, its 61 interiors are all "pending", and its runtime item is blocked
  because no Skyrim install is present where it is built (`work.json`, L3-19).
- Its full survey command still targets Gideon; a new site needs its own district assembly (docs/porting.md), and its
  street solver works on one level only (docs/new-settlement.md). Madderbank and Saffron Hook are its two small test
  settlements; no other Black Marsh place is planned in it.
- It names its style Blackwood and its wood "warm oak"; it has no Argonian piece beyond the reed lodges and huts.

## 9. Order

1. **The Gideon kit into the game** for Gideon, Giovesse and South Watch, with the skill `place-kit-build` and the
   `kit:` choice (the lane of #131 that builds them).
2. **The Tsonac kit (kit 4) for Tsonac**, as built in his repo, then its Calendar, Silted and Broken sets.
3. **Root and Sap (7) and Drowned Xanmeer (8)**: they carry the main quest's Undermarsh and most of Murkwood's lethal
   places.
4. **Stilt and reed (2)**, grown from the Gideon kit's reed lodges, with its Leviathan, Storm Mast and Lamp-Line sets:
   the most places, and the ones most at risk of looking alike.
5. **Kothringi stone (5) and Kothringi Deep (9)** together, for Orestheia and its delve.
6. **The Gideon kit's fort, ruin and drowned sets** for the forts, Imperial ruins and Lilmoth.
7. **Wild Deep (11)** and **Imperial Workings (10)**.
8. **Red-clay mound (3)**, **Spore Tree (12)** and **Lilmothiit den (6)**.

Each kit is made in the owner's kit repos by their own skills (`skills/derive-architecture-kit` in the Gideon repo,
Part B of `skill/temple-city-kit` in the Tsonac repo), from a brief our side writes from this section and the concept
sheet nw-art schedules for it (rows A27 to A30). Kits are made and iterated freely and go into real places (owner,
#131, 2026-12-23); the kit agents may change any kit, how kits are built
and in what order, the three levels kept. The bar is the look, the cost is Skyrim's own by all its methods, and the
loop has no long bake or batch run (owner, chat, 2026-12-23).

## Every place by kit

Each kit's places are in its row of `newworld/places/kits.jsonl`, written from the designs by
`python3 -m tools.newworld.place_designs kits`; each place's kits are in its row of
`newworld/sources/styles/place_designs.jsonl`.
