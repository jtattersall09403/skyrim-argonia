# Skyrim's traps, moving pieces and dungeon layouts, measured

Measured from the game's own files on the build machine for the dungeon guide (issue 166): Skyrim.esm, Update.esm, Dawnguard.esm, HearthFires.esm and Dragonborn.esm, with the vanilla script sources read for behaviour. The game was not started. The page adds to three older ones and repeats none of their numbers: [167 dungeons measured](../skyrim-dungeons-measured.md), [moving things](../../skyrim/moving-things.md), and the puzzle mechanics page on the other dungeon branch.

Every table is written by `python -m tools.dungeon_measure.page <section>` from an index that `python -m tools.dungeon_measure.index vanilla` makes in about 16 seconds. "Not readable" marks what no file answers. Distances are in metres, at 70 game units to the metre.

The sections are in the order they were asked for, so section 4 comes first.

## 4. Twenty-seven dungeons walked, and how many rooms the small ones have

### What was found

- The owner remembered that almost no wreck, mine or small cave has only one or two rooms. The files agree, with exceptions. Two of the five ship insides, three of the 24 mines and nine of the 73 caves have one or two rooms by this count, but nearly all of those have two or more passages as well, and only one (Sleeping Tree Camp) has no more than two spaces in all. The tables below give every one.
- Most wrecks have no inside at all. Of the eight places the game marks as shipwrecks, two have a door to an inside (Brinehammer and the Icerunner). The other six are open hulls that the player walks through under the sky.
- A small vanilla cave is a string of about seven rooms and five passages. A mine is five rooms and five passages, only two of them big.

<!-- table:back -->
Of the 26 walks that end at a marked boss or boss chest, 13 have a way out less than half as long as the way in, and in 12 the shortest way out is by another door than the one the player came in by.
<!-- /table -->

### How the walks were made

The 27 dungeons are the best remembered of each kind; the choice is by judgement and the rest is measured. The whole of each walk, step by step, is in [skyrim-measured-walks.md](skyrim-measured-walks.md).

- **The order.** A program starts at the front door and spreads over the walking mesh, always to the nearest floor it has not reached. A shut gate, bridge, bar or hidden wall stops it until it has reached the lever, chain, plate, pedestal or key that the records link to that barrier. Falls go down only. Each room is listed by the distance walked when the player first can reach it, one cell at a time. The order is therefore the order in which a player who takes the nearest way meets the rooms.
- **A room** is a wide part of the floor with a narrower neck on every side of it, at least 3.4 m wide and 15 m2. Anything narrower is a passage. A big room is at least 5 m wide and 40 m2. The walking mesh stops short of the walls, so real rooms are a little wider than these figures. The count splits a large cavern where it narrows, so for caverns the big rooms are the fairer number.
- **A second count** is given beside it: the room markers that the level designers placed for the engine to hide what is out of sight. They cover only the cells where the designers used them.
- **Asleep, seated, on patrol, in ambush** are read from each creature's own record: its script, its linked bed, seat, niche or coffin, its linked patrol points. The distance after "woken" is from the creature to the edge of the volume that wakes it.
- **The way out** is the shortest way from the last boss or boss chest to any outside door once every gate is open.

What the walks do not show: a barrier that is moved by a quest stage or by a script with its own logic has no link to follow, so the program opens it when nothing else is left. Loot in unmarked chests and on shelves is not listed. Where the walking mesh breaks, the program steps over the shortest gap.

### The 27 walks side by side

