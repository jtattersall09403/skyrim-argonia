# Skyrim's traps, moving pieces and dungeon layouts, measured

Measured from the game's own files on the build machine for the dungeon guide (issue 166): Skyrim.esm, Update.esm, Dawnguard.esm, HearthFires.esm and Dragonborn.esm, with the vanilla script sources read for behaviour. Sections 6 and 7 add the mods of our NewWorld profile. The game was not started. The page adds to three older ones and repeats none of their numbers: [167 dungeons measured](../skyrim-dungeons-measured.md), [moving things](../../skyrim/moving-things.md), and the puzzle mechanics page on the other dungeon branch.

Every table is written by `python -m tools.dungeon_measure.page <section>` from an index that `python -m tools.dungeon_measure.index vanilla` makes in about 16 seconds (`index mods` for section 6; sections 7 and 8 read the plugins directly). "Not readable" marks what no file answers. Distances are in metres, at 70 game units to the metre.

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

## 2. Every interactive piece

### What was found

- **Four plain controls do nearly all the work.** The dungeons have 192 levers, 202 pull chains, 65 pull bars and 49 buttons. What they open is mostly gates (343 indoors), hidden walls (99), turning walls (34) and bridges that fold away (48).
- **The control stands close to what it opens.** The nearest lever, chain or plate is a middle 6 m from its gate and 3 m from its hidden wall, so the player sees or hears the result. Bridges and turning walls are worked from about 8 m.
- **Almost everything can be worked again.** Gates, bridges and levers go back when they are worked a second time. Coffin lids, broken webs, cocoons and collapsed columns do not.
- **Nothing that moves hurts by itself.** No script on a gate, bridge or wall deals damage. Danger near them is a separate trap.
- **The great showpieces are one-offs.** The cubes and moving water of Nchardak, the turning tower of Fahlbtharz, the rising walls of Kagrumez and the crystals of Kilkreath each stand in one or two dungeons, most of them with a script written for that place. No base in the game turns a whole room: a turning room is a floor or wall piece with other pieces fixed to it.
- **A Dwemer lift is a door.** Its lever is a load door, and the ride is the loading screen.
- **Webs break, they do not burn.** A web across a way has 10 health (the loose strips have 1), and any blow or spell takes it down. Nothing in its record asks for fire.

### How it was measured

The same way as section 1: every door, activator, piece of furniture and moving static whose name or script marks it as a piece that moves, is worked or breaks. "A signal" is the game's own way for one thing to work another: an activate parent, a link or a script. Weapon racks, shrines, crafting stations, ore veins and the triggers of one quest are left out. The falling rocks, oil, gas, hanging lamps, spears and noise traps of the list are in section 1. A piece's damage is given there; nothing in this section hurts by its own script. Health is what the record gives a piece that can be broken. The whole list is in [skyrim-measured-pieces.jsonl](skyrim-measured-pieces.jsonl).

### Pieces, kind by kind

<!-- table:pieces -->
| Piece | How it is worked | Who else can work it | Can it be undone | Placed indoors | Dungeons | Outdoors |
|---|---|---|---|---|---|---|
| lever | pulled by hand | anyone: the script asks for nobody in particular | yes, every pull sends its signal again | 192 | 73 | 65 |
| pull chain | pulled by hand | anyone: the script asks for nobody in particular | yes, it springs back | 202 | 57 | 13 |
| pull bar | pulled by hand | anyone: the script asks for nobody in particular | yes, it springs back | 65 | 25 | 2 |
| button | pressed by hand | anyone: the script asks for nobody in particular | yes | 49 | 19 | 3 |
| valve | turned by hand | anyone: the script asks for nobody in particular | yes; a placed one can turn back and forth | 12 | 4 | 0 |
| puzzle lever | pulled by hand; opens the way if every pillar is right, else fires up to four things | anyone: the script asks for nobody in particular | yes | 6 | 4 | 0 |
| portcullis | a signal | nobody by hand | yes, each signal turns it over; a placed one can be set to move once only | 1035 | 87 | 162 |
| secret wall | a signal, or by hand where it is a door | as its lever | yes, a scripted one | 99 | 44 | 4 |
| retractable bridge | a signal | nobody by hand | yes | 48 | 22 | 8 |
| cage door of a bridge | a door: opened by hand | anyone | yes | 48 | 20 | 10 |
| folding stairs | a signal | nobody by hand | yes | 8 | 8 | 1 |
| trap door | by hand or by a signal: all but one are door records. The one in Rannveig's Fast opens when it is trodden on | anyone who may use the door; any creature's weight in Rannveig's Fast | yes; Rannveig's shuts 4 s after the last foot leaves it | 35 | 24 | 6 |
| door bar | lifted by hand, from its own side only | anyone: the script asks for nobody in particular | yes, it can be dropped again when the door is shut | 32 | 21 | 5 |
| rotating wall | a signal | nobody by hand | not readable: it has no script, only an animation in its mesh | 34 | 10 | 0 |
| water gate | its own pedestal in Nchardak | nobody else | yes, and it seals itself when the water covers it | 8 | 1 | 1 |
| web across the way | any blow or spell: it has 1 or 10 health | anyone who strikes it | no, until the cell resets | 133 | 29 | 7 |
| falmer fence gate | a door: opened by hand | anyone | yes | 39 | 15 | 8 |
| rotating pillar | turned by hand to one of three faces | anyone | yes | 52 | 11 | 6 |
| claw door ring | turned by hand; the keyhole takes the claw | the keyhole can be set to the player only | the rings yes, the door no | 102 | 13 | 0 |
| rune floor plate | appears when the plate before it is reached, goes 2 s later unless it is on the right path | nobody else | yes, after 4 s | 64 | 1 | 0 |
| resonator | struck by a weapon, an arrow or a spell | anyone who strikes it | a Dragonborn one yes, by a second blow; Arkngthamz's Dwemer pipe shuts itself or stays open | 19 | 3 | 0 |
| cube pedestal | a carried cube or gem is set in it | the player only for the gems; not in a fight | yes, the cube or gem can be taken back | 37 | 2 | 1 |
| moving water | a signal | nobody by hand | yes; Nchardak's has numbered heights, and what it covers cannot be worked | 8 | 3 | 0 |
| crystal or light puzzle | by hand at its pedestal; the light then runs to the next | anyone | no | 26 | 1 | 6 |
| brazier puzzle | not readable from the base: it has no script, its quest works it | not readable | not readable | 5 | 1 | 0 |
| safe floor plate | trodden on: it only sinks | anyone | yes | 80 | 3 | 0 |
| spell stone | a spell of its own school cast on it | anyone who casts it | no | 4 | 1 | 4 |
| coffin lid that opens | a signal, most often from the sleeper inside | nobody by hand | no, until the cell resets | 418 | 42 | 17 |
| lift worked by a lever | by hand: the lever is a load door, and the ride is the loading | anyone who may use the door | yes, by the lever at the other end | 26 | 13 | 19 |
| platform that slides or turns | a signal; other pieces are fixed to it and move with it | nobody by hand | some | 12 | 2 | 0 |
| Dwemer wall that rises | a signal | nobody by hand | yes | 35 | 1 | 0 |
| bridge, stair or hall that unfolds | a signal; one rope bridge breaks | nobody by hand | yes, those of Apocrypha | 80 | 7 | 0 |
| piece that breaks and falls | a signal | nobody by hand | no | 11 | 4 | 0 |
| spell barrier | switched off by its quest; the one in the Forebears' Holdout takes a carried key piece | nobody by hand | no | 5 | 1 | 9 |
| barricade that is broken down | struck until its health (125 or 150) is gone | anyone who strikes it | no | 0 | 0 | 131 |
| cocoon that bursts | struck, or by a signal | anyone who strikes it | no | 31 | 5 | 56 |
| ice that breaks off a frozen creature | a signal, or its 100 health is gone | anyone who strikes it | no | 34 | 1 | 22 |
| cage or cell door | a door: by hand, by key or by lockpick | anyone | yes | 231 | 49 | 21 |
| socket for a carried thing | the carried thing is set in it | anyone, unless set to the player only | yes, unless set to stay | 43 | 8 | 0 |
| statue puzzle struck by the right weapon | struck by a blade, an arrow or a spell, each statue its own | anyone who strikes it | a wrong blow turns it back | 3 | 1 | 0 |
| torch taken from the wall | by hand: gives a torch, and takes one back | anyone | yes | 274 | 36 | 35 |
| font that heals or restores | by hand, once a visit | the player | yes, when the cell loads again | 155 | 7 | 7 |
| shackle or wall chain | by hand, a door in the records | anyone | yes | 89 | 21 | 3 |
| plant that shuts when touched | touched or struck | anyone | yes, when nobody touches it | 7 | 1 | 114 |
<!-- /table -->

### What opens the ways, and how far off it stands

The counts are of placed pieces, so a gate of six poles counts six times.

<!-- table:gates -->
A portcullis of the PortGatePole family is built from single poles, so its 792 indoor pieces are 107 gates (poles within 2.6 m of each other counted as one gate). The other 243 pieces are 236 gates.
<!-- /table -->

<!-- table:opened by -->
| Piece | What sends the signal, and to how many of them | Metres to the nearest lever, chain, button, plate or wire that works it: middle (half lie between) |
|---|---|---|
| portcullis | lever 295, pull chain 259, nothing linked 241, a scripted volume 91, button 53, weight pedestal 38, valve 36 | 6 (4 to 9), 703 measured |
| secret wall | pull chain 37, nothing linked 26, pull bar 16, lever 16, a scripted volume 6, button 3, a creature 3 | 3 (3 to 4), 65 measured |
| retractable bridge | lever 20, puzzle 7, a scripted volume 6, nothing linked 4, pull chain 4, valve 3, button 2 | 8 (4 to 11), 31 measured |
| cage door of a bridge | nothing linked 48 | none linked |
| folding stairs | nothing linked 4, lever 2, puzzle 1, pull bar 1 | 12 (9 to 13), 3 measured |
| trap door | nothing linked 16, lever 5, a scripted volume 5, pull chain 5, pull bar 4, puzzle 2, tension trigger on a door or lid (chest) 1 | 6 (3 to 8), 14 measured |
| rotating wall | pull chain 14, lever 9, pull bar 4, pressure plate 4, weight pedestal 2, nothing linked 1 | 8 (6 to 11), 33 measured |
| moving water | nothing linked 5, puzzle 3, a creature 1 | none linked |
| platform that slides or turns | nothing linked 12 | none linked |
| Dwemer wall that rises | puzzle 33, lever 2 | 2 (1 to 2), 2 measured |
| bridge, stair or hall that unfolds | nothing linked 63, a scripted volume 17 | none linked |
| piece that breaks and falls | nothing linked 5, a scripted volume 4, furniture 1, puzzle 1 | none linked |
<!-- /table -->

### Pieces, base by base

