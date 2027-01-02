# Xal-Bok, the House of the Eye

Place `outpost-9-m85`, an island in Lake Ulaish. A major dungeon in Wild country (D2), for a character of about level 15. Thirteen puzzles that everybody has to solve, a miniboss and a boss in three stages. Two to three hours for somebody who doesn't know it, which nobody has timed.

On the page some puzzles and rooms have other names, because these ones give the answer away: 3 is "The hatching hall", 5 "The flooded room", 8 "The bolt under the bars", 9 "The post with no lever" and 12 "The key with a drop on it". On its maps the raft hall is the flooded room, the burning place is the black bay and the slime room is the pillared room.

Heights are in metres from the face of the lake (0). The maps are drawn with the front at the bottom, so "south" is the side you stand on. In the game the building is turned so that its front faces south-east, towards Truowa. Every size comes from `make_plan.js`, which also writes `plan.json` (49 spaces, 51 ways, 3,644 states played, no fault) and [the section](section.svg).

## The seven answers

| Question | Answer |
|---|---|
| **What's it about?** | A floating god is the only bridge in the house and you move him by moving the water |
| **What would you tell a friend?** | "You walk in through his mouth and out through his back. Later you walk over the top of his head. At the end you climb down his throat and he carries you out" |
| **What does the player do?** | They bring the god to the floor they need, go through him and work out what each floor's rooms want |
| **What's the best moment?** | They fill the well to the top and his mouth meets a blank wall. The path that's been running off the edge of the ledge since they came in now runs on over the top of his head |
| **What changes halfway?** | They get a maul that breaks clay. Red clay has shut doors, covered a keyhole and held back water since the front door, and at the very end they're standing on it |
| **What's the danger?** | Falls, darts, blades, the bones of the people who served here, things that live in the water, a wamasu |
| **How does it end?** | They let the lake into the wamasu's hole and it comes out. Then the hole chokes and the water won't stop |

## The water, in one sentence

**Pull a lever and the god comes to the floor you're on. Pull it again and he goes down one floor.**

There are three heights and two levers. The low floor has no lever, because he's there when both are down.

| | Low | High | Brim |
|---|---|---|---|
| The water | -18 | -9 | 0, as high as the lake |
| The floor of his mouth, 1 above the water | **-17: the low floor** | **-8: the high floor** | 1: bare wall |
| The top of his head, 7 above | -11 | -2 | **7: the ledge** |
| The way in between his coils, 2 to 4 below | In the collar, shut | -11 to -13, open | -2 to -4 |
| The underside of his coils, 10 below | -28, sitting on the lip | -19 | -10 |
| **The high lever**, in the watching room on the high floor | Brings him to high | Lets him down to low | Under water. It won't move: the top lever's holding it |
| **The top lever**, in the watching room on the ledge. It has no handle until they find it | Brings him to the brim | Brings him to the brim | Lets him down to high |

The same water stands at the same height everywhere it's joined. Two more things are true all through the house: **wood floats**, and **red clay seals things until somebody breaks it**.

**How it works.** With both levers down the lake is shut out and the drain at the bottom is open; with the high one up it's the other way round and the water stops at -9, where a slot in the wall carries off the rest. The top lever takes the high one up with it and shuts that slot too, so the water goes on rising until it's level with the lake.

**Where it goes.** Out by the drain, along a pipe to the beast's hole and through a grating into the deep cave, a hollow that a dead Hist's roots left. From there it soaks away. The cave is 60 by 60 by 13. Everything that the well and its halls hold at the brim is at most 23,600 cubic metres, which raises the cave by about six and a half.

### What he is

A serpent in coils, carved of swamp cypress and blackened with pitch. He's 12 metres wide, 16 from front to back and 17 high and ten of those are under the water. He floats because wood is lighter than water. **He's hollow.** A shaft 7 metres across goes down through his coils and it's open at the bottom. So while he floats the water stands inside him as high as it does outside. When he sits on the lip at the bottom of the well he's a stopper in a bath: the water outside him can't get past, but inside him it runs away down the drain.

His mouth is 5 metres wide and 2.6 high. Behind his eyes, over the roof of his mouth, there's a small chamber with a floor of its own. The top of his head is flat, with a crest of carved wooden feathers 2 metres high standing along the front edge.

### The well

16 metres by 16.8 with upright walls. At +13 it's closed by the floor of the great stone bowl that the pyramid carries, where a barred hole 5 metres across lets daylight and rain fall in on him. It's lined with the smooth, shiny, dark stone that can't be climbed, which looks the same everywhere in the province. He has 2 metres of water on each side and 0.4 in front and behind and he runs on four bronze rails that keep him straight. At -20 there's a shelf. Below that the collar is his own shape, down to the lip at -28. Under the lip is the foot of the well, with its floor at -33.

**The stair.** One stone stair goes down beside the well on the west, from the ledge to the shelf at -20, with an arch at every floor. However high the water is, the stair comes up out of it. So it's the way out of the well at all three heights. Somebody in heavy armour sinks to the shelf, walks to the lowest arch and up.

### How he moves

**There are three of him, one at each height, and only one is ever there.** Each lever stands in a **watching room**: a stone room with a bronze gate for a door and a barred slot that looks into the well. When the lever's pulled the gate falls and so does a bronze shutter over the slot. They hear water roar and timber groan and the floor shakes. Five seconds later, however far he's come, both lift. He's there, with water running off him. The water, the raft and he are changed for the ones that belong to the new height while the shutter's down. The room can't be left while it happens. So when a lever's pulled nobody's ever on him, in him or beside him.

If a trial shows that one piece this size can slide with the water, the shutter stays up and they watch him come. Nothing else changes.

A companion who isn't in the watching room is brought there when the gate drops. No creature ever crosses him.

*On an ordinary day:* children ran out to jump on him as he came up. After one was lost, the priests hung the gates. The last keeper's scroll speaks of it.

### Nobody gets round him

| Who | What stops them |
|---|---|
| A climber | The well's lining, all round, from the shelf to the bars. He's made the same way and can't be climbed either |
| A jumper | It's 16.8 metres from the south side to the north. At low, from the high floor onto his head is a fall of 3 and all it leads to is the low floor. At high, from the ledge onto his head is 9, which hurts a little and leads to the high floor |
| A swimmer, or somebody who breathes water | Each far doorway is 1 metre above the water that serves it and nobody can climb while they swim. At high the low floor's rooms are open to a swimmer and there's nothing left to do in them |
| A diver going under him | At high and at the brim an Argonian can swim down past him to the foot of the well. The door there opens towards the water, so it won't open against the weight of it and it says so: "It won't open against the weight of the water." It opens only when the foot is dry, which is only at low, and at low the only way to the foot is inside him |
| A thief | Every lock on the way needs its own key and can't be picked. The plan's `locks` names all seven |

## The five parts of the house

| Part | What it looks like | How you move | What's in it |
|---|---|---|---|
| **The front** | Low, square and dark, with black water up to the steps | Through the water and up a stair | 4 rooms. Puzzle 1 |
| **The low floor** | Warm and green. Every wall is stained to the ceiling and there are round nests | In at his mouth. Halls that open out of each other | 6 rooms. 2, 3, 4 |
| **The high floor** | White roots as thick as a body down every wall | In at his mouth again, and by climbing | 9 rooms. 5, 6, 7, 8 |
| **The kings' floor** | Above the lake, dry, full of daylight, red plaster | Over his head | 6 rooms, with the ledge and its watching room. 9, 10, 11 |
| **The bottom** | Bare rock, blue flashes, one carved wall | Down inside him | 5 rooms. 12, 13 |

## Rooms

| Room | Shape, size and height | Floor | Light | How you go through it, and what's done there |
|---|---|---|---|---|
| Outer washing room | Square, all pool. 12 by 12, 5 above the water | 1, pool to -3.5 | Daylight from the door behind | In on a strip along the south wall, down the steps. **1** |
| Way under the water | A low tunnel, 4 by 6, 2.3 | -3.5 | Green, from the far end | A swim |
| Inner washing room | 8 by 6, 5 | 1, pool to -3.5 | A lamp of glowing fungus | Up the steps and on. A rest |
| First stair | Straight, 4 by 6, then a landing 4 by 2 | 1 to 7 | A slit in the roof over the landing | Up. Darts. **Tablet of the Jewel** is the door at the top |
| **Ledge** | A balcony, 12 by 5.2 | 7 | Daylight from the bars over the well | The first sight of him, as the slab swings open. An open arch on the west goes to the near stair. **9** |
| Ledge's watching room | 5 by 4.5 | 7 | The slot | East of the ledge. The top lever |
| Near stair | Turning, 5.4 by 9 | -20 to 7 | Arches onto the well | The spine of the house |
| Upper gallery | A balcony, 14 by 6.2, 7 high | -8 | The well | **6** |
| Upper watching room | 5.5 by 5.5 | -8 | The slot | The last keeper. The high lever |
| Raft hall | Tall and narrow, 7.5 by 9, 7 high | -11.2. The raft's top is at -11 when it's tied and -8.8 when it floats | A lamp of glowing fungus over the gate | In at -8 from the near stair, by a locked gate. Stone steps down the east wall. **5** |
| Dry store | 8.5 by 8, 3.6 high, behind a stone priest | -7.6 | A lamp of glowing fungus | Ring, potions, the key with an eye on it |
| Behind his eyes | 7 by 5, 3 high, inside his head | 3.8 above the water | Daylight through his eyes | Up ten steps from the back of his mouth. **6** |
| Upper hall | Square, 14 by 14, 5.5 high, with the burning place as a bay on the east, 7 by 7 | -8 | The well behind. Daylight down a shaft onto the burning place | Two bows and a sword. Later **11** ends here |
| Way of the blades | 4 by 5 | -8 | A crack of moss at each end | Blades |
| Hall of roots | Long and wide, 24 by 18, 7.4 high | -8 | Glowing roots | In at the east, across to the porch. **7. Tablet of the Knot** |
| Slime room | 13.4 by 13, 5.5 high, two thick pillars | -8 | One crack of blue moss | In from the porch, out by the clay. The miniboss |
| Lower gallery | A balcony, 14 by 6.2, 6 high | -17 | Dim, from the well | In at his mouth |
| Hall of the bowl | 14 by 12, 5 high | -17 | Moss, and water running | North, through the gate. **2** |
| Hatching hall | The biggest. 28 by 18, 8 high, with a stage 2.5 high across the back | -17, the stage -14.5 | Glowing moss in the nests | Up onto the stage and down into the ninth nest. **3** |
| Nurses' way | A passage, 2 wide and 2.1 high, under the stage and then south | -17 | A little, from each end | West, then south. A spiked wall |
| Hall of trees | 15 by 13, 6.5 high | -17 | Moss | In at the north. **Tablet of the Trees** is the west door |
| Drying loft | A chimney, 9.4 by 9, **13 high** | -17 | Moss, above the line | Up the wall. **4** |
| His crown | 12 by 16, flat | 7 | The bars overhead | Over him to the great door, or off to the east. **9, 10** |
| Woodcarver's room | 8 by 9, 4 high | 7 | The well | A dead end. The key for the great door, the little god |
| Robing room | 14 by 12, 5 high | 7 | A slit to the sky | In at the south, out at the east. **Tablet of the Coils** |
| Offering room | 13 by 13, 6 high | 7 | A slit to the sky | A dead end. **11** |
| Foot of the well | 12 by 12, 5 high | -33 | A little, from above | Down a ladder in the middle, out at the east. **12** ends here |
| Quiet room | 8 by 8 | -42.5 | Fungus | A bed. A rest |
| **The yard** | 44 by 32, 10 high | -42.5, falling to -43.5 | Fungus on the walls and the beast | In at the west, out at the south. The boss |
| Room of warriors | 10 by 10, 4.5 high | -42.5, and -45.5 under the clay | A lamp of glowing fungus | **13. Tablet of the Warriors** |
| The nine's way | 2 wide, 2.3 high | -45.5 | Fungus | West to a ladder. The way out |