<!-- table:walks -->
| Dungeon | Kind | Cells | Rooms (big) | Passages | Living foes | In ambush / asleep / on patrol | Triggers / traps with none | Levers, chains, buttons | Locks | Last boss or boss chest, m in | Shortest way out from it, m |
|---|---|---|---|---|---|---|---|---|---|---|---|
| White River Watch | cave | 1 | 5 (1) | 6 | 10 | 0 / 0 / 2 | 0 / 0 | 1 | 0 | none marked | none marked |
| Broken Oar Grotto | cave | 1 | 27 (20) | 29 | 18 | 0 / 2 / 8 | 0 / 14 | 4 | 0 | 329 | 329 |
| Swindler's Den | cave | 1 | 16 (8) | 12 | 29 | 0 / 0 / 16 | 0 / 2 | 0 | 0 | 402 | 402 |
| Embershard Mine | mine | 1 | 14 (10) | 9 | 8 | 0 / 0 / 1 | 1 / 2 | 2 | 0 | 352 | 154, another door |
| Halted Stream Camp | mine | 1 | 4 (2) | 7 | 4 | 0 / 0 / 0 | 3 / 16 | 0 | 0 | 121 | 51, another door |
| Soljund's Sinkhole | mine | 1 | 12 (8) | 12 | 11 | 2 / 0 / 4 | 2 / 20 | 3 | 0 | 325 | 165 |
| Bleak Falls Barrow | Nordic ruin | 2 | 62 (32) | 40 | 32 | 19 / 0 / 6 | 3 / 59 | 6 | 0 | 1818 | 180, another door |
| Dustman's Cairn | Nordic ruin | 2 | 53 (32) | 32 | 80 | 49 / 0 / 1 | 12 / 4 | 5 | 1 | 1180 | 173 |
| Ustengrav | Nordic ruin | 2 | 65 (40) | 30 | 35 | 7 / 0 / 16 | 2 / 89 | 11 | 0 | 1300 | 345 |
| Alftand | Dwemer ruin | 3 | 69 (37) | 52 | 39 | 12 / 0 / 14 | 7 / 112 | 3 | 0 | 1297 | 786, another door |
| Mzinchaleft | Dwemer ruin | 3 | 64 (37) | 53 | 38 | 10 / 0 / 5 | 2 / 1 | 9 | 1 | 1503 | 18, another door |
| Kagrenzel | Dwemer ruin | 1 | 20 (10) | 5 | 6 | 3 / 0 / 3 | 3 / 1 | 0 | 0 | 370 | 416, another door |
| Shimmermist Cave | Falmer hive | 2 | 28 (11) | 28 | 11 | 1 / 0 / 4 | 1 / 0 | 0 | 0 | 651 | 651 |
| Chillwind Depths | Falmer hive | 1 | 20 (8) | 25 | 27 | 13 / 0 / 4 | 1 / 0 | 0 | 0 | 523 | 60 |
| Gloomreach | Falmer hive | 2 | 30 (13) | 29 | 16 | 0 / 0 / 7 | 1 / 0 | 0 | 0 | 544 | 549 |
| Fellglow Keep | fort | 3 | 29 (15) | 26 | 42 | 16 / 1 / 3 | 1 / 2 | 7 | 9 | 571 | 41, another door |
| Faldar's Tooth | fort | 1 | 32 (20) | 22 | 18 | 0 / 1 / 3 | 7 / 22 | 5 | 5 | 241 | 239, another door |
| Fort Greymoor | fort | 2 | 16 (11) | 18 | 0 | 0 / 0 / 0 | 1 / 12 | 0 | 0 | 130 | 22, another door |
| Brinehammer | wreck | 1 | 2 (1) | 2 | 4 | 0 / 0 / 0 | 0 / 0 | 0 | 0 | 48 | 15, another door |
| Dainty Sload | ship | 1 | 6 (1) | 7 | 5 | 3 / 0 / 0 | 0 / 0 | 0 | 0 | 159 | 159 |
| Icerunner | wreck | 1 | 5 (0) | 7 | 7 | 3 / 0 / 1 | 0 / 0 | 0 | 0 | 115 | 108 |
| Movarth's Lair | vampire lair | 1 | 17 (8) | 16 | 11 | 0 / 0 / 6 | 0 / 0 | 0 | 0 | 326 | 326 |
| Bloodlet Throne | vampire lair | 1 | 22 (14) | 15 | 16 | 2 / 5 / 2 | 1 / 7 | 3 | 1 | 634 | 124 |
| Haemar's Shame | vampire lair | 2 | 25 (13) | 21 | 13 | 0 / 2 / 6 | 1 / 0 | 1 | 0 | 668 | 28, another door |
| Nchardak | Dragonborn | 4 | 54 (32) | 41 | 30 | 29 / 0 / 0 | 6 / 37 | 5 | 0 | 235 | 235 |
| White Ridge Barrow | Dragonborn | 2 | 41 (20) | 26 | 36 | 2 / 0 / 7 | 0 / 17 | 5 | 3 | 696 | 278, another door |
| Frossel | Dragonborn | 1 | 21 (14) | 13 | 19 | 5 / 0 / 5 | 1 / 0 | 0 | 0 | 451 | 336 |
<!-- /table -->

### How many rooms each kind has

Every interior in the game and its three add-ons whose location carries a dungeon keyword is counted, with the settlement mines and the ships, which carry none.

<!-- table:kinds -->
| Kind | Counted | Middle count of rooms | Middle count of big rooms | Middle count of passages | One or two rooms | One or two spaces in all, passages too | One cell only |
|---|---|---|---|---|---|---|---|
| wreck or ship | 5 | 5 | 1 | 7 | 2 | 0 | 5 |
| mine | 24 | 5 | 2 | 5 | 3 | 0 | 24 |
| cave | 73 | 7 | 3 | 5 | 9 | 1 | 64 |
| Falmer hive | 11 | 27 | 11 | 23 | 0 | 0 | 5 |
| vampire lair | 10 | 19.5 | 10.5 | 15.5 | 1 | 0 | 7 |
| fort | 26 | 16 | 10.5 | 11.5 | 0 | 0 | 9 |
| Nordic ruin | 43 | 27 | 15 | 21 | 0 | 0 | 19 |
| Dwemer ruin | 15 | 64 | 37 | 40 | 0 | 0 | 5 |
| other | 17 | 20 | 12 | 15 | 3 | 3 | 11 |
<!-- /table -->

Caves that are outdoor worlds of their own have no interior cell, and are not counted: Moss Mother Cavern, Bloated Man's Grotto, Eldergleam Sanctuary, Shadowgreen Cavern, Fallowstone Cave, Darkwater, Brinewater Grotto, Southfringe, Blind Cliff Cave, Ancestor Glade and Darkfall Passage.