<!-- table:piece bases -->
| Piece | Base | Id | Record | Mesh | Script | Health | Indoors in dungeons; outdoors |
|---|---|---|---|---|---|---|---|
| lever | NorLever01 | 021513 Skyrim | ACTI | NorLever01.nif | norlever01script, traplever |  | 99 in 40; 15 |
| lever | MetalLever01 | 04D77E Skyrim | ACTI | MetalLever01.nif | norlever01script, traplever |  | 47 in 22; 20 |
| lever | DweLever01 | 08F3F9 Skyrim | ACTI | DweLever01.nif | norlever01script, traplever |  | 30 in 12; 15 |
| lever | DweLever02 | 08F3FA Skyrim | ACTI | DweLever02.nif | norlever01script, traplever |  | 6 in 5; 9 |
| lever | SimpleLever | 071269 Skyrim | ACTI | MetalLever01.nif | none |  | 6 in 1; 1 |
| lever | dunRobbersGorgePollPullLever | 0BECF5 Skyrim | ACTI | no mesh | dunrobbersgorge_pollpulllever |  | 0 in 0; 3 |
| lever | CWWhiteDBridgeInvisLever | 071CBE Skyrim | ACTI | InvisibleCollision01.nif | wrdrawbridge01script |  | 0 in 0; 2 |
| lever | soljundLever | 05EBE8 Skyrim | ACTI | NorLever01.nif | soljundmasterscript |  | 2 in 1; 0 |
| lever | DLC1VCCandleStickLever | 01A3BF Dawnguard | ACTI | CasCandleStickLever01.nif | default2stateactivator, traplever |  | 1 in 1; 0 |
| lever | DLC2ExpSpiderCraftingLever | 01705F Dragonborn | ACTI | expspidercraftinglever.nif | dlc2expspidercraftingscript, norpullbar01script |  | 1 in 1; 0 |
| pull chain | NorPullChain01 | 098665 Skyrim | ACTI | NorPullChain01.nif | norpullbar01script, traplever |  | 145 in 37; 6 |
| pull chain | GenPullChain01 | 026858 Skyrim | ACTI | GenPullChain01.nif | norpullbar01script, traplever |  | 51 in 18; 1 |
| pull chain | DLC1FalmerPullChain01 | 007F4D Dawnguard | ACTI | FalmerPullChain.nif | norpullbar01script, traplever |  | 2 in 1; 6 |
| pull chain | GenPullChain01NoName | 0C6386 Skyrim | ACTI | GenPullChain01.nif | norpullbar01script, traplever |  | 2 in 1; 0 |
| pull chain | defaultPuzzlePullChain01NoFurn | 0F13B4 Skyrim | ACTI | NorPullChain01.nif | defaultpillarpuzzlepullbarnofurn, traplever |  | 1 in 1; 0 |
| pull chain | DA16MiasmaPullChain | 0EA53C Skyrim | ACTI | GenPullChain01.nif | norpullbar01script, traplever |  | 1 in 1; 0 |
| pull bar | NorPullBar01 | 098668 Skyrim | ACTI | NorPullBar01.nif | norpullbar01script, traplever |  | 55 in 21; 2 |
| pull bar | GenPullBar01 | 026826 Skyrim | ACTI | GenPullBar01.nif | norpullbar01script, traplever |  | 9 in 4; 0 |
| pull bar | DLC1DBDunNorPullBarSacrifice | 0173A1 Dragonborn | ACTI | NorPullBar01.nif | defaultnofavoronload, dlc1dbdunnorpullbarsacrificescript, norpullbar01script, traplever |  | 1 in 1; 0 |
| button | DweButton01 | 01BA5A Skyrim | ACTI | DweButton01.nif | defaultdwebuttonscript, traptriggerbase |  | 32 in 8; 3 |
| button | ImpButton01 | 052E9B Skyrim | ACTI | ImpButton01.nif | traplever |  | 16 in 10; 0 |
| button | TrapStoneButton | 069E4B Skyrim | ACTI | TrapStonePressurePlate01.nif | defaultbuttonscript, traplever |  | 1 in 1; 0 |
| valve | DwePipeValve01 | 09405D Skyrim | ACTI | DwePipeValve01.nif | dwepipevalve01script, traplever |  | 10 in 3; 0 |
| valve | DLC1LD_BthalftValves | 015FBC Dawnguard | ACTI | DwePipeValve01.nif | dwepipevalve01script, traplever |  | 2 in 1; 0 |
| puzzle lever | defaultPuzzleLever01NoFurn | 0F13AC Skyrim | ACTI | NorLever01.nif | defaultpillarpuzzlelevernofurn |  | 5 in 4; 0 |
| puzzle lever | dunSkuldafnPuzzleLever | 0AB238 Skyrim | ACTI | NorLever01.nif | dunskuldafnpuzzlecontrolscript |  | 1 in 1; 0 |
| portcullis | PortGatePole01 | 0587CA Skyrim | ACTI | PortGatePole01.nif | default2stateactivator |  | 375 in 20; 17 |
| portcullis | PortGatePoleDwemer | 018425 Skyrim | ACTI | PortGatePoleDwemer01.nif | default2stateactivator |  | 127 in 5; 60 |
| portcullis | NorPortcullis | 023A32 Skyrim | ACTI | NorPortcullisGate01.nif | default2stateactivator |  | 137 in 40; 13 |
| portcullis | PortGatePole06 | 0587D7 Skyrim | ACTI | PortGatePole06.nif | default2stateactivator |  | 76 in 6; 50 |
| portcullis | PortGatePole05 | 0587D4 Skyrim | ACTI | PortGatePole05.nif | default2stateactivator |  | 120 in 6; 5 |
| portcullis | NorPortcullisLarge01 | 03E726 Skyrim | ACTI | PortcullisLarge01.nif | default2stateactivator |  | 35 in 20; 3 |
| portcullis | PortGatePole02 | 0587CE Skyrim | ACTI | PortGatePole02.nif | default2stateactivator |  | 25 in 3; 8 |
| portcullis | ApoParArchGates01 | 02A74B Dragonborn | ACTI | ApoParArchGates01.nif | default2stateactivator |  | 30 in 6; 1 |
| portcullis | PortGatePole03 | 0587D0 Skyrim | ACTI | PortGatePole03.nif | default2stateactivator |  | 26 in 3; 0 |
| portcullis | PortGatePole04 | 0587D2 Skyrim | ACTI | PortGatePole04.nif | default2stateactivator |  | 24 in 1; 0 |
| portcullis | PortGatePole01Slow | 01841E Skyrim | ACTI | PortGatePoleSlow01.nif | default2stateactivator |  | 19 in 1; 0 |
| portcullis | ImpSmallPortGateNew | 06D024 Skyrim | ACTI | ImpPortcullisSmall01.nif | default2stateactivator |  | 8 in 3; 1 |
| portcullis | ImpSmallPortGate | 06D023 Skyrim | ACTI | ImpPortcullisSmall01.nif | norportcullisscript |  | 7 in 5; 1 |
| portcullis | CasPortcullis | 0189FF Dawnguard | ACTI | CasExtMainTowerGate01.nif | default2stateactivator |  | 8 in 2; 0 |
| portcullis | ImpPortGateFortExt | 0587DA Skyrim | ACTI | PortImpGate01.nif | default2stateactivator |  | 2 in 2; 2 |
| portcullis | ImpSmallPortGateExpanded | 06D025 Skyrim | ACTI | ImpPortcullisSmallExtended01.nif | none |  | 3 in 2; 0 |
| portcullis | dunbluepalaceSkeeverGate | 05307A Skyrim | ACTI | no mesh | dunbluepalaceskeevergatescript |  | 3 in 0; 0 |
| portcullis | dunUstenPuzGate01 | 03B2E1 Skyrim | ACTI | NorPortcullisGate01.nif | dunustenpuzgatescript |  | 3 in 1; 0 |
| portcullis | DIntGate01 | 003D68 Dawnguard | ACTI | DIntGate01.nif | default2stateactivator |  | 3 in 0; 0 |
| portcullis | soljundsPortcullis | 05EBE5 Skyrim | ACTI | NorPortcullisGate01.nif | default2stateactivator |  | 1 in 1; 0 |
| portcullis | DLC1CasMainPortcullis | 01A31C Dawnguard | ACTI | CasExtMainTowerGate01.nif | dlc1_2stateactivatorwithglobal |  | 0 in 0; 1 |
| portcullis | DweKagrumezGate03 | 02C01F Dragonborn | DOOR | DweKagrumezGate03.nif | none |  | 1 in 1; 0 |
| portcullis | DweKagrumezGate02 | 02C01E Dragonborn | DOOR | DweKagrumezGate02.nif | none |  | 1 in 1; 0 |
| portcullis | DweKagrumezGate01 | 02C01D Dragonborn | DOOR | DweKagrumezGate01.nif | none |  | 1 in 1; 0 |
| secret wall | NorSecRmSmDoorSm01 | 024207 Skyrim | ACTI | NorSecRmSmDoorSm01.nif | norportcullisscript |  | 57 in 27; 1 |
| secret wall | CaveGSecretDoor01 | 06F703 Skyrim | DOOR | CaveGSecretDoor01.nif | none |  | 21 in 16; 3 |
| secret wall | SERuinsHallBGDoorSecretAltar01 | 0121AD Dawnguard | ACTI | SERuinsHallBGDoorSecretAltar01.nif | dlc1dunpitcherpuzzlescript |  | 4 in 1; 0 |
| secret wall | RifRmSmSecretCabinetPanel01 | 0C0306 Skyrim | DOOR | RifRmSmSecretCabinetPanel01.nif | none |  | 3 in 0; 0 |
| secret wall | RifRmSmBaseWallSecretDoor01 | 0AB46B Skyrim | DOOR | RifRmSmBaseWallSecretDoor01.nif | none |  | 2 in 0; 0 |
| secret wall | SERuinsHallBGDoorSecret01 | 0121AA Dawnguard | ACTI | SERuinsHallBGDoorSecret01.nif | none |  | 2 in 1; 0 |
| secret wall | DLC2MineSecretDoor01NONAME | 01AD53 Dragonborn | DOOR | CaveGSecretDoor01.nif | none |  | 2 in 1; 0 |
| secret wall | dunRiftenJailSecretDoorActivator | 0E8220 Skyrim | ACTI | no mesh | none |  | 1 in 0; 0 |
| secret wall | MS12SecretDoorActivateTrigger | 0C4F2C Skyrim | ACTI | no mesh | none |  | 1 in 1; 0 |
| secret wall | NocturnalsSecretDoor01 | 0A3462 Skyrim | ACTI | NocturnalsSecretDoor01.nif | none |  | 1 in 1; 0 |
| secret wall | NorSecRmSmDoorSm02 | 0B7464 Skyrim | ACTI | NorSecRmSmDoorSm02.nif | none |  | 1 in 1; 0 |
| secret wall | TGSecretDoor01 | 0EB832 Skyrim | DOOR | TGSecretDoor01.nif | none |  | 1 in 0; 0 |
| secret wall | MS11SecretCabinetDoor01 | 0D57EC Skyrim | DOOR | RifRmSmSecretCabinetDoor01.nif | none |  | 1 in 0; 0 |
| secret wall | MQDelphineSecretDoor | 099066 Skyrim | DOOR | RifRmSmSecretCabinetDoor01.nif | none |  | 1 in 0; 0 |
| secret wall | RifRmSmSecretCabinetDoor01 | 0C0305 Skyrim | DOOR | RifRmSmSecretCabinetDoor01.nif | none |  | 1 in 0; 0 |
| retractable bridge | NorRetractableBridge01 | 042EC6 Skyrim | ACTI | NorRetractableBridge01.nif | default2stateactivator |  | 22 in 14; 3 |
| retractable bridge | NorRetractableBridge01NONAVCUT | 1051E4 Skyrim | ACTI | NorRetractableBridge01.nif | default2stateactivator |  | 15 in 6; 0 |
| retractable bridge | DweRetractableBridge01NONAVCUT | 09314D Skyrim | ACTI | DweRetractableBridge01.nif | default2stateactivator |  | 11 in 3; 0 |
| retractable bridge | SkyHavenRetractableBridge01NotObstacle | 0DAE04 Skyrim | ACTI | SkyHavenRetractableBridge01.nif | default2stateactivator |  | 0 in 0; 2 |
| retractable bridge | WRDrawBridge01 | 06A166 Skyrim | ACTI | WRDrawBridge01.nif | none |  | 0 in 0; 2 |
| retractable bridge | SkyHavenRetractableBridge01 | 06D3A8 Skyrim | ACTI | SkyHavenRetractableBridge01.nif | default2stateactivator |  | 0 in 0; 1 |
| cage door of a bridge | NorBridgeCageExSm01 | 034451 Skyrim | DOOR | NorBridgeCageExSm01.nif | none |  | 46 in 19; 10 |
| cage door of a bridge | NorBridgeCageExSm01NoName | 094A5C Skyrim | DOOR | NorBridgeCageExSm01.nif | none |  | 2 in 1; 0 |
| folding stairs | TrapNorPlatformStairs | 0E1AA2 Skyrim | ACTI | TrapNorPlatformStairs01.nif | hazardbase, trapnorplatform |  | 2 in 2; 0 |
| folding stairs | DLC2TrapNorPlatformStairs | 03A9C0 Dragonborn | ACTI | TrapNorPlatformStairs01.nif | hazardbase, trapnorplatform |  | 2 in 2; 0 |
| folding stairs | DLC2DweRetractableStairs01 | 0173B7 Dragonborn | ACTI | DweRetractableStairs01.nif | dlc2dweretractablestairscript |  | 2 in 2; 0 |
| folding stairs | TrapNorPlatformStairs01Stone | 104559 Skyrim | ACTI | TrapNorPlatformStairs01.nif | none |  | 0 in 0; 1 |
| folding stairs | TrapNorPlatformStairs01 | 0B87C6 Skyrim | ACTI | TrapNorPlatformStairs01.nif | none |  | 1 in 1; 0 |
| folding stairs | DweRetractableStairs01 | 01686C Dawnguard | ACTI | DweRetractableStairs01.nif | none |  | 1 in 1; 0 |
| trap door | NorShaftTrapDoorSmallerTriggered | 068931 Skyrim | DOOR | Ruins_TrapDoorSmaller01.nif | none |  | 9 in 9; 0 |
| trap door | NorShaftTrapDoorSmaller | 01BC2A Skyrim | DOOR | Ruins_TrapDoorSmaller01.nif | none |  | 9 in 9; 0 |
| trap door | NorShaftTrapDoor | 02C947 Skyrim | DOOR | Ruins_TrapDoor01.nif | none |  | 6 in 5; 3 |
| trap door | NorShaftTrapDoor01 | 0A343F Skyrim | DOOR | NorShaftTrapDoor01.nif | none |  | 4 in 2; 2 |
| trap door | NorShaftTrapDoorTriggered | 068930 Skyrim | DOOR | TrapDoorALT01.nif | none |  | 5 in 5; 1 |
| trap door | dunRannveigsFastTrapDoor | 0A88C1 Skyrim | ACTI | no mesh | dunrannveigsfasttrapdoorscript |  | 2 in 1; 0 |
| door bar | DoorDeadBolt01 | 077281 Skyrim | ACTI | DoorDeadBolt01.nif | doorbar |  | 28 in 19; 5 |
| door bar | DoorDeadBoltDbl01 | 10C1C0 Skyrim | ACTI | DoorDeadBoltDbl01.nif | doorbar |  | 2 in 2; 0 |
| door bar | SarcophagusDeadBolt01 | 0A3446 Skyrim | ACTI | SarcophagusDeadBolt01.nif | none |  | 2 in 1; 0 |
| rotating wall | NorRotatingDoor | 023912 Skyrim | ACTI | NorRotatingDoor01.nif | none |  | 28 in 9; 0 |
| rotating wall | NorRotatingDoor01NOPORT | 0E8E40 Skyrim | ACTI | NorRotatingDoor01NOPORT.nif | none |  | 6 in 2; 0 |
| water gate | DLC2dunNchardakDoorSeal | 01D4BC Dragonborn | DOOR | DLC2DwemerWaterGate.nif | dlc2dunnchardakdoorseal |  | 8 in 1; 1 |
| web across the way | FXSpiderwebHitStripACT | 061501 Skyrim | ACTI | FXSpiderwebHitStrip01.nif | none | 1 | 73 in 10; 2 |
| web across the way | FXspiderWebKitDestructible | 0EC3DE Skyrim | ACTI | FXspiderWebKitDoorSpecial.nif | none | 10 | 46 in 25; 4 |
| web across the way | FXspiderWebKitDoorSpecial | 01FC42 Skyrim | MSTT | FXspiderWebKitDoorSpecial.nif | none |  | 9 in 3; 0 |
| web across the way | FXspiderWebKitActorDestructible | 05301C Skyrim | ACTI | FXspiderWebKitDoorSpecial.nif | webdestructiblescript | 10 | 2 in 1; 1 |
| web across the way | DLC2FXspiderWebKitDestructibleNoObs | 03A9A9 Dragonborn | ACTI | FXspiderWebKitDoorSpecial.nif | none | 10 | 2 in 1; 0 |
| web across the way | MS13FXspiderWebKitDestructible | 08B317 Skyrim | ACTI | FXspiderWebKitDoorSpecial.nif | ms13webdestructiblescript | 10 | 1 in 1; 0 |
| falmer fence gate | FalmerBigFenceGate01 | 099D48 Skyrim | DOOR | FalmerBigFenceGate01.nif | none |  | 39 in 15; 8 |
| rotating pillar | NorDefaultPuzzlePillar01NoFurn | 0F13AE Skyrim | ACTI | RuinsPuzzlePillar01.nif | defaultpuzzlepillarnofurn |  | 25 in 5; 0 |
| rotating pillar | NorDefaultPuzzlePillar01 | 0AA8CE Skyrim | ACTI | RuinsPuzzlePillar01.nif | defaultpuzzlepillarscript |  | 10 in 3; 3 |
| rotating pillar | RuinsPuzzlePillar01 | 01717B Skyrim | ACTI | RuinsPuzzlePillar01.nif | dunhalldirpuzzlepillar |  | 11 in 3; 0 |
| rotating pillar | NorDefaultPuzzlePillarPullBar01NoFurn | 0F13B5 Skyrim | ACTI | RuinsPuzzlePillar01.nif | defaultpuzzlepillarpullbarnofurn |  | 3 in 1; 0 |
| rotating pillar | SkyHavenPuzzlePillar01 | 06D38A Skyrim | ACTI | SkyHavenPuzzlePillar01.nif | dunkarthspirepillarpuzzle |  | 0 in 0; 3 |
| rotating pillar | dunSkluldafnPuzzlePillar01 | 0AB23E Skyrim | ACTI | RuinsPuzzlePillar01.nif | dunskuldafnpuzzlepillar01script |  | 2 in 1; 0 |
| rotating pillar | dunSkluldafnPuzzlePillar01TwoStage | 0AB239 Skyrim | ACTI | RuinsPuzzlePillar01.nif | dunskuldafnpuzzlepillartwostage |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorBase01 | 04E2B3 Skyrim | ACTI | PuzzleDoorBase01.nif | none |  | 17 in 13; 0 |
| claw door ring | RuinsPuzzleDoorFX | 052172 Skyrim | MSTT | RuinsPuzzleDoorFX.nif | none |  | 16 in 11; 0 |
| claw door ring | dunFolgunthurDragonKeyholeActivator | 0ABAA5 Skyrim | ACTI | PuzzleDoorKeyHoleIvory.nif | dunfolgunthurdragonkeyholeactivator |  | 6 in 1; 0 |
| claw door ring | PuzzleDoorSmallWheel01 | 04E2AE Skyrim | ACTI | PuzzleDoorSmallWheel01.nif | hallofstoriesdiskscript |  | 6 in 3; 0 |
| claw door ring | PuzzleDoorSmallWheel04 | 066B23 Skyrim | ACTI | PuzzleDoorSmallWheel04.nif | none |  | 5 in 5; 0 |
| claw door ring | PuzzleDoorMediumWheel04 | 066B22 Skyrim | ACTI | PuzzleDoorMediumWheel04.nif | none |  | 5 in 5; 0 |
| claw door ring | PuzzleDoorLargeWheel04 | 066B21 Skyrim | ACTI | PuzzleDoorLargeWheel04.nif | none |  | 5 in 5; 0 |
| claw door ring | PuzzleDoorLargeWheel01 | 04E2B1 Skyrim | ACTI | PuzzleDoorLargeWheel01.nif | hallofstoriesdiskscript |  | 5 in 3; 0 |
| claw door ring | PuzzleDoorMediumWheel01 | 04E2B0 Skyrim | ACTI | PuzzleDoorMediumWheel01.nif | hallofstoriesdiskscript |  | 5 in 2; 0 |
| claw door ring | PuzzleDoorKeyHole01Emerald | 04DACB Skyrim | ACTI | PuzzleDoorKeyHoleEmerald.nif | hallofstorieskeyholescript |  | 4 in 1; 0 |
| claw door ring | PuzzleDoorLargeWheel03 | 05B35D Skyrim | ACTI | PuzzleDoorLargeWheel03.nif | hallofstoriesdiskscript |  | 3 in 3; 0 |
| claw door ring | PuzzleDoorKeyHole01Ivory | 04DAC8 Skyrim | ACTI | PuzzleDoorKeyHoleIvory.nif | hallofstorieskeyholescript |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorSmallWheel05 | 071233 Skyrim | ACTI | PuzzleDoorSmallWheel05.nif | hallofstoriesdiskscript |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorMediumWheel05 | 071231 Skyrim | ACTI | PuzzleDoorMediumWheel05.nif | none |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorMediumWheel03 | 05B35C Skyrim | ACTI | PuzzleDoorMediumWheel03.nif | hallofstoriesdiskscript |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorSmallWheel03 | 05B35B Skyrim | ACTI | PuzzleDoorSmallWheel03.nif | hallofstoriesdiskscript |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorMediumWheel02 | 050554 Skyrim | ACTI | PuzzleDoorMediumWheel02.nif | none |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorLargeWheel02 | 050553 Skyrim | ACTI | PuzzleDoorLargeWheel02.nif | none |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorKeyHole01 | 04E2B2 Skyrim | ACTI | PuzzleDoorKeyHole01.nif | hallofstorieskeyholescript |  | 2 in 2; 0 |
| claw door ring | PuzzleDoorKeyHole01Coral | 04DACC Skyrim | ACTI | PuzzleDoorKeyHoleCoral.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorKeyHole01Sapphire | 04DACA Skyrim | ACTI | PuzzleDoorKeyHoleSapphire.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorKeyHole01Diamond | 04DAC9 Skyrim | ACTI | PuzzleDoorKeyHoleDiamond.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorKeyHole01Ruby | 04DAC7 Skyrim | ACTI | PuzzleDoorKeyHoleRuby.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorKeyHole01Glass | 04DAC6 Skyrim | ACTI | PuzzleDoorKeyHoleGlass.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorKeyHole01Iron | 095576 Skyrim | ACTI | PuzzleDoorKeyHoleIron.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorKeyHole01Ebony | 08CDCC Skyrim | ACTI | PuzzleDoorKeyHoleEbony.nif | hallofstorieskeyholescript |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorLargeWheel05 | 07122F Skyrim | ACTI | PuzzleDoorLargeWheel05.nif | none |  | 1 in 1; 0 |
| claw door ring | PuzzleDoorSmallWheel02 | 050555 Skyrim | ACTI | PuzzleDoorSmallWheel02.nif | none |  | 1 in 1; 0 |
| rune floor plate | DLC2RunePlatform01 | 0170C5 Dragonborn | ACTI | RunePlatform01.nif | dlc2dunfloorpathpuzzlescript |  | 64 in 1; 0 |
| resonator | DweSteamTrigger01 | 0141A5 Dawnguard | ACTI | DweSteamTrigger01.nif | dwesteamtrigger01script |  | 9 in 2; 0 |
| resonator | DLC2dunFahlbtharResonator | 020626 Dragonborn | ACTI | DweSteamTrigger01.nif | dlc2dunfahlbtharzresonatorscript |  | 6 in 1; 0 |
| resonator | DLC2DweKineticResonator01 | 0173CB Dragonborn | ACTI | DweSteamTrigger01.nif | dlc2dwekineticresonatorscript |  | 4 in 1; 0 |
| cube pedestal | DLC2dunNchardakExtrudePedestal | 028110 Dragonborn | ACTI | DLC2DweControlCube02.nif | dlc2dunnchardakpedestalscript |  | 13 in 1; 1 |
| cube pedestal | DLC2dunNchardakHoldPedestal | 0173BA Dragonborn | ACTI | DLC2DweControlCube.nif | dlc2dunnchardakpedestalscript |  | 10 in 1; 0 |
| cube pedestal | DLC2DweKagrumezControlGemAct01Green | 02146D Dragonborn | ACTI | KagrumezControlGemAct01.nif | none |  | 9 in 1; 0 |
| cube pedestal | DLC2dunNchardakHoldBoilerPedestal | 02AF45 Dragonborn | ACTI | DLC2DweControlCube.nif | dlc2dunnchardakpedestalscript |  | 4 in 1; 0 |
| cube pedestal | DLC2DweKagrumezControlGemAct01 | 02145B Dragonborn | ACTI | KagrumezControlGemAct01.nif | none |  | 1 in 1; 0 |
| moving water | DLC2dunKolbjornWater | 01DBC1 Dragonborn | ACTI | Water1024.nif | none |  | 3 in 1; 0 |
| moving water | DLC2dunNchardakAnimWater01 | 019A1A Dragonborn | ACTI | Water1024.nif | dlc2dunnchardakwaterplane |  | 3 in 1; 0 |
| moving water | DLC2HrothmundAnimWater01 | 02BED4 Dragonborn | ACTI | Water1024.nif | none |  | 2 in 1; 0 |
| crystal or light puzzle | dunKilkreathCrystal | 0C4F00 Skyrim | ACTI | Crystalholder.nif | none |  | 19 in 1; 6 |
| crystal or light puzzle | dunKilkreathCrystalPedestal | 0C4DE5 Skyrim | ACTI | CrystalPedestal.nif | dunkilkreathcrystalpedastalscript |  | 7 in 1; 0 |
| brazier puzzle | CasCoffinPuzzleBrazier01 | 003E87 Dawnguard | ACTI | CasCoffinPuzzleBrazier01.nif | none |  | 5 in 1; 0 |
| safe floor plate | TrapNorFirePlateSafe01 | 070B9C Skyrim | ACTI | NorTrapFirePlateSafe01.nif | pressureplate |  | 80 in 3; 0 |
| spell stone | dunLabyrinthianMazeTabletAlteration | 1006F9 Skyrim | ACTI | MagicStoneAlteration01.nif | dunlabyrinthianmazetabletscript |  | 1 in 1; 1 |
| spell stone | dunLabyrinthianMazeTabletIllusion | 1006F8 Skyrim | ACTI | MagicStoneIllusion01.nif | dunlabyrinthianmazetabletscript |  | 1 in 1; 1 |
| spell stone | dunLabyrinthianMazeTabletRestoration | 1006F1 Skyrim | ACTI | MagicStoneRestoration01.nif | dunlabyrinthianmazetabletscript |  | 1 in 1; 1 |
| spell stone | dunLabyrinthianMazeTabletDestruction | 1006F0 Skyrim | ACTI | MagicStoneDestruction01.nif | dunlabyrinthianmazetabletscript |  | 1 in 1; 1 |
| coffin lid that opens | NorSarcophagusVertTop001 | 06BDD3 Skyrim | ACTI | Sarcophagus_TopVert01.nif | norsarcophagustopanim01script |  | 339 in 35; 12 |
| coffin lid that opens | NorSarcophagusTopAnim01 | 048DEC Skyrim | ACTI | NorSarcophagusTopAnim01.nif | norsarcophagustopanim01script |  | 79 in 22; 5 |
| lift worked by a lever | DweFacadeLiftLeverLoadUp01 | 061517 Skyrim | DOOR | DweFacadeLiftLeverLoadUp01.nif | none |  | 12 in 9; 6 |
| lift worked by a lever | DweFacadeLiftLeverLoadDown01_MinUse | 0CD6BF Skyrim | DOOR | DweFacadeLiftLeverLoadDown01.nif | none |  | 2 in 2; 9 |
| lift worked by a lever | DweFacadeLiftLeverLoadDown01 | 036ADB Skyrim | DOOR | DweFacadeLiftLeverLoadDown01.nif | none |  | 7 in 6; 3 |
| lift worked by a lever | DLC2DweFacadeLiftLeverLoadUp01 | 020754 Dragonborn | DOOR | DLC2DweFacadeLiftLeverLoadUp01.nif | none |  | 3 in 3; 0 |
| lift worked by a lever | DweFacadeLiftLeverLoadUp01_MinUse | 0D3972 Skyrim | DOOR | DweFacadeLiftLeverLoadUp01.nif | none |  | 1 in 1; 1 |
| lift worked by a lever | DLC2DweFacadeLiftLeverLoadDown01 | 020753 Dragonborn | DOOR | DLC2DweFacadeLiftLeverLoadDown01.nif | none |  | 1 in 1; 0 |
| platform that slides or turns | DLC2dunFahlbtharzRotateHelper90CWNew | 03CF85 Dragonborn | ACTI | RotateHelper90CW01.nif | none |  | 5 in 1; 0 |
| platform that slides or turns | DLC2dunTranlatePlatform2State | 03D1CC Dragonborn | ACTI | TransPlatform01.nif | default2stateactivator |  | 3 in 1; 0 |
| platform that slides or turns | DLC2dunFahlbtharzRotateHelper180CW | 01DD18 Dragonborn | ACTI | RotateHelper180CW.nif | none |  | 2 in 1; 0 |
| platform that slides or turns | DLC2dunFahlbtharzRotateHelper180CW_Slow | 03CF84 Dragonborn | ACTI | RotateHelper180CWSlow.nif | none |  | 1 in 1; 0 |
| platform that slides or turns | DLC2dunFahlbtharzTranlatePlatform | 028DDB Dragonborn | ACTI | TransPlatform01.nif | none |  | 1 in 1; 0 |
| Dwemer wall that rises | DLC2DwePtnWallAnim01 | 021471 Dragonborn | ACTI | DwePtnWallAnim01.nif | dlc2dwewallanimscript |  | 25 in 1; 0 |
| Dwemer wall that rises | DLC2DwePtnWallAnim02 | 021472 Dragonborn | ACTI | DwePtnWallAnim02.nif | dlc2dwewallanimscript |  | 8 in 1; 0 |
| Dwemer wall that rises | DweKagrumezWallR | 021484 Dragonborn | ACTI | DweKagrumezWallR.nif | none |  | 1 in 1; 0 |
| Dwemer wall that rises | DweKagrumezWallsL | 021482 Dragonborn | ACTI | DweKagrumezWallsL.nif | none |  | 1 in 1; 0 |
| bridge, stair or hall that unfolds | ApoBendingBridge01 | 02A755 Dragonborn | ACTI | ApoBendingBridge01.nif | default2stateactivator |  | 65 in 3; 0 |
| bridge, stair or hall that unfolds | ApoPlatBStairAnim01 | 02A756 Dragonborn | ACTI | ApoPlatBStairAnim01.nif | default2stateactivator |  | 8 in 4; 0 |
| bridge, stair or hall that unfolds | ApoExtendingHallway01 | 02AA6E Dragonborn | ACTI | ApoExtendingHallway01.nif | dlc2apoextendinghallscript |  | 6 in 3; 0 |
| bridge, stair or hall that unfolds | VQ07ScaffoldBridge01 | 010A4F Dawnguard | ACTI | VQ07ScaffoldBridge01-S0.nif | dlc1darkfallcavebridgescript | 1 | 1 in 1; 0 |
| piece that breaks and falls | DweDesColumn01Intact | 015C28 Dawnguard | ACTI | DweDesColumn01Intact.nif | dlc1arkngthamzdestructionscript | 100 | 4 in 1; 0 |
| piece that breaks and falls | CaveGBoulderDes01Intact | 016114 Dawnguard | ACTI | CaveGBoulderDes01Intact.nif | dlc1arkngthamzdestructionscript | 100 | 2 in 1; 0 |
| piece that breaks and falls | SldJailWallCollapse01 | 05ABC0 Skyrim | ACTI | SldJailWallCollapse01.nif | none |  | 1 in 0; 0 |
| piece that breaks and falls | CG01DestroyedBridge | 0C895F Skyrim | ACTI | CG01DestroyedBridge.nif | none |  | 1 in 1; 0 |
| piece that breaks and falls | DweCollapsingBalcony01 | 0BDDC1 Skyrim | ACTI | DweCollapsingBalcony01.nif | default2stateactivator |  | 1 in 1; 0 |
| piece that breaks and falls | HelgenCollapseTrigger | 0BACC7 Skyrim | ACTI | no mesh | helgenhallcollapsescript |  | 1 in 1; 0 |
| piece that breaks and falls | DLC2DweDestructableColumn | 01B2E2 Dragonborn | ACTI | DweDesColumn01Intact.nif | none | 100 | 1 in 1; 0 |
| spell barrier | CasStoneBarrier01 | 004119 Dawnguard | ACTI | CasStoneBarrier01.nif | default2stateactivator |  | 0 in 0; 4 |
| spell barrier | MGEyeBarrierSmall | 10F817 Skyrim | ACTI | MGEyeBarrierSmall.nif | none |  | 3 in 0; 0 |
| spell barrier | AAAMGEyeBarrierSmall | 0E152D Skyrim | MSTT | MGEyeBarrierSmallTall.nif | none |  | 2 in 1; 1 |
| spell barrier | MG07LabyrinthianMorokeiBarrier | 0F7567 Skyrim | ACTI | FXLabyrinthianBarrier.nif | mg07labyrinthianbarrierscript |  | 0 in 0; 2 |
| spell barrier | MGEyeBarrierLarge | 10F818 Skyrim | ACTI | MGEyeBarrierLarge.nif | none |  | 0 in 0; 1 |
| spell barrier | DLC1ForebearsBarrierControl | 003B94 Dawnguard | ACTI | CasStoneBarrierSocket01.nif | dlc1vq03barrierpylonscript |  | 0 in 0; 1 |
| barricade that is broken down | StockadeBarricade01Activator | 071E62 Skyrim | ACTI | StockadeBarricade01.nif | stockadebarricade01activatorscript | 125 | 0 in 0; 115 |
| barricade that is broken down | StockadeBarricade01ActivatorLight_SN | 046EC6 Skyrim | ACTI | StockadeBarricade01.nif | stockadebarricade01activatorscript | 150 | 0 in 0; 16 |
| cocoon that bursts | ChaurusCocoon | 01AADC Dawnguard | ACTI | ChaurusCocoon.nif | dlc1chauruscocoonscript | 10000000 | 31 in 5; 56 |
| ice that breaks off a frozen creature | DLC1FalmerTempleIceChaurusPose01 | 01240B Dawnguard | ACTI | DLC1CharusFrozenInIcePose01.nif | dlc1_bf_icechunkscript | 100 | 13 in 1; 0 |
| ice that breaks off a frozen creature | DLC1FalmerTempleIceFalmerPose01 | 01240C Dawnguard | ACTI | DLC1Falmer_VampFrozenPose01.nif | dlc1_bf_icechunkscript | 100 | 10 in 1; 0 |
| ice that breaks off a frozen creature | DLC1CharusFrozenInIcePose01 | 016127 Dawnguard | ACTI | DLC1CharusFrozenInIcePose01.nif | dlc1_bf_icechunkscript | 100 | 0 in 0; 8 |
| ice that breaks off a frozen creature | DLC1FalmerTempleIceFalmerPose02 | 01240D Dawnguard | ACTI | DLC1Falmer_VampFrozenPose02.nif | dlc1_bf_icechunkscript | 100 | 6 in 1; 0 |
| ice that breaks off a frozen creature | DLC1FalmerTempleIceFalmerPose03 | 01240E Dawnguard | ACTI | DLC1Falmer_VampFrozenPose03.nif | dlc1_bf_icechunkscript | 100 | 5 in 1; 0 |
| ice that breaks off a frozen creature | DLC1Falmer_VampFrozenPose02 | 015FD5 Dawnguard | ACTI | DLC1Falmer_VampFrozenPose02.nif | dlc1_bf_icechunkscript | 100 | 0 in 0; 5 |
| ice that breaks off a frozen creature | DLC1Falmer_VampFrozenPose01 | 015FD4 Dawnguard | ACTI | DLC1Falmer_VampFrozenPose01.nif | dlc1_bf_icechunkscript | 100 | 0 in 0; 5 |
| ice that breaks off a frozen creature | DLC1Falmer_VampFrozenPose03 | 015FD7 Dawnguard | ACTI | DLC1Falmer_VampFrozenPose03.nif | dlc1_bf_icechunkscript | 100 | 0 in 0; 4 |
| cage or cell door | ImpJailDoor01 | 040BB2 Skyrim | DOOR | ImpJailDoor01.nif | none |  | 140 in 34; 5 |
| cage or cell door | MetalCageLongGate01 | 0CE0AB Skyrim | DOOR | MetalCageLongGate01.nif | none |  | 18 in 5; 8 |
| cage or cell door | MetalCageDoor01 | 0AA043 Skyrim | DOOR | MetalCageDoor01.nif | none |  | 18 in 9; 2 |
| cage or cell door | ImpJailDoor01PRISONER | 0AA785 Skyrim | DOOR | ImpJailDoor01.nif | defaultprisonerdoorscript |  | 19 in 8; 0 |
| cage or cell door | ImpJailDoor02 | 0163F0 Skyrim | DOOR | ImpJailDoor02.nif | none |  | 16 in 3; 0 |
| cage or cell door | WRJailDoor01 | 0A7613 Skyrim | DOOR | WRJailDoor01.nif | none |  | 6 in 0; 0 |
| cage or cell door | ImpWallcage01 | 052E9D Skyrim | DOOR | ImpWallcage01.nif | none |  | 4 in 4; 1 |
| cage or cell door | ImpJailDoor01NoSearch | 0FE52E Skyrim | DOOR | ImpJailDoor01.nif | none |  | 4 in 1; 0 |
| cage or cell door | FarmhouseJailDoor01 | 0EC563 Skyrim | DOOR | FarmhouseJailDoor01.nif | none |  | 3 in 0; 0 |
| cage or cell door | SJailDoor02Load | 0E3E3F Skyrim | DOOR | SDoorJail02Load.nif | none |  | 1 in 0; 1 |
| cage or cell door | ImpJailDoorNoName | 06AE73 Skyrim | DOOR | ImpJailDoor01.nif | none |  | 0 in 0; 2 |
| cage or cell door | MetalCageDoor01NoName | 10AA96 Skyrim | DOOR | MetalCageDoor01.nif | none |  | 0 in 0; 1 |
| cage or cell door | RifRmSmBaseWallGrate01Act | 0E8218 Skyrim | DOOR | RifRmSmBaseWallGrate01.nif | none |  | 1 in 0; 0 |
| cage or cell door | ImpJailDoor01MinUse | 0C0088 Skyrim | DOOR | ImpJailDoor01.nif | none |  | 0 in 0; 1 |
| cage or cell door | RifRmSmBaseWallGrate01 | 0AB469 Skyrim | DOOR | RifRmSmBaseWallGrate01.nif | none |  | 1 in 0; 0 |
| socket for a carried thing | ApoScryeTrigger01 | 029EE8 Dragonborn | ACTI | ApoScryeTrigger01.nif | dlc2defaultslotteditemactivatorscript |  | 35 in 6; 0 |
| socket for a carried thing | CR12UnderforgeEmptyTotemSlot | 0EC19D Skyrim | ACTI | no mesh | cr12totemslotscript |  | 3 in 0; 0 |
| socket for a carried thing | DLC2DweDynamoTrigger01 | 02865C Dragonborn | ACTI | DweDynamoTrigger01.nif | dlc2defaultslotteditemactivatorscript |  | 3 in 1; 0 |
| socket for a carried thing | SarcophagusSkullLock01 | 0A3440 Skyrim | ACTI | SarcophagusSkullLock01.nif | sarcophagusskulllock01script |  | 2 in 1; 0 |
| statue puzzle struck by the right weapon | DLC1DBDunMageStatue | 01737D Dragonborn | ACTI | CombatPuzzle01.nif | dlc1dunstatuehitscript |  | 1 in 1; 0 |
| statue puzzle struck by the right weapon | DLC1DBDunArcherStatue | 01737C Dragonborn | ACTI | CombatPuzzle01.nif | dlc1dunstatuehitscript |  | 1 in 1; 0 |
| statue puzzle struck by the right weapon | DLC1DBDunMeleeStatue | 01737A Dragonborn | ACTI | CombatPuzzle01.nif | dlc1dunstatuehitscript |  | 1 in 1; 0 |
| torch taken from the wall | RemovableTorchSconce01 | 09151E Skyrim | ACTI | RemovableTorchSconce01.nif | removabletorchsconce01script |  | 274 in 36; 35 |
| font that heals or restores | ApoHeadScone03ACT | 03D442 Dragonborn | ACTI | ApoHeadScone03Ani.nif | dlc2apofontactscript |  | 47 in 5; 2 |
| font that heals or restores | ApoHeadScone02ACT | 03D441 Dragonborn | ACTI | ApoHeadScone02Ani.nif | dlc2apofontactscript |  | 40 in 5; 4 |
| font that heals or restores | ApoMouthSconce03ACT | 03D43A Dragonborn | ACTI | ApoMouthSconce03Ani.nif | dlc2apofontactscript |  | 35 in 6; 0 |
| font that heals or restores | ApoMouthSconce02ACT | 03D440 Dragonborn | ACTI | ApoMouthSconce02Ani.nif | dlc2apofontactscript |  | 33 in 6; 0 |
| font that heals or restores | ApoHeadScone03 | 03A4BC Dragonborn | MSTT | ApoHeadScone03.nif | none |  | 0 in 0; 1 |
| shackle or wall chain | ImperialWallShackle01 | 06F791 Skyrim | DOOR | ImperialWallShackle01.nif | none |  | 89 in 21; 3 |
| plant that shuts when touched | Caveworm3Group | 0037D8 Dawnguard | ACTI | Caveworm3Group.nif | dlc1cavewormtriggerscript |  | 4 in 1; 37 |
| plant that shuts when touched | DLC1CavewormTriggerControl | 0074C8 Dawnguard | ACTI | no mesh | dlc1cavewormtriggercontrolscript |  | 2 in 1; 34 |
| plant that shuts when touched | CavewormSmall | 0037D9 Dawnguard | ACTI | CavewormSmall.nif | dlc1cavewormtriggerscript |  | 1 in 1; 23 |
| plant that shuts when touched | CavewormLarge | 0037DA Dawnguard | ACTI | CavewormLarge.nif | dlc1cavewormtriggerscript |  | 0 in 0; 20 |
<!-- /table -->

