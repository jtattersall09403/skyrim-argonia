# Urvyn Farm (farm-m6-m64): state

- **What it is**: a family's saltrice and eel farm on a raised yard in flooded fields, on the road from Jal-Veesa to
  Hist-Deek Fen. Early help before main quest 3's fight. Design and reasons: [design.md](design.md).
- **Source**: Katlas Farm (Skyrim.esm as Tropical Skyrim leaves it), carried whole at one transform; rooms KatlasFarm (the
  house) and SolitudeStables (the barn). Pinned in `place.json`.
- **Added outdoors**: flooded paddies and crops, two eel racks, a loading spot, three ancestor stones with an ash pit and
  urns, a small sick Hist shoot behind them, the ways to the road, the cart track and the stones.
- **Rooms**: Nordic and fur pieces swapped, furniture authored by relation and placed by code; in the barn loft a free mat
  and the travellers' chest; in the house the food seller, the cooking pot and Song of the Alchemists.
- **People**: Galmis Urvyn, Weelasha (sells food, buys fish), Meesu Urvyn, Talzeel-Dal, each with a bed, a whole day and
  their talk written. No guard, no ruler, no sign.
- **Stock**: the satchel and the three end tables hold small things of the person who uses them. Weelasha's ten rows match
  what she says she sells.
- **Checks**: the built check is 26 of 26; `life` has one accepted finding.
- **Owed, on the build machine**: the four people's talk put into the scenes game file, a third point sound, and a stock row
  for each barrel, sack, basket and urn of ours in the barn, the house and the yard that has none
  (`python -m tools.places.stock.fill farm-m6-m64 --placed` lists and writes them; it reads game files).
- **Decisions**: no farm kit made for one farm; the son's cart days are not in his routine; the barn stands open to
  travellers at every hour.
- **Later, on the owner's word**: the minor local quests.
