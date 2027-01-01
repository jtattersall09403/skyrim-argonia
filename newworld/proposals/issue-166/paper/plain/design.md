# Ninth Shaft

The page (`../../pages/plain.js`) is the design. This file adds what a builder needs: the plan, the numbers, the fights and how each thing is done in the game. Places have the page's numbers.

![The plan](ninth-shaft.svg)

**Kind.** A plain place: an old iron mine with smugglers in it. **Where.** `mine-m17-m112`, on Cape Percar in Mudmire. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** About 40 minutes.

**In a sentence.** The last giant birds in Black Marsh were shot in a valley at the bottom of this mine, and the smugglers who live here now are selling the bones.

**Why it's longer than an ordinary mine.** Our record of the place puts a valley under it, with a lake, a strongbox, a pyramid and a passage to another mine. Each of the three parts is moved through in its own way: on foot in the dark, on foot in daylight, and under water.

## The answers

1. **What somebody tells a friend.** "There's a valley at the bottom of the mine with skeletons in it as tall as houses. Then I climbed up a well while they were sawing over my head, and came out beside another one."
2. **The best moment.** The ledge (14). After a long time in the dark you walk out into daylight, fourteen metres above a green valley with a lake in it.
3. **How it looks.** A black three-legged frame with a white nine on its crossbeam, in a ring of tree ferns on a hillside. The mine is lit by a few ship's lanterns. The shape that's only here is the bird: ribs like a boat's, a neck six metres long and black quills as long as an arm.
4. **How it sounds.** Frogs, which live in the valley and are heard through the whole mine. They get louder as you get nearer to the lake. At the bottom of the well (21) they stop on purpose: the flooded tunnel shuts them out, so that the saw is all you can hear, and that's the sign that the boss is next. The saw is also heard at the gate (3).
5. **Who's in it.** Ten smugglers, a diver they pay, five alits and four slaughterfish.
6. **The prize.** Safiya's strongbox and her crossbow. See the last table of numbers.

## What happened here, and how the player learns it

| What happened | Where it's learnt |
|---|---|
| The Empire sank the mine for iron and sent convicts down it. They broke through into the valley where the last of the giant birds, the wraxu, lived | The pictures (12) |
| The guards shot every bird for its feathers, from the flat rock. The birds had run into the lake | The pictures, one of which shows birds standing in a lake while men shoot them, and the notebook (12), the rock (16), the skeletons in the lake (14, 19) |
| In 3E 427 the tribes rose, burned the mine, killed the guards behind a row of overturned carts and let the convicts go | The pictures and the notebook (12), burnt timber everywhere |
| Ten smugglers moved in. A collector in Soulrest offered 900 gold for one whole bird | The letter (8) |
| A smuggler found the guards' chest on the flat rock. An alit had bitten him and he died there, before he could carry the gold home | His body, with the bite in his leg and an open sack by his hand with some of the gold in it (16) |
| An alit then came up the tunnel, along the strip of rock beside the boards. The smugglers nailed the tunnel shut and keep an ore cart ready to kill anything that breaks through | The plank wall and the cart (10), the bare strip beside the littered boards (13) |
| Since then they've worked in the valley only from the water, because the alits don't swim. They swim out through the flooded tunnel, bring the bones back along a rope and wind them up the well. They've put one bird together in the hall, to measure it for the crates. It leaves in them piece by piece, up the stair | The rope (19), the hall (23) |
| Safiya went ashore once and took the black feathers from the pyramid. The war-captain at Kaal-Tzel wants them back | The letter (8), the empty shelf (18), Teeba-Lan (21) |
| Argonians left feathers in the pyramid for Sithis. The watchers of Kaal-Tzel still touch the lamp at the head of the shaft when they pass | The feathers (18), the worn rim of the lamp (1) |
| Safiya keeps the gate locked and the key round her neck, because she doesn't trust her own people alone with the bones and the money | The gate (3), Teeba-Lan (21) |

Convicts, because the province was the Empire's prison state. Our record of the mine doesn't say who dug it. Nobody in it now is a slave or owes anybody work.

**Names.** Only two people have a name: Safiya, the smugglers' leader, and Teeba-Lan, the diver. He isn't one of the ten. He's only paid to dive, which is why he doesn't attack.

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
| The crack (9) | 1 wide. The last eleven metres are straight | -12 |
| The top of the track (10) | 10 by 11 | -12 |
| The sloping tunnel (11) | 24 by 3 | -12 down to -20 |
| The tunnel to the valley (13) | 25 by 3 | -20. The hole under the boards goes down to -31 |
| The ledge (14) | 7 by 17 | -20 |
| The valley (15) | 51 by 55 | -34. The lake goes down to -40. The north side of the shore slopes down to that, and a slope of fallen rock goes up from the bed to the mouth of the flooded tunnel. The birds stand on four banks two metres under the water |
| The flooded tunnel (20) | about 34 long | -37, full to the roof. Under each of the three air pockets the floor rises to -35.8, which is 1.2 metres below the water |
| The well (21, 22) | 3 by 4 | The bed at -38 to -39, with steps up the east side. Water at -34.6, dry steps from -34.2 to -33.2, the top at -12 |
| The hall (23) | 22 by 16, with a platform at the west end | -12, and -9 |

