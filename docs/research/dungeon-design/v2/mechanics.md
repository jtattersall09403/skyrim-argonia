# Dungeon mechanics, pairings, found things and communion powers

> The guide decides what a puzzle may use ([dungeon-design](../../../design/dungeon-design.md), section 9, "Enemies in a puzzle dungeon", and section 1, "Only what our game can do"): every living thing comes from Skyrim or a mod, and no puzzle depends on anything that lives or walks. Enemies are placed to make a puzzle or a trap harder. Anything below that has a creature work, answer or give away a puzzle is only what other games do, or an idea for a fight.

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

Written on 2026-12-30 for the new dungeon guide, on the second and fourth bullets of [the owner's brief](owner-brief.md): puzzle-box dungeons and major dungeons. It is a store of ideas to design from. Nothing here is a promise about a particular place, and where a place is named it is as an example of where the idea would fit.

**The short version**

- Part 1 has 53 mechanics. Agents can deliver 52 of them without new engine work: 19 from records and scripts that already exist, and 33 with a small script of ours. The last, a current that carries a swimmer, may need a plugin.
- Part 2 has 28 pairings with a run of rooms for each, and nine pairings to avoid.
- Part 3 has 28 things a player finds inside a dungeon that open the rest of it.
- Part 4 recommends four communion powers for puzzles, three new and one changed, used in a minority of dungeons. Shed Skin should be tried first. If it fails its trial, the found things of Part 3 do the job without any powers.

**Rules that apply to everything below**

- A puzzle is the only way on. Nothing here has a way round it.
- A trap or an ambush may kill without warning. It is then in the same place, doing the same thing, the next time.
- The only state never allowed is one the player can neither finish nor leave. Every carried thing that a puzzle needs comes back to its stand if it's lost, and every water level, gate and lift can be worked from both sides or from the way out.
- Nothing scales with the player. Skyrim's own trap damage is reported to rise with level, so ours has to be set by us ([puzzle mechanics](../puzzle-mechanics.md), section 3).

**How each mechanic is marked**

| Mark | What it means |
|---|---|
| **Ready** | Placed pieces, records and scripts that Skyrim or a mod we hold already has. No new engine work. It still has to be built once and walked once. |
| **Small script** | A short Papyrus script of ours on top of existing pieces. No new engine work. |
| **Plugin or mod** | Waits for our own SKSE plugin, or for a mod we don't hold. No dungeon should depend on it until it has been seen working. |

"Seen by us" means that we have seen it work in our own game. Very little here has been: unlocking a door from a used thing, switching a thing on or off, taking a thing, reading a note, and arriving at a spot ([blocks](../../../design/blocks.md), [minor place promises](../../skyrim/minor-place-promises.md)). "In Skyrim" or "in a held mod" means that somebody read the file, and the file is named. "Reported" means a wiki or a mod page says so and we have not checked. "To be tried" means exactly that.

One job comes before nearly all of it. Our place builder doesn't yet write the link that says "this lever works that gate" ([moving things](../../skyrim/moving-things.md), section 2). Once it does, Skyrim's own scripts do the rest for every lever, plate and gate below. That is a tool change, not an engine change. Counts of placed pieces and most piece names come from [Skyrim and mod dungeons measured](../skyrim-dungeons-measured.md).

# Part 1. The mechanics

## Water

### 1. Raising and lowering the water in a hall (Ready)

- **What the player does.** They open a sluice or turn a wheel, and the whole hall fills or drains to one of two to four fixed heights. Floors become pools, pools become floors, and a ledge out of reach becomes a place to swim to.
- **Uses.** Simple: drain a pool to uncover a door. Harder: swim up to a gallery at high water, then drain the hall behind you to open the floor below. Hardest: three doors at three heights, where the only wheel that sets the middle height can be reached only at the lowest.
- **Who made it.** The old Argonians. Water gates in carved tunnels belong to the Stone-Nest of Solstice, so using them on the mainland is our extrapolation (`story/lore/topics/moving-things.md`). Barsaebic Ayleid baths, Imperial cisterns and Breton-built drains suit it too.
- **In the game.** In Skyrim: Nchardak's `DLC2dunNchardakWaterPlane.psc` moves a water surface between set stages. Sirenroot, which we hold, does it with `evgsr02waterrisescript`. Interiors only. Swimming while it moves, and saving halfway, are to be tried.
- **If made badly.** The player can't tell what height the water is at in the next room, and swims back and forth to find out. A mark on every wall and one tall central hall cure that.

### 2. A fixed amount of water shared between rooms (Small script)

- **What the player does.** They let water out of one room, and it goes into another. There is only so much of it, so filling one place empties another.
- **Uses.** Simple: empty the upper cistern into the lower one and walk across the upper floor. Harder: four rooms and water for two of them. Hardest: the water must end where it began, because the way out lies under it, but a door elsewhere has to be opened while it's away.
- **Who made it.** The clay peoples with clay dams, Ayleid bath-houses, and Imperial fort drains. Clay-Face Mere and Vanua Nen already have water works in the proposal.
- **In the game.** Several of the water surfaces of mechanic 1, with a script of ours that counts the water and keeps the total right. To be tried.
- **If made badly.** It turns into arithmetic. Keep it to four rooms at most, and let the player see or hear where the water went.

### 3. Running water that drives something (Ready)

- **What the player does.** They send a stream down one channel or another. Whatever stands in the stream turns, and what it's joined to moves.
- **Uses.** Simple: send water to the wheel that lifts a gate. Harder: one stream, two wheels, and a gate that drops when its wheel stops. Hardest: the stream has to be cut off after the player has gone under the gate, by something they set going beforehand.
- **Who made it.** No text shows a water wheel or sluice in Black Marsh, so each one is ours and its record has to say so. Imperials, Bretons and the old Argonians are the likely builders. Living Argonians have a small water-wheel minnow trap, on Solstice.
- **In the game.** Turning wheels and falling water are in Skyrim (`FarmLumbermill01WaterWheel01`, `FXWaterfallThin2048x512`). Switching a stream is one set of pieces turned off and another turned on. The channel, the wheel and the gate are linked, not physically driven.
- **If made badly.** The wheel turns but nothing the player can see changes. Join the wheel to its gate with a shaft or chain that can be followed by eye.

### 4. A current that carries a swimmer (Plugin or mod)

- **What the player does.** They choose where a current runs by opening gates, then let it take them where they couldn't swim.
- **Uses.** Simple: ride it past a dead end. Harder: grab the right pillar on the way through. Hardest: set three gates first so that one ride passes a key, a hatch and safety, in that order.
- **Who made it.** Imperial drains and drowned xanmeer tunnels.
- **In the game.** No current that pushes the player was found in the files read. The mod po3's Papyrus Extender, which we hold, has a call that sets a body's speed. Whether that pushes the player smoothly is to be tried ([engine extensions](../engine-extensions.md)). A plugin is the fallback.
- **If made badly.** Juddering movement, or a player pinned against a grille until they drown.

### 5. Things that rise with the water (Ready)

- **What the player does.** They free a pontoon, raft or hollow idol, then change the water so that it rises to where it's needed.
- **Uses.** Simple: a pontoon becomes a bridge at high water. Harder: a float under a stone bar lifts the bar, but only if the player has cut its mooring first. Hardest: floats in two halls joined by a chain, so that one goes up as the other goes down.
- **Who made it.** Raft and dock peoples, the Three Waters Tribe, shipwrights, and the old Argonians.
- **In the game.** The float is moved in step with the water by the same script. Nchardak registers objects that are told the water's height. No loose floating is used, because how loose things float isn't known. Riding on it while it moves is to be tried, so the player waits until it stops.
- **If made badly.** A raft that looks loose but can't be pushed. Show its chains and its guide posts.

### 6. Trapped air and the order of hatches (Ready)

- **What the player does.** They swim from one pocket of air to the next. Opening a hatch below a pocket floods it, and opening one above lets its air go.
- **Uses.** Simple: find the next pocket within a short breath. Harder: open the hatch that floods the first pocket only after reaching the second. Hardest: sacrifice pockets in an order that leaves one beside the thing being fetched.
- **Who made it.** Nobody. Wrecks and sunken forts have it by nature. Argonians don't need it, so it hurts foreigners and helps an Argonian player, which is fair.
- **In the game.** The measured base for holding breath is 10 seconds, and the rule is no more than 10 metres between air. Pockets are separate water surfaces, turned on when a hatch opens. To be tried once.
- **If made badly.** An Argonian swims straight through and has no puzzle. The hatches, not the breath, have to be what blocks the way.

### 7. Walking on the bottom (Small script)

- **What the player does.** They make themselves heavy enough to walk along the bed, or light enough to rise again.
- **Uses.** Simple: walk under a grille that a swimmer can't get below. Harder: work a lever on the bed that a floating body can't pull. Hardest: go in heavy, shed the weight at the right moment and rise up the only open shaft.
- **Who made it.** Divers, pearl fishers and wreck salvagers.
- **In the game.** Our held Sink Or Swim lets a person in a full set of heavy armour walk the bottom. A belt or a power that does the same by itself is to be tried, and may need a small change to that mod.
- **If made badly.** The player has to open the inventory every minute. Zelda's makers apologised for exactly this with the iron boots. It should be one button or one worn thing.

## Fire and burning

### 8. Burning a way through (Ready)

- **What the player does.** They burn webs, dry reed screens, vines or a rope, and what it held or hid is gone.
- **Uses.** Simple: burn a web across a door. Harder: burn the rope that holds up a load, while standing somewhere other than under it. Hardest: leave one hanging thing unburnt because it's the way back up, in a room where fire travels.
- **Who made it.** Anybody can use it. Velothi households hang things on thread and chain. Nests make their own.
- **In the game.** Skyrim's webs break, they don't burn: a web across a way has 10 health and any blow or spell takes it down (skyrim-measured.md). One that only fire takes is ours to make and try. A breakable vine or screen of ours is a destructible record, to be tried once.
- **If made badly.** Some vines burn and others that look the same don't. One look has to mean one behaviour everywhere in the province.

### 9. Carrying a flame (Small script)

- **What the player does.** They light a torch at one fire and carry it to another. Water, wind and a dropped torch lose it.
- **Uses.** Simple: carry fire past a drip. Harder: the short way is wet, so lamps have to be lit along the long way as places to start again. Hardest: the flame must cross a pool, which means the water has to be dealt with first and the torch hand is not free for a shield.
- **Who made it.** Temple keepers. The Mine-Burners of Jarecai treat fire as a rite.
- **In the game.** Torches and braziers are in Skyrim. A brazier that lights only from a named flame, and a torch that goes out in water, are small scripts to be tried.
- **If made badly.** The player casts Flames and skips the walk. Either any flame counts and the challenge is reaching the brazier, or the flame is a coloured one that only its own source gives.

### 10. Oil that runs and is lit (Ready)

- **What the player does.** They open a shutter so that oil runs down a channel or across a floor, then set fire to it from the end they choose.
- **Uses.** Simple: burn what stands in the oil. Harder: fill the right channel, because the fire has to reach a lamp on a far wall. Hardest: the lit oil gives the only light and also bars the way, so it has to be lit from the far side.
- **Who made it.** Lamp-houses such as Crocodile Light, xanmeers and forts.
- **In the game.** In Skyrim: `TrapOilPool01` and `TrapFallingOilLamp01`. They are the most used trap pieces measured. Fire spells are reported to miss the pool sometimes, so a placed flame should also be there to use. The spread is a row of pools.
- **If made badly.** It becomes the same burning corridor in every dungeon. Use it for reach and light at least as often as for killing.

### 11. A fuse (Small script)

- **What the player does.** They light one end of a burning cord and have until it reaches the other.
- **Uses.** Simple: get clear of what falls. Harder: be on the far side of the gate when the counterweight drops. Hardest: light two fuses of different lengths so that both loads fall together, then be standing where they meet.
- **Who made it.** Flint vine is the lore's own cord, strong enough to haul loads (`story/lore/topics/material-culture.md`). That it catches fire at a spark is our extrapolation, already in Flintvine Halls.
- **In the game.** A chain of small fires switched on one after another by a timer. To be tried.
- **If made badly.** The player waits for it with nothing to do. Something has to happen during the burn.

### 12. Fire that follows the air (Small script)

- **What the player does.** They open and shut air doors. The fire burns where the draught feeds it and dies where it doesn't.
- **Uses.** Simple: shut a door and starve the gallery ahead. Harder: starving one gallery feeds another, so the order counts. Hardest: draw the fire through the gallery with the timber plug in it, and be out of that gallery first.
- **Who made it.** The Empire's mines round Soulrest and the peat fires of the Great Burn, both in the lore. The air doors are ours.
- **In the game.** Sets of flames and heat that hurts, turned on and off by levers. Every part is in Skyrim. The rule that decides which gallery burns is a small script.
- **If made badly.** The doors look like any other doors. They should be hinged flaps in a frame, always the same, with smoke leaning towards the draught.

## Hydraulics and pressure

### 13. Weights made of water (Ready)

- **What the player does.** They fill or empty a stone bowl hung on a chain. The heavier side goes down and the other comes up.
- **Uses.** Simple: fill a bowl and a door rises. Harder: a leaking bowl gives a time limit. Hardest: three bowls and one stream, where the water in each must stand at the height shown on the wall and tipping one fills the next.
- **Who made it.** The old Argonians. Weights on pulleys set level against symbols are in the lore as the tutan-wei. Water as the weight is ours, and The Open Hands already has it.
- **In the game.** Each bowl has fixed heights and is moved between them. In Skyrim: `dunPinewatch2stateMover.psc` moves a piece between two markers. There is no real balance.
- **If made badly.** It looks like physics, so the player piles rocks in the bowl and nothing happens. Give the bowls lids or spouts so that only water goes in.

### 14. One pressure and many pipes (Small script)

- **What the player does.** They open and shut valves. There is enough pressure to push out two pistons and there are five.
- **Uses.** Simple: turn a valve and a stone piston pushes out to stand on. Harder: closing one behind you is what drives the one ahead. Hardest: pistons that hold up the ceiling share the pipe with those that make the stair.
- **Who made it.** The old Argonians, whose works have "different types of mechanisms" in the lore, some still working. Pipes and pistons are our reading of that. The kit for them has to look Argonian and never Dwemer.
- **In the game.** In Skyrim: `DwePipeValve01`, `TrapDwePipePiston01` and the Dragonborn piston script `DLC2DwePistonScript`. We need our own models and a script that counts the pressure.
- **If made badly.** Nobody can tell which valve feeds which piston. Follow Sen's Fortress and make each pipe a thing that can be walked along.

### 15. Vents that blow in turn (Ready)

- **What the player does.** They cross ground where steam, hot mud or gas bursts up on a steady beat, and later choose which vents are blocked.
- **Uses.** Simple: cross between bursts. Harder: a blocked vent makes its neighbours blow higher and faster. Hardest: block two so that the third throws up a slab with a chest on it, while something chases you.
- **Who made it.** Nobody. Steam vents under Rockgrove's temple and bursting marsh gas are both in the lore.
- **In the game.** In Skyrim: fire-jet and gas traps on timers. King of the Murkmire has `HotMudDamageTrigger`. A vent that throws the player is to be tried with po3's speed call, so no puzzle should need it.
- **If made badly.** The beat changes with the frame rate or can't be learnt. It must be the same after every reload.

## Growing and dying

### 16. Growing a way (Small script)

- **What the player does.** They give a root or vine what it lacks, which is water, sap or light, and it grows into a bridge, a ladder or a plug.
- **Uses.** Simple: water a bed and climb what comes up. Harder: the growth that bridges one gap closes another. Hardest: grow it at low water so that it lifts something as it comes up, then flood the hall.
- **Who made it.** The interior peoples train living root into houses. The Bright-Throats grow dolls from a seed. Both are in `material-culture.md`.
- **In the game.** A model of ours that plays its own growing animation. The files show how Skyrim's generic behaviour graphs drive such a model, and we have never built one (trial T8 in moving things). Until then the grown plant is switched on out of sight. A grown wall can be climbed only if it's a fixed piece afterwards.
- **If made badly.** Every plant puzzle is "pour water on it". The question should be when and in what order it grows.

### 17. Making a plant die (Small script)

- **What the player does.** They cut off what feeds a plant, or use rot, and it withers and lets go of what it held.
- **Uses.** Simple: drain the trough and the thorn door shrivels. Harder: the same trough feeds the vine bridge the player is using. Hardest: let the root that holds up the ceiling die last, from the doorway.
- **Who made it.** It fits any place that the marsh has grown into since it was left. Raj-Sithis, god of change, makes a rite of it.
- **In the game.** The same model in reverse, or a switch to a dead one. Rot spells exist in our stack (Apocalypse's Wither), and whether a plant can be told it was hit by one is to be tried.
- **If made badly.** The dead plant looks like the live one. Colour, droop and leaves on the floor all have to change.

### 18. Plants that strike (Ready)

- **What the player does.** They pass, tire out, feed or block vines and pitchers that lash at whatever comes close.
- **Uses.** Simple: learn the reach by being hit. Harder: throw or lead something into reach, and go by while the vine is busy. Hardest: two plants whose reaches overlap, with the lever between them.
- **Who made it.** Grown in by themselves, or planted as sentries. Vine-tongues that stand guard and static pitchers are in the lore.
- **In the game.** In a held mod: `ArgoniaVineTrap01` and `HistRootTrap01` in King of the Murkmire, which run `DLC2TrapApoTentacle` and strike when their space is entered.
- **If made badly.** They are only damage. Each one ought to guard something or be of use against an enemy.

## Sap and the Hist

### 19. Sap that sets hard and melts (Small script)

- **What the player does.** They warm set sap until it runs, and let it cool where they want it hard.
- **Uses.** Simple: light a brazier and the sap across a door runs away. Harder: let it run into a mould and set, because the shape it makes is the missing piece. Hardest: the molten sap must go down one of three channels, and what it seals can't be opened again until it is melted from the far side.
- **Who made it.** Root-Folk use sap as glue and sealant (`material-culture.md`). Drowned Tree already has its inner rooms sealed with it. Sap is an Argonian's soul in the lore, so wasting it is a wrong the place should notice.
- **In the game.** Sap pieces switched between a hard and a running state, with a brazier as the cause. To be tried.
- **If made badly.** It behaves like a locked door with a brazier for a key. The running and the setting have to be used too.

### 20. Feeding the root (Small script)

- **What the player does.** They lead running sap along grooves to a root, which wakes, bends and opens or lifts.
- **Uses.** Simple: clear a groove and a root door uncurls. Harder: enough sap for one root of three. Hardest: roots move whoever stands on them, so the order in which they are fed is also the route.
- **Who made it.** The Hist and its minders. Each xanmeer had a chamber for its tribe's Hist. The rule that a cutting doesn't speak still holds, so an old root moves but gives no words and no power.
- **In the game.** As mechanic 14, with roots in place of pistons. The player stands clear while a root moves until riding on one has been tried.
- **If made badly.** The Hist becomes plumbing. Keep it to root caverns and old chambers, and have it matter to the people above.

### 21. Roots that let go when struck (Ready)

- **What the player does.** They hit the right root with any weapon or arrow, and a tangle opens.
- **Uses.** Simple: find the one root with a scar. Harder: hit it from across a gap. Hardest: hitting it opens the door ahead and lets go of a net of rocks behind, so where to stand is the question.
- **Who made it.** Hist roots, wherever they have grown through old work.
- **In the game.** In a held mod: `HistRootBlocker` with `histrootblockerscript.psc` in King of the Murkmire, placed 12 times there.
- **If made badly.** Players swing at every root in the place. The live ones need one mark that is used everywhere.

## Blocks and weight

### 22. Plates, pans and pedestals (Ready)

- **What the player does.** They put weight on something or take it off, with their own body, a carried idol, a summoned creature or a corpse.
- **Uses.** Simple: stand on it and see what opens. Harder: something else has to stand there while the player goes through. Hardest: a pan that must be neither too light nor too heavy, with one weight that is needed in two places.
- **Who made it.** The old Argonians, whose floor plates and darts are in the lore.
- **In the game.** In Skyrim: `PressurePlate`. In King of the Murkmire: `XanmeerTrapPressurePlate` and `XanmeerTrapPedestal01`, which acts when the thing on it is taken off. Plates that weigh exactly need a small plugin, so use named idols on named stands. The Light Foot perk is reported to pass plates.
- **If made badly.** A bucket rolls off the plate. Use a stand that holds the idol.

### 23. Stones that slide on tracks (Small script)

- **What the player does.** They push or winch a big stone along a groove. It fills a gap, blocks a jet, becomes a step or stops a gate.
- **Uses.** Simple: slide it under a ledge. Harder: one stone is wanted as a step, then as a plug. Hardest: three stones on one crossing track, each in the way of the others, in a hall where darts fly along the grooves.
- **Who made it.** The Xit-Xaht and Stone-Sleepers with stone magic, the old Argonians, and Imperial quarrymen.
- **In the game.** A stone moved between markers by a script. Sirenroot, which we hold, moves cubes this way (`evgsr08cubeleverss`). Walking mesh doesn't move with it, so enemies are kept off its track.
- **If made badly.** It's a sliding-tile puzzle, which nobody has ever liked. Three stones at most, and each has to do two jobs.

### 24. Letting something heavy go (Ready)

- **What the player does.** They knock out a wedge, and a statue, a log or a round stone rolls down and breaks, bridges or crushes.
- **Uses.** Simple: knock it down and cross on it. Harder: turn a ramp first so that it rolls the other way. Hardest: the stone comes round again and again, and the player has to ride out its timing to change where it goes, as in Sen's Fortress.
- **Who made it.** Quarries, leaning towers and xanmeers.
- **In the game.** In Skyrim: `TrapRiggedRockFall01` and falling rocks. A fall that must land in one place should be an animation. No puzzle should rest on where a loose stone happens to stop.
- **If made badly.** It lands wrong and the way is blocked for good. The result must be fixed and must stay after a reload.

### 25. Props and falling roofs (Ready)

- **What the player does.** They knock out a pit prop, and the roof comes down where it stood.
- **Uses.** Simple: bring it down on a guard. Harder: the fall opens the gallery above and shuts the one below. Hardest: a hall with six props, where three have to go and the player must leave by the side that still stands.
- **Who made it.** Miners and armies. Tarak Shan has the mines of two of them.
- **In the game.** In Skyrim: collapse models such as `SldJailWallCollapse01`, and rock falls. Closing a way needs a collision box that a script turns on.
- **If made badly.** The one fall the player needed happens while they're out of sight. Nothing should fall that they can't later work out.

## Light and dark

### 26. Lamps that hold something off, or bring it (Small script)

- **What the player does.** They choose which lamps burn. Some things won't enter the light. Others come to it.
- **Uses.** Simple: move from lamp to lamp. Harder: put one out to draw the things away from a door. Hardest: one flask of oil for four lamps, and the enemies stand where the light isn't.
- **Who made it.** The Ghost People live "entirely in the dark" in the lore. Thtithil-Gah has them come to any lamp that is lit.
- **In the game.** Read whether each lamp is lit, not how bright the spot is, because Skyrim's light reading is reported to be unreliable. Enemies are given places to go by the lamps' states. To be tried once.
- **If made badly.** The game is too dark to see and the player turns up the brightness. Darkness has to change what enemies do, not only what can be seen.

### 27. Turning a beam of light (Small script)

- **What the player does.** They turn silver mirrors or open shutters so that a beam lands where it's wanted.
- **Uses.** Simple: turn one mirror. Harder: the beam also burns, so turning it means crossing its path. Hardest: one beam, two mirrors and four targets, where lighting the third puts out the first.
- **Who made it.** The Kothringi, with polished silver and coloured glass. Leafstone Shrine has it. Vakka-Bok was built to gather sunlight, in the lore.
- **In the game.** No mod with real beams was found. Skyrim's Kilkreath has a beam and pedestals (reported). Ours would be beam pieces switched on for each position of each mirror, so the number of positions is small and fixed.
- **If made badly.** It asks for fine aiming. Every mirror should click between three positions.

### 28. The hour outside (Small script)

- **What the player does.** They come back, or wait, when the sun or a moon stands over an opening.
- **Uses.** Simple: a door lit at noon. Harder: shutters let in either the morning or the evening, and each lights a different stair. Hardest: a hall that is safe by day and full by night, where the thing that's needed shows only in the dark.
- **Who made it.** The Xinchei-Konu, a stone calendar, is in the lore. So are Vakka-Bok and Argonian alchemists who go by the moons.
- **In the game.** The game's hour can be read, and our quest form already waits for hours to pass. A shaft of light switched on by the hour is to be tried.
- **If made badly.** The player opens the wait menu and nothing has been solved. The hour should only choose which of two dungeons this is.

### 29. What shows only in one kind of light (Small script)

- **What the player does.** They put out a torch to see glowing mould, or carry fire to make glass beads shine.
- **Uses.** Simple: follow the glow. Harder: the glow marks the thin floor, not the thick. Hardest: two kinds of mark, one for each light, and the way is where they agree, with something in the dark while the torch is out.
- **Who made it.** The Lilmothiit hid things and left no machines, so this suits their burrows. Kothringi beads line cairn walls.
- **In the game.** Glowing pieces are ordinary. Beads that show only near a carried torch are switched by whether a torch is in the hand, which is to be tried.
- **If made badly.** Night-Eye or a bright screen shows everything. Test it with both.

## Sound and bells

### 30. Playing a tune to a door (Small script)

- **What the player does.** They strike chimes, drums or stones in the right order.
- **Uses.** Simple: the order is cut in the beam. Harder: one chime is missing and has to be found, and known by its sound. Hardest: the tune is given in pieces by the wind on three floors, and a wrong note calls the guards.
- **Who made it.** The Kothringi, for whom music was the centre of life. Doors that open to a tune are our extrapolation.
- **In the game.** In Skyrim: the resonators of Arkngthamz (`DLC01dunDBChimeMasterSCRIPT`, `DLC01dunDBChime`). Our own block for things struck in order is built but not yet proven.
- **If made badly.** Somebody who can't hear, or plays with the sound off, is stuck. Each chime also needs a shape or a height that can be seen.

### 31. Noise that calls and wakes (Small script)

- **What the player does.** They make a noise somewhere they aren't, or take care to make none.
- **Uses.** Simple: ring a bell and go the other way. Harder: the floor is dry bone, and the quiet stones are found by listening. Hardest: a blind leviathan that must be brought to one end of a tunnel, then brought back through the wall it is needed to break.
- **Who made it.** Swamp leviathans are blind in the lore. The Orma were born without eyes. Yalugo and Rormasu-Tzel have noise in the proposal.
- **In the game.** Skyrim has a call that makes a noise at a spot (`CreateDetectionEvent`, documented). Which creatures come, and how reliably, is to be tried first of all the creature trials. Bone alarms are in Skyrim (`TrapBoneAlarmVertical`).
- **If made badly.** The creature sometimes doesn't come. Give it a set place to go when the bell rings and don't rely on its hearing.

### 32. Something that keeps time (Ready)

- **What the player does.** They hear a beat and move with it. Later they change it.
- **Uses.** Simple: blades swing on the drum. Harder: stop the drum and the blades stop where they are, which may be across the way. Hardest: two drums at different speeds, where the only gap comes when they fall together.
- **Who made it.** Kothringi drum halls, Knocking Gate, and pendulums of the Stone-Nest.
- **In the game.** In Skyrim: `BladeTrap` swinging blades, turned on and off by a lever. Keeping two traps in step after a reload is to be tried.
- **If made badly.** Sound and blade drift apart. Then it teaches a lie, and it is better to have no drum.

## Gas and air

### 33. Marsh gas (Ready)

- **What the player does.** They find where it lies, keep fire away from it, or bring fire to it on purpose.
- **Uses.** Simple: throw a flame in and wait. Harder: the gas blows out a wall, but only when the gallery is full. Hardest: the enemies carry torches, so the gas should be let into their hall and the player should be out of it.
- **Who made it.** The Great Burn's vents and the peat are in the lore. Glasswood has it.
- **In the game.** In Skyrim: `TrapExplosiveGas`. It's reported that any flame sets it off, a readied fire spell included.
- **If made badly.** The player walks in with a torch because their hands were full. That death is fair once, and only once.

### 34. (Taken out)

This was smoke and air sent through flues. The owner has banned smoke from every dungeon.

### 35. Bad air that lies low (Small script)

- **What the player does.** They stay above a layer of heavy air, hold their breath through it, or drain it off.
- **Uses.** Simple: take the high path. Harder: a door below has to be opened during one breath. Hardest: raising the water pushes the bad air up a floor, on to the path that was safe.
- **Who made it.** Old mines, burial pits and fungus halls. Argonians are immune to poison in the lore, and in the game a player of that race has only Skyrim's own resistances.
- **In the game.** A space that does harm, as with Skyrim's poison gas. A second one that costs breath is to be tried. Simple harm over time is enough.
- **If made badly.** The edge of the air can't be seen. Mist lying on it, or a torch that gutters, marks it.

## Mud and silt

### 36. Silt that hides and is washed away (Small script)

- **What the player does.** They send water through a silted room to scour it, or let water stand so that silt settles.
- **Uses.** Simple: flush the silt off a stair. Harder: the silt goes somewhere, and where it goes is now blocked. Hardest: silt laid on purpose in a shaft becomes the floor of the room above.
- **Who made it.** The marsh. Ayleid channels and xanmeer gates are full of it.
- **In the game.** Mounds of silt in two or three heights, switched or slid while water covers them. To be tried.
- **If made badly.** It's scenery with a lever. The silt has to be wanted somewhere and unwanted somewhere else.

### 37. Ground that won't hold for long (Small script)

- **What the player does.** They cross crusted mud, thin clay floors or tipping slabs that give way after a moment.
- **Uses.** Simple: keep moving. Harder: each slab goes once, so the way across is also a choice about the way back. Hardest: fall through the right one, because the room below is where the key is.
- **Who made it.** The Lilmothiit laid thin floors over pits, by our extrapolation. Black river mud that holds a man fast is in the lore. A log platform sinking in quicksand is an Argonian rite.
- **In the game.** In Skyrim: collapsing floor traps (`DweShaftTrap01`). Slowing mud is a spell effect on whoever stands in it. Sinking bodily into mud is to be tried and isn't needed.
- **If made badly.** Two slabs look the same and one kills. That's allowed, but the difference has to be there to find on the second try.

## Heat and cold

### 38. Hot stone and dampers (Small script)

- **What the player does.** They send the heat of a kiln from one chamber to another, and cross while the floor cools.
- **Uses.** Simple: turn the damper and wait. Harder: each chamber cools more slowly than the last. Hardest: something has to be fired in the chamber the player is about to cross.
- **Who made it.** The clay peoples. Marzai has a kiln and Jawbone Kiln has lime-burners.
- **In the game.** Heat that hurts, switched on and off, with glowing and dull stone. The pieces exist. The cooling is a timer of ours.
- **If made badly.** The player stands and waits. Put a second job in the time it takes to cool.

### 39. Freezing water at a chosen place (Small script)

- **What the player does.** They use a frost spell, staff or scroll on marked water, and it becomes a slab for a time.
- **Uses.** Simple: step across. Harder: freeze a fall and climb it. Hardest: raise the water, freeze it, then drain the hall and leave the ice as a floor in the air.
- **Who made it.** Fenlord undead cast frost. The lore has a deep-swamp tribe whose Hist "drips with icicles". Elsewhere in Black Marsh ice would be out of place.
- **In the game.** A slab of ours that appears when a frost effect hits its spot. To be tried. A mod called Frostwalker is reported to freeze any water and is not needed.
- **If made badly.** Frost works on some water and not on other water. Only pale, still water with a rime at its edge takes it.

## Magic works and Ayleid stones

### 40. Light stones that carry power (Small script)

- **What the player does.** They set welkynd stones on stands. A stone passes power to the next stand it can see.
- **Uses.** Simple: put the stone back. Harder: two stones must do for three stands. Hardest: the line of power also feeds the wards on the dead, so every door opened wakes a hall.
- **Who made it.** The Barsaebic Ayleids. Gates worked by welkynd stones are in the lore.
- **In the game.** Stands that take a stone are ordinary activators. The Ayleid resources we hold have `ARTrapWelkyndStone01`, a stone that casts a spell as a trap. The line between stands is a piece of light switched on.
- **If made badly.** It's an electricity lesson. Keep each circuit within one view.

### 41. A thing that opens while it's carried (Ready)

- **What the player does.** They carry a stone, and barriers fall away before it and close behind.
- **Uses.** Simple: walk through. Harder: the stone harms whoever holds it. Hardest: a throw or a hoist sends the stone round by one way while the player goes by another, because the barrier shuts out one and the stair the other.
- **Who made it.** Vakka stones power old defences and are found only in Murkmire in the lore. Ayleid keystones hold captives' magic and harm their holder.
- **In the game.** In a held mod: `xanmeermagicbarrierscript.psc` in King of the Murkmire, which opens a barrier while the player carries a listed stone and shuts it when they leave.
- **If made badly.** It's just a key. Its cost, or where it can't go, is what makes it a puzzle.

### 42. Lightning in water and metal (Small script)

- **What the player does.** They keep out of water while it's live, or make it live on purpose.
- **Uses.** Simple: cross between the flashes. Harder: lay a bronze chain across a gap so that the charge reaches a door. Hardest: flood the hall so that the charge kills what's in it, from the one dry stone.
- **Who made it.** Wamasu, whose eggs give off lightning until they hatch, in the lore. Stormhold crystals too.
- **In the game.** A space over the water that hurts everything in it at each flash. No mod does this, so the parts are put together by us and to be tried. Bronze pieces are linked by record.
- **If made badly.** The player can't tell live water from dead. The flash, the hum and dead fish all help.

## Bridges and turning machinery

### 43. Bridges and rooms that turn (Small script)

- **What the player does.** They turn a bridge, a ring of doorways or a whole drum of a room, and different openings meet.
- **Uses.** Simple: turn the bridge to the other door. Harder: turning it shuts off the lever. Hardest: two rings, one inside the other, where the inner carries the light and the outer the way.
- **Who made it.** Kothringi ring cairns. Ring Cairn has slabs that turn.
- **In the game.** In Skyrim: Fahlbtharz has helpers that turn with 54 pieces hung on them. The player stands on firm floor while it turns, because standing on it needs our plugin.
- **If made badly.** The player loses all sense of direction. One big fixed landmark in the middle prevents that.

### 44. A lever that does two things (Ready)

- **What the player does.** They push it or pull it, and those are different.
- **Uses.** Simple: push opens, pull drops the floor. Harder: the wrong way is the only route to the cellar. Hardest: the building is upside down and so is every lever in it.
- **Who made it.** The old Argonians. The bijum is in the lore, exactly like this.
- **In the game.** In a held mod: `XanmeerLever01`, which plays both pull and push. Telling the two apart in play, by which side the player stands on, is to be tried.
- **If made badly.** The game doesn't show which way the player will move it. Two handles on one shaft are plainer than one.

### 45. Gates tied to each other (Ready)

- **What the player does.** They open one gate and another shuts.
- **Uses.** Simple: two gates on one chain. Harder: something has to be let through before the gate is changed. Hardest: five gates and two wheels in a ring of rooms, with a beast in the ring that is also stopped by the gates.
- **Who made it.** The Empire. Forts across the border have gates and bridges worked by levers.
- **In the game.** In Skyrim: `PortGatePole01` is placed 488 times, with `default2StateActivator` opening and closing. The Murkmire mod has `XanmeerPortcullisLarge01` and a bridge that slides out.
- **If made badly.** It's trial and error from inside a cage. The ring has to be seen from above early on.

## Ropes, lifts and hoists

### 46. Two loads on one rope (Small script)

- **What the player does.** They bring one platform down, which sends the other up.
- **Uses.** Simple: send the empty one down. Harder: load it so that it stops halfway. Hardest: the lift is the only way for a thing they need, but they must be at the top to catch it and at the bottom to load it.
- **Who made it.** Everybody with a hoist: Moonstone Hill's masons, the Empire, and dock crews.
- **In the game.** Skyrim's rising floor `TrapNorPlatform01` is in its content, moves up to 768 units and is Nordic to look at, so we need our own model. Riding it is our trial T3a. A lift that carries the player sideways needs our plugin.
- **If made badly.** The lift is at the other end and there's no way to call it. Put a lever at both ends.

### 47. Cutting and hoisting hung things (Ready)

- **What the player does.** They cut, burn, shoot or winch what hangs overhead.
- **Uses.** Simple: drop it on somebody. Harder: draw it along its rail to stand on. Hardest: a hall full of hanging loads that share two ropes, where cutting one lets another swing into place.
- **Who made it.** Balormaak's strider shells on chains, wrecks, warehouses and the Va-Seeth salvage chains.
- **In the game.** In Skyrim: falling lamps and swinging rams (`TrapMace01`, `TrapBatteringRam01`). A load that slides on a rail is a moved piece and has to stop before the player steps on it.
- **If made badly.** Only one of the ropes can be cut and they all look alike.

## Creatures as part of the machine

**Not for puzzles.** These three rest on something alive (the owner, 2027-01-02). They may still give an idea for a fight, an ambush or a stealth dungeon.

### 48. A beast that does the heavy work (Small script)

- **What the player does.** They get a creature to go where its weight, teeth or charge will do what a person can't.
- **Uses.** Simple: get it to charge a cracked wall. Harder: shut it in the right room first. Hardest: it's needed twice, and the second time it is angry and the gate is broken.
- **Who made it.** Haj mota follow their favourite plants, and Naka-Desh bridle gars, both in the lore.
- **In the game.** The creature is given a place to go when a lever or bait is used, and the wall breaks when it arrives. Arriving is what counts, so its charge doesn't have to hit. To be tried.
- **If made badly.** The creature gets stuck on a corner. Wide rooms and one creature only.

### 49. Bait and scent (Small script)

- **What the player does.** They lay meat, orange-grass or musk, and creatures go to it. Or they cover their own smell.
- **Uses.** Simple: clear a ledge of hackwings. Harder: the bait is also what the next door's keeper eats. Hardest: two kinds of creature that hate each other, one bait each, and a gate between.
- **Who made it.** Hackwings come to carrion, and pahnjees mask a living scent from bog blights, both in the lore. Hutan-Tzel totems draw beasts.
- **In the game.** Bait goes on a marked spot, and the creatures there are sent to it. Free baiting anywhere is a later wish. To be tried.
- **If made badly.** Killing the creatures is quicker. They must be too many or too strong, or be needed alive.

### 50. Something that eats what's in its way (Small script)

- **What the player does.** They let slugs or a voriplasm at a thing that nothing else will shift.
- **Uses.** Simple: put slugs on soft stone and they cut a groove. Harder: the slime eats rope and wood, so it opens some things and ruins others. Hardest: lead it down through four floors by opening drains, and take care that it never reaches the bridge.
- **Who made it.** Jassa Red slugs shape wood and stone in the lore. A voriplasm strips bodies to the bone.
- **In the game.** The voriplasm is a creature we already place. What it eats is switched off when it arrives. To be tried.
- **If made badly.** It eats something that's needed. The bridge it can ruin must be one that can be raised again.

## Blood, offerings and the dead

### 51. Doors that take blood (Small script)

- **What the player does.** They give some of their own health, or something they value, and a door opens.
- **Uses.** Simple: pay and go in. Harder: the price is paid just before a fight. Hardest: five bowls and enough health for three, in a place where nothing heals, so the player has to work out which doors are worth opening.
- **Who made it.** The Nisswo-Kings before the Duskfall, who kept altars of live sacrifice, in the lore. Sul-Xan camps still do it.
- **In the game.** Taking health from the player when they use a bowl is a line of script. To be tried. Health doesn't come back by itself here, which is what gives it teeth.
- **If made badly.** A player with a full bag of potions doesn't care. The price should be a share of the most they can have, held down until they leave.

### 52. The dead who rise, and what lays them down (Small script)

- **What the player does.** They drive a grave-stake back in, lay a bone in its place or shut an urn, and that body stays down.
- **Uses.** Simple: fight at the grave, stake in hand. Harder: each stake has a name and there are nine bodies. Hardest: pull a stake on purpose, because the one it holds is the only one who can open the vault.
- **Who made it.** Grave-singers. Stakes that hold the dead, and bog blights when they come loose, are in the lore. Leaning Stakes and Xul-Uxith have it.
- **In the game.** In Skyrim: `masterAmbushScript.psc` makes the dead stand up. A stake used on its hollow and a creature switched off is the same shape as things we have seen work, though switching it in the same room needs the new link.
- **If made badly.** The player can kill them all and never learn about the stakes. Without the stake, they must get up again.

### 53. Seeing a place as it was (Small script)

- **What the player does.** They touch a memory, and for a short time the hall shows how it looked or what its people did.
- **Uses.** Simple: see where the stair was. Harder: follow a dead priest through the safe steps. Hardest: two memories of the same hall disagree, because somebody lied, and what's left in the present shows which is true.
- **Who made it.** Memory is the Hist's own medium in the lore. Kothringi ghosts and Stillrise's undead suit it as well.
- **In the game.** Pale copies of furniture and people switched on for a time. People who walk a set way are ordinary. Taking the player to another room behind a fade isn't yet one of our blocks.
- **If made badly.** It's a film the player waits through. It must be watched from inside, with the present's dangers still there.

## Rank and disguise

### 54. Being taken for somebody (Small script)

- **What the player does.** They wear a mask, robe or badge, and the guardians or the living let them by.
- **Uses.** Simple: put on the priest's mask. Harder: the mask of one order is an insult to another in the next hall. Hardest: a rite with an order of steps, done among guards who would kill a stranger, with the way out on the far side.
- **Who made it.** The Nisswo-Kings and their statues, the Sul-Xan with their jade masks, Fenlords and their raised slaves, and Dres slavers with overseers and passes.
- **In the game.** Skyrim's guardians belong to groups that can be told to be friendly while a thing is worn. Worn masks are held (`argonian-funerary-masks`). The change when a mask is put on or off is to be tried.
- **If made badly.** Skyrim's sneaking and crime rules argue with the disguise. Keep it to guardians, or to one band inside one place.

## What isn't in the list, and why

- **Tides.** The province has none, by the owner's ruling.
- **Shouts.** The player has none here.
- **A second person at the other lever.** There are no companions. A summoned creature, a beast or somebody who lives there and stays put can stand in.
- **Outdoor water that changes height.** Rooms only.
- **Floors that carry the player along.** They wait for our own plugin. The owner expects us to have them in time, so a design may use one if it has a plainer version (31 December).
- **Something that moves only while the player isn't looking at it.** The third 3D puzzle uses a stone guard like this. We haven't looked into how our game would know what's in the player's view, so it has to be tried before a dungeon rests on it. The plainer version: it moves only in the dark, and the player decides when the lamps are lit.
- **One chain that moves a stone in every room.** The fourth 3D puzzle uses it. Skyrim slides placed blocks by script ([how things move](../../skyrim/moving-things.md)). Still to be tried: several at once from one switch, stopping them all halfway, and riding one across a pit. The plainer version of the ride: the stone is a bridge, and the player waits for it to arrive.
- **Levitation, passing through walls and stopping time.** Levitate is one prize in one place, so no dungeon can ask for it. Every dungeon still has to be checked against it.
- **Rotating pillars with animals on them.** The owner has ruled them out by name.

## What the player always brings, and must not be able to skip with

Check every room against these before it's built.

| The player can | What it breaks | What to do |
|---|---|---|
| Climb any fixed, steep wall as far as stamina lasts | Ledges, gates in low walls, pits | Where it would skip a puzzle: close the ceiling, use an overhang, or make it an animated piece, which FreeClimb refuses. Where it only breaks the order: make it taller than the band's best climber, and check that somebody who gets up it with potions can still finish ([the guide](../../../design/dungeon-design.md), section 10) |
| Walk on water, swim fast, breathe water | Pools as barriers | The barrier is a grille or a height, not the water |
| Lift small things from afar with Telekinesis | Stones behind bars, plates | A lid or a close grille, or let it be the answer |
| Slowfall and Hoptoad | Drops and gaps | Assume a long jump. Drops lead only where a fall may lead |
| Summon a creature or carry a body | Plates that need two | Allow it. It is a good answer to that puzzle |
| Pick any lock with patience | Locked doors | A door that is part of a puzzle takes a key or a machine only |
| Mark and Recall | Being shut in | Harmless. They can leave and must come back to solve it |

# Part 2. Pairings

Each pairing is a dungeon's identity, or a wing of a large one. The numbers in brackets are the mechanics in Part 1. The rooms go from hard to hardest. None is a lesson: the first room of each can kill, and most deaths tell the player something they need in the next. Place names are examples from the current proposals and aren't settled.

A good pairing has one mechanic that changes the other. If the two only stand side by side in the same room, it's two puzzles.

### 1. Water height and hanging weights (1, 13)

- **Where.** A drowned xanmeer or a hall of the Open Hands.
- **Why together.** A bowl under water weighs nothing. The height of the hall decides which bowls count.
- **What it makes.** Doors that depend on where the water is and also on what was filled before it got there.
- **Rooms.** (1) A door held up by a full bowl drops when the hall floods to the bowl's rim. (2) Fill a bowl at low water, then raise the hall to reach the way it opened. (3) Two bowls at different heights, where flooding frees the lower one alone. (4) The middle water height is set by a wheel behind a door that stays open only at that height, so something else has to hold it. (5) Drain the whole hall from the top and get down the falling bowls' chain shafts before the last one lands.

### 2. Running water and lightning (3, 42)

- **Where.** A wamasu nest in old water works. Wamasu-Uxith or a flooded Imperial drain.
- **Why together.** The stream that turns a wheel also carries the charge.
- **What it makes.** Every way of opening a door makes somewhere else deadly.
- **Rooms.** (1) A channel flashes every few seconds and the stepping stones are in it. (2) The gate's wheel needs the stream, and the stream runs past the eggs. (3) Send the live stream through the crocodiles' pool. (4) A bronze door needs the charge and the player needs the same floor dry within one flash. (5) The storm wamasu lies in the header pool, and each sluice the player opens moves where its lightning can reach.

### 3. Oil and light (10, 26)

- **Where.** Crocodile Light or a lamp-house of the old priests.
- **Why together.** The same oil is light and is also a fire on the floor.
- **What it makes.** A supply the player spends. Light here means dark there, or a burning floor.
- **Rooms.** (1) Things in the dark wait beside a gutter of oil that lights the hall and burns the near half of it. (2) Four lamps and oil for two. (3) Pour the oil across the only door, because something is coming through it. (4) Light a lamp at the far end of a channel that passes under three others. (5) Let every lamp die to bring them all into one room, then light the floor from the gallery.

### 4. Air doors and burning seams (12, 33)

- **Where.** Ashfall Cut, Black Mouths, a mine near Soulrest.
- **Why together.** Air decides where fire lives. Gas decides what fire does when it gets there.
- **What it makes.** A mine that is laid like a fuse and blown open from the inside.
- **Rooms.** (1) Open a door and the draught pulls the fire up the gallery at the player. (2) Starve one seam to cross it, which wakes another. (3) Fill a dead end with gas by shutting two doors, then open the third to the fire. (4) Do the same with guards who carry lamps, before they get where they're going. (5) The way out is behind a coal wall in the only gallery that isn't burning, so the fire has to be brought round the whole mine to it.

### 5. Growing roots and changing water (1, 16, 17)

- **Where.** A Root-Roads system or a xanmeer the marsh has taken.
- **Why together.** Roots grow where water stands and die where it doesn't. The same water drowns the way up.
- **What it makes.** A building with a slow answer and a quick one, both from one wheel.
- **Rooms.** (1) Flood a shaft, and a root bridges it under water. (2) Drain it and use the bridge before it dries and falls. (3) Grow a root under a stone slab, so that it lifts it. (4) Kill the root that holds a roof, from the only side that will still have one. (5) Three heights and four beds. Two must be alive and two dead when the player walks across the middle.

### 6. Sap that sets and heat that moves (19, 38)

- **Where.** Drowned Tree, or a kiln built against a root.
- **Why together.** Heat melts sap and cool stone sets it. Dampers choose where each happens.
- **What it makes.** The player casts parts of the building.
- **Rooms.** (1) A warm wall lets go of what was sealed in it. (2) Send heat to a vat, then cool the channel at the right moment so that it sets into a step. (3) Seal a flue with sap to send the heat elsewhere. (4) Cast the missing wheel in its mould and carry it through a hot floor that would melt it. (5) Seal the last door behind you with everything inside awake, knowing the heat comes round again.

### 7. Slaked stone, powder and rain gutters (3)

- **Where.** Jawbone Kiln's lime-burners.
- **Why together.** Lime dust blinds and burns, and water clears it but makes it boil.
- **What it makes.** Water that must be used in the right place, and never in the wrong one.
- **Rooms.** (1) A shaken sack fills the shed with dust and something is in there. (2) Turn the gutter to lay the dust, away from the open pit. (3) Slake the pit under a stuck hoist so that the swelling lifts it. (4) Carry the wet sacks past an open furnace. (5) Flood the lower pits from the roof, one gutter after another, always one ahead of the steam.

### 8. A beast and gates in a ring (45, 48)

**Not for puzzles:** it rests on something alive.

- **Where.** Fort Swiftmoth's crocodile gates, a Sul-Xan arena, a beast house under a xanmeer.
- **Why together.** Gates steer the beast, and the beast breaks what gates can't open.
- **What it makes.** A chase in which the player is the bait and also the gatekeeper.
- **Rooms.** (1) It's loose and the gates are open. (2) Shut it in for one lap to reach a lever. (3) Lead it at a cracked wall and be in the side cell when it arrives. (4) Let it into the guards' yard. (5) Bring it to the wall that matters with one gate already broken, because it learnt that one last time. (6) It's the fight at the end, in the ring, with the gates still working.

### 9. Noise and thin floors (31, 37)

**Not for puzzles:** it rests on something alive.

- **Where.** A Lilmothiit burrow, or an Orma hall in the dark.
- **Why together.** Something heavy comes to a noise. The floor holds the player and not the thing.
- **What it makes.** The enemy is the tool that opens the floor.
- **Rooms.** (1) A dropped pot brings something through a wall. (2) Bone on the floor, and the quiet tiles are the weak ones. (3) Throw a noise on to the weak span, then follow it down. (4) Three spans and three drops, one of which leads on. (5) Let it fall and find it's in the room below, awake, with the key.

### 10. Tunes and wind (30)

- **Where.** A Kothringi chime-gallery.
- **Why together.** The wind plays the building. Changing the flaps changes the tune.
- **What it makes.** The player plays a building like an instrument.
- **Rooms.** (1) The gallery's chimes sound as the door shuts, and blades answer them. (2) Close one flap to take one note away. (3) Three notes in order, sounded by opening three shutters while drones defend them. (4) The tune is right but comes too late in one hall, so the air has to go the short way. (5) The great horn wants all the wind there is, which leaves every gallery still and wakes what the moving air was keeping asleep.

### 11. Mirrors and growing things (16, 27)

- **Where.** Leafstone Shrine or Vakka-Bok's kind of sunlit xanmeer.
- **Why together.** The beam feeds plants. The plants grow into the way of the beam.
- **What it makes.** Every success blocks the light a little more.
- **Rooms.** (1) The beam burns and the only path runs along it. (2) Put it on a bed and climb what grows. (3) What grew now shades the next mirror, so it must be let die at the right time. (4) Two beds and one beam, with a bridge of each needed together. (5) At noon a second beam comes down the well, and for those minutes everything the player let wither starts to grow.

### 12. Welkynd light and the sleeping dead (40, 52)

- **Where.** Loriasel or another Barsaebic ruin.
- **Why together.** One light feeds the doors and the bindings on the dead.
- **What it makes.** The player chooses what to wake for each step on.
- **Rooms.** (1) Taking the stone opens the door and the coffins. (2) Move the light between two stands with the dead between them. (3) Leave a hall dark and fight there, so that a sentry elsewhere stays powered down. (4) Two stones and three stands, one of which holds the Fenlord. (5) All the light goes to the last door. Everything in the ruin gets up and the way back is long.

### 13. Harmful keystones and hoists (41, 46)

- **Where.** Loriasel's shafts.
- **Why together.** The stone opens barriers and hurts its bearer. The hoist can carry it where nobody has to hold it.
- **What it makes.** Two journeys through the same rooms, one for the stone and one for the player.
- **Rooms.** (1) Carry it through three barriers and find out what it costs. (2) Send it up and climb after it. (3) The hoist passes a barrier which shuts on the rope behind it. (4) Two stones on two ends of one rope. (5) Hold it through the last fight, because the boss can't cross the barrier it opens.

### 14. Silt and valves (14, 36)

- **Where.** White-Tooth Mound, or a choked Ayleid canal.
- **Why together.** Pressure scours silt, and silt chokes the pipes that make pressure.
- **What it makes.** Dirt that has to be put somewhere.
- **Rooms.** (1) A valve blows a plug of silt across the walkway. (2) Clear the stair by filling the well next to it. (3) The filled well is now the floor to a door. (4) Two pistons under silt won't move until it goes, and its only way out is the room the player has to pass through. (5) Fill the boss's side pits first, or don't.

### 15. The dead of a house, lamps and thread (8, 26, 52)

- **Where.** Dralas or Maren Tomb.
- **Why together.** Each lamp belongs to one of the dead. Each hangs by one thread, and thread burns.
- **What it makes.** A family to be read from its tomb, with a cost for each mistake.
- **Rooms.** (1) Cut the wrong web and a lamp falls on oil. (2) Light the lamps from the eldest down, with the ash-dead rising for each one wrong. (3) One lamp has no name because its owner was struck from the family. (4) Drop a lamp to burn the web that hides the last urn, without losing the light that holds off its owner. (5) Put them all out, and speak to the one who gets up.

### 16. Turning rooms and running oil (10, 43)

- **Where.** A ring cairn, or Khariton's ring of shutters.
- **Why together.** The channel in the floor of a turning room leads somewhere new after each turn.
- **What it makes.** The room is a switch for a river of fire.
- **Rooms.** (1) The ring turns and a lit channel lines up with the player. (2) Line it up with the wooden door. (3) Fill it unlit, turn it and light it after. (4) The turning lever is on the side that burns. (5) Two rings, and fire that must pass through both while enemies turn them back.

### 17. Two loads and trapped air (6, 46)

- **Where.** Wreck of the Resolute Crest, or a flooded hoist shaft.
- **Why together.** A bell of air is one of the loads.
- **What it makes.** Air the player can send ahead of them.
- **Rooms.** (1) The hatch lets the air out and the room fills. (2) Lower a cauldron of air and swim to it. (3) Take cargo off so that it stops at the middle deck. (4) Spend the last upper pocket to free the counterweight. (5) Ride it up as the hull goes.

### 18. Tilting decks and hanging cargo (13, 47)

- **Where.** The one big wreck of the province.
- **Why together.** Moving loads from one side to the other lists the hull, and the list changes where everything hangs.
- **What it makes.** The same decks walked at three angles.
- **Rooms.** (1) A net lets go as the deck tips. (2) Swing the boom so the hatch stops facing the sea. (3) Cross on cargo that hangs over the hold at this angle only. (4) Flood the low side on purpose. (5) Fight the captain while it goes from one side to the other.
- **Note.** The hull doesn't move under the player. The rooms are built three times, and the change happens behind a fade or a shut hatch.

### 19. Stone tracks and darts (22, 23)

- **Where.** A Xit-Xaht or Stone-Sleeper xanmeer. This is the Sen's Fortress of the set.
- **Why together.** The stones are cover from the darts, and they run on the plates that fire them.
- **What it makes.** Cover that has to be earned and that moves.
- **Rooms.** (1) The first plate fires from behind. (2) Walk beside a sliding stone at its own speed. (3) Park it on the plate and go by while the darts hit it. (4) The stone is now needed as a step, so the plate comes up. (5) Three stones, one crossing, and archers who use them for cover too.

### 20. The rolling stone and its ramps (24, 32)

- **Where.** A tall xanmeer with one spiral.
- **Why together.** The stone comes on a beat, and each ramp the player turns changes the beat of every floor.
- **What it makes.** The danger the player learns on the way up is the key on the way down.
- **Rooms.** (1) It kills them on the stair. (2) Side niches, one of which has somebody in it. (3) Turn a ramp to send it through the wall of a side chapel. (4) That lengthens its round and changes every safe moment. (5) Send it into the pit to fill it, then across the pit with nothing at your back. (6) The stair is quiet, and what the stone was keeping off it comes down.

### 21. Blood doors and memory (51, 53)

- **Where.** A Nisswo-King's altar xanmeer.
- **Why together.** The memory shows what was given here. The door wants it again.
- **What it makes.** The player learns what the priests did and has to decide how to answer it.
- **Rooms.** (1) A bowl takes blood just as the guardians wake. (2) The memory shows the priests stepping over something. (3) It shows a victim's way out, which nobody used. (4) Five bowls and blood for three. (5) The altar remembers one offering that was a cheat, and it works again.

### 22. Masks and sound (30, 54)

- **Where.** A living Sul-Xan camp in an old ruin, or a priests' hall with its statues still awake.
- **Why together.** The mask gets the player in. The drum tells everyone what to do next.
- **What it makes.** A rite the player must take part in without knowing it.
- **Rooms.** (1) Wear the wrong mask and nobody attacks until the door shuts. (2) Stop when the drum stops. (3) Take the place of somebody in the line. (4) Play the drum to move them all out of the way. (5) Play the call that ends the rite early, and fight whoever isn't fooled.

### 23. Grave-stakes and weights (22, 52)

- **Where.** Leaning Stakes or Xul-Uxith.
- **Why together.** A body can stand on a plate. It'll only do it if it's allowed up.
- **What it makes.** The dead are helpers with a will of their own.
- **Rooms.** (1) Take the stake that wedges the door and its owner comes for it. (2) Lead him over the plate. (3) Lay him down on the plate. (4) Three stakes and two dead who hate each other. (5) Take up all the stakes, because the vault opens only when the whole family stands in it.

### 24. Slime and wood (3, 50)

- **Where.** The Undermarsh, or a prison drain.
- **Why together.** Water carries the slime about and also holds it back.
- **What it makes.** One creature that opens the dungeon and eats it.
- **Rooms.** (1) It drops from a grille. (2) Shut the drain behind and it takes the other. (3) Bring it to a rope that holds up a gate. (4) It follows the player across a wooden bridge they'll want again. (5) Take it down to the boss's door, a wooden thing as thick as a wall, and be inside before it is.

### 25. Hot stone and falling water (1, 38)

- **Where.** Gaweja or a bath under a kiln.
- **Why together.** Water cools stone and turns to steam. Steam fills whatever is above.
- **What it makes.** Each crossing costs the room upstairs.
- **Rooms.** (1) Steam comes up through the floor. (2) Let in just enough water to cross. (3) Use the steam to lift a lid. (4) Drive the watchers out of the upper gallery with it. (5) The boss is a clay thing that hardens when hot and slumps when wet, and the player has the valves.

### 26. Ghost memory and collapse (25, 53)

- **Where.** Tarak Shan's mines of two armies.
- **Why together.** The memory shows where the roof stood and which props were cut.
- **What it makes.** A battle under the ground that is won two hundred years late.
- **Rooms.** (1) A prop goes. (2) In the memory a sapper runs this way and lives. (3) His safe side is now the fallen one, and what he saw there is still inside. (4) Cut the props he never got to. (5) Bring the roof down between two bands of the dead who are still digging towards each other.

### 27. Ice and heights (1, 39)

- **Where.** A Fenlord's flooded halls. Only there, or with the frost-dripping Hist.
- **Why together.** Freezing at one height and draining gives a floor in mid air.
- **What it makes.** The player lays floors.
- **Rooms.** (1) Fall through grey ice. (2) Freeze a fall and climb it with something coming up behind. (3) Freeze the pool at the middle height, drain and walk. (4) The lamps they need for light melt it. (5) The Fenlord freezes the floor and the player breaks it from below.

### 28. Bait, bridges and the hour (28, 49)

- **Where.** Sawbeak Cliff or Virtluush.
- **Why together.** What is fed by day is gone at night, and what comes at night eats the day's guards.
- **What it makes.** A place with two timetables that the player makes overlap.
- **Rooms.** (1) Hackwings knock them off the ledge. (2) Bait the next ledge. (3) At dusk the bait draws something else. (4) Leave meat by the web that blocks the way. (5) At dawn both are there at once.

## Pairings that look good and aren't

| Pairing | Why not |
|---|---|
| Frost and fire doors | It's a colour match. Nothing the one does changes the other. |
| Total darkness with a jump that must be exact | The player learns to raise the brightness. |
| A long swim with a swimming fight | Fighting under water is the weakest part of the game, and drowning on top of it is only tiresome. |
| Stepping on tiles with a rhythm of blades | Two things to watch at the feet and one overhead. It feels unfair even on the tenth try. |
| Loose blocks and scales | It asks the engine to know what a thing weighs and where it stopped. |
| Beams of light and three levels of water | It sounds clever and can't be read. Nobody can tell which of the two is wrong. |
| Gas and anything with a wait | The player leaves the room while it fills and comes back. |
| Smoke, with anything | The owner has banned it. |
| Disguise and blood doors in every hall | Each is a price for the same thing, so the player pays with the cheaper one. |

# Part 3. Things found inside a dungeon that open the rest of it

**What Zelda does well here.** (This paragraph is from general knowledge of the games, not from a source opened for this.) In Ocarina of Time and Wind Waker, the thing found halfway isn't only a key. It changes how rooms already seen are read. The hookshot turns a target on a wall that meant nothing into a way up. The mirror shield turns a beam that was scenery into a tool. Usually a fight guards it, the way out of that room needs it, the rooms after it use it in new ways, and the last boss is weak to it. Outside, it opens places the player had passed.

**How ours should work.**

- The player should walk past at least three uses of it before finding it.
- Getting out of the room where it's found takes it. That room is dangerous.
- It's combined with the dungeon's other mechanic before the end, not only repeated.
- It's good in a fight, though never the only way to hurt the boss unless the arena supplies it.
- It works for a fighter, a thief and a mage. Magic comes as a scroll, a staff or a worn thing, so nobody needs a skill.
- It can't be sold, dropped or lost while the dungeon needs it. Something worth keeping goes home with the player. A tool that belongs to the machine stays there.
- Outside, a few places in the world should take it, and should be seen early.

**Status.** A key and its door, and a thing that teaches a spell, have been seen by us. A thing that is used at a spot has too. The rest are the usual records of items, enchantments and scripts and have to be tried, unless the row says more.

| # | The thing | What it opens | In a fight | Where it's found | How a non-mage uses it |
|---|---|---|---|---|---|
| 1 | **The sluice key**, a bronze crank that fits every wheel in the building | All the wheels passed so far, each of which moves the water | It's a heavy club, slow and with a long reach | In the drained cistern, under what lived in it | As anybody does. Fits mechanics 1 to 3 |
| 2 | **The diver's belt**, slung with lead | The bottom of every pool, and levers a swimmer can't pull | It can't be staggered while worn, but it's slow | On a drowned diver, two pools away from his air | Worn. It needs the trial in mechanic 7 |
| 3 | **The flint cord**, a coil of vine that burns at an even speed | Loads, plugs and barrels that have to go off when the player is elsewhere | Lay it to a barrel and lead somebody past | In the quarrymen's store, already lit | Lay it on a marked hook and strike it |
| 4 | **A gar-bone hook** on a pole | Shutters, chains and hatches out of reach | Pulls a shield aside or a person off a ledge, if the pull can be made to work | From the keeper of the crocodile gates | It's a spear |
| 5 | **The frost staff of a Fenlord** | Marked pools and falls become floors and walls | Slows, and drops an enemy through the ice it stands on | From the lesser Fenlord halfway | A staff needs no skill. Charge comes from the ruin's crystals |
| 6 | **The ember lantern** | Set sap, webs, ice and dry vines | Burns what comes close, and shows where the player is | On the altar, and taking it puts out the hall | Carried in the off hand, so no shield |
| 7 | **The wamasu rod**, grown from bone and wrapped in sap | Bronze doors, and it kills the charge in a pool | Shocks, best on anything wet | In the nest, among eggs | A mace |
| 8 | **Sap-soaked wraps** for hands and feet | Live floors and railings that carry a charge | Takes half the harm of lightning | On a dead egg thief | Worn |
| 9 | **The tuning horn** | Chime doors. It sounds the one note the building lacks | Staggers the hollow things in the halls | Where the great horn's reed is kept | Blown. The sound can also be seen |
| 10 | **A silver mirror-shield** | Turns a beam from wherever the player stands to one of the marked targets | A shield that blinds when it blocks | At the end of the light's present way | A light shield. Marked targets only, with no free aiming |
| 11 | **The priest's mask** | Statues let the wearer by, and doors that know their priests open | Some guardians hesitate for a moment. Others hate it | On the priest, who still wants it | Worn |
| 12 | **The overseer's pass and rod**, from Dres pens | Cell blocks, coffles and the old guards of the slave roads | A whip that breaks a stance | In the overseer's house, after he's dead | Shown and swung. Freed captives open the last gate |
| 13 | **A grave-stake with a name** | Lays down the one body that can't be killed, and holds a door as a wedge | Pins one of the dead for good | In a chest of stakes, where only one is right | A short spear |
| 14 | **The bone flute that calls the frogs** | Croak-frogs come to where it's played, and their weight and noise do the rest | Draws attention from the player | With the tribe that lives at the entrance, or its dead | Played |
| 15 | **A bridled haj mota**, by its favourite plant | Barricades, cracked walls and deep mud | It's on nobody's side, but it's big | In the pens, behind two gates | Lead it by the plant |
| 16 | **A jar of acid slugs** | Soft stone, along any line cut for them | Thrown, it eats armour | In the shapers' cellar | Set down at a groove |
| 17 | **Down armband of the fellrunner** | Lets the wearer go by sleepers that wake to a footstep | Better sneaking | On a hunter who had gone off the path | Worn |
| 18 | **Pahnjee's spoiled-meat coat** | Bog blights and leeches ignore the wearer, and other things come running | Turns two kinds of enemy on each other | On a rack by the graves | Worn. Everyone alive objects |
| 19 | **A Vakka stone, still warm** | Barriers open while it's carried, and old defences wake when it's set down | Its light burns the undead near it | In the socket that powers half the building | Carried. The barrier script is in King of the Murkmire |
| 20 | **A captive's keystone** | Welkynd doors, at a cost in the bearer's health | It takes magicka from whoever is near | In the hand of the last person who tried | Carried, harming anybody |
| 21 | **The scroll of falling water**, with enough copies kept at its stand | Fills a bowl, turns a wheel, puts out a fire at a distance | Knocks down | In the temple's store | A scroll needs no skill, and more grow back on the stand |
| 22 | **The spell of rot**, on a tablet that teaches it | Thorn walls and root plugs | Wears down one strong enemy | In the withered court | A staff of the same rot lies with it |
| 23 | **Night-moss oil**, for the eyes | Shows the marks left in glowing mould for a few minutes | Nothing hides in the dark from the drinker, and fire blinds them | In the burrow's larder | Drunk. More grows by each place it's needed |
| 24 | **The clay seal**, a wet tablet pressed with a sign | Takes the print of one lock-stone and opens another | None. It's fragile and a blow breaks it | In the potter's hall | Pressed. A new one is made at the kiln |
| 25 | **The bijum's second handle** | Every lever seen so far has an empty socket, and now each can be pushed as well as pulled | A parrying dagger, if a bad one | On the floor below the first false lever | Fitted by hand |
| 26 | **The builder's drawing** | Nothing by itself. It shows that the building turns, and which way | None | On the wall of the foreman's room, in pieces | Read. This is knowledge, so it works at once on a second playthrough, and that's fine |
| 27 | **The names of the household** | The order for lamps, urns and doors in the tomb | Saying one makes that spirit stop | Taught by the youngest of the dead, if she's spared | Learnt |
| 28 | **The rope of three metals** | Hoists whose old ropes have burst, and it carries a charge across a gap | None | On the dead hoist in Shard Hills, which must be let fall to get it | Hung on a hook |

**Small keys, the great key and maps.** Plain keys still earn their place. A dungeon can have three to six small ones, any of which opens any small door, so that the order is the player's. It must then be proven that no order can leave them without a key. One great key opens the boss's hall. The map should be a thing that's part of the place, such as a model of the building in the overseer's room that shows the water where it stands now.

**The best three for major dungeons.** The sluice key, the ember lantern and the bijum's second handle. Each gives meaning to things the player has walked past for an hour, and none needs new engine work.

# Part 4. Communion powers for puzzles

## (a) No powers at all

Dungeons are made from Part 1 and Part 3 alone. This is stronger than it sounds. Ocarina of Time and Wind Waker did it with things found on the way.

- **For.** Every player has everything a dungeon needs, because the dungeon hands it over. It works for any order of play and after any ending of the main quest. It's the cheapest to build and test. Each dungeon keeps its own flavour.
- **Against.** The player never carries a way of thinking from one dungeon to the next, which is what makes a shrine-sized puzzle box feel quick and dense. A small dungeon has no time to hide, find and use a new thing, so small dungeons would lean on levers and water. And it leaves the most Argonian thing in the game out of the dungeons.

## (b) The seventeen we already have

They're built, and are each used once a day ([the magic proposal](../../magic/PROPOSAL.md)). They were made for fights and travel.

| Power | Would it suit a puzzle? |
|---|---|
| **Storm Skin** (Stormhold) | Yes. A person covered in lightning is a source of charge for bronze doors and pools. The best of the set. |
| **Wall of Trees** (Teel-Fen Weir) | Yes. It could block a dart line, a gate's fall or an enemy's way. It lasts 30 seconds. The only one taught by the main quest early on. |
| **Walk the Water** (Uluo) | Partly. It lets a player use a pool as a floor at a chosen height. Walking on water is also a common spell, so it can't be the lock. |
| **Drowned Sight** (Blackrose) | Partly. It shows who is behind a wall, though not machinery. |
| **Still the Beasts** (Korydon) | Partly. It gets a player past animals, which removes a puzzle more often than it makes one. |
| **Hide in the Reeds** (Sarth-Hul Station) | Partly, for watched halls. It also removes puzzles. |
| **Bind the Dying** (Lilmoth) | Partly. An enemy that won't die could be made to walk where it's needed. |
| **Swift Swimmer** (Archon) | Partly, for a race between two gates under water. |
| **Ring of Fire** (Jarecai), **Burning Strikes** (Noota Nara) | Barely. Any torch does it. |
| **Shelter of the Mound** (Aroxhu), **Stone Skin** (Tsonac), **Healing Sap** (Truowa) | Barely. They let a player walk through a danger and ignore the question. |
| **Call Vipers** (Vel-Sapha Stand), **Cleanse** (Jal-Veesa), **Blinding Light** (Marzai), **Breath of Spores** (Helstrom) | No, except as help in a fight. |

**The trouble is the once a day.** A puzzle that fails has to be tried again at once. With a daily power, the player would wait a day in the menu after each mistake. They're also scattered over the whole province, so no dungeon could count on one. I'd leave all seventeen as they are, let them help when a player happens to have one, and never ask for one. Each room should be checked against Walk the Water, Hide in the Reeds and Still the Beasts, since those are the three that could spoil it.

## (c) Eight made for puzzles

All of them share these terms.

- They come back in a few seconds, and cost no magicka, so a fighter has them just as a mage does.
- They're used with the shout button, as the seventeen are. Changing between two powers means opening the menu, so no room should need two of them.
- They work only on things made to answer them, and those things look the same everywhere.
- They come from living Hist. A cutting doesn't speak, and nothing beyond the Hist's reach can use one. A dungeon that has no root in it doesn't use one either.

Whether a power can recharge in seconds and still sit on that button is the first question to try for all eight. None has been tested. The files say what exists, and the rest is a question.

### 1. Shed Skin (new)

- **What it does.** The player steps out of their skin and leaves it standing. It has their shape and their weight, and stays until they call it again.
- **Lore.** Argonians moult (`material-culture.md`). In the Adzi-Kostleel tale the Shadow itself was Atakota's shed skin. The power is our own extrapolation from the two. A player of another race leaves a likeness made of bark and sap.
- **Limits.** One at a time. It stands only on firm ground, breaks after one or two blows, and breaks if the player goes far away. It can't be moved.
- **Five uses.** (1) It holds down a plate. (2) A statue watches it and not the player. (3) It's left on one side of a hoist as a load. (4) It draws darts so that their tracks can be crossed, but breaks at the third. (5) Something hungry comes to it, which decides where the beast stands when the floor goes.
- **Outside dungeons.** It keeps a hunter busy while the player leaves.
- **How it's got.** At the living root of the first dungeon that needs it, by lying down in the moulting place there.
- **What to try.** Can a still person be put where the player stands, count on a plate, and draw enemies? Skyrim's plates are reported to answer to a body. This uses only records and a script, so it's the first to try.
- **A player who hasn't got it.** The root is on the only way in, so they can't reach the first plate without it.

### 2. Rootwake (new)

- **What it does.** The player wakes a root they can see. It uncurls, reaches or draws back to its other shape. Waking it again undoes it.
- **Lore.** The Hist moves its own roots, and tribes train living root into houses.
- **Limits.** Only roots with green tips. Three awake at once, and waking a fourth lets the first go back to sleep.
- **Five uses.** (1) A root reaches across a gap. (2) A root holds a gate up while it's awake. (3) A root lifts a sluice, but its place in the three is needed elsewhere. (4) One lets go of a stone it was holding. (5) The player crosses on a root that has to be let go before the next can wake, so they must stop halfway on something else.
- **Outside dungeons.** Short ways through the deep swamp, and a root that trips whoever stands on it.
- **How it's got.** From a root cavern under one of the old xanmeers.
- **What to try.** Can a model of ours play a growing movement and be firm to stand on afterwards (trial T8)? Can the power tell which root it hit? If the movement can't be made, a root that's one shape and then another behind a burst of leaves will do.
- **A player who hasn't got it.** As above. The root at the door is a sleeping one, and the root beside it teaches.

### 3. Carry the Charge (a change to Storm Skin)

- **What it does.** The player takes the lightning out of one thing and can put it into another.
- **Lore.** Wamasu carry it in their blood, their eggs pulse with it and their bones hold it.
- **Limits.** One charge. It hurts a little every second it's held, and goes at once in water, hitting everyone in it, the player too.
- **Five uses.** (1) Take the charge from a floor to cross it. (2) Bring it to a bronze door. (3) The dry way from one to the other is longer than the player's health allows, so they need a place to set it down. (4) Drop it in the pool on purpose. (5) Three doors and one charge, where each door gives it back only as it shuts.
- **Outside dungeons.** Take the lightning out of a wamasu's next strike and give it back.
- **How it's got.** At Stormhold's Hist it's a second gift beside Storm Skin, which stays as it is. The dungeon that needs it has its own root as well.
- **What to try.** Can a power aimed at a crystal switch it off and mark the player as holding it? That's a script on an object. The hurt over time is an ordinary effect.
- **A player who hasn't got it.** The first floor inside is live, and the root is on the near side of it.

### 4. Sap Memory (new)

- **What it does.** Near old sap, the player sees for a few seconds what it saw. People and doors stand where they once did.
- **Lore.** Memory is what the Hist keeps, and sap carries it.
- **Limits.** Only near amber set in a wall. The present doesn't stop, so whatever is in the hall still kills. The seen things can't be touched.
- **Five uses.** (1) A safe path over a trapped floor. (2) The order in which priests lit the lamps. (3) Which of two levers a dying man pulled. (4) Two pieces of amber that saw the same moment from two sides. (5) A guard's walk two centuries ago that shows where the ambush now waits.
- **Outside dungeons.** Quests, and small stories told at old places.
- **How it's got.** From a tree-minder's rite, or at the amber in the dungeon itself.
- **What to try.** Can a set of pale people and furniture be switched on for a few seconds, walk their way and be switched off cleanly, also after a reload?
- **A player who hasn't got it.** It needs no guarantee. The amber can do it by itself when touched, which makes the power a convenience. That's also an argument against making it one.

### 5. Beast's Eyes (new)

- **What it does.** The player sits down and sends their will into one small animal, and walks as it.
- **Lore.** The Hist can call creatures and speak through living things. That a person can is ours.
- **Limits.** One marked kind of creature. The player's own body stays where it is and can be killed.
- **Five uses.** (1) Go through a grate. (2) Stand the frog on the small plate. (3) See the far side of a wheel. (4) Bring something back in its mouth. (5) Hide the body well first, because the hall isn't empty.
- **Outside dungeons.** Scouting.
- **How it's got.** From a beast-tending tribe's Hist.
- **What to try.** Can the camera and the controls be given to another creature and given back? This is the riskiest of the eight and probably needs a plugin.
- **A player who hasn't got it.** The creature waits at the entrance root.

### 6. Hold the Water (a change to Walk the Water)

- **What it does.** The player makes a pool, a fall or a stream stand still.
- **Lore.** The An-Xileel kept the water out of Ixtaxh by magic, long ago.
- **Limits.** Marked waters. One at a time, for ten seconds, and it comes back harder.
- **Five uses.** (1) Walk behind a fall. (2) Stop a wheel. (3) Hold the stream while a bowl leaks. (4) Hold back a flooding room for as long as the next door takes. (5) Let it go at the right moment, for the push.
- **Outside dungeons.** Few. Rivers and lakes outdoors can't be changed.
- **How it's got.** From a water tribe's Hist.
- **What to try.** Can a moving water surface be stopped partway and started again, with the swimmer in it? It rests on the water trial (T5).
- **A player who hasn't got it.** The root is behind the first fall, on the only path, which stands still while they learn it.

### 7. Call the Staked (new)

- **What it does.** The player wakes one of the dead for as long as it takes to do again the last job it had.
- **Lore.** Hist-branch staves call spirits, and grave-singers bind the dead with stakes.
- **Limits.** Only bodies with a stake. They do their own job and no other, and they're not friendly when it's done.
- **Five uses.** (1) A porter lifts a bar. (2) A lamplighter goes round his lamps, and it's the order that matters. (3) A gatekeeper won't open while an enemy is in sight. (4) Two rowers must be called together. (5) A guard's job was to kill intruders.
- **Outside dungeons.** The dead at an old battle say one thing each.
- **How it's got.** From grave-singers, after laying their own dead.
- **What to try.** Can a body stand up, walk to a spot, use a thing and lie down again? People do this in Skyrim by their daily tasks. A dead one doing it is the question.
- **A player who hasn't got it.** The first of the dead lies across the threshold.

### 8. Slip the Scent (new)

- **What it does.** The player takes on the scent and look of whoever's token they touch, to old guardians only.
- **Lore.** An Argonian's look comes from the will of their own Hist, so guardians of an old tribe would know their own.
- **Limits.** Lost when the player strikes, runs or swims. It fools guardians and beasts, and no living person.
- **Five uses.** (1) Statues let the priest by. (2) A door opens to a victim that wouldn't to a priest. (3) Change at the token halfway along. (4) Water between the token and the guard washes it off. (5) A hall with two kinds of guardian, each the other's enemy.
- **Outside dungeons.** Passing a beast's lair.
- **How it's got.** From a tribe of hunters.
- **What to try.** Can guardians be told to be friendly while an effect is on the player, and stop at once when it ends?
- **A player who hasn't got it.** A mask in the dungeon does the same work, so the power is hardly needed.

## The three compared

| | (a) None | (b) The seventeen | (c) Made for puzzles |
|---|---|---|---|
| **Good for small dungeons** | Fair | Poor | Best |
| **Good for major dungeons** | Best | Poor | Good, beside a found thing |
| **Can be tried again at once** | Yes | No | Yes, if the short recharge works |
| **Every player has it when needed** | Yes | No | Yes, if the dungeon gives it |
| **Feels like Black Marsh** | Depends on each place | Yes | Yes |
| **New work before the first dungeon** | None beyond Part 1 | A second, shorter form of each | One trial for each power, and its look and sound |
| **Can it go wrong late** | Hardly | Often | Somewhat |

## How the game makes sure of it

A dungeon that needs a power gives it. There's a living root just inside, on the only way in, before the first thing that needs the power. A player who has it already walks by. One who hasn't can't miss it. It isn't a lesson: the root gives the power and the next room can kill.

That has three effects.

- No dungeon has to be done before another, so the world stays open.
- No player is told to go away and come back.
- It still holds after the main quest. Two of its endings take communion away from the player. A dungeon that needs a power would then have nothing to give it. **This has to be settled in the story.** The simplest answer is that these few powers belong to the place's root and aren't communion with the Hist of a city, so they stay. The other is that such dungeons are given a carried thing in their place, which would mean building them twice.

## Recommendation

**Take four, and use them in a minority of dungeons.** They are Shed Skin, Rootwake, Carry the Charge and Sap Memory. Three are new and one is a change.

- **Why these.** Each asks a different question: where am I needed twice, what should be held up, how do I get it there, and what happened here. Each combines with water, weights, light and the dead in Part 1. None is another game's power.
- **How often.** About a third of the small puzzle-box dungeons, each about one power and one mechanic. Among the major ones, no more than two or three, where the power is a second voice beside the thing found there. Never in Dark Souls style levels or the plain Skyrim style places.
- **In what order.** Shed Skin alone first, in one small dungeon. If its trial fails or it isn't fun, stop there and use (a) everywhere. Carry the Charge second. Rootwake waits until one growing root has been seen moving. Sap Memory can start as amber that anyone can touch and become a power only if that proves too slow.
- **What to leave.** Beast's Eyes costs the most. Hold the Water waits for the water trial. Call the Staked and Slip the Scent are better as things found in one dungeon, and they're in Part 3 in that form.
- **The seventeen.** Leave them as they are.

## The honest case against

- **It may not be needed.** The two games the owner praised most for this used found things. Part 3 has 28 of them, and most need less work.
- **Four powers can make dungeons alike.** Once a player has Shed Skin, every plate looks like the same question. In (a), each dungeon starts fresh.
- **The button is shared.** The seventeen are on it too. A player who keeps Healing Sap ready for fights must open the menu at each plate. That's the iron boots again, in a small way. A key of its own would cure it and would need a plugin.
- **Shed Skin does a summoned creature's job.** A mage with a familiar can hold a plate already. That's fine for the player, but it makes the power feel smaller.
- **It ties dungeons to the story's endings**, as above.
- **Everything it needs is untried.** If two of the four fail, the dungeons designed on them have to be designed again. So no dungeon should be drawn round a power until that power has been seen working in the game.

If the choice had to be made today with no trial, I'd choose (a). The four are worth one trial each because small dungeons gain so much from them.

# What to try first

In this order, because each one opens the most dungeons.

1. A lever that works a gate, a plate and a bridge through the link our builder doesn't write yet.
2. Water that moves between two heights with somebody swimming in it, and after a reload.
3. A creature that goes to a noise, and to a bait.
4. A stone moved along a track that stops where it should.
5. A growing root of our own.
6. A still copy of the player that holds down a plate, with a power that recharges in seconds.
7. A platform that carries the player up.
8. A live pool that hurts everyone in it.
