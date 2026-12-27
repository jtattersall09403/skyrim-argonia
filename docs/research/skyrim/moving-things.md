# Moving things in authored places (#131)

Research only, 2026-12-27. Nothing was tried in the game; every "trial" below is still to be run.

| # | Kind | How sure | What it rests on | Plain rule for an author today |
|---|---|---|---|---|
| 1 | Turning, bobbing for show (wheels, sails, cloth) | **Proven in the game's content** | looping held models | Write it. Place the held record. A new turning piece of ours is a kit job not yet done once. |
| 2 | Lever, plate or wheel moves a gate, bridge, block | **Proven in the game's content**; not yet built by us | hundreds of placed gates and bridges with vanilla scripts | Write it as one puzzle block, to be built and walked once. Use held gates, bridges, levers. |
| 3 | Platforms and lifts carrying the player | Rising floor and unfolding stairs: **in the game's content**, ride not yet run by us. Platform that travels with the player: **done by mods with their own SKSE plugin**; for us it needs our plugin | TrapNorPlatform01; RowRim source | Write rising floors (trial T3a first). Write travelling platforms only with "needs our plugin" beside them. |
| 4 | Boats, rafts, houseboats | Bobbing: **in the game's content**. Seated route: **mod we hold**. Walking a moving deck: **done by SKSE boat mods**; for us it needs our plugin. People walking about a moving deck: **not found anywhere** | RowRim source; Seafarer and Nightrunner pages | A route boat the player walks is possible once our plugin is built. No boat the player sails (ruling no-sailed-boats). Residents do not walk a moving deck. |
| 5 | Water rising and falling in a room; flow | Rise and drain: **proven in content**. A current that carries the player: **not known to work** | Nchardak, Hrothmund's Barrow, Irkngthand | Write rooms with 2 to 4 water levels, set by levers. One new block; walk once. No currents. |
| 6 | Hydraulic machines | Valves, pistons, gears, water stages: **proven in content**. Floats, counterweights as one machine: **documented only** (composed) | same scripts; TranslateTo | The machine is cause and show: lever, sound, water or gate moves. No physical balance or weight puzzle. |
| 7 | Hung on chains; floating loose | Hung and swinging: **proven in content** (ours built, never seen recorded). Loose floating: **not known** | hinge and chain-constraint models; tools/newart/still.py | Hang signs, chimes, lamps as show. No puzzle depends on where a physics piece comes to rest. |
| 8 | One-time events | Collapse of a built thing: **proven in content**. A falling tree: **documented only** | collapsing bridge, hall, wall models | Write a held collapse. A tree fall is our own animated model (T8). |
| 9 | Rotating rooms or bridges | Turning pieces: **in the game's content**. Standing on one while it turns: needs our plugin | Fahlbtharz; RowRim moves and turns the floor under you | Turn things while the player is on firm floor, unless the plugin is built. |

Verdict: yes. 1, 2, the water in 5, collapses in 8 and turning pieces in 9 are in the game. A floor that carries the player (3, 4, 9) is done
by the sailing mods with a plugin of their own, and needs ours. A record that writes one says so.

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

**The base game and DLCs** (NIFs read from the two mesh BSAs; layer / motion / quality are the values in the file):

| Thing | How it moves | Collision in the NIF |
|---|---|---|
| TrapNorPlatform01 (Ansilvund01/02, Angarvunde01, ForsakenCave02, Folgunthur01, Forelhost02, ShriekwindBastion01, two WarehouseTraps refs, DLC2RRBulwarkCave) | Havok behaviour graph; events 128Up..768Up, StartingHeight (TrapNorPlatform.psc) | floor ANIMSTATIC, box-inertia, quality fixed; skirt STATIC; spikes TRAP |
| TrapNorPlatformStairs (Angarvunde, Ruunvald, Kolbjorn, TempleofMiraak) | graph | ANIMSTATIC |
| DweRetractableStairs01 (Bthalft, Fahlbtharz04, Nchardak02) | graph | 8 steps, each ANIMSTATIC |
| ApoBendingBridge01, ApoBendingHallway01, ApoExtendingHallway01, ApoPlatBStairAnim01 (Apocrypha) | graph; bent and extended by trigger scripts (DLC2dunBook3HallMove*.psc, DLC2ApoExtendingHallScript.psc) | jointed ANIMSTATIC helpers |
| WRDrawBridge01 | NIF sequences Forward/Backward | bridge ANIMSTATIC |
| TransPlatform01 / DLC2TranslatingPlatform01 | sequences; other refs hung on it by XATR (Apocrypha DLC2Book02, one bridge in Fahlbtharz) | the helper has no floor of its own |
| Fahlbtharz rotate helpers | graph; 54 pieces hung by XATR | the pieces' own |
| ShipRowBoatAnim01 | sequence SpecialIdle, cargo hung by XATR | ANIMSTATIC |
| Dwemer "lifts", Blackreach lifts | load doors (blackreachExitElevatorScript.psc activates a door) | no ride |
| Tel Mithryn lift | furniture markers (DLC2TelvanniTowerFloatUp/Down) | no floor |