## What happens at each place

Only what the page leaves out, or says more loosely.

**2. The lookout.** He waits in the low tunnel at the bottom and starts up the stair when somebody reaches the north side. You meet about seven metres down, so from there it's a fall of ten metres, which costs about 30 health, and the burnt beams take 100 more. From the north-west corner, nearly two metres higher, it's about 190 in all, which kills a mage, and from low down on the east side it's just over 100. From near the top it's seventeen metres, and the fall alone takes about 370. His heavy blow staggers, as Skyrim's do, and pushes nobody. If you fall he goes down to the landing. He doesn't climb down after you.

**3. The gate.** A stack of crates, three metres long and two high, stands two metres behind it. The smugglers can't see you and you can't see them. You can hear the saw. An arrow stops on the crates.

*Why it's locked.* Safiya doesn't trust her own people alone with the bones and the money. She keeps the only key round her neck, and she bars and chains the gate on her own side. Seven of the ten work on the mine side: the lookout, the three in the bunk room, the archer and the two at the cart. When they're hungry they shout through the gate, and she lets them in to eat. They sleep on their own side. The archer has the bed in the foreman's room, and the other six take turns in the three hammocks. So they don't come in to sleep. Safiya, the big man and the Khajiit sleep in the hall, where there's a bedroll on the platform and two in the south-east corner. The crates of bones go out through the gate when she opens it.

**4. The cups.** Only the bunk room hears them. They make no difference later.

**5. The bunk room.** They're the three whose turn it is to rest. All three have 170 health. A power attack from a warrior does 58 and an arrow from hiding 133, so a sleeper doesn't die in one ordinary blow. A very good sneak thief with a dagger may manage it, because Skyrim allows that.

**6. The walkway and the archer.** She's chipping iron out of the rock, which is the tapping. That's where the three pieces in her sack come from. Four things make her notice somebody: the first use of any of the three veins in the cavern (two on the walkway and one under her ledge), landing on the burnt posts, a hit (only somebody on her ledge can hit her before she steps out), and stepping onto her ledge, where nobody can stand more than four metres from her. Nothing else does. Footsteps on the walkway, a miss, and somebody walking through the foreman's room all leave her at work. The nearest a walker comes to her in that room is about five metres. Each of the four also makes her shout, and so does her death, so that nobody can kill her too fast for it. She never leaves the ledge: the walking mesh stops at the top of the steps. She works by a stub of candle behind a spur of rock, so from the walkway you hear her and don't see her. Once she's been woken she steps through the gap beside the spur to the edge, where she can be seen and shot. The way on is the opening at the east end of the walkway. Once she's noticed you she shoots at the walkway and at the cavern floor until she's dead.

**7. The loose slab.** It falls a second and a half after the first stroke, once. It breaks up on the boards against the rock wall, so the way past is open and so is the vein. Pushing the wedge in stops it for good. The order is: kill the archer, push the wedge in, mine. Somebody who mines the first vein and goes on without the second loses three pieces of iron, and there are enough without it.

**8. The bed.** It's hers. Skyrim refuses sleep with an enemy near, so it's only of use once she's dead. The page leaves it out.

*From her ledge down to the cavern.* The plank wall is still shut, so the cart track is the way on. If the man at the brake is alive, he sees you in the tunnel and lets the cart go. You step out of its line on the cavern floor, or into the lower hole, and the wall is broken. Then you can go straight on to the valley, and you've missed only the vein at the top of the track. If he's dead, you walk up and pull the brake yourself.

**9 and 10. The man at the brake.** He's at the brake, in the open, and attacks if he sees you. There's one exception. If the archer has shouted and you then walk into the crack, he's at the far end of it with a crossbow. It's settled at the crack's first step, from where neither spot can be seen. Somebody who comes up from the cavern always finds him at the brake.

**10. The cart.** It runs 24 metres of track and 18 metres of cavern floor at 9 metres a second, a little under five seconds. It breaks the wall and stops on its side, north of the gap. It runs once. It kills anybody in its way. The alit behind the wall is three metres further on, so it isn't hit. If the man at the brake is alive and you come up the tunnel, he lets the cart go, and the wall is broken just the same. From below the lower hole you sprint back out of the tunnel and off the track. From between the holes it's ten metres at most to the lower one, a second and a half at a sprint.

**11. The man with the shovel.** He's in the upper hole the whole time, whatever the archer does, with his back to the track. Ore that fell off the carts is heaped in there and he's clearing it out. The cart passes the mouth of the hole and doesn't touch him. He attacks when somebody comes level with the hole or hits him. Somebody who runs in there from the cart finds him in the only space there is.

**12. The cavern floor.** The alit behind the wall wakes at the crash and attacks when you come within ten metres. The row of overturned carts stops arrows from the ledge.

**13. The boards.** The hole is three metres long, two wide and eleven deep, and the fall by itself takes about 65 health. The strip of solid rock along the south wall is a metre wide. The alits always use it, so it's bare rock, and dry fern leaves and grit lie thick on the boards beside it. That's the sign. The boards break once.

