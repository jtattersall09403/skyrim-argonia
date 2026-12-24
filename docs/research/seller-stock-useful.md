# Sellers' goods: of use to the player

What each seller of the drafted places offers, measured on 2026-12-09 by `python3 -m tools.places.stock.useful`. A seller falls short when fewer than three rows in four have a use to the player, or when the list is food and plain wares alone. The two that fall short are owed to Helstrom's agent (`newworld/places/helstrom/useful_owed.jsonl`); nobody restocked them here.

| Place | Seller | Rows of use | Beyond food | Verdict |
|---|---|---|---|---|
| helstrom | the market trader in Murkwood feathers | 21 of 21 | 20 | of use |
| helstrom | the Root-Folk smith at the market smithy | 28 of 29 | 28 | of use |
| helstrom | the sap and herb seller | 22 of 22 | 22 | of use |
| helstrom | the tree-minder and healer | 16 of 16 | 16 | of use |
| helstrom | the boatmen's lodge | 7 of 7 | 1 | of use |
| helstrom | the pilgrim guide's offering stand in the Xanmeer's Lamp Wal | 3 of 4 | 3 | of use |
| helstrom | the host of the Pilgrims' Rest | 5 of 5 | 1 | of use |
| helstrom | the scale-groomer at her hut | 7 of 7 | 7 | of use |
| helstrom | the hide-curer of the Hide House | 5 of 5 | 5 | of use |
| helstrom | the fletcher of the Feather Exchange | 5 of 5 | 5 | of use |
| helstrom | the fish-smoker of the Smokehouse | 5 of 5 | 0 | short: food and plain wares alone, of only minor use to the player |
| helstrom | the keeper of the Stew Pot | 7 of 7 | 0 | short: food and plain wares alone, of only minor use to the player |
| helstrom | the bone-needle carver of the Carvers' Hall | 5 of 5 | 5 | of use |
| helstrom | Ajum-Teel at the Balm House | 10 of 10 | 10 | of use |
| helstrom | the reed-mat weaver of the Weavers' Hall | 6 of 6 | 6 | of use |
| helstrom | the snare-maker of the Trappers' Hut | 5 of 5 | 2 | of use |
| jal-veesa | reed boats | 17 of 17 | 16 | of use |
| jal-veesa | a fish-smoker's stall by the fish racks on the lane to the j | 6 of 6 | 2 | of use |
| jal-veesa | the weir-warden's sheet | 3 of 3 | 3 | of use |
| outpost-m11-m63 | (no sellers) | | | |
| outpost-m13-m65 | the cook's stall of dried fish and lamp oil | 8 of 8 | 8 | of use |
| outpost-m6-m66 | Heem-Jasa | 7 of 7 | 7 | of use |
| tribal-camp-m2-m68 | (no sellers) | | | |

The seventh drafted place, the proving ground, is temporary and has no stock.

Armour for sale (a city or town offers light and heavy): Helstrom's smith sells light armour only (hide and leather) and no heavy armour, so Helstrom falls short. This is owed to Helstrom's agent, with its market.

## Reach: does each place's stock reach its band?

Measured on 2026-12-09 by `python3 -m tools.places.stock.spread`, against `reach.json` `traders.reach` and `security_reach`.

| Place | Band | Lists reach | Best store holding goods | Shortfall |
|---|---|---|---|---|
| helstrom | P5 (capital) | T3 | S3 (Adept), T3 | lists must reach T5 at three sellers; an S5 store of T5 goods is owed (both owed when this was measured; `python -m tools.places.stock.rules helstrom` says how it stands) |
| jal-veesa | P3 | T3 | S2, T2 | none |
| outpost-m11-m63 | P1 | no seller | S0, T1 | none |
| outpost-m13-m65 | P1 | T2 | S2, T2 | none |
| outpost-m6-m66 | P1 | T1 | none | none |
| tribal-camp-m2-m68 | P1 (hostile camp) | no seller | S3, T3 | none |
