# Dark Souls 1 as a set of puzzles: what lies beyond loops and shortcuts

**Overruled (owner, chat, 2026-12-30):** we design on the assumption that the player dies often, with or without a sign beforehand, and plays stretches again from a save. Any rule below that asks for warnings, safe first meetings, or cheap failure is what the sources say, and isn't ours. Three things are ours: how easily a place kills follows its danger band, a trap can always be spotted though it's very hard, and nearly every dungeon ends with a short one-way way out.

Gathered 2026-12-29 for the rewrite of docs/design/dungeon-design.md. Loops, shortcuts, sightlines, verticality and trap tells are already in docs/research/dungeon-design/dark-souls.md and are not repeated here.

**Quote marks.** [raw] = the words are in a page I downloaded and read in full. [tool] = the words came back from the fetch tool's reader, which quotes short passages; check before printing. [snippet] = seen only in a search summary, page not read. "Rule we could use" lines are my reading, not a quotation. Room facts come mostly from the Dark Souls wikidot wiki (fan-written, so room facts, not design intent).

**What the repo already says.** dark-souls.md (sections 6, 8, 10) covers foes placed as lessons, risk beside reward and trap tells; this file only adds the puzzle reading. Edit docs/design/dungeon-design.md, section 6 "Foes, traps and light", and add one new section to it; no new design file.

## 1. The encounter as a puzzle

