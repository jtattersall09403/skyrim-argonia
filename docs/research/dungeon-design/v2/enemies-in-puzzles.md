# Enemies in puzzle dungeons: the jobs they do (read 2027-01-01)

> The guide decides what a puzzle may use ([dungeon-design](../../../design/dungeon-design.md), section 9, "Enemies in a puzzle dungeon", and section 1, "Only what our game can do"): every living thing comes from Skyrim or a mod, and no puzzle depends on anything that lives or walks. Enemies are placed to make a puzzle or a trap harder. Anything below that has a creature work, answer or give away a puzzle is only what other games do, or an idea for a fight.

## Findings first

1. In the temples walked, an enemy that feels placed stands on something the solution uses: the landing spot, the climb, the switch, the ledge with the sightline, or it is the only source of a thing the room needs.
2. There are nine jobs (Part B). The commonest are "stands where you need to be" and "holds the prize or locks the room".
3. The biggest pure thinking rooms mostly have no enemy at all: the Forest Temple's block maze, its turning-platform eye shot and its picture blocks (until the ghost comes out), and the Water Temple's water changes. Enemies sit in the rooms before and after.
4. A room usually holds one to three, of one or two kinds. Five or more at once is rare in the walks (Spirit Temple's four Armos, which are the puzzle pieces).
5. What players and guide writers complain of is the endless respawner in a room where they are thinking, and the fall or restart it causes.
6. Dark Souls raises the difficulty by position and by what a hit does (a fall), seldom by numbers.
7. Of our own cast, nothing is shown to be immune until a mechanic is used on it. That job needs proving or a different cast (Part E).

**Live docs on this subject.** `docs/design/dungeon-design.md` is the one to edit: section 4 step 6 ("in the shelter you need, at the winch, on the plate") is **confirmed** and is the shortest form of this study; section 4 step 7 ("if the player kills it, another comes") is **partly** supported (Zelda does it, Great Bay even needs it; we have no block for it in `docs/design/blocks.md`); section 9 "Ordinary enemies" is **confirmed** and says nothing about jobs, counts, empty rooms or fighting while thinking, which is what this adds. `souls-as-puzzle.md` section 1 (question, two answers, a cue in the room) is **confirmed**. `v2/enemies.md` is the cast; not changed here.

**How to read.** [T] = read today on the linked page. [N] = from our own notes, named. "Lost without it" is my judgement, not the source's. zeldadungeon.net, strategywiki.org and primagames.com refused the fetch (HTTP 403), so Zelda rooms come from Jegged (Ocarina) and Zelda Universe (Majora), Dark Souls from the wikidot wiki and our `ds1-levels-a.md` / `ds1-levels-b.md`.

Link keys: [FoT](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Walkthrough/17-Forest-Temple.html), [BoW](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Walkthrough/19-Bottom-of-the-Well.html), [FiT](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Walkthrough/21-Fire-Temple.html), [WaT](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Walkthrough/25-Water-Temple.html), [ShT](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Walkthrough/27-Shadow-Temple.html), [SpT](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Walkthrough/31-Spirit-Temple.html), [GTG](https://jegged.com/Games/Legend-of-Zelda-Ocarina-of-Time/Side-Quests/Gerudo-Training-Grounds.html), [Wf](https://zeldauniverse.net/guides/majoras-mask/walkthrough/woodfall-temple/), [Sn](https://zeldauniverse.net/guides/majoras-mask/walkthrough/snowhead-temple/), [GB](https://zeldauniverse.net/guides/majoras-mask/walkthrough/great-bay-temple/), [ST](https://zeldauniverse.net/guides/majoras-mask/walkthrough/stone-tower-temple/), [Sen](https://darksouls.wikidot.com/sen-s-fortress), [Cat](https://darksouls.wikidot.com/the-catacombs), [Duke](https://darksouls.wikidot.com/the-duke-s-archives), [NL](https://darksouls.wikidot.com/new-londo-ruins), [AL](https://darksouls.wikidot.com/anor-londo).

## A. The rows

Job letters are Part B's.

### Ocarina of Time [T]

| Job | Dungeon, room | Enemy | What it does | What the player does | Lost without it | Source |
|---|---|---|---|---|---|---|
| A | Forest, climbing wall | Skulltulas on the vines | Hang on the only way up | Shoot them, or creep past one while it faces away; the top one can't be reached | The climb is only a climb | FoT |
| F,A | Forest, falling ceiling floor | Skulltulas over squares on the straight line to the switch | Punish the straight walk while the ceiling is also coming down | Stand two squares off so it drops, kill it when the ceiling lifts | The chequer floor is a timing walk with no route choice | FoT |
| E | Forest, twisted corridor | Wallmaster (a shadow that grows) | Forbids standing still | Keep moving, or dodge the drop and kill it | A long quiet corridor | FoT |
| I | Forest, Stalfos room with a hole | Stalfos, then two more | Hold the bow; must die close together or revive | Split damage between the two | The found item is a chest | FoT |
| I | Forest, halls and hub | The four ghost sisters | Each holds one flame that keeps the lift away; the last is four copies | Shoot their paintings; pick the one that spins | No reason to visit the wings | FoT |
| B,E | Forest, picture blocks | Third sister | The finished picture brings her out; the blocks are against a clock | Build, then fight | A sliding puzzle with no payoff | FoT |
| I | Forest, bubble room | Blue Bubble | Doors stay locked while it lives | Block, then cut it | Nothing much: close to filler | FoT |
| G,I | Bottom of the Well | Dead Hand | Its body stays buried until a hand has you | Let yourself be caught | The lesson that the trap is the door to the fight | BoW |
| F | Bottom of the Well, coffins | Whatever the coffins hold | Lighting torches opens coffins: one holds the key, most ambush | Light and be ready | Opening is free | BoW |
| A | Fire, fence climb | Fire Keese high above | Knock you off the climb | Shoot them before climbing | A safe climb; the walkthrough's own advice is to clear first | FiT |
| A | Fire, flying tile room | Like Like at the back | Waits past the tile volley | Stun from range | Small loss | FiT |
| G,D | Fire, miniboss platform | Flare Dancer | Burning coat keeps it safe | Pull it out with the hookshot, then chase it round the pillar | The item before the hammer has no test | FiT |
| A | Water, statue lift top | Like Like on the spot under the next target | Sits where you must stand | Shoot it, then use the target above where it sat | The statue ride ends on an empty ledge | WaT |
| G | Water, side room | Shell Blades | Closed shell takes no hurt | Wait for it to open | A key chest | WaT |
| E,F | Water, before the water pillar | Tektite above (heard first) | Drops on you as you step on | Step back, let it land, kill it | The pillar is a plain lift | WaT |
| F,I | Water, mirror pool | Dark Link | Copies your sword | Use what he can't copy | The dungeon's best moment | WaT |
| I | Shadow, early side room | Dead Hand | Holds the Hover Boots | As before | The item is a chest | ShT |
| E | Shadow, ferry | Two Stalfos board | Fight on a moving boat that will drop away | Kill fast, then jump | The ride is a wait | ShT |
| F | Shadow, hidden-wall room | Floormasters, one unseen | Punish walking with the Lens down | Keep looking | Hidden walls with no cost | ShT |
| B | Spirit (adult), four statues and one switch | Armos | The statue is the weight: it must be walked onto the switch | Aim at the far one so it steps over the switch, slip out | There is no puzzle at all | SpT |
| F,G,H | Spirit (child), S-shaped room | Anubis | Mirrors your position; only fire kills it | Move so it stands over the flames, hit the switch | The room is a switch | SpT |
| G | Spirit (adult), three of them | Anubis | Same, harder: one needs a block called up to stand on | Find the spot for each | A locked door | SpT |
| G | Spirit, statue room | Armos | Immune until a bomb wakes it | Bomb, then bomb again | Small | SpT |
| A | Spirit, sliding climbing walls | Beamos at the top, Skulltula half way | Watch and block the climb while walls slide into spikes | Bomb them first, climb the edges | Timing only | SpT |
| I | Spirit, mirror shield and gauntlets | Iron Knuckle (three times; the third is a friend) | Holds each prize; very hard hits | Dodge, strike after | Prizes are free | SpT |
| E | Training Ground, two rooms | Stalfos; Dinolfos and Beamos | A one-minute limit turns a fight into the problem | Kill in time | No test | GTG |
| I | Training Ground, secret room | Torch Slugs and a Keese | Clear them before the hidden switch can be hunted | Clear, then search | Nothing: the search is the puzzle | GTG |

### Majora's Mask [T]

| Job | Dungeon, room | Enemy | What it does | What the player does | Lost without it | Source |
|---|---|---|---|---|---|---|
| A | Woodfall, first crossing | Two Skulltulas at the corners of the landing | Make the landing spot small | Land in the middle | The flight has a whole platform | Wf |
| H,G | Woodfall, map room | Three Snappers | Only the soft belly can be hit | Burrow in the flower and burst up under them | The flower is only a way of flying | Wf |
| C | Woodfall, locked door | Deku Baba | The only source of the stick that carries fire next door | Take the stick | The torch puzzle has no tool | Wf |
| A | Woodfall, moving flowers | Circling dragonflies | Cross the flight path | Shoot or time them | Timing alone | Wf |
| D | Woodfall, miniboss | Gekko riding a Snapper | The Snapper lesson, moving | Burst up under the mount, shoot the rider off the ceiling | A plain duel | Wf |
| A,E | Snowhead, lava bridge | Freezards | Blow gusts across the jump | Burn them or time the roll | A run-up | Sn |
| F | Snowhead, switch pillars | Boes that spawn without end on the floor below | Make a fall cost something | Don't fall; don't fight them | A fall is free | Sn |
| I | Snowhead, miniboss (twice) | Wizzrobe | Holds the fire arrows, later the boss key; second time with more tiles | Find the real copy | Two chests | Sn |
| A | Great Bay, current tunnel | Dexihands | Guard the outflow and the chest | Cut them from range | The current maze is unguarded | GB |
| B | Great Bay, red spigot | A White Chuchu that comes back without end | Frozen, it is the step to the wheel; respawn is on purpose | Wait, freeze it close to the wheel | The room can't be done | GB |
| B | Great Bay, turbine floor | Octorok | Frozen, it is a platform | Ice arrow | One fewer foothold | GB |
| C | Great Bay, before the miniboss | Green Chuchus without end | Refill arrows and magic | Stock up | A soft lock when dry | GB |
| D,H | Great Bay, second miniboss | Gekko wrapped in Chuchus | Climbs out of reach as a mass | Freeze the mass so it falls | The ice arrow has no exam | GB |
| B | Stone Tower, statue hall | Armos, four of six statues | Killing the real ones raises the key chest | Punch, then run from the blast | No key | ST |
| E | Stone Tower, mirror room | Black Boes without end | Break the long aim; standing in reflected light makes you untouchable | Charge the mirror between visits, shelter in the beam | A quiet light puzzle (the guide writer calls them a perpetual nuisance) | ST |
| A | Stone Tower, bridges | Eyegore (upright and inverted) | Fills the only bridge | Provoke, back off, shoot the yellow eye | An empty bridge | ST |
| C | Stone Tower, flip-block room | Two Chuchus | Feed arrows for the many flips | Farm them | Out of ammunition half way | ST |
| B | Stone Tower, inverted | Death Armos | Turned over by light, it becomes the way onto a switch | Flip it, jump up, dodge | The switch is out of reach | ST |
| I | Stone Tower | Garo Master; Gomess behind a cloud of bats | Hold the light arrows and the boss key | Dodge then strike; scatter the bats with light | Two chests | ST |

### Dark Souls [T] for the wiki pages, [N] for room numbers (`ds1-levels-a.md` section 12, `ds1-levels-b.md`)

| Job | Place, room | Enemy | What it does | What the player does | Lost without it | Source |
|---|---|---|---|---|---|---|
| H | Sen's, gate hall | Two serpent soldiers beside a floor plate | Show that the trap hurts them too | Line them up, step on the plate | The place's main idea is never shown | Sen |
| A,E | Sen's, blade bridges | Serpent mage on a walkway above; soldier at the far end | Lightning during the timing | Shoot the mage off, or stand under his walkway; let the soldier walk into a blade | A timing walk | Sen |
| D,H | Sen's, sleeping serpent | Soldier against a cracked wall | His blows can break the wall to a prisoner | Let him sleep, or make him swing | A second way to the prisoner | Sen |
| H,F | Sen's, boulder ramp | Guard at a doorway; mage at the ramp's head | A boulder takes the guard while you watch; the mage can be drawn into one | Wait, or shoot him so he steps out | The boulder's rule costs the player to learn | Sen; ds1-a |
| F | Sen's, chest room | Mimic | Punishes the habit of opening | Check the chain, strike first | Every chest is safe | Sen |
| A | Sen's, blind bridge | Mage to the side | Knocks you off a narrow span | Shoot him from the near side | A walk | ds1-a |
| D,E | Sen's, roof | Giant who loads the boulders; giant who throws firebombs | Run the machine; punish standing still; the bomber stays dead and the boss fight loses its bombs | Kill them, or keep to walls | The machine has no operator | Sen |
| D | Catacombs, six areas | Necromancers | Their skeletons get up while they live; they run from you | Find and reach the cause (or kick skeletons off, or use a divine weapon) | The skeletons are ordinary | Cat; [necromancer](https://darksouls.wikidot.com/necromancer) |
| F | Catacombs, stair grottoes | Skeletons woken by taking the item | Punish the reach for loot | Clear or be ready | Items are free | Cat |
| A,B | Duke's, cell | Serpent soldier leaning on the bars | Carries the cell key | Kill him through the bars, take it from the body | No way to start the escape | Duke |
| D,E | Duke's, prison stair | Pisaca let out when a horn sounds | The alarm changes who is on the stair | Reach the horn and stop it, or pass them | A spiral of loot | Duke |
| E | Duke's, library | Channeler behind the swordsmen | Buffs and shoots; moves when hit | Reach him from behind; behind him he does nothing | Three swordsmen | Duke |
| F | New Londo, first tower room | One ghost in plain view | Bait: others rise behind | Dash in, pull back | A room of ghosts with no trap | NL |
| G | New Londo, whole flooded half | Ghosts | Can't be hit unless you curse yourself | Spend a curse, watch the timer | The district has no rule | NL |
| H,D | New Londo, first lift | Two Darkwraiths at the bottom | The lift itself can drop one down the shaft | Ride back up | A fight | NL |
| A | Anor Londo, buttress ramp | Two greatbow knights | Hold the only ramp from both sides; one pillar | Go right of the pillar so one loses you; bait the other off his ledge | The palace has no door to win | AL |
| A | Anor Londo, rafters | Knife throwers, then lungers | Make the beam itself the danger | Block; stand short of a corner so the lunge carries them off | A balance walk | AL |

From the notes and not re-read: Wind Waker's Earth Temple turns slimes to stone with light and uses them as weights (job B) [N, `zelda-dungeons.md`].

## B. The jobs

| | Job | In short | What proves it is doing it |
|---|---|---|---|
| A | **Stands where you need to be** | On the landing, the climb, the bridge, the only cover or the sightline | Move it two metres and the room changes |
| B | **Is the key, the weight or the step** | Its body or what it carries is a piece of the puzzle | Without it the room can't be done |
| C | **Supplies the tool** | The stick, the ammunition | It is where the tool comes from |
| D | **Runs or changes the machine** | Raiser, operator, alarm, rider | Killing or moving it changes the room's state |
| E | **Forces a hurry** | A clock, an interrupter, a shooter | It stops the player taking as long as they like at one step |
| F | **Punishes the obvious answer or habit** | Bait, ambush on the greedy move, mimic, mirror | A player who does the obvious thing meets it |
| G | **Is safe until the mechanic is used on it** | Shell, curse, belly, fire only | Weapons alone fail |
| H | **Teaches the mechanic by what happens to it** | The trap kills the guard in front of you | The player learns the rule without paying |
| I | **Holds the prize or the door** | Guards the item; the room locks until clear | The weakest alone: it is what filler does when there is nothing else to it |

The best ones hold two jobs (the Anubis: F, G, H; Sen's mage: A, E).

## C. Placed or filler, and the numbers

### Placed

- It stands on a thing the solution uses, and the room holds an answer to it (a pillar, a ledge, the trap, its own back).
- The player can name what changes if it dies.
- The same enemy comes again somewhere that makes it a different problem (Snappers, then a ridden Snapper; the serpent soldier with arrows in front, then behind).
- It belongs to who built or holds the place.
- Barzan's walk of the Undead Burg changes one thing per encounter and calls the one enemy that teaches nothing (the barrel knight) the weak one [N, `souls-as-puzzle.md` section 1].

### Filler

- It could be in any room and nothing would change.
- It comes back for ever in a thinking space without paying for it (Woodfall's Boes are "persistently annoying enemies", Wf; Stone Tower's are a "perpetual nuisance", ST) [T].
- It knocks the player into redoing the setup. A list writer faults Link's Awakening's Turtle Rock for respawners that force a restart of an easy puzzle ([TheGamer](https://www.thegamer.com/stumped-15-terrible-puzzles-from-the-legend-of-zelda/), seen in a search summary only).
- A crowd with no geometry behind it: Barzan says DS2's DLC ambushes without it feel like "the game throwing enemies at you" [N].

### Designers' own words

- Miyazaki: "Everything is designed to kill you. The level design, as well as the enemy placements, everything has been arranged to kill you. But you can actually use those to your advantage as well." ([Gameranx quoting an interview](https://gameranx.com/updates/id/28829/article/dark-souls-3-is-a-game-where-everything-wants-to-kill-you/)) [T]
- Waragai on Sen's: "we almost tried hard to make them obvious and create things that screamed 'trap!'"; Miyazaki on the mimic: made to surprise "again, to go against their preconceptions" ([Design Works translation](https://soulslore.wikidot.com/das1-design-works)) [T]
- Fujibayashi on Skyward Sword's desert: "Until now, once you defeated enemies, that was the end of them", and there defeated enemies are used to solve puzzles ([Iwata Asks](https://iwataasks.nintendo.com/interviews/wii/zelda-skyward-sword/2/4/) and the volume 4 pages) [T]
- Aonuma worked on "dungeon and enemy design" together on Ocarina of Time ([Ask the Developer](https://www.nintendo.com/us/whatsnew/ask-the-developer-vol-24-the-legend-of-zelda-ocarina-of-time-part-1/)) [T]
- Miyazaki saying he placed the Anor Londo archers himself, to be remembered: second-hand (a forum repost of an Edge interview, seen in a search summary). Don't quote it.
- No GDC talk found that states a rule for enemies inside puzzles.

### How many, and how many kinds

Kinds are counted from each Zelda Fandom dungeon page's "Minor Enemies and Traps" gallery (via its API), with traps and scenery taken out; minibosses and boss are extra [T]. Dark Souls from the wikidot enemy lists [T].

| Dungeon | Ordinary kinds | Minibosses |
|---|---|---|
| Forest | 12 | Stalfos, ghost sisters |
| Fire | 5 | Flare Dancer twice |
| Water | 7 | Dark Link |
| Shadow | 13 | Dead Hand |
| Spirit | 16 | Iron Knuckle three times |
| Bottom of the Well | about 13 | Dead Hand |
| Training Ground | list mixes both versions of the game; not counted | |
| Woodfall | 6 | Dinolfos, Gekko |
| Snowhead | 7 | Wizzrobe twice |
| Great Bay | 12 | Wart, Gekko |
| Stone Tower | 13 | Garo Master, Gomess |
| Sen's Fortress | about 6 | none (mimic as one) |
| Catacombs | about 9 | none |
| New Londo (town) | about 5 | none |

**Individuals.** A hand tally of the Forest walk gives about 32 over about 28 rooms and passages, unnumbered shadows counted once. Sen's has about 35 over 26 spaces (wikidot gives 3 giants, 4 demons, 4 Balder knights, 1 heavy knight, 1 mimic; soldiers and mages I counted from the room notes). The other dungeons' texts leave swarms unnumbered, so no total is given for them.

**Per room.** One to three of one or two kinds. Largest in the rows: four Armos (pieces), Sen's tar pit (three mages and demons, optional), three Anubis. Bycer on Souls: never put in an arena with five or more at once [N, `souls-as-puzzle.md`].

**When a room has none.**
- The room is the dungeon's machine (water levels; Sen's boulder lever room; cages).
- The thinking needs many moves or a long aim (Forest's block maze, turning platforms and rotating central room; Snowhead's sliding ice block).
- The trap is the opponent (Sen's arrow corridor and closed blades).
- A rest before or after a hard one (Sen's hidden bonfire).
Sen's has about six spaces in 26 with nobody (its rooms 4, 12, 13, 15, 16, 21) [N].

**When they are dead.**
- Zelda: ordinary ones mostly come back on re-entry (Shadow's Beamos "will have reappeared", ShT); where the puzzle needs one, it comes back without end (Great Bay Chuchu); minibosses stay dead; an Armos that was the key has already paid out.
- Dark Souls: most come back at a bonfire or death; the ones that change the world stay dead (necromancers; Sen's bomber); Sen's boulder giant and the Archives' three channelers come back ([wiki](https://darksouls.wikidot.com/channeler)). A room built on an enemy is still a fair room after it dies: the blades, the ramp and the ledge remain.
- Ours: a save reload restores; a dungeon with a machine is marked never to reset (guide section 14), so **a dead enemy stays dead for that player**. Any job B or C enemy therefore needs "another comes", a second source, or the body itself to count.

### Fighting while thinking

Works:
- The thinking place is safe and the fight is at the doing place (look from the stair, then cross).
- One pressure, readable and answerable by the room (Sen's mage: shoot him, or stand under him).
- Clear first, then think; what was killed stays down while in the room.
- The enemy is the thing being thought about (Anubis, Armos).
- The shelter is part of the mechanic (light makes you untouchable, ST; Wart can't reach the corners, GB).
- A hard hit or a fall, not a long health bar: Dark Souls' bridges.

Players hate:
- Endless spawns in a long aim or a block push.
- A stagger that throws you down a climb you must then redo with the same shooter there.
- Hits from where you can't see or answer (a complaint made of the Anor Londo archers in [a forum thread](https://gamefaqs.gamespot.com/boards/230462-dark-souls-remastered/76669389?page=4), search summary; others there call them fine and blame the long run back).

To reach Dark Souls danger without stopping thought: raise what one hit does and what a wrong step does, shorten the run back, keep the count low, and put the deadliness where the player has stopped looking (guide section 4, "Making a puzzle deadlier", confirmed).

## D. Do and don't

Do
1. Write for each enemy: job letter, the spot, what changes when it dies, the answer the room gives.
2. Give it two jobs where one comes naturally.
3. Bring it back in a new position, one change at a time.
4. Let one die to the mechanic in front of the player.
5. Decide for every puzzle room: none, clear-then-think, or part of it. "None" is a full answer.
6. Say what happens if it is killed early, lured away or never woken.

Don't
1. Put endless spawns where the player aims or pushes, unless they are the ammunition or the step.
2. Use "kill all to open" as the only job more than rarely.
3. Rest a puzzle on an enemy behaviour we have not seen work.
4. Put five or more on a thinking player.

## E. Our cast for each job

Only from `v2/enemies.md`; headings are its entry numbers. "As planned" entries are marked. What the engine does is cited; the rest is a trial.

| Job | Who fits, and why | To prove |
|---|---|---|
| A stands there | 57 Fighters, 58 Archers, 59 Casters (planned; ledges, stairs); 60 Naga (long spear, ledge above); 1 Crocodile (water beside a causeway); 10 Dreugh (rises in front of the thing); 38 Giant spider (the dark behind a door); 42 Hackwing (exposed ledge); 32 Moon adder (niche beside a lever); 20 Elder haj mota (fills a bridge, fights only if struck) | An archer holding a perch and not climbing down; a creature staying on its spot |
| B key, weight, step | 57 a chief who carries the key (place data); 53/54 skeletons or 16 Mudcrab as a weight (a plate answers to anything on it, `skyrim-measured.md` section 1); 19 Haj mota walked to a weak wall (lore follows plants) | That a plate **stays** down and holds a gate while a creature stands; whether a corpse counts; a creature going to a bait; no creature of ours is a climbable step |
| C supplies | 57/58 people carry arrows, keys, potions. Nothing in the catalogue gives a creature-borne tool the game uses (jelly bladders and wamasu hide are lore) | A drop we add to a creature's inventory |
| D runs the machine | 63 hired necromancer with 56 thralls (both planned); 52 Bog blight (the stake that wakes them); 49 Wisps and 50 Wispmother (planned); 31 Giant snake or 29 Wamasu lured to a ram wall; 47 Marsh giant struck by the room's ram; people at a winch | Raising that stops on the raiser's death; a person working a winch; a lure. None is a block of ours |
| E hurry | 24 Bog dogs; 2 Slaughterfish and 3 Ripper eel (in the swim); 41 Mosquito (on the climb); 62 Ghost People; 42 Hackwing | Whether each reaches a climber or swimmer in our game |
| F punishes the habit | 15 Voriplasm (floor of the chest room); 4 Anglerfish (the false glint); 16 the pot or rock that gets up; 11 the same jelly, deadly breed; 46 Miregaunt (the heap you passed); 48 Grove guardian (the tree); 47 Marsh giant (hit it by accident) | Lying dormant and rising, per creature (Skyrim does it for its own: `skyrim-measured.md` section 5) |
| G safe until the mechanic | **None as built.** Nearest: 10 Dreugh (shell turns most common blows, page claim) and 16 Mudcrab (arrows bounce) are only resistance; 56 thralls rise while the caster lives (planned); 46 Miregaunt returns when felled (lore); 55 Wraiths take extra from fire and silver, a weakness only | Any true immunity, and its ending on a switch |
| H teaches | Anyone who walks: traps do not pick sides (`skyrim-measured.md` section 1). 25 Wild boar and old tusker onto a spear trap; 57 fighters into their own wire; 53 skeletons under a ram | A scripted first walk onto the trap so the player sees it; that no NPC-safety setting in our load order stops it |
| I holds the prize | 17 King crab on its burrow; 10 Dreugh; 57 chiefs; 55 Wraiths; 28 Spiny behemoth; 45 Lamia queen | "Door opens when it dies": a `death` trigger moves a quest stage today (`blocks.md`); a room-clear lock is untried |

Poor choices for puzzle rooms: 64 Hydra, 9 Kraken and the other giants (set pieces, too big), 51 defensive beasts (noise only), 33 Death hopper (its spit is not in its attacks).

## Recommendations

1. Add to `dungeon-design.md` section 9, before "Ordinary enemies": the nine jobs, the placed test and the three choices for a puzzle room; point section 4 step 6 at it. Evidence: parts A to C.
2. Change section 4 step 7 "another comes" to name its plainer version until built. Evidence: no such block in `blocks.md`; a never-reset dungeon does not bring the dead back.
3. Trial, in this order, because most jobs rest on them: a creature holding a plate; another arriving after a death; a creature walking to a bait; a watched trap killing a guard. Evidence: part E.
4. Have each dungeon's design carry a column "job" in its enemy list, and a plan-check warning for an enemy with none.

Covered: `docs/research/dungeon-design/` (souls-as-puzzle; v2 enemies, ds1-levels-a section 12, ds1-levels-b for Anor Londo, Archives, Catacombs, New Londo, searches of zelda-dungeons and shrines), `docs/design/dungeon-design.md` sections 4, 6, 9 and parts of 1 and 14, searches of `blocks.md`, `skyrim-measured.md`, `engine-extensions.md`, `puzzle-mechanics.md`; the walk pages linked above.
Skipped: zeldadungeon, strategywiki, Prima (refused); later halves of some walk pages that are boss fights or collectibles; Dark Souls levels not asked for; video essays (no transcripts); no game files read and nothing tried in the game.