## 3. How easy the 30 most used triggers are to see

### What was found

- **The tripwire is the easiest trigger to see.** Its rope is only 2 cm thick, but it is nearly twice as light as the floor behind it (41 against 23 of 100), and its difference in colour, 22, is the largest of all 30. It hangs 27 cm up, across a way about 2 m wide.
- **The stone plate is the hardest.** Its difference in colour from the floor is 2, about the least an eye can pick out. The player finds it by its shape: a square slab 1.3 m wide, with a raised rim.
- **The metal plate and the bear trap are plain to see.** Both differ from the floor by about 10, and both are lighter than it. The Dwemer plate, at 8, is darker than its floor.
- **Triggers are not put in the dark.** Every common trigger stands in about the same light as the rest of its dungeon: 49% to 56% of the floor in the same cells is darker than the spots of the tripwires, stone plates and metal plates. The nearest lamp is 4 to 5 m away. Levers and pull bars stand in better light than most of their dungeon.
- **The danger is close.** The nearest trap that a wire or a plate fires is about 4 m from it, and 6 m for the Dwemer plate, so the player sees what is happening before or as it arrives.
- **A plate can be walked round.** The way is about 2.4 m wide where a stone plate lies, and the plate covers 1.3 m of it.
- **To make ours harder to spot than vanilla's,** the wire has the most room to change: its colour first, then its height and the light on it. The stone plate is already close to the limit by colour, so only its rim and outline are left to hide.

### How it was measured

- **Which 30.** The triggers and hand controls that Skyrim, Dawnguard and Dragonborn place most often, indoors and out together. Invisible trigger volumes are left out, for they have nothing to see, and so are pieces with no mesh.
- **Size.** The mesh as it is drawn, in centimetres (70 game units to the metre). A mesh with an arm or a rope is measured with it.
- **Colour.** Points were laid over the trigger's surfaces and over every static piece within 1.4 m of it, about one each 23 cm. Each point took the colour of its texture there and the vertex colour painted on the mesh. The two averages were compared in CIE Lab, where lightness runs from 0 (black) to 100 (white). The difference in colour counts lightness and hue together: about 2 is the least that a person sees side by side, 5 is plain when looked for, and 10 or more is seen at a glance. For plates and wires the surroundings are the floor alone. The colour is that of the surface before light falls on it, so it does not count bumps, shine or shadow.
- **Light.** The cell's ambient colour, plus every lamp that starts lit and reaches the spot, each fading evenly to nothing at its radius. Walls between the lamp and the spot are not looked at, so these are upper figures. A light of 1 shows a texture at its full colour. The exact fall of a lamp's light in the game's shader is not readable from the records.
- **The danger.** The straight distance from the trigger to the nearest trap that its links fire, in the same cell. A bear trap or a fire plate is itself the danger.
- **Width of the way.** Twice the distance from the middle of the trigger to the nearest edge of the walking mesh, given only for triggers that lie on the floor. The mesh stops short of the walls, so the real gap is a little wider. A plate in a corner reads as narrower than its corridor.
- One row for each placed trigger is in [skyrim-measured-triggers.jsonl](skyrim-measured-triggers.jsonl).

<!-- table:trigger lost -->
Every mesh and texture was read.
<!-- /table -->

### Size and colour

<!-- table:trigger looks -->
| Trigger | Kind | Placed in dungeons; outdoors | Size, cm (wide x deep x high) | Lightness, 0 to 100: its own, on its surroundings' | Difference in colour: middle (half lie between) |
|---|---|---|---|---|---|
| TrapBoneAlarmVertical | bone alarm | 113; 65 | 43 x 29 x 289 | 31 on 24 | 10.1 (6.8 to 13.0) |
| BearTrap01 | bear trap | 95; 77 | 116 x 74 x 10 | 30 on 24 | 9.8 (8.2 to 10.9) |
| NorPullChain01 | pull chain | 145; 6 | 47 x 32 x 127 | 38 on 28 | 10.6 (9.2 to 12.2) |
| TrapStonePressurePlate02 | pressure plate | 138; 5 | 133 x 134 x 21 | 28 on 29 | 2.1 (1.4 to 3.4) |
| NorLever01 | lever | 99; 15 | 90 x 44 x 108 | 40 on 28 | 14.7 (12.7 to 17.0) |
| TrapNorFirePlate01 | fire plate | 97; 0 | 183 x 183 x 7 | 31 on 30 | 2.9 (2.5 to 4.2) |
| TrapTripwire01 | tripwire | 63; 20 | 278 x 6 x 55 | 41 on 23 | 21.9 (19.1 to 23.9) |
| TrapNorFirePlateSafe01 | safe floor plate | 80; 0 | 183 x 183 x 7 | 33 on 29 | 5.2 (2.7 to 6.4) |
| TrapPressurePlateMetal01 | pressure plate | 70; 6 | 93 x 93 x 10 | 31 on 23 | 10.5 (7.8 to 11.8) |
| TrapNorPressurePedestal01 | weight pedestal | 69; 3 | 103 x 101 x 134 | 26 on 28 | 4.7 (3.4 to 6.0) |
| MetalLever01 | lever | 47; 20 | 90 x 44 x 108 | 16 on 24 | 8.7 (6.5 to 11.3) |
| TrapPressurePlateDwe01 | pressure plate | 57; 7 | 90 x 90 x 7 | 28 on 36 | 7.8 (5.1 to 9.1) |
| NorPullBar01 | pull bar | 55; 2 | 42 x 30 x 43 | 24 on 27 | 6.4 (5.2 to 8.3) |
| GenPullChain01 | pull chain | 51; 1 | 26 x 34 x 124 | 26 on 22 | 7.2 (5.7 to 9.2) |
| TrapTriggerHinge | tension trigger on a door or lid | 45; 4 | 25 x 31 x 64 | 30 on 28 | 5.5 (4.4 to 7.0) |
| DweLever01 | lever | 30; 15 | 90 x 44 x 108 | 19 on 34 | 19.1 (11.6 to 20.4) |
| DweButton01 | button | 32; 3 | 63 x 71 x 111 | 18 on 29 | 15.2 (14.4 to 21.5) |
| DLC2VahloksTombTrapPlate | fire plate | 33; 0 | 183 x 183 x 7 | 31 on 35 | 4.1 (2.9 to 5.4) |
| DLC2dunKolbjornPressureTile | pressure plate | 25; 0 | 183 x 183 x 7 | 33 on 33 | 3.5 (3.5 to 3.6) |
| TrapBoneAlarmHorizontal | bone alarm | 5; 17 | 405 x 25 x 89 | 35 on 26 | 10.0 (10.0 to 15.0) |
| TrapPressurePlateSkyhaven02 | pressure plate | 0; 20 | 90 x 90 x 7 | outdoors only | none measured |
| TrapPressurePlateSkyhaven01 | pressure plate | 0; 18 | 90 x 90 x 7 | outdoors only | none measured |
| TrapPressurePlateSkyhaven05 | pressure plate | 0; 17 | 90 x 90 x 7 | outdoors only | none measured |
| ImpButton01 | button | 16; 0 | 55 x 55 x 13 | 20 on 25 | 5.8 (3.6 to 9.0) |
| DweLever02 | lever | 6; 9 | 108 x 44 x 90 | 19 on 31 | 17.6 (14.7 to 19.9) |
| TrapPressurePlateSkyhaven03 | pressure plate | 0; 13 | 90 x 90 x 7 | outdoors only | none measured |
| DwePipeValve01 | valve | 10; 0 | 109 x 109 x 126 | 17 on 26 | 13.0 (11.2 to 15.3) |
| GenPullBar01 | pull bar | 9; 0 | 43 x 24 x 43 | 28 on 25 | 5.7 (4.2 to 8.3) |
| DLC2ToldarsTombPuzzlePlate | fire plate | 9; 0 | 183 x 183 x 7 | 31 on 34 | 2.2 (1.4 to 2.6) |
| DLC1FalmerPullChain01 | pull chain | 2; 6 | 42 x 40 x 130 | 20 on 23 | 6.5 |
<!-- /table -->

<!-- table:wire height -->
The wire stands 27 (19 to 38) cm above the floor under it, over 63 placed wires.
<!-- /table -->

### Light, width of the way and the distance to the danger

<!-- table:trigger light -->
| Trigger | Light where it stands: middle (half lie between) | Of that, the even light of the cell | Light on the middle bit of floor in the same cells | Share of the cell's floor that is darker than its spot | Metres to the nearest lamp | Metres the walkable way is wide there | Metres to the nearest trap it fires | Of them linked to a trap |
|---|---|---|---|---|---|---|---|---|
| TrapBoneAlarmVertical | 0.44 (0.26 to 0.67) | 0.18 | 0.41 | 54% | 4.7 (3.1 to 6.2) |  | none measured | 0 |
| BearTrap01 | 0.37 (0.23 to 0.56) | 0.20 | 0.35 | 51% | 4.5 (3.0 to 6.2) | 1.6 (0.9 to 2.6) | none measured | 0 |
| NorPullChain01 | 0.48 (0.27 to 0.62) | 0.23 | 0.36 | 58% | 3.3 (1.9 to 5.0) |  | 4.1 (3.2 to 5.9) | 15 |
| TrapStonePressurePlate02 | 0.40 (0.23 to 0.57) | 0.23 | 0.32 | 56% | 4.2 (2.8 to 5.7) | 2.4 (1.6 to 3.6) | 4.1 (2.9 to 5.5) | 138 |
| NorLever01 | 0.55 (0.32 to 0.76) | 0.23 | 0.36 | 62% | 3.4 (1.8 to 4.7) |  | 4.8 (3.7 to 7.4) | 14 |
| TrapNorFirePlate01 | 0.20 (0.19 to 0.41) | 0.19 | 0.30 | 41% | 7.0 (4.7 to 10.2) | 2.2 (1.5 to 3.6) | none measured | 0 |
| TrapTripwire01 | 0.32 (0.25 to 0.54) | 0.22 | 0.35 | 49% | 4.7 (3.6 to 7.1) | 2.1 (1.6 to 2.8) | 4.2 (3.0 to 9.5) | 62 |
| TrapNorFirePlateSafe01 | 0.24 (0.19 to 0.44) | 0.19 | 0.30 | 45% | 6.6 (4.1 to 8.5) | 2.1 (1.2 to 3.2) | none measured | 0 |
| TrapPressurePlateMetal01 | 0.33 (0.23 to 0.52) | 0.23 | 0.32 | 52% | 4.5 (2.7 to 6.3) | 2.6 (1.9 to 4.0) | 4.0 (3.4 to 5.1) | 59 |
| TrapNorPressurePedestal01 | 0.45 (0.27 to 0.67) | 0.23 | 0.34 | 59% | 3.7 (2.8 to 5.6) |  | 3.5 (2.8 to 5.6) | 20 |
| MetalLever01 | 0.49 (0.37 to 0.66) | 0.14 | 0.32 | 68% | 3.3 (2.6 to 4.2) |  | 1.9 | 3 |
| TrapPressurePlateDwe01 | 0.36 (0.17 to 0.53) | 0.14 | 0.38 | 47% | 6.4 (4.9 to 10.9) | 2.8 (1.7 to 4.0) | 6.0 (4.0 to 7.9) | 50 |
| NorPullBar01 | 0.73 (0.52 to 1.00) | 0.23 | 0.36 | 79% | 1.6 (0.8 to 2.9) |  | 3.1 (3.0 to 5.4) | 8 |
| GenPullChain01 | 0.41 (0.26 to 0.67) | 0.22 | 0.32 | 59% | 3.3 (2.0 to 4.2) |  | none measured | 0 |
| TrapTriggerHinge | 0.43 (0.29 to 0.64) | 0.23 | 0.36 | 60% | 3.4 (2.2 to 5.5) |  | 2.9 (2.1 to 3.9) | 43 |
| DweLever01 | 0.52 (0.31 to 0.73) | 0.14 | 0.37 | 67% | 4.9 (3.0 to 7.6) |  | 2.3 (1.2 to 6.1) | 11 |
| DweButton01 | 0.42 (0.26 to 0.77) | 0.14 | 0.34 | 59% | 3.7 (2.5 to 9.7) |  | 7.0 (6.4 to 9.8) | 8 |
| DLC2VahloksTombTrapPlate | 0.64 (0.60 to 0.68) | 0.23 | 0.44 | 77% | 8.7 (7.1 to 9.7) | 2.0 (1.7 to 2.4) | none measured | 0 |
| DLC2dunKolbjornPressureTile | 0.41 (0.33 to 0.44) | 0.23 | 0.36 | 55% | 7.3 (6.8 to 8.6) | 7.6 (6.1 to 8.9) | none measured | 0 |
| TrapBoneAlarmHorizontal | 0.64 (0.57 to 0.88) | 0.23 | 0.41 | 75% | 2.3 (2.1 to 3.2) |  | none measured | 0 |
| ImpButton01 | 0.42 (0.30 to 0.65) | 0.23 | 0.40 | 51% | 3.9 (2.9 to 6.5) |  | none measured | 0 |
| DweLever02 | 0.50 (0.34 to 0.88) | 0.15 | 0.50 | 54% | 3.5 (2.9 to 8.2) |  | 3.9 | 3 |
| DwePipeValve01 | 0.49 (0.18 to 0.56) | 0.16 | 0.38 | 46% | 3.4 (2.7 to 7.0) |  | 7.3 (4.5 to 8.0) | 5 |
| GenPullBar01 | 0.51 (0.24 to 0.77) | 0.21 | 0.40 | 60% | 2.8 (1.1 to 6.3) |  | 3.7 (3.5 to 4.1) | 4 |
| DLC2ToldarsTombPuzzlePlate | 0.41 (0.35 to 0.47) | 0.23 | 0.44 | 47% | 10.4 (9.2 to 10.6) | 2.9 (2.6 to 3.1) | 2.3 (2.3 to 2.3) | 9 |
| DLC1FalmerPullChain01 | 0.67 | 0.04 | 0.04 | 97% | 0.5 |  | none measured | 0 |
<!-- /table -->

