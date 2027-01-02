# For the next big session: the game work he has ordered

The handover for the next session that works on the game itself. Seven pieces of work, each with what he asked for, what is there today and how it is tried.

## 1. Climbing: running out of stamina means falling

Ordered by the owner on 2026-12-29, in chat, of the proposal below: "Yes I like that as how climbing should work. There is
already a handover file for the next big session agent to work from, so add that climbing change into there, and yes, design on the assumption that we will
implement it that way."

### What he wants

How much stamina a player has decides how far they can climb, as in Breath of the Wild. It applies everywhere in the game.

1. When stamina runs out on a wall, the climber lets go and falls, with the game's own fall damage.
2. Stamina doesn't come back while they are on a wall, moving or still. It comes back when they stand on something.
3. Hanging still goes on costing nothing, so a climber can stop, look and drink a potion.

Nothing is adjusted to the player's level. A wall's height is fixed, and stamina and potions carry a player further up it.

### What the mod does today

FreeClimb 0.5.0, source read at `8a48ffe` ([how it decides](../research/mods/climb-anything.md), [its costs](../research/dungeon-design/puzzle-mechanics.md), section 4).
Moving costs 10 stamina a second, at 100 units a second going up. A grab needs 12 and costs nothing. A leap costs 15, pulling over the top 12, wall running twice as much as
climbing. At nothing the climber is held on the wall ("resting until stamina recovers", `src/Core.h:637-642`) and goes on at 12. There is no setting for falling. The ini
can raise the cost of hanging, but at nothing it still holds the climber.

### The change

A version of our own, from the same source. The code is GPL-3.0-only, so ours is published under it. Its animations have their own terms and stay in the player's own download.

- `Core.h:637`: at nothing, release with a physical fall in place of the rest.
- No stamina gained while attached. Whether the game gives any back on a wall today has not been tried, and DS Movement & Stamina Regen changes the rate. Measure first.
- **No catching the wall again in the same fall** after running out. The mod lets a falling player grab, and stamina may come back in the air. A new grab waits until they have stood on something.
- **The last pull over a ledge is never refused** to somebody who reached it with a little stamina left.
- **Wall running mustn't beat climbing.** By the mod's own figures it goes up at 379 units a second for 20 stamina, against 100 units for 10, so the same stamina takes a runner nearly twice as high. Read what our installed `FreeClimb.ini` has for `WallRunEnabled`, and either turn it off or make it cost about four times as much as climbing. The heights in the dungeon guide depend on it.
- The low stamina warning (at 20) stays, and its words change: it says "rest on the wall" now.

### Tried in the game before it is called done

1. A 100-stamina character on a tall wall: the height at which they fall, beside the arithmetic (about 12 m with the pull over the top; 200 stamina, about 27 m).
2. A rest on a ledge in the middle gives the stamina back.
3. A stamina potion drunk on the wall. How much each strength gives in our game, and over how long: Apothecary changes the game's own, and its records haven't been read for this. Magic Expanded's two spells (Fortify Stamina 35 and 70 for 60 seconds) cast before a climb: does the stamina they add carry the climber further, and what happens when the spell ends on the wall?
4. Running out with a corner, an overhang and a leap in hand; no grab again in the fall.
5. Indoors as well as out. No climb has been tried in an interior.
6. Saving and loading on a wall.

### What it touches

