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

## 1. Every trap and every trigger

### What was found

- **Traps do not pick sides.** Any living creature in the way is hurt, not only the player, and most triggers answer to any creature or to a dropped object. Of the traps and triggers placed indoors, 110 are set to the player alone, and 86 of those are the tentacles of Apocrypha.
- **Almost every damage figure follows a level.** A trap has six steps of damage and five levels at which it goes up a step. For most traps the level is the one the engine works out for the place where the trap stands, inside the limits of the place's encounter zone. For burning oil, for the fire a hanging lamp leaves and for exploding gas, the effect's own condition asks the level of the player himself. Only lava, steam and the first burst of a lamp or an oil pool do the same damage to everybody.
- **The hard hitters are the walls, rams and skulls.** A spiked wall takes 75 health at the easiest step and 200 at the hardest (100 to 275 in Dwemer ruins). Spears take 10 to 26, small rocks 10 to 25, a dart 1 to 3, with a poison of 3 to 6 that lasts 7 to 14 seconds.
- **Each trigger has its own trap.** Pressure plates and weight pedestals mostly fire darts and spears, tripwires drop rocks and swing the Falmer spiked walls, and trigger volumes and pull chains start the swinging blades.
- **Few traps can be disarmed.** Picking the lock takes a tension trigger off. Taking the soul gem ends a spell trap. A bear trap snaps shut when it is worked by hand, a poison flower can be picked, and a crossbow can be taken out of its frame. Past all the others the player steps round the trigger, sets it off from afar, or has the Light Foot perk.
- **Light Foot is certain.** The script rolls a chance, and the record behind that chance (LightFootTriggerPercent) stands at 100. It covers pressure plates, fire plates and bear traps, not tripwires.
- **Rocks, tripwires, tension triggers and hanging lamps work once.** Plates, blades, darts, spears and rams are ready again as soon as the plate is empty.

<!-- table:trap sum -->
17 trigger bases, 76 trap bases, 2 noise trap bases; 12 of them are placed nowhere.
<!-- /table -->

### How it was measured

Every base record whose name or script is a trap's was listed, and each script's source was read. The damage steps are the script properties of the base record (LvlDamage1 to 6, LvlThreshold1 to 5) or, where a trap fires a weapon, spell, hazard or explosion, that record's own figures. Placed ones are counted in the interiors of all five plugins, test cells left out; "in dungeons" counts the dungeons of section 4's list. What fires a trap is found by following activate parents, links and script properties back from it to the first thing a player can work or tread on. One trap can have more than one, so these counts add up to more than the placed traps. The whole list, unplaced bases too, is in [skyrim-measured-traps.jsonl](skyrim-measured-traps.jsonl).

The level steps read as: the first figure up to the first level, the second above it, and so on. The property TrapLevel (0 easy, 1 medium, 2 hard, 3 very hard) is given to the engine with the question; it is 1 in the trap scripts and 2 in the bear trap's. The four settings that share those names are fLeveledActorMultEasy 0.33, Medium 0.67, Hard 1.0 and VeryHard 1.25. How the engine joins them to the level is not readable from the files. The script that lights an oil pool also has six explosions to choose from, but only the first is filled in on the record.

Two of Bethesda's own slips stand in the records and are copied here as they are: the poison gas has a TrapLevel of 35, where the script knows 0 to 3, and the flame pillar's fourth level is 30 after a third of 35.

<!-- table:trap level -->
Of the placed traps, 27 have a TrapLevel of their own (2 at 0, 7 at 1, 12 at 2, 2 at 3, 4 at 35); every other one uses its script's.
<!-- /table -->

### Triggers