## 5. How creatures are made to burst out

### What was found

- **Draugr are half of all ambushes.** They are 545 of the 1,089 creatures that wait indoors, 404 of them upright in a wall niche. Dwemer spiders in wall pipes come next (102), then skeletons (54) and Dwemer spheres in wall ports (52).
- **Each kind has its own hiding place.** Falmer come out of holes in the wall, frostbite spiders drop from the ceiling, rieklings and ash spawn rise from the ground, lurkers from the water, gargoyles from statues, chaurus hunters from cocoons and dragon priests from coffins.
- **The usual trigger is an unseen volume,** for 766 of the 1,089. Another 189 have nothing linked to them. The rest wake to a thing taken, a barrel, a pedestal, a lever or a pull chain.
- **They burst out close.** The middle draugr stands 4.4 m from the edge of the volume that wakes it, and at least a quarter of the draugr are already inside their volume when the player steps into it. Dwemer spiders and spheres come out right beside him. Spiders on the ceiling (7.8 m), dragon priests (10.8 m) and lurkers (14.3 m) give the player more room.
- **More than half wake alone.** Of the 480 triggers that wake somebody, 266 wake one creature, 124 wake two and 90 wake three or more.
- **Bandits hardly ever ambush.** Only 30 bandits, smugglers and hunters indoors carry the script, and most of those lie asleep, sit, or stand at a spot until the player comes near. No bandit bursts out of a hiding place. People who are to surprise the player are mostly switched off and brought in later: 76 bandits and 63 soldiers.

<!-- table:ambush total -->
Of the 4412 living creatures placed indoors, 3657 are hostile or wait in ambush, and 1089 of those (30%) carry an ambush script, in 109 dungeons and other interiors. One trigger wakes one creature 266 times, two 124 times, three 46 times and four or more 44 times, so 634 creatures wake with company. 253 have a delay between the trigger and the waking, of 1 s in the middle. 386 more wait outdoors.
<!-- /table -->

### How it is built

- **One script does it for nearly all.** `masterAmbushScript` sits on the creature. While it waits its aggression is 0, so it starts no fight. Four events wake it: something activates it, something hits it, it gets up from the furniture that it waits in, or it is drawn into a fight. The script then sets its aggression to 2 (it attacks enemies and neutrals on sight), sets a variable that its package reads so that it stops waiting, and activates up to three things linked to it, such as the lid of its coffin. It does this once, and it goes back to waiting when the cell resets.
- **The trigger is an unseen box.** `defaultActivateSelf` on a trigger volume activates the volume itself once, when somebody walks in. The creature lists the volume as its activate parent, with a delay if the designer gave one. Of the 427 such volumes that wake an indoor creature, 390 answer to the player alone, 35 also to his followers and summoned creatures, and two to anybody. Three wait until the player has reached level 15 or 25.
- **The waiting place is a piece of furniture.** The creature is linked to an invisible furniture marker with its own way in and way out: the niche, the coffin, the pipe, the hole, the ceiling. The burst that the player sees is the animation for leaving that furniture.
- **The lid or the wall is a second piece.** A stone lid, pipe cap or wall port stands in front, and the creature activates it as it wakes. A draugr in a niche with no lid is in plain sight all along.
- **Four creatures have additions.** The gargoyle is a ghost inside a statue until the statue is activated, so it cannot be hurt early. The riekling's barrel wakes it when the barrel is hit or activated. The chaurus hunter waits in a cocoon, which bursts when it is hit or signalled and adds a splash of slime. The dragon priest's glow is held back until it rises, so that it does not show through the lid.
- **Sneaking does not help.** The volume asks only who walks in, never whether he was seen or heard. The creatures with nothing linked are different: nothing in the script wakes them but a blow, a fight or getting up of their own accord, so a sneaking player can kill them where they wait.

### How it was measured

Every living creature placed indoors was read with its base record, its templates and its lists. A creature counts as an ambusher when a script with "ambush" in its name is on any of these. Its waiting place is the furniture or marker it is linked to. What wakes it is the nearest thing that leads to it through activate parents and links. The distance runs in a straight line from the nearest side of the waking volume to the creature: 0 means that it stands inside its own volume. One row for each creature is in [skyrim-measured-ambushes.jsonl](skyrim-measured-ambushes.jsonl). How fast each creature leaves its furniture is in its animation files and was not measured.

### Creature by creature

<!-- table:ambush who -->
| Creature | Indoors | Dungeons | Outdoors | Where they wait | What wakes them | Metres from the edge of the waking volume to the creature: middle (half lie between) |
|---|---|---|---|---|---|---|
| draugr | 545 | 38 | 23 | upright in a wall niche 404, in a coffin 67, seated, still as the dead 44, standing at a spot 23 | walking into an unseen volume 371, nothing linked 111, taking a thing 19, another creature waking 13 | 4.4 (0.0 to 10.4), 371 measured |
| Dwemer spider | 102 | 13 | 0 | in a wall pipe 102 | walking into an unseen volume 64, nothing linked 22, a cube pedestal 10, a button 3 | 0.0 (0.0 to 3.9), 64 measured |
| skeleton | 54 | 9 | 115 | under the ground 22, seated, still as the dead 17, in a coffin 10, seated 3 | walking into an unseen volume 36, nothing linked 12, another creature waking 4, a lever 2 | 2.4 (0.0 to 9.2), 36 measured |
| Dwemer sphere | 52 | 14 | 1 | in a wall port 52 | walking into an unseen volume 31, nothing linked 12, a cube pedestal 5, opening a chest or coffin 2 | 0.0 (0.0 to 5.0), 31 measured |
| ghost of a person | 43 | 3 | 0 | behind a wall it breaks or walks through 21, standing at a spot 18, seated 4 | walking into an unseen volume 43 | 9.5 (5.0 to 16.6), 43 measured |
| riekling | 42 | 6 | 14 | under the snow or ground 33, standing at a spot 9 | walking into an unseen volume 25, its barrel, hit or opened 17 | 0.0 (0.0 to 0.7), 25 measured |
| Falmer | 38 | 11 | 12 | in a wall hole 32, standing at a spot 6 | walking into an unseen volume 33, nothing linked 5 | 6.0 (2.3 to 9.6), 33 measured |
| frostbite or bred spider | 33 | 17 | 6 | on the ceiling 28, where it stands 3, standing at a spot 2 | walking into an unseen volume 29, nothing linked 3, opening a door 1 | 7.8 (2.7 to 12.4), 29 measured |
| bandit, smuggler or hunter | 30 | 7 | 26 | lying asleep 10, seated 9, standing at a spot 6, asleep in a bed 4 | walking into an unseen volume 27, nothing linked 3 | 4.9 (0.4 to 10.0), 27 measured |
| ash spawn | 27 | 4 | 16 | under the ground 25, where it stands 2 | walking into an unseen volume 22, another creature waking 3, nothing linked 2 | 0.9 (0.0 to 5.3), 22 measured |
| mage or cultist | 25 | 3 | 12 | lying asleep 10, seated 6, standing at a spot 6, where it stands 2 | walking into an unseen volume 21, nothing linked 4 | 1.2 (0.0 to 6.6), 21 measured |
| gargoyle | 15 | 5 | 2 | as a statue 15 | its own statue, signalled 15 | none measured |
| Dwemer centurion | 13 | 8 | 4 | in its standing frame 7, where it stands 5, upright in a wall niche 1 | nothing linked 5, walking into an unseen volume 4, a cube pedestal 2, another creature waking 1 | 0.0 (0.0 to 18.4), 4 measured |
| Dark Brotherhood guardian | 12 | 1 | 0 | behind a wall it breaks or walks through 12 | walking into an unseen volume 12 | 11.1 (5.8 to 17.9), 12 measured |
| soldier or agent | 11 | 3 | 5 | seated 5, standing at a spot 4, asleep in a bed 2 | walking into an unseen volume 7, nothing linked 4 | 5.7 (4.8 to 10.1), 7 measured |
| chaurus hunter | 10 | 6 | 27 | in a cocoon 6, in a wall hole 3, standing at a spot 1 | walking into an unseen volume 10 | 0.3 (0.0 to 5.9), 10 measured |
| dragon priest | 8 | 8 | 2 | in a coffin 8 | walking into an unseen volume 6, nothing linked 2 | 10.8 (6.4 to 18.8), 6 measured |
| lurker | 8 | 6 | 11 | under the water 8 | walking into an unseen volume 7, nothing linked 1 | 14.3 (5.6 to 14.8), 7 measured |
| Dwemer ballista | 8 | 2 | 0 | folded in the floor 5, standing at a spot 2, where it stands 1 | walking into an unseen volume 5, nothing linked 3 | 0.5 (0.0 to 9.9), 5 measured |
| other person | 3 | 3 | 54 | seated 3 | walking into an unseen volume 3 | 5.6 (0.0 to 19.3), 3 measured |
| boar | 3 | 1 | 0 | standing at a spot 3 | walking into an unseen volume 3 | 0.0 (0.0 to 0.0), 3 measured |
| chaurus | 2 | 1 | 2 | upright in a wall niche 2 | walking into an unseen volume 2 | 7.5 (7.0 to 8.1), 2 measured |
| beast | 2 | 2 | 13 | standing at a spot 2 | walking into an unseen volume 2 | 9.2 (0.0 to 18.5), 2 measured |
| ice wraith | 2 | 2 | 16 | in the ice 2 | walking into an unseen volume 2 | 11.8 (7.8 to 15.7), 2 measured |
| spriggan | 1 | 1 | 25 | in a tree 1 | walking into an unseen volume 1 | 0.0 (0.0 to 0.0), 1 measured |
<!-- /table -->

### Waiting place by waiting place

<!-- table:ambush where -->
| Where they wait | Indoors | Dungeons | Who | What wakes them | Metres from the edge of the waking volume |
|---|---|---|---|---|---|
| upright in a wall niche | 408 | 37 | draugr 404, chaurus 2, Dwemer centurion 1, skeleton 1 | walking into an unseen volume 270, nothing linked 87, taking a thing 18 | 3.1 (0.0 to 9.3), 270 measured |
| in a wall pipe | 102 | 13 | Dwemer spider 102 | walking into an unseen volume 64, nothing linked 22, a cube pedestal 10 | 0.0 (0.0 to 3.9), 64 measured |
| in a coffin | 85 | 24 | draugr 67, skeleton 10, dragon priest 8 | walking into an unseen volume 61, nothing linked 19, lifting the prize from its pedestal 3 | 7.0 (3.7 to 16.1), 61 measured |
| standing at a spot | 82 | 22 | draugr 23, ghost of a person 18, riekling 9, bandit, smuggler or hunter 6 | walking into an unseen volume 72, a pull chain 3, nothing linked 3 | 6.1 (0.0 to 10.1), 72 measured |
| seated, still as the dead | 61 | 19 | draugr 44, skeleton 17 | walking into an unseen volume 58, nothing linked 3 | 3.8 (0.0 to 9.3), 58 measured |
| in a wall port | 52 | 14 | Dwemer sphere 52 | walking into an unseen volume 31, nothing linked 12, a cube pedestal 5 | 0.0 (0.0 to 5.0), 31 measured |
| under the ground | 47 | 7 | ash spawn 25, skeleton 22 | walking into an unseen volume 28, nothing linked 10, another creature waking 7 | 0.9 (0.0 to 8.3), 28 measured |
| in a wall hole | 35 | 12 | Falmer 32, chaurus hunter 3 | walking into an unseen volume 30, nothing linked 5 | 4.8 (2.1 to 7.8), 30 measured |
| behind a wall it breaks or walks through | 33 | 2 | ghost of a person 21, Dark Brotherhood guardian 12 | walking into an unseen volume 33 | 15.5 (10.2 to 21.0), 33 measured |
| under the snow or ground | 33 | 6 | riekling 33 | its barrel, hit or opened 17, walking into an unseen volume 16 | 0.1 (0.0 to 6.5), 16 measured |
| seated | 30 | 11 | bandit, smuggler or hunter 9, mage or cultist 6, soldier or agent 5, ghost of a person 4 | walking into an unseen volume 25, nothing linked 5 | 1.1 (0.0 to 5.6), 25 measured |
| on the ceiling | 28 | 16 | frostbite or bred spider 28 | walking into an unseen volume 27, opening a door 1 | 7.9 (2.7 to 13.5), 27 measured |
| where it stands | 22 | 15 | draugr 7, Dwemer centurion 5, frostbite or bred spider 3, mage or cultist 2 | nothing linked 15, walking into an unseen volume 5, another creature waking 1 | 9.1 (8.5 to 16.2), 5 measured |
| lying asleep | 20 | 1 | bandit, smuggler or hunter 10, mage or cultist 10 | walking into an unseen volume 19, nothing linked 1 | 0.7 (0.1 to 1.8), 19 measured |
| as a statue | 15 | 5 | gargoyle 15 | its own statue, signalled 15 | none measured |
| under the water | 8 | 6 | lurker 8 | walking into an unseen volume 7, nothing linked 1 | 14.3 (5.6 to 14.8), 7 measured |
| in its standing frame | 7 | 5 | Dwemer centurion 7 | walking into an unseen volume 3, nothing linked 2, a button 1 | 0.0 (0.0 to 18.4), 3 measured |
| asleep in a bed | 7 | 5 | bandit, smuggler or hunter 4, soldier or agent 2, mage or cultist 1 | walking into an unseen volume 5, nothing linked 2 | 12.1 (8.7 to 12.6), 5 measured |
| in a cocoon | 6 | 5 | chaurus hunter 6 | walking into an unseen volume 6 | 0.0 (0.0 to 0.2), 6 measured |
| folded in the floor | 5 | 1 | Dwemer ballista 5 | walking into an unseen volume 3, nothing linked 2 | 9.9 (0.5 to 11.7), 3 measured |
| in the ice | 2 | 2 | ice wraith 2 | walking into an unseen volume 2 | 11.8 (7.8 to 15.7), 2 measured |
| in a tree | 1 | 1 | spriggan 1 | walking into an unseen volume 1 | 0.0 (0.0 to 0.0), 1 measured |
<!-- /table -->

### Creatures that are not there at first

Another way to surprise the player is to place the creature switched off and to switch it on later. These hostile creatures carry no ambush script and are off, by their own record or by the parent that switches them, when the player first comes.

<!-- table:ambush late -->
| Creature | Not there at first | Brought in by a linked trigger | By a quest, a script or nothing that is linked |
|---|---|---|---|
| other person | 86 | 4 | 82 |
| bandit, smuggler or hunter | 76 | 9 | 67 |
| soldier or agent | 63 | 0 | 63 |
| draugr | 52 | 1 | 51 |
| mage or cultist | 40 | 2 | 38 |
| Falmer | 30 | 7 | 23 |
| frostbite or bred spider | 29 | 2 | 27 |
| skeleton | 23 | 1 | 22 |
| riekling | 21 | 0 | 21 |
| ghost of a person | 17 | 0 | 17 |
| Dwemer sphere | 12 | 6 | 6 |
| vampire | 11 | 0 | 11 |
| beast | 10 | 0 | 10 |
| Dwemer spider | 8 | 7 | 1 |
| hagraven | 7 | 0 | 7 |
| daedra | 6 | 1 | 5 |
| Dwemer ballista | 5 | 5 | 0 |
| Dwemer centurion | 2 | 1 | 1 |
| chaurus | 2 | 1 | 1 |
| lurker | 1 | 0 | 1 |
| ash spawn | 1 | 0 | 1 |
| All | 502 | 47 | 455 |
<!-- /table -->

## 6. What our installed dungeon mods add to the game's own traps and pieces

### What was found

- **The mods mostly reuse the game's own traps.** Eleven of the 16 mods with interiors place no trap or trigger base of their own. King of the Murkmire has the widest set: 11 trap and trigger bases that it places, in Xanmeer or swamp dress.
- **Only one trap in them hurts in a new way for our setting.** The vine and the Hist root of King of the Murkmire and Curse of Cipactli lash whoever comes near. They run on Dragonborn's tentacle script, for 100 to 350 damage by the level of the place, and they fit Black Marsh as they stand. Hot mud in King of the Murkmire is the game's lava under another look, at 150 at once and 15 a second for 4 s, the same at every level.
- **The Xanmeer pieces are ready to use.** Dart port, plate, pedestal, lever, puzzle lever, turning pillar, large gate and folding bridge all have Argonian meshes and run on the game's own scripts. The one new idea is the magic barrier that lets the bearer of a Vakka stone pass and shuts again behind him.
- **Sirenroot has the richest moving pieces, and hardly a base for them.** It is made of buttons and unseen volumes with a script on each placed piece: water that rises to lift the player, water on a timer, cubes that slide into steps, a lever whose handle breaks, gems moved between pedestals and climbs along a fixed line.
- **Wyrmstooth adds four things worth taking as ideas:** a room that floods, a lake that drains, draugr that keep coming out of fog behind him, and lightning that strikes a chain of points at random.
- **No mod has a better disarm.** Not one of their traps can be disarmed by hand, and none asks for a skill.

### How it was measured

- Eighteen plugins of the NewWorld profile have dungeons of their own or pieces made for dungeons. All of them were read into one index together with the game, by `python -m tools.dungeon_measure.index mods`, and measured by the same code as sections 1 and 2. A piece counts as the mod's own when its record is in the mod's plugin.
- **Vigilant, Glenmoril and Beyond Reach are not held.** They are not in the profile, in the mod folders or anywhere else on the build machine, so nothing about them can be read here.
- Damage steps rise with the level of the place, as in section 1. The dungeon count needs a location with a dungeon keyword, and most mods give their interiors none, so "4 in 0" means four pieces in interiors with no such mark.
- Most new set-ups in the mods are not new bases. They are plain triggers, buttons and levers with a script of the mod's own on the placed piece. The last table gives those, read from the scripts' sources. The sources of Project AHO and Nyhus are not held: AHO's rows rest on the function and property names in its compiled scripts and say less for it.

### What each mod uses

<!-- table:mods used -->
| Mod | Interiors of its own | Pieces of the game placed there, the most used | Pieces of its own placed there |
|---|---|---|---|
| Black Marsh | 24 | portcullis 21, spears 15, cage door of a bridge 3, lever 3, bear trap 1, tripwire 1 | none |
| Black Marsh North | 11 | portcullis 8, resonator 6, spinning blade on a rail 3, bone alarm 3, piston 2, pull chain 2 | none |
| Valenwood | 22 | portcullis 16, oil pool 7, lever 5, retractable bridge 3, hanging oil lamp 3, secret wall 1 | none |
| Xanmeer tileset | 0 | none | none |
| Ayleid resources | 0 | none | none |
| Depths of Skyrim | 6 | lever 2, retractable bridge 2, oil pool 1 | none |
| King of the Murkmire | 92 | spike bed 69, poison gas 63, flame jet 57, spears 56, poison flower 29, explosive gas 25 | dart port 76, tentacle 27, rotating pillar 20, swinging blade 18, lever 17, button 10, flame jet 9, lava 9 |
| Sirenroot | 12 | falling rock 53, secret wall 22, pressure plate 4 | button 63, lever 4 |
| Here There Be Monsters | 1 | none | valve 1 |
| Curse of Cipactli | 23 | explosive gas 17, bone alarm 10, falling rock 8, tripwire 2, lever 2, retractable bridge 2 | tentacle 4 |
| Bloodmoon dungeons | 44 | ballista or crossbow trap 3, bone alarm 3, trap door 2, hanging oil lamp 1, oil pool 1, falmer fence gate 1 | none |
| Solstheim dungeon pack | 16 | falling rock 34, dart port 22, pressure plate 21, spears 13, oil pool 13, spell trap with a soul gem 12 | none |
| Project AHO | 34 | pressure plate 28, lever 1 | pressure plate 113, valve 5, lever 1 |
| Caves of Morrowind | 22 | falling rock 33, portcullis 23, lava 21, pull chain 8, trigger volume for a trap 7, resonator 6 | lever 2 |
| Moonpath to Elsweyr | 15 | none | none |
| Wyrmstooth | 49 | oil pool 78, flame jet 66, falling rock 66, pressure plate 44, bone alarm 32, lever 19 | claw door ring 11, portcullis 1 |
| Nyhus | 53 | spears 14, portcullis 8, oil pool 7, lever 6, secret wall 5, pressure plate 4 | button 4 |
| Journey to Baan Malur | 239 | oil pool 6, spike bed 6, secret wall 5, lever 3, poison gas 2, lava 2 | spike bed 1, lever 1 |
<!-- /table -->

### Traps and triggers of the mods' own