### How deep each place is, in every setting

| Place | Low | High | Brim | The way out of the water |
|---|---|---|---|---|
| Washing rooms | 4.5 m, always | the same | the same | Steps at each end, down to the bottom |
| The well beside him | 2 | 11 | 20 | The stair |
| Inside him | **Dry, down to the foot** | Full to 1 under the bars | Full | The shelf under his tongue, with a step. It's a metre under the water, so they stand up on it with 2 metres over them |
| Lower gallery and the low halls | Dry | Full | Full | The stair |
| Raft hall | Dry | 2.2 | 7, to the roof | Its own stone steps, then the stair |
| Upper gallery and the high halls | Dry | Dry | 8 | The stair |
| Dry store | Dry | Dry | 7.6 | The stair |
| Kings' floor | Dry | Dry | Dry | |
| Foot of the well | **Dry** | 24 | 33 | The stair |
| The yard | Its own water. See the boss | | | The floor's slope |
| The deep cave | Deep | deeper | deeper | Nobody gets there: a grating shuts the end of the hole |

`waters` in the plan file holds this table. The checker fails if one of them has no way out, or no room to stand up in at the top of it.

## Why each thing is here

| Thing | Who used it, and what for |
|---|---|
| The god and the water | The priests. They walked people through him until nobody was afraid. Low for the nurses and the eggs, high for the people who came to the hall of roots, the brim for the kings, who wouldn't walk through anybody's mouth |
| The great bowl on the roof, with its barred hole | It gathers rain and lets it fall on him, so that he's always wet, as a serpent should be |
| The way under the water | "Water lets an Argonian through and keeps everybody else out", as Nedhiel's husband's people say. It's the front door's real lock |
| The bowl | The nurses' gate. A nurse poured a jug of water into the bowl each morning and the gate stayed up while it was full. The jug is broken beside it |
| The ninth nest | The nurses' own way to the tree room, hidden among the nests. People came at night to steal eggs, so the nurses put darts in the other eight and laid the eggs elsewhere. The big door beside it was for the kings' visits |
| The pegs in the drying loft | The low floor's drowned every time the water's let up. Whatever had to stay dry was hung above the line |
| The floating floor | The dry store's door is over 3 metres up the wall, so that nobody could get at it but the keeper. He kept the floor tied down. When he wanted something from the store he untied it, let the water up and was carried to his own door |
| The chamber behind his eyes | The carver sat in it to work. The priests let children look out through his eyes at the picture of him on the gallery floor |
| The gate that the floor shuts | Visitors sat on the worn floor to hear the priests. While anybody was on it the gate stayed down, so nobody could put a hand on the tablet |
| The bars, and the handle that bolts them | The keepers hid the handle of the kings' lever where no visitor would look: pushed through two rings under the bars, as their bolt |
| The red clay | The last priests sealed what the kings wanted forgotten: the tree room's big door, the slime's room, the kings' door, the yard's water, and what the carver had written under the warriors |
| The egg over the hole | The kings let offerings fall through the hole for the priests to burn below. When the warriors didn't come back they shut the yard, put its key in a clay egg and hung it there to be the last offering. Nobody let it fall |
| The yard | The nine practised there, on a dry floor and then in the wet, because the real one lives in the wet. A stone mouth in the north wall let the lake in |
| The ladder and the ring behind the last tablet | The nine came up tired. They climbed up inside him and pulled a ring and the keeper brought him up to the ledge with them in his head |

## The puzzles

What the player has to realise is different in every one and nobody gets to the end without all thirteen. The plan's `puzzles` lists them and the checker proves it.

| No. | Puzzle | Size | **They have to realise that** | What nearly everybody tries first, and what it shows them | The danger |
|---|---|---|---|---|---|
| 1 | The washing rooms | Small | **the way in is under the water** | Looking for a door. The walls have no seams and something has just come up out of a pool that was empty | Two leeches |
| 2 | The bowl | Middling | **it tips towards wherever they stand** | Standing in the middle, seeing the gate lift and running for it. It shuts in their face and the water misses the rim by a hand | An archer beyond the gate, who can see the near half of the bowl |
| 3 | The ninth nest | Small | **she was standing in one of them, so there's something in it to stand on** | The big clay door, which nothing they have will open. Then the nest that's straight ahead of the gate, or the first one they come to, or the one nearest to where she's fighting. A dart comes out of its side, 47 | The darts, the archer on the stage and two at the foot of its steps |
| 4 | The drying loft | Small | **only what hung above the water line stayed dry** | Searching the jars and the low pegs. The jars hold mud | An 11 metre fall |
| 5 | The floor that floats | Middling | **the floor's a raft and it's tied down and the rope is only slack when the water's out** | Diving, because that's what worked before. At the bottom there's a knot pulled so tight that it won't come undone, and a leech | A big leech in the dark at the bottom |
| 6 | His eyes | Middling | **the gallery floor is a picture and he can see it** | Pressing the gallery's walls and its one carved face | Nobody. It's where they breathe |
| 7 | The hall of roots | Middling | **it was his feet that kept the gate shut and now it's theirs** | Killing him, seeing the gate lift and walking in, then running for it | A swordsman standing on the floor |
| 8 | Under his tongue | **Big** | **the water under the bars is the water that he floats in** | Breaking the bars, or reaching through them | Their breath. Ten metres, in the dark |
| 9 | To the brim | Middling | **the path that runs off the ledge goes on over his head** | Thinking that they've raised him too far and pulling the lever again, or going down to look for his mouth | Nobody |
| 10 | The worn line | Small | **it goes to two places** | Breaking the clay off the great door. There's a keyhole under it and they've no key | A 7 metre drop into the water on both sides |
| 11 | The clay egg | Middling | **they've already been in the room that hole comes out in** | Breaking it, then reaching between the bars after the key | Two strong ones, who come out when the egg breaks |
| 12 | Down his throat | **Big** | **when he sits on the drain there's no water in him** | Diving for the door with a drop on it. It won't open against the weight of the water | Their breath, and a big leech at the foot |
| 13 | The wall of warriors | **Big** | **they're standing on the rest of it** | Breaking the clay door in the side wall. Water comes out, runs to the foot of the warriors and goes down through the floor | Nobody. They've just fought the boss |

Four small, six middling, three big. **Ten have danger in them.** What's done at the bottom of each, which the checker counts: diving in 1 and 8, climbing in 4 and 7. Every other answer is used once.

### How each works

**1. The washing rooms.** A square pool fills the floor from wall to wall and no door leads on. It's empty and still. When they stand on the second step two leeches come up out of it. Go down the steps, along under the far wall and up the steps on the other side.
*Eye:* the steps go down on this side and the water at the far end is a little greener. *Swim:* 3 metres down, 6 along, 3 up.

**2. The bowl.** A stone bowl 3 metres across hangs on a chain and the same chain holds the gate. Step into it anywhere and the gate lifts. Step out and it falls. Water runs from a spout in the west wall and misses the rim by a hand. Stand in the half of the bowl under the spout and it tips, fills in five seconds and stays tipped, with the gate up.
*Eye:* a green stain down the outside of the bowl on that side only, and a broken jug. *The archer:* the gate is bars, so they see her before they've touched anything. She's 26 metres beyond it, in a nest to the east of the gate's line, and when it lifts she shoots at whoever's in the eastern half of the bowl. The gatepost is between her and the spout's half. *Running:* the gate's 8 metres from the bowl, which is over a second at a sprint. The gate piece's own closing time is read before the room is built and if it's more than a second the bowl goes further back. *Whirlwind Sprint:* if it carries them through before the gate's down, they've spent a power on it and that's fine. A worn step on the far side lifts the gate as well, for nurses coming back with their hands full, so nobody is shut in beyond it.

**3. The ninth nest.** The hatching hall has nine round nests of black stone in a row along a stage. Their rims are at the height of a person's chest and a mat of glowing moss hides the bottom of every one. From the hall of the bowl, through the gate, they see the archer standing in the middle one of the row with only her head and her bow over the rim. The row is set three metres to the east of the gate's middle, so the nest that's straight ahead of the gate is the one beside hers. While the bowl fills she climbs out. When they come in she's fighting from the west end of the stage, 9 metres from her nest. She dies there. The stage's front is the smooth stone, 2.5 metres high, so the only ways up are the steps at its two ends. When they get up there nothing that she left behind shows which nest was hers. They have to remember it. Climb into the nest that she was standing in, the next one to the right of straight ahead, and the steps go down under the moss to the nurses' way.
*Eye:* she's the first thing they see through the gate. *The other eight* are for thieves: a plate under the moss and a dart port in the side. *What there is to notice:* the rim of hers is worn smooth, because the nurses climbed in and out by it. The other eight are rough. Under the rim of each of those eight there's a hole as big as a thumb. *Somebody who just climbs into nests* comes up at one end of the row and meets four darts before they get to hers. That's 188, and a thief has 184 health and a mage 142. *If they never saw her in it,* the rims still tell them. *If an arrow through the gate kills her,* she drops under the moss, where nobody sees her from the stage, and stays there.

**4. The drying loft.** A room 13 metres high with a green line round it, 8 metres up. The pegs below the line are black and bare. Above it, 11 metres up, bundles of dry reeds hang on a row of pale pegs. The key to the watching room hangs behind one of them and can't be seen from the floor. Climb.
*Eye:* green below, pale above, and the reeds are dry.