#### Ships and wrecks with an inside

<!-- table:wrecks -->
| Place | Cells | Rooms | of them big | Passages | Floor, m2 | Room markers | Foes | Triggers and traps | Ore veins |
|---|---|---|---|---|---|---|---|---|---|
| Brinehammer | 1 | 2 | 1 | 2 | 243 | 0 | 4 | 0 | 0 |
| Red Wave | 1 | 2 | 0 | 2 | 269 | 0 | 1 | 0 | 0 |
| The Icerunner | 1 | 5 | 0 | 7 | 349 | 6 | 7 | 0 | 0 |
| Dainty Sload | 1 | 6 | 1 | 7 | 506 | 0 | 5 | 0 | 0 |
| The Katariah | 1 | 11 | 3 | 8 | 937 | 14 | 14 | 0 | 0 |
<!-- /table -->

#### The eight places marked as shipwrecks, read outdoors

The count covers the outdoor cells that belong to each location, so a creature near the wreck counts as well as one in it.

<!-- table:outdoor wrecks -->
| Wreck | Hull pieces | Loose boards | Living people or creatures | Chests | Doors to an inside |
|---|---|---|---|---|---|
| Brinehammer | 1 | 44 | 3 | 3 | 3 |
| Orphan's Tear | 2 | 29 | 3 | 2 | 0 |
| Icerunner | 1 | 0 | 4 | 4 | 1 |
| Pride of Tel Vos | 2 | 99 | 4 | 3 | 0 |
| Hela's Folly | 2 | 43 | 1 | 2 | 0 |
| Pilgrim's Trench | 4 | 28 | 1 | 1 | 0 |
| Winter War | 2 | 21 | 4 | 3 | 0 |
| Strident Squall | 1 | 0 | 5 | 3 | 0 |
<!-- /table -->

#### Mines

<!-- table:mines -->
| Place | Cells | Rooms | of them big | Passages | Floor, m2 | Room markers | Foes | Triggers and traps | Ore veins |
|---|---|---|---|---|---|---|---|---|---|
| Lost Prospect Mine | 1 | 0 | 0 | 3 | 205 | 11 | 0 | 10 | 3 |
| Goldenrock Mine | 1 | 2 | 1 | 1 | 336 | 0 | 0 | 0 | 4 |
| Rockwallow Mine | 1 | 2 | 2 | 4 | 465 | 0 | 1 | 0 | 4 |
| Bilegulch Mine | 1 | 3 | 3 | 2 | 429 | 6 | 1 | 0 | 9 |
| Broken Tusk Mine | 1 | 3 | 2 | 5 | 254 | 0 | 4 | 0 | 3 |
| Steamscorch Mine | 1 | 3 | 2 | 5 | 970 | 0 | 1 | 0 | 7 |
| Redbelly Mine | 1 | 4 | 1 | 2 | 459 | 0 | 6 | 0 | 3 |
| Fenn's Gulch Mine | 1 | 4 | 1 | 3 | 331 | 0 | 0 | 0 | 1 |
| Sanuarach Mine | 1 | 4 | 3 | 5 | 668 | 0 | 4 | 0 | 7 |
| Iron-Breaker Mine | 1 | 5 | 2 | 1 | 594 | 0 | 3 | 0 | 6 |
| Northwind Mine | 1 | 5 | 0 | 2 | 478 | 4 | 3 | 12 | 3 |
| Whistling Mine | 1 | 5 | 3 | 2 | 498 | 0 | 0 | 33 | 2 |
| Mor Khazgur Mine | 1 | 5 | 0 | 5 | 478 | 4 | 2 | 0 | 7 |
| Dushnikh Mine | 1 | 5 | 1 | 6 | 432 | 3 | 4 | 0 | 7 |
| Obscured Passage | 1 | 5 | 1 | 6 | 612 | 0 | 4 | 0 | 0 |
| Left Hand Mine | 1 | 6 | 3 | 2 | 488 | 7 | 0 | 0 | 5 |
| Kolskeggr Mine | 1 | 6 | 2 | 6 | 1089 | 10 | 5 | 1 | 17 |
| Quicksilver Mine | 1 | 7 | 0 | 3 | 640 | 0 | 3 | 0 | 5 |
| Gloombound Mine | 1 | 9 | 2 | 5 | 467 | 0 | 4 | 22 | 22 |
| Cidhna Mine | 1 | 12 | 6 | 11 | 1426 | 0 | 10 | 0 | 6 |
| Soljund's Sinkhole | 1 | 12 | 8 | 12 | 1915 | 18 | 11 | 40 | 5 |
| Embershard Mine | 1 | 14 | 10 | 9 | 2103 | 6 | 8 | 9 | 8 |
| Markarth Ruins | 1 | 17 | 8 | 11 | 2539 | 22 | 5 | 0 | 0 |
| Damphall Mine | 1 | 20 | 9 | 19 | 2744 | 22 | 16 | 14 | 3 |
<!-- /table -->

#### Caves