<!-- table:mod traps -->
| Kind | Mod | Base | Id | Mesh | Script | What sets it off | Who sets it off, or who is hurt | How it is avoided or disarmed | Ready again | Damage, easiest to hardest | Indoors in dungeons; outdoors |
|---|---|---|---|---|---|---|---|---|---|---|---|
| swinging blade | Ayleid resources | ccBGS_ARTrapBladeSwinging01 | 000801 | ARTrapSwingingBlade01.nif | bladetrap, traphitbase | not placed indoors | any creature | none unless its lever stops it | yes, or it runs without end | 30, 40, 50, 60, 70, 80 (above level 10, 15, 20, 25, 30) | 0 in 0; 0 |
| dart port | King of the Murkmire | XanmeerTrapDartPortSingle01 | 056D58 | trapdartportsingle01.nif | darttrap | lever 4, pressure plate 1, weight pedestal 1 | any creature | none; empty the plate or cut the wire's line first | yes | 1 + 3 Poison Damage for 7 s, 1 + 4 Poison Damage for 13 s, 1 + 5 Poison Damage for 13 s, 2 + 5 Poison Damage for 14 s, 2 + 6 Poison Damage for 9 s, 3 + 6 Poison Damage for 9 s (above level 10, 15, 20, 25, 30) | 6 in 1; 0 |
| dart port | King of the Murkmire | XanmeerTrapDartPortSingle01Child | 056D59 | trapdartportsingle01.nif | none | lever 36, pressure plate 19, weight pedestal 13, nothing linked 2 | any creature | none; empty the plate or cut the wire's line first | yes | its parent port's dart | 70 in 1; 0 |
| flame jet | King of the Murkmire | XanmeerTrapFlamethrower01 | 06196F | TrapDartPortSingleDwe01.nif | trapflamethrower | lever 8, a scripted volume 1 | any creature | none | yes, 7 s a burst | 40, 40, 40, 40, 40, 40 Flames a second (above level 25, 30, 35, 40, 45) | 9 in 1; 0 |
| lava | King of the Murkmire | HotMudDamageTrigger | 0E157A | no mesh | dlc1ld_lavatriggerscript | always on; nothing linked 9 | any creature | none | always on | 150 Massive Fire Damage for 1 s + 15 Lingering Fire Damage for 4 s, the same at every level | 9 in 2; 3 |
| spike bed | King of the Murkmire | AYLDTrapLongSpikes01 | 099567 | ARTrapLongSpikes01.NIF | ccbgs_arspiketrapscript | fallen on | any creature that falls on it | none | always on | 40, 60, 70, 80, 90, 100 (above level 6, 10, 14, 18, 22) | 0 in 0; 0 |
| swinging blade | King of the Murkmire | XanmeerTrapBladeSwinging01 | 401A17 | TrapBladeSwinging01.nif | bladetrap, traphitbase | trigger volume for a trap 18 | any creature | none unless its lever stops it | yes, or it runs without end | 30, 40, 50, 60, 70, 80 (above level 10, 15, 20, 25, 30) | 18 in 1; 0 |
| swinging spiked wall | King of the Murkmire | XanmeerTrapWallWood | 406B80 | WallTrapWooden.nif | traphitbase, trapswingingwall | pressure plate 2 | any creature | none | yes | 75, 100, 125, 150, 175, 200 (above level 10, 15, 20, 25, 30) | 2 in 1; 0 |
| tentacle | King of the Murkmire | ArgoniaVineTrap01 | 07F56E | vinetrap.nif | dlc2trapapotentacle, traphitbase | the player comes near; nothing linked 15 | any creature outside its own faction | none | yes | 100, 150, 200, 250, 300, 350 (above level 30, 38, 46, 54, 62) | 15 in 1; 10 |
| tentacle | King of the Murkmire | HistRootTrap01 | 0A32D4 | vinetrap.nif | dlc2trapapotentacle, traphitbase | the player comes near; nothing linked 12 | any creature outside its own faction | none | yes | 100, 150, 200, 250, 300, 350 (above level 30, 38, 46, 54, 62) | 12 in 1; 0 |
| tentacle | Curse of Cipactli | CIPHTBMHistRootTrap | 903FFC | TreeRootTrap.nif | dlc2trapapotentacle, traphitbase | the player comes near; nothing linked 4 | any creature outside its own faction | none | yes | 100, 150, 200, 250, 300, 350 (above level 30, 38, 46, 54, 62) | 4 in 1; 12 |
| spike bed | Journey to Baan Malur | ccBGS_ARTrapLongSpikes02 | 19B738 | ARTrapLongSpikes01.NIF | ccbgs_arspiketrapscript | fallen on; nothing linked 1 | any creature that falls on it | none | always on | 40, 60, 70, 80, 90, 100 (above level 6, 10, 14, 18, 22) | 1 in 1; 0 |
| pressure plate | Black Marsh | 01pRESSUREpLATE | 1EED04 | TrapStonePressurePlate02.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | none of its own | 0 in 0; 1031 |
| pressure plate | King of the Murkmire | AYLDTrigPressurePlate01 | 099566 | ARTrigPressurePlate01.NIF | ccbgs_arpressureplatescript | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | none of its own | 0 in 0; 0 |
| pressure plate | King of the Murkmire | XanmeerTrapPressurePlate | 056D5B | trappressureplate.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | none of its own | 3 in 1; 0 |
| weight pedestal | King of the Murkmire | XanmeerTrapPedestal01 | 056D57 | trapnorpedestal01.nif | pressurereleaseplate | the thing on it is lifted off | whoever empties it | none: put a weight back and it is ready again | yes, when a weight lies on it again | none of its own | 1 in 0; 0 |
| weight pedestal | King of the Murkmire | XanmeerTrapPedestal01KJQ | 4EFAAF | trapnorpedestal01.nif | kajinjatquestpedestalscript | the player uses it with the crystal on him; no weight is felt | the player only |  | no | none of its own | 2 in 1; 0 |
| pressure plate | Project AHO | DwaSpChTrapPressurePlate01 | 5AC3FA | DwaSpChTrapPressurePlate01.nif | pressureplate | weight on it | anything on it, a dropped object too. A placed plate can be set to the player only or to skip a faction | Light Foot: its holder does not set it off (chance read from LightFootTriggerPercent, 100) | yes, when nothing stands on it | none of its own | 113 in 1; 0 |
<!-- /table -->

### Moving pieces of the mods' own

<!-- table:mod pieces -->
| Piece | Mod | Base | Id | Record | Mesh | Script | How it is worked | Can it be undone | Indoors in dungeons; outdoors |
|---|---|---|---|---|---|---|---|---|---|
| barricade that is broken down | King of the Murkmire | CypressStockadeBarricade01Activator | 055581 | ACTI | stockadebarricade01.nif | stockadebarricade01activatorscript | struck until its health (125 or 150) is gone | no | 0 in 0; 0 |
| button | King of the Murkmire | AYLDButton01 | 099564 | ACTI | ARSwitch01.NIF | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 10 in 2; 0 |
| button | Nyhus | NyhusinAyleidImpButton | 09468F | ACTI | ImpButton01.nif | traplever | pressed by hand | yes | 4 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01Siren | 003B93 | ACTI | ARSwitch01.NIF | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 39 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenAmethyst | 0960D8 | ACTI | arswitchamethyst01.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 4 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenEmerald | 05EDA5 | ACTI | arswitchemerald01.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 5 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenHide | 05916E | ACTI | ARSwitch01.NIF | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 0 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenInvis | 207AE5 | ACTI | arswitch01nocol.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 2 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenRuby | 05EDA3 | ACTI | arswitchruby01.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 4 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenRubyInvis | 1F87D5 | ACTI | arswitchrubynocollision01.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 0 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenSapphire | 05EDA4 | ACTI | arswitchsapphire01.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 6 in 0; 0 |
| button | Sirenroot | ccBGS_ARButton01SirenTopaz | 0960DC | ACTI | arswitchtopaz01.nif | ccbgs_arbuttonscript, traplever | pressed by hand | yes | 3 in 0; 0 |
| cage or cell door | Journey to Baan Malur | ImpJailDoor03 | 0C656C | DOOR | ImpJailDoor01.nif | none | a door: by hand, by key or by lockpick | yes | 0 in 0; 0 |
| cage or cell door | Journey to Baan Malur | MetalCageLongGate02 | 33BC4A | DOOR | MetalCageLongGate01.nif | none | a door: by hand, by key or by lockpick | yes | 5 in 1; 0 |
| cage or cell door | Journey to Baan Malur | MorrImpJailDoor01 | 150C6A | DOOR | mwimparchdoorjail01.nif | none | a door: by hand, by key or by lockpick | yes | 8 in 0; 0 |
| cage or cell door | Journey to Baan Malur | MorrImpJailDoor02 | 150C6B | DOOR | mwimparchdoorjail02.nif | none | a door: by hand, by key or by lockpick | yes | 7 in 0; 0 |
| claw door ring | Wyrmstooth | WTBarrowDragonKeyholeActivator | 71A8D3 | ACTI | PuzzleDoorKeyHoleIvory.nif | defaultblockfolloweractivation, dunfolgunthurdragonkeyholeactivator | turned by hand; the keyhole takes the claw | the rings yes, the door no | 10 in 1; 0 |
| claw door ring | Wyrmstooth | WTPuzzleDoorKeyHole | 27979C | ACTI | PuzzleDoorKeyHoleIvory.nif | hallofstorieskeyholescript | turned by hand; the keyhole takes the claw | the rings yes, the door no | 1 in 1; 0 |
| folding stairs | Ayleid resources | ccbgs_ARPitRetractableStairs02 | 00084D | ACTI | ARPitRetractableStairs02.nif | saplayanimationonactivate | a signal | yes | 0 in 0; 0 |
| folding stairs | King of the Murkmire | XanmeerTrapPlatformStairs01 | 00B041 | ACTI | TrapNorPlatformStairs01.nif | none | a signal | yes | 2 in 1; 0 |
| lever | Caves of Morrowind | DweTramLever01 | 351B59 | DOOR | DweLever01.nif | none | pulled by hand | yes, every pull sends its signal again | 2 in 1; 0 |
| lever | Project AHO | DwaSpChLever02 | 592817 | ACTI | DwaSpChLever02.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 1 in 1; 0 |
| lever | Journey to Baan Malur | MetalLever01BaanABGate | 41C9F5 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanCGEast | 41C9F6 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanCGWest | 41C9F7 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanDGWest | 431086 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanED | 41C9F0 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanRPBridge | 41C9F3 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanRPGate | 41C9F2 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanSGEast | 412754 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanSGWest | 412755 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01BaanTDGate | 41C9F4 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 0 in 0; 1 |
| lever | Journey to Baan Malur | MetalLever01NoName | 463CF5 | ACTI | MetalLever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 1 in 1; 0 |
| lever | King of the Murkmire | XanmeerLever01 | 056D5C | ACTI | lever01.nif | norlever01script, traplever | pulled by hand | yes, every pull sends its signal again | 17 in 2; 0 |
| lever | Sirenroot | EVGSirenUseLever | 04C1E2 | ACTI | no mesh | none | pulled by hand | yes, every pull sends its signal again | 4 in 0; 0 |
| lift worked by a lever | Project AHO | DwaSpChFacadeLiftLeverLoadDown | 45CB1A | DOOR | DwaSpChFacadeLiftLeverLoadDown01.nif | none | by hand: the lever is a load door, and the ride is the loading | yes, by the lever at the other end | 3 in 1; 0 |
| lift worked by a lever | Project AHO | DwaSpChFacadeLiftLeverLoadUp | 45CB1B | DOOR | DwaSpChFacadeLiftLeverLoadUp01.nif | none | by hand: the lever is a load door, and the ride is the loading | yes, by the lever at the other end | 3 in 1; 0 |
| portcullis | King of the Murkmire | XanmeerPortcullisLarge01 | 0468D9 | ACTI | LargeGate01.nif | default2stateactivator | a signal | yes, each signal turns it over; a placed one can be set to move once only | 5 in 2; 0 |
| portcullis | Wyrmstooth | WTNorSmallPortGate | 8678BB | ACTI | ImpPortcullisSmall01.nif | norportcullisscript | a signal | yes, each signal turns it over; a placed one can be set to move once only | 1 in 1; 0 |
| puzzle lever | King of the Murkmire | XanmeerPuzzleLever01 | 0468DA | ACTI | lever01.nif | defaultpillarpuzzlelevernofurn | pulled by hand; opens the way if every pillar is right, else fires up to four things | yes | 5 in 2; 0 |
| retractable bridge | Ayleid resources | ccBGS_ARRetractableBridge01 | 000800 | ACTI | ARRetractableBridge01.nif | default2stateactivator | a signal | yes | 0 in 0; 0 |
| retractable bridge | Journey to Baan Malur | BaanCityDrawbridge01 | 3D59B6 | ACTI | drawbridge.nif | default2stateactivator | a signal | yes | 0 in 0; 2 |
| retractable bridge | King of the Murkmire | XanmeerRetractableBridge01 | 62B2EE | ACTI | skyhavenretractablebridge01.nif | default2stateactivator | a signal | yes | 1 in 1; 0 |
| rotating pillar | Ayleid resources | ccBGS_ARPuzzlePillar | 00084C | ACTI | ARPuzzlePillar.nif | defaultpuzzlepillarscript | turned by hand to one of three faces | yes | 0 in 0; 0 |
| rotating pillar | King of the Murkmire | XanmeerPuzzlePillar01 | 056D5D | ACTI | puzzlepillar01.nif | defaultpuzzlepillarnofurn | turned by hand to one of three faces | yes | 20 in 2; 0 |
| spell barrier | King of the Murkmire | XanmeerMagicBarrier | 611C0D | MSTT | FXDA16BarrierDoor.nif | none | switched off by its quest; the one in the Forebears' Holdout takes a carried key piece | no | 0 in 0; 0 |
| spell barrier | King of the Murkmire | XanmeerMagicBarrierActivator | 62B2E9 | ACTI | fxXanmeerbarrierdoor.nif | da16barriereffectscript | switched off by its volume, the row below | yes | 7 in 4; 0 |
| spell barrier | King of the Murkmire | XanmeerMagicBarrierTrigger | 611C08 | ACTI | no mesh | xanmeermagicbarrierscript | the player walks into it with a Vakka stone on him | yes, it comes back when he leaves | 7 in 4; 0 |
| valve | Project AHO | DwaSpOrganValve01 | B44564 | ACTI | DwePipeValve01.nif | none | turned by hand | yes; a placed one can turn back and forth | 1 in 1; 0 |
| valve | Project AHO | DwaSpOrganValve02 | B44565 | ACTI | DwePipeValve01.nif | none | turned by hand | yes; a placed one can turn back and forth | 1 in 1; 0 |
| valve | Project AHO | DwaSpOrganValve03 | B44566 | ACTI | DwePipeValve01.nif | none | turned by hand | yes; a placed one can turn back and forth | 1 in 1; 0 |
| valve | Project AHO | DwaSpOrganValve04 | B44567 | ACTI | DwePipeValve01.nif | none | turned by hand | yes; a placed one can turn back and forth | 0 in 0; 0 |
| valve | Project AHO | DwaSpPipeValve | 1AFD9E | ACTI | DwePipeValve01.nif | none | turned by hand | yes; a placed one can turn back and forth | 2 in 0; 0 |
| valve | Here There Be Monsters | HTBMChaoskampfValve | 01E43F | ACTI | DwePipeValve01.nif | dwepipevalve01script, htbmchaoskampfvalvescript, traplever | turned by hand | yes; a placed one can turn back and forth | 1 in 0; 0 |
<!-- /table -->

### Set-ups made by a script of the mod's own

<!-- table:mod works -->
| Set-up | Mod | How it is worked | Who is hurt | What undoes it | Script | Pieces that carry it |
|---|---|---|---|---|---|---|
| barrier that lets a stone's bearer through | King of the Murkmire | the player walks into the volume in front of it with one of the listed Vakka stones on him; the barrier goes | nobody | comes back when he leaves the volume | xanmeermagicbarrierscript | 7 |
| roots that block a way | King of the Murkmire | the player hits them with anything; they draw back and what they block opens | nobody | no | histrootblockerscript | 12 |
| corrupted amber on a Hist | King of the Murkmire | the player takes the amber; the healed tree is switched on in place of the sick one | nobody | no | corruptedhistamberscript, kotmhuluxinoagcorruptedamberscript | 4 |
| pedestal that asks for its crystal | King of the Murkmire | the player uses it with the crystal on him and picks an answer | nobody | no | kajinjatquestpedestalscript | 2 |
| climb along a fixed line | Sirenroot | the player uses a marked spot; his controls are taken and he is slid along two or three points at 125 to 145 units a second | nobody | can be used again; says so when the way is blocked | evgsrvanillatraversalscript | 19 |
| tremor that drops stones | Sirenroot | the player, or one companion at one point of the story, walks into a volume; the camera shakes for 1 s and the linked fall is let go | whoever stands under the linked falling rock | no, once each | evgsr06quakes | 8 |
| rising or falling water | Sirenroot | a button, a lever, a gem lifted from its pedestal or a volume; the water plane slides to a marker at 40 to 70 units a second | nobody by the script | no, each once; it is how the player reaches a higher level | evgsr02waterrisescript, evgsr04waterrisescr, evgsr07leverbreak, evgsr08waterrise1, evgsr08waterrisesecond, evgsr09waterraisetop1, evgsrescape02 | 9 |
| water on a timer | Sirenroot | a button; the door shuts, the water rises, stands for about 17 s and falls again | nobody by the script | ready again after about 30 s | evgsr05watertimer | 1 |
| button on a timer that shuts its own way | Sirenroot | a button works a linked piece and works it back after a set time | nobody | ready again after the same wait | evgsr03basicwater1 | 4 |
| pressure ring | Sirenroot | anything that walks into the ring works a linked button from afar | nobody | one kind works once, the other again and again | evgsrbasicactivateringonce, evgsrbasicactivateringmult | 6 |
| gem pedestal | Sirenroot | the player takes a gem from one pedestal and sets it in another; a door opens | nobody | no | evgsr02sapphire2script, evgsr03placeeemerald, evgsr04topazscript, evgsr05citrineplace, evgsr06takeruby, evgsr07emeraldtake, evgsr08prismatic1 | 9 |
| lever whose handle breaks | Sirenroot | the lever moves three stone cubes and its handle snaps; a handle taken from another lever mends it | nobody | yes, with the other handle | evgsr08cubeleverss, evgsr08takelever | 2 |
| stone cubes that slide into steps | Sirenroot | a lever; each cube slides to its marker at 90 to 125 units a second with a chain's noise, and a climbing spot is switched on | nobody by the script | no | evgsr07leverbreak, evgsr07shortcutlever, evgsr08cubeleverss | 3 |
| soul gems that feed a barrier | Sirenroot | the player takes both gems; each beam dies, then the barrier bursts | nobody | no | evgsr10blacksoulgems | 2 |
| assassin set behind the player | Sirenroot | a volume switches on a killer at a marker, only while the player is under the place's curse | the player, by the fight | no, once | evgsr05activatesin1 | 1 |
| lightning at random | Wyrmstooth | always, while the cell is loaded: a bolt every 8 to 10 s at one of a chain of markers | whoever stands at the marker, by the spell | never stops | wtrandomlightningstrikesscript | 10 |
| draugr that keep coming out of fog | Wyrmstooth | a volume, by chance; fog rises round the player, and after 8 s draugr appear one by one behind him, never more than five at a time | the player, by the fight | ends by itself after half an hour of the game's time or when he leaves | wtdraugrswarmscript | 7 |
| room that floods | Wyrmstooth | a trigger volume; the roar starts, after 2 s the jet, after 4 s the water rises at 70 units a second | nobody by the script: the player can drown | goes back when the cell loads again | wtrisingwaterscript | 1 |
| lake that drains | Wyrmstooth | the player sets the lexicon in its stand; the water falls at 60 units a second for 56 s | nobody | no | wtlexiconlakedrain | 1 |
| sword or claw that is a key | Wyrmstooth | the player sets the thing in its stand or takes it back; the gate opens or shuts with it | nobody | yes, by taking it back | wtbarrowswordinstonemanager, wtrustedclawpedestalscript | 2 |
| claw plate that opens a hidden wall | Wyrmstooth | the player uses it with the claw on him | nobody | no | wtrefectorykeyholeactivator | 2 |
| font that casts on the player | Wyrmstooth | the player uses it | nobody: it helps | again and again | wtmagickafontscript | 2 |
| piece that answers one draugr only | Wyrmstooth | a draugr that the player controls walks into the volume | nobody | no | wtdraugrswitchactivate | 1 |
| way through a portal | Project AHO | whoever the script allows walks in and is moved to the other end with a flash and a boom | nobody | again and again | dimonoidershipportal | 18 |
| acid tank | Project AHO | a volume, at one stage of its quest; steam is switched on | one actor of the quest | no | dimonoiderdsq04acidtrigger | 1 |
| spheres that wake together with their doors | Project AHO | a sphere joins a fight or dies; up to three doors move | nobody by the script | not readable: the script is held compiled only | dimonoiderbhalzarf10 | 14 |
| pipe valves that change water's heat | Project AHO | a valve; the lamps and meters change, and the water's spell turns from hot to cold | not readable: the script puts a hot, a cold or a plain spell on the player | yes, by the valve | dimonoid25water | 1 |
| organ whose valves change its pitch | Project AHO | four valves each move a needle; the organ then plays | nobody | yes | dimonoidertonchanger, dimonoiderorgan | 4 |
| cube port | Project AHO | the player uses it with the cube on him; the cube goes in and a button wakes | nobody | no | dimonoidermqcube01, dimonoidermqcube02 | 2 |
| Welkynd stone that casts | Ayleid resources | a linked trigger; it casts one of nine spells straight ahead, at a marker or at whoever set it off, first after half a second | whoever the spell hits | not disarmed: it has no soul gem to take | samagictrapnosoulgem | 0 |
| sick Hist set alight | Curse of Cipactli | the player uses it; the burning tree is switched on and screams | nobody | no | ciphtbmhistburnscript | 3 |
<!-- /table -->

## 7. Boss creatures that we already hold

### What was found

- **Every one of them moves on one of the game's own behaviour graphs.** Karkinos is a mudcrab nearly 20 m wide, Phorcys is a giant 28 m tall, and Ymir, Nyx and Malsato all move as the frost atronach does. A boss of ours made from these creatures therefore fights with moves that the player has met before. What is new must come from its spells, its size, the room and the creatures that fight beside it.
- **Most of them copy the attack list too.** The table below counts the lists that match one of the game's to the last number. The lists with numbers of their own are the better starting point: the Swamp Leviathan, Swamp Stalker, Wamasu, Megalania, dreughs and giant centipedes put bleeding, venom, lightning, a stagger or a knockdown on single attacks.
- **The biggest bodies have short reaches.** The Leviathan is 19 m long with a stored reach of 0.9 m and a blow of 5, both taken from the slaughterfish. The Curruid is over 30 m long with a reach of 1.4 m. Set the race's reach and blow afresh before any of these is used.
- **Best fits for Black Marsh, by body and by attacks of their own:** the Swamp Leviathan (20 m, 1,180 health), the Swamp Stalker (13 m, 630), the Wamasu (10 m, 540), the Dreugh Broodmother (3.6 m tall, 613), the Pale Giant Centipede (12 m, 581), the Ixtaxh Voriplasm (4.7 m, 631), the Megalodon (22 m, 1,255) for open water, and the Histgaunt (5.4 m tall, 945), which has the spriggan's attacks unchanged.
- **The hydra has a body here but no records.** Its meshes, sounds and one script are held, and its plugin is not on this machine. Its race, health and attacks are not readable. Its skeleton lies in a folder of the frostbite spider's name and the severed head's in one of the chaurus's.