**5. The floor that floats.** A bronze gate opens onto the top of some stone steps, 3 metres above a floor of planks. With the water up it's a pool with no floor to it. Across it a stone figure of a priest stands in a place cut in the west wall, with his feet 1.4 metres above the water and the planks lie at the bottom. Several ropes lie loose on them. Two wooden steps are nailed to them and go up to nothing. Anybody who dives finds a rope in one corner, from a ring in the rock to the planks. The knot is pulled so tight that it won't come undone. The game offers the knot only when they've stood at the gate and seen the hall flooded, in the way that it offers the stone in 6 only when they've looked through his eyes. Before that it's one of several slack ropes. Let the water out, come back, untie it while it's slack and bring the water up again. This time the floor comes too. The wooden steps now stop at the priest's feet, there's room to go round behind him and there's the dry store.
*Eye:* the wooden steps, right under him and the rope, which is as straight as a bar when the water's up. The sill at his feet is worn hollow. *Somebody who walks about* at high has nothing to walk on, and at low has a dry room with a statue over their heads that they can't reach. *Jumping across* from the stone steps is 5.5 metres to a ledge that's higher than they are. The walls, the priest and his sill are all the smooth stone. *If they come first with the water out* it's a room with a plank floor, several slack ropes lying on it and a statue over their heads. Nothing picks one rope out. *Whirlwind Sprint:* the sill is 0.4 metres higher than the top step and the priest stands in front of the way in, so a straight line across ends at the rock under his feet or at him. Both are checked on the model.

**6. His eyes.** At the back of his mouth there's a low door with an eye on it and ten steps behind it go up to the chamber behind his eyes. At high they look down from there onto the upper gallery. Its floor, which is only pale and dark stones when you walk on it, is a picture of him from the front. He has one eye. Where the other should be, there's a stone of the wrong colour. It lifts, and under it is the key with a root on it. The stone is in the far half of the gallery, where they look down at it at about 45 degrees, and the eyes are cut wider below than above. Both are checked on the model.
*Eye:* daylight comes through his eyes onto the floor of his mouth, in two spots. On the gallery the lines of pale stones curve and lead nowhere. *Before they've looked* the stone is one of two hundred and the game doesn't pick it out. *At low* the same eyes look at the lower gallery, which has plain flags.

**7. The hall of roots.** The tablet stands in a porch at the west end, behind a bronze gate. Ten metres of floor in front of it are dished and shiny and a man's bones stand in the middle with a sword. The gate's down. When he comes for them, or falls, it lifts. When they tread on that floor it drops in a second and it lifts three seconds after they're off. Climb round by the roots on the wall and step down in the porch.
*Eye:* the gate moved when he did. *Running:* ten metres takes 1.4 seconds at a sprint. *Whirlwind Sprint:* the porch's gate isn't opposite the door. It faces the south wall, so they'd have to stop on the floor and turn. *If he's shot from the door* it lifts as he falls. *If he goes back and stands there* it's shut until he's dead. The dead don't count and neither does a companion.

**8. Under his tongue.** Under the bars in the floor of his mouth a square bronze bar is pushed through two rings. It's the bolt and it's the same square as the hole in the ledge's stone post. At high, get into the water beside him, go in between his coils and come up under his tongue. They stand on a wooden shelf a metre under the water, with the bars 2 metres over it. Pull out the bolt. The bars swing up and they have the handle.
*Eye:* at low there's a black drop under the bars with the sound of wind in it. At high there's green daylight in the water there, and small fish. *From above* the bars are too close for an arm and it says so, at every height. *Swim:* about 10 metres: 5 down and along, 3 in, 2 up. The gap is at his side, 5 metres from the gallery's edge and the fish go in and out by it. From the edge they can be seen to turn in under him there.

**9. To the brim.** A path worn in the stone crosses the ledge, runs off the edge and stops. It looks as if a bridge has gone. Put the handle on the top lever. Both galleries drown, his mouth faces bare stone and what stands at the ledge is the back of his crest, 2 metres of carved feathers with the top of the great door showing over them. Where the path runs off, they're face to face with a feather. The crest is two rows of feathers, one behind the other and they overlap. The front one ends a few steps to the west of the path, and behind its end there's a way in as wide as a door. Go in there, round the end, over his head and up to the great door.
*Eye:* from the first minute, looking down, the top of his head is flat with a pale line worn across it. The path on the ledge points at it. *From the front,* and from the watching room on the east, the two rows look like one. The way in can be seen only from the west side.

**10. The worn line.** The great door is sealed with clay. Under the clay there's a keyhole with a carver's knife on it. Halfway across his head a fainter line leaves the other. It goes east to the edge and across 2 metres of water there's a doorway in the dark stone that looked like a shadow from the ledge. Jump. The key's on the woodcarver's wall. He mended the god from there and oiled the kings' hinges.
*Eye:* the line.

**11. The clay egg.** A clay egg as big as a head hangs over a hole in the floor and bronze bars cross the hole. Something rattles in it. Break it with the maul and a key falls between the bars. It lies in the burning place, in the upper hall, on a heap of broken clay and burnt bones that they've walked past every time they came through.
*Eye:* the burning place has daylight on it, which comes down a shaft in its ceiling. Here the egg is painted with flames. *When it breaks* two strong ones step out from behind rotten curtains on either side. *Then:* his head, the ledge, the lever, the stair and his mouth: about 45 seconds.

**12. Down his throat.** They've a key with a drop of water on it and nowhere to use it. Let him down to low, walk into his mouth and lift the bars. Inside him it's dry, and a ladder goes down to the foot of the well.
*Eye:* in the woodcarver's room a little wooden god sits in a stone basin with a hole in it. The water round him is a finger deep and there's none inside him. The first time they stood on those bars, at low, they could hear wind under them. *Why it isn't luck:* between pulling the bolt and getting this key they've no reason to take him to low. They come down from the brim to high to fetch it, so the bars are at their feet with water under them and that's what they try. Somebody with the diver's necklace can go right down to the door, by the bars or beside him, and finds that it won't open.

**13. The wall of warriors.** Nine warriors are carved along the far wall with bowls in their hands and they stop at the knees. There's a door-shaped patch of red clay in the side wall with knife marks in it. Behind it is bare rock with a spring in it. The water runs across to the foot of the nine and goes down through the floor. The floor there is clay too, trodden smooth. Break it and drop three metres to the other half of the wall, where the same nine are lying down. The tablet is between them. The spring's water runs away there by a crack in the rock.
*Eye:* the knees.

### Two wrong tries, and how far climbing gets

| No. | Somebody tries | And | Climbing |
|---|---|---|---|
| 1 | Going back for another way in | The front is the only door | The walls go up to a shut roof |
| | Waiting for the water to fall | It's the lake. It doesn't | |
| 2 | Leaving something heavy in the bowl | Only a person's weight works it | The wall over the gate is whole |
| | A companion in the bowl | They don't count | |
| 3 | The nest at the end of the row | A dart, 47. So does the next | The stage's front is the smooth stone |
| | Hitting the clay door | It needs a bronze head. It opens later and it's a short cut | |
| 4 | Going back to the locked gate | It can't be picked | It's the answer. 11 metres, and 18 is what everybody can climb |
| | Swimming up at high, as an Argonian | They come to the line and the key's 3 metres over the water | |
| 5 | Swimming to the priest's feet | They're 1.4 metres above the water and nobody can climb while they swim | The smooth stone, and he's marked the same way |
| | Cutting the rope under water, or pulling at the planks | The rope's as thick as an arm. The planks don't move | |
| 6 | Looking down from the ledge | The gallery's underneath it, out of sight | Nothing to climb to |
| | Looking at low | Plain flags | |
| 7 | Waiting for the gate | It's up until they tread | It's the answer. 12 metres at most |
| | Sending a companion | They can't open a tablet | |
| 8 | The maul on the bars | They ring | Nothing to climb to |
| | Looking for a catch in his mouth | There isn't one | |
| 9 | Jumping onto his head at high | 9 metres, about 10 health. They've learnt it early and paid. The great door's then 9 metres over them | The lining |
| | Swimming round him | The ledge is 7 metres over the water. The stair's the way back | |
| 10 | Going back for another way to the great door | There's none | The lining |
| | Missing the jump | 7 metres into deep water, then the stair | |
| 11 | Leaving the egg alone | The bench tells of a key. It rattles | The shaft is lined and barred |
| | Diving for it at the brim, as an Argonian | They can: in through the upper doorway and it's there. That's knowing where it comes out | |
| 12 | Looking beside him at low | Two metres of water, a stone shelf, and him in the hole like a stopper | The collar is lined too |
| | The high lever with the bars open | It's the answer | |
| 13 | The other walls | Rock | The roof is rock |
| | Going back to the yard | Nothing's opened but the way in | |

### Played by people who aren't the one we had in mind

| | Presses everything, walks through whatever opens | Breathes water | Full heavy armour |
|---|---|---|---|
| 1 | Nothing to press | Easy, as it was meant to be | Walks: steps down, along, steps up |
| 2 | The gate lifts and falls until they look at the bowl | The same | The same |
| 3 | They press the clay door. They climb into the first nest and take a dart. They do it again in the second and by then they're looking hard at the rims or they're dead | The same | The same |
| 4 | Nothing to press below the line | See above | They can climb as far |
| 5 | They swim about, pull at a knot that won't give and get bitten. Nothing else in the room answers | They have all day to look at the knot and it's still tight | Sinks to the planks, finds the knot, walks back up the stone steps |
| 6 | Two hundred stones and none of them answers until they've looked | The same | The same |
| 7 | They stand on the floor and it's shut | The same | The same |
| 8 | They can't get at it | No hurry | **Sinks to the well's shelf and can't get up to the gap. They have to take the breastplate off.** The Rule on the Wall says "Leave your sandals and your bronze" |
| 9, 10 | They pull the lever again and see that it lets him down | The same | If they miss the jump they sink and walk to the lowest arch. It's a long way to hold a breath and it can kill them |
| 11 | They break it at once, get the fight, and the puzzle is where the key went | See above | The same |
| 12 | The bars open at high and there's water | They find the door early and can't open it | The same |
| 13 | They break the clay door and get wet feet | The same | The same |

**None gives a later one away.** The little god in 10 is the one clue to 12, and neither he nor anything beside him says so in words. The wamasu's yard shows them that clay can hold water, which makes the knife marks in 13 look like somebody who gave up too early.

## The way through, in order

