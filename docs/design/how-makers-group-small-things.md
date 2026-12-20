# How Bethesda's and the mods' makers lay small things in groups (measured)

Data: 589 interior cells under out/places/bundles/src.* (Skyrim, Dragonborn, Whiterun/Dawnstar, Bruma, Cyrodiil mods, our Black Marsh sources), every non-marker, non-actor ref with bounds. Vanilla-only counts are given where they differ. Measured by `python -m tools.places.group_census <out dir>` (2026-12-20; it writes raw.json, every case, and groups.json). Units are game units; yaw in degrees; "table frame" = turned by the table's yaw, "plate frame" = by the plate's yaw. Caveats: a thing within 40 of a plate may belong to a neighbouring setting; the table is the smallest table whose rotated footprint (+8) holds the plate and whose top is within 40 of the plate (746 of 3001 plates found one; the rest stand on static counters, shelves, furniture meshes or tables with no "table/counter/desk" name). Tilt (pitch/roll) ignored. Several example cells are mod ship duplicates (01Ship); vanilla examples are given first.

## 1. Place setting (3001 plates, 589 cells; 816 plates vanilla; 746 on a found table)
Plates by id: BasicWoodenPlate01 870, BasicPlate01 404, GlazedPlate01 381, SilverPlate01 333, BasicPlate02 164, mod plates after.
Things within 40 of a plate: none 606 (20%), 1: 546, 2: 584, 3: 473, 4: 302, 5+: ~490. On found tables: 0: 82, 1: 154, 2: 174, 3: 161, 4: 83, 5+: 92. Medians 2 things.

What a setting is made of (share of plates having at least one of kind; per-plate count when present, median / p90):
| kind | plates with | count | dist from plate median (p10-p90) | dz median | n |
|---|---|---|---|---|---|
| plate (other plates) | 41% | 2 / 3 | 1.8 (0-24): mostly stacked | 0 | 2528 |
| cup/tankard/goblet | 35% | 1 / 3 | 29 (10-37) | 0 | 1596 |
| food item | 32% | 2 / 3 | 8.4 (2-36) | +3.6 | 1892 |
| jug/bottle/flagon | 15% | 1 / 2 | 31 (8-38) | 0 | 567 |
| bowl | 12% | 1 / 2 | 33 (5-39) | 0 | 511 |
| fork | 6.5% | 1 / 2 | 23 (10-34) | +1.8 | 244 |
| knife | 5% | 1 / 2 | 24 (9-36) | +1.0 | 169 |
| spoon/ladle | 1.6% | 1 / 3 | 21 (5-38) | +1.7 | 64 |
Commonest compositions (all plates): plate only 531; plate+cup 242; food only 241; cup+food 231; cup only 155; bowl+plate 118; food+jug 94; cup+food+jug 71. Table plates: cup+food 126, food 98, cup 96, food+jug 74, cup+food+jug 43, cup+food+fork+knife 14. Vanilla plates: food only 116, cup+food 111, cup 83, plate 74, cup+plate 49. Cutlery appears with few plates (knife 5%, fork 6.5%, spoon 1.6%): a full knife-fork-spoon setting is rare in the sources; where it exists it is mostly Cyrodiil mods (Bruma castle halls, CYR*) and Fort Sungard, Beitild's, Rustleif's, Black-Briar Meadery in vanilla.

Cutlery and cups are not at a fixed side of the plate: angle bins in the plate frame are spread nearly evenly (fork +x 99, -x 75, -y 46, +y 24; knife -x 65, +x 49, +y 29, -y 26; cups 385/475/404/332). Cups on tables stand 22-37 from the plate (median 29), cutlery 22-24, jugs 33, bowls 33. Offsets in table frame are symmetric about 0 (median x,y of cups, jugs, knives all within +-2 of 0), so the makers placed by hand around the plate with no fixed left/right rule. Turn: cutlery is turned in no consistent relation to the plate (median |turn| vs plate: fork 90, knife 89, spoon 76); about half of cups, bowls, jugs, cutlery sit within 10 degrees of a table axis (cup 52%, bowl 53%, knife 54%, fork 50%, jug 45%, food 45%); cups median |turn| 29 vs plate, bowls 28, jugs 34, food 46. The plate itself on a found table: median |yaw| off the table axis (mod 90) 23, p90 89: plates are turned freely, not squared.