**14. The ledge.** Jump from the north end and you land in six metres of water. Off the front it's fourteen metres on to hard ground.

**15. The alits in the ferns.** They walk set rounds. If you shoot or hit one from a place that it can't reach (the ledge, the flat rock, the water), it runs into the ferns where you can't see it, and comes back when you come down.

**17 and 18. The pyramid.** The old mother is too wide for the doorway passage, and does the same as the others when she can't reach you. The strip is two metres wide and goes from wall to wall, so you have to jump it both ways. It doesn't move. The gloves are the Wraxu Gloves, which add to the harm of a blow struck unseen.

**20. The flooded tunnel.** Nobody is more than ten metres from air on the rope's own line. We don't say that it can't be swum in one breath, because nobody has measured how far that is. The trial decides the length: if somebody can do it easily, the tunnel gets longer and has a fourth pocket. You don't have to fight the fish. The dead end is about thirteen metres from the nearest air and the same back, so it's for people who can breathe water. If the trial shows that others can do it, that's fine too, because it's only jewels.

*In a full suit of heavy armour* you sink, and walk along the bottom. The north side of the shore slopes down to the bed of the lake, seven metres in ten. Fallen rock slopes up from the bed to the mouth of the tunnel just as steeply. From where your head goes under to the first pocket is about 24 metres. That's under five seconds at a run of 5.3 metres a second, with ten seconds of breath. How much the water slows you hasn't been measured, so the trial swim settles it. If it's too far, the top of the slope at the mouth is raised until you can stand there with your head out. Inside the tunnel a slope goes up to each pocket of air, and at the top of it you stand with your head out of the water. At the well, steps go from the bed up the east side to the dry ledge. Nobody has to take their armour off.

**21. Teeba-Lan.** An ordinary talk, which you start. He says it in the same order as the page. He tells you because he's only paid to dive and doesn't care who wins. If he's hit, the hall is warned. He doesn't fight back, and he can be killed.

**22. The well.** Fourteen seconds of sawing, twelve of quiet. The niche is nine metres up and the top is 22, so the last part is thirteen metres, about nine seconds at FreeClimb's 1.5 metres a second. The wall you climb is over the water. It's a timed danger with one thing to watch for. It isn't a puzzle.

- *Seen:* the one who looks is always the Khajiit. He runs the eight metres from the saw to the edge, which takes about a second and a half, and looks for the rest of the twelve seconds. He's back at the saw when it starts. If you're above the niche, he shouts, and two seconds later the stone falls. It kills anybody above the niche.
- *Seen once:* the sawing stops for good. He drops another stone each time you leave the niche, three in all. After the third you can climb.
- *Shot, or hit by a spell, from the water, the steps or the niche:* he has 170 health, so an archer's first arrow (133) leaves him standing and a second kills him. If he dies he falls where he stood. If he lives he steps back from the edge and stays back. Either way the big man shouts, the sawing stops and the hall is warned. The big man won't lean out himself, so no more stones fall, and it's the same if the Khajiit is hit after he has seen you. A miss does nothing by itself.
- *What that costs:* you can climb when you like, but you come out in front of everybody who's left, and Safiya shoots first. It's a fair way for an archer. They've killed one of three, or hurt him, and given up the first blow.
- *Warned,* in any of these ways: Safiya walks to the north spot, from where she can see the top of the well. The big man stands four metres south of it, and so does the Khajiit when he has no more stones to drop.
- *Not seen:* the two at the saw have their backs to you, and Safiya is at the south end of her platform, from where the skeleton hides the top of the well.

**24. The strongbox.** It's locked, it's under the water until it's wound up, and Safiya has the key. Nobody can take it from her while she's alive: it's put on her body as she dies. The handle that winds it up is beside the top of the well.

**25. The gate.** It opens once the chain is off, and stays open.

## Safiya and her crew

**The room.** The skeleton stands across the middle of the hall, eight metres long, with finished crates stacked under its ribs, so that nothing gets through up to 4.6 metres. A row of crates, waist-high, runs from its tail towards the east wall, a step south of the well. Safiya's platform is at the west end, three metres up, with steps at its south end. Somebody who climbs on to the skeleton gets no cover there.

**Where everybody is.** Safiya is at the south end of the platform. The big man and the Khajiit are at the saw bench, south of the crates. If nobody's been warned, none of the three attacks until one of them has been hit or has seen you, so the first blow is yours. Walking in front of them counts as being seen.

**Distances, by a program on the plan's squares.** From the top of the well it's 13 metres to the big man, 10 to the Khajiit and 24 to the foot of Safiya's steps. The big man is 13 metres from the steps.

**What Safiya can see.** She shoots from three spots on the platform, north, middle and south, four metres apart. She walks between them at 1.1 metres a second and takes about a second to aim, so a bolt comes every three to nine seconds. She starts at the south spot, and from there she can't see the top of the well.

| From | Of the 96 squares north of the skeleton | Of the 177 south of it |
|---|---|---|
| The north spot | 96 | 52 |
| The middle | 28 | 83 |
| The south spot | 11 | 177 |