1. **The front.** Forced door, 1, the first stair, Tablet of the Jewel, which opens onto the ledge, and the near stair.
2. **The low floor.** Past the upper gallery, where they see the lever through a locked gate and a doorway across the gap with nothing in front of it. The lower gallery, his mouth, 2, 3, the hall of trees, Tablet of the Trees, 4. Back through him with the key.
3. **The high floor.** The last keeper. The lever, and the key with waves on it. The upper hall's far door has a root on its lock. 5, which takes him down and up once more, and the key with an eye on it, 6 and the key with a root on it. Back through his mouth, the way of the blades, 7, Tablet of the Knot, the slime and the maul. Break the clay and come out in the upper hall. 8.
4. **The kings' floor.** The ledge's lever, 9, 10, the robing room, Tablet of the Coils, 11.
5. **The bottom.** High, for the key. Low, 12, the quiet room, the wamasu, 13, Tablet of the Warriors, and up inside his head.

**What can be done in another order.** 8 as soon as the water's been at high. The brim and the woodcarver's key before the maul. The ladder before the key. Nothing is lost by any of it: the checker played every order.

**How far they walk to move him.** From his back door to the high lever is about half a minute. 5 wants the lever twice more, with a room two doors away from it between. From the egg to the key under it is about 45 seconds with the lever in it, once.

**Every one of the five tablets is a door.** It's a slab with words cut in it. Lay a hand on it, the words are read and it swings. So nobody goes past one without reading it, and each is on the only way to the next. Played by somebody who wants to miss them:

| Tablet | How they'd try to get past it | What happens |
|---|---|---|
| The Jewel | Go down to the well, jump in and come out by the stair's lowest arch | The slab is at the head of the first stair, before the ledge. They can't get to the well |
| The Trees | Find another way to the loft, where the key to the lever is | The loft has no other door. Without that lever the water never moves, so nothing above the low floor can be reached by swimming. The gate to the lever can't be picked |
| The Knot | Get into the slime room by the clay, for the maul | The clay needs the maul. The porch has one way on |
| The Coils | Get at the egg from below, or go without the key | The shaft over the burning place is barred and the egg only breaks for the maul. The door at the foot needs its own key |
| The Warriors | Go down the ladder behind his eyes | The hatch there won't open until the slab has swung. Somebody can turn round in front of the last tablet and leave, and then the quest waits for them there |

## Ordinary enemies

75 health, or 5, 3 and 3 good blows for a fighter, a thief and a mage. "Strong" is 230. A good hit costs the player about 26, a heavy one 52. Sixteen in the whole house.

**The bones** are Argonians who served here. When they died the kings had them called up again to keep the doors. To an Argonian that's a wrong done to them, close to making slaves of the dead. The last keeper's scroll says that he dreaded it. Nobody wrote down what they were called, so none has a name. They stand where they're put. None of them gets up off a floor.

| Place | Who | What it does to the room | What's lost without it | What answers it. Killed early, led off or never met |
|---|---|---|---|---|
| Outer washing room, 1 | **Ambush.** Two small leeches | They come up out of a pool that was empty a moment ago | The sign that the pool goes somewhere | Fight from the top step. The greener water still shows it |
| Hall of the bowl, 2, and hatching hall, 3 | A woman's bones with a bow, in the ninth nest | She shoots through the gate at whoever stands in the wrong half of the bowl. While the bowl fills, out of their sight, she climbs out. Then she fights from the west end of the stage and dies there | Nothing hurries them off the wrong half of the bowl. They've only the rims to tell one nest from another | The gatepost. The stage's front, from below. Nothing waits on her: both puzzles have another sign |
| Hatching hall, 3 | A man's with a sword, a woman's with an axe | They hold the steps at each end of the stage while she shoots from above | They can go straight up to her | One end of the stage, so that only one reaches them at a time. Nothing |
| Raft hall, 5 | A middling leech, in the dark over the planks | It punishes doing again what worked in 1 | Diving costs nothing and they search the bottom for ten minutes | The stone steps, where they can stand and hit it. It's only there at high. Nothing |
| Lower gallery | **Ambush.** A woman's with a mace and a man's with a sword, in two niches that they've passed by the time they see them | His mouth becomes somewhere to fight from, one at a time | He's only a bridge | Go in and turn round. They don't follow: nobody but the player crosses him |
| Upper watching room | The last keeper, a man, great sword. **Strong** | He's at the slot with his back to them, still watching the god | Nobody would know that the room was ever worked and the lever is free | The doorway, where a great sword has to come straight on. A companion can kill him |
| Upper hall | Two women's with bows on stone blocks, a man's with a sword between them | Two lines of arrows over one floor | It's a walk from one door to the next | His back door is cover from one of them |
| Hall of roots, 7 | A man's with a sword, standing on the dished floor | He keeps the gate shut by standing there and it lifts when he moves | The gate's first move is at their own feet, and the clue and the trick are one | Fight him by the door. Dead or gone, the floor works the same |
| Offering room, 11 | **Ambush.** A man's with a great axe and a woman's with a great sword, behind two rotten curtains. **Strong, both** | They punish breaking the egg without looking round | The egg is a thing to hit | The hole's bars are between them: keep one on the far side. Or look behind the curtains first and take them one at a time |
| Foot of the well, 12 | A middling leech on a wet floor | What lived in the water is still here when it's gone | The first step into the bottom is safe | The ladder's foot has a wall behind it |

What each does is on its own record: the bones swing and chop (`attackStart1HMSwipe`, `attackStart1HMForwardPower`, `attackStart2HMSlash`, `attackStart2HMForwardPowerChop`) and shoot. The leeches bite (`AttackLeft1`, `AttackRight1`) and throw themselves forward with a stagger (`ForwardPowerShort`). In the water they use `HorkerSwim`. On their record those bites also give diseases and drain blood. We haven't read how much, so both come off our copy and the bite is only a bite. All of them are in the plan's `creatures`.

### Cover, part by part

| Part | What there is | Who it's for |
|---|---|---|
| The front | The top step; the corner of the stair | Anybody who backs up |
| The low floor | His mouth. The gatepost by the bowl. The stage's front, 2.5 metres high, which hides them from the nests until they're up. Nests, chest high | An archer has the nests. A mage has the stage |
| The high floor | His back door. Stone blocks in the upper hall. Roots as thick as a body | The same |
| The kings' floor | His crest, from one side. The great door's posts. Nothing in the offering room but the hole between them | A fighter |
| The bottom | The ladder's wall. In the yard, six stones, which the beast goes round | See the boss |

### Surprises

| What | What sets it off | When it happens | If they're quick, or wait |
|---|---|---|---|
| The leeches in 1 | Standing on the second step | Two seconds later, up the steps | They can be back at the door. They follow |
| The lower gallery's two | Passing the second niche | At once, both, from behind | Running on takes them into his mouth, which is the answer |
| The raft's leech | Going under the water there | It's already there, at the far side, 6 metres off | It follows them onto the stone steps |
| The offering room's two | The egg breaking | The curtains fall and they're 5 metres off on each side | The doorway's 9 metres off. They follow |
| The slime's bars | 3 metres past the door | At once | Nobody gets back through in time |
| The wamasu | The quiet room's gate dropping behind them | It comes out of its hole three seconds later | See the boss |

## The slime, a miniboss

*A voriplasm lies round a block of stone with a bronze maul on it. Two thick pillars stand side by side in the middle of the room. It can't get between them and you can.*

**Why it's here.** The priests swept what was left of the offerings out of the burning place and gave it to the slime, which ate it. When the kings left, they shut it in and sealed the far door with clay. The maul that they broke clay with was still inside.

It's 3.3 metres wide, 4.7 long and 2.1 high. Each pillar is 1.5 metres thick, with 2.2 between them and 4.1 from each to the wall, which is room for it to go round. 230 health, set down from the 631 on its record. **There's nowhere to stay.** It reaches 0.9 metres and the middle of the gap is only 0.75 from either face of the pillars, so it gets them there from in front or behind. The walls and the pillars are the smooth stone, so nobody hangs out of its reach.

| Its attack, by its record | What it looks like | Harm after armour | What answers it, and what they get |
|---|---|---|---|
| `ForwardPowerShort`, with acid | It gathers itself and falls forward | 47, and a stagger | A step to the side. Two blows at its flank |
| `AttackLeft1`, `Attack2`. What they leave goes on hurting | It bulges to one side and slaps | 26 and a few seconds more | Through the gap. One or two blows before it has turned |
| `AttackLeft2`, with acid | A shiver, then a slap | 26, with acid | The same |

What they look like is the horker's own movements and the second column is put right when somebody has watched them.

**The fight.** In the open it pushes them into a corner. Through the gap they can always cut across and it has to go round. That's 6 to 8 openings for a fighter.

**Run straight at it:** 10 metres, two seconds and it's facing them. A brave way to start. **Stand off with a bow:** it comes. Its speed is set just over the player's when they walk backwards. **Standing on the block:** it reaches them, since the block is knee high.

The bars lift when one of the two is dead. Then the maul is theirs.

**The maul.** A bronze head like a fist on a short handle, one-handed. It hits as a heavy weapon and it breaks clay. Its uses grow: a door that lets them out, a door that lets them in, a thing over a hole that they break from the side, a wall with the lake behind it in the middle of a fight, and the floor under their own feet. A sealed chest in the quiet room as well, and the low floor's big door, which makes a short cut. It can't be sold or dropped until the floor's broken.

## The wamasu, the boss

**In three sentences.** It lives in a hole that you can't reach into and it can't swim. Fill the hole and it has to come out. But in the wet its shock hurts twice as much.

**They've heard it already.** At low something barks, far down, under the bars in his mouth. When the water's let down from high it all goes out through that hole and whatever's down there bellows until it has gone by. That's the clue to the whole fight.

**Before they go in.** The keepers' stair drips all the way down. In the quiet room it stops. There's a bed, a basin and one gate, the only thing in the house with teeth carved on it and they can look through it at the whole yard: six stones, a heap of driftwood and bones, and a hole with blue light coming and going round the bend. All they can hear is breathing.

**How it got in.** Young ones come in with the lake and go down the drain. They're small enough to pass the grating into the deep cave, where there are fish. The last keeper found two and put them there. This one is the last of their line. The bones in its heap are the others'. It stayed on the near side of the grating, where the food comes past, until it had grown too big to go back through.

**The room.** 44 by 32 and 10 high. They come in from the west onto a shelf of flat rock 6 metres wide, at -42.5. From there the floor falls one metre in 38, to -43.5 at the east wall, where the hole is: 5.5 metres wide and 18 long, sloping down to -48, with a bend in it. Six flat stones stand about the floor, a metre high and 3 across. In the north wall is a stone mouth as big as a door, stopped with red clay that weeps. The beast is 2.9 metres wide, 10.4 long and 3.2 high and it reaches 1.9 beyond its jaws. It can walk everywhere in the room, up the slope and along the shelf. It reaches the top of every stone. The walls are the smooth stone up to the roof. **There's nowhere to stand or hang that it can't get at.**