Food on the plate: 706 plates (24%) carry food on top (1058 foods); 1 food 445 plates, 2: 195, 3: 54, 4+: 12. On-plate food: dist from centre median 5.7 (p10 1.5, p90 11.3), z above plate origin median +4.3 (p10 2.7, p90 7.8), turn vs plate median 34 (p10 0, p90 142: freely turned). Plate top (bounds z) is the test used: z between 0.3*top and top+12. Foods on plates, by count: FoodSalmonCooked01 103, FoodSlaughterfishCooked 73, FoodLeeksGrilled 66, FoodBread01B 51, FoodBread01A 45, FoodSweetroll 35, FoodCheeseWedge02 35, FoodBoiledCremeTreat 33, FoodCheeseWedge01 32, FoodPotatoesBaked 30, FoodApple02 27, FoodHoneyNutTreat 24, FoodHorkerMeatCooked 22, FoodCheeseWheel02B 22, FoodPie 16, FoodApple 16, FoodChickenCooked 12, FoodCarrot 11, FoodBeefCooked 10. Cooked/prepared dishes go on the plate; raw FoodPotato, FoodTomato, FoodMead and loose FoodBread01A (115) also stand beside a plate (near but not on) more often.
Cups/bowls/jugs/cutlery on the plate are the exception (cup 3.6%, bowl 3.5%, jug 5.5%, fork 25%, knife 20%, spoon 22% of their cases, z +2 to +5): cutlery sometimes lies across the plate.
Examples (vanilla, food on a plate on a table): WhiterunJorrvaskr (12 settings), WhiterunBanneredMare (11), Katariah01 (10), WhiterunHouseGrayMane (9), DawnstarQuicksilverMine (8). Cutlery: FortSungard05, DawnstarBeitildsHouse, DawnstarRustleifsHouse, RiftenBlackBriarMeadery.
Plate neighbours: 1012 plate pairs stand stacked (xy <6, other above): dz median 4.0 (p10 3.2, p90 8.0), xy offset median 1.3 (p90 3.5), turn median 0.2 (p90 132: a third are turned); 384 stand beside (>=12) at a median 30 away, dz 0.

## 2. Shelf runs (2239 boards of 3+ small things, 856 vanilla; 7765 neighbouring pairs; book-marker placeholders excluded)
A board = things whose origin z is within ~6 of each other and inside one shelf/cupboard/rack footprint; ordered along the long axis.
- items per board: median 4 (p10 3, p90 7, max 29).
- centre spacing between neighbours: median 13.1 (p10 2.3, p90 37.0); vanilla 14.2 (2.6-36.8).
- edge gap (centre spacing minus the neighbours' half-widths, on the run axis, rotated by the item's turn): median -1.9; overlapping (<0) 57%, touching 0-5 20%, small gap 5-15 13%, 15-40 8%, 40+ 2%. Per board median edge gap -1.1 (p10 -17.7, p90 +11). Boards with any gap of 40+: 6.5%. So makers lay things packed or nearly touching in a run, a visible gap is rare (about 10% of neighbour pairs >=15); the "overlap" is partly bounding-box overlap of tankards, bottles and bowls that nest.
- depth: front-back offset from the board centre median +0.2 (p10 -11, p90 +12): items sit on the centreline with a few units of scatter.
- turn: 45% of items sit within 8 degrees of a shelf axis (21% at 0 or 180: facing out or in); histogram of the turn off the nearest axis in 10 degree bins: 0-10: 49%, 10-20: 16%, 20-30: 14%, 30-40: 12.5%, 40-45: 8.5%. 70% of boards have at least one item turned more than 20 degrees off its nearest axis. Mugs, bottles and bowls are freely turned; books are placed by the book marker (DefaultBookShelfBookMarker, 4157 uses on boards, excluded here).
- by shelf type (boards, centre spacing median, edge gap median, items): CommonShelf01 405, 14.4, -1.9, 4; UpperShelf01 241, 8.2, -4.8, 4; Cupboard01 180, 16.2, -1.4, 4; DLC2DarkElfCupboard 170, 19.7, +1.4, 3; ALPAFurnShelf01 148, 16.8, 0.0, 4; NobleShelf01 60, 9.9, -3.0, 4.
- what stands on boards (counts): BasicTankard01 603, FoodWineBottle02 266, BasicWoodenBowl01 266, FoodMead 239, BasicWoodenPlate01 190, GlazedCup01 155, FoodWineAlto 154, FoodPotato 140, GlazedGoblet01 130, IngotIron 127, Gold001 125, MeadBarrel01 115, HayScatter01 106, CastIronPotSmall01 105, GlazedPlate01 98.
Examples (vanilla, most boards): Katariah01 (54), DawnstarSanctuary (34), NightcallerTemple01 (27), WhiterunJorrvaskrBasement (26), DawnstarMortarandPestle (22), DawnstarTheWhiteHall (22).