So each side is mostly safe while she's at the other end, and stops being safe when she walks to yours. Only two squares in the hall are hidden from all three, just behind the crates, and the big man gets there in under three seconds.

**First half: the big man.** He has 460 health and the Khajiit 170. His hammer does 66 through armour and the pole 39. A warrior needs about sixteen blows, two each time the hammer misses, so about 40 seconds. An archer needs six arrows when the first is from hiding, and a mage four spells from both hands.

**Second half: Safiya.** She has 870 health. She slings the crossbow and comes down the steps when the big man falls, which takes five seconds. She also comes down if she's lost half her health. If somebody reaches her platform first, she fights them there with the sword and the hook. **If somebody is where she can't reach them,** on the skeleton, a wall or a stack of crates, she takes the crossbow up again within two seconds and shoots until they're down. The skeleton gives no cover to somebody who's on top of it. The Khajiit fights on if he's still alive.

| Her attack | What you see | What to do | The opening |
|---|---|---|---|
| Crossbow bolt, 66 through armour | It comes level. "There you are." | Get the skeleton in between | The time she takes to walk |
| Two cuts, 39 each | "One. Two." | Wait for the second | 2 blows |
| The hook, 66, a heavy blow that staggers | "Give me that." | Step to her right | 3 blows |
| A heavy blow at the end of a run, 66 | "Got you!" | Put a corner of the skeleton in her way | 3 blows |
| A drink, once, for a quarter of her health | She backs off. "Wait." | Hit her | 2.5 seconds |

**Standing still and hitting.** It doesn't work for anybody. In the open a bolt comes every five seconds, and both of the others arrive within three seconds. An archer, with 196 health, is dead at about eight seconds with the big man still up. A mage, with 172, is dead at about six. A warrior, with 268, lasts about 25 seconds and needs 40.

**Running straight at her.** It's 24 metres to the steps, about three and a half seconds at a sprint. The big man has 13 metres to go and is there first. Somebody who gets past him fights her with her sword and hook out, up there, with him behind them. It's allowed, and it's harder. If she's lost half her health by then, nothing more changes, because she has already put the crossbow down.

**Back down the well.** The water does no harm and nobody follows. Everybody keeps the health they had, and the hall is warned (22): if the Khajiit is alive he drops whatever stones he has left, and they're all facing you at the top.

**How it ends.** She dies. Nobody in the hall gives up.

## The other enemies

| Who | Health | What they do |
|---|---|---|
| The lookout (2) | 170 | A long spear, and a heavy blow that staggers |
| Three in the bunk room (5) | 170 each | Ordinary weapons |
| The archer (6, 8) | 170 | Arrows at 39 through armour |
| The man at the brake (9, 10) | 170 | The cart, or a crossbow, and then Skyrim's iron mace (`IronMace`, Skyrim.esm 013982) |
| The man with the shovel (11) | 170 | Skyrim's pickaxe, which is a weapon there (`weapPickaxe`, Skyrim.esm 0E3C16). Its shovel isn't one (`Shovel01`, 0F5D05), so he only works with that |
| Four alits (12, 13, 15) | 170 each | A bite, a run and a leap, 66 through armour |
| The old mother (17) | 460 | The same, harder |
| Four slaughterfish (20) | 60 each | A bite, about 40 |

The most who can fight you together are three.

## The numbers

| What | Number |
|---|---|
| A D3 player's health | Warrior 268, archer 196, mage 172 |
| The fall at 2, from where you meet him | About 130: 30 for the fall and 100 from the beams. At the north-west corner it's about 190. From near the top it kills anybody |
| The fall at 6 | About 130, all of it from the posts. Eight metres by itself does nothing |
| The slab (7) | 132 |
| The fall at 13 | About 65, for eleven metres |
| The fall off the front of the ledge (14) | About 200, for fourteen metres |
| The darts (18) | 114 |
| The cart (10), a stone down the well (22) | Kill |
| Breath | 10 seconds, and never more than 10 metres from air to air |
| Iron ore | Four veins of three: two on the walkway (6, 7), one in the corner at the brake (10), one under the archer's ledge (12). Three more pieces in her sack. The quest wants six |
| Gold on the way | 30 on the body at the foot of the shaft (2), 240 in the guards' chest (16), and gold ore in the hole (13) |
| The strongbox | 620 gold, jewels, moon sugar, two potions of waterbreathing and the black feathers |

Nothing follows the player's level.

## Can we build it?

**What's new here.** Only two things are made of known parts that nobody has put together before: the cart, and the frogs that stop singing near an alit. Everything else is the plain version. One small script of ours does a fixed harm wherever the page gives a figure for a trap or a fall, because Skyrim's own traps follow the player's level.

**First of all,** our place builder can't yet make one thing set off another in the same room, and nearly everything here needs that. Every dungeon in the guide waits for the same tool. The mine, the valley and the well are one indoor place, because a loading door would cut off the sound of the saw and the frogs. It never resets.

