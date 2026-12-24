# Urvyn Farm: the design

This page sets out what Urvyn Farm is to a player: how it is made, its part in a playthrough, what it holds and gives,
its people and their days, and what ties it to the rest of the world. The owner asked on
20 December 2026 (#131, item 42) that it be built whole, its minor local quests apart.

## Why it is made from a source place and not from a kit

Decided by the lead on 24 December 2026, the choice having been given to the lead by the owner ("I'm open to them being
custom built too if that approach works well. When we get to them, make an informed decision for me"). Katlas Farm
already has the house, the loft and the silo this farm needs, and none of our own kits has a farmhouse, a barn or a
silo. Building a farm kit for one farm of four people would cost far more than adapting this one.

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

A Dunmer-descended family's smallholding on a mound beside the road from Jal-Veesa south to Hist-Deek Fen, the
furthest of the Stormhold causeway farms. The Urvyns came out of Stormhold's Dunmer minority, the oldest and largest in
the province (quoted: `story/lore/stormhold.md:16`; `story/lore/extrapolation/gap-register.md` G2.2). The farmer
married an Argonian woman of the kin of Hist-Deek Fen's wardens. They cart saltrice and their own eels, with Hist-Deek Fen's gar and fungus remedies, east to Stormhold
(the record's `economy` and `history` notes; tie `farm-m6-m64.saltrice-eels`).

## Its part in a playthrough

Measured 2026-12-20 from the records' positions: danger band D3, strength D3, reach D2 (from a minor road), reward
D3; 244 m from Hist-Deek Fen, 294 m from Jal-Veesa, 621 m from Highwater, 633 m from Karsh-Naal Camp, 1.2 km from
Helstrom. Road 342, from Jal-Veesa to Hist-Deek Fen, runs 31 m from the farm. Main quest 3, The First Dream, sends the
player down that road; quest 4 passes it again, and quest 15 near the end.

Role: **early help** ([early-game-places](../../../docs/research/early-game-places.md), section 4). Its own ground is D2
and its people are friendly; the band D3 is the country round it, not the farm. A player arrives in main quest 3 with
one pick from Dralin, iron at best, 150 to 250 gold and no armour, on the way to a fight with three Unbound at the
hide in the hollow wooden beast over the rise from Hist-Deek Fen.

What the player lacks at that point: health to spend, food, coin, and any idea of where the hide is. Every give below
answers one of those, and each of the two interiors has its own.

**The barn** (open at every hour, no lock):
1. **A bed before the fight** (a service used): the cloth mat in the loft, free to any traveller (record give 0).
2. **The travellers' chest** (a thing got): the chest beside the mat, where people who sleep here leave what they can
   spare. It holds two potions of minor healing, a dozen iron arrows and a little bread, all
   free to take. It is filled once and never again.
3. **Where the hide is** (knowledge acted on): the hired hand works at the eel racks by day and sleeps in this loft. He
   has seen strangers with jars leave the road at dusk just short of Hist-Deek Fen and go over the rise to the great wooden beast. A player in main quest 3
   who asks him walks to the hide without searching for it.

**The house** (open by day, shut at night):
4. **Food for the road, and drink** (a service used): the Argonian wife sells what the farm makes: smoked eel, saltrice
   dishes, ash yams and home brew (give 1).
5. **A sale for work done by hand** (a service used): she buys fresh fish, which the player catches in the farm's own
   ditches (give 3). It pays again on every return, so there is a reason to come back.
6. **A cooking pot over a lit hearth** (a service used, give 4): the player cooks the farm's saltrice and eel into food
   that restores health and stamina.
7. **A level of Alchemy** (a thing got): "Song of the Alchemists", a skill book, in the kitchen. The wife does not mind
   it being read.

**The yard and the fields**:
8. **Saltrice, marshmerrow and hackle-lo to pick** (give 2): farm crops are free to pick here, as farm crops are in
   Skyrim. They are the ingredients the kitchen's pot and an alchemist's table need.
9. **Eels and small fish in the ditches** (give 3), to sell at the house.

Not a second copy: Jal-Veesa has the market, the inn stall and the trainers; Hist-Deek Fen has the fungus remedies; Urvyn's
gives are the free bed and the travellers' chest between them, the fish sale and the way to the hide.

## Its people and their days

Four people, one household and its hired hand, cast from the four beds the two buildings have and the work the farm
needs:

- **Galmis Urvyn**, the farmer (Dunmer, class colour): in the flooded fields by day, at the house at dusk; looks over
  the barn before he sleeps (the record's `dangers` note).
- **Weelasha**, his wife (Argonian, kin of Hist-Deek Fen's wardens; class service): at the cooking pot and the porch from
  morning to evening, selling food and buying fish.
- **Meesu Urvyn**, their grown son (Argonian, as his mother; class colour): loads and drives the cart.
- **Talzeel-Dal**, the hired hand (Argonian; class gameplay, since he can say where the hide is): at the eel racks and
  the ditches; sleeps in the barn loft beside the travellers' mat.

Their general lines are written when the place is finalised.

Who runs it: the household; no ruler's banner, no sign and no guard, as Skyrim's farms show (`runner.json`). Neither the
Xeech-Leel nor the Toh-Reel-Ka has anyone here; the reasons are in the place's record.

## Ties

Existing ties only; no new person or tie is made here.
- `farm-m6-m64.saltrice-eels`: the family's saltrice and eels to Stormhold's buyers.
- `outpost-m6-m66.weir-catch-to-urvyn`: Paa-shei of Hist-Deek Fen sends her spare gar and Heem-Jasa's fungus remedies here for the carters.
- Main quests 3, 4 and 15 pass on road 342.

Hooks, for minor local quests not written until the owner asks: the barn's lodger seen by the Gandranen creek at dusk;
the drying Hist shoot that sap from Hist-Deek Fen's tree might save; the son late back from Stormhold with the cart.

## Calls for the owner

None.

## As built

The whole of the page is built, but for three things: the quest lines and the household's general talk, written later;
the son's two days in five away with the cart, since his day here is the same every day; and the hooks above, which wait
for the owner's word. The rooms' furniture was authored by what it stands beside and posed by the placing code.
