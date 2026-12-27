# Moving things in authored places (#131)

Research only, 2026-12-27. Nothing was tried in the game; every "trial" below is still to be run.

| # | Kind | How sure | What it rests on | Plain rule for an author today |
|---|---|---|---|---|
| 1 | Turning, bobbing for show (wheels, sails, cloth) | **Proven in the game's content** | looping held models | Write it. Place the held record. A new turning piece of ours is a kit job not yet done once. |
| 2 | Lever, plate or wheel moves a gate, bridge, block | **Proven in the game's content**; not yet built by us | hundreds of placed gates and bridges with vanilla scripts | Write it as one puzzle block, to be built and walked once. Use held gates, bridges, levers. |
| 3 | Platforms and lifts carrying the player | Lift as a load door: **proven in content**. Rising floor under the player: **documented only**. Platform that travels with the player: **not known to work** | Dwemer lift doors; trap platform; community reports | A lift is a door with a fade. Do not promise a ride until trial T3 passes. |
| 4 | Boats and houseboats | Bobbing in place: **proven in content**. Seated ride along a route: **proven by a mod we hold** (records only; never run by us). Standing on a drifting deck: **not known to work** | MSTT boat models with attached cargo; SSKMovingBoats | Houseboats may bob (T4 first). A journey is seated, or a fade. |
| 5 | Water rising and falling in a room; flow | Rise and drain: **proven in content**. A current that carries the player: **not known to work** | Nchardak, Hrothmund's Barrow, Irkngthand | Write rooms with 2 to 4 water levels, set by levers. One new block; walk once. No currents. |
| 6 | Hydraulic machines | Valves, pistons, gears, water stages: **proven in content**. Floats, counterweights as one machine: **documented only** (composed) | same scripts; TranslateTo | The machine is cause and show: lever, sound, water or gate moves. No physical balance or weight puzzle. |
| 7 | Hung on chains; floating loose | Hung and swinging: **proven in content** (ours built, never seen recorded). Loose floating: **not known** | hinge and chain-constraint models; tools/newart/still.py | Hang signs, chimes, lamps as show. No puzzle depends on where a physics piece comes to rest. |
| 8 | One-time events | Collapse of a built thing: **proven in content**. A falling tree: **documented only** | collapsing bridge, hall, wall models | Write a held collapse. A tree fall is our own animated model (T8). |
| 9 | Rotating rooms or bridges | Turning pillars, doors, bridge-and-tower pieces: **proven in content**. Turning a room with the player inside: **not known to work** | puzzle pillars, rotating door, Fahlbtharz | The player stands still on firm floor while the thing turns. |

Verdict on "can we make things that move": yes for 1, 2, the water in 5, collapses in 8 and turning pieces in 9. Riding
on a moving thing (3, 4) is the weak part, and no design should rest on it before its trial.

## The standing rule against moving things

- `docs/design/places-of-wonder.md:191-192`: "Nothing of a place moves: no raft drifts, no water rises or drains, no bell
  swings and no bridge turns. A waterfall, fire, smoke, cloth and a waterwheel move, because the game has them."
- `docs/design/province-silhouettes.md:109`: "The sea is at one height always, no water rises or drains, and no raft, bell,
  winch or bridge moves."
- `docs/research/skyrim/minor-place-promises.md:93`: "bridges, winches, bells, lifts, gates, rising water and any new
  animated piece of ours are not held looping pieces (new block or kit animation owed)." Line 50: "Sluices that raise or
  drain water | NO (new block owed)".
- Behind it: **no owner words found** (searched docs/owner-rulings.md, docs/rulings-index.jsonl, newworld/places/rulings.jsonl,
  the research page). The lines came in agents' design commits 32e5f68c97 (2026-12-23) and 3bb6923876 (2026-12-24).
  Related owner rulings that still bind: no boat the player sails (`docs/rulings-for-current-work.md:986`, 2026-11-29); "no
  moving parts" (`docs/owner-rulings.md:396`) is about generated-art reference pictures, not places.
