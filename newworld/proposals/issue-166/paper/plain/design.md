# Ninth Shaft

The page (`../../pages/plain.js`) is the design. This file adds what a builder needs: the plan, the numbers, the fights and how each thing is done in the game. Places have the page's numbers.

![The plan](ninth-shaft.svg)

**Kind.** A plain place: an old iron mine with smugglers in it. **Where.** `mine-m17-m112`, on Cape Percar in Mudmire. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** About 40 minutes.

**In a sentence.** The last giant birds in Black Marsh were shot in a valley at the bottom of this mine, and the smugglers who live here now are selling the bones.

**Why it's longer than an ordinary mine.** Our record of the place puts a valley under it, with a lake, a strongbox, a pyramid and a passage to another mine. Each of the three parts is moved through in its own way: on foot in the dark, on foot in daylight, and under water.

## The answers

1. **What somebody tells a friend.** "There's a valley at the bottom of the mine with skeletons in it as tall as houses. Then I climbed up a well while they were sawing over my head, and came out beside another one."
2. **The best moment.** The ledge (14). After a long time in the dark you walk out into daylight, fourteen metres above a green valley with a lake in it.
3. **How it looks.** A black three-legged frame in a ring of tree ferns on a hillside. The mine is lit by a few ship's lanterns. The shape that's only here is the bird: ribs like a boat's, a neck six metres long and black quills as long as an arm.
4. **How it sounds.** Frogs, which live in the valley and are heard through the whole mine. Where the mine forks, the tunnel with the frogs in it is the way down. The other sound is the saw in the hall, heard at the gate (3) and in the well (21, 22).
5. **Who's in it.** Ten smugglers, a diver they pay, five alits and four slaughterfish.
6. **The prize.** Safiya's strongbox and her crossbow. See the last table of numbers.

## What happened here, and how the player learns it

| What happened | Where it's learnt |
|---|---|
| The Empire sank the mine for iron and sent convicts down it. They broke through into the valley where the last of the giant birds, the wraxu, lived | The pictures (12) |
| The guards shot every bird for its feathers, from the flat rock | The pictures and the notebook (12), the rock (16), the bird in the lake (19) |
| In 3E 427 the tribes rose, burned the mine, killed the guards behind a row of overturned carts and let the convicts go | The pictures and the notebook (12), burnt timber everywhere |
| Ten smugglers moved in. A collector in Gideon offered 900 gold for one whole bird | The letter (8) |
| One of them went out to the flat rock for the guards' chest. An alit killed him and came up the tunnel. The others nailed the tunnel shut and keep an ore cart ready at the top of the track. That's why the gold is still there | The plank wall and the cart (10), his body (16) |
| They still bring bones out, along a rope through the flooded tunnel and up the well. One whole bird went up in pieces and was put together again in the hall. The two at the saw are making its crate | The rope (19), the hall (23) |
| Safiya took the black feathers from the pyramid. The war-captain at Kaal-Tzel wants them back | The empty shelf (18), Teeba-Lan (21) |

Convicts, because the province was the Empire's prison state. Our record of the mine doesn't say who dug it. Nobody in it now is a slave or owes anybody work.

**Names.** Only two people have a name: Safiya, the smugglers' leader, and Teeba-Lan, the diver. He isn't one of the ten. He's only paid to dive, which is why he doesn't attack.

**The cart and the wall.** The smugglers don't want their own wall broken, so they fixed a beam across the rails in front of it. It's too weak.

## If you come at another time

- **Without the quest,** the mine is the same and everybody fights in the same way.
- **With six pieces of iron ore already,** the ore counts, and Safiya is what's left to do.
- **From Red Chimney,** you come out of the passage in the valley's south wall (15). The plank wall is still shut from that side, so you swim and climb to the hall like everybody else. The upper mine can then be walked from the landing (3).
- **After a month away,** everything that was broken, opened or killed is as it was left.

## The plan

Worked out by [tiles.py](tiles.py), one square to a metre, with the grass at 0. The page draws the same squares. The plan checker finds no fault in [plan.json](plan.json) or in [plan-from-red-chimney.json](plan-from-red-chimney.json).

![Two sections through the whole building, from west to east](ninth-shaft-section.svg)