<!-- table:beast count -->
275 races stand in 35 plugins, 81 of them big or tough enough for a boss by the rule under "How it was measured". 52 of those 81 have an attack list that is one of the game's own to the last number, 27 have a list with numbers of their own, and 2 have none. All 275 are in [skyrim-measured-beasts.jsonl](skyrim-measured-beasts.jsonl).
<!-- /table -->

### How it was measured

- Every plugin of the NewWorld profile was read for races, the actors that use them, their skins, spells and idle records (`tools/dungeon_measure/beasts.py`). The first table gives the races whose strongest actor has 400 health or more on its record, or whose size class is extra large, or whose body is 8 m or longer in any direction. Creatures that only a spell summons, and those of Dawn of Skyrim, are in the data file and not in the tables.
- **Size** is the mesh hung on the race's own skeleton at rest, with each bone's scale, then multiplied by the race's height and the strongest actor's scale (`tools/dungeon_measure/skinsize`). A creature at rest does not always stand as it does in play: wings are spread, and the centipedes stand upright.
- **Health** is the figure on the actor's record. Where the level is "x the player's", the health in play rises with the player, so the figure is only the stored one. "From its template" marks an actor that takes its health from another record.
- **Blow and reach** are the race's unarmed damage and unarmed reach. The attack table multiplies the blow by each attack's own multiplier. A creature with a blow of 1 to 5 mostly fights with a weapon or by spells, and its weapon is not in the figure.
- **An attack's event** is the word that sets off the animation in the behaviour graph. How long the animation lasts and when in it the blow lands are in the animation files and were not measured here.
- "At 90°" gives the side from which the attack comes, clockwise from straight ahead. "Knocks down" and "staggers" mark an attack with a knockdown or a stagger figure above nought.
- **Not readable:** the sizes of the Kwama Warrior, the fire banekin, the mudcrab merchant of Baan Malur, the Argonian Brute and the first Cipactli race, because the mesh that their record asks for is not on the machine; and of the Cliff Racer and the blood flies, whose record leads to no body.

### The creatures big or tough enough for a boss

<!-- table:beasts -->
| Creature, strongest actor | Mod | Race and id | Size class | Width x length x height, m | Level | Health on the record | Race's blow | Race's reach, m | Moves as the game's | Attack list the same as |
|---|---|---|---|---|---|---|---|---|---|---|
| Karkinos, Great Crab of Lerna | Here There Be Monsters | HTBMKarkinosRace 017E02 | extra large | 19.8 x 14.9 x 16.8 | 0.6 x the player's | 6315 | 5 | 1.7 | mudcrab | DLC2MudcrabSolstheimRace |
| Phorcys, Old Man of the Sea | Here There Be Monsters | HTBMPhorcys7Race 01BE74 | extra large | 14.8 x 9.1 x 27.8 | 0.4 x the player's | 5569 | 60 | 7.3 | giant | GiantRace |
| Ymir, Father of Frost | Here There Be Monsters | HTBMYmirRace 01A337 | extra large | 23.3 x 11.2 x 30.7 | 1 x the player's | 5569 | 20 | 2.8 | atronachfrost | AtronachFrostRace |
| The Curruid | Here There Be Monsters | HTBMCurruid2Race 020A0E | extra large | 19.5 x 33.5 x 21.2 | 0.1 x the player's | 5469 | 55 | 1.4 | chaurus | ChaurusReaperRace |
| Iku-Turso, the Eternal | Here There Be Monsters | HTBMIkuTursoRace 017E06 | extra large | 27.5 x 50 x 15.8 | 1.1 x the player's | 5469 | 15 | 0.9 | horker | HorkerRace |
| The Leviathan | Here There Be Monsters | HTBMLeviathanRace 01E9A4 | extra large | 7.7 x 19.3 x 5.5 | 0.6 x the player's | 5325 | 5 | 0.9 | slaughterfish | SlaughterfishRace |
| Blue Whale | Blue Whales | BlueWhaleRace 000800 | medium | 9.8 x 37.2 x 4.8 | 1 x the player's | 4725 | 5 | 0.9 | slaughterfish | its own |
| Shade of Vulom | wyrmstooth | WTVulomDragonPriestRace C2F9A1 | medium | 1.6 x 0.6 x 2.3 | 100 | from its template | 1 | 0.9 | dragonpriest | none |
| Hydra | Black Marsh and Valenwood | DragonRace3 18BA1C | extra large | 10.7 x 22.4 x 8.2 | 80 | 1721 | 25 | 3.7 | dragon | DLC1UndeadDragonRace |
| Alpha Dreugh | journey-to-baan-malur | SoM_I5KDreughRace 4506AF | medium | 2.3 x 1.3 x 3.2 | 40 | 1590 | 1 | 0.9 | dragonpriest | none |
| Prowler | Project AHO | DwaSpCleaner01Race 6C2B0D | large | 3 x 1.6 x 3.8 | 1.5 x the player's | 1390 | 50 | 2.8 | atronachfrost | its own |
| Prowler | Project AHO | DwaSpCleaner02Race E2F732 | large | 2.7 x 1.6 x 3.3 | 1.5 x the player's | 1390 | 50 | 2.8 | atronachfrost | its own |
| Prowler | Project AHO | DwaSpCleaner03Race E34839 | large | 4.7 x 2.4 x 5 | 2.5 x the player's | 1390 | 50 | 2.8 | atronachfrost | its own |
| Megalodon2 | Megalodon | MegalodonRace 000800 | extra large | 11.8 x 22.2 x 7.9 | 1 x the player's | 1255 | 300 | 0.9 | slaughterfish | its own |
| Griffin | Black Marsh and Valenwood | GriffinRace 1EDE7D | extra large | 16.7 x 13.9 x 4.1 | 35 | 1196 | 25 | 3.7 | dragon | DLC1UndeadDragonRace |
| Swamp Leviathan | King of the Murkmire | SwampLeviathanRace 000909 | extra large | 3.5 x 20.1 x 9.1 | 1.5 x the player's | 1180 | 60 | 1.1 | sabrecat | its own |
| Jormungandr, The Midgard Serpent | Here There Be Monsters | HTBMJormungandr3Race 0416C8 | extra large | 15.3 x 73.9 x 18 | 2 x the player's | 1138 | 25 | 3.7 | dragon | DLC1UndeadDragonRace |
| Blighted Abomination | journey-to-baan-malur | mihaillameraceABOM 03832F | medium | 2 x 1.4 x 2.9 | 62 | 1110 | 1 | 1.4 | draugr | DLC1SoulCairnSkeletonArmorRace |
| Malsato the Hungry | Moonpath to Elsweyr | Sload_race 054D12 | medium | 4.3 x 5.5 x 6.3 | 2 x the player's | 1059 | 30 | 2.8 | atronachfrost | its own |
| Betty Swamp Jelly | Curse of Cipactli | CIPHTBMSwampJellyRace 1ABE46 | large | 1.2 x 1.6 x 2.3 | 40 | 1055 | 45 | 3.7 | netch | DLC2NetchRace |
| Betty Netch | Project AHO | DwaSpNetchRace 38B40C | large | 2.1 x 3.8 x 5.7 | 40 | 1055 | 45 | 3.7 | netch | DLC2NetchRace |
| Lamia Queen | Lamia Enemies | zzzM150LE_Lamia_Race 000D61 | medium | 1.6 x 1.4 x 2.3 | 1 x the player's | 1001 | 5 | 1.4 | wisp | WispShadeRace |
| Cabrakan | Curse of Cipactli | CIPHTBMCabrakanRace 3A2180 | large | 8.9 x 9.2 x 13.7 | 36 | 1000 | 100 | 3.6 | dwarvensteamcenturion | DLC1LD_ForgemasterRace |
| Blighted Brute | journey-to-baan-malur | mihailcorprushunterraza 051852 | medium | 2.4 x 1 x 2.3 | 60 | 988 | 35 | 2.9 | vampirebrute | its own |
| Histgaunt | Curse of Cipactli | CIPHTBMHistGauntRace 0FA8CB | medium | 5.8 x 3.4 x 5.4 | 28 | 945 | 50 | 1.4 | spriggan | SprigganMatronRace |
| Tiamat, Chaos of the Sea | Here There Be Monsters | HTBMTiamatHydraRace 0560A8 | extra large | 26 x 50.6 x 25.2 | 5 x the player's | 940 | 45 | 1.4 | frostbitespider | FrostbiteSpiderRaceGiant |
| Spike-Ox | Curse of Cipactli | CIPHTBMTrike2Race 197A05 | extra large | 1.5 x 7.3 x 2.6 | 38 | 931 | 65 | 1.8 | mammoth | MammothRace |
| Huitzilopochtli | Curse of Cipactli | CIPHTBMHackwingBossRace 0F0682 | extra large | 25.3 x 20.3 x 6.8 | 10 | 905 | 25 | 3.7 | dragon | DLC1UndeadDragonRace |
| Sea Draugen | Here There Be Monsters | HTBMSeaWispRace 01A31C | medium | 4.3 x 4.3 x 3.2 | 25 | 816 | 1 | 1.4 | wisp | WispShadeRace |
| Kukulkan | Curse of Cipactli | CIPHTBMSerpentRace 0AE839 | extra large | 5.3 x 38.7 x 5.5 | 1 x the player's | 800 | 25 | 3.7 | dragon | DLC1UndeadDragonRace |
| Wild Centaur | Black Marsh and Valenwood | CentaurRace 22CE7A | medium | 2.6 x 5 x 3.4 | 35 | 715 | 0 | 0.9 | boarriekling | DLC2MountedRieklingRace |
| Sea Draugen | Here There Be Monsters | HTBMDraugenMaleRace 05BC9C | medium | 1.2 x 0.5 x 2 | 1 | 710 | 1 | 1.4 | draugr | DLC1SoulCairnSkeletonArmorRace |
| Blighted Puker | journey-to-baan-malur | mihailcorpruspukerrace 03D436 | medium | 1.4 x 0.9 x 2.4 | 42 | 710 | 1 | 1.4 | draugr | DLC1SoulCairnSkeletonArmorRace |
| Revered Daedroth Titan | journey-to-baan-malur | mihaildaedroth_titan_race 000879 | large | 5 x 7.1 x 5 | 1 x the player's | 710 | 60 | 2.1 | werewolfbeast | its own |
| Xal Reel-ka | King of the Murkmire | ArgonianRaceAncient 496CCE | medium | 0.9 x 1.4 x 1.7 | 4 x the player's | 699 | 10 | 1.4 | character | OrcRaceVampire |
| Therium | Moonpath to Elsweyr | TheriumRace 063698 | large | 2.1 x 6 x 4.2 | 1 x the player's | 678 | 13 | 1.8 | deer | its own |
| Blighted Ghoul | journey-to-baan-malur | mihailcorprusghoulraza 05695A | medium | 1.7 x 0.8 x 1.9 | 32 | 661 | 35 | 2.9 | vampirebrute | its own |
| Vespar | Project AHO | DwaSpVesparRace D40982 | medium | 2.4 x 4.9 x 2.5 | 32 | 636 | 40 | 1.4 | chaurusflyer | DLC1ChaurusHunterRace |
| Ixtaxh Voriplasm | King of the Murkmire | VoriplasmRace01 000C79 | medium | 3.3 x 4.7 x 2.1 | 1.5 x the player's | 631 | 15 | 0.9 | horker | its own |
| Swamp Stalker | King of the Murkmire | SwampStalkerRace 00090D | large | 1.5 x 12.7 x 4.3 | 1.3 x the player's | 630 | 45 | 1.1 | sabrecat | its own |
| Dreugh Broodmother | Mihail's dreughs | mihaillanddreugh_race3 00096F | large | 3.3 x 3.3 x 3.6 | 1 x the player's | 613 | 60 | 1.4 | frostbitespider | its own |
| Pale Giant Centipede | King of the Murkmire | mihailgiantcentipede_race2 000B2F | medium | 3.2 x 6.3 x 11.9 | 1 x the player's | 581 | 25 | 1.4 | chaurus | its own |
| Kwama Warrior | journey-to-baan-malur | SOMRKwamaWarriorRace 1C0F8D | medium | not readable | 25 | 580 | 35 | 2.9 | vampirebrute | DLC1GargoyleRace |
| Saltwater Crocodile | journey-to-baan-malur | mihailcrocodilesraceSALT 372C8F | medium | 2 x 9.4 x 1.4 | 1 x the player's | 575 | 5 | 0.9 | slaughterfish | its own |
| Vampiric Xal-Krona | King of the Murkmire | ArgonianBehemothRace 03B045 | medium | 4.2 x 5.3 x 3.8 | 3 x the player's | 540 | 20 | 2.1 | werewolfbeast | WerewolfBeastRace |
| The Kraken | Here There Be Monsters | HTBMKraken2Race 03E0BE | extra large | 26.3 x 20.5 x 12.8 | 2 x the player's | 540 | 45 | 1.4 | frostbitespider | FrostbiteSpiderRaceGiant |
| Wamasu | King of the Murkmire | WamasuRace 000800 | medium | 2.9 x 10.4 x 3.2 | 1.2 x the player's | 540 | 50 | 1.9 | sabrecat | its own |
| Big Caesar | Anglerfish | FA06BigCaesarRace 00080F | large | 4.4 x 11.1 x 4.2 | 30 | 525 | 100 | 0.9 | slaughterfish | SlaughterfishRace |
| River Troll | King of the Murkmire | TrollRiverRace 49187B | medium | 3.7 x 1 x 2.8 | 26 | 500 | 65 | 2.3 | troll | DLC1TrollFrostRaceArmored |
| Cliff Racer | journey-to-baan-malur | mihailcliffracerrace 372C97 | medium | not readable | 1 x the player's | 496 | 40 | 1.4 | chaurusflyer | its own |
| Great Mock Turtle | Curse of Cipactli | CIPHTBMTurtleRace 0123CA | extra large | 3.7 x 5.8 x 3 | 0.5 x the player's | 495 | 65 | 1.8 | mammoth | MammothRace |
| Slyboots | Project AHO | DwaSpSprigganRace 94C530 | medium | 1.5 x 0.5 x 2.3 | 1 x the player's | 465 | 50 | 1.4 | spriggan | SprigganMatronRace |
| Giant Snail | King of the Murkmire | BW21GiantSnailRace 0009AA | large | 2.1 x 6.9 x 3.3 | 15 | 463 | 25 | 0.6 | horker | its own |
| Ashen Giant Centipede | King of the Murkmire | mihailgiantcentipede_race 000B12 | medium | 1.4 x 2.8 x 5.2 | 1 x the player's | 463 | 20 | 1.4 | chaurus | its own |
| Voracious Hunger | journey-to-baan-malur | mihailhungerraceDUPLICATE001 000912 | small | 1.5 x 1.1 x 1.9 | 1 x the player's | 435 | 20 | 1.4 | vampirebrute | its own |
| Netch Calf | Curse of Cipactli | CIPHTBMSwampJellyCalfRace 1ABE44 | large | 0.6 x 0.8 x 0.8 | 25 | 430 | 35 | 3.7 | netch | DLC2NetchCalfRace |
| Netch Calf | Project AHO | DwaSpNetchCalfRace 38B40D | large | 0.9 x 2 x 1.9 | 25 | 430 | 35 | 3.7 | netch | DLC2NetchCalfRace |
| Alpha Drake | journey-to-baan-malur | SoM_00drakerace 450644 | medium | 1.5 x 3.1 x 1.8 | 21 | 427 | 5 | 0.9 | canine | C06WolfSpiritRace |
| Deepclaw Denmaster | Moonpath to Elsweyr | AnvilPahmarRaceSabretiger 01F352 | medium | 1 x 3.5 x 2 | 33 | 420 | 35 | 1.2 | sabrecat | DLC1SabreCatGlowRace |
| Sea Dreugh Arcanist | Mihail's dreughs | mihailseadregh_race_BLUE 00085A | medium | 1.3 x 0.9 x 1.2 | 1 x the player's | 415 | 55 | 1.4 | atronachflame | its own |
| Imga Brute | Moonpath to Elsweyr | anvilImga_SOK 07847D | medium | 5.4 x 1.6 x 4 | 2 x the player's | 406 | 55 | 1.8 | troll | DLC1TrollRaceArmored |
| Mating Dreugh | Mihail's dreughs | mihaillanddreugh_race 000969 | large | 3 x 2.7 x 2.7 | 1 x the player's | 404 | 45 | 1.4 | frostbitespider | its own |
| Cabrakan | Curse of Cipactli | CIPHTBMAluxRace 0FA8D7 | small | 7.8 x 5.5 x 10.9 | 16 | 400 | 20 | 2.8 | atronachfrost | AtronachFrostRace |
| Nyx | Curse of Cipactli | CIPHTBMSloadRace 0181EB | large | 2.5 x 3.2 x 3.7 | 16 | 400 | 20 | 2.8 | atronachfrost | AtronachFrostRace |
| Drider | Black Marsh and Valenwood | ZSpiderRace 1C4770 | small | 1.5 x 1.8 x 1 | 1.3 x the player's | 400 | 5 | 1.4 | frostbitespider | DLC2ExpSpiderPackmuleRace |
| Giant Snake Broodmother | King of the Murkmire | mihailgiantsnakerace 000B6D | medium | 12.5 x 90.8 x 12.9 | 1 x the player's | 380 | 30 | 1.3 | icewraith | its own |
| Tiamat, Chaos of the Sea | Here There Be Monsters | HTBMTiamat3Race 04DEA7 | extra large | 31.6 x 8.2 x 15.8 | 3 x the player's | 367 | 4 | 1.4 | character | OrcRaceVampire |
| Rootworm | Curse of Cipactli | CIPHTBMRootworm2Race 0F57B2 | medium | 2.4 x 4.1 x 8.9 | 20 | 346 | 20 | 1.4 | chaurus | DLC1_BF_ChaurusRace |
| Jimasu | King of the Murkmire | JimasuRace 000956 | medium | 2.3 x 8.2 x 2.1 | 1 x the player's | 340 | 20 | 1.9 | sabrecat | its own |
| Megalania | Megalania | BW21_MegalaniaRace 000800 | medium | 2.3 x 8.2 x 2.1 | 1 x the player's | 290 | 20 | 1.9 | sabrecat | its own |
| King Spider Crab | Spider Crabs | SpidercrabRace 000800 | small | 12.8 x 13.8 x 10.1 | 1 x the player's | 265 | 25 | 1.7 | mudcrab | DLC2MudcrabSolstheimRace |
| Soul of the Kraken | Here There Be Monsters | HTBMKrakenSoulRace 04BE43 | extra large | 19.1 x 26 x 14.4 | 2.5 x the player's | 260 | 45 | 1.4 | frostbitespider | FrostbiteSpiderRaceGiant |
| Hrímþursar | Here There Be Monsters | HTBMIceGiant2Race 059163 | large | 6.8 x 3.8 x 8.1 | 0.55 x the player's | 245 | 20 | 2.8 | atronachfrost | AtronachFrostRace |
| Hrímþursar | Here There Be Monsters | HTBMIceGiantRace 017E04 | extra large | 5 x 2.4 x 6.6 | 0.55 x the player's | 245 | 20 | 2.8 | atronachfrost | AtronachFrostRace |
| Akheilos | Here There Be Monsters | HTBMSharkCarcharodonRace 03289D | medium | 6.5 x 18 x 7.5 | 1 x the player's | 225 | 5 | 0.9 | slaughterfish | SlaughterfishRace |
| Leech | Giant Leeches | BW21_GiantLeechRace 000879 | extra large | 1.6 x 4.8 x 1.2 | 10 | 192 | 20 | 1.1 | horker | its own |
| Siligonder | Moonpath to Elsweyr | CentipedeRace 02FBE9 | medium | 3.2 x 8 x 4.6 | 1.5 x the player's | 178 | 20 | 1.4 | chaurus | DLC1_BF_ChaurusRace |
| Cipactli | Curse of Cipactli | CIPHTBMCipactliALTRace 04AA50 | extra large | 36.1 x 47 x 39.2 | 4 x the player's | 155 | 20 | 2.1 | werewolfbeast | WerewolfBeastRace |
| Spawn of Karkinos | Here There Be Monsters | HTBMKarkinosSpawnRace 01EF13 | extra large | 3.7 x 2.8 x 2.4 | 0.35 x the player's | 120 | 5 | 1.7 | mudcrab | DLC2MudcrabSolstheimRace |
| Megalanian | Black Marsh and Valenwood | MegaRace 07CDA5 | medium | 5.1 x 16.1 x 5.9 | 3 x the player's | 120 | 35 | 1.2 | sabrecat | DLC1SabreCatGlowRace |
| Sea Drake | Curse of Cipactli | CIPHTBMSeaDrakeRace 0F57BE | medium | 2.3 x 12.1 x 2.3 | 3 x the player's | 55 | 5 | 0.9 | slaughterfish | SlaughterfishRace |
<!-- /table -->

### What each can do: the attack lists

