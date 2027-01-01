# Ninth Shaft

The page (`../../pages/plain.js`) is the design. This file adds what a builder needs: the plan, the numbers, the fights and how each thing is done in the game. Places have the page's numbers.

![The plan](ninth-shaft.svg)

**Kind.** A plain place: an old iron mine with smugglers in it. **Where.** `mine-m17-m112`, on Cape Percar in Mudmire. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** About 40 minutes.

**In a sentence.** The last giant birds in Black Marsh were shot in a valley at the bottom of this mine, and the smugglers who live here now are selling the bones.

**Why it's longer than an ordinary mine.** Our record of the place puts a valley under it, with a lake, a strongbox, a pyramid and a passage to another mine. Each of the three parts is moved through in its own way: on foot in the dark, on foot in daylight, and under water.

## The answers

1. **What somebody tells a friend.** "There's a valley at the bottom of the mine with skeletons in it as big as houses. Then I climbed up a well while they were sawing over my head, and came out beside another one."
2. **The best moment.** The ledge (14). After a long time in the dark you walk out into daylight, fourteen metres above a green valley with a lake in it.
3. **How it looks.** A black three-legged frame with an iron wheel at the top and a white nine on its crossbeam, in a ring of tree ferns on a hillside. The mine is lit by a few ship's lanterns. The shape that's only here is the bird: ribs like a boat's, a neck six metres long and black quills as long as an arm.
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
| The alits come up the tunnel from the valley, along the strip of rock beside the boards. A young one, small enough for the crack, got all the way up to the hall. Since then the smugglers have barred the gate. They nailed the tunnel shut as well, and keep an ore cart ready to kill anything that breaks through | The gate (3), the plank wall and the cart (10), the bare strip beside the littered boards (13), Teeba-Lan (21) |
| Since then they've worked in the valley only from the water, because the alits don't swim. They swim out through the flooded tunnel, bring the bones back along a rope and wind them up the well. They've put one bird together in the hall, to measure it for the crates. It leaves in them piece by piece, up the stair | The rope (19), the hall (23) |
| Safiya went ashore once and took the black feathers from the pyramid. The war-captain at Kaal-Tzel wants them back | The letter (8), the empty shelf (18), Teeba-Lan (21) |
| Argonians left feathers in the pyramid for Sithis. The watchers of Kaal-Tzel still touch the lamp at the head of the shaft when they pass | The feathers (18), the worn rim of the lamp (1) |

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

**The rooms.** Sizes are in metres. "High" is from the floor to the roof.

| Place | Size | Floor at | High | Shape, and the way through | Light | Cover |
|---|---|---|---|---|---|---|
| The shaft (2) | 12 by 12 | 0 down to -12. The burnt beams are at -17 | 19, open to the sky | A square well. Down a stair round the inside | Daylight, less of it as you go down | None. The rock wall at your side keeps you from being knocked off |
| The landing and the gate (3) | 8 by 2 | -12 | 2.4 | A short corridor with the gate at one end | Lamplight through the gate | The crates behind the gate stop arrows |
| The string passage (4) | 2 wide, 10 long | -12 | 2.6 | Turns twice | What comes from the bunk room | The corners |
| The bunk room (5) | 12 by 10 | -12 | 2.6 | Low and wide. Round the edge | One ship's lantern | Props and hammocks. They hide you and stop no arrows |
| The walkway (6, 7) | 18 by 2 | -12 | 7 | A long shelf with one side open | Almost dark | Two empty carts, 1.5 high. They hide somebody who crouches close behind them |
| The foreman's room (8) | 8 by 7 | -12 | 2.6 | A plain square room. Straight across | Dark | Needs none |
| The archer's ledge (8) | 5 by 4 | -10.2 | 4.2 | A shelf with its west side open | A stub of candle | The spur, 2.4 high. It hides her until she steps out |
| The crack (9) | 1 wide, 22 long | -12 | 1.9 | Turns four times, and no stretch of it is longer than six metres | Dark | The corners |
| The top of the track (10) | 10 by 11 | -12 | 5 | A square room with a slope going down from one corner | One ship's lantern | The winding drum and the cart stop bolts |
| The sloping tunnel (11) | 24 by 3 | -12 down to -20 | 2.6 | Straight, because the cart has to run down it | Dark | The lower hole. The upper one has a man in it |
| The great cavern (12) | 18 by 19 | -20 | 15 | Round and high. Across the bottom of it | Almost dark | A row of overturned carts stops arrows from the ledge |
| The tunnel to the valley (13) | 25 by 3 | -20. The hole goes down to -31 | 2.8 | Straight, because the cart runs on into it. The way narrows to a metre beside the boards | Daylight at the far end | None |
| The ledge (14) | 7 by 17 | -20 | 12 | A balcony | Daylight | None. Nothing down there can shoot |
| The valley (15) | 51 by 55 | -34. The lake goes down to -40 | 26 | Wide open, with thickets | Daylight through three holes in the roof | Thickets hide you. The flat rock (16) is out of reach |
| The shrine (18) | 6 by 6 | -34 | 3 | A small square room with a strip across it | What comes in at the door | None |
| The flooded tunnel (20) | about 34 long | -37 | 2.2, and 2.4 in the wide room | Bends, with a wide room halfway | Dark, with white rags | None |
| The well (21, 22) | 3 by 4 | The bed at -38 to -39. Water at -34.6, the top at -12 | 22.6 above the water | Straight up | Lamplight at the top | The niche, nine metres up |
| The hall (23) | 22 by 16 | -12, and -9 on the platform | 8 | A big square room with the skeleton across the middle | The brightest room in the mine | The skeleton and the crates. See "Safiya and her crew" |