An encounter is a question the room asks, plus the means to answer it that are already lying in the room. The best worked example I found is Ario Barzan's walk of the Undead Burg, written to criticise Dark Souls 2's DLC [raw, https://gamedeveloper.com/design/the-lay-of-the-land-a-critical-look-at-dark-souls-2-s-dlc-part-1]. He calls the Burg "a full-bodied microcosm of Dark Souls iterative, site-specific enemy placement" and lays it out as seven steps. In each one a single variable changes:

| Step | Setup | New variable | Answers |
|---|---|---|---|
| I | Two sword undead in a small space | The basic enemy, alone | Fight it |
| II | One undead with his back to a drop throws firebombs; another stands inside a doorway | Two threats, different kinds | "Going after one target with tunnel vision exposes the player's back to the other" |
| III | Open square, two melee, a crossbow archer up high, a third behind a palisade | Open ground v cover | Advance and take darts; or retreat to the cramped spot before the square |
| IV | Narrow bridge, firebombers on unreachable heights, axemen beyond, a knight enters from a side door seconds later | Time pressure on a chokepoint | Bow the throwers, or time the crossing; kill one axeman before there are three |
| V | Firebomber behind, two advancers in front, stairs with little side room, a ladder to a roof | Same parts, new arrangement | Rush past to the thrower, or fight on the stairs, or take the roof (and meet the bridge thrower) |
| VI | Two knights below a stair, a slow spear knight, an archer on a turret | An enemy placed to punish loitering | Climb the turret first: "the encounters have been prodding the player all along to be thorough in their surveys" |
| VII | A knight pushes a barrel | (Barzan's own verdict: weak) | "The barrel offers no particularly useful lesson or satisfaction" |

Barzan also notes the visible threats: "It's important to note that the grunts and armored undead are visible prior to crossing the bridge. This is not a middle-fingering trap." [raw]

The Level Design Book's Undead Burg study reaches the same place from the other side [tool, https://book.leveldesignbook.com/studies/sp/undead-burg]: "enemies act as breadcrumbs", and hanging enemies "are left exposed to imply that ambushes are "fair" if you're smart enough."

**The named puzzle-enemies, with question and answers (room facts from wikidot [raw]).**

| Encounter | The question | Answers on offer | How you find out |
|---|---|---|---|
| Catacombs skeletons and necromancers (the-catacombs) | Why do they stand up again? | Divine weapon kills them for good; kill the necromancer (six of them, at least six skeletons each) by a "suicide run" past the skeletons; kick skeletons off ledges (not permanent while the necromancer lives); bow the necromancer from the door | They get up the moment you kill them; the necromancer is in the room, in view |
| New Londo ghosts (new-londo-ruins) | You cannot hit them | Be cursed (Transient Curse) to hit them, or Divine/ghost weapons; lure them out one at a time; run past; "Ghosts can be engaged when Cursed" | Your weapon passes through; curse is a visible status with a timer |
| Anor Londo archers (anor-londo) | Two greatbow knights cover a ramp | Bow from the sheltered mid-ramp pillar; sprint the left one first (the pillar shields you from the right); Ring of Fog; roll under arrows; make them walk off the "tiny ledges"; Force miracle | Arrows hit from two sides; the pillar is the only cover and sits in plain view |
| Capra Demon (capra-demon) | A fog-gate room with a demon and two dogs, little room | Kill the dogs first (one in the far-right nook); run up the stairs so the dogs queue; jump off the stairs when he follows; or throw firebombs over the wall from outside the fog | Dies fast; the stairs are the one feature in the room. Critic's view: "A lot of people die right there, few people figure it out beforehand, it's like a kaizo block." [tool, https://critpoints.net/2016/06/08/joseph-anderson-on-dark-souls/, Celia Wagar replying to Joseph Anderson's video] |
| Sen's Fortress snakes (sen-s-fortress) | Fierce guards with traps all around them | Lure two Serpent Soldiers in line and step on the floor plate so arrows hit their backs; lure the boulder onto the mimic | The trap is visible: Waragai, the trap designer, "we almost tried hard to make them obvious and create things that screamed" [tool, Design Works fan translation] |
| Havel (havel-the-rock) | A tank in a tower with a stone ring | The wiki lists fourteen strategies, among them parry-riposte, an Alluring Skull thrown at a door hinge, the Dragon Head Stone from out of his reach, and the fact that he is "not technically able to leave the tower" (leash point) | He barely moves toward you; the tower is the clue |
| Silver Knights (silver-knight) | Same body, three weapons | Slow stab "identified by the Knight holding his shield over his sword hand"; shield bash drains stamina | The tell is a posed animation |
| Pinwheel (pinwheel) | Three masked copies | "Any damage is enough to dispell" clones, so bow them or burst the real one; "Pinwheel barely has more health than the enemies you fought through to get to him" | The statues in the Catacombs carry his shape, and he is a necromancer, the room's own type |
| Bed of Chaos (bed-of-chaos) | A boss with no health bar to chip | Destroy two roots, drop into the hole, hit the core. "This fight works purely in phases, rather than incremental damage"; roots stay dead after you die | Nothing tells you; the floor falls in; Miyazaki: "my greatest regret is the Bed of Chaos" [tool] |

**Positions, not stats, make the difficulty.** Josh Bycer: Souls enemies are hard "due to their behavior testing the player", not "abstracted elements (health, damage, defense)" [raw, https://www.gamedeveloper.com/design/the-design-lessons-designers-fail-to-learn-from-dark-souls]. He adds the line that matters for gank rooms: "You're never going to be put into an arena section fighting 5+ enemies at once." Robert Boyd: skeletons "that won't stay dead, ghosts that could only be hurt under specific conditions, undead soldiers with a variety of weapons" were all met "in the first hour or two" [raw, https://gamedeveloper.com/design/9-things-we-can-learn-about-game-design-from-dark-souls].

**Rule we could use.** Write every enemy group on the sheet as "question, two or more answers, and where the player first sees the cue"; at least one answer must be a thing already in the room (a stair, a ledge, a doorway, a trap, a pillar); change one variable per step along a route.

## 2. Learning by failing

- **What makes a death informative.** Miyazaki: "When players are killed, and they can understand why they were killed in an instance, and it feels justified"; "there is a learning curve and a feedback loop that the players are able to extract from" [tool, https://gameinformer.com/interview/2024/06/24/from-softwares-hidetaka-miyazaki-discusses-the-studios-approach-to-difficulty]. Barzan's test of fairness is a visible threat plus a usable answer, not the absence of a surprise.
- **Fair v unfair, by cases.** Fair: Capra's dogs are visible and the stairs exist (though see the "kaizo block" criticism). Unfair by the critics' own word: the barrel knight at the end of the Burg (Barzan: "There is no other place in the game that locks the player into certain harm if they take an evasive approach") and the Bed of Chaos.
- **What persists.** Shortcuts, opened doors, killed non-respawning enemies, destroyed Bed of Chaos roots, a lowered drain, flags. What resets: most enemies and (per the wiki) traps "are reset, including the boulders, when you die or when you load the game. They won't reset if you rest at a bonfire." One commenter says the Fortress traps "don't actually reset when you die or leave" [tool]; the two disagree, so measure before copying.
- **How long the run back is.** Dan Felder argues the long run is the lesson, not the cost: bonfire before the boss means the player "barely survived" the level and never masters it; with the Dark Souls layout "That area you barely survived the first time, you now have to master" [raw, https://danfelder.net/2017/12/31/designing-for-mastery-the-case-for-annoying-checkpoints/]. His rider: a long run only works if it is hard; Hollow Knight's easy ones "create genuine tedium". Bycer disagrees at the other end: "The player should not have to repeat 10-15 minutes of progress each time they want to fight a boss who can easily kill them while they're learning the fight" [raw]. Both are about the same number; ours is a run of a few minutes with one new thing in it.
- **Knowledge as the key.** The knowledge-only doors I found in the wiki pages read are illusory walls (Catacombs second bonfire; Sif's cell in Darkroot, found by following an illusory Alvina) and invisible paths (Crystal Cave, below). A general "knowledge gate" definition in the design literature: "a door that isn't technically locked" but cannot be opened without understanding [snippet, https://dev.to/nickkeepkind/the-design-of-trust-or-how-a-game-designer-manipulates--mnp, whose own fetched text only gives the failure edges: "Cryptic for cryptic's sake"; "The line between 'intriguing challenge' and 'I've no clue what to do next' is razor thin"].
- **Free quicksaves.** The evidence says quicksaves empty failure unless something else carries weight.

| Source | Finding |
|---|---|
| Game Developer, "Quicksaves Versus Sense Of Urgency" [tool] | "messing up doesn't matter for longer than five seconds, and important decisions can be trivially reversed"; Mount&Blade stays tense because consequences persist |
| Boyd on Dark Souls [raw] | "Death doesn't matter since you can just reload" is the thing Souls avoids; items are kept on death so a suicide run for loot is a legitimate play |
| Shadow Gambit [tool, gamedeveloper.com/design/how-shadow-gambit...] | Designed for save-scumming on purpose: enemies "counter player powers" so one tactic does not repeat, and "a wide enough variety of encounters" discourages cheesing |
| KCD save system [snippet, pcgamer.com] | Removing reloads "forces tough, character-defining choices" and amplifies consequences, but returning to a prior save can feel punishing |

**Rule we could use.** Do not try to stop reloads; make a reload not undo what the player learned (their own knowledge, opened shortcuts, killed uniques, lit lamps, an enemy's tell they have now seen), and make the question change shape enough on each attempt (enemy counters, a second route) that repeating one answer is not enough. Keep any "fail forward" state the dungeon holds (a lowered drain, a dead root) in saved flags the room reads when the player re-enters.

## 3. Resource attrition as a puzzle

- Felder's logic (raw above): damage taken on the way to the boss costs the potions you need at the boss, so the run is a budget.
- Blighttown: the wiki gives the price list. "Keep moving"; Purple Moss for poison, Blooming Purple Moss for toxic; Rusted Iron Ring for the swamp; a Dung Pie "to inflict Toxic on yourself" first because it "does not override" the sniper's dart effect; and the only shortcut is a wooden elevator up from the poison lake [raw, darksouls.wikidot.com/blighttown]. Miyazaki on how it was built: "we began with large features like the water wheel elevator" [tool].
- New Londo: the tool is Transient Curse, the risk is running out ("It is not a good situation where the effect runs out when you are in the middle of the room with a squad of ghosts"), and ghosts "occasionally drop" more. There is no bonfire in the area, and Ingward at the top cures curse [raw].
- The Duke's Archives first visit: you cannot win; the fight is "a death required to progress", and the wiki suggests a Ring of Sacrifice so you lose nothing; you respawn in a prison with its own bonfire [raw].
- Dark Souls 2's version of attrition was de-spawning: enemies "only spawn a fixed number of times before vanishing for good", read by the author as "a stronger sense of linearity coupled to even greater anxiety about throwing your play-through off the rails" [tool, https://time.com/43575/dark-souls-2-de-spawns/].

**Rule we could use.** A dungeon has a "bill" on the sheet: what a clean run costs in health items, what a bad one costs, the cheapest counter in the dungeon (a moss, an item, a lamp), and where that counter lies. Place the counter before the first need for it.

## 4. The level as one argument

Each area states an idea, teaches it in steps, combines it, then tests it. Machine state is what stays changed.

| Area | Idea | Steps | Twist | Machine state |
|---|---|---|---|---|
| Sen's Fortress [raw] | Traps can be used, not just survived | Floor-plate arrows near two snakes; pendulum bridges one pair at a time, then "in pairs"; boulders you wait out, then follow, then fill a pit with | The mimic (first one in the game, after "instantly opening most chests" [snippet, PC Gamer]); the boulder lever turns the boulders around | Traps reset on death/load; cages and lever persist; Big Hat Logan's wall breaks by redirecting the boulders |
| Catacombs / Tomb of the Giants | Light and the right weapon decide who dies | Skeletons need Divine; necromancers stand them up again; Tomb is black, lava the only light | Bonewheels arrive in numbers in poor sight; Pinwheel is the same trick as the room | Necromancers and skeletons stay down when dealt with; boss gives the way onward |
| New Londo | Curse is a key | Ghosts hit only while cursed; Ingward cures it; Key to the Seal needs the Lordvessel | Lever drains the water, opening a lower floor with Darkwraiths at the lift | Drained water (permanent), lifts working, opened lower level |
| Anor Londo [raw + Design Works] | A reward that turns out to be a test | Gargoyles at the stair; Sentinel pair lured one by one; two greatbow archers on the ramp; rafters over the Painting Guardians | The lever that turns the bridge; the sun is "an illusion" [tool, Den of Geek]; Miyazaki wanted players "to walk in places that you wouldn't normally walk, such as the buttresses" | Bridge turned; lord's chamber lit later |
| Duke's Archives [raw] | You cannot win yet | Library with archers and a channeler (stand behind him; he "will stand there and do nothing as long as you are behind him"); first Seath fight unwinnable | Death puts you in the prison tower with a key cell (Big Hat Logan) | Prison bonfire, cell key, Logan freed, shortcut lever |
| Painted World [raw] | A one-way place with its own exit | Enter by Peculiar Doll; Annex key; basement wheel opens the way to the boss; "you are unable to leave normally" | The courtyard: Phalanxes appear from a statue; Skeleton Wheels in the dark well | Wheel turned; you "cannot warp back" |
| Crystal Cave [raw] | Trust a hint that is not drawn | Falling snowflakes mark invisible bridges; hitting one with a halberd gives "a distinctive noise, and some of it breaks off"; Prism Stones or arrows leave marks | Fourth invisible path is the way out | Paths do not change |
| Darkroot Garden [raw] | Hunters in a forest | Hydras, Stone Knights, an illusory wall to Sif | Sif in a barrier behind an illusory wall (DLC) | Rewards for the Forest Hunters |

**Rule we could use.** For each dungeon, write one sentence for the idea; list its steps in order with one new variable each; choose one step whose answer contradicts a habit built earlier; list the machine state the player leaves changed and say which flag holds it.

## 5. Bosses as exams of their level

| Boss | What it tests | The environmental answer | Source |
|---|---|---|---|
| Taurus Demon | Ledges and a ladder you saw in the approach | The tower roof: lure him down, climb the ladder, plunge from the roof; the bridge has gaps he can knock you through | wikidot taurus-demon [raw] |
| Bell Gargoyles | A roof with edges | Stay near the peak; do not get between the second gargoyle's fire and an edge; kill the first before the second arrives (after he falls below 60%) | wikidot bell-gargoyles [raw]; Barzan on why two bosses work only when "differentiation in enemies' movesets, correspondingly designed arenas, and/or the opponents' numbers" are limited to two [raw] |
| Iron Golem | The Fortress's lessons: do not block, kill the firebomb giant first | Small platform; blocking gets you knocked off; stagger by hitting his legs; do not target-lock | wikidot iron-golem [raw] |
| Sif | A loyal wolf, not a puzzle | Roll through and under; limping at low health ends a fight on a pause | wikidot sif [raw] |
| Gaping Dragon | Depths: poison and the Channeler | Kill the Channeler at the top before the fog; plain arena, "The pillars offer zero protection" | wikidot gaping-dragon [raw] |
| Ceaseless Discharge | A ledge he hangs from; fire at range | Stay close to avoid the cone; stairs to dodge; one tentacle can be shot; "Attack either arm until you see his entire life bar spontaneously turn yellow. He will release the ledge" | wikidot ceaseless-discharge [raw] |
| Seath | The Archives' immortality | First fight is unwinnable; second in the Crystal Cave, with a safe gap in front of him and a crystal he regenerates from | wikidot seath-the-scaleless [raw] |
| Storm King (Demon's Souls) | Whether you have the Storm Ruler or a bow | "it will be impossible to reach the Storm King" in melee without the Storm Ruler | [snippet, pushsquare.com guide; search summary] |
| Yhorm (DS3) | Has the player found the Storm Ruler beside the throne | The sword "does a huge amount of damage to Yhorm, and only Yhorm" | [snippet, fextralife DS3 wiki] |
| Tower Knight (Demon's Souls) | Whether you used the walls | Archers and stairs/railing are the cover; ankles are the target | [snippet, twinfinite/pushsquare] |
| Bed of Chaos | Failure | See section 1 | wikidot [raw], Miyazaki quote [tool] |

Boss design's own line in Bycer: "A boss fight should not just be a normal enemy, but bigger" and "Every fight takes place in an environment that matches the theme of the boss" [raw, https://gamedeveloper.com/design/the-impact-of-dark-souls-on-boss-design]; he disfavours "puzzle bosses" where "you can only do damage when the boss is able to take it, and it can often be confusing as to how to hurt these enemies".

**Rule we could use.** A boss room should contain the thing the approach taught (a ladder, a gap, a lit torch, a lever the player had to pull earlier), and the fight should still be winnable as a straight duel; an environmental answer is a faster or safer one, never the only one, except for a boss the player is told to leave and return to (Seath).

## 6. Knowledge, observation and distrust

- **Item and corpse as bait.** The Catacombs wiki: "collecting these items will usually trigger skeletons" in the stair grottoes; the Burg breadcrumbs (Level Design Book above). The mimic tell is "the chain on the right side of the chest": looped is a chest, straight is a mimic [raw, wikidot mimic]. The game teaches the habit first and breaks it later (PC Gamer on Sen's [snippet]).
- **Messages.** Boyd: "You can read and leave messages for other players offering tips (only using a set vocabulary and syntax...)" [raw]. Miyazaki: "The map and level design are supposed to serve as this guide in a way to help players pick up more information" [tool].
- **Illusory walls.** The wiki puts two in the facts above: the Catacombs bonfire, and Sif's barrier. Stray Demon: you can "hear him walking around underneath you" in the first Asylum arena [raw], which is the best foreshadow in the game and costs nothing.
- **What critics say goes too far.**
  - Bed of Chaos (above) and the Burg's barrel.
  - Capra as "a bit of a gotcha" [tool, Wagar].
  - DS2, Barzan on Shulva: "Ambushes need some sort of noticeable complication in the level geometry to be engaging... otherwise, they risk feeling like what they literally are: the game throwing enemies at you" and its soldiers, "close to all enemies are mobile, nearly-unflinching iron walls" [raw]. The Forest of Fallen Giants has a defender, who argues "using one's terrain is an effective way to frustrate the efforts of enemies with ranged weapons" [tool, goombastomp]; others say DS2 "places enemies around corners, above the player, or behind objects" and "Scholar of the First Sin" re-did the placement [snippet, search summary of power-up gaming and steam threads].
  - Obscurity: "The border between 'brilliantly hidden' and 'impossible without a guide' sometimes blurs." [tool, dev.to]

**Rule we could use.** Allow one trick per kind per dungeon and signal it from a place the player has already been (a sound, a pose, a body); never place an ambush where the geometry gives the player no choice; never place a hidden thing on the only path.

## 7. NPCs, allies and enemies as moving parts

| Moving part | Fact | Source |
|---|---|---|
| Paladin Leeroy (Catacombs) | Summon sign on a cliff over the Bonewheel pit; "can single-handedly clear the cavern floor of Bonewheels" | wikidot the-catacombs [raw] |
| Big Hat Logan | Cell behind a Serpent Soldier leaning on a wall that the boulder machine breaks; later a cell in the Archives tower needing a key found behind removable bookshelves; killing Seath first teleports him | wikidot big-hat-logan [raw] |
| Siegmeyer | Appears at the Sen's Fortress gate; in Lost Izalith he "rushes down the hole to kill the Chaos Eaters"; killing all four first "won't be able to complete his storyline" | wikidot siegmeyer-of-catarina [raw] |
| Merchants | A helpful merchant is placed halfway into the level for explorers (Level Design Book [tool]) | |
| Enemies hurting each other | "enemies will attack through each other when bunched up" [tool, gamedeveloper "Cutting through the fog"]; Sen's traps and boulders; the Burg's firebombers; Lloyd's Talisman on a mimic | wikidot [raw] |

**Rule we could use.** Give each dungeon one "other party": someone to free, to follow, or to be hunted by, whose state is a flag the next room reads; make at least one enemy group able to be hurt by the room's own device.

## Recommendations

1. Add a "question and answers" block to the dungeon sheet (section 8 of the live guide): each foe group has a question, two answers, a cue, and a room feature that serves.
2. Make the Burg table above the worked example in section 6 of the guide, in place of general advice.
3. Add the "bill" list from section 3 to the sheet.
4. Add one unwinnable-first-time fight rule (Seath) for main-quest dungeons if the owner wants it; it needs an owner call.
5. Measure whether traps or enemy flags reset on reload in our build before writing rules that rely on it.

Covered: docs/research/dungeon-design/dark-souls.md; docs/design/dungeon-design.md (headings); darksouls.wikidot.com pages for capra-demon, the-catacombs, new-londo-ruins, anor-londo, painted-world-of-ariamis, crystal-cave, darkroot-garden, sen-s-fortress, blighttown, bed-of-chaos, taurus-demon, iron-golem, gaping-dragon, ceaseless-discharge, seath-the-scaleless, pinwheel, stray-demon, bell-gargoyles, sif-the-great-grey-wolf, silver-knight, havel-the-rock, siegmeyer-of-catarina, big-hat-logan, mimic, the-duke-s-archives; Game Developer essays by Bycer, Boyd, Barzan; danfelder.net; Level Design Book Undead Burg; Game Informer 2024 Miyazaki interview; fextralife Design Works fan translation; critpoints thread on Joseph Anderson. · Skipped: Elden Ring legacy dungeons (only search summaries; Stormveil seen as snippet "true tutorial", Escapist piece body was not readable), Lautrec, Demon's Souls bosses (snippet only), Yhorm (snippet only), Dark Souls 3 wiki pages, YouTube videos.

## Could not reach

- Game Maker's Toolkit "The World Design of Dark Souls" transcript (amara.org, HTTP 403 by both curl and fetch tool): not read.
- Joseph Anderson's and Matthewmatosis's own videos or transcripts (voicetube 404, recapio closed): only a comment thread replying to Anderson was read.
- goombastomp.com direct curl (403): read only by the fetch tool.
- giantbomb user article on boss design (403), sourcegaming Blighttown (406), PC Gamer "Why I love Sen's Fortress" and the "pranksters" feature (truncated by the reader).
- Escapist "Anatomy of Stormveil" body; Kotaku "What Dark Souls Is Really All About"; the Ribbing and Melander thesis (403 earlier).