Some of these are mines or tombs by what is in them (Halted Stream Camp has 17 ore veins, Knifepoint Ridge 25, Ansilvund is built of Nordic pieces); the kind is the one the game's location keyword gives.

<!-- table:caves -->
| Place | Cells | Rooms | of them big | Passages | Floor, m2 | Room markers | Foes | Triggers and traps | Ore veins |
|---|---|---|---|---|---|---|---|---|---|
| Sleeping Tree Camp | 1 | 1 | 1 | 1 | 137 | 0 | 1 | 0 | 1 |
| Boulderfall Cave | 1 | 1 | 1 | 2 | 146 | 0 | 1 | 3 | 1 |
| Bruca's Leap Redoubt | 1 | 1 | 0 | 3 | 176 | 0 | 2 | 1 | 0 |
| Graywinter Watch | 1 | 2 | 2 | 1 | 499 | 0 | 3 | 0 | 0 |
| Headwaters of Harstrad | 1 | 2 | 2 | 1 | 192 | 0 | 0 | 0 | 0 |
| Hoarfrost Grotto | 1 | 2 | 2 | 1 | 605 | 0 | 4 | 0 | 0 |
| Bronze Water Cave | 1 | 2 | 1 | 2 | 195 | 0 | 2 | 0 | 0 |
| Septimus Signus's Outpost | 1 | 2 | 2 | 2 | 283 | 0 | 0 | 0 | 0 |
| Honeystrand Grove | 1 | 2 | 2 | 3 | 356 | 0 | 1 | 0 | 0 |
| Brood Cavern | 1 | 3 | 1 | 0 | 619 | 0 | 3 | 0 | 2 |
| Glacial Cave | 1 | 3 | 1 | 2 | 538 | 0 | 3 | 0 | 1 |
| Robber's Gorge | 1 | 3 | 2 | 2 | 267 | 0 | 0 | 0 | 0 |
| Silent Moons Camp | 1 | 3 | 2 | 2 | 314 | 7 | 3 | 0 | 0 |
| Guldun Rock | 1 | 3 | 1 | 3 | 436 | 0 | 0 | 0 | 0 |
| Rebel's Cairn | 1 | 3 | 3 | 4 | 1301 | 4 | 1 | 1 | 1 |
| Pinepeak Cavern | 1 | 4 | 2 | 0 | 470 | 0 | 1 | 0 | 1 |
| Hrodulf's House | 1 | 4 | 0 | 3 | 236 | 0 | 2 | 0 | 0 |
| Cragslane Cavern | 1 | 4 | 3 | 4 | 677 | 5 | 9 | 1 | 0 |
| Dead Crone Rock | 1 | 4 | 1 | 4 | 589 | 17 | 3 | 3 | 0 |
| Hag Rock Redoubt | 1 | 4 | 2 | 4 | 565 | 12 | 4 | 6 | 0 |
| Shrouded Grove | 1 | 4 | 3 | 4 | 592 | 0 | 3 | 0 | 0 |
| Halted Stream Camp | 1 | 4 | 2 | 7 | 560 | 5 | 4 | 27 | 17 |
| Hrothmund's Barrow | 1 | 5 | 3 | 2 | 915 | 0 | 0 | 0 | 2 |
| Mossy Glen Cave | 1 | 5 | 2 | 2 | 1192 | 0 | 1 | 0 | 0 |
| Reeking Cave | 1 | 5 | 2 | 2 | 353 | 0 | 1 | 0 | 0 |
| Redoran's Retreat | 1 | 5 | 3 | 3 | 594 | 5 | 4 | 1 | 0 |
| Cracked Tusk Keep | 2 | 5 | 1 | 4 | 435 | 9 | 3 | 33 | 0 |
| Crystaldrift Cave | 1 | 5 | 2 | 5 | 535 | 0 | 4 | 0 | 2 |
| Serpent's Bluff Redoubt | 1 | 5 | 2 | 5 | 594 | 15 | 4 | 15 | 0 |
| White River Watch | 1 | 5 | 1 | 6 | 565 | 7 | 10 | 0 | 1 |
| Stony Creek Cave | 1 | 5 | 2 | 8 | 797 | 7 | 5 | 19 | 2 |
| Cold Rock Pass | 1 | 6 | 5 | 2 | 1369 | 0 | 1 | 0 | 3 |
| Rimerock Burrow | 1 | 6 | 3 | 3 | 686 | 5 | 2 | 0 | 0 |
| Bleakcoast Cave | 1 | 6 | 4 | 5 | 1010 | 12 | 4 | 0 | 0 |
| Altar of Thrond | 1 | 6 | 3 | 8 | 808 | 5 | 3 | 0 | 4 |
| Forgotten Vale Cave | 1 | 7 | 2 | 3 | 633 | 0 | 5 | 0 | 0 |
| Orotheim | 1 | 7 | 4 | 6 | 1151 | 5 | 5 | 0 | 0 |
| Ravenscar Hollow | 1 | 9 | 5 | 2 | 1738 | 0 | 4 | 0 | 2 |
| Bonechill Passage | 1 | 9 | 1 | 5 | 548 | 3 | 2 | 0 | 0 |
| Broken Helm Hollow | 1 | 9 | 3 | 5 | 592 | 4 | 3 | 2 | 2 |
| Druadach Redoubt | 1 | 9 | 5 | 5 | 1315 | 0 | 5 | 1 | 3 |
| Clearspring Tarn | 1 | 9 | 2 | 7 | 768 | 0 | 1 | 5 | 1 |
| Steepfall Burrow | 1 | 9 | 3 | 11 | 1169 | 6 | 5 | 0 | 1 |
| Knifepoint Ridge | 1 | 10 | 5 | 11 | 1333 | 14 | 6 | 18 | 25 |
| Greywater Grotto | 1 | 11 | 10 | 2 | 2716 | 0 | 3 | 0 | 3 |
| Sharpslope Cave | 1 | 11 | 4 | 8 | 1406 | 6 | 5 | 0 | 0 |
| Sunderstone Gorge | 1 | 12 | 4 | 10 | 1522 | 20 | 13 | 97 | 4 |
| Deepwood Redoubt | 1 | 12 | 3 | 11 | 774 | 10 | 7 | 19 | 0 |
| Cragwallow Slope | 1 | 13 | 7 | 13 | 1862 | 23 | 10 | 0 | 1 |
| Darkfall Grotto | 1 | 16 | 13 | 6 | 5820 | 0 | 4 | 0 | 0 |
| Colcinder Cave | 1 | 16 | 11 | 8 | 2138 | 5 | 4 | 1 | 3 |
| Swindler's Den | 1 | 16 | 8 | 12 | 1970 | 40 | 29 | 2 | 1 |
| Snapleg Cave | 1 | 16 | 9 | 16 | 1964 | 31 | 17 | 2 | 0 |
| Nightingale Hall | 1 | 17 | 9 | 13 | 1767 | 20 | 0 | 0 | 0 |
| Cronvangr Hall | 2 | 17 | 7 | 15 | 2310 | 19 | 23 | 1 | 2 |
| Uttering Hills Camp | 1 | 18 | 5 | 10 | 1249 | 14 | 17 | 0 | 1 |
| Frossel | 1 | 21 | 14 | 13 | 3297 | 20 | 19 | 2 | 5 |
| Darkshade Copse | 1 | 21 | 9 | 14 | 2189 | 15 | 5 | 1 | 3 |
| Hob's Fall Cave | 1 | 21 | 8 | 14 | 2565 | 28 | 17 | 4 | 0 |
| Ruunvald Excavation | 2 | 22 | 17 | 25 | 4105 | 39 | 19 | 26 | 4 |
| Glenmoril Coven | 1 | 24 | 9 | 16 | 2100 | 23 | 14 | 0 | 1 |
| Harmugstahl | 1 | 25 | 10 | 15 | 3129 | 23 | 12 | 0 | 1 |
| Bristleback Cave | 1 | 27 | 11 | 24 | 4064 | 10 | 51 | 0 | 0 |
| Broken Oar Grotto | 1 | 27 | 20 | 29 | 8210 | 12 | 18 | 14 | 4 |
| Dead Drop Falls | 2 | 28 | 11 | 25 | 3447 | 0 | 0 | 23 | 4 |
| Darkfall Cave | 1 | 30 | 15 | 23 | 7215 | 19 | 12 | 17 | 2 |
| Yngvild | 2 | 30 | 14 | 23 | 3240 | 27 | 18 | 1 | 0 |
| Lost Knife Hideout | 2 | 33 | 21 | 25 | 9092 | 10 | 22 | 14 | 6 |
| Twilight Sepulcher | 2 | 34 | 24 | 16 | 6279 | 23 | 5 | 73 | 0 |
| Benkongerike | 2 | 37 | 15 | 31 | 4967 | 30 | 24 | 6 | 7 |
| Brittleshin Pass | 1 | 39 | 20 | 23 | 5854 | 8 | 6 | 4 | 2 |
| Glacial Crevice | 1 | 45 | 28 | 33 | 11489 | 0 | 18 | 5 | 0 |
| Ansilvund | 2 | 53 | 24 | 44 | 5528 | 33 | 52 | 135 | 2 |
<!-- /table -->