Bethesda also moves the player himself by script: DA09Script.psc:124-127 (`PlayerRef.TranslateToRef`), and seats him
on a moving cart with `SetVehicle` (CarriageSystemScript.psc:301). UESP names a "ceiling spike trap" in Ansilvund, where a
TrapNorPlatform01 stands. I found no moving floor under the Soul Cairn, Forgotten Vale or Kagrumez names (name-filtered
NIF scan). Our own trial T3a is what shows how cleanly the player rides the rising floor.

**Mods.** "Held" means read on this machine; the rest is the mod's page or search summaries of it (Nexus answers 403).

| Mod | How it does it | Carries a walking player? |
|---|---|---|
| Oars and Sails / RowRim (Miguel32, GPL-3.0, github.com/miguelspence97-gif/OarsAndSails, v1.8.90; code read) | SKSE: hidden collision-only hull switched to keyframed, given a velocity every frame | yes, by its code and author's log (section 3a) |
| Seafarer - Sea Warfare (Nexus 204186) | SKSE, built on the code above | page: walk the deck under way; followers placed on deck |
| The Nightrunner (Nexus 204206) | SKSE moves the ship | page: walk the deck while she coasts; followers stand on deck while you steer |
| Boats and Floes (github.com/evodube/Boatsandfloes, GPL-3.0; code read) | SKSE moves existing boat and floe collision with `SetPositionAndRotation` under the player (dip and tilt, no travel) | stands on it; actors too |
| Sailable Ship (held: esm only, no scripts) | placed ship moved by script | page: deck walking under way unstable, can fly off |
| Sailboats / Scriptfree sailing (held: records) | the boat is a mounted creature (boat races with movement types) | player is mounted; its page warns of sliding off the deck |
| SSKMovingBoats (held: records) | ACTI carrier, scripts sskBoatMovingScript*, sskBoatSeat | seated only |
| Project AHO (held: scripts) | flying sphere: disable, MoveTo, camera shake (dimonoid25dwasp01ext.pex); lifts are load doors (DwaSpChFacadeLiftLeverLoad*); dimonoidertransporter TranslateToRefs itself, and no activator or placed ref carrying it was found | no |
| King of the Murkmire (held) | sail system is fade and MoveTo (kotmsailsystemscript.pex) | no |
| Wyrmstooth (held) | cart with SetVehicle/TetherToHorse; rising water by TranslateToRef | seated |
| Sirenroot (held) | stone blocks, cubes and water moved by TranslateToRef | moves stones; no ride found |
| Moonpath (held) | no script of it calls a translate or vehicle function | no |
| The Wheels of Lull (author's source repo, themayor897/wheels-of-lull) | minecart and tram TranslateToRef themselves; boarding the tram is `PlayerRef.MoveTo` onto a platform or into a cart | not settled by the scripts |

Vigilant, Glenmoril, Clockwork, Beyond Skyrim: Bruma and The Forgotten City are not on this machine, and the searches
returned nothing about riding a moving platform in them.

#### 3a. The engine

- The player's controller (bhkCharacterController) holds `supportBody` (CommonLibSSE-NG
  include/RE/B/bhkCharacterController.h:181) and `surfaceInfo` (:146), whose `surfaceVelocity` is the speed of the
  ground underfoot (include/RE/H/hkpCharacterControl.h:20). The player's kind is bhkCharProxyController.