The files behind this table are [what's in Skyrim and our mods](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), [how things move](../../../../../docs/research/skyrim/moving-things.md), [the blocks we've built](../../../../../docs/design/blocks.md), [what a small place can promise](../../../../../docs/research/skyrim/minor-place-promises.md) and [how the climbing mod works](../../../../../docs/research/mods/climb-anything.md).

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| A daylit valley under the ground | One very large cave room with shafts of light under three painted holes in its roof, and a pale light over everything | **Needs a trial, before anything else here.** We've never made one this big | The same room with one hole, and darker round the edges |
| The lookout comes up the stair | Skyrim's ambush script, and its ordinary heavy blow | Skyrim does it | He waits on the landing |
| The cups on a string | Skyrim's tripwire, held cups hung in a row, a sound, and three people woken. No new model | Skyrim does it | Hanging bones |
| The archer works and takes no notice of you | Skyrim's ambush script (`masterAmbushScript`). While it waits she starts no fight, and a hit or an unseen box wakes her. The box takes in the ledge. She works at one of Skyrim's mining markers, with a pickaxe | Skyrim does it. Needs a trial, for whether she stays at her work | She stands at the edge with her back to the steps |
| She shouts a warning | The same waking plays her shout and turns on one switch, which the man at the brake reads. Her death turns it on as well | Skyrim does it | The same |
| The tapping stops and arrows come | She's woken by the first use of a vein | Skyrim does it. The vein as a switch needs a trial | An unseen box in front of the vein |
| The slab, the wedge and the heap of grit | Skyrim's rigged rockfall, set off as its other rockfalls are, with our fixed harm in a box under it. Using the wedge switches the rockfall and the box off. The grit is a held heap of rubble. What's left of the slab lies against the wall, off the way | Skyrim does it. Needs a trial, for where the pieces lie | The fallen pieces vanish in the dust |
| The man at the brake in one of two places | He's placed twice and one is switched on by the crack's first step | Skyrim does it | He's always at the brake |
| The man with the shovel | One man in the hole, with the same ambush script as the archer and an unseen box across the track outside. We haven't found a movement for shovelling in our files | Skyrim does the ambush. The shovelling needs a trial | He works at the heap with the pickaxe, at a mining marker |
| The voices ahead when nobody's been warned | A sound that plays once | Skyrim does it | The same |
| The cart | Skyrim's own cart with ore in it, slid by a script along set points. Its way is cut into ten lengths, and each kills while the cart is in it. At the end it's swapped for Skyrim's broken wagon | Made of known parts. Needs a trial | The cart drops out of sight in a cloud of dust and is heard all the way down. The ten lengths kill in the same order, and at the end the wreck and the broken wall are switched on |
| The man lets the cart go | An unseen box at the foot of the tunnel sends him to the brake if he's alive. If he's at the end of the crack, he runs the five metres | Needs a trial | The same box lets the cart go while he's alive |
| The archer shoots at somebody who has fallen | The box over the posts wakes her two seconds later | Skyrim does it | The same |
| The plank wall | Whole planks swapped for broken ones | Skyrim does it | The same |
| The falls at 2 and 6 | An unseen box over the beams or posts does our fixed harm, on top of the game's own | Skyrim does it | The same |
| The rotten boards | Whole boards swapped for broken ones by an unseen box. The walking mesh goes only along the strip of rock, so the alits keep to it. The dry leaves and the grit on the boards are held litter | Skyrim does it | The same |
| The alits | The one we hold from *King of the Murkmire*, with fixed health and bite. The mother is twice the size | Skyrim does it | The same |
| The old mother and the second alit asleep | They wait without moving until somebody comes near. Whether this alit has a lying pose hasn't been read | Needs a trial | They stand still with their backs to you |
| They don't swim after you | The lake has no walking mesh. What this alit does at deep water needs a trial | Needs a trial | They stop at the shallows, by a script |
| They run off when they can't reach you | A small script sends them to spots among the ferns | Needs a trial | They can't be hurt while you're out of reach |
| The ferns hide you | An unseen wall in each clump that stops only sight | Needs a trial | The ferns are only to look at |
| The splash brings two of them | An unseen box in the deep water wakes them and sends them to the shore | Skyrim does it | The same |
| The frogs, and where they stop | One sound in fourteen places, and a script that stops it when something big goes by. None of the places is past the flooded tunnel, so the well is quiet without a script | Made of known parts. Needs a trial | They never stop in the valley |
| The jump into the lake | A fall into six metres of water does no harm | Skyrim does it | The path |
| The dart room | The xanmeer dart ports we hold, set off by an unseen box over the strip as other traps in Skyrim are, and our fixed harm in the same box. The feathers are held ones, laid flat or standing | Skyrim does it | The same |
| Jumping the two-metre strip, and the string | An ordinary jump. Nobody has measured how far one goes in our game | Needs a trial | A narrower strip |
| The flooded tunnel | One height of water, with the roof raised in three places | Skyrim does it. Needs one trial swim, for the time it takes | A longer tunnel with a fourth pocket of air |
| Somebody in heavy armour walks along the bottom | Sink Or Swim, which we have. Slopes go down from the shore and up to the mouth of the tunnel and each pocket of air, and steps to the dry ledge | We have the mod. Needs a trial, in the same swim | The slopes go up to half a metre below the water |
| The torn net beside the rope | Held hanging fishing nets, in two pieces with a gap between them. Nothing moves and nothing stops the fish | Skyrim does it | Nets lying on the bed |
| Fighting the fish while swimming | A mod that we have allows it. It's never been seen in our game | Needs a trial. Nobody has to do it | You swim past |
| Teeba-Lan | An ordinary person with an ordinary talk, sitting on a ledge. Being hit warns the hall | Skyrim does it | Only his death warns them |
| Two people sawing, one sewing | A work movement at a bench with a saw in the cut, and another in a seat with a sail. We haven't found either in our files | Needs a trial | They stand at the bench while the sound of the saw plays. The third sits with the sail on their knees |
| Climbing the well | FreeClimb on plain rock, from dry steps, because it won't start from swimming | We have the mod. Needs a trial | A ledge half-way |
| The saw, and who looks down the well | The Khajiit goes on a round of two stops, the saw and the edge of the well, with a wait at each, as Skyrim's guards do, but at a run. The saw is heard while he's at the bench. An unseen box at the edge knows that he's there, and another in the well above the niche knows that you are. Both at once means that you've been seen | Skyrim does it. Needs a trial, for the times | He looks down at longer intervals |
| He's shot from below | Being hit ends his round and warns the hall. He gets no more stones | Skyrim does it. Needs a trial, to see that an arrow from the steps reaches him | The edge has a board along it, and he can't be hit |
| Nobody attacks when you climb out behind them | The three are held back by a script until one is hit or sees you. Skyrim's own people might notice at once | Needs a trial | They don't attack until one of them is hit or you walk into an unseen box round the saw |
| The stones | The block on the edge is switched off, and one of Skyrim's falling rocks is let go above the water. Nobody pushes anything. Two seconds after the shout, an unseen box over the wall above the niche does our fixed harm, whether the rock touches anybody or not | Skyrim does it. Needs a trial | No rock is seen falling. There's a crash and a splash, one block is gone from the edge, and the same box does the harm |
| Safiya walks between three spots | A script sends her after each shot | Needs a trial | She walks every six seconds |
| Safiya takes the crossbow up again | The same script, when the player is more than two metres above the floor and off her platform, or she can't get to them for two seconds | Needs a trial | The Khajiit keeps a bow for it and stays back in that half of the fight |
| The key can't be stolen | The script that runs as she dies puts it on her body | Skyrim does it | The same |
| Her hook | A power attack with the left hand, which staggers if her kind of body's does | Skyrim does it | An ordinary blow |
| She says a line with each attack, and drinks once | The hall's script plays the line as the attack starts. At a quarter of her health it has her step back and drink | Needs a trial | No lines and no drink. You read each attack from her body |
| She comes down when he falls | The script changes her weapons and lets her use the steps. The crossbow stays with her, so it's on her body when she dies | Skyrim does it | The same |
| The Wraxu Gloves | Held gloves with an enchantment of ours that adds to the harm of a blow from hiding. We haven't read one that does this in our files | Needs a trial | They make you harder to notice |
| The skeleton stops bolts | It's solid from the floor to 4.6 metres, with crates filling the gaps | Skyrim does it | The same |
| Arrows that fly further | A copied arrow with its own flight | Needs a trial | They do more harm instead |
| The war-captain gives her bow | One exchange with her at Kaal-Tzel. Nothing delivers it yet in our records (see the changes below) | Skyrim does it | She has it in her chest |
| The strongbox comes up | A handle, a sound, and the box is at the top. It's locked, and Safiya's key opens it | Skyrim does it | The same |
| No sleep while the archer's alive | Skyrim refuses it with an enemy near. At what distance hasn't been measured for this room | Needs a trial | The bed can't be used until she's dead |