<!-- table:triggers -->
| Base | Id | Mesh | Script | Set off by | Who sets it off | How it is avoided or disarmed | Ready again | Indoors in dungeons; outdoors |
|---|---|---|---|---|---|---|---|---|
| TrapStonePressurePlate02 | 01A4BB Skyrim | TrapStonePressurePlate02.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | 138 in 34; 5 |
| TrapPressurePlateMetal01 | 06F8EC Skyrim | TrapPressurePlateMetal01.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | 70 in 28; 6 |
| TrapPressurePlateDwe01 | 06FBEF Skyrim | TrapPressurePlateDwe01.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | 57 in 10; 7 |
| DLC2dunKolbjornPressureTile | 020D26 Dragonborn | NorTrapFirePlateSafe01.nif | dlc2dunkolbjornpressuretilescript | puzzle tile: the player only; counts for 16 s after he steps on it |  |  |  | 25 in 1; 0 |
| TrapPressurePlateSkyhaven02 | 06D2F2 Skyrim | TrapPressurePlateSkyhaven02.nif | dunkarthspireplatepuzzlescript | puzzle plate: casts a spell on whoever treads on it until the puzzle is solved; Light Foot spares the player |  |  |  | 0 in 0; 20 |
| TrapPressurePlateSkyhaven01 | 06D2E3 Skyrim | TrapPressurePlateSkyhaven01.nif | dunkarthspireplatepuzzlescript | puzzle plate: casts a spell on whoever treads on it until the puzzle is solved; Light Foot spares the player |  |  |  | 0 in 0; 18 |
| TrapPressurePlateSkyhaven05 | 06D358 Skyrim | TrapPressurePlateSkyhaven05.nif | dunkarthspireplatepuzzlescript | puzzle plate: casts a spell on whoever treads on it until the puzzle is solved; Light Foot spares the player |  |  |  | 0 in 0; 17 |
| TrapPressurePlateSkyhaven03 | 06D2F5 Skyrim | TrapPressurePlateSkyhaven03.nif | dunkarthspireplatepuzzlescript | puzzle plate: casts a spell on whoever treads on it until the puzzle is solved; Light Foot spares the player |  |  |  | 0 in 0; 13 |
| dunArcherPressurePlate | 0CAB40 Skyrim | TrapPressurePlateMetal01.nif | dunarcherpressureplatescript | archery target of one quest: hit by an arrow |  |  |  | 0 in 0; 4 |
| TrapStonePressurePlate01 | 01D9F9 Skyrim | TrapStonePressurePlate01.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | 3 in 2; 0 |
| TrapPressurePlateSkyhaven04 | 06D2F6 Skyrim | TrapPressurePlateSkyhaven04.nif | dunkarthspireplatepuzzlescript | puzzle plate: casts a spell on whoever treads on it until the puzzle is solved; Light Foot spares the player |  |  |  | 0 in 0; 1 |
| TrapTriggerHinge | 0AE4E0 Skyrim | TrapHingeTrigger01.nif | traptriggerhinge | its lock breaks, it is hit, or anyone but the player opens the door or lid | the player only through a broken lock or a blow; any other creature by opening | opening it unlocked, or picking its lock, disarms it | no: once, until the cell resets | 45 in 33; 4 |
| TrapTriggerBox | 07617A Skyrim | no mesh | traptriggerbase | walked into | anything that enters, unless set to the player only | none | yes, when it is empty | 57 in 25; 7 |
| TrapTripwire01 | 022F54 Skyrim | TrapTripwire01.nif | tripwire | walked into, hit, or worked by hand | anything that touches it, a creature or a thrown object | none by hand: working it fires it. Step over it, or set it off from afar with an arrow | no: once, until the cell resets | 63 in 40; 20 |
| TrapNorPressurePedestal01 | 075D2B Skyrim | TrapNorPedestal01.nif | pressurereleaseplate | the thing on it is lifted off | whoever empties it | none: put a weight back and it is ready again | yes, when a weight lies on it again | 69 in 28; 3 |
<!-- /table -->

### Traps, base by base

"For 7 s" after a figure is how long the effect lasts at that strength. "Indoors in dungeons" gives how many are placed inside, and in how many dungeons. "As it breaks" is the burst when it is struck or lit. Placed ones that start switched off are counted too.