- So the floor has to have a velocity. RowRim switches the body to keyframed
  (`SetMotionType(kKeyframed)`, Plugin.cpp:5701) and each frame sets the linear and angular velocity that carries it to
  its target; its header contrasts this with teleporting the body with no velocity (Plugin.cpp:22-24). Layer stays STATIC
  unless changed. It gives the target's own speed plus a gentle correction (12 per second), because closing the whole gap
  in one frame overshot Havok's fixed step and buzzed.
- What the engine then does, by the author's own log (not run by us): "Walking and running are the engine's alone"
  (Plugin.cpp:7048), and "the engine does not carry a player standing still on the keyframed hull reliably"
  (Plugin.cpp:7162). Standing still, the plugin sets the controller's velocity to the deck's plus a pull back to the
  spot. In the air it adds the deck's velocity.
- The engine can put a moved body back to another motion type after a reload; the plugin checks and re-keys it
  (Plugin.cpp:5315-5321).
- Sliding: the reports (Nexus and gamesas forums, user reports alone) are of models moved by TranslateTo or an animation
  with the rider left behind. The reading that a script-teleported body hands the controller no velocity rests on the
  structures above and RowRim's two modes, not on a test of ours. Which layer or motion type rides without any plugin is
  settled by trials T3a and T3c; no source settles it.

### 4. Boats, rafts, houseboats

- Bobbing: as before (ShipRowBoatAnim01, ShipLongBoatAnim01, ShipLarge01Anim01; cargo hung by XATR). Trial T4.
- Seated route: SSKMovingBoats (held); the vanilla cart (SetVehicle). Parts proven.
- Walking a moving deck: done by the mods in section 3. RowRim's recipe: a collision-only model (floor slabs, walls,
  mast as convex shapes, cut from the boat's mesh: scripts/sailboat/hull_collision.py), a separately drawn visual,
  keyframed velocity drive, standing-still hold, jump momentum, "aboard" read from `supportBody`, foot IK off aboard,
  re-home when the hull's cell detaches (exterior only in its code).
- People: RowRim does not let followers walk the deck. They are seated, collision off, `SetDontMove`, and put back
  every frame (Crew.inl:3-15). No mod or game case of people walking about a moving floor was found. The walking mesh is
  a static record of the cell.
- Houseboat: the hull may bob (vanilla). A drifting one with the player on board needs our plugin; its people are posed
  and carried, not walking. Its inside stays a load-door cell that stands still. The door rides the hull (T4b).
- The owner's ruling stands: no boat the player sails. A boat that runs a route on its own is not one.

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

- As before: puzzle pillars, rotating doors, Fahlbtharz helpers with 54+ pieces attached; the Apocrypha bending halls
  and bridges add jointed, behaviour-driven walkable architecture.
- Standing on a turning floor: RowRim moves and turns the floor under a walking player (yaw, pitch and roll on the
  body; the standing-still hold follows the turn). It does not turn a walking player's facing; a turntable that should
  carry the facing adds the floor's yaw step to the player's angle. Verdict: needs our plugin. Trial T9.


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

## What our own plugin would have to do

| Part | How | Source | Do we have it |
|---|---|---|---|
| Per-frame hook | wrap `PlayerCharacter::Update` (vtable 0xAD) | RowRim Plugin.cpp:9716-9750 | No. Our plugins use SKSE main-thread tasks, a few vfunc wraps and one call hook (ArgoniaDodgeBuffer) |
| Floor | find the placed mover's `bhkRigidBody`, set keyframed, set linear and angular velocity toward the next pose | RowRim drive mode | No |
| Path | platform: two or more markers, speed, wait; boat: a list of points | ours, data | marker reading only |
| Standing still | velocity = floor's velocity at the spot + pull to the spot; keep z from the engine | RowRim TendCarry | No plugin of ours touches the controller |
| Jump on and off | add floor velocity while airborne, remove on landing; drop the hold when `supportBody` changes | RowRim TendCarry | No |
| Turning | angular velocity on the body; velocity at the spot covers the circle; add yaw step to facing | RowRim (first two) | No |
| Rising | engine lifts by collision; snap if left behind | vanilla trap platform; RowRim leaves z to the engine | trial |
| People and followers | posed ones: `SetDontMove`, collision off, placed every frame. Walking or fighting on the deck: no method found | Crew.inl | No |
| Save and load | store mover pose and state; re-set the body after every 3D reload; release held actors after load | RowRim co-save, Plugin.cpp:5315 | No plugin of ours uses SKSE serialization |
| Third person camera | RowRim's camera work is for its seated states; walking aboard is checked by trial | Plugin.cpp hooks 9477-9575 | No |
| Combat on board | no source found; trial | | |
| Framerate | feed-forward speed plus soft correction, dt capped; trial at 30 and 60 | RowRim drive comments | |