<!-- table:beast attacks -->
| Creatures | Moves as | Attacks: event, multiplier times the race's blow, what else is on the record |
|---|---|---|
| Karkinos, Great Crab of Lerna, Spawn of Karkinos | mudcrab | ComboChop 5 (power); LeftChop 5; LSide 5 (at -90°); RightChop 5; RSide 5 (at 90°); AttackStartLungeBite 8 (power) |
| Phorcys, Old Man of the Sea | giant | power ForwardPowerAttack 90 (power, staggers, Giant Stomp); power Stomp 90 (power, staggers, Giant Stomp); BackAttack 60 (at 180°); ClubAttack1 60 (staggers); ClubAttack2 60 (staggers); HandSwipeAttack 60; bashStart 60 (staggers) |
| Ymir, Father of Frost, Cabrakan, Nyx, Hrímþursar | atronachfrost | power ForwardPowerAttack_R1 30 (power, staggers); power PowerAttack_L1 30 (power, staggers, Frost Atronach Attack); Attack_L1 20; Attack_R1 20; bashPowerStart 20 (power, staggers); bashStart 20 (staggers) |
| The Curruid | chaurus | Bite1 55; Bite2 55; ComboChop 82 (power, staggers); LBite4 55 (Chaurus Poison); LeftChop 55 (at 45°, Rattles); LeftSide 55 (at -90°, Rattles); LHeadBash 55 (staggers, at 45°); RBite3 55 (Chaurus Poison); RHeadBash 55 (staggers, at 45°); RightChop 55 (at 45°, Rattles); RightSide 55 (at 90°, Rattles); AttackStartLungeBite 82 (power, staggers, Chaurus Poison) |
| Iku-Turso, the Eternal | horker | Attack2 15; AttackLeft1 15; AttackLeft2 no blow; AttackRight1 15; ForwardPowerShort 22 (power, staggers); HorkerSwim 15 |
| The Leviathan, Akheilos, Sea Drake | slaughterfish | LCross 5; LSlash 5; RCorss 5; RUppercut 5 |
| Blue Whale | slaughterfish | LCross 125 (staggers); LSlash 125 (staggers); RCorss 125 (staggers); RUppercut 125 (staggers) |
| Shade of Vulom, Alpha Dreugh | dragonpriest | none: it fights by spells alone |
| Hydra, Griffin, Jormungandr, The Midgard Serpent, Huitzilopochtli, Kukulkan | dragon | plainBite 38 (staggers); plainBiteLeft 38 (staggers); plainBiteRight 38 (staggers); plainTail 38 (staggers, at 180°, Tail Stagger); plainTailLeft 38 (staggers, at -135°, Tail Stagger); plainTailRight 38 (staggers, at 135°, Tail Stagger); plainWingLeft 25 (staggers, at -90°); plainWingRight 25 (staggers, at 90°) |
| Prowler | atronachfrost | power ForwardPowerAttack_R1 150 (power, knocks down, staggers); power PowerAttack_L1 75 (power, staggers, Giant Stomp); Attack_L1 45; Attack_R1 50 (Fireball); bashPowerStart 75 (power, knocks down, staggers); bashStart 50 (staggers) |
| Prowler | atronachfrost | power ForwardPowerAttack_R1 125 (power, knocks down, staggers); power PowerAttack_L1 no blow (Giant Stomp); Attack_L1 75; Attack_R1 75; bashPowerStart 100 (power, knocks down, staggers); bashStart 50 (staggers) |
| Prowler | atronachfrost | power ForwardPowerAttack_R1 75 (power, staggers, Fire Ball); power PowerAttack_L1 75 (power, staggers, Fire Storm); Attack_L1 50 (Fire Ball); Attack_R1 50 (Fire Ball); bashPowerStart 50 (power, staggers, Fire Ball); bashStart 50 (staggers, Fire Ball) |
| Megalodon2 | slaughterfish | LCross 300 (staggers); LSlash 300 (staggers); RCorss 300 (staggers); RUppercut 300 (knocks down, staggers) |
| Swamp Leviathan | sabrecat | Attack1 60 (staggers, Spino Bite); Attack2 120 (power, staggers, Spino Bite); AttackLeft1 90 (knocks down, at -70°, Bleeding Damage); AttackLeft2 60 (Bleeding Damage); AttackRight1 90 (knocks down, at 70°, Bleeding Damage); AttackRight2 60 (Bleeding Damage); ForwardPower no blow (power, Yellow Tick); ForwardPowerShort no blow (Yellow Tick) |
| Blighted Abomination | draugr | plain1HMBackSlash 1 (Black Heart Blight); plain1HMForwardPower 2 (power, staggers, Black Heart Blight); plain1HMPowerChop 2 (power, staggers, Black Heart Blight); plain1HMPowerSlash 2 (power, staggers, Black Heart Blight); plain1HMSwipe 1 (Black Heart Blight); plain1HMX2 1; plain2HMBackSwipe 1; plain2HMForwardPowerChop 2 (power, staggers); plain2HMForwardSwipe 1; plain2HMPowerChop 2 (power, staggers); plain2HMSlash 1; plainGSBackSlash 1; plainGSChop 2 (power, staggers); plainGSForwardPowerB 2 (power, staggers); plainGSX2 1; AttackStartH2HLeft 1; AttackStartH2HRight 1; bashStart 0 (staggers) |
| Malsato the Hungry | atronachfrost | power ForwardPowerAttack_R1 60 (power, staggers, Storm Atronach Attack); power PowerAttack_L1 120 (power, staggers, Storm Atronach Attack); Attack_L1 60 (Flame Atronach Attack); Attack_R1 60 (Flame Atronach Attack); bashPowerStart 360 (power, staggers); bashStart 30 (staggers) |
| Betty Swamp Jelly, Betty Netch | netch | plainLeft 45 (Shock Touch); plainPowerStanding 68 (power, staggers); plainRight 45 (Shock Touch) |
| Lamia Queen | wisp | Attack1 5 (Brain Rot); Attack2 5 (Brain Rot); TouchPush 5 (power, staggers, Brain Rot); bashStart 5 (staggers, Brain Rot) |
| Cabrakan | dwarvensteamcenturion | plainBack 100 (staggers, at 180°); plainChop 100 (staggers); plainForwardPowerLeft 150 (power, staggers); plainForwardPowerRight 150 (power, staggers); plainForwardPowerRushLeft 150 (power, staggers); plainForwardPowerRushRight 150 (power, staggers); plainLeft 100 (staggers, at -90°); plainRight 100 (staggers, at 90°); plainSlash 100 (staggers); plainStab 100; bashStart 75 (staggers) |
| Blighted Brute | vampirebrute | power ForwardPowerAttack 192 (power, staggers, Black Heart Blight); power ForwardPowerDash 210 (power, staggers, Black Heart Blight); power Standing 52 (power, staggers); attackL 35; attackR 140 (Black Heart Blight) |
| Histgaunt, Slyboots | spriggan | L1 50 (Spriggan Poison); PowerAttackForward 75 (power, staggers, Spriggan Poison); PowerAttackForwardShort 75 (staggers, Spriggan Poison); R1 50 (Spriggan Poison); bashStart 50 |
| Tiamat, Chaos of the Sea, The Kraken, Soul of the Kraken | frostbitespider | plain 45; Bite1 68 (power, staggers, Frostbite Poison); Bite2 68 (power, staggers, Frostbite Poison); ComboChop 45 (power, staggers); LeftChop 45; RightChop 45; AttackStartLungeBite 68 (power, staggers, Frostbite Poison); bashPowerStart 18 (power); bashStart 45 |
| Spike-Ox, Great Mock Turtle | mammoth | Attack1 65 (staggers); Attack2 65 (staggers); AttackLeft1 65 (staggers, at -90°); AttackRight1 65 (staggers, at 90°); ForwardPower 98 (power, staggers); StandingPower 98 (power, staggers) |
| Sea Draugen | wisp | Attack1 1; Attack2 1; TouchPush 1 (power, staggers); bashStart 1 (staggers) |
| Wild Centaur | boarriekling | Attack1 0; AttackLeft1 0; AttackRight1 0; ForwardPowerLarge 0 (power, staggers); ForwardPowerShort 0 (power, staggers); StandingPower 0 (power) |
| Sea Draugen | draugr | plain1HMBackSlash 1; plain1HMForwardPower 2 (power, staggers); plain1HMPowerChop 2 (power, staggers); plain1HMPowerSlash 2 (power, staggers); plain1HMSwipe 1; plain1HMX2 1; plain2HMBackSwipe 1; plain2HMForwardPowerChop 2 (power, staggers); plain2HMForwardSwipe 1; plain2HMPowerChop 2 (power, staggers); plain2HMSlash 1; plainGSBackSlash 1; plainGSChop 2 (power, staggers); plainGSForwardPowerB 2 (power, staggers); plainGSX2 1; AttackStartH2HLeft 1; AttackStartH2HRight 1; bashStart 0 (staggers) |
| Blighted Puker | draugr | plain1HMBackSlash 1 (Black Heart Blight); plain1HMForwardPower 2 (power, staggers, Black Heart Blight); plain1HMPowerChop 2 (power, staggers, Black Heart Blight); plain1HMPowerSlash 2 (power, staggers, Black Heart Blight); plain1HMSwipe 1 (Black Heart Blight); plain1HMX2 1 (Black Heart Blight); plain2HMBackSwipe 1; plain2HMForwardPowerChop 2 (power, staggers); plain2HMForwardSwipe 1; plain2HMPowerChop 2 (power, staggers); plain2HMSlash 1; plainGSBackSlash 1; plainGSChop 2 (power, staggers); plainGSForwardPowerB 2 (power, staggers); plainGSX2 1; AttackStartH2HLeft 1; AttackStartH2HRight 1; bashStart 0 (staggers) |
| Revered Daedroth Titan | werewolfbeast | AttackStartBackHand no blow (power, staggers, StaggerFun); AttackStartDual no blow (power, staggers); AttackStartDualRunning no blow; AttackStartDualSprinting no blow; AttackStartHowlExplode 180 (Daedroth Stagger Attack); plainLeft 120 (Daedroth Stagger Attack); AttackStartLeftPower 180 (power, staggers, Daedroth Stagger Attack); AttackStartLeftRunningPower no blow (power, staggers, StaggerFun); AttackStartLeftSide 120 (at -45°, Daedroth Stagger Attack); AttackStartLeftSprinting no blow (knocks down); plainRight 60 (Daedroth Stagger Attack); plainRightPower 180 (power, staggers, Daedroth Stagger Attack); AttackStartRightRunningPower no blow (power, staggers, StaggerFun); AttackStartRightSide 120 (at 45°, Daedroth Stagger Attack); AttackStartRightSprinting no blow (knocks down) |
| Xal Reel-ka | character | power 2HMSprint 20 (power, staggers); power 2HWSprint 20 (power, staggers); power MC_1HMLeft 22 (power, staggers, at -90°); power MC_1HMRight 22 (power, staggers, at 90°); power Sprint 20 (power, staggers); power SprintLeftHand 20 (power, staggers); attackPowerStartBackLeftHand 20 (power, staggers); attackPowerStartBackward 20 (power, staggers); attackPowerStartDualWield 15 (power, staggers); attackPowerStartForward 20 (power, staggers); attackPowerStartForwardH2HLeftHand 20 (power, staggers); attackPowerStartForwardH2HRightHand 20 (power, staggers); attackPowerStartForwardLeftHand 20 (power, staggers); attackPowerStartH2HCombo 10 (power); attackPowerStartInPlace 20 (power, staggers); attackPowerStartInPlaceLeftHand 20 (power, staggers); attackPowerStartLeft 20 (power, staggers); attackPowerStartLeftLeftHand 20 (power, staggers); attackPowerStartRight 20 (power, staggers); attackPowerStartRightLeftHand 20 (power, staggers); plain 10; MC 10; MC_1HMLeft 12 (at -90°); MC_1HMRight 12 (at 90°); plainDualWield 10; AttackStartH2HLeft 10; AttackStartH2HRight 10; plainLeftHand 10; plainSprint 10; plainSprintLeftHand 10; bashPowerStart 15 (power, staggers); bashStart 5 (staggers) |
| Therium | deer | Attack1 65; Attack2 65 (power, staggers); AttackLeft1 65; AttackLeft2 65; AttackRight1 65; AttackRight2 65; ForwardPower 130; ForwardPowerShort 91; SkeeverLungeLong 39; SkeeverLungeMedium 39; SkeeverLungeShort 13; StandingPower 65 |
| Blighted Ghoul | vampirebrute | power ForwardPowerAttack 52 (power, staggers); power ForwardPowerDash 35 (power, staggers); power Standing 52 (power, staggers); attackL 105 (Black Heart Blight); attackR 105 (Black Heart Blight) |
| Vespar | chaurusflyer | power GroundDive 60 (power, staggers); power PowerAttack 40 (power); AttackLtoR 40; AttackRtoL 40 |
| Ixtaxh Voriplasm | horker | Attack2 15 (Voriplasm Colonizing); AttackLeft1 15 (Voriplasm Colonizing); AttackLeft2 15 (Voriplasm Acid); AttackRight1 no blow (Swamp Rot); ForwardPowerShort 15 (power, staggers, Voriplasm Acid); HorkerSwim no blow (Voriplasm Colonizing) |
| Swamp Stalker | sabrecat | Attack1 45 (staggers, Baryonyx Bite); Attack2 90 (power, staggers, Baryonyx Bite); AttackLeft1 68 (at -70°, Bleeding Damage); AttackLeft2 45 (Bleeding Damage); AttackRight1 68 (at 70°, Bleeding Damage); AttackRight2 45 (Bleeding Damage); ForwardPower no blow (power, Yellow Tick); ForwardPowerShort no blow (Yellow Tick) |
| Dreugh Broodmother | frostbitespider | plain 60; Bite1 90 (power, staggers); Bite2 90 (power, staggers); ComboChop 120 (power, staggers, Thunderbolt); LeftChop 120 (Land Dreugh Jump Attack); RightChop 120 (Land Dreugh Jump Attack); AttackStartLungeBite 90 (power, staggers, Land Dreugh Jump Attack); bashPowerStart 24 (power); bashStart 60 |
| Pale Giant Centipede | chaurus | Bite1 50; Bite2 50; ComboChop 62 (power, staggers, Giant Centipede Venom Spit); LBite4 50; LeftChop 50 (at 45°); LeftSide 50 (at -90°); LHeadBash 50 (staggers, at 45°, Centipede Attack); RBite3 50; RHeadBash 50 (staggers, at 45°, Centipede Attack); RightChop 50 (at 45°); RightSide 50 (at 90°); AttackStartLungeBite 38 (power, staggers) |
| Kwama Warrior | vampirebrute | power ForwardPowerAttack 52 (power, staggers, Absorb Health); power ForwardPowerDash 35 (power, staggers, Absorb Health); power Standing 52 (power, staggers, Absorb Health); attackL 35 (Absorb Health); attackR 35 (Absorb Health) |
| Saltwater Crocodile | slaughterfish | LCross 370 (Ataxia); LSlash 490; RCorss 370 (Ataxia); RUppercut 490 |
| Vampiric Xal-Krona | werewolfbeast | AttackStartBackHand 6 (power, staggers, StaggerFun); AttackStartDual 20 (power, staggers, Hist Fever); AttackStartDualRunning 20 (Hist Fever); AttackStartDualSprinting 20 (Hist Fever); AttackStartHowlExplode 20; plainLeft 20 (Hist Fever); AttackStartLeftPower 20 (power, staggers, Hist Fever); AttackStartLeftRunningPower 26 (power, staggers, StaggerFun); AttackStartLeftSide 20 (at -45°, Hist Fever); AttackStartLeftSprinting 40 (knocks down, Hist Fever); plainRight 20 (Hist Fever); plainRightPower 20 (power, staggers, Hist Fever); AttackStartRightRunningPower 26 (power, staggers, StaggerFun); AttackStartRightSide 20 (at 45°, Hist Fever); AttackStartRightSprinting 40 (knocks down, Hist Fever) |
| Wamasu | sabrecat | Attack1 50 (power, staggers, Storm Atronach Attack); Attack2 50 (power, staggers, Storm Atronach Attack); AttackLeft1 80 (at -90°, Swamp Rot); AttackLeft2 80 (Swamp Rot); AttackRight1 80 (at 90°, Swamp Rot); AttackRight2 no blow (Swamp Rot); ForwardPower no blow (power, Swamp Rot); ForwardPowerShort no blow (power, Swamp Rot) |
| Big Caesar | slaughterfish | LCross 100; LSlash 100; RCorss 100; RUppercut 100 |
| River Troll | troll | plainBackwardPower 65 (power); plainForwardPower 98 (power, staggers); plainForwardPowerRush 65 (power); plainLeftA 65; plainLeftB 98 (power, staggers); plainLeftC 65; plainLeftD 65; plainPowerComboA 65 (power); plainPowerComboB 65 (power); plainPowerComboC 65 (power); plainPowerX2 65 (power, staggers); plainRightA 65; plainRightB 65; plainRightC 78; plainRightD 78; plainRightPower 98 (power, staggers); bashStart 65 |
| Cliff Racer | chaurusflyer | power GroundDive 60 (power, staggers); power PowerAttack 40 (power); AttackLtoR 40; AttackRtoL 40 |
| Giant Snail | horker | Attack2 25; AttackLeft1 25; AttackLeft2 25; AttackRight1 25; ForwardPowerShort 38 (power, knocks down, staggers, Snail Slime); HorkerSwim 25 |
| Ashen Giant Centipede | chaurus | Bite1 40; Bite2 40; ComboChop 50 (power, staggers, Giant Centipede Venom Spit); LBite4 40; LeftChop 40 (at 45°); LeftSide 40 (at -90°); LHeadBash 40 (staggers, at 45°, Centipede Attack); RBite3 40; RHeadBash 40 (staggers, at 45°, Centipede Attack); RightChop 40 (at 45°); RightSide 40 (at 90°); AttackStartLungeBite 30 (power, staggers) |
| Voracious Hunger | vampirebrute | power ForwardPowerAttack 20 (power, staggers, Hunger Drain Fatigue); power ForwardPowerDash 20 (power, staggers); power Standing 20 (Hunger Paralyzing Touch); attackL 20 (Hunger Drain Fatigue); attackR 20 (Hunger Drain Fatigue) |
| Netch Calf | netch | plainLeft 35 (Shock Touch); plainPowerStanding 52 (power, staggers); plainRight 35 (Shock Touch) |
| Alpha Drake | canine | Attack1 5; Attack2 5; AttackLeft1 5; AttackLeft2 5; AttackRight1 5; AttackRight2 5; ForwardPower 8 (power, staggers, Rockjoint); ForwardPowerShort 8 (power, staggers, Rockjoint); SkeeverLungeLong 8 (staggers, Rockjoint); SkeeverLungeMedium 5 (Rockjoint); SkeeverLungeShort 8 (staggers, Rockjoint); StandingPower 8 (power, staggers, Rockjoint) |
| Deepclaw Denmaster, Megalanian | sabrecat | Attack1 52 (power, staggers); Attack2 52 (power, staggers); AttackLeft1 35 (at -90°); AttackLeft2 35; AttackRight1 35 (at 90°); AttackRight2 35; ForwardPower 52 (power, staggers, Witbane); ForwardPowerShort 52 (power, staggers, Witbane) |
| Sea Dreugh Arcanist | atronachflame | L1 55; PowerAttackForward1 82 (staggers); PowerAttackForward2 82 (staggers); R1 55 (Wall of Water) |
| Imga Brute | troll | plainBackwardPower 55 (power); plainForwardPower 82 (power, staggers); plainForwardPowerRush 55 (power); plainLeftA 55; plainLeftB 82 (power, staggers); plainLeftC 55; plainLeftD 55; plainPowerComboA 55; plainPowerComboB 55; plainPowerComboC 55; plainPowerX2 55 (power, staggers); plainRightA 55; plainRightB 55; plainRightC 66; plainRightD 66; plainRightPower 82 (power, staggers); bashStart 55 |
| Mating Dreugh | frostbitespider | plain 45; Bite1 68 (power, staggers); Bite2 68 (power, staggers); ComboChop 45 (power, staggers, Thunderbolt); LeftChop 45 (Land Dreugh Jump Attack); RightChop 45 (Land Dreugh Jump Attack); AttackStartLungeBite 68 (power, staggers, Land Dreugh Jump Attack); bashPowerStart 18 (power); bashStart 45 |
| Drider | frostbitespider | Bite1 5 (Frostbite Poison); Bite2 5 (Frostbite Poison); ComboChop 3 (power, staggers); LeftChop 2; RightChop 2; AttackStartLungeBite 8 (power, staggers, Frostbite Poison); bashStart 5 |
| Giant Snake Broodmother | icewraith | power GroundDive 45 (power, staggers, Ice Bite); power PowerAttack 45 (power, staggers, Giant Snake Venom); AttackLtoR 30 (Giant Snake Venom); AttackRtoL 30 (Giant Snake Venom) |
| Tiamat, Chaos of the Sea | character | power 2HMSprint 8 (power, staggers); power 2HWSprint 8 (power, staggers); power MC_1HMLeft 9 (power, staggers, at -90°); power MC_1HMRight 9 (power, staggers, at 90°); power Sprint 8 (power, staggers); power SprintLeftHand 8 (power, staggers); attackPowerStartBackLeftHand 8 (power, staggers); attackPowerStartBackward 8 (power, staggers); attackPowerStartDualWield 6 (power, staggers); attackPowerStartForward 8 (power, staggers); attackPowerStartForwardH2HLeftHand 8 (power, staggers); attackPowerStartForwardH2HRightHand 8 (power, staggers); attackPowerStartForwardLeftHand 8 (power, staggers); attackPowerStartH2HCombo 4 (power); attackPowerStartInPlace 8 (power, staggers); attackPowerStartInPlaceLeftHand 8 (power, staggers); attackPowerStartLeft 8 (power, staggers); attackPowerStartLeftLeftHand 8 (power, staggers); attackPowerStartRight 8 (power, staggers); attackPowerStartRightLeftHand 8 (power, staggers); plain 4; MC 4; MC_1HMLeft 5 (at -90°); MC_1HMRight 5 (at 90°); plainDualWield 4; AttackStartH2HLeft 4; AttackStartH2HRight 4; plainLeftHand 4; plainSprint 4; plainSprintLeftHand 4; bashPowerStart 6 (power, staggers); bashStart 2 (staggers) |
| Rootworm, Siligonder | chaurus | Bite1 20; Bite2 20; ComboChop 30 (power, staggers); LBite4 20 (Chaurus Poison); LeftChop 20 (at 45°, Rattles); LeftSide 20 (at -90°, Rattles); LHeadBash 20 (staggers, at 45°); RBite3 20 (Chaurus Poison); RHeadBash 20 (staggers, at 45°); RightChop 20 (at 45°, Rattles); RightSide 20 (at 90°, Rattles); AttackStartLungeBite 30 (power, staggers, Chaurus Poison) |
| Jimasu | sabrecat | Attack1 20 (power, staggers, Varanid Bite); Attack2 20 (power, staggers, Varanid Bite); AttackLeft1 32 (at -90°, Slash and Tear); AttackLeft2 32 (Slash and Tear); AttackRight1 32 (at 90°, Slash and Tear); AttackRight2 no blow (Yellow Tick); ForwardPower no blow (power, Yellow Tick); ForwardPowerShort no blow (power, Yellow Tick) |
| Megalania | sabrecat | Attack1 20 (power, staggers, Varanid Bite); Attack2 20 (power, staggers, Varanid Bite); AttackLeft1 32 (at -90°, Slash and Tear); AttackLeft2 32 (Slash and Tear); AttackRight1 32 (at 90°, Slash and Tear); AttackRight2 no blow; ForwardPower no blow (power); ForwardPowerShort no blow (power) |
| King Spider Crab | mudcrab | ComboChop 25 (power); LeftChop 25; LSide 25 (at -90°); RightChop 25; RSide 25 (at 90°); AttackStartLungeBite 38 (power) |
| Leech | horker | Attack2 20 (Drain Blood); AttackLeft1 20 (All Diseases); AttackLeft2 no blow (Drain Blood); AttackRight1 20 (All Diseases); ForwardPowerShort 30 (power, staggers, All Diseases); HorkerSwim 20 (All Diseases) |
| Cipactli | werewolfbeast | AttackStartBackHand 6 (power, staggers, StaggerFun); AttackStartDual 20 (power, staggers); AttackStartDualRunning 20; AttackStartDualSprinting 20; AttackStartHowlExplode 20; plainLeft 20; AttackStartLeftPower 20 (power, staggers); AttackStartLeftRunningPower 26 (power, staggers, StaggerFun); AttackStartLeftSide 20 (at -45°); AttackStartLeftSprinting 40 (knocks down); plainRight 20; plainRightPower 20 (power, staggers); AttackStartRightRunningPower 26 (power, staggers, StaggerFun); AttackStartRightSide 20 (at 45°); AttackStartRightSprinting 40 (knocks down) |
<!-- /table -->

