# Skyrim's dungeons, measured from the plugin files

Evidence for [the dungeon guide](../../design/dungeon-design.md), 2026-12-28.

Read with the record reader `tools/argonia_world/esm.py`. Data: `~/games/skyrimse/Data`. Vanilla is Skyrim.esm + Update.esm + Dawnguard.esm + Dragonborn.esm merged, later records winning.

## Findings

1. A vanilla sample dungeon (median of 31) has 2 interior cells, 31 room markers, 5,837 m2 of walkable floor, 38 actors, 1 boss, 34 trap pieces, 5 triggers, 5 levers and 8 barriers. Size classes are in the table below.
2. Traps are the common thing and puzzles the rarer one. Over 167 dungeon locations: 123 (74%) have a trap piece or trigger, 98 (59%) a lever, chain, button or valve, 37 (22%) a puzzle piece (a lower bound: see Method).
3. Another way out: 72 of 167 (43%) have two or more outside doors; 93 (56%) have a loop through load doors (which a second outside door also makes); 63 (38%) are more than one cell.
4. Floors are mostly single-layer: the median share of floor with another floor above or below it is 6% (sample range 1% to 19%). The tallest single cell has a median of 33 m.
5. Sample dungeons with no puzzle piece and many traps exist (Forelhost has claw doors only, 97 trap pieces and 27 triggers); the puzzle-heavy ones are Vahlok's Tomb (plate path), Nchardak (water levels and cubes), Folgunthur, Saarthal, Fahlbtharz (resonators) and Shroud Hearth.
6. Barred or one-sided doors are rare as a record: 29 of 167. Loops inside one cell (a drop or lever gate back to the start) cannot be read from the door graph.

## King of the Murkmire: stone-work pieces we can reuse