## 8. Stealth: what the game's records say about being seen and heard

### The settings

Every setting on sneaking, detection, stealth in combat and searching that has a record. Only Skyrim.esm writes them: Update.esm and the add-ons change none.

<!-- table:settings -->
| Setting | Value | Plugin that wins |
|---|---|---|
| fCombatDamageBonusSneakingMult | 2.0 | Skyrim.esm |
| fCombatDetectionDialogueIdleMaxElapsedTime | 25.0 | Skyrim.esm |
| fCombatDetectionDialogueIdleMinElapsedTime | 10.0 | Skyrim.esm |
| fCombatSneak1HAxeMult | 3.0 | Skyrim.esm |
| fCombatSneak1HDaggerMult | 3.0 | Skyrim.esm |
| fCombatSneak1HMaceMult | 3.0 | Skyrim.esm |
| fCombatSneak1HSwordMult | 3.0 | Skyrim.esm |
| fCombatSneak2HAxeMult | 2.0 | Skyrim.esm |
| fCombatSneak2HSwordMult | 2.0 | Skyrim.esm |
| fCombatSneakAttackBonusMult | 100.0 | Skyrim.esm |
| fCombatSneakHandMult | 2.0 | Skyrim.esm |
| fCombatStealthPointDrainMult | 3.0 | Skyrim.esm |
| fCombatStealthPointRegenAttackedWaitTime | 15.0 | Skyrim.esm |
| fCombatStealthPointRegenDetectedEventWaitTime | 10.0 | Skyrim.esm |
| fCombatStealthPointRegenMin | 5.0 | Skyrim.esm |
| fCombatStealthPointRegenMult | 0.2 | Skyrim.esm |
| fDamageSneakAttackMult | 1.0 | Skyrim.esm |
| fDetectionSneakLightMod | 15.0 | Skyrim.esm |
| fPlayerDetectActorValue | -30.0 | Skyrim.esm |
| fPlayerDetectionSneakBase | 10.0 | Skyrim.esm |
| fPlayerDetectionSneakMult | 0.4 | Skyrim.esm |
| fSkillUsageSneakPerSecond | 0.625 | Skyrim.esm |
| fSneakActionMult | 2.0 | Skyrim.esm |
| fSneakAlertMod | 0.0 | Skyrim.esm |
| fSneakAmbushNonTargetMod | 0.0 | Skyrim.esm |
| fSneakAttackSkillUsageMelee | 30.0 | Skyrim.esm |
| fSneakBaseValue | -15.0 | Skyrim.esm |
| fSneakExteriorDistanceMult | 2.1 | Skyrim.esm |
| fSneakFlyingDistanceMult | 3.0 | Skyrim.esm |
| fSneakLightExteriorMult | 0.5 | Skyrim.esm |
| fSneakLightMult | 0.33 | Skyrim.esm |
| fSneakMaxDistance | 2500.0 | Skyrim.esm |
| fSneakPerceptionSkillMax | 100.0 | Skyrim.esm |
| fSneakPerceptionSkillMin | 0.0 | Skyrim.esm |
| fSneakRunningMult | 2.0 | Skyrim.esm |
| fSneakSkillMult | 0.5 | Skyrim.esm |
| fSneakSleepBonus | -0.0 | Skyrim.esm |
| fSneakSleepMod | 0.0 | Skyrim.esm |
| fSneakSoundLosMult | 0.3 | Skyrim.esm |
| fSneakSoundsMult | 1.0 | Skyrim.esm |
| iCombatStealthPointDetectionThreshold | 25 | Skyrim.esm |
| iSoundLevelSilent | 10 | Skyrim.esm |
<!-- /table -->