- Places and quests that ask for a climb are read again for height: any climb that a quest leans on is no higher between ledges than its danger band allows ([dungeon-design](../design/dungeon-design.md), section 1), or has another way. Known: Fort Gysilla's curtain wall and the council house's stilts (Thieves' line), the hull and
  the summit cairn (Pirates' line), the curtain wall by night (Chainbreakers' line).
- `docs/controls.md`, the help text and `docs/research/skyrim/minor-place-promises.md`, section 5.
- [dungeon-design](../design/dungeon-design.md), section 10, is written for the new way already, with a height for the player of each danger band ([danger](../design/danger.md)). When the real heights are measured, correct `climb_m` in `tools/newworld/bands.py` and write both pages again.

## 2. Boss creatures: Precision's hits on every one we choose

Ordered by the owner on 2026-12-30, in chat: "for whatever ones we choose (including the hydra), we will need to check if Precision combat already applies to them, and make it apply to them if it doesn't ... We shouldn't *over* do this though, e.g. they can still have area attacks if authored to do so."

### What he wants

1. Every creature used as a boss or miniboss hurts the player with a bite, claw, tail or blow only where that part of its body really reaches.
2. Attacks authored to cover an area (breath, a stamp, a wave, a burst of venom) stay as they are.

### What is there today

Our own file for Precision, `SKSE/Plugins/Precision/Precision_Argonia.toml`, is written from `newworld/sources/precision/blocks.json` by `tools/newworld/precision.py`. It has 21 blocks, one for each kind of body. Precision picks a block by the body part data
of the creature's race and by the name of the attack. An attack that no block names falls back on the game's own way of hitting (the tool's docstring gives the source). `measured.json` holds only creatures that are **placed in the world**, so one used only by a quest or a dungeon has not been looked at.

| Creature | Read from `measured.json` and `blocks.json`, 2026-12-30 |
|---|---|
| Hydra (`hydra-skinwalker`, main quest 18: four phases and the severed heads) | **Not there.** Its meshes, sounds and one script are on the build machine and its plugin, `Hydra.esp`, was not found there on 2026-12-30 ([measured](../research/dungeon-design/v2/skyrim-measured.md), section 7), though main quest 18 cites its records. The whole disk was searched the same day: the plugin and its archive are gone, and only the loose files are left, with no behaviour file among them. So download the mod again first (Nexus 63082, version 1.4, row `hydra-skinwalker` in `mods/dependencies.json`), as main quest 18 needs its records too, then measure its race, attacks and skeletons. Its skeleton lies in a folder of the frostbite spider's name and the severed head's in one of the chaurus's. Do this one first |
| Kraken; kraken and leviathan young | their bodies have a block (`spider`; `fish`) |
| Crocodiles, wamasu, miregaunts, rootworm, giant snake, leeches, snails, lamia, swamp leviathan | their bodies have a block |
| Anything taken from a mod we do not hold yet (plesiosaurs, for instance) | not measured until the mod is in |

Having a block is not proof that it fits. Several creatures share one, and a boss is often made bigger. Section 7 of the same page gives each big creature's size, attack names, blow and stored reach, 81 of them. Some reaches are far too short for the body: the Leviathan is 19 m long with a reach of 0.9 m and a blow of 5, copied from the slaughterfish. For each boss set the race's reach and blow by hand, and try from how far off it starts an attack.

### The work

1. Take the list of bosses from the dungeon designs he has signed off, with the hydra. Do not do creatures nobody has chosen.
2. Measure each one's race, attack names and skeleton. `precision measure` reads placed kinds, so give it a way to take named quest and dungeon creatures as well.
3. For each attack, say whether it is a blow of the body or an area attack. Give the blows their bones in a block. Leave area attacks out and list them in the block's `about`, so that nobody adds them later as a gap.
4. Where a boss shares body part data with an ordinary creature and needs other bones, give it its own copy of the data, as the giant snake has.
5. Where a boss's level is a multiple of the player's (many are, in the same section), give it a fixed one from its danger band ([0035](../decisions/0035-nothing-is-levelled-against-the-player.md)).
6. `precision write`, then `precision check`.

### Tried in the game before it is called done

1. For each boss, stand just outside the reach of each bite, claw and tail blow, then just inside it. Only the second hurts.
2. The same at the size the boss is used at.
3. For the hydra, every phase and a severed head, each head's bite by itself.
4. Each area attack still hurts everybody in its area.
5. The player's own blade lands on the parts of the body it touches, the hydra's necks included.

## 3. Bosses in several stages

Ordered by the owner on 2026-12-30, in chat: "For the most major dungeons (including a selection that we could use in the main quest - I'm going to do some work on it) they should be proper multistage boss fights. I am sure these exist in mods."

### What he wants

The boss of each major dungeon, and the big fights of the main quest, go through several stages, each fought in a different way ([dungeon-design](../design/dungeon-design.md), section 9, "Bosses in stages").

### What is there today

The hydra of main quest 18 is designed as four actors, each switched on as the last one dies. Nothing of the kind has been seen working in our game. Mods and ways of building, with what goes wrong in each: [bosses](../research/dungeon-design/v2/bosses.md), section 3.4.

### The work

1. **Make the two blocks once:** a second actor brought in as the first dies, with something to cover the change; and one actor who gains an attack at half health. Use the quest form's own words for it if they reach, and add to them if they don't.
2. When Hydra is downloaded again (section 2), read how it changes from one stage to the next.
3. Open Vigilant and Unslaad and read how their bosses are made, before anybody says what they do. Study only, unless their terms allow more.
4. **Cover that breaks in a fight.** Each major boss's room is used on purpose in its fight, and some of what's in it is knocked down ([dungeon-design](../design/dungeon-design.md), "Using the room"). Skyrim has breakable columns to start from: `DweDesColumn01Intact` and `CaveGBoulderDes01Intact`, health 100, in Dawnguard and Dragonborn ([measured](../research/dungeon-design/v2/skyrim-measured.md)). Prove one: a boss's blow breaks it, an arrow and a spell stop at it until then, and people and beasts walk round it while it stands and through where it was afterwards.
5. Then the bosses of the designs he has signed off.

### Tried in the game before it is called done

1. Each stage begins once, and only once.
2. One enormous blow in the first stage doesn't skip the second or leave a boss that can't die.
3. A save made and loaded in every stage, and in the middle of each change.
4. The player dies in the last stage and loads a save from before the fight: everything is back as it was, the room too.
5. The player leaves the room, or is thrown out of it, in each stage. What's broken stays broken in the stage they left, and is whole again only in a save from before the fight.
6. The player stands on, behind and under each piece of cover for a minute, in each stage: the boss still has something to do about it.
7. The boss's health bar shows each stage's own health.
8. How long each stage takes, beside the figures in [danger](../design/danger.md), "How long a fight lasts". First measure what one blow of a sword, an arrow and a spell takes off with our combat mods on, because those figures are Skyrim's own. What's found is corrected in `newworld/sources/danger/bands.json`.

## 4. Main quest 5 becomes The House of the Eye: a new quest, a new dungeon and a new island

Ordered by the owner on 2027-01-01 (issue #169, his words whole there and in [owner-rulings](../owner-rulings.md)): "Don't implement any of this in the game yet, but do everything else for it." Everything is written, designed and played on paper. Nothing of it is in the game.

### What he wants

He plays the whole of it from his own save: Nesh-Deeka sends him by boat to Truowa. He asks round the town and is told that he's crazy, and to look for Nedhiel in the Half-Stair in the evening. Three drinks and a hard word later she walks down to her boat and takes him to the island. He goes down through Xal-Bok, finds out what the Eye is and what guards it, and tells Nesh-Deeka. That leads into main quest 6.

### What to work from

| What | Where |
|---|---|
| The places: the island, the dungeon's shell, the monsters in the lake, Truowa, the boat home | [owed-place](../../newworld/proposals/issue-169/owed-place.md) |
| The quest: taking the old one out, the new blocks, building it, **mending his save** with its trials | [owed-quest](../../newworld/proposals/issue-169/owed-quest.md) |
| The dungeon: every room, puzzle, enemy and prize, what has to be made and what has to be tried | [its design](../../newworld/proposals/issue-169/paper/xalbok/design.md), with its page in the Atlas |
| The quest's record | `newworld/story/quests/main/mn05.yaml` |
| The new blocks | [blocks](../design/blocks.md), "Designed, not built" |

Each of the first two is read whole before the work starts. They give the steps, the files and the checks.

### The order

1. **Read his save** and write down where he is in the story (owed-quest, 1). Nothing is changed first.
2. **Try the risky things, on test pieces.** For the dungeon, in this order (owed-place, 2, has each one's plainer version): the smooth lining that can't be climbed, with somebody climbing at it; the lever block in our own builder, and how fast its gate falls; the water, the serpent, the far doors and the raft switched to another height beside the player, with a save half way, a body and a dropped thing lying in him, and a companion and an enemy walking into him afterwards; a far door's slab and the bar inside that's swum into; Recall to a Mark that's now inside his wood; Step Through Shadows and telekinesis at a grille that's one solid sheet; Levitate under the yard's low roof with the wamasu below; a fall of 25 metres into 3 metres of water; Argonian bones with a bow; the wamasu leaving a fight for its hole and coming back; its turning blows, and its shock in the wet; the leeches following somebody out of the water and back in; a snake staying on top of its root. For the lake, how far off a crocodile and a leviathan notice a swimmer. For the save, trials 1 and 2 of [save-carry](../design/save-carry.md). Each has a plainer version in the design, "Can we build it?", and the dungeon works with every one of them. **The lining has to work in one of its three forms. If people can climb all three, Xal-Bok isn't begun until that's cured.**
3. **Truowa, the whole town.** Ordered by the owner on 2027-01-01: "I will want to build Truowa in the next session too, there's a codex agent working on a kit for it now". It isn't built, and the quest can't be played without it. Ask `python3 -m tools.newworld.which_kit truowa` first: the kits stilt-reed and floating are being made in Codex, and a kit under 95 is brought to 95 as the town is built. It's built by the skill `place-system` from its record. What the quest needs of it is in owed-place, 4, and comes first, so that the quest isn't held up by the rest of the town.
4. **Xal-Bok** (its kit, xanmeer, is being made in Codex too, with underground and flooded parts) on its island, outside and in, and the travel menu's new name with it. The fifteen things to make (eleven models, three scripts and the lever block) are in owed-place, 2. The rooms are laid to the boxes and heights of `plan.json` beside the design.
5. **The monsters in the lake.**
6. **The six new blocks,** then the new quest, with the old one taken out in the same build. The game file is never made without a main quest 5 in it.
7. **The repair of his save,** tried on copies for every row of its table, then the update of the play machine.
8. **The walk,** in a session that he has asked for: the main way from end to end, then only what the blocks' trials ask for.

### The kits

Ordered by the owner on 2027-01-01: "Next session should pick up the kit work from wherever codex gets to." Codex has two lanes: xanmeer, for Xal-Bok, then stilt-reed and floating, for Truowa. Before anything is built, read where each got to: its row in the register (`python3 -m tools.newworld.place_designs register`), the last commits of its branch and its latest score. Carry on from there, never from the beginning. On 2027-01-02 the newest commit on any branch there was from 19:16 UTC the day before, though each lane is told to push every 20 minutes. So ask the owner whether Codex still holds work that it hasn't pushed, before changing either kit. Give each the pieces that the designs ask for: Xal-Bok's are in its design, "What has to be made"; Truowa's are its record in `newworld/sources/research/places/heartland.json` and owed-place, 4.

### Done when

1. He loads his own save, Nesh-Deeka is at her table in the Runners' Room, and The House of the Eye starts at its beginning. (She had disappeared from his game, so he never finished the old quest or was paid for it: owed-quest, 5.) Nothing of the old quest is active, in his pack or standing about in Helstrom, and he's been paid for nothing twice.
2. He can play from Nesh-Deeka's order to main quest 6 without the console.
3. Nobody can find the name Basket Willow, Keel-Raa or Among Secret Warriors anywhere in the game.

## 4b. Camera shake

Ordered by the owner on 2027-01-02. What it's for is in [the dungeon guide](../design/dungeon-design.md), "When the camera shakes". The starting figures and what has to be tried first are in [the blocks](../design/blocks.md#camera-shake).
Make the one small script with its setting, try each kind once, put the table right, and then use it in Xal-Bok (section 4) and on the big creatures of section 2. The owner judges how strong each should feel.

## 5. Lines that no longer say how long ago something was

Ordered by the owner on 2027-01-01 (issue #169): the player can arrive at any time, so nobody says "a month ago" or "last week". The words are changed in the sources. The ones that are already in the game are in [times-owed](../../newworld/proposals/issue-169/times-owed.md), old words beside new. They go in with the same build as section 4: the quest lines with the quests, and the talk of the towns by an edit of each line named there. A line with a recorded voice needs its voice made again. `tools/argonia_world/times_ago.py` finds any new one.

## 6. Main quest dungeons are sealed until the main quest sends the player

Ordered by the owner on 2027-01-02: "Xal-Bok should also be sealed if you try to go there outside the main quest. Same for all main quest dungeons." How it's done is in [the dungeon guide](../design/dungeon-design.md), "The player can come at any time, with anything".

- **Xal-Bok** is written that way in its design and in main quest 5, and is built that way with section 4.
- **Already built and open today:** the cellar of Gideon South Watch (main quest 6, `door.mn06.hatch`) and the Wreck of the Pale Harvest (main quest 7). Each needs a seal with a reason that can be seen, opened by the stage that sends the player. Both are edits of the door and the quest, and nothing else in the place changes. Look at his save first: a player who is already past that stage finds it open.
- **Not built yet,** sealed when each is designed: Vicrium's lower galleries (10), Eurydike's tomb and barracks (9), the hold of the Stormwidow (11), Teku-Sul Spire (13, 17 to 19), the vaults of Blackrose Prison (14), Orestheia and the crypt at Kyrenos (15), and the deep halls of Vorannuhl (16). In main quest 10's record the seal still has to be made for the adit and the key. The quests' own words about going in early are put right at the same time.