## 3. Stacks of like things (same base, xy within half its width, stacked 0.15-1.6 heights apart; 1856 pairs)
| class | pairs / cells | dz median (p10-p90) | dz / height | xy offset median (p90) | turn between layers median (p90), share >10 | examples |
|---|---|---|---|---|---|---|
| plate | 335 / 131 | 3.9 (3.2-6.8) | 0.53 | 1.3 (2.9) | 1.3 (172), 39% | WhiterunJorrvaskr, FortSungard05, DushnikhYalLonghouse, SolitudeRedWave |
| bowl | 146 / 90 | 5.3 (3.3-7.8) | 0.72 | 0.8 (3.7) | 4.8 (114), 42% | Katariah01, CrackedTuskKeep01, DLC2RRBulwark02 |
| food | 305 / 118 | 7.4 (1.0-30) | 0.38 | 6.2 (16) | 27 (122), 63% | apples, cheese wheels, bread, potatoes: heaps, 01Ship* |
| cup | 28 / 19 | 50 (4.7-90) | 0.92 | 15 (47) | 8 (150), 50% | tankard/cup rows on stacks of crates |
| jug/bottle | 40 / 19 | 11.5 (4.5-45) | 0.39 | 14.7 (15) | 43 (122), 83% | 01Ship* |
| basket | 8 / 6 | 71 (40-119) | 0.94 | 3.4 (41) | 0 (127), 38% | WhiterunBreezehome, Telvanniplayershome |
| sack | 2 / 2 | 7.9 | 0.8 | 5.8 | 105-165 | DwaSpSaKeAHO |
| knife/fork | 10 | 1-3 | 0.3 | 6 | 30-84 | Gerdur's House |
| book (not marker) | 211 / 14 | 44.7 | 0.72 | 0 | 0 (180), 28% | books in a stack have xy 0 offset, dz ~ their thickness |
Reading: plates stack with ~4 units per plate (about half the plate's bounds height: the rim and foot nest), almost on one axis (1.3 off), and a third are turned (rotation between layers anywhere 0-180, rest 0). Bowls nest the same way (5.3 per bowl). Food heaps (apples, cheese, potatoes) are looser: 6 units off axis, turned freely. Baskets and sacks are almost never stacked in the sources found (8 and 2 pairs): they stand singly or in clusters on the floor.

## Counts that decide how a tool should copy
- Plate settings in the sources are sparse and mixed, not a template: median 2 things within 40; the single most common vanilla pattern is a plate with its food on it and a cup near; knife-fork-spoon is the exception (<7%). A copy-the-makers tool should place food on plates (z +4.3, within ~6 of centre, one or two foods, turn free), cups ~29 away at any side, an occasional knife/fork ~23 away at any turn, and stack extra plates at +4 z, ~1 off axis.
- Shelf runs: 4 things per board, touching or overlapping to a small gap (median -2, 10% have a gap >=15), centred on the board front-back within +-12, yaw free for mugs/bottles, ~half aligned to the shelf.