The north side of the lake shore slopes down to the bed, and a slope of fallen rock goes up from there to the mouth of the flooded tunnel. The birds lie on four banks two metres under the water. Under each air pocket the floor rises to -35.8, which is 1.2 metres below the water.

## What was looked at, and what came of it

| Where | What was found | What it's used for here |
|---|---|---|
| H. G. Nicholls, [*Iron Making in the Olden Times*](https://www.gutenberg.org/ebooks/24330), on old iron mines in limestone | Tight ways that suddenly open into great vaults where the ore was | The great cavern, and the crack |
| Agricola, [*De Re Metallica*](https://www.gutenberg.org/ebooks/38015), on mines in 1556 | The way for people is kept apart from the way for ore, and the hauling machines stand at the head of the slope | The stair and the track, and the winding drum (10) |
| The mine-safety pages of the United States' [National Park Service](https://www.nps.gov/subjects/abandonedminerallands/index.htm) and [Bureau of Land Management](https://www.blm.gov/programs/public-safety-and-fire/abandoned-mine-lands) | Falls kill most people in old mines. Old floors are planks laid over holes, and rot. Old timber drops its load when it's touched | The boards (13), the loose rock on its post (7) |
| Embershard Mine and Halted Stream Camp in Skyrim ([our study](../../../../../docs/research/dungeon-design/v2/skyrim-morrowind.md)) | One big room crossed at several heights, so that you see where you'll be later | The cavern is crossed at the top and then at the bottom |
| Shulk Egg Mine and the smugglers' caves in Morrowind (the same study) | People live in the mine, and there's a way through the water | The bunk room, and the flooded tunnel |
| Blighttown in Dark Souls ([Source Gaming](https://sourcegaming.info/2024/08/17/center-stage-blighttown-dark-souls/)) and the Smithing Grounds in Demon's Souls ([Gamepressure](https://www.gamepressure.com/demons-souls-remake/smithing-grounds-2-1/z1e8bb)) | Planks with no rail, and somebody who shoots at you while you mind your feet | The walkway and the archer |
| Our [study of cover](../../../../../docs/research/dungeon-design/v2/cover.md) | Cover works when something makes you leave it | Safiya walks to a new place after each bolt |

**Variants.** The one that was kept is first.

| For | Kept | Dropped, and why |
|---|---|---|
| The runaway cart | It comes once. You send it yourself or make the smuggler send it, and it opens the way on. It's close to Auriza Hero's Grave in Elden Ring, where chariots roll down a slope with niches in it. There they never stop | A cart to ride, because we can't yet carry a player on something that moves. A cart that goes round and round, because nobody would do that. A second one behind the first, because the joke works once |
| The falling roof | It falls when you dig under it | A wire that pulls out a prop, because the cups already use a string. A fall when somebody walks underneath, because nothing in the mine would set that off. Shooting the post, because it made the order of things hard to follow |
| The barred gate | Barred against the alits | A password, and a man behind it to talk to, because both were more to explain. Locked by Safiya against her own people, because that's the Pitch Cut |
| The archer | She's heard and can't be seen until she steps out | An archer by a light, because that's the Pitch Cut. A shout that moved another man, because it took a list to follow |
| The way past Safiya | You fight her | Buying her off and a leave to dig, because the quest wants her dead |

## What happens at each place

Only what the page leaves out, or says more loosely.

**2. The man with the spear.** He waits in the low tunnel at the bottom and starts up the stair when somebody reaches the north side. You meet about seven metres down, so from there it's a fall of ten metres, which costs about 30 health, and the burnt beams take 100 more. From the north-west corner, nearly two metres higher, it's about 190 in all, which kills a mage, and from low down on the east side it's just over 100. From near the top it's seventeen metres, and the fall alone takes about 370. His heavy blow staggers, as Skyrim's do, and pushes nobody. If you fall he goes down to the landing. He doesn't climb down after you.

**3. The gate.** A bar on the hall side and nothing else: no chain and no lock. A stack of crates, three metres long and two high, stands two metres behind it. The smugglers can't see you and you can't see them. You can hear the saw. An arrow stops on the crates.

*Who's on which side.* Seven of the ten work on the mine side: the man with the spear, the three in the bunk room, the archer and the two at the cart. They shout through the gate to be let in to eat, and they sleep on their own side. The archer has the bed in the foreman's room, and the other six take turns in the three hammocks. Safiya, the big man and the Khajiit sleep in the hall, where there's a bedroll on the platform and two in the south-east corner. The crates of bones go out through the gate.

**4. The cups.** Only the bunk room hears them. They make no difference later.

**5. The bunk room.** They're the three whose turn it is to rest. The one who's awake is making a new net for the flooded tunnel (20). All three have 170 health. A power attack from a warrior does 58 and an arrow from hiding 133, so a sleeper doesn't die in one ordinary blow. A very good sneak thief with a dagger may manage it, because Skyrim allows that.

**6. The walkway and the archer.** She's chipping iron out of the north wall of her ledge, which is the tapping. That's where the three pieces in her sack come from. Four things make her notice somebody: the first use of any of the three veins in the cavern (two on the walkway and one under her ledge), landing on the burnt posts, a hit, and stepping onto her ledge. Nothing else does. Footsteps, a miss, and somebody walking through the foreman's room all leave her at work. The straight way through that room is six metres from her, with rock between. She never leaves the ledge: the walking mesh stops at the top of the steps. Once she's been woken she steps through the gap at the south end of the spur to the edge. She stays there and shoots at the walkway and at the cavern floor until she's dead.

*Where she stands.* The spur runs along the open west edge of the ledge, 2.5 metres long (y 48 to 50.5), 0.8 thick and 2.4 high. She works behind it at (72.5, 48.9) and shoots from the gap at (70.3, 51.2). A program drew lines from the eyes of somebody standing on each square to twelve heights and nine spots round her body:

| From | Squares | See any part of her at work | Without the spur | Can be shot from the gap |
|---|---|---|---|---|
| The walkway | 42 | **0** | 24, counting the opening | 38. The four she can't reach are the last two metres |
| The opening at its east end | 4 | **0** | | 0 |
| The cavern floor | 285 | 1, at the foot of the far south wall | 122 | 255 |

The lines are the same from her side, so she can't see the walkway while she works. Somebody crouching close behind either cart on the walkway is hidden from the gap. So is somebody close behind the overturned carts below.

**7. The loose slab.** It falls a second and a half after the first stroke, once. It breaks up on the boards against the rock wall, so the way past is open and so is the vein. Pushing the wedge in stops it for good. The order is: kill the archer, push the wedge in, mine. Somebody who mines the first vein and goes on without the second loses three pieces of iron, and there are enough without it.

**8. The bed.** It's hers. Skyrim refuses sleep with an enemy near, so it's only of use once she's dead. The page leaves it out.

*From her ledge down to the cavern.* The plank wall is still shut, so the cart track is the way on. If the man at the brake is alive, he sees you in the tunnel and lets the cart go. You step out of its line on the cavern floor, or into the lower hole, and the wall is broken. Then you can go straight on to the valley, and you've missed only the vein at the top of the track. If he's dead, you walk up and pull the brake yourself.

**9 and 10. The man at the brake.** He's always at the brake, whatever happened before. He has a crossbow in his hands and attacks when he sees you, out of the crack or up the track. The mouth of the crack is six metres from him. If you come up the track he lets the cart go first. The man with the shovel doesn't come up to help: he only attacks somebody who comes level with his hole.

**10. The cart.** It runs 24 metres of track and 18 metres of cavern floor at 9 metres a second, a little under five seconds. It breaks the wall and stops on its side, north of the gap. It runs once. It kills anybody in its way. The alit behind the wall is three metres further on, so it isn't hit. If the man at the brake is alive and you come up the tunnel, he lets the cart go, and the wall is broken just the same. From below the lower hole you sprint back out of the tunnel and off the track. From between the holes it's ten metres at most to the lower one, a second and a half at a sprint.

**11. The man with the shovel.** He's in the upper hole the whole time, with his back to the track. Ore that fell off the carts is heaped in there and he's clearing it out. The cart passes the mouth of the hole and doesn't touch him. He attacks when somebody comes level with the hole or hits him. Somebody who runs in there from the cart finds him in the only space there is.

**12. The cavern floor.** The alit behind the wall wakes at the crash and attacks when you come within ten metres. The row of overturned carts stops arrows from the ledge.

**13. The boards.** The hole is three metres long, two wide and eleven deep, and the fall by itself takes about 65 health. The strip of solid rock along the south wall is a metre wide. The alits always use it, so it's bare rock, and dry fern leaves and grit lie thick on the boards beside it. That's the sign. The boards break once.

**14. The ledge.** Jump from the north end and you land in six metres of water. Off the front it's fourteen metres on to hard ground.

**15. The alits in the ferns.** They walk set rounds. If you shoot or hit one from a place that it can't reach (the ledge, the flat rock, the water), it runs into the ferns where you can't see it, and comes back when you come down.

**17 and 18. The pyramid.** The old mother is too wide for the doorway passage, and does the same as the others when she can't reach you. The strip is two metres wide and goes from wall to wall, so you have to jump it both ways. It doesn't move. The gloves are the Wraxu Gloves, which add to the harm of a blow struck unseen.

**20. The flooded tunnel.** Nobody is more than ten metres from air on the rope's own line. We don't say that it can't be swum in one breath, because nobody has measured how far that is. The trial decides the length: if somebody can do it easily, the tunnel gets longer and has a fourth pocket. You don't have to fight the fish. Somebody who wants to has a dry ledge of rock beside the second pocket, where nothing in the water can hold them under. The dead end is about thirteen metres from the nearest air and the same back, so it's for people who can breathe water. If the trial shows that others can do it, that's fine too, because it's only jewels.

*In a full suit of heavy armour* you sink, and walk along the bottom. The north side of the shore slopes down to the bed of the lake, seven metres in ten. Fallen rock slopes up from the bed to the mouth of the tunnel just as steeply. From where your head goes under to the first pocket is about 24 metres. That's under five seconds at a run of 5.3 metres a second, with ten seconds of breath. How much the water slows you hasn't been measured, so the trial swim settles it. If it's too far, the top of the slope at the mouth is raised until you can stand there with your head out. Inside the tunnel a slope goes up to each pocket of air, and at the top of it you stand with your head out of the water. At the well, steps go from the bed up the east side to the dry ledge. Nobody has to take their armour off.

**21. Teeba-Lan.** An ordinary talk, which you start. What he says about calling up before a climb explains how the divers get home, past the stones. It gives you nothing to do, because the two at the top don't know your voice. He says it in the same order as the page. He tells you because he's only paid to dive and doesn't care who wins. If he's hit, the hall is warned. He doesn't fight back, and he can be killed.

**22. The well.** Fourteen seconds of sawing, twelve of quiet. The niche is nine metres up and the top is 22, so the last part is thirteen metres, about nine seconds at FreeClimb's 1.5 metres a second. The wall you climb is over the water. It's a timed danger with one thing to watch for. It isn't a puzzle.

- *Seen:* the one who looks is always the Khajiit. He runs the eight metres from the saw to the edge, which takes about a second and a half, and looks for the rest of the twelve seconds. He's back at the saw when it starts. If you're above the niche, he shouts, and two seconds later the stone falls. It kills anybody above the niche.
- *Seen once:* the sawing stops for good. He drops another stone each time you leave the niche, three in all. After the third you can climb.
- *Shot, or hit by a spell, from the water, the steps or the niche:* he has 170 health, so an archer's first arrow (133) leaves him standing and a second kills him. If he dies he falls where he stood. If he lives he steps back from the edge and stays back. Either way the big man shouts, the sawing stops and the hall is warned. The big man won't lean out himself, so no more stones fall, and it's the same if the Khajiit is hit after he has seen you. A miss does nothing by itself.
- *What that costs:* you can climb when you like, but you come out in front of everybody who's left, and Safiya shoots first. It's a fair way for an archer. They've killed one of three, or hurt him, and given up the first blow.
- *Warned,* in any of these ways: Safiya walks to the north spot, from where she can see the top of the well. The big man stands four metres south of it, and so does the Khajiit when he has no more stones to drop.
- *Not seen:* the two at the saw have their backs to you, and Safiya is at the south end of her platform, from where the skeleton hides the top of the well.

**24. The strongbox.** It's locked, it's under the water until it's wound up, and Safiya has the key, which opens nothing else. Nobody can take it from her while she's alive: it's put on her body as she dies. The handle that winds it up is beside the top of the well.

**25. The gate.** Anybody in the hall can lift the bar, in the middle of the fight too. It stays open. Somebody who leaves that way finds the three in the hall warned when they come back, as if they'd been seen in the well.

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

**How many openings it takes.** She has 870 health and gets a quarter of it back with the drink, so it's about 1,090 in all. By the guide's figures for this band that's 38 blows for a warrior, 17 for an archer and 19 for a mage. Her openings give a warrior two or three blows each, so about 15 of them. At one every six to eight seconds that's a minute and a half to two minutes, which is what the guide asks of a boss in this band. Somebody who brings her down from the platform by taking half her health needs about eight.

**Standing still and hitting.** It doesn't work for anybody. In the open a bolt comes every five seconds, and both of the others arrive within three seconds. An archer, with 196 health, is dead at about eight seconds with the big man still up. A mage, with 172, is dead at about six. A warrior, with 268, lasts about 25 seconds and needs 40.

**Running straight at her.** It's 24 metres to the steps, about three and a half seconds at a sprint. The big man has 13 metres to go and is there first. Somebody who gets past him fights her with her sword and hook out, up there, with him behind them. It's allowed, and it's harder. If she's lost half her health by then, nothing more changes, because she has already put the crossbow down.

**Back down the well.** The water does no harm and nobody follows. Everybody keeps the health they had, and the hall is warned (22): if the Khajiit is alive he drops whatever stones he has left, and they're all facing you at the top.

**How it ends.** She dies. Nobody in the hall gives up.

## The other enemies

| Who | Health | What they do |
|---|---|---|
| The man with the spear (2) | 170 | A long spear, and a heavy blow that staggers |
| Three in the bunk room (5) | 170 each | Ordinary weapons |
| The archer (6, 8) | 170 | Arrows at 39 through armour |
| The man at the brake (9, 10) | 170 | The cart, a crossbow, and then Skyrim's iron mace (`IronMace`, Skyrim.esm 013982) |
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

## Branches

| If they | Dead? | Where, and with what | How they go on | What's missed |
|---|---|---|---|---|
| Fall off the stair (2) | Hurt, about 130. Dead from near the top, or if they were hurt already | The foot of the shaft, with a body that has 30 gold | Climb five metres to the landing, where the man with the spear is | Nothing |
| Fall or jump off the walkway (6) | Hurt, about 130 | The cavern floor, with the archer shooting | Up the rock to her ledge, or up the cart track | 7, 8 and 9, unless they go back |
| Leave the archer alone (8) | No | The crack | The brake | Three pieces of iron in her sack. The veins in the cavern can be dug while she shoots |
| Climb down from her ledge (8) | No | The cavern floor | Up the cart track, and the man sends the cart | The third vein |
| Are on the track when the cart comes (10, 11) | Yes, if it touches them | | The lower hole, or off the track | Nothing. The wall is broken just the same |
| Fall through the boards (13) | Hurt, about 65 | A hole with gold ore in it | Climb out on either side | Nothing. They've gained the gold ore |
| Step off the front of the ledge (14) | Most are. About 200 | The valley floor | On foot | Nothing |
| Jump into the lake (14) | No | Deep water, with two alits on the shore | The rope | The chest and the shrine, unless they go ashore |
| Come in from Red Chimney (15) | No | The valley | The lake, the tunnel and the well | The upper mine, until they open the gate |
| Swim up the dead end (20) | Only if they stay too long | The flooded tunnel | Back to the air | Nothing. They've gained the jewels |
| Are seen in the well, or shoot the Khajiit (22) | Only if a stone finds them above the niche | The niche or the water | Up, when the stones are gone | The first blow |
| Drop back down the well (23) | No | The water | Up again, with the hall warned | The first blow |
| Go out by the gate in the fight (23) | No | The landing | Back in by the gate, with the hall warned | The strongbox, unless they come back |

## Can we build it?

**What's new here.** Only two things are made of known parts that nobody has put together before: the cart, and the frogs that stop singing near an alit. Everything else is the plain version. One small script of ours does a fixed harm wherever the page gives a figure for a trap or a fall, because Skyrim's own traps follow the player's level.

**First of all,** our place builder can't yet make one thing set off another in the same room, and nearly everything here needs that. Every dungeon in the guide waits for the same tool. The mine, the valley and the well are one indoor place, because a loading door would cut off the sound of the saw and the frogs. It never resets.

The files behind this table are [what's in Skyrim and our mods](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), [how things move](../../../../../docs/research/skyrim/moving-things.md), [the blocks we've built](../../../../../docs/design/blocks.md), [what a small place can promise](../../../../../docs/research/skyrim/minor-place-promises.md) and [how the climbing mod works](../../../../../docs/research/mods/climb-anything.md).

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| A daylit valley under the ground | One very large cave room with shafts of light under three painted holes in its roof, and a pale light over everything | **Needs a trial, before anything else here.** We've never made one this big | The same room with one hole, and darker round the edges |
| The man with the spear comes up the stair | Skyrim's ambush script, and its ordinary heavy blow | Skyrim does it | He waits on the landing |
| The cups on a string | Skyrim's tripwire, held cups hung in a row, a sound, and three people woken. No new model | Skyrim does it | Hanging bones |
| The archer works and takes no notice of you | Skyrim's ambush script (`masterAmbushScript`). While it waits she starts no fight, and a hit or an unseen box wakes her. The box takes in the ledge. She works at one of Skyrim's mining markers, with a pickaxe, behind the spur | Skyrim does it. Needs a trial, for whether she stays at her work | She stands still behind the spur while the sound of a pickaxe plays |
| The tapping stops and arrows come | She's woken by the first use of a vein, and goes to a marker in the gap | Skyrim does it. The vein as a switch and the walk to the gap need a trial | An unseen box in front of the vein. She can shoot from anywhere on the ledge |
| The slab, the wedge and the heap of grit | Skyrim's rigged rockfall, set off as its other rockfalls are, with our fixed harm in a box under it. Using the wedge switches the rockfall and the box off. The grit is a held heap of rubble. What's left of the slab lies against the wall, off the way | Skyrim does it. Needs a trial, for where the pieces lie | The fallen pieces vanish in the dust |
| The man with the shovel | One man in the hole, with the same ambush script as the archer and an unseen box across the track outside. We haven't found a movement for shovelling in our files | Skyrim does the ambush. The shovelling needs a trial | He works at the heap with the pickaxe, at a mining marker |
| The cart | Skyrim's own cart with ore in it, slid by a script along set points. Its way is cut into ten lengths, and each kills while the cart is in it. At the end it's swapped for Skyrim's broken wagon | Made of known parts. Needs a trial | The cart drops out of sight in a cloud of dust and is heard all the way down. The ten lengths kill in the same order, and at the end the wreck and the broken wall are switched on |
| The man lets the cart go | An unseen box at the foot of the tunnel, which works while he's alive | Needs a trial | The same |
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
| Two people sawing, one making a net | A work movement at a bench with a saw in the cut, and another in a seat with a net. We haven't found either in our files | Needs a trial | They stand at the bench while the sound of the saw plays. The third sits with the net on their knees |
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
| The iron gate | A gate that opens from the hall side only, by its bar | Skyrim does it | The same |
| No sleep while the archer's alive | Skyrim refuses it with an enemy near. At what distance hasn't been measured for this room | Needs a trial | The bed can't be used until she's dead |

**New things to make.** Scripts: the cart, the hall (being seen in the well, the stones, and where Safiya goes), and three small ones that other dungeons can use (a fixed harm, beasts sent away from somebody they can't reach, a sound that stops when something big goes by). Models, none of them moving: the bird standing, the sheet of pictures, the winding drum and a tree fern. The frame over the shaft is put together from Skyrim's mine scaffold, with a board that has a nine painted on it. The cart, its wreck, the low ferns, the cups, the rubble and the litter are held pieces. The spear, the pole and the hook come from the weapon mods we already have. Recordings: a saw, frogs, and the words of Safiya and Teeba-Lan.

**Try first, in this order:** the daylight valley; one thing working another in the same room; the cart; the swim, once bare and once in heavy armour; the climb and the three people at the top of it; a vein as a switch; Safiya's walking.

## What changes in our records, once this is signed off

- The quest "Smugglers in Ninth Shaft" and `mine-m17-m112` still let the player buy Safiya's peace for 200 gold, and call her a quartermaster. Both go: she fights, and she's the smugglers' leader.
- The record says nothing about who dug the mine. It gets the convicts.
- The war-captain's Bow is promised for the feathers in Kaal-Tzel's record, and nothing there gives it yet. She gets the exchange.
- The record's summary has the birds' skeletons lying round the lake. They lie in it, half under the water.
- The record has the smugglers' store sunk in the flooded side gallery. The strongbox hangs in the well, which is the end of that gallery.
- The record doesn't say what the gate is for. It gets the young alit.
- The record puts the niche with the lamp at the head of the shaft, and it's there (1).

## Review, 1 January 2027

Seven readings. What changed in each of the first six is in the file's history and in [rounds.md](rounds.md). These are the decisions from them that still hold, where the page doesn't give the reason:

- **The well keeps its rhythm.** It's a timed danger with one thing to watch for. The saw keeps its times by a guard's ordinary round of two stops.
- **The cart and the stones kill at once.** In this band a few things may, and you can see, hear or read about both beforehand.
- **The passage to Red Chimney** is one line, because the records of both places have it.
- **The frogs stop near an alit.** They're how you find the alits in the ferns. With the cart that makes two things of known parts, each with a plainer version.
- **The beams at the foot of the shaft take 100,** so that with the fall it comes to about 130 from halfway.
- **The smugglers come in to eat, and not to sleep,** because they have three hammocks and a bed on their own side.
- **The bird is put together in the hall** to measure it for the crates. It leaves in pieces.
- **The harm over the beams and the posts** asks first whether the player has fallen, so climbing down there costs nothing.
- **Nobody made the slab or the boards as a trap.** They're rot, and the smugglers left them because they keep strangers out.
- **Safiya takes the crossbow up again** when somebody is where she can't reach them, and her key is put on her body as she dies, so there's no safe perch and no way to pick her pocket.
- **How far somebody in heavy armour can walk on one breath** is worked out at a run. The trial swim settles it.

**After the seventh reading.**

- **The archer is out of sight while she works.** The figures are under 6. The boulder is gone, and the spur runs along the edge of her ledge. The carts are 1.5 metres high now, because at 1.1 they didn't hide somebody crouching behind them from that height.
- **Her shout is gone.** The man at the brake is always at the brake.
- **The divers call up before they climb.** Teeba-Lan says it.
- **The gate is barred against the alits.** It has no chain and no lock, anybody in the hall can open it, and Safiya's key is only for the strongbox. It was a young alit that got in, because a grown one is too wide for the crack.
- **The crack turns four times.** The sloping tunnel and the tunnel to the valley stay straight, because the cart has to run through the one and into the other.
- **The net** that's being made in the bunk room is for the flooded tunnel.
- **Smaller.** The birds lie half under the water, the frame has three legs and a wheel, Red Chimney is a quarry, the convicts scratched the pictures, and 8 and 22 are shorter.
- **New here:** what was looked at, the table of rooms, the branches, and how many openings Safiya's fight takes.

**What was left, and why.** The frogs stay, for the reason above. 23 is still the longest stop, because every way that the last fight can go is told there.

**After the eighth reading.** The gate can be opened from the hall before Safiya is dead, and that stays. It's the short way back to the fight for somebody she has killed. She's still there, and so is everything worth having. The guide (section 9) says so now.

**After the closing walk.** No place scored under 8. One thing was owed: a dry ledge to fight the fish from, now beside the second pocket of air. Nobody has read the page again since that last change.