### The water in the yard

| | Its height | What's wet | Why it stays there |
|---|---|---|---|
| Stage 1 | None | Nothing | |
| Stage 2. They've broken the clay | -43.2, in six seconds | The hole, full. The floor is lower than that for its last 11.4 metres of 38, so **the east third of it**, 0.3 deep at most | The fuller the hole, the harder the water pushes out by the grating at its end. At that height as much goes out as comes in |
| Stage 3. The grating has choked | -42.55, over a minute and a half | The floor is lower than that from 1.9 metres below the shelf, so **all of it**, 0.95 deep at most. The shelf is dry by 5 centimetres and so is the top of the lowest stone (-43.5 and 1 metre high, so -42.5) | The same water comes in and none goes out. At -42.55 it reaches a row of slots in the east wall, which carry off the rest, as the slot in the well does |

It's never deep enough to swim in, except in the hole. The room of warriors and the quiet room are at -42.5 and stay dry.

**Its attacks.** Five on its own record that do harm (`WamasuRace`, King of the Murkmire), which come to three things to learn. Three of the five are never chosen there and we give them a chance. Nothing else that it can do hurts anybody, so there aren't any more.

| Its attack | What it looks like | Harm after armour | What answers it | What they get for it |
|---|---|---|---|---|
| `Attack1` and `Attack2`. A strike with the left forefoot, or the right, and its shock | It lifts that foot and the shoulder drops | 26 and 26 more of shock, and a stagger. **In the wet, 26 and 52** | Step in past the foot. Stand on something dry | Two blows at the ribs, if they don't stay for the turn |
| `AttackLeft1` and `AttackRight1`. It turns on whoever's at its left side, or its right | Its head goes the other way first | 70 | **Don't stand at its shoulder,** which is where everybody learns to stand with big animals. Get behind its back legs, or stay in front | Three for a fighter, one for a mage or a thief, before it's round |
| `AttackLeft2`. A bite straight ahead | It opens its mouth before it moves | 60. No shock, so the wet doesn't matter | Back, or to the side and on past | One blow or one arrow |

The looks in the second column are what the fight needs to show. They're put right when somebody has watched the sabre cat's own movements, which it uses.

It moves as a sabre cat does, fast in a straight line and slow to turn. So the openings are behind it. That's 8 to 11 openings a stage.

| Stage. It has 990 health and a stage is 330 | What's changed | What the player does | What's left at the end of it |
|---|---|---|---|
| **1. The dry floor** | It comes out at a run as the gate drops | Learns where not to stand | At 660 it breaks off, goes down its hole and stays there. The gates stay shut. From the edge there's only the dark, and blue light round the bend |
| **2. The wet floor** | They break the clay. The lake goes into the hole and it comes out | Fights it on the two thirds of the floor that are still dry and never lets it push them east | At 330 the driftwood that it dragged about in its hole packs against the grating. The water stops running down the hole and starts to climb |
| **3. The choked hole** | The dry floor shrinks for a minute and a half until there's only the shelf and the stones | It's the same animal with the same blows, and less and less room to be anywhere but in front of it | The gates lift. The water stays |

- **One thing it does:** its shock, which the wet doubles. **One thing in the room:** the clay with the lake behind it. **One change a stage.**
- **If they hit the clay early,** in the first stage, it cracks and weeps faster and nothing more. It gives way only while the beast's in its hole.
- **If they never break it,** it stays in the hole and they're shut in with it until they do. It doesn't heal.
- **If they go down the hole after it,** it's round the bend and facing them and there's no room there to get behind it. They see that it's a bad place and can walk out.
- **Run straight at it:** 38 metres, over seven seconds, but it's coming too and they meet in three. They've had one look at it. That's meant.
- **Stand off with a bow:** it crosses the whole floor in a few seconds. The stones break its run, since it has to go round them and that's time for one arrow more. That's what they're for.
- **A mage** has the pause between the first stage and the second. It won't come out until they break the clay.
- **A save in the middle.** The stage and the water are as they were.

**It's nothing like Gemin's.** That one's blind, comes to noise, and is brought under falling water. Here nothing falls, nothing hides them and nobody has to be lured anywhere. What the player decides is when to give up the dry floor.

**When it dies** the gates lift at both doors. On its heap of driftwood and bones beside the hole, a metre and a half high and dry on top, lies the sword of one of the nine: a sword that we hold, with shock on it.

## Traps

After armour. D2's figure is about 47. A mage at this level has 142.

| Where | What | Harm | What there is to notice | The answer |
|---|---|---|---|---|
| First stair | Darts from the wall, from a plate under one tread | 47 | Every tread is dished by feet except that one | **Step over it** |
| Hatching hall, in eight of the nine nests | A dart from the nest's side, from a plate under the moss | 47 each | A hole as big as a thumb under the rim, and one nest without | **Look in before you climb in** |
| The bend in the nurses' way | A wall of spikes swings across, from a plate | 95 | A curved scrape on the floor, as wide as the passage | **Set it off and step back** |
| Upper hall, in front of a chest | Darts from the mouth of a carved face behind them, from a plate | 47 and poison | It's the only face in the hall with an open mouth and it's opposite the chest | **Stand beside the chest, not in front** |
| Way of the blades | Two blades swing across, with a plate between them that shoots darts along the passage. **Two at once** | 110, 47 | Two grooves in the roof. A flat square of floor with no dust on it | **Time it, and don't stop where you want to stop** |
| Robing room | A gold cup on a pedestal. Lift it and darts come from both side walls at once | 94 | The dust on the bench has been disturbed and the dust on the cup hasn't | **Leave it, or stand behind it** |