By their names alone: `fSneakSkillMult` weighs the player's skill; `fSneakLightMult` and `fSneakLightExteriorMult` weigh the light, indoors and out; `fSneakSoundsMult` and `fSneakSoundLosMult` weigh noise, the second when a wall is in the way; `fSneakRunningMult` weighs running; `fSneakMaxDistance` is the furthest a creature notices from (2,500 units, 35.7 m), and `fSneakExteriorDistanceMult` stretches distance outdoors. The formula that joins them is in the program and is not readable from the files.

<!-- table:exe settings -->
100 settings on detection, stealth and searching stand by their names in SkyrimSE.exe and in no record. Their values are not readable from the files: `fCombatDetectionDialogueMaxElapsedTime`, `fCombatDetectionDialogueMinElapsedTime`, `fCombatDetectionFleeingLostRemoveTime`, `fCombatDetectionLostCheckNoticedDistance`, `fCombatDetectionLostRemoveDistance`, `fCombatDetectionLostRemoveDistanceTime`, `fCombatDetectionLostRemoveTime`, `fCombatDetectionLostTimeLimit`, `fCombatDetectionLowDetectionDistance`, `fCombatDetectionLowPriorityDistance`, `fCombatDetectionNoticedDistanceLimit`, `fCombatDetectionNoticedTimeLimit`, `fCombatDetectionVeryLowPriorityDistance`, `fCombatSearchAreaUpdateTime`, `fCombatSearchCenterRadius`, `fCombatSearchCheckDestinationDistanceMax`, `fCombatSearchCheckDestinationDistanceMid`, `fCombatSearchCheckDestinationDistanceMin`, `fCombatSearchCheckDestinationTime`, `fCombatSearchDoorDistance`, `fCombatSearchDoorDistanceLow`, `fCombatSearchDoorSearchRadius`, `fCombatSearchExteriorRadiusMax`, `fCombatSearchExteriorRadiusMin`, `fCombatSearchIgnoreLocationRadius`, `fCombatSearchInteriorRadiusMax`, `fCombatSearchInteriorRadiusMin`, `fCombatSearchInvestigateTime`, `fCombatSearchLocationCheckDistance`, `fCombatSearchLocationCheckTime`, `fCombatSearchLocationInitialCheckTime`, `fCombatSearchLocationInvestigateDistance`, `fCombatSearchLocationRadius`, `fCombatSearchLookTime`, `fCombatSearchRadiusBufferDistance`, `fCombatSearchRadiusMemberDistance`, `fCombatSearchSightRadius`, `fCombatSearchStartWaitTime`, `fCombatSearchUpdateTime`, `fCombatSearchWanderDistance`, `fCombatSneakBowMult`, `fCombatSneakCrossbowMult`, `fCombatSneakStaffMult`, `fCombatStealthPointAttackedMaxValue`, `fCombatStealthPointDetectedEventMaxValue`, `fCombatStealthPointMax`, `fCombatStealthPointRegenAlertWaitTime`, `fCombatStealthPointRegenLostWaitTime`, `fDetectEventDistanceNPC`, `fDetectEventDistancePlayer`, `fDetectEventDistanceVeryLoudMult`, `fDetectEventSneakDistanceVeryLoud`, `fDetectProjectileDistanceNPC`, `fDetectProjectileDistancePlayer`, `fDetectionActionTimer`, `fDetectionCombatNonTargetDistanceMult`, `fDetectionCommentTimer`, `fDetectionEventExpireTime`, `fDetectionLOSDistanceAngle`, `fDetectionLOSDistanceMultExterior`, `fDetectionLOSDistanceMultInterior`, `fDetectionLargeActorSizeMult`, `fDetectionNightEyeBonus`, `fDetectionStateExpireTime`, `fDetectionUpdateTimeMax`, `fDetectionUpdateTimeMaxComplex`, `fDetectionUpdateTimeMin`, `fDetectionUpdateTimeMinComplex`, `fDetectionViewCone`, `fObjectWeightPickupDetectionMult`, `fSkillUsageSneakHidden`, `fSneakAmbushTargetMod`, `fSneakAttackSkillUsageRanged`, `fSneakCombatMod`, `fSneakDetectionSizeLarge`, `fSneakDetectionSizeNormal`, `fSneakDetectionSizeSmall`, `fSneakDetectionSizeVeryLarge`, `fSneakDistanceAttenuationExponent`, `fSneakEquippedWeightBase`, `fSneakEquippedWeightMult`, `fSneakLightMoveMult`, `fSneakLightRunMult`, `fSneakNoticeMin`, `fSneakSizeBase`, `fSneakStealthBoyMult`, `fSpellCastingDetectionHitActorMod`, `fSpellCastingDetectionMod`, `fTargetSearchRadius`, `iCombatSearchDoorFailureMax`, `iCombatStealthPointSneakDetectionThreshold`, `iDetectEventLightLevelExterior`, `iDetectEventLightLevelInterior`, `iDetectionHighNumPicks`, `iSkillUsageSneakFullDetection`, `iSkillUsageSneakMinDetection`, `iSneakSkillUseDistance`, `iSoundLevelLoud`, `iSoundLevelNormal`, `iSoundLevelVeryLoud`.
<!-- /table -->