**New things to make.** Scripts: the cart, the hall (being seen in the well, the stones, and where Safiya goes), and three small ones that other dungeons can use (a fixed harm, beasts sent away from somebody they can't reach, a sound that stops when something big goes by). Models, none of them moving: the bird standing, the sheet of pictures, the winding drum and a tree fern. The frame over the shaft is put together from Skyrim's mine scaffold, with a board that has a nine painted on it. The cart, its wreck, the low ferns, the cups, the rubble and the litter are held pieces. The spear, the pole and the hook come from the weapon mods we already have. Recordings: a saw, frogs, and the words of Safiya and Teeba-Lan.

**Try first, in this order:** the daylight valley; one thing working another in the same room; the cart; the swim, once bare and once in heavy armour; the climb and the three people at the top of it; a vein as a switch; Safiya's walking.

## What changes in our records, once this is signed off

- The quest "Smugglers in Ninth Shaft" and `mine-m17-m112` still let the player buy Safiya's peace for 200 gold, and call her a quartermaster. Both go: she fights, and she's the smugglers' leader.
- The record says nothing about who dug the mine. It gets the convicts.
- The war-captain's Bow is promised for the feathers in Kaal-Tzel's record, and nothing there gives it yet. She gets the exchange.
- The record's summary has the birds' skeletons lying round the lake. They stand in it.
- The record puts the niche with the lamp at the head of the shaft, and it's there (1).

## Review, 1 January 2027

### The first round

Two readers went through the page, the map and this file. They found about forty faults. In short: the map didn't show what the words said, several falls and traps had no end, the warnings at 9 to 11 needed a list, parts of the story couldn't be learnt in the mine, and this file still described things that had been taken out.

**What changed**

- **Ends.** Every fall, trap and bite now says what it costs, where you are, who's there and how you get back (2, 6, 7, 9, 10, 13, 14, 18, 20).
- **Iron.** Shooting the post is gone. The order is said once: the archer, the wedge, then the ore.
- **Sleepers.** A blow from hiding does several times the harm and wakes the others.
- **Warnings.** Only the archer noticing you warns the two men beyond the crack, and only one of them moves. They're the same two you meet at 10 and 11, so the smugglers add up to ten.
- **The crash.** The cart crosses the cavern and stops beside the gap, and nobody comes. The two-minute stop in the sawing is gone.
- **Story.** Convicts dug the mine. An alit came through, so the smugglers walled the tunnel. Teeba-Lan tells you about the feathers and the war-captain.
- **People.** Everybody attacks except the diver, who's only paid to dive. Safiya is the smugglers' leader, and the crew have no names.
- **The shrine.** Feathers lie on the slab too. They're whole there and trodden flat everywhere else.
- **The hall.** The saw bench has moved nearer to the well, so the first blow is really yours.
- **The map.** It shows the round stair and the open shaft, the walkway's open edge, the cart's whole way, the boards and the hole, the slab the right way round, three pockets of air, the foot of the well on its own floor, and everybody the page names.
- **Time.** It's about 40 minutes everywhere.
- **This file.** Cut: the buy-off, leave to dig, the password, the man behind the gate, three pulls on the string, pay slips, her list and numbered bones, the smuggler who ran to the gate, and the cut rope.

**What was left, and why**

- **The well's rhythm.** The lead kept it. It's a timed danger with one thing to watch for. It's no longer marked as a puzzle, and neither are the cart or the flooded tunnel.
- **The passage to Red Chimney.** It's one line at 15 and a name on the map, because our record of the place and the next mine's both have it, and the way on from there is the same.
- **The dead end in the flooded tunnel.** One line. It's something for an Argonian.
- **The climb down from the archer's ledge.** One line at 8. People will try it, and it leads back to the cart.
- **The cart and the stones still kill at once.** In this band a few things may, and you can see, hear or read about both beforehand.

### The second round

Three readers looked at it again: one for the guide's rules, one for whether it can be built, and one who walked it. Most of what was left was people or beasts doing things that made no sense when you followed them through.

**What changed**

- **The bones.** The bird is put together in the hall only to see that it's whole. It leaves in small crates, so nothing has to fit through a door that it can't.
- **The valley.** The smugglers work only from the water, and the skeletons stand in the lake. The rope is tied to one of them, not to the shore.
- **The gold.** The man who found it told nobody, and lies beside it.
- **The two men.** They're at work in the open until the archer notices you, and waiting for you after that.
- **The cart.** The beam across the rails is gone. The cart is there for whatever breaks through the wall.
- **The crack.** Its last eleven metres are straight.
- **The boards.** Alits cross on a strip of solid rock, and their footprints give it away. The hole is eleven metres deep, so the fall does its own harm.
- **Falls.** They have the game's own harm in them. From near the top of the stair it kills.
- **Shooting from safety.** The alits and the old mother run off and come back.
- **Safiya.** She starts at the end of the platform that can't see the well. Her hook only hits, and her push is gone.
- **The shrine.** The sign is fainter: the feathers on the strip aren't bent. The strip doesn't move. The gloves do what our record says.
- **Ore.** Four veins.
- **The sign before the boss.** The frogs can't be heard in the well.
- **The war-captain.** The letter names her too, so nobody depends on Teeba-Lan.
- **The gate.** Crates stand behind it.
- **The head of the shaft.** It has the white nine and the lamp in its niche.
- **The map.** Four skeletons in the lake, tree ferns drawn as ferns, the foot of the shaft marked at 17 metres, and no stub beside it.

**What was decided here**

- The beams at the bottom of the shaft take 100, so that with the fall it still comes to about 130 from halfway.
- The letter says that the collector won't buy the black feathers, because the war-captain wants them. That's also why they're still in the strongbox.
- The well keeps its rhythm, as before.

### The third round

Three readers again. What was left was mostly things that somebody could do and that nobody had followed to the end.

**What changed**

- **The man at the well.** Shooting him, or casting at him, warns the hall and ends the stones. The climb is then free, and the first blow in the last fight is lost.
- **The gate.** Safiya keeps it locked against her own people, and it says why. They shout to be let in to eat.
- **Known parts.** Six are down to two, the cart and the frogs. The slab, the darts, the diver, the saw, the lookout's push and the stones are all the plain version now.
- **Breath and heavy armour.** The page no longer says that the tunnel is too long for one breath. The floor rises to each pocket of air, and steps go up from the bed of the well.
- **The ways on.** The opening at the end of the walkway is named. The slab leaves the way and the vein open. Somebody who climbs down from the ledge is told what the man at the brake does.
- **Signs.** The lookout's wet footprints are gone, because an ambush needs none. The clawed ones at the boards needed a new model, so the boards are covered with leaves and grit and the strip is bare.
- **Seen in the place.** An open sack with gold in it lies by the dead smuggler, one picture shows the birds standing in the lake, the lamp's rim is worn, and the feathers were left for Sithis.
- **The archer's shout.** It comes as soon as she notices you, and killing her before that stops it.
- **The last fight.** The page says what happens if you run at Safiya first or drop back down the well.
- **The map.** The plank wall is open after the cart. The well has its steps, and the hall has three bedrolls.

**What was decided here, and why**

- **The workers come in to eat, and not to sleep.** The lead's order said both. There are three hammocks and a bed on their side of the gate, so they'd have no reason to.
- **The frogs stay, and the diver is plain.** He loses nothing by it. The frogs are how you find the alits in the ferns.
- **The gate's reason is told by Teeba-Lan as well,** because the page alone can't tell the player.
- **The saw keeps its times.** It's done with a guard's ordinary round of two stops.

**What was left**

- The war-captain's bow still isn't delivered by anything in our records. It's in the table.
- The quest and the record still let the player buy Safiya's peace. That changes once this is signed off.

### The fourth round

It passed its walk. The rules review had two serious faults and the builders' check one.

**What changed**

- **The man with the shovel.** He works inside the upper hole the whole time, so nothing has to move him when the cart comes. He's one placed man and the archer's shout makes no difference to him.
- **The archer.** She shouts however the fight with her starts. Leaving her alone is the quiet way, and the page says so. She's chipping iron, and she notices anybody who steps onto her ledge, within four metres of her.
- **Heavy armour.** The shore slopes down to the lake bed, and fallen rock slopes up to the mouth of the tunnel.
- **The skeleton** is put together to measure it for the crates.
- **The collector** lives in Soulrest, where our record says the bones are sold.
- **The well.** The rule about the three stones is shorter, and it says that the Khajiit is the one who looks.
- **Weapons and rows.** The mallet is an iron mace, and the man with the shovel fights with a pickaxe. New rows: the archer at work, her shout, the man with the shovel, Safiya's lines and drink, and the gloves. The rows for sawing and sewing no longer claim a movement that nobody has found.
- **Small ones.** The crack's last eleven metres are straight on the page too. The bedroll on the ledge is gone, because two alits hunt just below it. The dead sailor is only somebody who fell. The arrows in the bunk room are told apart from the shrine's black feathers. Safiya also comes down at half health. Why the merchants want the ore is said, and so is why Teeba-Lan talks. What can't be learnt from the dead smuggler is cut.
- **The writing.** No two clauses on the page are joined by a comma and "and".

**What was decided here, and why**

- **The archer's shout warns only the man at the brake.** The other one is making too much noise to hear it, which is why he's still at work.
- **The man at the brake waits in the crack only for somebody who comes through the crack.** Somebody who comes up from the cavern finds him at the brake, so he can always let the cart go.
- **The page says "upper" and "lower" hole,** because "first" depends on which way you come.

**What was left, and why**

- **The frogs that stop near an alit.** They're how you find the alits in the ferns. With the cart that makes two things of known parts, each with a plainer version. The lead kept both.
- **How far somebody in heavy armour can walk on one breath.** It's worked out at a run, and the trial swim settles it.

**After the fifth reading.** Its walk and its build reading passed. The rules reading found three things, and all are mended above:

- **Safiya takes the crossbow up again** when somebody is where she can't reach them, so climbing the skeleton isn't a safe place to kill her from.
- **Her key is put on her body as she dies,** so nobody can pick her pocket and leave without the fight.
- **The archer has no light in view.** An archer by a light across a drop is the Pitch Cut's, and with the way up the well and the gate seen early it made three jobs in common. Now you hear her and can't see her.

The harm boxes over the burnt beams and posts ask first whether the player has fallen, so walking or climbing down there costs nothing. The string tunnel is 2.6 metres high, for the jump. Nobody made the slab or the boards as a trap: they're rot, and the smugglers left them because they keep strangers out. The door that loads the mine is at the frame on the hillside, and the frogs are a recording on the hillside side of it. The string is a run of Skyrim's own trip wire.

**After the sixth reading.** Two things didn't make sense, and both are mended.

- **The archer hides only while she works.** A spur of rock is drawn on her ledge now. She works behind it, and steps out to the edge to shoot.
- **How the smugglers get past the fish.** They hung a net beside the rope. It has just torn, which is why the fish get to you, why one of the three in the bunk room is mending a net, and why Teeba-Lan is sitting at the bottom of the well instead of swimming home.

Smaller: a ledge of rock over the niche hides somebody in the well from above. The crossbow stays with Safiya. The loose rock is part of the roof, so that only the grit and the wedge give it away.