### Their spells

<!-- table:beast spells -->
| Creature | Spells, shouts and abilities on its race and actors |
|---|---|
| Karkinos, Great Crab of Lerna | Crab claws, Mudcrab abilities |
| Phorcys, Old Man of the Sea | Giant Stomp, Magic Resistance |
| Ymir, Father of Frost | Frost Atronach abilities, Frost atronach fx, Wisp abilities |
| The Curruid | Chaurus Poison, Chaurus effects |
| Iku-Turso, the Eternal | Horker abilities |
| Shade of Vulom | Dragon Priest abilities, Ebonyflesh, Ghost Ability, Mayhem, Vulom's Blizzard, Vulom's Drain Life, Vulom's Fire Storm, Vulom's Greater Ward, Vulom's Lightning Storm, Vulom's Raise Dead |
| Hydra | Chain Lightning, Chaurus Poison, Dragon abilities, Fire Breath, Fire Dragon abilities, Flame Atronach abilities, Frost Breath, Frostbite Poison |
| Alpha Dreugh | Chain Lightning, Fast Healing, Fire Breath, Fireball, Firebolt, Flames, Frostbite, Healing, Ice Spike, Ice Storm, Icy Spear, Lightning Bolt, Sparks, Steadfast Ward, Stoneflesh |
| Prowler | Cleaner Abilities, Dwarven resistances |
| Prowler | Cleaner Abilities, Dwarven resistances |
| Prowler | Cleaner Abilities, Dwarven resistances |
| Griffin | Cyclone, Dragon abilities, Flame Atronach abilities, Storm Call |
| Swamp Leviathan | Resist Disease, Underwater Benefits, Underwater Flurry |
| Jormungandr, The Midgard Serpent | Dragon Bite, Flame Atronach abilities, Frost Breath, Ice Storm, Jormungandr Abilities, Tail Stagger |
| Blighted Abomination | Corprus Abilities |
| Malsato the Hungry | Necro Skeleton Ability |
| Betty Swamp Jelly | Netch abilities |
| Betty Netch | Netch abilities |
| Lamia Queen | Balyna's Balm, Chain Lightning, Ebonyflesh, Egg Mother Spear, Fast Healing, Fireball, Firebolt, Flames, Frostbite, Ice Spike, Ice Storm, Icy Spear, Incinerate, Ironflesh, Lightning Bolt, Lightning Cloak, Oakflesh, Sparks, Stoneflesh, Thunderbolt, zzzM150LE_Lamia_Ab_All, zzzM150LE_Lamia_Ab_Fire, zzzM150LE_Lamia_Ab_Frost, zzzM150LE_Lamia_Ab_Shock |
| Cabrakan | Ash Breath, Ash Spray, Cyclone, Dwarven centurion abilities, Dwarven resistances, Flame Explosion, Whirlwind Cloak |
| Blighted Brute | Corprus Abilities |
| Histgaunt | Burnt Spriggan abilities, Flames |
| Tiamat, Chaos of the Sea | Chain Lightning, Fast Healing, Frost Cloak, Ghost Ability, Ice Cloak Freeze, Lightning Bolt, Lightning Cloak, Lightning Cloak Drain, Lightning Storm, Steadfast Ward, Steam breath, Stoneflesh, Storm Atronach Attack, Storm Atronach abilities, Summon Sea Draugen, Summon Sea Ghost, Summon Spawn of Jormungandr, Summon Spawn of Karkinos, Summon Spawn of Leviathan, Summon Spawn of Ymir |
| Spike-Ox | Mammoth abilities |
| Huitzilopochtli | Dragon Bite, Fire Ball, Fire Dragon abilities, Flame Atronach abilities, Solar Storm, Sunbeam |
| Sea Draugen | Chill Touch, Ice Storm, Ice Volley, Summon Sea Ghost, Wisp abilities |
| Kukulkan | Ancient Xanmeer Summon, Dragon Bite, Dragon Disarm, Dragon Unrelenting Force, Dragon abilities, Fire Dragon abilities, Flame Atronach abilities, Venom Spit |
| Wild Centaur | Riekling Abilities |
| Sea Draugen | Draugr Abilities |
| Blighted Puker | Corprus Abilities, Corprus Puke |
| Revered Daedroth Titan | Fire Breath, Werewolf Abilities |
| Xal Reel-ka | Conjure Flame Atronach, Conjure Frost Atronach, Conjure Spectral Wamasu, Conjure Storm Atronach, Dread Zombie, Ebonyflesh, Fast Healing, Firebolt, Frostbite, Grand Healing, Greater Ward, Histskin, Ironflesh, Lightning Bolt, Lightning Cloak, Raise Zombie, Resist Disease, Sparks, Waterbreathing |
| Blighted Ghoul | Corprus Abilities |
| Ixtaxh Voriplasm | Flame Atronach abilities |
| Swamp Stalker | Flurry, Resist Disease, Underwater Benefits |
| Dreugh Broodmother | Dreugh Range Attack, Land Dreugh abilities |
| Pale Giant Centipede | Giant Centipede Venom Spit, Spriggan abilities |
| Kwama Warrior | Gargoyle Abilities, Gargoyle Visual FX |
| Saltwater Crocodile | Mudcrab abilities |
| Vampiric Xal-Krona | Behemoth Abilities, Resist Frost, Vampire's Servant, Vampiric Drain, Vampiric Strength, Weakness to Fire |
| The Kraken | Shock Spit |
| Wamasu | Frost Atronach abilities |
| Big Caesar | Weakness to Fire |
| River Troll | River Troll abilities |
| Cliff Racer | Call Cliff Racer, Chaurus effects |
| Great Mock Turtle | Mammoth abilities |
| Slyboots | Drain Life, Flames |
| Giant Snail | Flame Atronach abilities |
| Ashen Giant Centipede | Giant Centipede Venom Spit, Spriggan abilities |
| Voracious Hunger | mihailhungerABentrace_spell, mihailhungerABentrace_spell2 |
| Netch Calf | Netch abilities |
| Netch Calf | Netch abilities |
| Sea Dreugh Arcanist | abilities, Land Dreugh abilities, Sea Witch Healing, Torrent |
| Imga Brute | Troll abilities |
| Mating Dreugh | Dreugh Range Attack, Land Dreugh abilities |
| Cabrakan | Ashspawn Death FX, Firebolt |
| Nyx | Ashspawn Death FX, Frost Atronach abilities, Frost atronach fx |
| Drider | Conjure Dremora Lord, Fireball, Frostbite, Frostbite Poison, Lightning Cloak |
| Giant Snake Broodmother | DLC2TameDragonNoFlyAbility, Dragon abilities |
| Tiamat, Chaos of the Sea | AbBlizzardCastBodyFX, AbLightningStormCastBodyFX, Chain Lightning, Fast Healing, Frost Atronach abilities, Frost Breath, Frost Cloak, Frost atronach fx, Highborn, Ice Cloak Freeze, Ice Form, Lightning Bolt, Lightning Cloak, Lightning Cloak Drain, Lightning Storm, MQ206AlduinFirestormSpell, Steadfast Ward, Steam breath, Stoneflesh, Storm Atronach Attack, Storm Atronach abilities, Storm Call, Summon Sea Draugen, Summon Sea Ghost, Summon Spawn of Jormungandr, Summon Spawn of Karkinos, Summon Spawn of Leviathan, Summon Spawn of Ymir, Unrelenting Force |
| Rootworm | Chaurus Poison, Chaurus effects |
| Jimasu | Lightning Cloak Drain, Megalania abilities, Slash and Tear, Varanid Bite |
| King Spider Crab | Crab claws, Mudcrab abilities |
| Soul of the Kraken | Ghost Ability, Shock Spit |
| Hrímþursar | Frost Atronach abilities, Frost atronach fx |
| Hrímþursar | Frost Atronach abilities, Frost atronach fx |
| Leech | Leech Abilities |
| Siligonder | Chaurus Poison, Chaurus effects |
| Cipactli | Night Eye, Werewolf Abilities, Werewolf Claws |
| Spawn of Karkinos | Crab claws, Mudcrab abilities |
| Megalanian | Frostbite Poison, Slow Time |
<!-- /table -->

### The idle records of each behaviour

An idle record gives an event that a package or a script can play on the creature: a roar, a stagger, a feeding, a rise from the ground. The full lists are at the end of the data file, one line for each behaviour.

<!-- table:beast moves -->
| Behaviour | Bosses above that use it | Attack events in the idle records | Other events in the idle records |
|---|---|---|---|
| atronachflame | 1 | none | 24 |
| atronachfrost | 9 | none | 20 |
| boarriekling | 1 | none | 20 |
| canine | 1 | none | 30 |
| character | 2 | attackPowerStart_MC_1HMLeft, attackPowerStart_MC_1HMRight, attackPowerStartBackLeftHand, attackPowerStartDualWield, attackPowerStartForwardH2HLeftHand, attackPowerStartForwardH2HRightHand, attackPowerStartH2HCombo, attackPowerStartInPlaceLeftHand, attackPowerStartLeft, attackPowerStartLeftLeftHand, attackPowerStartRightLeftHand, attackRelease, attackReleaseL, attackStart, attackStart_MC_1HMLeft, attackStart_MC_1HMRight, attackStartDualWield, AttackStartH2HLeft, AttackStartH2HRight, attackStartLeftHand | 661 |
| chaurus | 5 | attackStop | 27 |
| chaurusflyer | 2 | none | 22 |
| deer | 1 | none | 28 |
| dragon | 5 | none | 64 |
| dragonpriest | 2 | none | 36 |
| draugr | 3 | attackRelease, attackStart1HMBackSlash, attackStart1HMPowerChop, attackStart1HMPowerSlash, attackStart1HMSwipe, attackStart1HMX2, attackStart2HMAttackChop, attackStart2HMForwardPowerChop, attackStart2HMPowerChop, attackStart2HMSlash, attackStartGSBackSlash, attackStartGSChop, attackStartGSForwardPowerB, attackStartGSX2, attackStartH2HLeft, attackStartH2HRight, attackStop | 70 |
| dwarvensteamcenturion | 1 | none | 29 |
| frostbitespider | 6 | attackStop | 24 |
| giant | 1 | attackStart_ClubAttack1, attackStart_HandSwipeAttack | 29 |
| horker | 4 | none | 29 |
| icewraith | 1 | none | 15 |
| mammoth | 2 | none | 18 |
| mudcrab | 3 | none | 20 |
| netch | 4 | attackStartLeft, attackStartPowerStanding, attackStartRight | 17 |
| sabrecat | 7 | none | 30 |
| slaughterfish | 7 | none | 16 |
| spriggan | 2 | none | 30 |
| troll | 2 | none | 30 |
| vampirebrute | 4 | attackStart_attackL, attackStart_attackR | 19 |
| werewolfbeast | 3 | attackStartLeft, AttackStartLeftPower, AttackStartRightPower | 29 |
| wisp | 2 | none | 23 |
<!-- /table -->

### Every other creature of the mods

<!-- table:beast rest -->
| Mod | Races | Each race, its length in metres and the health on its strongest actor |
|---|---|---|
| Anglerfish | 1 | FA06AnglerfishRace (2.8 m, 360) |
| Black Marsh and Valenwood | 7 | BMNagaRace (2 m, 369); DragonRaceDUPLICATE001 (no actor uses it); DragonRace2 (no actor uses it); ArgonianRaceDUPLICATE001 (no actor uses it); LoathialTribe (no actor uses it); Succubusrace (1.9 m, 0); ZombieRace (2 m, 331) |
| Bloodmoon dungeons | 1 | BloodmoonMudcrabMerchantRaceNEW (1.9 m, 35) |
| Curse of Cipactli | 34 | CIPHTBMCrocodileRace (7 m, 360); CIPHTBMSwampRatRace (1.1 m, 15); CIPHTBMLizardRace (2.1 m, 120); CIPHTBMHackwing2Race (4.7 m, 145); CIPHTBMFrogRace (0.8 m, 25); CIPHTBMCipactliRace (no actor uses it); CIPHTBMBrushBoarRace (1.8 m, 210); CIPHTBMMudRunnerRace (2.7 m, 50); CIPHTBMSnakeRace (no actor uses it); CIPHTBMMudSharkRace (1 m, 360); CIPHTBMShineRaceD (2.5 m, 100); CIPHTBMJaguarRace (2.7 m, 150); CIPHTBMCentipedeRace (2.6 m, 10); CIPHTBMMosquitoRace (1.1 m, 45); CIPHTBMMireGauntRace (2.5 m, 195); CIPHTBMBloodFliesRace (size not readable, 70); CIPHTBMDuckbillRace (5.8 m, 50); CIPHTBMDuckBillMaleRace (5 m, 22); CIPHTBMGallimimusRace (2.6 m, 22); CIPHTBMTrikeRace (3.3 m, 22); CIPHTBMDuckbillBabyRace (2.5 m, 15); CIPHTBMSkeletonArgRace (2 m, 50); CIPHTBMWamasuRace (7 m, 137); CIPHTBMBantamGuarRace (0.9 m, 25); mihailvoriplasmrace2 (1.7 m, 113); mihailvoriplasmrace (2.3 m, 136); CIPHTBMRipperEelRace (6 m, 35); mihailwillothewisprace (1.6 m, 60); CIPHTBMBehemothRace (2.5 m, 95); CIPHTBMBogBlightRace (2.1 m, 150); CIPHTBMBogBlightFRace (no actor uses it); mihailsnakeraceRATTLE (4.4 m, 50); mihailsnakerace (4.7 m, 50); mihailsnakeraceVIPER (3.5 m, 50) |
| Giant Leeches | 3 | BW21_SmallLeechRace (1.8 m, 192); BW21_MediumLeechRace (2.7 m, 192); BW21_LargeLeechRace (3.6 m, 192) |
| Goliath Groupers | 1 | GoliathGrouperRace (3.2 m, 360) |
| Gorgons (Medusa) | 1 | GorgonRace (3.2 m, 140) |
| Here There Be Monsters | 8 | HTBMTiamat2Race (no actor uses it); HTBMTiamatSoul2Race (4.3 m, 231); HTBMSeaTiamatSoulRace (no actor uses it); HTBMSharkRace (7.7 m, 30); HTBMSeaGhost2Race (1.3 m, 95); HTBMLeviathanSpawnRace (4.3 m, 130); HTBMAtaliRace (2.4 m, 75); HTBMDraugenMaleBRace (2.3 m, 120) |
| King of the Murkmire | 23 | AlitRace (2.1 m, 215); KotuGavaRace (1.4 m, 91); KotuGavaGiantRace (4 m, 253); BW21LargeSnailRace (4.5 m, 166); BW21SnailRace (2.7 m, 30); NagaRace (2.4 m, 339); mihailseaturtle_npc_race (no actor uses it); CrocodileWaterRace (7.8 m, 275); CrocodileSaltWaterRace (no actor uses it); mihailfrog_race (1 m, 25); mihailarachasrace (no actor uses it); mihailarachasraceARMORED (no actor uses it); mihailarachasracePOISON (no actor uses it); mihailarachasraceYOUNG (no actor uses it); mihailarachasraceARMOREDboss (no actor uses it); mihailarachasracePOISONboss (no actor uses it); mihailgiantsnakerace2SMALL (no actor uses it); mihailgiantsnakerace3BIG (no actor uses it); VoriplasmRace02 (1.5 m, 237); mihailguar_race (2.5 m, 170); CrocodileLandRace02 (no actor uses it); ArgonianSkeletonRace (2 m, 160); ArgonianBruteRace (size not readable, 340) |
| Mihail's dreughs | 2 | mihailseadregh_race_ORANGE (1.2 m, 315); mihaillanddreugh_race2 (no actor uses it) |
| Mihail's hummingbirds | 1 | mihailhummingbirdrace (0.2 m, 1) |
| Mihail's kagouti | 1 | mihailkagoutirace (2.3 m, 261) |
| Mihail's nix hounds | 1 | mihailnixhound_race (1.5 m, 160) |
| Moonpath to Elsweyr | 3 | Sabretiger_race (no actor uses it); HyenaRace (3 m, 217); anvilGuarRace_SOK (6 m, 220) |
| Otters | 1 | OtterRace (3.5 m, 95) |
| Project AHO | 20 | DwaSpSnippyRace (1.4 m, 290); DwaSpMudcrab01Race (1.2 m, 5); DwaSpMudcrab02Race (1.2 m, 5); DwaSpMudcrab01LgRace (2.5 m, 55); DwaSpMudcrab02LgRace (2.5 m, 55); DwaSpLibSpider01Race (1.6 m, 213); DwaSpLibSpider02Race (1.6 m, 213); DwaSpLibSpider03Race (1.6 m, 213); DwaSpLibSpider04Race (1.6 m, 213); DwaSpLibSpider05Race (1.6 m, 213); DwaSpLibSpider06Race (1.6 m, 213); DwaSpLibSpider07Race (1.6 m, 213); DwaSpDwemerologist01 (1.8 m, 366); DwaSpDwemerologist02 (1.8 m, 367); DwaSpMudcrab03Race (1.9 m, 35); DwaSpJumperRace (4.5 m, 200); DwaSpMagicAnomalyRace (2 m, 316); DwaSpDweSkeleton01Race (2.1 m, 160); DwaSpDweSkeleton02Race (2.1 m, 160); DwaSpDweSkeleton03Race (2.1 m, 160) |
| Sabertooth Salmon | 1 | SabertoothSalmonRace (3.6 m, 360) |
| Shroom Beetles | 2 | ShroomBeetleRace (0.9 m, 10); ShroomBeetleRacePet (0.9 m, 10) |
| Tropical Skyrim | 2 | TheriumRace (3 m, 260); RaptorRace (4.5 m, 149) |
| Tuna | 2 | BW21BlueFinTunaRace (2.8 m, 360); BW21YellowFinTunaRace (2.2 m, 360) |
| journey-to-baan-malur | 34 | ScuttlerRace (no actor uses it); mihailcorprusstalkerrace (no actor uses it); SoM_00guarrace (no actor uses it); DunmerRaceChild (1.3 m, 0); mihailbanekamp_race (no actor uses it); mihailbanekin_raceFIRE (size not readable, 77); mihailhighclannfear_race (2.8 m, 310); SOMRKwamaForagerRaceNEW (4 m, 185); nixoxrace (2.9 m, 355); Som_00DraugrSpiritRacesmm (no actor uses it); nixoxraceMOUNT (2.8 m, 355); mihailguar_race_tiger (no actor uses it); mihailcrocodilesrace (4.7 m, 75); mihailcrabmerchantrace (size not readable, 154); SOMRKwamaForagerRace (no actor uses it); 00OrnadaRace (no actor uses it); 00DesertScorpionRace (no actor uses it); mihailguar_race (2.9 m, 275); mihailbantamguarrace (0.9 m, 25); mihailkagoutiraceDUPLICATE001 (2.1 m, 215); mihailnixhoundrace (1.6 m, 152); GoblinRace (2.2 m, 356); KwamaWorkerRaceNEW (no actor uses it); SOMRKwamaScribRace (no actor uses it); SOMRKwamaWorkerRace (no actor uses it); mihailguar_race_pony (1.2 m, 111); mihailnixhound_race (1.5 m, 160); SoM_00BoarRace (no actor uses it); SoM_00bonehorrorspiderrace (no actor uses it); mihailbanekin_race (no actor uses it); AlitRace (3.1 m, 390); mihailinfantcorprusrace (no actor uses it); mihailcorprussorcererrace (no actor uses it); mihailscamp_race (1.6 m, 171) |
| nyhus | 7 | NyhusDraugrRace (2.1 m, 340); SOTWolfRace (2.7 m, 202); DragonRaceDUPLICATE001 (no actor uses it); NyhusZombieRace1 (2.3 m, 120); NyhusTrollRace (2.9 m, 350); MorrowindGuarMountRace (4.4 m, 150); MorrowindGuarRace (3.5 m, 150) |
| wyrmstooth | 1 | WTFaelorWolfRace (2.7 m, 62) |
<!-- /table -->

### The hydra's body

The scale that its plugin gives the actor is not readable, so these are the sizes at a scale of 1.

<!-- table:hydra -->
| Mesh of the hydra | Width x length x height, m |
|---|---|
| first phase | 2.6 x 5.1 x 2.5 |
| second phase | 2.6 x 5.1 x 2.5 |
| third phase | 2.5 x 5.1 x 2.1 |
| fourth phase | 2.2 x 3.9 x 1.4 |
| severed head | 1 x 6.3 x 3.1 |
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