Each pedestal, plate, dart port, blade and spiked wall is one that we have (King of the Murkmire's Xanmeer traps), with its harm set to these figures.

## What's worth having

| Where | What |
|---|---|
| Drying loft, on the next peg | Two potions of stamina |
| Dry store | **A diver's necklace,** which lets its wearer breathe water, with potions. Four jars. It makes 8 kinder and it's the player's for good |
| Under the stone that's his eye | With the key, a necklace that turns a third of any shock. It's for the boss and nobody says so |
| Upper hall's chest | Gold, a soul gem, arrows |
| Robing room | The gold cup |
| Woodcarver's room | His own bow, an Argonian one that we hold |
| Quiet room's sealed chest | The best healing potions in the house |
| The beast's heap | The sword of one of the nine |

**The place's record.** The necklace, its potions, the dry store, the sword in the nest, the maul on the block that the slime lies round and the barred hole under the great bowl are all as it says. Two of its words have changed. The maul only breaks clay now. The thing for breath is a necklace and not a ring, because that's the one that Skyrim has. The front stays the only way in, because the dead man's has fallen shut.

## What happened here, and where it's learnt

| What | Where |
|---|---|
| A carver, an Argonian woman, cut a red jewel from the sap of a weeping tree | Tablet of the Jewel |
| It joined the trees together, which the carver saw. Her own tree showed her that it could also part them | Tablet of the Trees |
| It lies in another and far greater house, over deep water, where the roots meet | Tablet of the Knot |
| Something enormous in coils guards it. She never saw a face | Tablet of the Coils |
| Nine warriors drank sap and went down. Seven died | Tablet of the Warriors |
| The kings covered that over | The floor itself, 13 and the bench |
| A man who worked in wood made the god and he'd never seen the real one | The Woodcarver's Words, under his tongue |
| People walked through him so as not to be afraid | The Rule on the Wall, at the lower gallery |
| The warriors did it every morning for a year | The Kings' Bench |
| When the warriors didn't come back the kings shut the yard | The egg and its key. The clay. The bench |
| The bones were called up again by the kings | The Last Keeper's Scroll |
| Things come in with the lake and he put two of them down the drain | The same |
| The Unbound wanted to know how the warriors got ready | The letter |

**Never said anywhere:** how many heads the real thing has, where the Root is, what the seal is for, that lifting the Eye does the harm, or that it has ever been moved. The second half of the Tablet of the Trees is a thing that her tree showed her.

### The three Unbound

All Argonian, and all dead before the player comes.

- **The man in the outer washing room.** He lies on the steps, half in the water, white as paper. The leeches bled him. He could breathe down there as well as he could up here.
- **The woman at the head of the first stair.** She got up it with four darts in her and pulled them out. She's sitting against the wall of the landing beside the tablet, which she never touched. The darts are in her lap, so from the stair there's only somebody sitting there, and nothing shows which tread it was.
- **Walks-at-Low-Water.** He went in alone by a dry crack in the rock that opens on the back of the island and comes out in the corner of the yard. Its roof fell in behind him and there's a heap of broken stone there. The beast was asleep on its heap and he crept past it into the room of warriors, which has one door. When it woke it lay down across that door, because it could smell him. He could see the nine with their bowls and the clay door in the side wall and he tried to get through it with a knife. He never knew that he was sitting on the way out. He died against the wall. After that it went back to its hole. The gate in that doorway was up then and it only drops for a fight.

The two in front have no names, because nobody who meets them on the page or in the quest knows them. He has one because he signed his letter.

## What the lore says

| The words | Where |
|---|---|
| "The Adzi-Kostleel tribe tells that the world began when Atak, the Great Root, fought the serpent spirit Kota. They became Atakota." | `story/lore/topics/loading-facts.md:178` |
| "Argonians cannot drown (`CANON_DERIVED`), so air, pumps and dry rooms serve outsiders, stores and books." | `story/lore/topics/moving-things.md:22` |
| "Temples are mazes full of traps, with 'different types of mechanisms'" | `story/lore/topics/moving-things.md:26` |
| "Traps seen: darts on floor plates, closing spikes, fire, swinging blades, a beast let loose when a relic is lifted" | the same, line 31 |
| Xanmeers are "deceptively large and mazelike, full of traps and relics" | `story/lore/topics/material-culture.md:38` |
| Before the Duskfall Sithis was "The Destroyer", his priests were "Nisswo-Kings. Kings in stone citadels" and they gave "live blood sacrifice" | `story/lore/topics/sithis-nisswo-shadowscales.md:17` to 19 |
| "The wamasu is a large predatory reptile with a tough hide that spits lightning." | `story/lore/topics/loading-facts.md`, `fact.wamasu` |
| The Atanaz "worshipped a wamasu deep in their ruins", where "a guide to caring for the tribe's wamasu lay near the beast" | the same, `fact.atanaz-raiders` and `fact.atanaz-wamasu-guide` |
| "Wamasu (electrifies the water)" | `story/lore/topics/ecology-encounters-loot.md:57` |
| Bok is a bowl, as at Vakka-Bok | `docs/research/place-names.md:39` |

**Ours:** the god, the well, its levers, the tablets and both carvers. "No text found shows a water wheel, mill, crane, canal lock or sluice in Black Marsh, by any people. That is silence and bars nothing" (`moving-things.md:18`). The place's record says that it's ours.

## What there is to read

### The Tablet of the Jewel

> A great Hist tree wept, though nobody had hurt it. Its red sap ran down into a lump as hard as stone. The kings gave me the lump and I cut it into a jewel. I call it the Eye because it seemed to look at me while I worked. The tree has made no more since.

### The Tablet of the Trees

> The Eye joined the trees together. I saw it. Every tree in the marsh was in leaf and none was alone. Our young hatched already knowing their tree. The kings asked me to carve that.
>
> Then I put my hand on my own tree and it showed me what else the Eye could do. Every tree stood alone. The sap had gone cold in the bowls. The young lay in their eggs and wouldn't wake. Nobody asked me to carve that. I've carved it larger.

### The Tablet of the Knot

> The kings have another house, far greater than this one. They built it over deep water and were proud of it. The roots were there first. Every tree in the marsh sends one down there, however far it has to go. They meet in the dark and close round the Eye like fingers.
>
> They let me down on a rope to draw it. I could hear the house above me creak. I could hear my own blood. I've never been so far from a fire.

### The Tablet of the Coils

> We went down to the roots in a boat. It was lying there before we came. We took the first loop for a ledge and tied the boat to it. Four of us got out and stood on it with the lamp. Then it breathed in.
>
> It lies between us and the roots. I've carved as much of it as I saw. The kings want me to give it a face. I didn't see one and I won't invent it.

### The Tablet of the Warriors

> I carved the nine warriors while they drank their sap. They stood still for that. Hist sap makes you strong and slow to be afraid. They went singing down to the thing in the coils.
>
> I carved them again when it was over, under the first. Seven of them didn't get up. They'd walked in at the wooden one's mouth every morning for a year, and they had all been so sure of the way.
>
> If you have to go down there, drink first. Then forget the wooden one.

### Smaller things, all optional

**The Rule on the Wall,** at the lower gallery. Cut by the priests for the people who came. New: "and your bronze".

> Leave your sandals and your bronze. Walk in at his mouth and don't touch the teeth. You'll come out at his back and you'll be no worse for it. Send the children first. They laugh, and then nobody else can be afraid.

**The Last Keeper's Scroll,** on the shelf under his slot. The first and last paragraphs are new.

> Nobody breathes in this house now except me. The kings had the others called up when they died, to go on guarding the doors. They don't answer when I talk to them. I asked the kings not to do it to me, before they went away. I don't think they were listening.
>
> I still raise him in the morning and let him down at night, because he looks sad when he's left. The gate still drops behind me when I do it. There hasn't been a child here to run out on him for eleven years.
>
> Two things came in with the lake today. They have four feet and they both fit in my hands. I picked one up and my arm was asleep until supper. I've put them down the drain, where there's always fish. I can hear them barking at each other when I let the water go.

**The Woodcarver's Words,** cut in the wood over the shelf.

> She wouldn't give it a face, so they sent for me. I've never seen the thing. I told the kings so. They said that nobody who'd seen it would complain. I gave it my uncle's eyes.

**The Kings' Bench,** cut along the back of it in the robing room. The second part is new.

> We've all been through him and none of us was hurt. Let the nine do it every morning until they're bored. Bored men don't run.

Under it, in another hand:

> Shut the yard. Put its key in with the last offering and cover what she wrote.

### The letter to Cuts-the-Old-Knot

In the dead man's coat, beside an empty sap jar with a cut rope painted on it. He never saw the tablet.

> You were right. They drank sap before they went down to it. There's a wall of them here with their bowls, nine in a row. There are nine places on the shelf to put a bowl back and two bowls. They drank what we drink and it wasn't enough. We'll need far more than we have.
>
> There's a door in the side wall, stopped up with clay. I can't get through it with a knife and it's wet behind.
>
> I can't bring you this myself. The way that I came in by has fallen shut and the thing with lightning in it has lain down across the only door. I've seen all this by its light.
>
> Walks-at-Low-Water

## The quest

| Stage | When | Where |
|---|---|---|
| 50 | The Tablet of the Jewel is read, which opens it | The head of the first stair |
| 55 | The Tablet of the Trees | The hall of trees |
| 60 | The Tablet of the Knot | The hall of roots |
| 65 | The Tablet of the Coils | The robing room |
| 70 | The Tablet of the Warriors | Under the room of warriors, after the wamasu is dead and the floor's broken |
| 75 | They walk out of the front door with all five read | |

Nobody finishes without beating the wamasu. The letter and the jar are in the room of warriors, which is always dry and nothing waits on them. The quest's record says the same: two of the tablets are under water at the brim or at high, long after they've been read; the dead man's story, the letter, the scroll, the bench and the Rule are as they are here.

## Each room, in the order it's walked

What a builder needs that isn't in the tables above, and what's likely to kill somebody there the first time.

| Room | To build it | First death, or why it rests |
|---|---|---|
| **Front, outer washing room** | The Unbound forced the door and it stands open. The whole floor is pool, except for a strip 2 metres wide along the south wall | The leeches, on the steps, with the wall behind |
| **Inner washing room** | The pool, a lamp, a stair | A rest |
| **First stair** | It goes straight up to a landing 2 metres deep. The slab fills the top from wall to wall. The dead woman sits on the landing beside it, out of the way of the slab. It swings towards the ledge and there he is | The darts, to a mage who's been bitten |
| **Ledge** | He's in plain view 18 metres below, with daylight on his head, the pale line on it and its fainter branch. The same line is worn across the ledge and off its edge. The great door is opposite, 4 metres wide, with red clay in every edge. The watching room is open, with a stone post in it and a square hole in its top | The edge. 18 metres |
| **Near stair** | Its walls are wet and green below -9. The raft hall's gate is on the landing at -8, across from the upper gallery | A rest |
| **Upper gallery** | The floor is two hundred pale and dark stones. A carved face on the back wall. The watching room's gate is locked and the lever and the keeper's back can be seen through it. Across the gap is a doorway with nothing in front of it | The edge, at low: 3 metres onto his head, or 10 into the water |
| **Lower gallery** | There's a step of 0.4 over the gap onto his tongue | The two in the niches |
| **In his mouth** | 7 metres wide and 2.6 high, with the bars in the middle of its floor, a metre and a half square. They walk over them. Pitch, worn teeth, two spots of light. The low door with an eye on it is at the back, on the left | Nobody. A rest, and somewhere to fight from |
| **Hall of the bowl** | The bowl hangs 3 metres from the west wall to its middle and 2 to the west of the west gatepost, so that the spout's half is out of the archer's sight. The spout is a stone lip in the west wall that runs all day from a crack. The worn step on the far side of the gate is in the hatching hall, beside the west gatepost | The archer, while they think |
| **Hatching hall** | The stage has steps at each end. The nests stand in one row, 2.6 metres across and 3 from middle to middle. Hers is the fifth from either end and stands 3 metres to the east of the gate's middle. Its rim is a second piece, worn smooth. The place where she fights is at the west end, 9 metres from it. Nobody can see it from the bowl. The clay door is at floor level in the west wall, and its doorway is 4 metres deep | All three at once. The hardest ordinary fight on the low floor |
| **Nurses' way** | West for 20 metres, then south. The plate is 2 metres past the bend. Nobody's in it | The spikes: 95 |
| **Hall of trees** | A carved tree on each wall. The tablet is in the west one | A rest |
| **Drying loft** | Rough stone that can be climbed | The fall |
| **Upper watching room** | A stool, the slot and its shutter, and a shelf with the scroll and a key with waves on it. He watches through it and doesn't turn until they come in or touch the gate | The keeper |
| **Raft hall** | The raft is 5.3 by 8.6. Stone steps 2 metres wide go down the east wall from the gate. The priest is at the north end of the west wall and the wooden steps are under him. The knot's in the south-west corner | Breath and the leech |
| **Dry store** | Jars, a peg with the necklace, a peg with the key | A rest |
| **Behind his eyes** | Two holes as big as a face. A bronze ring hangs from the roof on a slack chain that goes down through the floor. Pull it and the chain runs through their hand and nothing happens | A rest |
| **Upper hall** | The burning place is a bay with a black floor, a heap and daylight on it | The archers |
| **Hall of roots** | Roots run the whole way along the south wall, 3 to 5 metres up | The swordsman, with them on the floor |
| **Slime room** | They see the maul from the porch with the beast lying round it | The slime |
| **Woodcarver's room** | A bench, tools, his key on a nail, the basin with the little god | A rest |
| **Robing room** | The bench is along the west wall. The cup's on a pedestal at the north end. The tablet is the east door | The cup: 94 |
| **Offering room** | The hole's in the middle, a metre and a half across. Curtains on the north and the south | The two behind them |
| **Foot of the well** | They come down a ladder in the middle of a wet floor, with his coils for a ceiling and a drain beside them. The door is in the east wall. It has the sign of a drop of water, as the key does | The leech |
| **Quiet room** | A bed, a basin, the chest, the gate | A rest |
| **The yard** | As above | The wamasu |
| **Room of warriors** | The dead man, the shelf, the clay door, the nine. The clay floor is a strip 8 by 5 along the foot of their wall | A rest |
| **The nine's way** | The tablet swings and a passage goes west to a ladder. It comes up behind his eyes. The chain from the ring there is fastened to the back of the slab, so the slab drew it tight when it swung. Pull it. The screen goes dark and there's the roar that they know. They're standing on the top of his head at the brim, with the ledge in front of them | A rest |

From the yard to the open air is about two minutes, and the last sight of the house is the top of his head.

## Branches and joins

| Where | They | Dead? | Where now | How they go on | What they've missed |
|---|---|---|---|---|---|
| Front | Climb the pyramid | No | Under the great bowl, which leans out | Back down | Nothing |
| Washing rooms | Turn back half way | No: 3 metres | Either end | The steps | Nothing |
| Ledge | Fall at low, onto him | Yes: 18 metres onto wood | | The last save | |
| Ledge | Jump at low, into the water beside him | Not if the water breaks the fall: 25 metres, into 2 metres of it. The depth that does it hasn't been measured | The well | The stair's lowest arch | A look at the upper gallery, which is on the stair |
| Ledge | Jump onto his head at high | No: 9 metres, about 10 health | His head | Down 6 to the upper gallery | The surprise of 9 |
| Upper gallery | Fall at low | No: 3 metres onto his head, or 10 into 2 of water beside him, about 30 health | | The lower gallery, or the lowest arch | Nothing |
| Bowl | Get out early | No | The gate's down | Again | Nothing |
| Bowl | Get through with a shout | No | The hatching hall | The worn step lifts the gate from there | The bowl |
| Hatching hall | Climb into the wrong nest | 47 | The nest | Out again | Nothing |
| Hatching hall | Come back with the maul | No | The clay door | It's a short cut to the trees | Nothing |
| Loft | Run out of stamina | 11 metres: about 60 health | The floor | Again | Nothing |
| Raft hall | Run out of breath | After ten seconds, and then their health | | The stone steps | |
| Hall of roots | Fall off the roots | No: 5 metres at most | The dished floor and the gate's shut | Walk off it | Nothing |
| Under his tongue | Can't find the gap | They can die | | Straight up is air | |
| His crown | Fall off the side at the brim | No: 7 metres into deep water | The well | The stair | Nothing |
| Offering room | Break the egg without thinking | If they're weak | The same | The key's where the hole goes | Nothing |
| Robing room | Turn back with the tablet unread | No | His crown | The ledge | The rest of it, until they return |
| Foot of the well | Get there without the key | No | | The ladder | Nothing |
| Slime room, the yard | Are too weak | Yes | | Their last save | |
| Room of warriors | Don't search the dead man | No | | The letter waits and the bottom can be reached again by his throat | The Unbound's part of the story |
| The nine's way | Don't pull the ring | No | | They can walk back the way they came | The ride |

**Nobody is trapped.** From every state they can walk out of the front door without winning a fight, apart from the two rooms that lock. The checker played it.

**Joins.** The low floor's clay door, once it's broken, joins the hatching hall to the trees. The slime room's broken doorway comes out in the upper hall, next to his back. The ring brings them out at the ledge.

## Who might come, and when

| Who | What's different |
|---|---|
| Never heard of the quest | Nothing. The tablets count for later once they've been read |
| In the middle of it | The journal moves on as each is read |
| Left halfway, for a day or a year | Everything's as it was. The place never resets |
| Saves and loads, or dies | The water and the god are put where the save says. In the watching room, with the shutter down, a save loads with him where he was going |
| An Argonian, or anybody who breathes water | The swims are easy. Nothing is skipped |
| With a companion | Nothing needs one and nothing stops one. They count for nothing in the bowl and on the dished floor |
| Comes back after the end | Both levers still work. The yard has water over its floor and nothing in it |

## Can we build it?

"Read" means that we've read how Skyrim or a mod does it, in the file named. Nothing in this table has been tried in our own game.

| What the player sees | How it's done | How sure, and where it says so | New | The plainer version |
|---|---|---|---|---|
| **The water stands at three heights** | A sheet of water for each place at each height. A script switches on the ones for the new height while the shutter's down, and again when the place loads | **Skyrim does it.** Nchardak slides one sheet, `DLC2dunNchardakWaterPlane` on the water `019A1A`, through a list of heights. Read: `docs/research/skyrim/moving-things.md`, section 5. Whether swimming follows a sheet that's switched on is trial T5 | Script A | If swimming doesn't follow a switched sheet, slide it, behind the same shutter |
| **The god is at the height of the water** | Three of him, placed by hand. Script A switches one on | Made of known parts, by the same switch | **The god, with his crest** | The same |
| At low it's dry inside him | At low the sheet in the well is a ring of four strips with nothing in the middle | The same switch | | The same |
| They walk through him and over him | He's fixed stone as far as the game's concerned. He has no walking mesh, so nobody else crosses and a companion is brought over once the player's across | The same | | The same |
| The raft | Three of it: on the floor, at -8.8, and against the roof for the brim. While it's tied there's only the first, at every height. Once it's untied it goes by the same switch as the god. The knot is a thing that they press. It's offered once they've been at the gate with the water up (a space at the gate, which counts only at high). The loose ropes on the planks are ordinary ones and go with the raft's model. With the water up it says that it's pulled too tight. Its rope is part of the raft's model, in two states: taut and slack | The same | **The raft** | The same |
| **A lever works something** | Lever, then a script, then the gate or the water | Skyrim does it everywhere, and King of the Murkmire has a Xanmeer lever (`056D5C`) and a large gate (`0468D9`). **Our own builder can't write one yet.** Both levers, 2, 7 and the yard's gates rest on it | The lever block, owed to every dungeon | None. It's made and tried first |
| The watching room's gate and shutter | The same gate twice, one small | As the lever | | The gate alone, with the slot bricked up |
| Smooth stone that can't be climbed: the well, the raft hall, the front of the nests' stage, the slime room, the yard | The lining is marked as moving scenery, which our climbing mod refuses | Read in its source: `docs/research/dungeon-design/puzzle-mechanics.md`, section 4. To be tried | The lining, shared by every dungeon | **None. It has to work before this house is begun** |
| Swimming under a wall | A swim | Skyrim does it. Ten metres is the most we ask: `docs/research/skyrim/minor-place-promises.md` | | The same |
| The bowl | Two whole bowls, one level and one tipped and full. A space over the level one lifts the gate. A space over its west half starts five seconds, then the two are swapped and the gate stays up. All three are the lever block: a space that's stood in, with a wait, that works a gate and a swap | Made of known parts | **The bowl** | This is the plain one |
| The archer in the nest | Skeleton with a bow, standing on the second step of a stair. The switch that leaves the bowl full also puts her at the west end of the stage. It goes off while they're standing in the spout's half of the bowl, where the gatepost hides both places. If a shout takes them through the gate before the bowl is full, the switch is the space at the foot of the steps at either end. If she's dead by then she stays where she fell, under the moss. The moss is drawn and nothing bumps into it | Ordinary. How much of her shows is checked on the model | **The nest** | The same |
| The picture on the gallery floor, and its stone | Stones of two colours in one floor piece. The loose one is a thing that they can press once they've been in the space behind his eyes at high | Ordinary | **The picture floor** | The same |
| The dished floor and its gate | A space over the floor works the gate, for the player and for the one who stood there while he's alive | Made by the lever block. Skyrim's own plates do as much: `skyrim-measured.md`, the traps | | The gate starts up. He's only a guard |
| Roots and walls to climb | Ordinary fixed stone | Our climbing mod | | The same |
| The bars and the handle | The handle's a thing that they can take once they're in the space under the bars. Taking it swaps the shut bars for a hatch, which is a door with a place on each side and switches on the lever that has a handle | The hatch is pressed from his mouth or from the shelf, standing in a metre of water. Skyrim has doors used with water to the waist: `minor-place-promises.md`. **Nobody ever has to open one while they swim** | | The same |
| Red clay that breaks | The piece is told that the maul has hit it. It's hidden, broken pieces and dust are shown and the way's clear. For the water behind it a wet patch is shown | Made of known parts | Script B. **Clay:** a door, an egg, a plug and a floor, whole and broken | A press with the maul in hand |
| The key falls | The egg breaks, a key is put on the heap below, and a sound plays | The same | | The same |
| Tablets that are doors | A press shows the words and the slab swings | Ordinary | **The slab,** one model with five faces. **The nine,** standing and lying down | The same |
| The six traps | Dart ports `056D58`, plates `056D5B`, the pedestal `056D57`, the blade `401A17`, the spiked wall `406B80`, all King of the Murkmire's. Each gets its own figure for harm | Skyrim does it. Read: `skyrim-measured.md`, lines 1038 to 1053. The pedestal is set off when what lies on it is lifted | | The same |
| The slime | King of the Murkmire's voriplasm, `VoriplasmRace01 000C79`, with its health, speed and level changed on our copy | Read: the record, `skyrim-measured-beasts.jsonl`. It keeps out from between the pillars because the walking mesh does. It carries a spell called "Flame Atronach abilities", which we haven't read, so that comes off our copy | | Its own speed, as it is. An archer has an easier time |
| The maul | A mace that we hold, with a new head | Ordinary | **The maul** | A held mace with our name on it |
| The necklace | Skyrim's own, `EnchNecklaceWaterbreathing` (`0FC067`), under our name. It's the one worn thing for breath in any list that we hold (`newworld/sources/stock/places/jal-veesa.json`, `newworld/sources/caches.jsonl`) | `minor-place-promises.md`: a worn thing keeps the spell of the thing that it's copied from | | Potions that do the same, from Skyrim's own |
| The wamasu and its five attacks | King of the Murkmire's, `WamasuRace 000800`, at a fixed level, with the chance of three of its attacks raised from nothing. It carries "Frost Atronach abilities", unread, which come off our copy | Read: the record. Whether it picks the two that turn, when somebody's at its side, is to be tried | | Without those three: the two strikes with shock, which are the ones that the fight rests on |
| It goes down its hole and comes out again | At 660 its health is held there. It's told to take no notice of the player and walk to a spot past the bend, 12 metres in. When the clay breaks it's told to fight again. If it's stuck for ten seconds it's put there | Made of known parts. **To be tried:** whether it breaks off a fight and walks there | Script C | It doesn't go down in the fight. It waits in the hole from the start and only the clay brings it out with 495 health for each of two stages, the wet third and the choked hole |
| In the wet its shock is doubled | While the player's feet are under the yard's water they're twice as weak to shock. Its own spell, `Storm Atronach Attack`, does the rest, in a copy of ours with the figure above | Made of known parts. To be tried. Kagrumez has water that carries a shock | | The wet floor costs a little health each second |
| The yard's water | Two sheets, by script A. At 330 script C starts the second, which rises in four steps over the minute and a half | As the first | | One step |
| The bones | `ArgonianSkeletonRace 0611CC`, standing | Skyrim does it. King of the Murkmire's fight this way in its own Xanmeers | | The same |
| The leeches | Giant Leeches, `BW21_SmallLeechRace 000800` and `BW21_MediumLeechRace 000856`, with health set to 75 and the disease and the draining taken off our copy | Read: the records. They're made to fight in and out of water. To be tried | | They start on the steps |
| The ladder down his throat, the ladder up, the ring | Doors. Until the fifth tablet has swung, the ring is a thing that says the chain's slack. Then it's swapped for the door, which also tells script A to fill the well. The god at the brim is switched on before they land on him, which goes with the water trial | Skyrim's own lifts and hatches are doors: `moving-things.md`, section 3, and `FarmBTrapdoor01`, `0E9E07` | | The same |
| Worn lines, the dished floor, stains | Paint laid on the floor | Ordinary | | The same |
| The priest by the dry store | A stone figure of an Argonian that we hold. He and his sill are marked as the lining is | As the lining | | A pillar, marked the same |

**What has to be made: 14 things.** Ten models: the god, the lining, the raft, the bowl, the nest, the picture floor, the clay, the slab, the nine and the maul. Three scripts: the water and what goes with it (A), the clay that breaks (B), the wamasu's stages (C). And the lever block. The lining and the block are owed to every dungeon whatever happens here. The little god is the god, made small. Everything else is a piece that we have.

**How much rests on known parts put together anew.** The guide allows one or two such things and one more for each section of six to ten rooms with three to five puzzles. Three of the five parts are that big (low, high and kings'), so it's five. Here they are:

1. **The god and everything that goes with the water:** him, the raft, the dry ring inside him. It's one switch.
2. **The bowl.**
3. **The clay,** whatever it's holding.
4. **The wamasu leaving the fight and coming back.**
5. **Its shock in the wet.**

Cut since the last round: the sliding, the raft that hid a hole, the hatch bolted from one side, the lever that the beast broke, and its swap for a second beast. A lever with something other than a lever to set it off, such as a floor that's stood on, is the lever block and is counted as owed.

**With every plainer version at once** all thirteen puzzles work. The wamasu waits in its hole until they let the lake in, and then it's a fast, heavy animal in a room that goes on filling. It's still worth playing. The lining is the one thing that has no plainer version.

**To be tried before anything else is built, in this order:** the lining, with somebody climbing at it. The lever block. Water switched on while the player's beside it, with a save half way, and the god at the brim switched on before the player lands on him through the ring's door. The wamasu breaking off and walking to its hole. The wamasu choosing its turning blows. The leeches following somebody out of the water and back in.

## Our other dungeons that are still to come

The cards propose a tower at Teku-Sul where water goes up and down in a shaft, and a wamasu in wet halls at Vorannuhl. Both have to be something else now, or use them in a way that's nothing like this.

## Rounds

**Round 1** was of the house before this one. Two readers: whether we can build it (it can't), with a cold mark, and a walk through its map. Both liked the idea and neither liked much of the rest. So the house was designed again round the same god.

| What they found | What was done |
|---|---|
| The well's overhang is impossible and he had no room | Upright walls of the smooth stone. 2 metres at his sides and 0.4 before and behind |
| The player can board him while he moves | The watching rooms, whose gates drop |
| The wamasu's charge, tail and discharge aren't on its record | Gone. Five attacks, each named and the checker now refuses any other |
| The slime spits, frogs burst, the maul knocks people down | Gone. Its own four attacks, no frogs, a stagger |
| No way out of the water at the trapdoor, the filling room and the pin | All three rooms are gone. Every water has a stair or steps and the checker looks |
| "Wedge the door" | Gone with the door |
| A wheel under water, in a niche with air | No lever is ever under water when it's wanted |
| Four settings, four wheels, arms, five tanks, chains | Three heights, two levers, one sentence. The yard is the only other water, for its fight |
| A swimmer goes under him and skips the last puzzle | The foot's door is held by the water until he sits down, and then the only way is inside him |
| Puzzles alike, puzzles that weren't, one that gave away another | Thirteen new answers to "what do they have to realise". The balcony's gone |
| Standing still solves the bowl | It has to be stood in on the far side |
| Breaking all five shields | Gone. Breaking the clay is now where one puzzle starts |
| Side walls of a pool could be climbed | The washing rooms' way is under a whole wall. The well is lined all round |
| Heavy armour has chains that the page doesn't mention | No chains. One swim needs the breastplate off and the page says so |
| His head is 13 metres down at low | Nothing asks for that jump. The branches give every fall |
| A drowned Argonian | Bled by leeches |
| The dead man had a way out | The tablet was behind clay and he'd only a knife |
| How he got in, why nobody else is there | By a drain that fell in behind him. Alone |
| No everyday reason for the things | "Why each thing is here" |
| What stops the water at high | The slot in the well's wall |
| Water after the boss from nowhere, a weight that nobody had mentioned | Both gone |
| The boss is Gemin's | No falling water, no pillars, no luring. It's driven out of a hole and the wet makes it worse |
| Stand on the boss's ledge and shoot | It walks on the shelf and reaches the top of every stone |
| The maul wasn't used against the boss though its list said so | The list now says only that it's a heavy weapon |
| The slime isn't called the miniboss, and how it's beaten isn't said | It's said |
| An ambush of fish on a dry floor | Gone |
| The fourth tablet didn't read as a door | It's the robing room's north door |
| The dead woman gives the dart trap away | She's at the top of the stair, above the trap and the darts are in her lap |
| Traps all alike | Five answers, and one place with two at once |
| The bars in his mouth weren't mentioned where they're first seen | They walk over them the first time and hear the wind below |
| The great bowl isn't explained | It's gone. The well is open to the sky and the house's name is the well's own |
| Parts of the house have no names | Five, in a table |
| The side chests are empty | "What's worth having" |
| Nobody remarks on the bound dead | The keeper does |
| The lore's told in other words | Quoted, with the line |
| The table left out traps, arms, levers and more, and had lifts and ladders that don't exist | Every one is in it. The hoist and the ladder are doors |
| Eleven things to make were really twenty | Twelve, with the bowl and the raft the only two that this house could lose |

What they said about the map, the phone, the 3D rooms and the page's wording belongs to step 2.

Where round 2 changed something in that table, round 2 is what holds.

**Round 2** was of the paper design. One fresh reader, who liked the water, the five parts and the three sentences about the boss. It didn't pass.

| What they found | What was done |
|---|---|
| Nobody can stand under his tongue, and the handle can be had from above | The shelf is a metre under the water with 2 metres over it. The handle is the bolt and can't be reached from above. The checker measures the room at the top of every way out of water |
| A door opened while swimming | Nobody has to. They stand in a metre of water |
| Eleven puzzles at most, and five with no wrong idea | Thirteen that can't be left out, each with something that fails first. The checker proves the first and asks for the second |
| 3, the warm room, is solved by pressing the door | Gone. The ninth nest |
| 9 is the first thing that anybody would walk on | The crest hides it, and the path off the ledge points at the gap |
| 12 can be luck | They've no reason to take him to low before they've the key, and the bars have water under them when they get it |
| 13 is "hit the red clay" | The red clay is the wrong answer. They're standing on the right one |
| Going under water is the answer to three of them | To two. The raft's answer is over the water, and diving there is the mistake |
| No enemy is part of a puzzle | Ten of the sixteen are in puzzle rooms, each with one job. There's a column for what's lost without them. There are no more of them than before |
| Two fights with a place to sit them out | Two pillars with no space that it can't reach into, and smooth walls in both rooms |
| The boss can't go out of sight, die and come back, or break a lever | An 18 metre hole. It leaves at a figure of its health and it's the same animal all through. No lever: the clay holds back the lake. At the end the hole chokes |
| The yard's water doesn't do what the words say | A table with the sums. The floor falls one metre, the water stops at -42.55 |
| Why it stops, why the hole's full, and the drop to the cave | The slots, the grating that takes what the mouth gives, and the grating again |
| A clue in an unlit room | A lamp in each. The checker asks what lights every clue |
| Two plainer versions don't work | The bowl is two bowls. The lining has none and is tried first |
| Seven new things, where four or five are allowed | Five |
| The water explained wrongly at low | Once, in two sentences, with the top lever taking the high one with it |
| A lock that can be picked | All of them need their key and the checker plays any that doesn't |
| Ten seconds a floor, and two and a half minutes to fetch the key | Five, and 45 seconds. The hole comes out in the upper hall |
| Clay and water never meet, and the maul only opens things | In the yard the clay holds the lake, and they break it to bring the boss out. In 13 the leak shows them where the floor is hollow |
| The thing for breath and the barred hole in the place's record | Both are here |
| "Give the key to the wooden one" | The bench says what was done with it |
| The beast would be older than the Duskfall | It's of the line of two that the keeper found. The grating lets young ones through and not this one |
| The steps behind his eyes are a climb | Steps and a locked door |
| No silence, no "what they get", no "what's left" | All three are in the boss's part |
| The bites and the two beasts' other spells were never read | They come off our copies |
| The keeper's swing, and the stagger, weren't ordinary | Both gone |
| Wrong tries, climbing, cover, surprises, first deaths, what's missed | Each has its table |
| The low halls are all one height | 5, 8, 6.5 and 13 |
| The way out is too near the Root Cistern's | No hoist. He carries them up |
| Things missing from the count | Fourteen, with each named |

**Round 3** was the same reader's. Everything passed but four things.

| What they found | What was done |
|---|---|
| 3 falls to somebody who climbs into nests | The other eight have a dart in them and she's gone by the time they're up there. They have to remember where she stood |
| 5 falls to somebody who walks round the figure | The raft's tied down. At high there's nothing to walk on and the knot only comes undone at low |
| "Its bite" in the wet | Its shock |
| Ten seconds for two floors | Five, however far he goes |
| The raft at the brim | A third place for it, against the roof |
| The ring works too early | The fifth tablet's slab draws its chain tight. The checker plays it |
| The figure can be climbed | He and his sill are marked as the lining is |
| The stone that's his eye is hard to see | It's in the far half and the eyes are wider below |
| Walking on finds the gap in the crest | It's a step to one side |
| Whirlwind Sprint | A line each for 2 and 7 |
| Six steps for 2.8 metres, a hall that isn't full, a spring with nowhere to go, no fallback for the water, no figures for the plainer wamasu | Ten, 8 metres high, a crack, slide it, 495 a stage |

**Round 4** was three fresh readers: one of the page, one of the paper and one of the quest. The idea, the pull, the areas and the traps passed.

| What they found | What was done |
|---|---|
| The page left out what happens after a fight starts, the way out after the ring, and the ambush | The viewer hid the second paragraph of every place without an answer. It shows it now, and the card check fails a page that has words nobody can see |
| The first tablet can be jumped past | It's at the head of the first stair. The other four are played the same way, above |
| The carver can't have seen the trees parted | Her own tree showed her |
| 5 can be solved before it's been seen | The knot can't be pressed until they've seen the floor under the water. The checker asks it of every puzzle |
| 2 says that a straight line runs into stone and it doesn't | A shout through the gate is allowed. A step on the far side lifts it |
| Her nest is the first one that anybody climbs into | The row stands 3 metres to the east, so another nest is straight ahead |
| The gap in the crest is plain to see | Two rows that overlap, with the way in at the far side from the lever |
| The gap under his tongue can't be noticed | It's nearer the gallery and the fish go in and out by it |
| 12 begins with the answer | They can dive to the door first and it won't open |

**Round 5** was the three readers again. The quest passed. So did the page, but for two lines of it.

| What they found | What was done |
|---|---|
| They go up to fight the archer and look where she was, which is the answer to 3 | They see her in the nest only from the hall of the bowl. By the time they come in she's fighting from the far end of the stage |
| A slack rope that can't be untied | There are several. The game offers the knot only when they've seen the hall flooded, and nothing tells them so |
| A 3D room for 12 gives the answer, because there's nothing else in it to press | There isn't one. 12 needs the whole house in mind |