Bases are in `King of the Murkmire.esp`; "placed" is the number of refs in that plugin. Behaviour is read from the script (vanilla sources in `~/.argonia/ref/vanilla-scripts`, KotM's in its `source/scripts`).

| base | placed | what it does |
|---|---|---|
| XanmeerPuzzlePillar01 (mesh `argonia\xanmeer\traps\puzzlepillar01.nif`) | 20 | turning pillar; `defaultPuzzlePillarNoFurn` compares initialState with solveState |
| XanmeerPuzzleLever01 | 5 | `defaultPillarPuzzleLeverNoFurn`: pulled, opens the success target if the pillars are right, else sets off the failure targets (darts) |
| XanmeerLever01 | 17 | plain lever (`NorLever01SCRIPT` plays pull and push; `TrapLever` sends the activation on) |
| XanmeerPortcullisLarge01 | 5 | large gate, `default2StateActivator` open and close |
| XanmeerGate01, AYLDDoorGate03 (DOOR, same mesh) | 12, 2 | gate door record, no script |
| XanmeerRetractableBridge01 | 1 | bridge that extends and retracts (`default2StateActivator`) |
| XanmeerMagicBarrierActivator + XanmeerMagicBarrierTrigger | 7 + 7 | ghost barrier: the trigger disables it while the player carries a stone from the Vakka stone list and restores it on leaving (`xanmeermagicbarrierscript.psc`) |
| XanmeerTrapPressurePlate | 3 | plate that goes down and activates what is linked (`PressurePlate`) |
| XanmeerTrapPedestal01 | 1 | weight pedestal: fires when the thing is taken off (`PressureReleasePlate`) |
| XanmeerTrapPedestal01KJQ | 2 | quest pedestal: with the crystal held, shows a message and sets a quest stage (`kajinjatquestpedestalscript.psc`) |
| XanmeerTrapDartPortSingle01 (+Child) | 6 (+70) | dart ports (`DartTrap`) |
| XanmeerTrapFlamethrower01 (Dwemer port mesh) | 9 | flame jet (`TrapFlamethrower`) |
| XanmeerTrapBladeSwinging01 (vanilla mesh) | 18 | swinging blade (`BladeTrap`) |
| XanmeerTrapWallWood (vanilla mesh) | 2 | swinging wall (`TrapSwingingWall`) |
| XanmeerTrapPlatformStairs01 (vanilla mesh) | 2 | platform stairs record, no script on the base |
| XanmeerArgonianBust03Door01 / 02 (`chompyanim` meshes) | 11, 4 | carved head with a moving jaw; no script on the base |
| ArgoniaVineTrap01, HistRootTrap01 (`argonia\vinetrap.nif`) | 25, 12 | lashing vine (`DLC2TrapApoTentacle`: strikes when its own trigger volume is entered) |
| HistRootBlocker (vanilla root mesh) | 12 | root that opens when the player hits it and disables its linked ref (`histrootblockerscript.psc`) |
| HotMudDamageTrigger | 7 | damage volume (`DLC1LD_LavaTriggerScript`) |
| AYLDTablet* (four, vanilla Labyrinthian stones) | 10 | `dunLabyrinthianMazeTabletScript` |
| AYLDButton01 | 10 | Ayleid push button (`ccBGS_ARButtonScript`, `TrapLever`) |

Not placed in its esp: XanmeerTrapWall (`largetrap01.nif`), XanmeerBladeTrap01, AYLDTrapLongSpikes01, AYLDTrapBridgeBlade01, AYLDTrigPressurePlate01. Meshes with no base record found by my name filter: `largetrap02.nif`, `turtlepuzzlepillar.nif`.

`XanmeerResources.esp` (the Xanmeer tileset) has one activator, XanmeerMouthDoorActi (`chompyanim`, no script), and no interior cell. `CCAyliedRuinsResources.esp` has no interior cell and five activators: ccBGS_ARRetractableBridge01 (`default2StateActivator`), ARTrapBladeSwinging01 (`BladeTrap`), ARTrapWelkyndStone01 (`SAMagicTrapNoSoulgem`: a spell-casting trap that needs no soul gem), ARPuzzlePillar (`defaultPuzzlePillarScript`), ARPitRetractableStairs02 (`SAPlayAnimationOnActivate`). The Ayleid Ruins Building Kit is held as loose meshes and textures with no plugin in its mod folder.

## Sirenroot: what it does

11 one-cell levels (plus a daydream cell, left out), 36,990 m2, 27 inner load-door pairs. It works by Ayleid push buttons (69, among them gem-coloured ones), portcullis, screen and solid gates (102), secret doors (22), trap doors (32), falling rock (59 pieces), rising water moved by script (`evgsr02waterrisescript`, `evgsr09raisewater2`, `evgsr05watertimer`), blocks moved by `TranslateToRef` (`evgsr05blocklower1`, `evgsr08cubeleverss`), gem pedestals that start the next step, a timed colour-button door puzzle (`evgsr05finalroompuzzle`) and a scripted climb or swim that moves the player between points (`evgsrvanillatraversalscript`, 19 refs). Its cells mostly have no room markers.

## Already held in the repo

No per-dungeon measurement of this kind was found. `docs/research/new-art/interiors-by-kind.md:156` counts 314 dungeon cells (vanilla+DLC 259, BM&V 20, mods 35; median refs 928), for furnishing. `docs/research/skyrim/moving-things.md` covers gates, bridges, water and lifts as blocks. `docs/design/underground.md` is our plan for delves.

## Method

- Dungeon = a LCTN record; its cells are the interior cells whose XLCN is it or a child of it. Bloodskal Barrow is taken by cell editor id (its cells belong to Raven Rock Mine's location). Fort Greymoor has no LocTypeDungeon keyword; it is in the sample, not in the province counts.
- Worldspace parts (Blackreach, Skuldafn, the Labyrinthian and Alftand exteriors) are not cells and are not counted in any column but "outside doors".
- Counts are placed refs, including refs that start disabled or that a quest enables. A trap is one piece (one dart port, one spear, one oil pool), not one installation.
- Rooms/portals: refs of the RoomMarker (00001F) and PortalMarker (000020) bases. They are render-culling boxes, not designed rooms.
- Walk m2: navmesh triangle area, 70 units = 1 m. Tallest cell: highest minus lowest navmesh vertex in one cell. Multi-level %: share of 128-unit floor squares with two or more navmesh layers more than 160 units apart.
- Actors: ACHR refs, friendly and dead ones included. Boss: ref with a location ref type whose name contains Boss (not miniboss).
- Trap pieces: base editor id or model names a trap, pressure plate, lava or hot-mud damage volume. Triggers = pressure plates, trip wires, hinge triggers. Rune hazards count only when placed as PHZD.
- Levers: activators named or scripted as lever, chain, pull bar, handle, button, valve or wheel.
- Barriers: portcullis, gate, retractable or draw bridge, cage bridge, secret door, trap door, water gate, magic barrier. In brackets, those with an activate parent (opened by something else).
- Puzzle refs: pieces matched by base or ref script (rotating pillars, claw doors and keyholes, plate paths, Dwemer cubes and water gates, resonators, braziers, puzzle levers, dungeon-named puzzle scripts). A lower bound: a puzzle made only of quest script and triggers is not seen.
- Outside doors: load doors leading out of the dungeon's cell set. Door loops: independent cycles in the graph of cells joined by load-door pairs, with everything outside as one node. A loop inside one cell (drop, lever gate back to the start) is not visible to this.
- Drop links: navmesh edge links of type 2 whose target is more than 200 units (2.9 m) lower. Type 2 = drop down was checked on all 650 pairs: every type 2 link goes down (5th to 95th percentile -1316 to -45 units), every type 1 up. Only drops an NPC may follow are linked, so a player-only fall (Kagrenzel's pit) does not show.
- Barred/one-sided: refs with the doorBar script / doors locked at level 255 with no key.

## Medians by size class (31 sample dungeons)

| measure | small (<3000 m2), n=8 | medium (3000-6000), n=8 | large (6000-10000), n=6 | largest (>=10000), n=9 | all n=31 |
|---|---|---|---|---|---|
| cells | 1.0 | 2.0 | 3.0 | 3.0 | 2.0 |
| room markers | 17.5 | 30.5 | 35.5 | 42.0 | 31.0 |
| portals | 11.5 | 22.0 | 31.0 | 28.0 | 22.0 |
| inner load-door pairs | 0.0 | 2.0 | 2.0 | 2.0 | 1.0 |
| outside doors | 2.0 | 1.0 | 1.5 | 2.0 | 2.0 |
| walkable m2 | 1966.0 | 4886.0 | 7561.5 | 12474.0 | 5837.0 |
| tallest cell, m | 24.4 | 25.6 | 32.05 | 42.2 | 33.4 |
| sum of cell heights, m | 27.55 | 42.15 | 62.05 | 90.8 | 50.3 |
| multi-level floor % | 5.0 | 7.5 | 6.5 | 6.0 | 6.0 |
| actor refs | 12.5 | 36.0 | 38.0 | 54.0 | 38.0 |
| boss refs | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| trap pieces | 11.5 | 56.0 | 46.0 | 31.0 | 34.0 |
| trigger pieces | 2.0 | 4.0 | 6.0 | 3.0 | 5.0 |
| trap/trigger kinds | 4.5 | 4.5 | 7.0 | 5.0 | 5.0 |
| levers/chains/buttons/valves | 1.5 | 3.0 | 5.5 | 7.0 | 5.0 |
| barriers | 2.5 | 12.5 | 19.5 | 12.0 | 8.0 |
| puzzle refs | 0.5 | 2.5 | 9.0 | 9.0 | 2.0 |
| containers | 31.5 | 39.0 | 64.5 | 32.0 | 33.0 |
| boss chests | 1.0 | 1.5 | 1.0 | 1.0 | 1.0 |
| drop links | 0.0 | 3.0 | 4.0 | 0.0 | 1.0 |
| door loops | 1.0 | 1.0 | 1.0 | 2.0 | 1.0 |

## All dungeon locations with interior cells: n=167 (E3 demo left out)

| has | dungeons | share |
|---|---|---|
| any trap piece or trigger | 123 | 74% |
| any damaging trap | 120 | 72% |
| any lever/chain/button/valve | 98 | 59% |
| any puzzle piece (my list) | 37 | 22% |
| any lever or puzzle piece | 101 | 60% |
| any barrier (gate, bridge, secret or trap door) | 105 | 63% |
| two or more outside doors | 72 | 43% |
| two or more doors into a worldspace | 63 | 38% |
| a loop through load doors | 93 | 56% |
| a navmesh drop link over 3 m | 60 | 36% |
| barred or one-sided door | 29 | 17% |
| a boss ref | 132 | 79% |
| more than one cell | 63 | 38% |

## Sample, smallest to largest by walkable area

| dungeon | class | cells | rooms/portals | inner load-door pairs | outside doors | walk m2 | tallest cell m | multi-level % | actors/boss | trap pieces+triggers | levers etc | barriers (activate-parented) | puzzle refs | containers/boss chests | drop links (max m) | door loops | barred/one-sided |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Halted Stream Camp | small | 1 | 5/3 | 0 | 2 | 587 | 20.3 | 5 | 4/1 | 27+3 | 0 | 0 (0) | 0 | 33/1 | 0 (0.0) | 1 | 0/0 |
| White River Watch | small | 1 | 7/4 | 0 | 2 | 592 | 38.4 | 3 | 13/0 | 0+0 | 1 | 0 (0) | 0 | 30/0 | 0 (0.0) | 1 | 0/0 |
| Geirmund's Hall | small | 1 | 22/13 | 0 | 1 | 1749 | 33.5 | 5 | 21/2 | 18+7 | 7 | 5 (3) | 13 | 14/2 | 1 (20.6) | 0 | 0/0 |
| Yngol Barrow | small | 1 | 19/18 | 0 | 2 | 1903 | 27.5 | 5 | 11/1 | 6+1 | 3 | 5 (3) | 11 | 22/1 | 0 (0.0) | 1 | 0/0 |
| Fort Greymoor | small | 2 | 16/10 | 1 | 5 | 2029 | 15.7 | 13 | 12/0 | 13+1 | 0 | 3 (0) | 0 | 36/3 | 0 (0.0) | 4 | 0/0 |
| Embershard | small | 1 | 6/3 | 0 | 2 | 2157 | 18.0 | 8 | 8/3 | 10+1 | 2 | 2 (2) | 0 | 37/1 | 0 (0.0) | 1 | 0/0 |
| Volunruud | small | 2 | 32/23 | 1 | 1 | 2720 | 21.3 | 5 | 26/2 | 9+8 | 0 | 2 (0) | 1 | 21/1 | 4 (4.8) | 0 | 0/0 |
| Dead Men's Respite | small | 1 | 23/17 | 0 | 1 | 2928 | 34.9 | 6 | 43/1 | 45+7 | 7 | 16 (10) | 12 | 43/2 | 8 (14.0) | 0 | 0/1 |
| Folgunthur | medium | 2 | 23/16 | 2 | 1 | 3453 | 37.9 | 5 | 53/2 | 81+6 | 16 | 41 (33) | 28 | 26/1 | 3 (5.4) | 1 | 0/0 |
| Kagrumez | medium | 1 | 9/4 | 0 | 1 | 3511 | 9.3 | 6 | 22/0 | 6+0 | 2 | 0 (0) | 0 | 4/3 | 5 (8.9) | 0 | 0/0 |
| Shroud Hearth Barrow | medium | 2 | 28/19 | 2 | 1 | 4429 | 21.6 | 6 | 35/1 | 103+13 | 15 | 19 (13) | 21 | 29/2 | 16 (5.9) | 1 | 0/0 |
| Nightcaller Temple | medium | 1 | 42/37 | 0 | 1 | 4836 | 17.4 | 9 | 55/0 | 0+0 | 3 | 6 (1) | 0 | 68/1 | 1 (5.3) | 0 | 0/0 |
| Kagrenzel | medium | 1 | 13/9 | 0 | 2 | 4936 | 549.7 | 15 | 8/1 | 47+0 | 0 | 0 (0) | 0 | 4/2 | 0 (0.0) | 1 | 0/0 |
| Saarthal | medium | 2 | 37/37 | 2 | 1 | 5108 | 25.8 | 11 | 15/1 | 45+2 | 7 | 29 (26) | 21 | 49/1 | 3 (10.5) | 1 | 0/1 |
| Ansilvund | medium | 2 | 33/25 | 2 | 1 | 5688 | 25.4 | 11 | 64/2 | 127+18 | 3 | 5 (0) | 5 | 78/2 | 4 (4.4) | 1 | 0/0 |
| Angarvunde | medium | 3 | 62/40 | 4 | 1 | 5837 | 50.3 | 3 | 37/0 | 65+9 | 3 | 37 (37) | 0 | 66/1 | 0 (0.0) | 2 | 0/0 |
| Skuldafn | large | 4 | 30/32 | 1 | 8 | 6429 | 30.3 | 6 | 36/0 | 67+5 | 3 | 4 (4) | 16 | 49/0 | 0 (0.0) | 5 | 0/0 |
| Valthume | large | 3 | 40/30 | 3 | 1 | 6986 | 24.7 | 6 | 49/1 | 34+10 | 10 | 25 (21) | 2 | 127/1 | 0 (0.0) | 1 | 1/0 |
| Bloodskal Barrow | large | 3 | 64/51 | 2 | 2 | 7012 | 43.8 | 9 | 38/2 | 50+6 | 6 | 5 (5) | 1 | 80/3 | 7 (5.6) | 1 | 0/0 |
| Forelhost | large | 3 | 78/79 | 2 | 2 | 8111 | 30.7 | 7 | 77/2 | 97+27 | 2 | 27 (24) | 2 | 214/1 | 7 (5.4) | 1 | 1/0 |
| Vahlok's Tomb | large | 1 | 31/16 | 0 | 1 | 8292 | 33.4 | 4 | 38/1 | 42+0 | 11 | 29 (22) | 111 | 14/2 | 1 (3.7) | 0 | 3/0 |
| Nchardak | large | 4 | 23/18 | 3 | 1 | 8409 | 42.3 | 10 | 33/1 | 32+6 | 5 | 14 (2) | 77 | 19/1 | 39 (21.7) | 0 | 0/0 |
| Bleak Falls Barrow | largest | 2 | 44/27 | 1 | 2 | 10082 | 69.8 | 3 | 52/1 | 66+1 | 6 | 3 (3) | 9 | 48/1 | 1 (3.5) | 1 | 0/0 |
| Labyrinthian | largest | 3 | 34/28 | 0 | 4 | 10124 | 38.8 | 1 | 51/0 | 1+0 | 6 | 18 (12) | 9 | 44/0 | 0 (0.0) | 2 | 0/1 |
| Alftand | largest | 3 | 67/52 | 2 | 4 | 10750 | 118.8 | 11 | 61/0 | 147+10 | 7 | 18 (18) | 0 | 33/1 | 3 (10.1) | 3 | 0/0 |
| Ustengrav | largest | 2 | 44/20 | 2 | 1 | 10802 | 88.1 | 11 | 54/0 | 90+70 | 11 | 8 (5) | 10 | 55/1 | 0 (0.0) | 1 | 0/0 |
| Mzinchaleft | largest | 3 | 22/22 | 2 | 3 | 12474 | 30.6 | 4 | 54/1 | 2+2 | 9 | 58 (50) | 1 | 30/3 | 2 (6.2) | 2 | 0/0 |
| Nchuand-Zel | largest | 5 | 42/41 | 6 | 1 | 13621 | 31.4 | 12 | 69/1 | 31+5 | 2 | 0 (0) | 0 | 28/2 | 0 (0.0) | 2 | 0/0 |
| Dimhollow Crypt | largest | 2 | 12/9 | 1 | 2 | 15041 | 42.2 | 4 | 59/1 | 0+1 | 11 | 12 (10) | 12 | 32/2 | 10 (7.0) | 1 | 0/0 |
| Fahlbtharz | largest | 4 | 37/32 | 5 | 2 | 16344 | 62.9 | 19 | 51/2 | 39+5 | 16 | 13 (13) | 21 | 22/1 | 0 (0.0) | 3 | 0/0 |
| Bthardamz | largest | 6 | 49/31 | 8 | 2 | 19276 | 41.5 | 6 | 69/0 | 12+3 | 4 | 12 (12) | 0 | 24/1 | 0 (0.0) | 4 | 0/0 |

## Sample: what the trap, lever, barrier and puzzle columns hold, and where the outside doors lead

- **Halted Stream Camp** (cells: HaltedStreamCamp01). Traps: oil (pool/hanging lamp) 12, falling/rigged rock 9, pressure plate 2, bear trap 2, bone alarm 2, tripwire 1, spear/spike 1, ram/mace/swinging wall 1. Levers: -. Barriers: -. Puzzles: -. Outside doors: world:Tamriel 2. Boss cells: HaltedStreamCamp01; boss cell has its own outside door: True.
- **White River Watch** (cells: WhiteRiverWatch01). Traps: -. Levers: chain 1. Barriers: -. Puzzles: -. Outside doors: world:Tamriel 2. Boss cells: -; boss cell has its own outside door: None.
- **Geirmund's Hall** (cells: GeirmundsHall01). Traps: dart 6, pressure plate 5, spear/spike 5, swinging blade/thresher 4, hinge trigger 2, magic caster 1, flame/fire 1, ram/mace/swinging wall 1. Levers: lever 5, chain 1, button 1. Barriers: secret door 2, retractable/draw bridge 2, portcullis/gate 1. Puzzles: rotating pillar 12, puzzle lever 1. Outside doors: world:Tamriel 1. Boss cells: GeirmundsHall01; boss cell has its own outside door: True.
- **Yngol Barrow** (cells: YngolBarrow01). Traps: dart 5, pressure plate 1, ram/mace/swinging wall 1. Levers: lever 2, button 1. Barriers: portcullis/gate 3, cage bridge 2. Puzzles: rotating pillar 7, claw door 2, puzzle lever 1, dungeon-specific puzzle script 1. Outside doors: world:Tamriel 2. Boss cells: YngolBarrow01; boss cell has its own outside door: True.
- **Fort Greymoor** (cells: FortGreymoor01, FortGreymoor02). Traps: bear trap 5, oil (pool/hanging lamp) 5, bone alarm 2, tripwire 1, ram/mace/swinging wall 1. Levers: -. Barriers: trap door 2, portcullis/gate 1. Puzzles: -. Outside doors: world:Tamriel 5. Boss cells: FortGreymoor01; boss cell has its own outside door: True.
- **Embershard** (cells: EmbershardMine01). Traps: falling/rigged rock 8, bone alarm 2, tripwire 1. Levers: lever 2. Barriers: retractable/draw bridge 2. Puzzles: -. Outside doors: world:Tamriel 2. Boss cells: EmbershardMine01; boss cell has its own outside door: True.
- **Volunruud** (cells: Volunruud01, Volunruud02). Traps: pressure plate 8, spear/spike 7, ram/mace/swinging wall 1, bone alarm 1. Levers: -. Barriers: cage bridge 2. Puzzles: rotating pillar 1. Outside doors: world:Tamriel 1. Boss cells: Volunruud02; boss cell has its own outside door: False.
- **Dead Men's Respite** (cells: DeadMensRespite01). Traps: dart 20, swinging blade/thresher 12, spear/spike 10, pressure plate 5, hinge trigger 2, magic caster 1, ram/mace/swinging wall 1, flame/fire 1. Levers: chain 5, pull bar/handle 1, lever 1. Barriers: portcullis/gate 9, secret door 4, trap door 2, cage bridge 1. Puzzles: dungeon-specific puzzle script 10, claw door 2. Outside doors: world:Tamriel 1. Boss cells: DeadMensRespite01; boss cell has its own outside door: True.
- **Folgunthur** (cells: Folgunthur01, Folgunthur02). Traps: oil (pool/hanging lamp) 32, spear/spike 16, dart 13, falling/rigged rock 12, pressure plate 5, flame/fire 3, bone alarm 3, magic caster 1, collapsing/dropping platform 1, hinge trigger 1. Levers: lever 7, pull bar/handle 5, chain 4. Barriers: portcullis/gate 35, trap door 2, retractable/draw bridge 2, secret door 2. Puzzles: rotating pillar 11, claw door 8, other puzzle script 4, dungeon-specific puzzle script 4, puzzle lever 1. Outside doors: world:Tamriel 1. Boss cells: Folgunthur02; boss cell has its own outside door: False.
- **Kagrumez** (cells: DLC2Kagrumez01). Traps: flame/fire 6. Levers: lever 2. Barriers: -. Puzzles: -. Outside doors: world:DLC2SolstheimWorld 1. Boss cells: DLC2Kagrumez01; boss cell has its own outside door: True.
- **Shroud Hearth Barrow** (cells: ShroudHearthBarrow01, ShroudHearthBarrow02). Traps: dart 47, oil (pool/hanging lamp) 24, spear/spike 11, falling/rigged rock 11, pressure plate 8, ram/mace/swinging wall 4, hinge trigger 3, swinging blade/thresher 3, flame/fire 3, tripwire 2. Levers: chain 6, lever 5, pull bar/handle 4. Barriers: portcullis/gate 12, retractable/draw bridge 3, secret door 3, trap door 1. Puzzles: rotating pillar 12, dungeon-specific puzzle script 7, claw door 2. Outside doors: world:Tamriel 1. Boss cells: ShroudHearthBarrow02; boss cell has its own outside door: False.
- **Nightcaller Temple** (cells: NightcallerTemple01). Traps: -. Levers: chain 2, pull bar/handle 1. Barriers: magic barrier 4, secret door 1, portcullis/gate 1. Puzzles: -. Outside doors: world:Tamriel 1. Boss cells: NightcallerTemple01; boss cell has its own outside door: True.
- **Kagrenzel** (cells: Kagrenzel01). Traps: falling/rigged rock 46, collapsing/dropping platform 1. Levers: -. Barriers: -. Puzzles: -. Outside doors: StonyCreekCave01 1, world:Tamriel 1. Boss cells: Kagrenzel01; boss cell has its own outside door: True.
- **Saarthal** (cells: Saarthal01, Saarthal02). Traps: dart 45, pressure plate 2. Levers: lever 4, chain 2, pull bar/handle 1. Barriers: portcullis/gate 28, secret door 1. Puzzles: rotating pillar 19, puzzle lever 2. Outside doors: world:Tamriel 1. Boss cells: Saarthal02; boss cell has its own outside door: False.
- **Ansilvund** (cells: Ansilvund01, Ansilvund02). Traps: dart 56, oil (pool/hanging lamp) 33, pressure plate 16, falling/rigged rock 16, swinging blade/thresher 9, flame/fire 6, ram/mace/swinging wall 3, spear/spike 2, collapsing/dropping platform 2, tripwire 2. Levers: chain 2, lever 1. Barriers: cage bridge 4, portcullis/gate 1. Puzzles: rotating pillar 4, puzzle lever 1. Outside doors: world:Tamriel 1. Boss cells: Ansilvund02; boss cell has its own outside door: False.
- **Angarvunde** (cells: Angarvunde01, Angarvunde02, Angarvunde03). Traps: dart 56, pressure plate 8, swinging blade/thresher 3, spear/spike 3, collapsing/dropping platform 2, hinge trigger 1, ram/mace/swinging wall 1. Levers: lever 3. Barriers: portcullis/gate 37. Puzzles: -. Outside doors: world:Tamriel 1. Boss cells: Angarvunde01; boss cell has its own outside door: True.
- **Skuldafn** (cells: Skuldafn01, Skuldafn02, Skuldafn04, Skuldafn05). Traps: oil (pool/hanging lamp) 34, dart 33, pressure plate 5. Levers: lever 3. Barriers: portcullis/gate 3, retractable/draw bridge 1. Puzzles: rotating pillar 12, puzzle lever 2, claw door 2. Outside doors: world:SkuldafnWorld 8. Boss cells: -; boss cell has its own outside door: None.
- **Valthume** (cells: Valthume00, Valthume01, Valthume02). Traps: oil (pool/hanging lamp) 19, pressure plate 9, flame/fire 4, magic caster 3, swinging blade/thresher 3, dart 3, ram/mace/swinging wall 2, hinge trigger 1. Levers: chain 7, pull bar/handle 3. Barriers: portcullis/gate 19, secret door 3, trap door 3. Puzzles: claw door 2. Outside doors: world:Tamriel 1. Boss cells: Valthume01; boss cell has its own outside door: False.
- **Bloodskal Barrow** (cells: DLC2BloodskalBarrow01, DLC2BloodskalBarrow01a, DLC2BloodskalBarrow02). Traps: swinging blade/thresher 21, dart 16, pressure plate 6, gas 6, magic caster 3, falling/rigged rock 3, ram/mace/swinging wall 1. Levers: chain 3, lever 2, pull bar/handle 1. Barriers: portcullis/gate 3, secret door 2. Puzzles: dungeon-specific puzzle script 1. Outside doors: world:DLC2SolstheimWorld 2. Boss cells: DLC2BloodskalBarrow01, DLC2BloodskalBarrow02; boss cell has its own outside door: True.
- **Forelhost** (cells: Forelhost01, Forelhost02, Forelhost03). Traps: oil (pool/hanging lamp) 34, dart 33, pressure plate 25, spear/spike 16, swinging blade/thresher 5, flame/fire 3, ram/mace/swinging wall 3, magic caster 2, hinge trigger 2, collapsing/dropping platform 1. Levers: lever 2. Barriers: portcullis/gate 25, trap door 1, cage bridge 1. Puzzles: claw door 2. Outside doors: world:Tamriel 2. Boss cells: Forelhost03; boss cell has its own outside door: True.
- **Vahlok's Tomb** (cells: DLC2VahloksTomb01). Traps: flame/fire 42. Levers: chain 6, pull bar/handle 5. Barriers: portcullis/gate 24, cage bridge 2, secret door 2, trap door 1. Puzzles: rune/path plate puzzle 107, other puzzle script 2, claw door 1, rotating pillar 1. Outside doors: world:DLC2SolstheimWorld 1. Boss cells: DLC2VahloksTomb01; boss cell has its own outside door: True.
- **Nchardak** (cells: DLC2Nchardak00, DLC2Nchardak01, DLC2Nchardak02, DLC2Nchardak03). Traps: flame/fire 12, dart 8, pressure plate 6, piston 4, ballista/crossbow 4, swinging blade/thresher 2, ram/mace/swinging wall 2. Levers: lever 4, button 1. Barriers: water gate 8, retractable/draw bridge 6. Puzzles: water level/gate 49, cube/pedestal (Dwemer) 27, resonator 1. Outside doors: world:DLC2SolstheimWorld 1. Boss cells: DLC2Nchardak01; boss cell has its own outside door: False.
- **Bleak Falls Barrow** (cells: BleakFallsBarrow01, BleakFallsBarrow02). Traps: dart 34, oil (pool/hanging lamp) 25, swinging blade/thresher 6, pressure plate 1, ram/mace/swinging wall 1. Levers: chain 4, pull bar/handle 1, lever 1. Barriers: portcullis/gate 2, secret door 1. Puzzles: rotating pillar 6, claw door 2, puzzle lever 1. Outside doors: world:Tamriel 2. Boss cells: BleakFallsBarrow02; boss cell has its own outside door: True.
- **Labyrinthian** (cells: Labyrinthian01, Labyrinthian03, LabyrinthianMaze). Traps: collapsing/dropping platform 1. Levers: lever 4, button 2. Barriers: portcullis/gate 12, trap door 3, cage bridge 3. Puzzles: rotating pillar 4, labyrinth tablet 4, dungeon-specific puzzle script 1. Outside doors: world:LabyrinthianWorld03 2, world:LabyrinthianWorld04 1, world:Tamriel 1. Boss cells: -; boss cell has its own outside door: None.
- **Alftand** (cells: Alftand01, Alftand02, AlftandZCell). Traps: oil (pool/hanging lamp) 86, spear/spike 27, piston 11, gas 10, pressure plate 8, flame/fire 7, tripwire 2, ram/mace/swinging wall 2, bone alarm 2, swinging blade/thresher 1, ballista/crossbow 1. Levers: button 4, lever 3. Barriers: portcullis/gate 18. Puzzles: -. Outside doors: world:Tamriel 3, world:AlftandWorld 1. Boss cells: Alftand02; boss cell has its own outside door: True.
- **Ustengrav** (cells: Ustengrav01, Ustengrav02). Traps: flame/fire 80, pressure plate 70, oil (pool/hanging lamp) 8, magic caster 2. Levers: chain 7, lever 2, pull bar/handle 2. Barriers: portcullis/gate 6, secret door 2. Puzzles: other puzzle script 10. Outside doors: world:Tamriel 1. Boss cells: Ustengrav02; boss cell has its own outside door: False.
- **Mzinchaleft** (cells: Mzinchaleft01, Mzinchaleft02, Mzinchaleft03). Traps: tripwire 2, ram/mace/swinging wall 1, ballista/crossbow 1. Levers: lever 7, button 1, valve 1. Barriers: portcullis/gate 58. Puzzles: other puzzle script 1. Outside doors: world:Tamriel 2, world:Blackreach 1. Boss cells: Mzinchaleft03; boss cell has its own outside door: True.
- **Nchuand-Zel** (cells: NchuandZel01, NchuandZel02, NchuandZel03, NchuandZel05, NchuandZel06). Traps: spear/spike 20, dart 8, pressure plate 5, flame/fire 2, ram/mace/swinging wall 1. Levers: lever 2. Barriers: -. Puzzles: -. Outside doors: MarkarthUnderStoneKeep 1. Boss cells: NchuandZel06; boss cell has its own outside door: False.
- **Dimhollow Crypt** (cells: DLC1DimHollowCrypt01, DLC1DimHollowCrypt02). Traps: pressure plate 1. Levers: chain 6, lever 5. Barriers: portcullis/gate 12. Puzzles: brazier puzzle 5, rotating pillar 4, other puzzle script 3. Outside doors: world:Tamriel 2. Boss cells: DLC1DimHollowCrypt02; boss cell has its own outside door: True.
- **Fahlbtharz** (cells: DLC2Fahlbtharz01, DLC2Fahlbtharz02, DLC2Fahlbtharz03, DLC2Fahlbtharz04). Traps: oil (pool/hanging lamp) 27, swinging blade/thresher 5, pressure plate 5, piston 2, flame/fire 2, ram/mace/swinging wall 2, ballista/crossbow 1. Levers: button 11, lever 3, valve 2. Barriers: portcullis/gate 10, retractable/draw bridge 3. Puzzles: resonator 20, other puzzle script 1. Outside doors: world:DLC2SolstheimWorld 2. Boss cells: DLC2Fahlbtharz04; boss cell has its own outside door: True.
- **Bthardamz** (cells: Bthardamz01, Bthardamz01a, Bthardamz01b, Bthardamz02, Bthardamz02a, Bthardamz03). Traps: swinging blade/thresher 7, ballista/crossbow 3, pressure plate 3, collapsing/dropping platform 1, ram/mace/swinging wall 1. Levers: lever 4. Barriers: portcullis/gate 12. Puzzles: -. Outside doors: world:Tamriel 2. Boss cells: Bthardamz03; boss cell has its own outside door: True.

### Trap base records counted, over the sample

```
- pressure plate: TrapNorFirePlateSafe01 69, TrapStonePressurePlate02 63, TrapNorPressurePedestal01 30, TrapPressurePlateDwe01 26, TrapPressurePlateMetal01 15, TrapStoneButton 1
- dart: TrapDartPortSingle01Child 233, TrapDartPortSingle02Child 73, TrapDartPortSingle01 43, TrapDartPortSingle02 26, TrapDartPortSingleDwe01Child 7, TrapDartPortSingleDwe01 1
- oil (pool/hanging lamp): TrapOilPool01 281, TrapFallingOilLamp01 48, TrapFallingOilLampExtender 10
- swinging blade/thresher: TrapBladeSwinging01 66, TrapDweThresher 15
- ram/mace/swinging wall: TrapWallWood 11, TrapWallDwe 6, TrapBatteringRam01 5, TrapWallFalmer 3, TrapMace01 2, TrapSkullRam01 2, LeanToTrap01 1
- magic caster: TrapMagicCasterBase02 7, TrapMagicCasterBase01 6
- flame/fire: TrapNorFirePlate01 85, DLC2VahloksTombTrapPlate 33, TrapDweFlamethrower 24, TrapNorFlamethrower 19, DLC2ToldarsTombPuzzlePlate 9, TrapDweFlamePillar01 2
- collapsing/dropping platform: TrapNorPlatform01 5, DweShaftTrap01 2, TrapNorPlatformStairs01 1, TrapNorPlatformStairs 1
- bone alarm: TrapBoneAlarmVertical 12
- spear/spike: TrapSpear01 67, TrapSpearDwemer01 47, TrapWoodSpikeBed01 4
- falling/rigged rock: TrapFallingRockSm01 55, TrapFallingRockLg01_Rock 17, TrapFallingRockSm01_CaveGBoulder 15, TrapFallingRocksDust 9, TrapRiggedRockFall01 6, TrapFallingRockSm01_Rock 3
- hinge trigger: TrapTriggerHinge 12
- tripwire: TrapTripwire01 11
- ballista/crossbow: TrapDweBallista 10
- piston: TrapDwePipePiston01 17
- gas: TrapExplosiveGas 16
- bear trap: BearTrap01 7
```

## King of the Murkmire (its esp): xanmeers and other dungeons

| dungeon | class | cells | rooms/portals | inner load-door pairs | outside doors | walk m2 | tallest cell m | multi-level % | actors/boss | trap pieces+triggers | levers etc | barriers (activate-parented) | puzzle refs | containers/boss chests | drop links (max m) | door loops | barred/one-sided |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Ixtaxh-Thtithil-Meht (xanmeer) | large | 1 | 20/29 | 0 | 1 | 8777 | 29.8 | 3 | 26/0 | 168+1 | 6 | 10 (4) | 15 | 26/1 | 0 (0.0) | 0 | 0/0 |
| Teeth of Sithis (xanmeer) | largest | 3 | 46/53 | 2 | 4 | 14127 | 98.0 | 14 | 56/0 | 39+2 | 8 | 3 (2) | 6 | 60/2 | 0 (0.0) | 3 | 0/0 |
| Xocei-Tluthek (xanmeer) | small | 1 | 7/7 | 0 | 1 | 2179 | 17.4 | 0 | 32/0 | 10+0 | 0 | 1 (0) | 0 | 6/1 | 0 (0.0) | 0 | 0/0 |
| Vakka Bok (xanmeer) | small | 1 | 0/0 | 0 | 1 | 381 | 95.9 | 14 | 5/0 | 0+0 | 0 | 0 (0) | 0 | 4/0 | 0 (0.0) | 0 | 0/0 |
| Xul Thuxis (xanmeer) | small | 1 | 0/0 | 0 | 1 | 488 | 95.9 | 11 | 0/0 | 0+0 | 0 | 0 (0) | 0 | 7/0 | 0 (0.0) | 0 | 0/0 |
| Lilmoth Sewers (3) | medium | 2 | 16/19 | 1 | 7 | 5314 | 22.7 | 0 | 23/1 | 4+0 | 1 | 1 (0) | 0 | 1/0 | 0 (0.0) | 6 | 0/1 |
| Lilmoth Roots | large | 1 | 15/14 | 0 | 1 | 6373 | 148.9 | 2 | 21/0 | 1+0 | 0 | 1 (0) | 0 | 7/0 | 0 (0.0) | 0 | 0/0 |
| Huluxinoag Roots | small | 1 | 4/6 | 0 | 1 | 1458 | 36.7 | 0 | 27/0 | 12+0 | 0 | 0 (0) | 0 | 0/0 | 0 (0.0) | 0 | 0/0 |
| Coldroot Burrow | large | 1 | 9/9 | 0 | 2 | 9832 | 55.1 | 0 | 73/0 | 16+0 | 0 | 0 (0) | 0 | 8/0 | 0 (0.0) | 1 | 0/0 |
| Mugsump Roots | small | 1 | 4/3 | 0 | 2 | 2097 | 36.2 | 0 | 17/0 | 0+0 | 0 | 0 (0) | 0 | 2/1 | 0 (0.0) | 1 | 0/0 |
| Hajsetha-Tzel | small | 1 | 0/0 | 0 | 1 | 889 | 65.0 | 14 | 18/0 | 0+0 | 0 | 0 (0) | 0 | 3/0 | 0 (0.0) | 0 | 0/0 |
| Loreisian (Ayleid) | medium | 1 | 14/24 | 0 | 1 | 5258 | 118.7 | 4 | 33/0 | 0+0 | 8 | 13 (7) | 10 | 26/0 | 0 (0.0) | 0 | 0/0 |
| Feren Tarn (Ayleid) | medium | 1 | 11/17 | 0 | 2 | 5152 | 26.2 | 1 | 26/0 | 43+0 | 2 | 6 (3) | 0 | 18/0 | 0 (0.0) | 1 | 0/0 |
| Old Laboratory | small | 1 | 3/2 | 0 | 1 | 1575 | 12.8 | 1 | 21/0 | 12+0 | 0 | 1 (0) | 0 | 1/0 | 0 (0.0) | 0 | 1/0 |
| Tsofeer Cavern | small | 1 | 0/0 | 0 | 0 | 1579 | 22.3 | 2 | 0/0 | 0+0 | 0 | 0 (0) | 0 | 0/0 | 0 (0.0) | 0 | 0/0 |

- **Ixtaxh-Thtithil-Meht (xanmeer)**. Traps: spear/spike 63, flame/fire 54, poison gas/plant/vine 26, dart 21, hot floor (lava/mud) 3, pressure plate 1, collapsing/dropping platform 1. Levers: lever 6. Barriers: portcullis/gate 5, magic barrier 4, retractable/draw bridge 1. Puzzles: rotating pillar 12, puzzle lever 3.
- **Teeth of Sithis (xanmeer)**. Traps: swinging blade/thresher 18, flame/fire 8, spear/spike 7, poison gas/plant/vine 4, pressure plate 2, ram/mace/swinging wall 2. Levers: lever 7, chain 1. Barriers: portcullis/gate 2, magic barrier 1. Puzzles: rotating pillar 4, puzzle lever 2.
- **Xocei-Tluthek (xanmeer)**. Traps: gas 5, poison gas/plant/vine 5. Levers: -. Barriers: magic barrier 1. Puzzles: -.
- **Lilmoth Sewers (3)**. Traps: poison gas/plant/vine 4. Levers: lever 1. Barriers: portcullis/gate 1. Puzzles: -.
- **Lilmoth Roots**. Traps: poison gas/plant/vine 1. Levers: -. Barriers: magic barrier 1. Puzzles: -.
- **Huluxinoag Roots**. Traps: poison gas/plant/vine 12. Levers: -. Barriers: -. Puzzles: -.
- **Coldroot Burrow**. Traps: bone alarm 11, hot floor (lava/mud) 5. Levers: -. Barriers: -. Puzzles: -.
- **Loreisian (Ayleid)**. Traps: -. Levers: button 8. Barriers: portcullis/gate 13. Puzzles: labyrinth tablet 10.
- **Feren Tarn (Ayleid)**. Traps: poison gas/plant/vine 29, gas 14. Levers: button 2. Barriers: portcullis/gate 6. Puzzles: -.
- **Old Laboratory**. Traps: gas 6, poison gas/plant/vine 6. Levers: -. Barriers: trap door 1. Puzzles: -.

## Sirenroot (evgSIRENROOT.esm)

| dungeon | class | cells | rooms/portals | inner load-door pairs | outside doors | walk m2 | tallest cell m | multi-level % | actors/boss | trap pieces+triggers | levers etc | barriers (activate-parented) | puzzle refs | containers/boss chests | drop links (max m) | door loops | barred/one-sided |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EVGSiren10 | small | 1 | 0/0 | 0 | 2 | 1614 | 10.5 | 0 | 15/0 | 0+0 | 0 | 3 (0) | 2 | 0/0 | 0 (0.0) | 1 | 0/0 |
| EVGSiren07 | medium | 1 | 0/0 | 1 | 1 | 5758 | 34.9 | 2 | 53/0 | 0+0 | 3 | 13 (6) | 1 | 30/0 | 0 (0.0) | 1 | 0/0 |
| EVGSiren01 | small | 1 | 0/0 | 0 | 1 | 231 | 8.5 | 0 | 0/0 | 0+0 | 0 | 0 (0) | 0 | 0/0 | 0 (0.0) | 0 | 0/0 |
| EVGSiren06 | medium | 1 | 0/0 | 1 | 2 | 5158 | 24.9 | 2 | 18/0 | 42+0 | 7 | 16 (14) | 1 | 27/0 | 0 (0.0) | 2 | 0/0 |
| EVGSiren11 | small | 1 | 0/0 | 0 | 1 | 64 | 4.3 | 0 | 10/0 | 0+0 | 1 | 4 (0) | 0 | 1/0 | 0 (0.0) | 0 | 0/0 |
| EVGSiren08 | medium | 1 | 0/0 | 2 | 3 | 3753 | 36.8 | 3 | 10/0 | 0+0 | 6 | 7 (2) | 4 | 6/0 | 0 (0.0) | 4 | 0/0 |
| EVGSiren02 | small | 1 | 4/3 | 2 | 1 | 2719 | 18.5 | 1 | 23/0 | 0+0 | 8 | 25 (11) | 2 | 25/0 | 0 (0.0) | 2 | 0/0 |
| EVGSiren04 | medium | 1 | 7/7 | 1 | 1 | 3225 | 14.9 | 3 | 21/0 | 0+0 | 9 | 16 (10) | 4 | 34/0 | 0 (0.0) | 1 | 0/0 |
| EVGSiren05 | medium | 1 | 0/0 | 3 | 1 | 4021 | 45.0 | 4 | 12/0 | 0+4 | 19 | 37 (26) | 4 | 8/0 | 0 (0.0) | 3 | 0/0 |
| EVGSiren09 | large | 1 | 0/0 | 5 | 1 | 7527 | 38.4 | 16 | 22/0 | 0+0 | 15 | 27 (10) | 4 | 20/0 | 0 (0.0) | 5 | 0/0 |
| EVGSiren03 | small | 1 | 0/0 | 2 | 9 | 2919 | 36.5 | 11 | 10/0 | 17+0 | 5 | 8 (3) | 7 | 8/0 | 0 (0.0) | 10 | 0/0 |
| Sirenroot whole | largest | 11 | 11/10 | 27 | 3 | 36990 | 45.0 | 5 | 194/0 | 59+4 | 73 | 156 (82) | 29 | 159/0 | 0 (0.0) | 19 | 0/0 |

- **EVGSiren10**. Traps: -. Levers: -. Barriers: portcullis/gate 3. Puzzles: gem pedestal 2.
- **EVGSiren07**. Traps: -. Levers: button 2, lever 1. Barriers: portcullis/gate 11, trap door 2. Puzzles: gem pedestal 1.
- **EVGSiren06**. Traps: falling/rigged rock 42. Levers: button 7. Barriers: portcullis/gate 15, secret door 1. Puzzles: gem pedestal 1.
- **EVGSiren11**. Traps: -. Levers: button 1. Barriers: portcullis/gate 2, secret door 2. Puzzles: -.
- **EVGSiren08**. Traps: -. Levers: button 4, lever 2. Barriers: trap door 4, portcullis/gate 3. Puzzles: gem pedestal 2, water level (script) 2.
- **EVGSiren02**. Traps: -. Levers: button 8. Barriers: portcullis/gate 14, secret door 7, trap door 4. Puzzles: gem pedestal 1, water level (script) 1.
- **EVGSiren04**. Traps: -. Levers: button 9. Barriers: portcullis/gate 10, secret door 4, trap door 2. Puzzles: water level (script) 3, gem pedestal 1.
- **EVGSiren05**. Traps: pressure plate 4. Levers: button 18, lever 1. Barriers: portcullis/gate 25, secret door 6, trap door 6. Puzzles: other puzzle script 2, gem pedestal 1, water level (script) 1.
- **EVGSiren09**. Traps: -. Levers: button 15. Barriers: portcullis/gate 16, trap door 10, secret door 1. Puzzles: water level (script) 3, gem pedestal 1.
- **EVGSiren03**. Traps: falling/rigged rock 17. Levers: button 5. Barriers: trap door 4, portcullis/gate 3, secret door 1. Puzzles: gem pedestal 5, water level (script) 2.
- **Sirenroot whole**. Traps: falling/rigged rock 59, pressure plate 4. Levers: button 69, lever 4. Barriers: portcullis/gate 102, trap door 32, secret door 22. Puzzles: gem pedestal 15, water level (script) 12, other puzzle script 2.

## How far it is from the door

The shortest way on foot over the walking mesh, from the outside door that is furthest from the boss to the boss, and from that door to the furthest point that
the mesh reaches. Gates, levers and one-way doors are ignored, so the way a player goes is longer. The last column is that distance at a
person's run, 370 units a second (Skyrim.esm, `NPC_Default_MT`, forward run; 5.3 m a second), without a stop. Dungeons whose mesh is in
separate parts are read for the part that the door is on.

| class | dungeons with over 60% of the mesh joined | to the boss, m (n) | to the furthest point, m | running, minutes |
|---|---|---|---|---|
| small | 7 | 169 (5) | 211 | 0.7 |
| medium | 8 | 277 (5) | 383 | 1.2 |
| large | 5 | 286 (4) | 505 | 1.6 |
| largest | 9 | 874 (5) | 925 | 2.9 |

| dungeon | walk m2 | to the boss, m | to the furthest point, m | running, minutes |
|---|---|---|---|---|
| Halted Stream Camp | 587 | 96 | 108 | 0.3 |
| White River Watch | 592 | no boss ref reached | 190 | 0.6 |
| Geirmund's Hall | 1,749 | 115 | 159 | 0.5 |
| Yngol Barrow | 1,903 | 323 | 367 | 1.2 |
| Fort Greymoor | 2,029 | no boss ref reached | 189 | 0.6 |
| Embershard | 2,157 | 196 | 255 | 0.8 |
| Volunruud | 2,720 | 169 | 211 | 0.7 |
| Dead Men's Respite | 2,928 | 116 | 366 | 1.2 |
| Folgunthur | 3,453 | 277 | 362 | 1.1 |
| Kagrumez | 3,511 | no boss ref reached | 284 | 0.9 |
| Shroud Hearth Barrow | 4,429 | 252 | 365 | 1.1 |
| Nightcaller Temple | 4,836 | no boss ref reached | 289 | 0.9 |
| Kagrenzel | 4,936 | 83 | 401 | 1.3 |
| Saarthal | 5,108 | 613 | 716 | 2.3 |
| Ansilvund | 5,688 | 860 | 919 | 2.9 |
| Angarvunde | 5,837 | no boss ref reached | 574 | 1.8 |
| Skuldafn | 6,429 | no boss ref reached | 687 | 2.2 |
| Valthume | 6,986 | 82 | 505 | 1.6 |
| Bloodskal Barrow | 7,012 | 189 | 313 | 1.0 |
| Forelhost | 8,111 | 578 | 596 | 1.9 |
| Vahlok's Tomb | 8,292 | 406 | 421 | 1.3 |
| Nchardak | 8,409 | 165 | 384 | 1.2 |
| Bleak Falls Barrow | 10,082 | 1224 | 1320 | 4.2 |
| Labyrinthian | 10,124 | no boss ref reached | 459 | 1.4 |
| Alftand | 10,750 | no boss ref reached | 925 | 2.9 |
| Ustengrav | 10,802 | no boss ref reached | 721 | 2.3 |
| Mzinchaleft | 12,474 | 979 | 1014 | 3.2 |
| Nchuand-Zel | 13,621 | 874 | 938 | 3.0 |
| Dimhollow Crypt | 15,041 | 777 | 825 | 2.6 |
| Fahlbtharz | 16,344 | 674 | 720 | 2.3 |
| Bthardamz | 19,276 | no boss ref reached | 2001 | 6.3 |