| Place | Size, metres | Height of the floor |
|---|---|---|
| The shaft, with a stair round the inside (2) | 12 by 12 | 0 down to -12. The burnt beams at the bottom are at -17 |
| The landing and the gate (3) | 8 by 2 | -12 |
| The bunk room (5) | 12 by 10 | -12 |
| The walkway (6, 7) | 18 by 2, one side open | -12 |
| The great cavern (12) | 18 by 15 | -20 |
| The foreman's old room (8), and the archer's ledge | 8 by 7, and 5 by 4 | -12, and -10 |
| The crack (9) | 1 wide | -12 |
| The top of the track (10) | 10 by 11 | -12 |
| The sloping tunnel (11) | 24 by 3 | -12 down to -20 |
| The tunnel to the valley (13) | 25 by 3 | -20 |
| The ledge (14) | 7 by 17 | -20 |
| The valley (15) | 51 by 55 | -34. The lake is six metres deep |
| The flooded tunnel (20) | about 34 long | -37, full to the roof |
| The well (21, 22) | 3 by 4 | Water at -34.6, dry steps at -33.2, the top at -12 |
| The hall (23) | 22 by 16, with a platform at the west end | -12, and -9 |

## What happens at each place

Only what the page leaves out, or says more loosely.

**2. The lookout.** He waits in the low tunnel at the bottom and starts up the stair when somebody reaches the north side. His heavy blow pushes people back. If you fall he goes down to the landing. He doesn't climb down after you.

**3. The gate.** You can hear the saw behind it. Nobody speaks through it. An arrow stops on the grating.

**4. The cups.** Only the bunk room hears them. They make no difference later.

**5. The bunk room.** All three have 170 health. A power attack from a warrior does 58 and an arrow from hiding 133, so a sleeper doesn't die in one ordinary blow. A very good sneak thief with a dagger may manage it, because Skyrim allows that.

**6. The walkway and the archer.** Digging at either vein wakes her. So does coming near her, or hitting her. She never leaves the ledge. She shoots at the walkway and at the cavern floor until she's dead.

**7. The loose slab.** It falls a second and a half after the first stroke, once. Pushing the wedge in stops it for good. The order is: kill the archer, push the wedge in, mine. Somebody who mines the first vein and goes on without the second loses three pieces of iron, and there are enough without it.

**8. The bed.** Skyrim refuses sleep with an enemy near, and the archer is near.

**9. The crack.** One thing decides it: did the archer notice you before she died? If she did, the man from the top of the track (10) is at the far end with a crossbow. If she didn't, he's in his place at 10. It's settled when you enter the crack. Coming up the track from the cavern doesn't change it, except that he goes back to the cart if he was never met.

**10 and 11. The cart.** It runs 24 metres of track and 18 metres of cavern floor at 9 metres a second, a little under five seconds. It breaks the beam and the wall and stops on its side, north of the gap. It runs once. It kills the two smugglers, the alit in the gap and the player alike, if they're in its way. If the man at the top lets it go, the wall is broken just the same. If both he and the man in the hole are dead, you pull the brake and nothing is in the track.

**12. The cavern floor.** The alit inside the gap wakes at the crash and attacks when you come within ten metres. The row of overturned carts stops arrows from the ledge.

**13. The boards.** The hole is three metres long, two wide and eight deep. The beam along the south wall is 90 centimetres wide. The boards break once. The second alit also breaks them if it runs at you over them, falls and is hurt.

**14. The ledge.** Jump from the north end and you land in six metres of water. Off the front it's fourteen metres on to hard ground.

**15. The alits in the ferns.** They walk set rounds. When you're somewhere they can't reach, they go back to the ferns.

**17 and 18. The pyramid.** The old mother is too wide for the doorway passage. The slab is two metres wide and goes from wall to wall, so you have to jump it both ways. The gloves are the Wraxu Gloves, which make the wearer quieter.

**20. The flooded tunnel.** Nobody is more than ten metres from air on the rope's own line. The dead end is about thirteen metres from the nearest air and the same back, so it's for people who can breathe water.

**21. Teeba-Lan.** He whispers only while they're sawing. If he's attacked he dives and is gone, or dies if he's killed, and either way the hall is warned.