That list has every search time (`fCombatSearch...`), so how long a guard looks for the player is not readable.

### Speeds

The movement type records give a base speed in units a second, and the actor's speed multiplier (100 unless something changes it) is a percentage of it. The player and the human guard use the same movement records, because neither Nord, Imperial nor Argonian race carries a movement override, so their speeds are the same. The mode depends on what is in hand.

<!-- table:speeds -->
| Movement | Record | Walk: base x multiplier = units a second | Run: base x multiplier = units a second | Walk, m/s | Run, m/s |
|---|---|---|---|---|---|
| Weapon away | NPC_Default_MT | 80.1 x 100% = 80.1 | 370.0 x 100% = 370.0 | 1.14 | 5.29 |
| One-handed weapon drawn | NPC_1HM_MT | 80.1 x 100% = 80.1 | 370.0 x 100% = 370.0 | 1.14 | 5.29 |
| Bow in hand | NPC_Bow_MT | 80.1 x 100% = 80.1 | 370.0 x 100% = 370.0 | 1.14 | 5.29 |
| Bow drawn back | NPC_BowDrawn_MT | 120.0 x 100% = 120.0 | 135.0 x 100% = 135.0 | 1.71 | 1.93 |
| Sneaking | NPC_Sneaking_MT | 47.2 x 100% = 47.2 | 222.0 x 100% = 222.0 | 0.67 | 3.17 |
| Sprinting | NPC_Sprinting_MT | 500.0 x 100% = 500.0 | 500.0 x 100% = 500.0 | 7.14 | 7.14 |
| Sprinting, moved by the game | AIControlledNPC_Sprinting_MT | 500.0 x 100% = 500.0 | 500.0 x 100% = 500.0 | 7.14 | 7.14 |
| Falmer | Falmer_Default_MT | 100.4 x 100% = 100.4 | 361.2 x 100% = 361.2 | 1.43 | 5.16 |
| Draugr | DraugrDefault_MT | 77.0 x 100% = 77.0 | 339.2 x 100% = 339.2 | 1.10 | 4.85 |
| Frostbite spider | SpiderDefault_MT | 85.1 x 100% = 85.1 | 300.2 x 100% = 300.2 | 1.22 | 4.29 |
| Chaurus | ChaurusDefault_MT | 85.5 x 100% = 85.5 | 350.3 x 100% = 350.3 | 1.22 | 5.00 |
| Wolf | Wolf_Default_MT | 74.5 x 100% = 74.5 | 555.6 x 100% = 555.6 | 1.06 | 7.94 |
<!-- /table -->