- Claim "these move because the game has them, the rest do not": **FALSE** as a statement about the game (it has moving
  gates, bridges, water, rotating architecture, collapses; below). **VERIFIED** as a statement about our blocks today.
- The owner allowed authored moving things on 2026-12-27 (#131, ruling `P-moving-things-allowed-sparingly`); the three lines now say so.

## How the game does it (measured on this machine)

Method: every ACTI, MSTT, DOOR, FURN record of Skyrim.esm, the DLCs, KotM and the boat mods read with its NIF (controller
blocks, behaviour graph, constraints, collision layer); vanilla Papyrus sources in `~/.argonia/ref/vanilla-scripts`.
[n] = placed refs in that plugin.

Three mechanisms:
1. **The model animates itself** (NiControllerManager/NiControllerSequence in the NIF), with or without a behaviour graph.
   Collision on layer 2 (animated static) sits inside the model.
2. **A script moves the reference** (`TranslateTo`, `SplineTranslateTo`; ObjectReference.psc).
3. **Physics**: rigid bodies with hinge or chain constraints.

### 1. Show
- Water wheel MSTT `0F3E42` [7], `0F3E43` [3] (sequence `Idle`); KotM `010694` [5], `010695` [3]. Windmill ACTI `10B161`
  (`AmLooping`), fan MSTT `0FC611` [8], KotM `0E80D7` [1]. Saw mill FURN `071C47` [10] (animated, scripted).
- Lit, swinging or falling FX, cloth: minor-place-promises section 6.
- Ours: none of our tools writes an animation controller (grep of tools/: only reads, `signhang.py:798-843`,
  `joined.py:43`). The nifly we compile carries the classes (`~/.argonia/src/nifly/include/Animation.hpp`), so a kit piece
  with its own loop is writable. Unwritten, unproven.
- Cost: an animated piece is excluded from our street joining (`joined.py:43-44`), so it draws by itself each time.

### 2. Lever, plate, wheel: gates, bridges, blocks
- Portcullis: PortGatePole01 `0587CA` [488], 02-06, Imperial small gate `06D024` [10] (`default2StateActivator`);
  Nordic `05EBE5` (Nordic: barred for what we add, decision 0006).
- Retractable bridges: Nordic NorRetractableBridge01 [18] and its NONAVCUT form `1051E4` [8], Dwemer `09314D`, Sky Haven `0DAE04`, KotM
  Xanmeer `62B2EE` (the one that fits our people). Drawbridge WRDrawBridge01 `06A166` (`PlayGamebryoAnimation
  Forward/Backward`, `WRDrawBridge01SCRIPT` also enables/disables a linked collision box).
- Rising/retracting stairs: DweRetractableStairs (Dawnguard 1, Dragonborn 2 refs).
- Levers, chains, bars, valves, plates: NorPullChain01 [98], NorPullBar01 [40], DweLever01 [37], DwePipeValve01 [8],
  pressure plates `069E4B`, `06D2F2-06D358`; puzzle plates DLC2RunePlatform01 [64 in Vahlok's Tomb].
- Rising blocks: none found by name apart from the above; a block that slides is mechanism 2 (`dunPinewatch2stateMover.psc`:
  `TranslateToRef` between two markers, reversible).
- Walking mesh: the mesh does not move. Vanilla's gate and bridge bases carry record flag 0x02000000 (PortGatePole01/06,
  ImpSmallPortGate, WRDrawBridge01, NorRetractableBridge01); the `NONAVCUT` sisters lack it and are linked to
  `CollisionMarker` boxes (links measured: 4 from the 8 Nordic NONAVCUT refs, 2 from the 2 Dwemer). `default2StateActivator.psc` enables or disables
  linked collision by `TwoStateCollisionKeyword`. Trial T2 settles what a person pathing through does.
- Ours: **no lever-to-gate block**. `use` + `switch_on/off`/`unlock_door` exist, but switching in the same cell as the thing
  used is refused (`tools/questform/rules.py:1108-1117`). Our place layer reads activate parents
  (`tools/ArgoniaPlaces/Build/Common.cs:166`) and writes links for people (`People.cs:202, 448`); it writes no activate
  parents (grep). Cheapest step: write activate parents and links for placed things, then vanilla's own scripts do the whole
  job with no Papyrus of ours. `sequence` (blocks.md:298) is built and unproven.
- Limits: restore on load is the script's job (`default2StateActivator` `OnLoad`, `OnReset`). FreeClimb refuses animated
  things (minor-place-promises:71).

### 3. Platforms and lifts
- Dwemer lifts are **load doors**: DOOR `0CD6BF` [10], `0D3972` [2], DLC2 `020753/020754` (sequences Open/Close).
- TrapNorPlatform01 `07325C` [10 + 1 Dragonborn]: behaviour-animated keyframed floor, events `128Up` to `768Up`
  (`TrapNorPlatform.psc`), layer 1/2/14, with a spike bed `073265` [21]. It is built to raise whoever stands on it; how
  cleanly the player rides it is trial T3a.
- DLC2 translating platform `028DDB` / `03D1CC` (TransPlatform01.nif: no geometry, 4 sequences): other refs are fixed to it
  with the REFR `XATR` subrecord (18 attachments to the 2-state one, 1 bridge to the Fahlbtharz one). Carries things;
  whether it carries a person: trial T3b.
- Community reports (web search, not measured by us): a keyframed elevator's collision did not take the player with it,
  riders slid or skipped; `SetVehicle` with a seated actor was the suggested way
  ([Nexus forum](https://forums.nexusmods.com/topic/2444184-animated-elevator/),
  [gamesas](http://www.gamesas.com/elevator-slide-possible-t292265.html),
  [gamesas, collision](http://www.gamesas.com/translateto-collision-issues-with-moving-statics-t292127.html)). The CK wiki
  pages answered 403; a search summary of [TranslateTo](https://ck.uesp.net/wiki/TranslateTo_-_ObjectReference) and its
  talk page says static collision can be left behind unless the body is layer ANIMSTATIC/keyframed.
- Our SKSE: eight plugins of ours build (skse/); none touches the character controller. Carrying the player by plugin is
  an untried route.
- Followers: places promise none (places-of-wonder.md:189); summons and fighting people would still be on a static
  walking mesh. NPCs are never required to ride.

### 4. Boats, rafts, houseboats
- Bobbing: ShipRowBoatAnim01 `089D2B`, ShipLongBoatAnim01 `089D29`, ShipLarge01Anim01 `089D2A` (MSTT, own sequence
  `SpecialIdle`, collision layer 2). Skyrim.esm places none; Dawnguard 5, Dragonborn 2 outdoors, with cargo **attached by
  XATR** (sacks, chests, lanterns, a strongbox), so what is on the deck rides the bob. Trial T4: stand on it, sleep on it,
  save and load on it.
- Drifting, seated: `SSKMovingBoats.esp` (held in the game's Data; not in our load order): ACTI boat carriers
  (`clutter\vicn\BoatCar\*.nif`), scripts `sskBoatMovingScript*` with properties `sskBoatSeat`, `sskBoat_Follower`,
  `IdleCartPrisoner*Sway`, `fBaseSpeed`: the rider sits and is moved. Its compiled scripts were not found on this machine;
  we have not run it. Vanilla's seated moving ride is the opening cart (`SetVehicle`, CartRiderScript family).
- Player-steered: Sailable Ship moves a placed ship, "no vehicle physics" (`docs/research/skyrim/native-map.md:243`,
  `skyrim-combat-traversal.md:70`: deck walking at speed unstable). The owner dropped sailed boats.
- Ships and boats of Tamriel (in our profile) is asset-only.
- Houseboat: hull and decks bob; its inside is a load-door cell that stands still. The door on the hull is a separate ref;
  the door ruling keeps a door in its sitting on its building, so a bobbing house needs its door attached by XATR or
  modelled into the moving piece: trial T4b.
- Walking mesh: a deck that moves gets none that moves; residents live on the fixed landing.

### 5. Water
- Nchardak: ACTI water `019A1A` (dragonborn, 3 refs, `Water1024.nif`) with `DLC2dunNchardakWaterPlane.psc`: stages in
  `WaterStages[]`, `TranslateTo` at a set speed, rise and drain sounds, waterfalls follow, registered objects are told the
  height (`...WaterRegisteredScript`, `...Submersible`). It stops the translation on cell detach ("don't move the water, or
  it asserts") and snaps on attach, which is the save/reload and leaving recipe.
- Hrothmund's Barrow: `DLC2HrothmundsBarrowWaterSCRIPT.psc`. Irkngthand flood: `TG08RisingWaterScript.psc`,
  `TG08BFloodPipeController.psc` (water plane, pipes switched on, a balcony that breaks).
- Forum report (web, unmeasured by us): swim volume is a phantom box in the water model, and moved water has been reported
  to disagree with the swimming state ([search: Nexus forums](https://forums.nexusmods.com/topic/13466024-is-it-possible-to-lower-water-with-papyrus)).
  Trial T5.
- Enable/disable swap of two planes is the simpler fall-back (a sudden change behind a fade or out of sight); enable parents
  are what our place layer already writes (`Write.cs:744`).
- Limits: an interior cell only (the sea and land water are one height, province-silhouettes.md:109 as planned); walking
  mesh on the flooded floor is the dry one, so no walker is promised in the flood. Our own water sheets (square, round,
  shaped: `still.py`, `water_sheets.json`) are still pieces, not yet moved.
- Flow: nothing found that pushes the player. Trial T5b only if wanted.

### 6. Hydraulics
- Held: DwePipeValve01, TrapDwePipePiston01 `09557E` [25], DLC2 piston `026C36` [25] (`DLC2DwePistonScript`), gears
  DwePipeGearAniCW01 [33], DwePlatformGear01 [17]; Dwemer in look, so for a dwarven delve. The marsh's own are kit work.
- A sluice is a gate (kind 2) plus a water level (kind 5); a float is a model translated in step with the water; a
  counterweight is a second translate the other way. All composed from mechanism 2; none seen as one machine in vanilla.

### 7. Physics
- Hinged: the shop-sign MSTTs (`bhkLimitedHingeConstraint`), spit pots, hand-cart wheels. Chains: TrapMace01 [20], skull
  ram, bone alarms [144], trip wires [69].
- Ours: `tools/newart/still.py:173-262` hangs a held model on a hinge the way SignWRAlchemyShop01 is hung; one base
  `ArgoniaOwn.esp:00D214` (in Jal-Veesa and Tsonac ids), built for the owner's comparison (owner-rulings.md:1716). No
  record of a walk seeing it move. Trial T7.
- A moving body that nothing holds falls or pushes off at load (still.py header). FreeClimb refuses these.

### 8. One-time events
- CG01DestroyedBridge `0C895F` (generic `IdleTransIdleBack` graph, collision), ImpFortHallCollapseFX01, SldJailWallCollapse01,
  tower-wall collapse `06CF46`, Snow Elf column and roof breaks (`StagesNoLoops`), falling rocks `074C8B`, `0F39BF`
  (`PhysicsTrap`), falling oil lamp `090EFC` [130].
- **The useful find:** vanilla ships generic behaviour graphs (`meshes/genericbehaviors/`: IdlePlayIdle, IdleTransIdleBack,
  StagesNoLoops, Autoplay and more) that drive a NIF's own sequences by name. A new two-state or staged piece of ours (a
  tree that falls, a floor that breaks, a stone that slides) needs keyframes in the NIF and no Havok behaviour of its own.
  Unbuilt by us: trial T8.
- No tree-fall model found by name in the records read.
- Persist: the script replays the end state on load (as `default2StateActivator` does). Walking mesh: a collapse that
  closes or opens a way needs the collision box of kind 2.

### 9. Rotating
- Puzzle pillars `01717B`, `0AA8CE`, `06D38A`, KotM XanmeerPuzzlePillar01 `056D5D` [20]; NorRotatingDoor `023912`
  [20 + 8] (Nordic).
- Fahlbtharz: rotate helpers `01DD18`, `03CF84`, `03CF85` with **54+ pieces of architecture attached by XATR** (facade
  bridges, walls, halls, towers): a whole bridge or tower turns as one. This is the strongest tool for flexible kits: any
  static pieces, hung on a turning or sliding helper. Trial T9: its collision where it stops, and standing on it in motion.

## A kit of parts that combine (proposal)

Trigger (lever, chain, plate, valve, bar) -> activate parent or link -> mover (gate, bridge, helper with attached pieces,
water level, collapse). Every mover has two or more states, stores its state, snaps to it on load, and has its walking-mesh
box. That is one place-layer addition (activate parents, links, XATR, collision boxes) plus vanilla scripts, and one or two
generic scripts of ours for water levels and translate-between-markers. Proof is one walk per new block (CLAUDE.md, "Prove
each kind of change once").

## Trials (hand-driven, in a walk session the owner asks for)

| Id | Settles | The trial |
|---|---|---|
| T1 | our own looping piece | one nifly-written turning wheel placed; seen turning after load |
| T2 | gate and bridge block, walking mesh | one lever, one Imperial gate, one Xanmeer bridge; open, close, save, load; a person sent through shut and open |
| T3a | rising floor | stand on TrapNorPlatform01 (spikes left off) up 256 and back; save mid-rise |
| T3b | travelling platform | translating platform with an attached floor slab; stand still, walk, jump; then the same with SetVehicle seated |
| T4 / T4b | boat bob; door on a bobbing hull | stand, walk, sleep, loot on ShipRowBoatAnim01; attach a door and use it |
| T5 / T5b | moving water | one room, three levels: swim as it rises and falls, save mid-way, leave and return; (b) any push |
| T7 | hinge sway | the Jal-Veesa / Tsonac swaying sign: still in calm, on being struck, after load |
| T8 | generic-behaviour piece | one falling piece of ours on IdleTransIdleBack; collision before and after |
| T9 | rotating bridge | rotate helper with an attached bridge piece; walk it after each turn; stand on it while it turns |

## Where the repo already covers this

Live: minor-place-promises.md (section 4 blocks, section 6 what moves), places-of-wonder.md rule 10, province-silhouettes.md
section 4, blocks.md (switch, unlock, sequence), underground.md:94 (delves move only what minor-place-promises allows).
Confirmed: the looping list and our block gaps. Contradicted: the engine reading of "nothing moves". Added: XATR attached
movers, generic behaviour graphs, the water scripts, the obstacle flag. 

## Recommendations

- Build the trigger-to-mover block first (kind 2): most content in vanilla, no script of ours (evidence: section 2).
- Then water levels (kind 5): vanilla script to copy, strong for drowned delves.
- Then attached-piece movers (kind 9/2), which make one helper serve any kit (evidence: Fahlbtharz attachments).
- Keep every moving thing inside delve interiors at first: one cell, no far-model copy, no outdoor water.
- No design should need riding (3, 4) until T3 and T4 pass.

Covered: Skyrim.esm, Update, Dawnguard, Dragonborn, HearthFires, KotM, BM, Ferries, SSKMovingBoats, Sailable Ship,
Scriptfree sailing, Sailboats, Ayleid CC, Depths, Cipactli, EVGAT records (name/model search of ACTI, MSTT, DOOR, FURN);
vanilla Papyrus sources (grep); docs/design, docs/research, tools/ (NIF writers), papyrus/.
Skipped: STAT models were not opened; mod NIFs outside the plugins above; mod compiled scripts (not found for the boat
mods); Nexus and CK wiki pages (403); houseCARL; the far-model side; xEdit's flag names; no in-game check.