**22. The well.** Fourteen seconds of sawing, twelve of quiet. The niche is nine metres up and the top is 22, so the last part is thirteen metres, about nine seconds at FreeClimb's 1.5 metres a second. It's a timed danger with one thing to watch for. It isn't a puzzle.

- *Seen:* the Khajiit at the saw runs over, shouts, and two seconds later the stone falls. It kills anybody above the niche.
- *Seen once:* the sawing stops for good. He drops another stone each time you leave the niche, three in all. After the third you can climb.
- *Not seen:* the two at the saw have their backs to you and Safiya can't see past the skeleton.

**24. The strongbox.** It's locked, it's under the water until it's wound up, and Safiya has the key.

**25. The gate.** It opens once the chain is off, and stays open.

## Safiya and her crew

**The room.** The skeleton stands across the middle of the hall, eight metres long, with the first boards of its crate nailed round its legs up to 4.6 metres. They lean outwards, so nobody climbs it. A row of crates, waist-high, runs from its tail towards the east wall, a step south of the well. Safiya's platform is at the west end, three metres up, with steps at its south end.

**Where everybody is.** Safiya is on the platform. The big man and the Khajiit are at the saw bench, south of the crates.

**Distances, by a program on the plan's squares.** From the top of the well it's 13 metres to the big man, 10 to the Khajiit and 24 to the foot of Safiya's steps. The big man is 13 metres from the steps.

**What Safiya can see.** She shoots from three spots on the platform, north, middle and south, four metres apart. She walks between them at 1.1 metres a second and takes about a second to aim, so a bolt comes every three to nine seconds.

| From | Of the 96 squares north of the skeleton | Of the 177 south of it |
|---|---|---|
| The north spot | 96 | 52 |
| The middle | 28 | 83 |
| The south spot | 11 | 177 |

So each side is mostly safe while she's at the other end, and stops being safe when she walks to yours. Only two squares in the hall are hidden from all three, just behind the crates, and the big man gets there in under three seconds.

**First half: the big man.** He has 460 health and the Khajiit 170. His hammer does 66 through armour and the pole 39. A warrior needs about sixteen blows, two each time the hammer misses, so about 40 seconds. An archer needs six arrows when the first is from hiding, and a mage four spells from both hands.

**Second half: Safiya.** She has 870 health. She puts down the crossbow and comes down the steps when the big man falls, which takes five seconds. She also comes down if she's lost half her health, or if somebody stays on her platform. The Khajiit fights on if he's still alive.

| Her attack | What you see | What to do | The opening |
|---|---|---|---|
| Crossbow bolt, 66 through armour | It comes level. "There you are." | Get the skeleton in between | The time she takes to walk |
| A push off the platform, once | She swings the crossbow. "Off my deck!" | Step aside | 1.5 seconds |
| Two cuts, 39 each | "One. Two." | Wait for the second | 2 blows |
| The hook, 66, knocks a shield aside | "Give me that." | Step to her right | 3 blows |
| A running blow with both, 66 | "Got you!" | Put a corner of the skeleton in her way | 3 blows |
| A drink, once, for a quarter of her health | She backs off. "Wait." | Hit her | 2.5 seconds |

**Standing still and hitting.** It doesn't work for anybody. In the open a bolt comes every five seconds, and both of the others arrive within three seconds. An archer, with 196 health, is dead at about eight seconds with the big man still up. A mage, with 172, is dead at about six. A warrior, with 268, lasts about 25 seconds and needs 40.

**Running straight at her.** It's 24 metres to the steps, about three and a half seconds at a sprint. The big man has 13 metres to go and is there first. Somebody who gets past him is pushed off the platform once, and after that she fights with the sword up there, with him behind you. It's allowed, and it's harder.

**Back down the well.** The water does no harm and nobody follows. Everybody keeps the health they had, and they're waiting at the top as if they'd been warned.

**How it ends.** She dies. Nobody in the hall gives up.

## The other enemies

