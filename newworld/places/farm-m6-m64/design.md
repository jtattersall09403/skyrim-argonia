# Urvyn Farm: the design

This page sets out what Urvyn Farm is to a player: how it is made, its part in a playthrough, what it holds and gives,
its people and their days, and what ties it to the rest of the world. Nothing on it is built yet. The owner asked on
20 December 2026 (#131, item 42) that it be built whole, its minor local quests apart, once the new way of placing
things works well, and not before: "Urvyn Farm: using the source-place approach. Katlas Farm as Tropical Skyrim leaves
it. The record's 'stone barn and house' becomes timber." Room contents are planned by
[room-programme](../../../docs/design/room-programme.md) when the building starts.

## How it is made

From a source place, by the owner's choice: Katlas Farm (Skyrim) as Tropical Skyrim leaves it, carried whole. Its
source row is `skyrim.katlasfarmlocation` in the mined index, read through the load order's winners (Skyrim.esm,
Update.esm, the DLC and Tropical Skyrim.esp), exterior cell (-19, 23), 32 by 46 m, two interiors (measured: the index
row and `newworld/places/sources_mined.jsonl`). No other place of ours has it as its base (measured:
`place_source.jsonl` rank 0, every `place.json`, the `JUDGED` table).

Its buildings, measured from the cell's references with the base records of Skyrim.esm and Tropical Skyrim.esp
(2026-12-20): two farmhouses (`SFarmhouse01`, `SFarmhouse02`, models under `Architecture\Solitude\Farms`), a silo
(`SFarmhouseSilo`), two sheds (`SFarmShed01`) with four shed walls, three porches, two flights of house steps, and 18
woven fence runs (`FenceWoven01`, `FenceWoven02`). Tropical Skyrim.esp overrides none of these base records (measured:
it holds no `SFarm` static), so they stand as Skyrim builds them, in whatever textures Tropical Skyrim's files give
them; how they look is judged from stills when the source is laid, not here.

**Stone barn and house become timber, piece by piece.** The owner's order changes the record to match the source; no
building is swapped. Done in this pass (by `place-research`'s files):
- the record's summary ("A raised timber farmstead"), its `look` note ("A timber barn and a timber house"), its
  `present` note ("a timber barn on a mound") and its `source` note (Katlas Farm carried whole) in
  `newworld/sources/research/places/northwest.json`, refreshed into the database and the region pages;
- the place's own building style row, `place.farm-m6-m64` in `newworld/sources/styles/building_styles.jsonl`, since
  the farm now builds otherwise than its culture's Dunmer stone.

At the build: the larger farmhouse with its interior is the Urvyns' house, the other farmhouse with its interior the
barn and the hired hand's loft; the silo and sheds stay as their maker placed them. Each keeps its own door as its
maker hung it ([place-doors](../../../.claude/skills/place-doors/SKILL.md)). The ancestor stones and the Hist shoot by
the house, the mound, the flooded fields and the eel racks are added. Nordic pieces the maker placed stay where nearly
fine or take an easy swap ([0006](../../../docs/decisions/0006-black-marsh-immersion-nothing-we-add-is-nordic.md)).

## What it is in our world

A Dunmer-descended family's smallholding on a mound beside the road from Jal-Veesa south to Teel-Fen Weir, the
furthest of the Stormhold causeway farms. The Urvyns came out of Stormhold's Dunmer minority, the oldest and largest in
the province (quoted: `story/lore/stormhold.md:16`; `story/lore/extrapolation/gap-register.md` G2.2). The farmer
married an Argonian woman of the Teel-Fen weir-wardens' kin. They cart saltrice and the weir's eels east to Stormhold
(the record's `economy` and `history` notes; tie `farm-m6-m64.saltrice-eels`).

## Its part in a playthrough

Measured 2026-12-20 from the records' positions: danger band D3, strength D3, reach D2 (from a minor road), reward
D3; 244 m from Teel-Fen Weir, 294 m from Jal-Veesa, 621 m from Reed-Sill Weir, 633 m from Karsh-Naal Camp, 1.2 km from
Helstrom. Road 342, from Jal-Veesa to Teel-Fen Weir, runs 31 m from the farm. Main quest 3, The First Dream, sends the
player down that road; quest 4 passes it again, and quest 15 near the end.

Role: **early help** ([early-game-places](../../../docs/research/early-game-places.md), section 4). Its own ground is D2
and its people are friendly; the band D3 is the country round it, not the farm. A player arrives in main quest 3 with
one pick from Dralin, iron at best, 150 to 250 gold and no armour, on the way to a fight with three Unbound at the
reed hide by the weir.

What it gives then:
1. **A bed before the fight**: a cloth mat in the barn loft, free to travellers and plainly theirs (record give 0).
2. **Food for the road**: the wife cooks eel and saltrice and sells drink (give 1), at the farmhouse's cooking pot
   (give 4). She is a food seller, not a shop: a farm sells only what it makes, as Skyrim's farms do.
3. **A sale for work done by hand**: she buys fresh fish, which a player catches in the field ditches (give 3), as
   Skyrim's farmers buy wheat. It keeps paying on every return.
4. **Saltrice and greens to pick** (give 2), owned by the family: taking them is theft unless bought.
5. **The way to the fight, pointed out**: the hired hand, at the eel racks on the mound top, tells a player who asks
   about the road south that the strangers carrying jars pass at dusk toward Teel-Fen Weir's young tree, and points it
   out from the mound, with the reed bank where they turn off; the player walks on knowing where main quest 3's hide
   lies. The mound top is built to do this job: the tree must be in plain sight from where the hand stands (checked by
   `look <place> at <spot> --stand` at the build).
6. **One small find of its own**, as each Skyrim farm has one: an Alchemy skill book on the wife's kitchen shelf, worth a
   skill level at any band.

Not a second copy: Jal-Veesa has the market, the inn stall and the trainers; Teel-Fen Weir has the apothecary; Urvyn's
gives are the bed between them, the fish sale and the way to the hide.

## Its people and their days

Four people, by the record, designed as a household, not counted: the farmer (Dunmer-descended), his wife (Argonian, of
the weir-wardens' kin), their grown son who drives the cart, and a hired hand who sleeps in the barn loft. Their names,
race split and lines come from `place-people` and `talk-write` at the build.

- **The farmer**: in the flooded fields by day, at the house at dusk; bars the barn door at night (the record's
  `dangers` note).
- **The wife**: at the cooking pot and the porch from morning to evening, selling food; buys fish there.
- **The son**: away two days in five with the cart on the track east to Stormhold, home the others; his absence is a
  hook (below).
- **The hired hand**: at the eel racks and the ditches; sleeps in the barn loft beside the travellers' mat.

Who runs it: the household; no ruler's banner and no guard, as Skyrim's farms show (the call made in `runner.json` at
the build). The Xeech-Leel and the Toh-Reel-Ka here are written at the build (`place-design`, The state here).

## Ties

Existing ties only; no new person or tie is made here.
- `farm-m6-m64.saltrice-eels`: the family's saltrice and eels to Stormhold's buyers.
- `outpost-m6-m66.weir-catch-to-urvyn`: Teel-Fen's wardens bring the weir catch here for the carters.
- Main quests 3, 4 and 15 pass on road 342.

Hooks, for minor local quests not written until the owner asks: the barn's lodger seen by the Gandranen creek at dusk;
the drying Hist shoot that sap from Teel-Fen's tree might save; the son late back from Stormhold with the cart.

## Calls for the owner

None.

## Designed and not yet built

Everything on this page.