How sure: the floor drive and walking on it are seen working in another author's plugin (his code and log; we have run
none of it). Player only, outdoors, flat or gently rocking deck is the proven ground. An interior pit platform is
simpler (one cell, no re-homing) and has not been built by anyone I found. GPL-3.0: the method is free to use; copied
code would make our plugin GPL.

## What an author gets

| Case | Verdict | How to build | Limits | Trial that settles it |
|---|---|---|---|---|
| Slow horizontal platform over a pit | **needs our plugin** | one keyframed floor, two markers, lever | player only; no walking enemies aboard; a plain TranslateTo version is what the forums report failing | T10: interior platform driven by the plugin; stand, walk, jump, save mid-way |
| Rising and falling platform | **parts proven, one trial of ours** | place TrapNorPlatform01 without its spikes; lever; TrapNorPlatform.psc events | 128-unit steps to 768; Nordic in look (decision 0006: our own model, same graph, or a delve where it is allowed) | T3a: ride 256 up and down, standing and walking, save mid-rise |
| Turning platform or bridge | **needs our plugin** (turn-while-you-wait is in the game) | keyframed floor with angular velocity, facing step | as above | T9 |
| Raft across an underground lake | **needs our plugin** (deck walking seen in mods) | T10's plugin plus a path and a held water-level | player walks; companions posed | T11: raft across a test room, board and leave at each end |
| Boat sailing a route, player walking the deck | **seen working in mods** (RowRim by code and log; Seafarer, Nightrunner by page); for us **needs our plugin** | RowRim's recipe on a fixed route | outdoors adds cell crossing and re-homing; no boat the player steers | T12: one route across several cells, walk the deck all the way, save and load under way |
| Houseboat drifting with people on board | **needs our plugin** for the player and posed people; **no** for people walking about on it | the boat recipe, slow loop; people seated or standing fixed | no walking residents; door rides the hull | T12 with two posed people; T4b for the door |

No-plugin fall-back for a ride (parts proven, one trial): take the controls away, `TranslateTo` the player and the floor
together at one speed, as DA09 moves the player, or seat him with SetVehicle. The player stands or sits still.

## Trials to add

T3c: a platform of ours whose NIF animates its own ANIMSTATIC floor sideways (no plugin): does walking and standing
ride it. A pass would turn the horizontal platform into a kit job. T10 to T12 as in the table.

## Recommendations

- Run T3a and T3c before building any plugin: both are placed records or one model, and either could narrow the plugin
  to the cases they fail (vanilla floors: section 3 table).
- Build the plugin as ArgoniaMover with the pit platform first (one cell), then the raft, then a route boat
  (evidence: RowRim's cell code is the large part and exterior only).
- Check the three boat mods' permissions before any dependency; a dependency on Seafarer would bring its sea combat too.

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
- A design may have a ride; no main quest and no way out rests on one.

Covered: Skyrim.esm, Update, Dawnguard, Dragonborn, HearthFires, KotM, BM, Ferries, SSKMovingBoats, Sailable Ship,
Scriptfree sailing, Sailboats, Ayleid CC, Depths, Cipactli, EVGAT records (name/model search of ACTI, MSTT, DOOR, FURN);
vanilla Papyrus sources (grep); docs/design, docs/research, tools/ (NIF writers), papyrus/.
Skipped: STAT models were not opened; mod NIFs outside the plugins above; mod compiled scripts (not found for the boat
mods); Nexus and CK wiki pages (403); houseCARL; the far-model side; xEdit's flag names; no in-game check.