| Who | Health | What they do |
|---|---|---|
| The lookout (2) | 170 | A long spear, and a push |
| Three in the bunk room (5) | 170 each | Ordinary weapons |
| The archer (6, 8) | 170 | Arrows at 39 through armour |
| The man at the cart (9, 10) | 170 | The cart, or a crossbow and then a mallet |
| The man in the hole (11) | 170 | Fights in the only space there is |
| Four alits (12, 13, 15) | 170 each | A bite, a run and a leap, 66 through armour |
| The old mother (17) | 460 | The same, harder |
| Four slaughterfish (20) | 60 each | A bite, about 40 |

The most who can fight you together are three.

## The numbers

| What | Number |
|---|---|
| A D3 player's health | Warrior 268, archer 196, mage 172 |
| The fall at 2 or 6 | About 130 |
| The slab (7) | 132 |
| The boards (13) | About 70 |
| The fall off the front of the ledge (14) | About 200 |
| The darts (18) | 114 |
| The cart (10), a stone down the well (22) | Kill |
| Breath | 10 seconds, and never more than 10 metres from air to air |
| Iron ore | Two veins of three on the walkway, and three pieces in the archer's sack. The quest wants six |
| Gold on the way | 30 on the dead sailor (2), 240 in the guards' chest (16), and gold ore in the hole (13) |
| The strongbox | 620 gold, jewels, moon sugar, two potions of waterbreathing and the black feathers |

Nothing follows the player's level.

## Can we build it?

**First of all,** our place builder can't yet make one thing set off another in the same room, and nearly everything here needs that. Every dungeon in the guide waits for the same tool. The mine, the valley and the well are one indoor place, because a loading door would cut off the sound of the saw and the frogs. It never resets.

The files behind this table are [what's in Skyrim and our mods](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), [how things move](../../../../../docs/research/skyrim/moving-things.md), [the blocks we've built](../../../../../docs/design/blocks.md), [what a small place can promise](../../../../../docs/research/skyrim/minor-place-promises.md) and [how the climbing mod works](../../../../../docs/research/mods/climb-anything.md).

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| The lookout comes up the stair | Skyrim's ambush script. His push is a small script | Skyrim does it. The push needs a trial | He only hits |
| The cups on a string | Skyrim's tripwire with a sound, and three people woken | Skyrim does it | Hanging bones |
| A light goes out and arrows come | The lamp is switched off and she's woken by the first use of a vein | Skyrim does it. The vein as a switch needs a trial | An unseen box in front of the vein |
| The slab and its wedge | Skyrim's rigged rockfall with one fixed harm. Using the wedge switches it off | Skyrim does it | The same |
| The man at the crack or at the cart | He's placed twice and one is switched on | Skyrim does it | He's always at the cart |
| The voices ahead when nobody's been warned | A sound that plays once | Skyrim does it | The same |
| The cart | A block that a script slides along set points. Its way is cut into ten lengths, and each kills while the cart is in it. At the end it's swapped for a wreck | Made of known parts. Needs a trial | A fall of rock down the slope |
| The plank wall | Whole planks swapped for broken ones | Skyrim does it | The same |
| The fall on to burnt posts | An unseen box over the posts does the fixed harm | Skyrim does it | The same |
| The rotten boards | Whole boards swapped for broken ones by an unseen box, which the beam is outside | Skyrim does it. What an alit does needs a trial | They break only under the player |
| The alits | The one we hold from *King of the Murkmire*, with fixed health and bite. The mother is twice the size | Skyrim does it | The same |
| The frogs, and where they stop | One sound in fourteen places, and a script that stops it when something big goes by | Made of known parts. Needs a trial | They never stop |
| The jump into the lake | A fall into six metres of water does no harm | Skyrim does it | The path |
| The dart room | Skyrim's plate and dart ports, with one fixed harm. The feathers are held feathers, whole ones on the slab and crushed ones elsewhere | Skyrim does it | The same |
| The flooded tunnel | One height of water, with the roof raised in three places | Skyrim does it | A fourth pocket of air |
| Climbing the well | FreeClimb on plain rock, from dry steps, because it won't start from swimming | We have the mod. Needs a trial | A ledge half-way |
| The saw, and who looks down the well | One script for the sound, his run to the edge and back, and "warned" | Made of known parts. His run needs a trial | Only his steps are heard |
| The stones | Skyrim's rigged rockfall down the well, three times, with a box that covers the wall above the niche | Made of known parts | A crash, and the harm |
| Safiya walks between three spots | A script sends her after each shot | Needs a trial | She walks every six seconds |
| She comes down when he falls | The script changes her weapons and lets her use the steps | Skyrim does it | She has only the sword |
| The skeleton can't be climbed | Boards that lean out by twelve degrees. The mod holds on up to about 8.6 | Needs a trial | The boards get the surface that the mod refuses |
| The strongbox comes up | A lever, a sound, and the box is at the top | Skyrim does it | The same |
| No sleep while the archer's alive | Skyrim refuses it with an enemy near. At what distance hasn't been measured for this room | Needs a trial | The bed can't be used until she's dead |