<!-- table:traps -->
| Kind | Base | Id | Mesh | Script | What fires it, and how many of the placed ones | Damage, easiest to hardest | Indoors in dungeons; outdoors |
|---|---|---|---|---|---|---|---|
| ballista or crossbow trap | TrapDweBallista | 06D912 Skyrim | BowTrap.nif | trapdweballista | lever 7, valve 4, pressure plate 2; nothing linked 9 | 80, 150, 175, 200, 225, 250 (above level 3, 6, 10, 15, 20) | 22 in 8; 3 |
| ballista or crossbow trap | DLC1TrapCrossbow | 0037E2 Dawnguard | PlainCrossbowTrap01.nif | dlc1trapcrossbow | pressure plate 5, tripwire 3 | 10, 15, 20, 25, 30, 35 (above level 15, 20, 25, 30, 35) | 8 in 2; 0 |
| battering ram | TrapBatteringRam01 | 02C15A Skyrim | BatteringRam01.nif | batteringtrap, traphitbase | pressure plate 23, tripwire 2, a scripted volume 2, trigger volume for a trap 1, tension trigger on a door or lid (chest) 1; nothing linked 1 | 50, 75, 100, 125, 150, 175 (above level 10, 15, 20, 25, 30) | 28 in 18; 3 |
| beam that casts a spell | DLC1TrapSpotLight | 0037F4 Dawnguard | LightTrap01.nif | dlc1trapspotlight | nothing linked 1 | 10, 15, 20, 25, 30, 35 Trap Sunlight a second (above level 15, 20, 25, 30, 35) | 1 in 0; 0 |
| bear trap | BearTrap01 | 07144D Skyrim | BearTrap01.nif | trapbear, traphitbase | stepped on | 20, 25, 30, 35, 40, 45 (above level 6, 10, 14, 18, 22) | 95 in 23; 77 |
| dart port | TrapDartPortSingle01Child | 02079F Skyrim | TrapDartPortSingle01.nif | none | pressure plate 220, puzzle 46, puzzle lever 42, tripwire 42, weight pedestal 26; nothing linked 26 | its parent port's dart | 504 in 38; 13 |
| dart port | TrapDartPortSingle02Child | 0207A0 Skyrim | TrapDartPortSinglewithHead01.nif | none | pressure plate 93, tension trigger on a door or lid (chest) 30, pull chain 24, weight pedestal 18, lever 5; nothing linked 2 | its parent port's dart | 149 in 14; 0 |
| dart port | TrapDartPortSingle01 | 0141EE Skyrim | TrapDartPortSingle01.nif | darttrap | pressure plate 50, tripwire 7, puzzle lever 6, weight pedestal 5, puzzle 5; nothing linked 14 | 1 + 3 Poison Damage for 7 s, 1 + 4 Poison Damage for 13 s, 1 + 5 Poison Damage for 13 s, 2 + 5 Poison Damage for 14 s, 2 + 6 Poison Damage for 9 s, 3 + 6 Poison Damage for 9 s (above level 10, 15, 20, 25, 30) | 103 in 36; 2 |
| dart port | TrapDartPortSingle02 | 0173FC Skyrim | TrapDartPortSinglewithHead01.nif | darttrap | pressure plate 23, tension trigger on a door or lid (chest) 9, furniture 8, weight pedestal 5, pull chain 4; nothing linked 4 | 1 + 3 Poison Damage for 7 s, 1 + 4 Poison Damage for 13 s, 1 + 5 Poison Damage for 13 s, 2 + 5 Poison Damage for 14 s, 2 + 6 Poison Damage for 9 s, 3 + 6 Poison Damage for 9 s (above level 10, 15, 20, 25, 30) | 50 in 21; 3 |
| dart port | TrapDartPortSingleDwe01Child | 0D5C41 Skyrim | TrapDartPortSingleDwe01.nif | none | pressure plate 5; nothing linked 2 | its parent port's dart | 7 in 1; 6 |
| dart port | TrapDartPortSingleDwe01 | 0D5C40 Skyrim | TrapDartPortSingleDwe01.nif | darttrap | pressure plate 1 | 2, 2, 3, 3, 4, 5 + 1 Poison Damage for 7 s (above level 25, 30, 35, 40, 45) | 1 in 1; 2 |
| deadly volume | DLC2ApocryphaKillPlayerTrig | 0376E3 Dragonborn | no mesh | dlc2apocryphakillplayertrigscript | walked into | kills the player at once | 29 in 3; 12 |
| deadly volume | DB10FireDamageTriggerBox | 0FBFF0 Skyrim | no mesh | db10firetrigger | walked into | 15 for 2 s, then 2 for 4 s, the same at every level | 35 in 0; 0 |
| deadly volume | DLC2ApoKillTrig | 035678 Dragonborn | no mesh | dlc2apokilltrigscript | walked into | kills at once whoever enters, or the one actor it is set to | 18 in 4; 0 |
| deadly volume | dunCGFireDamageTriggerBox | 10E4B1 Skyrim | no mesh | duncgfiretriggerscript | walked into | 5 for 2 s, then 1 for 4 s, the same at every level | 0 in 0; 16 |
| deadly volume | bwcLightDamageTrigger | 04275B Skyrim | no mesh | bwclightdamagescript | walked into | 5% or 20% of the player's full health each half second | 16 in 1; 0 |
| exploding spider egg | DLC2ExpSpiderFireEggCloak | 017078 Dragonborn | ExpSpiderSackFire.nif | dlc2explodingspidereggscript | come near without sneaking, or hit it | none of its own: one spider comes out | 11 in 2; 0 |
| exploding spider egg | DLC2ExpSpiderFireEggJumping | 01448D Dragonborn | ExpSpiderSackFire.nif | dlc2explodingspidereggscript | come near without sneaking, or hit it | none of its own: one spider comes out | 9 in 1; 1 |
| exploding spider egg | DLC2ExpSpiderFrostEggJumping | 026D51 Dragonborn | ExpSpiderSackFrost.nif | dlc2explodingspidereggscript | come near without sneaking, or hit it | none of its own: one spider comes out | 2 in 1; 2 |
| explosive gas | TrapExplosiveGas | 082E18 Skyrim | FXGasTrap01.nif | trapexplosivegas | fire, a lit torch or a drawn flame spell comes near | 5 + 5/6/7/8/9/10 Fire Damage for 2 s (by the player's own level: above 6, 10, 14, 18, 22) | 48 in 5; 0 |
| falling debris | DLC1_BF_FallingDebrisTRIG | 006D1E Dawnguard | no mesh | dlc1_bf_fallingdebristrigscript | walked under, in one boss fight | none in its records or script | 0 in 0; 10 |
| falling debris | DLC1_BF_FallingDebrisControllerTRIG | 006D1C Dawnguard | no mesh | dlc1_bf_fallingdebriscontrollerscript | walked under, in one boss fight | none in its records or script | 0 in 0; 1 |
| falling rock | TrapFallingRockSm01 | 079922 Skyrim | TrapFallingRockSm01.nif | physicstrap, physicstraphit | tripwire 171, pressure plate 22, a scripted volume 21, trigger volume for a trap 13, lever 12; nothing linked 118 | 10, 13, 15, 18, 22, 25 (above level 6, 10, 14, 18, 22) | 345 in 25; 51 |
| falling rock | TrapFallingRockSm01_Rock | 074C8C Skyrim | TrapFallingRockSm01.nif | physicstrap, physicstraphit | trigger volume for a trap 3; nothing linked 2 | 10, 13, 15, 18, 22, 25 (above level 6, 10, 14, 18, 22) | 5 in 2; 93 |
| falling rock | TrapRiggedRockFall01 | 07901B Skyrim | RiggedRockFall01.nif | trapriggedrockfall | pressure plate 3, tripwire 3, a scripted volume 1; nothing linked 16 | none by script or record: it is an animation | 23 in 12; 0 |
| falling rock | TrapFallingRockSm01_CaveGBoulder | 0F39BF Skyrim | TrapFallingRockSm01.nif | physicstrap, physicstraphit | trigger volume for a trap 15 | 10, 13, 15, 18, 22, 25 (above level 6, 10, 14, 18, 22) | 15 in 1; 6 |
| falling rock | TrapFallingRockLg01_Rock | 074C8B Skyrim | TrapFallingRockLg01.nif | physicstrap, physicstraphit | trigger volume for a trap 17; nothing linked 1 | 20, 26, 30, 36, 44, 50 (above level 6, 10, 14, 18, 22) | 18 in 2; 3 |
| falling rock | TrapFallingRockLg01 | 079923 Skyrim | TrapFallingRockLg01.nif | physicstrap, physicstraphit | tripwire 2, trigger volume for a trap 1; nothing linked 9 | 20, 26, 30, 36, 44, 50 (above level 6, 10, 14, 18, 22) | 12 in 4; 3 |
| fire plate | TrapNorFirePlate01 | 070B9B Skyrim | NorTrapFirePlate01.nif | trapfireplate | stepped on | 13, 16, 19, 21, 26, 30 Fire hazard for 2 s (above level 10, 15, 20, 25, 30) | 97 in 7; 0 |
| fire plate | DLC2VahloksTombTrapPlate | 0323EA Dragonborn | NorTrapFirePlate01.nif | dlc2vahlokstombtrapplatescript | stepped on | 13, 16, 19, 21, 26, 30 Fire hazard for 2 s (above level 10, 15, 20, 25, 30) | 33 in 1; 0 |
| fire plate | DLC2ToldarsTombPuzzlePlate | 01AD4C Dragonborn | NorTrapFirePlate01.nif | dlc2toldarstombpuzzleplatescript | stepped on; a scripted volume 9 | none of its own | 9 in 1; 0 |
| fire plate | DLC2ToldarsTombPuzzlePlateMasterTRIG | 01AD4D Dragonborn | no mesh | dlc2toldarstombpuzzleplatmasterscript | stepped on | lights one of six hazards placed beside it, above level 15, 25, 35, 45, 55 | 1 in 1; 0 |
| flame jet | TrapNorFlamethrower | 07C26B Skyrim | TrapDartPortSingle01.nif | trapflamethrower | pressure plate 20, pull chain 13, pull bar 8, tension trigger on a door or lid (chest) 7, weight pedestal 6; nothing linked 2 | 8, 12, 16, 20, 24, 28 Flames a second (above level 10, 15, 25, 30, 35) | 58 in 19; 5 |
| flame jet | TrapDweFlamethrower | 0864FC Skyrim | TrapDartPortSingleDwe01.nif | trapflamethrower | puzzle 16, button 9, pressure plate 6, trigger volume for a trap 4; nothing linked 7 | 12, 20, 24, 28, 28, 28 Flames a second (above level 25, 30, 35, 40, 45) | 38 in 6; 0 |
| flame pillar | TrapDweFlamePillar01 | 07507D Skyrim | TrapDweFirePillar01.nif | trapdweflamepillar, trapdweflamepillarhit | trigger volume for a trap 8, puzzle 2 | 8 + 10 Burning for 3 s, 8 + 15 Burning for 3 s, 8 + 17 Burning for 3 s, 8 + 19 Burning for 3 s, 8 + 21 Burning for 3 s, 8 + 23 Burning for 3 s (above level 25, 30, 35, 30, 45) | 8 in 2; 0 |
| floor that opens over a shaft | DweShaftTrap01 | 06B83D Skyrim | DweShaftTrap01.nif | none | a scripted volume 1; nothing linked 2 | none by script: the fall hurts | 3 in 3; 0 |
| hanging oil lamp | TrapFallingOilLamp01 | 090EFC Skyrim | OilTrap01.nif | trapfallingoillampcollayer | hit, or let down by a trigger; tripwire 9, pressure plate 6, weight pedestal 3, pull bar 1 | as it breaks: 20 + 3 Burning for 5 s, the same at every level; then: 20, then the fire it leaves: 13/20/19/21/25/30 Fire hazard for 2 s (by the player's own level: above 6, 10, 14, 18, 22) | 132 in 31; 7 |
| infected bones | DLC1TrapInfectedBones | 0037EA Dawnguard | HangingSpikeTrap01.nif | dlc1trapinfectedbones | brushed against | 15, 20, 25, 30, 35, 40 (above level 20, 25, 30, 35, 40) | 11 in 2; 0 |
| lava | DLC1LD_LavaDamageTrigger | 015340 Dawnguard | no mesh | dlc1ld_lavatriggerscript | always on | 150 Massive Fire Damage for 1 s + 15 Lingering Fire Damage for 4 s, the same at every level | 1 in 1; 0 |
| leaning trap | LeanToTrap01 | 04E882 Skyrim | LeanToTrap01.nif | default2stateactivator | tripwire 10, lever 1; nothing linked 1 | none by script or record: it is an animation | 11 in 8; 13 |
| mace or skull on a chain | TrapMace01 | 01B3C0 Skyrim | TrapMace01.nif | macetrap, physicstraphit | tripwire 7, tension trigger on a door or lid (door) 2, tension trigger on a door or lid (chest) 2, pressure plate 1; nothing linked 2 | 40, 50, 60, 70, 80, 90 (above level 3, 6, 10, 15, 20) | 14 in 11; 5 |
| mace or skull on a chain | TrapSkullRam01 | 07A886 Skyrim | TrapSkullRam01.nif | macetrap, physicstraphit | pressure plate 2, tripwire 1, weight pedestal 1 | 75, 100, 125, 150, 175, 200 (above level 6, 10, 14, 18, 22) | 4 in 4; 1 |
| oil pool | TrapOilPool01 | 0862CC Skyrim | OilTrapPuddle01.nif | trapoilpool | fire touches it | as it breaks: 20, the same at every level; then: 8, then the fire it leaves: 13/20/19/21/25/30 Fire hazard for 2 s (by the player's own level: above 6, 10, 14, 18, 22) | 713 in 35; 38 |
| oil pool | BFXTrapOilPoolPermanent01 | 0F02D6 Skyrim | OilTrapPuddle01.nif | trapoilpool | fire touches it | 8, then the fire it leaves: 13/20/19/21/25/30 Fire hazard for 2 s (by the player's own level: above 6, 10, 14, 18, 22) | 29 in 0; 0 |
| piston | TrapDwePipePiston01 | 09557E Skyrim | TrapPipePiston01.nif | trapdwepiston | pressure plate 17, lever 6; nothing linked 13 | none by script: it pushes | 30 in 6; 0 |
| piston | DwePipe1wayPistonAnim01 | 026C36 Dragonborn | DwePipe1wayPistonAnim01.nif | dlc2dwepistonscript | puzzle 17; nothing linked 8 | none by script: it pushes | 25 in 2; 0 |
| poison flower | DLC1TrapPoisonBloom01 | 007CDA Dawnguard | PoisonPlant01.nif | dlc1trappoisonbloom | come near | none of its own: it lets out the gas below | 0 in 0; 15 |
| poison flower | DLC1TrapPoisonBloomGas | 00F3C0 Dawnguard | FXPoisonGaswithONOFF.nif | trappoisongas | come near | as it breaks: 2, the same at every level; then: 5, 7, 9, 11, 13, 15 Poison Gas for 6 s (above level 10, 15, 20, 25, 30) | 0 in 0; 6 |
| poison gas | TrapPoisonGas | 09F290 Skyrim | FXPoisonGaswithONOFF.nif | trappoisongas | always on; pressure plate 4 | as it breaks: 2, the same at every level; then: 50 + 15 Poison Gas for 3 s, 20 Poison Gas for 3 s, 25 Poison Gas for 3 s, 30 Poison Gas for 3 s, 35 Poison Gas for 3 s, 40 Poison Gas for 3 s (above level 10, 15, 20, 25, 30) | 4 in 0; 0 |
| rising platform with spikes | TrapNorPlatform01 | 07325C Skyrim | TrapNorPlatform01.nif | hazardbase, trapnorplatform | trigger volume for a trap 3, a scripted volume 2, pull bar 1, pull chain 1; nothing linked 3 | 45, 70, 80, 90, 100, 110 (above level 10, 15, 20, 25, 30) | 9 in 7; 0 |
| spears | TrapSpear01 | 05B8F4 Skyrim | SpikeTrap01.nif | speartrap, traphitbase | pressure plate 140, weight pedestal 63, tension trigger on a door or lid (chest) 47, tension trigger on a door or lid (door) 19, pull bar 18; nothing linked 3 | 10, 14, 17, 20, 23, 26 (above level 6, 10, 14, 18, 22) | 324 in 30; 5 |
| spears | TrapSpearDwemer01 | 060960 Skyrim | SpikeTrapDwemer.nif | speartrap, traphitbase | pressure plate 44, tension trigger on a door or lid (door) 32, button 22, lever 3 | 20, 26, 30, 33, 36, 39 (above level 25, 30, 35, 40, 45) | 79 in 4; 3 |
| spears | TrapSpearFalmer01 | 06095F Skyrim | SpikeTrapFalmer.nif | speartrap, traphitbase | pressure plate 13 | 14, 17, 20, 23, 26, 30 (above level 15, 20, 25, 30, 35) | 13 in 2; 13 |
| spell trap with a soul gem | TrapMagicCasterBase01 | 08ADCC Skyrim | TrapMagicCasterBase01.nif | magictrap | trigger volume for a trap 13, pressure plate 3, tension trigger on a door or lid (door) 1; nothing linked 5 | by the spell, next table | 21 in 10; 5 |
| spell trap with a soul gem | TrapMagicCasterBase02 | 07E5A2 Skyrim | TrapMagicCasterBase02.nif | magictrap | trigger volume for a trap 9, pressure plate 1; nothing linked 1 | by the spell, next table | 11 in 7; 5 |
| spike bed | TrapWoodSpikeBed01 | 073265 Skyrim | TrapWoodSpikeBed01.nif | hazardbase | fallen on | 40, 60, 70, 80, 90, 100 (above level 6, 10, 14, 18, 22) | 25 in 8; 8 |
| spinning blade on a rail | TrapDweThresher | 06C0F1 Skyrim | SpinningRailBlade01.nif | trapdwethresher, traphitbase | lever 7, pressure plate 7, trigger volume for a trap 6, valve 4, pull bar 3; nothing linked 5 | 40, 60, 100, 130, 160, 190 (above level 3, 6, 10, 15, 20) | 36 in 9; 3 |
| steam | DLC1LD_SteamDamageTrigger | 015341 Dawnguard | no mesh | dlc1ld_steamtriggerscript | always on | 8 Steam Damage for 2 s + 2 Lingering Steam Damage for 3 s + 10 Steam Construct Healing for 2 s, the same at every level | 12 in 1; 0 |
| swinging blade | TrapBladeSwinging01 | 01CDD0 Skyrim | TrapBladeSwinging01.nif | bladetrap, traphitbase | trigger volume for a trap 56, pull chain 37, pressure plate 32, lever 24, a scripted volume 13; nothing linked 1 | 30, 40, 50, 60, 70, 80 (above level 10, 15, 20, 25, 30) | 118 in 22; 0 |
| swinging blade | TrapBladeSwinging01DustFX | 0F8C9B Skyrim | TrapBladeSwinging01DustFX.nif | bladetrap, traphitbase | lever 7, tripwire 3, pressure plate 2 | 30, 40, 50, 60, 70, 80 (above level 10, 15, 20, 25, 30) | 7 in 3; 0 |
| swinging spiked wall | TrapWallWood | 0C6440 Skyrim | WallTrapWooden.nif | traphitbase, trapswingingwall | pressure plate 38, pull bar 2, lever 2, pull chain 1, tripwire 1; nothing linked 1 | 75, 100, 125, 150, 175, 200 (above level 10, 15, 20, 25, 30) | 42 in 31; 0 |
| swinging spiked wall | TrapWallFalmer | 090573 Skyrim | WallTrapFalmer.nif | traphitbase, trapswingingwall | tripwire 15 | 80, 125, 150, 175, 200, 225 (above level 15, 20, 25, 30, 35) | 15 in 12; 10 |
| swinging spiked wall | TrapWallDwe | 090571 Skyrim | WallTrapDwemer.nif | traphitbase, trapswingingwall | pressure plate 9, lever 3, valve 1; nothing linked 2 | 100, 175, 200, 225, 250, 275 (above level 25, 30, 35, 40, 45) | 12 in 6; 1 |
| swinging spiked wall | TrapWallRiekling | 03409C Dragonborn | RieklingwallTrap.nif | traphitbase, trapswingingwall | tripwire 4 | 80, 125, 150, 175, 200, 225 (above level 15, 20, 25, 30, 35) | 4 in 2; 0 |
| tentacle | DLC2TrapApoTentacle | 02BBC2 Dragonborn | ApoTentacleTrap01.nif | dlc2trapapotentacle, traphitbase | the player comes near | 100, 150, 200, 250, 300, 350 (above level 30, 38, 46, 54, 62) | 86 in 6; 12 |
| tentacle | DLC2TrapApoTentacleNoTrigger | 035A63 Dragonborn | ApoTentacleTrap02.nif | dlc2trapapotentacle, traphitbase | the player comes near | 100, 150, 200, 250, 300, 350 (above level 30, 38, 46, 54, 62) | 0 in 0; 59 |
<!-- /table -->

#### The nine spells of the soul gem trap

<!-- table:spells -->
| Spell | Damage, easiest to hardest | Placed indoors |
|---|---|---|
| firebolt | 15, 25, 30, 35, 40, 45 Firebolt (above level 10, 15, 20, 25, 30) | 9 |
| fireball | 30, 50, 60, 70, 80, 90 Fireball (above level 10, 15, 20, 25, 30) | 2 |
| flames | 8, 12, 16, 20, 24, 28 Flames a second (above level 10, 15, 20, 25, 30) | 5 |
| lightning bolt | 30, 40, 50, 60, 70, 80 Lightning Bolt (above level 10, 15, 20, 25, 30) | 6 |
| chain lightning | 25, 35, 40, 45, 50, 55 Chain Lightning (above level 10, 15, 20, 25, 30) | 0 |
| sparks | 15, 25, 30, 35, 40, 45 Sparks a second (above level 10, 15, 20, 25, 30) | 3 |
| ice spike | 25, 35, 45, 55, 65, 75 Ice Spike + 50 Slow for 3 s (above level 10, 15, 20, 25, 30) | 2 |
| frostbite | 10, 20, 25, 30, 35, 40 Frostbite a second + 50 Slow a second (above level 10, 15, 20, 25, 30) | 4 |
| ice storm | 40, 60, 70, 80, 90, 100 Ice Storm + 50 Slow for 5 s (above level 10, 15, 20, 25, 30) | 1 |
<!-- /table -->

### Traps, kind by kind

<!-- table:behaviour -->
| Kind | Who is hurt | How it is avoided or disarmed | Ready again | Damage follows the level | Placed indoors | Dungeons |
|---|---|---|---|---|---|---|
| ballista or crossbow trap | any creature | the Dawnguard crossbow can be taken out of its trap; the Dwemer ballista: none | no: ends when its shots are spent | yes, the level of the place | 30 | 10 |
| battering ram | any creature | none | yes | yes, the level of the place | 28 | 18 |
| beam that casts a spell | any creature | none | yes | yes, the level of the place | 1 | 0 |
| bear trap | any creature | work it by hand: it snaps shut and hurts no one. Light Foot walks over it | no: worked by hand it opens again | yes, the level of the place | 95 | 23 |
| dart port | any creature | none; empty the plate or cut the wire's line first | yes | yes, the level of the place | 814 | 50 |
| deadly volume | DLC2ApocryphaKillPlayerTrig kills the player at once, DLC2ApoKillTrig kills whoever enters or the one actor it is set to, bwcLightDamageTrigger takes 5 or 20 in the hundred of the player's full health each half second, the two fire boxes burn any creature | none | always on | no | 98 | 8 |
| exploding spider egg | no damage of its own: a spider comes out | sneak past it | no: once | no | 22 | 2 |
| explosive gas | whatever stands near | put the torch and the flame spell away, or light it from afar | no: once, until the cell resets | yes, the player's own level | 48 | 5 |
| falling debris | whatever stands under it | none | yes | no | 0 | 0 |
| falling rock | any creature the rock strikes while it moves fast | none | no: once, until the cell resets | yes, the level of the place | 418 | 29 |
| fire plate | whatever stands in the flame | Light Foot | yes: burns while stood on and 1 s after | yes, the level of the place | 140 | 8 |
| flame jet | any creature | none | yes, 7 s a burst | yes, the level of the place | 96 | 24 |
| flame pillar | any creature | none | yes | yes, the level of the place | 8 | 2 |
| floor that opens over a shaft | nobody by script: the fall hurts | none | not readable | no | 3 | 3 |
| hanging oil lamp | whatever stands where it bursts | none; shoot it down from afar | no: once, until the cell resets | yes, the player's own level | 132 | 31 |
| infected bones | any creature | none; walk round it | yes | yes, the level of the place | 11 | 2 |
| lava | any creature | none | always on | no | 1 | 1 |
| leaning trap | nobody by script: it tips over by its animation | none | no | no | 11 | 8 |
| mace or skull on a chain | any creature | none | no: once, until the cell resets | yes, the level of the place | 18 | 15 |
| oil pool | whatever stands in the flame | none; light it from afar | no: burns 30 s and is gone | yes, the player's own level | 742 | 35 |
| piston | nobody by script: it pushes | none | yes | no | 55 | 6 |
| poison flower | whatever stands in the gas | pick the flower within its first 2 s: it gives the ingredient | no: once | yes, the level of the place | 0 | 0 |
| poison gas | whatever stands in it | the Clear Skies shout clears it for 5, 10 or 15 s | always on | yes, the level of the place | 4 | 0 |
| rising platform with spikes | any creature driven into it | none | yes, after 2.5 s | yes, the level of the place | 9 | 7 |
| spears | any creature | none | yes, or it runs without end | yes, the level of the place | 416 | 35 |
| spell trap with a soul gem | any creature | take the soul gem, or knock it out with an arrow or a spell | yes, while the gem is in it | yes, the level of the place | 32 | 16 |
| spike bed | any creature that falls on it | none | always on | yes, the level of the place | 25 | 8 |
| spinning blade on a rail | any creature | none unless its lever stops it | yes, or it runs without end | yes, the level of the place | 36 | 9 |
| steam | any creature | none | always on | no | 12 | 1 |
| swinging blade | any creature | none unless its lever stops it | yes, or it runs without end | yes, the level of the place | 125 | 23 |
| swinging spiked wall | any creature | none | yes | yes, the level of the place | 73 | 51 |
| tentacle | any creature outside its own faction | none | yes | yes, the level of the place | 86 | 6 |
<!-- /table -->

### What fires the placed traps

This leaves out the kinds that need no trigger of their own (bear traps, oil, gas, fire plates, tentacles and the like).

<!-- table:fired by -->
| What fires it | Placed traps |
|---|---|
| pressure plate | 782 |
| tripwire | 282 |
| nothing linked | 261 |
| trigger volume for a trap | 164 |
| weight pedestal | 124 |
| tension trigger on a door or lid (chest) | 121 |
| lever | 111 |
| pull chain | 96 |
| puzzle | 90 |
| tension trigger on a door or lid (door) | 80 |
| pull bar | 50 |
| puzzle lever | 48 |
| a scripted volume | 42 |
| button | 33 |
| furniture | 29 |
| valve | 22 |
| a chest | 7 |
<!-- /table -->

A trap with nothing linked runs by itself from the start, stands dead as scenery, or is started by a quest or another script.

Two dungeons also throw furniture about by a script on a quest's own list of things (the haunted house in Markarth and Halted Stream Camp's ghosts). That script is on no base record, so those objects are not in the tables.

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