<!-- table:guards -->
The player's speed multiplier is 100. Of the 81 records whose name ends in Guard, 81 have 100.
<!-- /table -->

Creatures' own multipliers are not in the last rows, which show the base at 100%. Three settings point to worn weight slowing an actor: `fMoveEncumEffect` 0.3, `fMoveEncumEffectNoWeapon` 0.15 and `fMoveWeightMax` 115. How the program joins them to these speeds is not readable. A sneaking player who walks moves at three fifths of a guard's walk, and a sneaking player who runs moves almost three times as fast as the guard walks.

### Noise traps

Vanilla has one kind of noise trap, the bone alarm, in two shapes, which their records call vertical and horizontal. When an actor touches it, or when it is hit, its script plays a rattle and tells the engine that this actor made a noise of level 100. For scale, the script's own default for any trap is 10, the same as `iSoundLevelSilent`, and opening a jail door is 25. The script does not ask who touched it, so a creature that brushes it makes the noise too. The horizontal one is once only until the cell resets.

<!-- table:noise sum -->
118 noise traps stand in 35 interiors (113 vertical, 5 horizontal), and 82 outdoors (41 in Tamriel, 8 in BloatedMansGrottoWorld, 8 in DLC2SolstheimWorld, 7 in BrinewaterGrottoWorld, 6 in DLC01FalmerValley, 5 in DLC1DarkfallPassageWorld, 4 in FallowstoneCaveWorldStart, 3 in LabyrinthianWorld).
<!-- /table -->

<!-- table:noise -->
| Interior | Dungeon and kind | Vertical | Horizontal |
|---|---|---|---|
| Pinewatch02 | Pinewatch, other | 9 | 0 |
| Irkngthand03 | Irkngthand, Dwemer ruin | 9 | 0 |
| DeepwoodRedoubt01 | Deepwood Redoubt, cave | 7 | 0 |
| SnowVeilSanctum01 | Snow Veil Sanctum, Nordic ruin | 7 | 0 |
| DLC2AltarOfThrond01 | Altar of Thrond, cave | 6 | 0 |
| LostKnifeHideout01 | Lost Knife Hideout, cave | 5 | 0 |
| FaldarsTooth01 | Faldar's Tooth, fort | 4 | 0 |
| DuskglowCrevice01 | Duskglow Crevice, Falmer hive | 4 | 0 |
| IlinaltasDeep02 | Ilinalta's Deep, fort | 4 | 0 |
| FortDunstad02 | Fort Dunstad, fort | 4 | 0 |
| BilegulchMine | Bilegulch Mine, mine | 4 | 0 |
| HalldirsCairn01 | Halldir's Cairn, Nordic ruin | 4 | 0 |
| DLC1VampireCastleDungeon01 | Castle Volkihar, other | 4 | 0 |
| BoulderfallCave01 | Boulderfall Cave, cave | 3 | 0 |
| GuldunRock01 | Guldun Rock, cave | 3 | 0 |
| DruadachRedoubt01 | Druadach Redoubt, cave | 3 | 0 |
| Folgunthur01 | Folgunthur, Nordic ruin | 3 | 0 |
| RavenscarHollow01 | Ravenscar Hollow, cave | 2 | 1 |
| SleepingTreeCamp01 | Sleeping Tree Camp, cave | 3 | 0 |
| SunderstoneGorge01 | Sunderstone Gorge, cave | 3 | 0 |
| DLC2TempleOfMiraak01 | Temple of Miraak, Nordic ruin | 3 | 0 |
| WolfSkullCave02 | Wolfskull Cave, Nordic ruin | 2 | 0 |
| SnowVeilSanctum02 | Snow Veil Sanctum, Nordic ruin | 0 | 2 |
| HaltedStreamCamp01 | Halted Stream Camp, cave | 2 | 0 |
| RedoransRetreat01 | Redoran's Retreat, cave | 2 | 0 |
| Alftand02 | Alftand, Dwemer ruin | 2 | 0 |
| WolfskullCave01 | Wolfskull Cave, Nordic ruin | 2 | 0 |
| EmbershardMine01 | Embershard Mine, mine | 2 | 0 |
| Orotheim01 | Orotheim, cave | 2 | 0 |
| FortGreymoor02 | Fort Greymoor, fort | 2 | 0 |
| Volunruud01 | Volunruud, Nordic ruin | 1 | 0 |
| BrokenHelmHollow01 | Broken Helm Hollow, cave | 0 | 1 |
| LostKnifeHideout02 | Lost Knife Hideout, cave | 1 | 0 |
| TolvaldsCave01 | Tolvald's Cave, Falmer hive | 0 | 1 |
| DLC1zFalmerValley03 | Forgotten Vale Cave, cave | 1 | 0 |
<!-- /table -->