**New things to make.** Scripts: the cart, the saw, Safiya, and three small ones that other dungeons can use (one fixed harm with a push, beasts sent away from somebody they can't reach, a sound that stops when something big goes by). Models, none of them moving: the frame over the shaft, the bird standing, lying down and in its crate, the cart whole and wrecked, the winding drum, the sheet of pictures, the pole, the hook and two clumps of ferns. Recordings: a saw, frogs, and the words of Safiya and Teeba-Lan.

**Try first, in this order:** one thing working another in the same room; the cart; the climb and the three people at the top of it; a vein as a switch; Safiya's walking.

## What changes in our records, once this is signed off

- The quest "Smugglers in Ninth Shaft" and `mine-m17-m112` still let the player buy Safiya's peace for 200 gold, and call her a quartermaster. Both go: she fights, and she's the smugglers' leader.
- The record says nothing about who dug the mine. It gets the convicts.

## Review, 1 January 2027

Two readers went through the page, the map and this file. They found about forty faults. In short: the map didn't show what the words said, several falls and traps had no end, the warnings at 9 to 11 needed a list, parts of the story couldn't be learnt in the mine, and this file still described things that had been taken out.

**What changed**

- **Ends.** Every fall, trap and bite now says what it costs, where you are, who's there and how you get back (2, 6, 7, 9, 10, 13, 14, 18, 20).
- **Iron.** Shooting the post is gone. The order is said once: the archer, the wedge, then the ore. There are two veins and a sack, not four veins.
- **Sleepers.** A blow from hiding does several times the harm and wakes the others.
- **Warnings.** Only the archer noticing you warns the two men beyond the crack, and only one of them moves. They're the same two you meet at 10 and 11, so the smugglers add up to ten.
- **The crash.** The cart crosses the cavern and stops beside the gap, and nobody comes. The two-minute stop in the sawing is gone.
- **Story.** Convicts dug the mine. An alit came through, so the smugglers walled the tunnel, and that's why the gold is still on the rock. The bird went up the well in pieces. Teeba-Lan tells you about the feathers and the war-captain.
- **People.** Everybody attacks except the diver, who's only paid to dive. Safiya is the smugglers' leader, and the crew have no names.
- **The shrine.** Feathers lie on the slab too. They're whole there and trodden flat everywhere else.
- **The hall.** The saw bench has moved nearer to the well, so the first blow is really yours.
- **The map.** It shows the round stair and the open shaft, the walkway's open edge, the cart's whole way, the boards and the hole, the slab the right way round, three pockets of air, the foot of the well on its own floor, and everybody the page names.
- **Time.** It's about 40 minutes everywhere.
- **This file.** Cut: the buy-off, leave to dig, the password, the man behind the gate, three pulls on the string, pay slips, her list and numbered bones, the smuggler who ran to the gate, the cut rope, and two more veins.

**What was left, and why**

- **The well's rhythm.** The lead kept it. It's a timed danger with one thing to watch for. It's no longer marked as a puzzle, and neither are the cart or the flooded tunnel.
- **The passage to Red Chimney.** It's one line at 15 and a name on the map, because our record of the place and the next mine's both have it, and the way on from there is the same.
- **The dead end in the flooded tunnel.** One line. It's something for an Argonian.
- **The climb down from the archer's ledge.** One line at 8. People will try it, and it leads back to the cart.
- **The cart and the stones still kill at once.** In this band a few things may, and you can see, hear or read about both beforehand.
- **The page is about a fifth longer.** The ends of the falls and traps took the room.
