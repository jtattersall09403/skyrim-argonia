# Xal-Bok, the House of the Eye

Place `outpost-9-m85`, an island in Lake Ulaish. A major dungeon in Wild country (D2), for a character of about level 15. Thirteen puzzles, a miniboss and a boss in three stages. Two to three hours for somebody who doesn't know it, which nobody has timed.

This is the paper design. The page, its map, its 3D rooms and the quest record still show the house before it and they're made again from this once it has passed "Can we build it?".

Heights are in metres from the face of the lake (0). The maps are drawn with the front at the bottom, so "south" is the side you stand on. In the game the building is turned so that its front faces south-east, towards Truowa. Every size comes from `make_plan.js`, which also writes `plan.json` (50 spaces, 38 ways, 1,806 states played, no fault) and [the section](section.svg).

## The seven answers

| Question | Answer |
|---|---|
| **What's it about?** | A floating god is the only bridge in the house and you move him by moving the water |
| **What would you tell a friend?** | "You walk in through his mouth and out through his back. Later you walk over the top of his head. At the end you climb down his throat" |
| **What does the player do?** | They bring the god to the floor they need, go through him and work out what each floor's rooms want |
| **What's the best moment?** | They fill the well to the top and his mouth meets a blank wall. The top of his head is lying at their feet like a floor |
| **What changes halfway?** | They get a maul that breaks clay. After that, every patch of red clay they've passed is a door |
| **What's the danger?** | Falls, darts, blades, the bones of the people who served here, things that live in the water, a wamasu |
| **How does it end?** | They drive the wamasu out of its hole with the lake and it breaks the lever so that the water won't stop |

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
| **The high lever**, in the watching room on the high floor | Brings him to high | Lets him down to low | Drowned |
| **The top lever**, in the watching room on the ledge. It has no handle until they find it | Brings him to the brim | Brings him to the brim | Lets him down to high |

The same water stands at the same height everywhere it's joined. Two more things are true all through the house: **wood floats**, and **red clay keeps things shut until somebody breaks it**.

**Why it stops where it does.** The high lever shuts the drain at the bottom and opens the gate to the lake. At -9 a slot in the well's wall lets the water out as fast as it comes in, so it stands there. The top lever shuts that slot, and then the water can rise as far as the lake's own height and no further. When both are down the lake gate is shut, the drain is open and the water falls until he sits on the lip.

**Where it goes.** Out by the drain under the foot of the well, along a pipe under the yard, through the beast's hole and down into the deep cave, a hollow that a dead Hist's roots left. From there it soaks away. The cave is 60 by 60 by 13. Everything that the well and its halls hold at the brim is about 19,000 cubic metres, which raises the cave by a little over 5. The lake is so big that nobody would see it fall. In the plan the cave has a box of its own.

### What he is

A serpent in coils, carved of swamp cypress and blackened with pitch. He's 12 metres wide, 16 from front to back and 17 high and ten of those are under the water. He floats because wood is lighter than water. **He's hollow.** A shaft 7 metres across goes down through his coils and it's open at the bottom. So while he floats the water stands inside him as high as it does outside. When he sits on the lip at the bottom of the well he's a stopper in a bath: the water outside him can't get past, but inside him it runs away down the drain.

### The well

16 metres by 16.8 with upright walls, open to the sky at +13. It's lined with the smooth, shiny, dark stone that can't be climbed, which looks the same everywhere in the province. He has 2 metres of water on each side and 0.4 in front and behind and he runs on four bronze rails that keep him straight. At -20 there's a shelf. Below that the collar is his own shape, down to the lip at -28. Under the lip is the foot of the well, with its floor at -33.

**The stair.** One stone stair goes down beside the well on the west, from the ledge to the shelf at -20, with an arch at every floor. However high the water is, the stair comes up out of it. So it's the way out of the well at all three heights. Somebody in heavy armour sinks to the shelf, walks to the lowest arch and up.

### Nobody is ever on him, in him or beside him while he moves

Each lever stands in a **watching room**: a stone room with a barred slot that looks into the well, and a bronze gate for a door. The gate drops when the lever's pulled and lifts when he has settled. That's 10 seconds for one floor and 20 for two. The player stands at the slot and watches him come. Nobody else in the house moves the water.

A companion who isn't in the watching room is brought there when the gate drops. No creature ever crosses him. In the water nothing has to be done, because there's room beside him.

*On an ordinary day:* children ran out to jump on him as he came up. After one was lost, the priests hung the gates. The last keeper's scroll speaks of it.

### Nobody gets round him

| Who | What stops them |
|---|---|
| A climber | The well's lining, all round, from the shelf to the sky. He's a moving piece and can't be climbed either |
| A jumper | It's 16.8 metres from the south side to the north. At low, from the high floor onto his head is a fall of 3 and all it leads to is the low floor. At high, from the ledge onto his head is 9, which hurts a little and it leads to the high floor |
| A swimmer, or somebody who breathes water | Each far doorway is 1 metre above the water that serves it and nobody can climb while they swim. At high the low floor's rooms are open to a swimmer and there's nothing left to do in them |
| A diver going under him | At high and at the brim an Argonian can swim down past him to the foot of the well. The door there opens towards the water, so the water holds it shut and it says so: "The water's leaning on it." It opens only when the foot is dry, which is only at low, and at low the only way to the foot is inside him |

## The five parts of the house

| Part | What it looks like | How you move | Puzzles |
|---|---|---|---|
| **The front** | Low, square and dark, with black water up to the steps | Through the water and up a stair | 1 |
| **The low floor** | Warm and green. Every wall is stained to the ceiling and there are round nests | In at his mouth. Halls that open out of each other | 2, 3, 4 |
| **The high floor** | White roots as thick as a body down every wall | In at his mouth again, and by climbing | 5, 6, 7, 8 |
| **The kings' floor** | Above the lake, dry, full of daylight, red plaster | Over his head | 9, 10, 11 |
| **The bottom** | Bare rock, no carving, blue flashes | Down inside him | 12, 13 |

## Rooms

| Room | Size, and height | Floor | Light and what's around | What's done there |
|---|---|---|---|---|
| Outer washing room | 12 by 12, 5 above the water | 1, pool to -3.5 | Daylight from the door behind | 1. Two leeches |
| Way under the water | 4 by 6, 2.3 | -3.5 | Green, from the far end | 1 |
| Inner washing room | 8 by 6, 5 | 1, pool to -3.5 | A lamp of glowing fungus. The hoist's stone door in the east wall, with no handle | A rest |
| First stair | 4 by 8 | 1 to 7 | Daylight at the top | Darts |
| **Ledge** | 12 by 5.2, open to the well | 7 | The sky over the well | The first sight of him. **Tablet of the Jewel** |
| Ledge's watching room | 5 by 4.5 | 7 | The slot | The top lever |
| Near stair | 5.4 by 9, turning | -20 to 7 | Arches onto the well | |
| Upper gallery | 14 by 6.2, 7 high | -8 | The well | 6 |
| Upper watching room | 5.5 by 5.5 | -8 | The slot | The last keeper. The high lever |
| Lower gallery | 14 by 6.2, 6 high | -17 | Dim | In at his mouth |
| Raft hall | 7.5 by 9, 7 high | -11.2 | From the stair | 5 |
| Cold store | 7.5 by 8 | -8.5 | None | The key with the root on it |
| Hall of the bowl | 14 by 12, 7.4 high | -17 | Dim, running water | 2 |
| Hatching hall | 28 by 18, 7.4 high | -17 | Glowing moss in nine nests | The hardest ordinary fight |
| Warm room | 10 by 11, 5 high | -17 | None | 3 |
| Hall of trees | 15 by 13, 7.4 high | -17 | Moss | A spiked wall. **Tablet of the Trees** |
| Drying loft | 9.4 by 9, **13 high** | -17 | Moss near the top | 4 |
| Upper hall | 14 by 14, 5.5 high | -8 | The well behind | Two bows and a sword |
| Way of the blades | 4 by 5 | -8 | None | Blades |
| Hall of roots | 24 by 18, 7.4 high | -8 | Glowing roots | 7. **Tablet of the Knot**. Later the key from 11 |
| Slime room | 13.4 by 13, 5.5 high | -8 | One crack of blue moss | The miniboss. The maul |
| Robing room | 14 by 12, 5 high | 7 | Daylight | Two strong bones. **Tablet of the Coils** |
| Offering room | 11 by 18, 5 high | 7 | A slit to the sky | 11 |
| Woodcarver's room | 8 by 9, 4 high | 7 | The well | 10 |
| Foot of the well | 12 by 12, 5 high | -33 | A little, from above | 12. Two big leeches |
| Quiet room | 8 by 8 | -42.5 | Fungus | A bed. A rest |
| **The yard** | 44 by 32, 11 high | -44, rising to -42.5 | Fungus on the walls and the beast | The boss |
| Room of warriors | 10 by 10, 4.5 high | -42.5 | Fungus | 13. **Tablet of the Warriors** |
| Hoist | 3 by 3.5 | -42.5 to 1 | None | The way out |

### How deep each place is, in every setting

| Place | Low | High | Brim | The way out of the water |
|---|---|---|---|---|
| Washing rooms | 4.5 m, always | the same | the same | Steps at each end, down to the bottom |
| The well beside him | 2 | 11 | 20 | The stair |
| Inside him | **Dry, down to the foot** | Full to 1 under the bars | Full | The shelf under his tongue, with two steps |
| Lower gallery and the low halls | Dry | Full | Full | The stair |
| Raft hall | Dry | 2.2 | 11 | The stair |
| Upper gallery and the high halls | Dry | Dry | 8 | The stair |
| Kings' floor | Dry | Dry | Dry | |
| Foot of the well | **Dry** | 24 | 33 | The stair |
| The yard | Its own water. See the boss | | | The floor's slope |

`waters` in the plan file holds this table and the checker fails if one of them has no way out.

## Why each thing is here

| Thing | Who used it, and what for |
|---|---|
| The god and the water | The priests. They walked people through him until nobody was afraid. Low for the nurses and the eggs, high for the people who came to the hall of roots, the brim for the kings, who wouldn't walk through anybody's mouth |
| The way under the water | "Water lets an Argonian through and keeps everybody else out", as Nedhiel's husband's people say. It's the front door's real lock |
| The bowl | The nurses' gate. A nurse poured a jug of water into the bowl each morning and the gate stayed up while it was full. The jug is broken beside it |
| The warm room's two doors | They kept the hall of trees warm for the hatchlings. Only one door could be open at a time |
| The high nail in the drying loft | The low floor's drowned every time the water's let up. Whatever had to stay dry was hung above the line |
| The raft | The lid of the cold store. At low it was a floor and nobody could steal the fish. At high it floated off and a keeper dived for them |
| The eyes | The carver cut them through so that he could see out while he worked |
| The gate that the floor shuts | Visitors sat on the worn floor to hear the priests. While the room was full the gate stayed down, so nobody could put a hand on the tablet |
| The bars and the shelf under his tongue | The keepers hid the handle of the kings' lever where no visitor would look, and bolted the bars from below |
| The red clay | The last priests sealed what the kings wanted forgotten: the slime's room, the kings' door, the wall of warriors |
| The egg over the hole | The kings let offerings fall through the hole for the priests to burn below. When the warriors didn't come back they shut the yard for good, put its key in a clay egg and hung it there to be the last offering. Nobody let it fall |
| The yard | The nine practised there, on a dry floor and then in the wet, because the real one lives in the wet. Its lever let the lake in |
| The hoist | It brought the nine up to the washing room, tired, by the shortest way |

## The puzzles

What the player has to realise is different in every one.

| No. | Puzzle | Size | **They have to realise that** | What nearly everybody tries first |
|---|---|---|---|---|
| 1 | The washing rooms | Small | **the way in is under the water** | Looking for a door in the walls |
| 2 | The bowl | Middling | **it tips towards wherever they stand** | Standing in the middle, seeing the gate lift and running for it |
| 3 | The warm room | Middling | **this door opens when the one behind them is shut** | Hunting for a lever |
| 4 | The drying loft | Small | **anything worth keeping hangs above the water line** | Searching the floor and the nests |
| 5 | The raft hall | Middling | **the raft was lying on something** | Walking over the raft to look for a door at the far side |
| 6 | His eyes | Middling, and optional | **he can see something that they can't** | Nothing. They don't know there's anything to find |
| 7 | The hall of roots | Middling | **it's their own feet on the floor that shut the gate** | Running for it |
| 8 | Under his tongue | **Big** | **the water under the bars is the water that he floats in** | Trying to break the bars, or looking for a catch |
| 9 | To the brim | **Big** | **the top of his head is a floor** | Thinking that the brim is a mistake and pulling the lever again |
| 10 | The worn line | Small, and optional | **it goes to two places** | Following it to the great door |
| 11 | The clay egg | Middling | **they've already seen where that hole comes out** | Breaking it, then staring down the hole |
| 12 | Down his throat | **Big** | **when he sits on the drain there's no water in him** | Looking for a way down beside him, or diving |
| 13 | The wall of warriors | Small | **half of the wall is missing** | Looking for another door |

Four small, six middling, three big.

### How each works

**1. The washing rooms.** A square pool fills the floor from wall to wall and no door leads on. Go down the steps, along under the far wall and up the steps on the other side.
*Eye:* the steps go down on this side and the water at the far end is a little greener. *Wrong try:* the walls have no seams. *Swim:* 3 metres down, 6 along, and 1 up to a roof that's under the water only for those 6.

**2. The bowl.** A stone bowl 3 metres across hangs on a chain and the same chain holds the gate. Step in and it sinks and the gate lifts. Step out and the gate falls. Water runs from a spout on the far side and misses the rim by a hand. Stand on the far side of the bowl and it tips under the spout, fills in four seconds and stays down.
*Eye:* a green stain down the outside of the bowl on that side only, and a broken jug. *Wrong try:* from the middle, or from the near side, it sinks level and the water still misses.

**3. The warm room.** The gate on the far side has no lever, lock or handle. Shut the door that they came in by and it lifts.
*Eye:* the gate's chain. It goes up into the dark, across the ceiling and down beside the door that they came in by. *Wrong try:* touching the gate says "It's held from behind". When the player goes back to the open door and out, it's still shut. People don't shut doors behind them in this game, which is why it works.

**4. The drying loft.** A room 13 metres high with a green line round it, 8 metres up. Above the line, 11 metres up, the key to the watching room hangs on a nail. Climb.
*Eye:* below the line everything is green, and above it there's a row of pale pegs with dry reeds on them. *Wrong try:* three jars on the floor hold mud.

**5. The raft hall.** At low it's a room with a plank floor. At high the planks have come up with the water. Dive under them: where they were lying there's a hole with steps in it and the steps come up in the cold store.
*Eye:* at low, water drips through a gap between two planks and it's a long moment before it lands. At high the water under the raft is paler in one corner. *Wrong try:* the raft can be walked on and the walls round it are blank. *Swim:* about 10 metres: 3 down, 4 across, 3 up.

**6. His eyes.** Inside his head a ladder of four wooden steps goes up behind his eyes, and each is a hole big enough to look through. At high he's looking down into the upper gallery, at a stone shelf that runs along the back wall 3 metres up. A jar lies on it, behind the shelf's raised edge. Climb.
*Eye:* light comes into his mouth through his eyes, in two spots. *Wrong try:* from the gallery the edge hides it. Somebody who climbs the wall for the sake of it finds it too, and good for them.

**7. The hall of roots.** The tablet stands behind a bronze gate in a porch at the west end. The gate's up. The ten metres of floor in front of it are dished and shiny, and it drops in a second when anybody treads on them. It lifts three seconds after they're off. Climb round by the roots on the wall and step down in the porch.
*Eye:* from the door the gate is open, and one step later it isn't. *Wrong try:* at a sprint ten metres takes 1.4 seconds.

**8. Under his tongue.** Through bronze bars in the floor of his mouth they can see the lever's handle on a wooden shelf. At high, get into the water beside him, go in between his coils and come up under his tongue. The bolt that holds the bars is on this side.
*Eye:* at low the shelf hangs over a black drop with the sound of wind in it. At high there's green daylight in the water under it, and small fish. *Wrong try:* the bars ring and don't move. *Swim:* about 10 metres: 2 down, 3 along, 3 in, 2 up.

**9. To the brim.** Put the handle on the top lever. Both galleries drown and his mouth faces bare stone. Then walk out of the watching room, across his head and up to the great door.
*Eye:* from the first minute the top of his head is flat, with a pale line worn across it. *Wrong try:* down the stair there's only water. *The great door is sealed with clay.* Somebody who gets here before the maul sees that they need something to break it with.

**10. The worn line.** Halfway across his head a fainter line leaves the other. It goes east to the edge, and across 2 metres of water there's a doorway in the dark stone that looked like a shadow from the ledge. Jump.
*Eye:* the line. *Wrong try:* somebody who misses falls 7 metres into the water, swims to the stair and walks back up.

**11. The clay egg.** A clay egg as big as a head hangs over a hole in the floor, and bronze bars cross the hole. Something rattles in the egg. Break it with the maul and a key falls between the bars. It lies in the hall of roots, on a heap of broken clay and burnt bones that they've walked round already.
*Eye:* in the hall of roots, earlier, daylight comes down from a hole over that heap. Here the egg is painted with a root. *Wrong try:* the bars are a hand apart. They hear it splash a long way down. *Then:* the lever, the high floor, in through his mouth and it's 60 metres further on.

**12. Down his throat.** They've a key with a drop of water on it and nowhere to use it. Let him down to low, walk into his mouth and lift the bars. Inside him it's dry, and a ladder goes down to the foot of the well.
*Eye:* the first time they stood on those bars, at low, they could hear wind under them, and something barking. In the woodcarver's room a little wooden god sits in a stone basin with a hole in it. The water round him is a finger deep and inside him it's dry. *Wrong try:* at high the bars lift and there's water. Somebody who dives reaches the door and is told that the water's leaning on it.

**13. The wall of warriors.** Nine warriors are carved in a row along the far wall with bowls in their hands and they stop at the knees. Below that it's plain red clay. There are nine hollows in the shelf for their bowls and two bowls. Break the clay off.
*Eye:* the knees. *Wrong try:* the other three walls are rock.

### Played by people who aren't the one we had in mind

| No. | Presses everything, walks through whatever opens | Breathes water | Climbs everything | Full heavy armour |
|---|---|---|---|---|
| 1 | There's nothing to press | Easy, as it was meant to be | The walls go up to a shut roof | Walks: steps down, along, steps up |
| 2 | The gate lifts and falls until they look at the bowl | The same | The wall over the gate is whole | The same |
| 3 | Somebody who presses the open door shuts it and solves it. They see why | The same | Nothing to climb to | The same |
| 4 | Nothing to press below the line | At high they can swim up to the line and the key's 3 metres above the water, where nobody can start to climb | It's the answer. 11 metres, and 18 is what everybody can climb | They can climb as far |
| 5 | At low there's nothing to press. At high they walk on the raft | No hurry | Blank walls | Walks down the hall's own steps, under the raft and up |
| 6 | They miss it, or find it | The same | 3 metres | The same |
| 7 | They stand on the worn floor and it's shut | The same | It's the answer. 12 metres at most | The same |
| 8 | They can't get at it | No hurry | The water's the only way | **Sinks to the shelf and can't get up to the gap. They have to take the breastplate off.** The Rule on the Wall says "Leave your sandals and your bronze" |
| 9 | They pull the lever again and see that it lets him down | The same | The lining | The same |
| 10 | They never look | The same | The lining | The jump's the same. If they miss, they walk to the lowest arch. It's a long way to hold a breath and it can kill them |
| 11 | They break it at once and the puzzle is where it went | The same | The same | The same |
| 12 | If they happen to go back to low after they've drawn the bolt, they find the ladder and a locked door at the bottom. They've been lucky and they still need the key | They find the door early and can't open it | The collar is lined too | The same |
| 13 | They hit the clay | The same | Nothing | The same |

**None gives a later one away.** His head isn't stood on before 9 by anybody who follows the way: nothing leads onto it and nobody has a reason to jump for it. The little god in 10 is the one clue to 12 and says nothing in words. 11 comes after the maul on purpose, because everything up to then has been solved by breaking the clay.

## The way through, in order

1. **The front.** Forced door, 1, the first stair, the ledge. Tablet of the Jewel, which opens onto the near stair.
2. **The low floor.** Past the upper gallery, where they see the lever through a locked gate and a doorway across the gap with nothing in front of it. The lower gallery, his mouth, 2, the hatching hall, 3, the hall of trees, Tablet of the Trees, 4. Back through him with the key.
3. **The high floor.** The last keeper. The lever. 6 if they look. The upper hall's far door has a root on its lock. 5, and its key. Back through his mouth, the way of the blades, 7, Tablet of the Knot, the slime and the maul. Break the clay and come out in the upper hall. 8.
4. **The kings' floor.** The ledge's lever, 9, the robing room, Tablet of the Coils, 11. 10 on the way there or back.
5. **The bottom.** High, for the key. Low, 12, the quiet room, the wamasu, 13, Tablet of the Warriors, the hoist.

**What can be done in another order.** 8 as soon as the water's been at high. The brim without the maul. The ladder before the key. 6 and 10 whenever he's there. Nothing is lost by any of it: the checker played every order.

**How far they walk to move him.** From his back door to the high lever is about half a minute. From the offering room to the key under the hole is about two and a half minutes with both the lever and the wait in it, once.

**Every one of the five tablets is a door.** It's a slab with words cut in it. Lay a hand on it, the words are read and it swings. So nobody goes past one without reading it, and each is on the only way to the next.

## Ordinary enemies

75 health, or 5, 3 and 3 good blows for a fighter, a thief and a mage. "Strong" is 230. A good hit costs the player about 26, a heavy one 52.

**The bones** are Argonians who served here. When they died the kings had them called up again to keep the doors. To an Argonian that's a wrong done to them, close to making slaves of the dead. The last keeper's scroll says that he dreaded it. Nobody wrote down what they were called, so none has a name. They stand where they're put. None of them gets up off a floor.

| Place | Who | What it does to the room | What answers it. Killed early, led off or never met |
|---|---|---|---|
| Outer washing room | **Ambush.** Two small leeches, which come out of the black water and up the steps | The first water in the house isn't empty | Fight from the top step. Nothing waits on them |
| Upper gallery | A man's bones, sword | A fight with a drop behind | Keep the wall at your back. Nothing |
| Lower gallery | **Ambush.** A woman's with a mace and a man's with a sword, in two niches that the player has passed by the time he sees them | His mouth becomes somewhere to fight from, one at a time | Go in and turn round. They don't follow: nobody but the player crosses him |
| Hatching hall | Sword, axe and a woman's with a bow | Nine nests, chest high. She shoots over them and the other two come round | Go round by the wall and take her first. Nothing |
| Upper watching room | The last keeper, a man, great sword. **Strong** | He's at the slot with his back to them, still watching the god | The room's 5.5 across and the lever's post stops his swing. He's what stands between them and the lever, and a companion can kill him |
| Upper hall | Two women's with bows on stone blocks, a man's with a sword between them | Two lines of arrows over one floor | His back door is cover from one of them |
| Robing room | **Ambush.** A man's with a great axe and a woman's with a great sword, behind a rotten curtain. **Strong, both** | Everything they know about fighting two at once | The doorway. The maul staggers either of them |
| Foot of the well | Two middle-sized leeches on a wet floor | What lived in the water is still here when it's gone | The ladder's foot has a wall behind it |

What each does is on its own record: the bones swing and chop (`attackStart1HMSwipe`, `attackStart1HMForwardPower`, `attackStart2HMSlash`, `attackStart2HMForwardPowerChop`) and shoot. The leeches bite (`AttackLeft1`, `AttackRight1`) and throw themselves forward with a stagger (`ForwardPowerShort`). In the water they use `HorkerSwim`. All of them are in the plan's `creatures`. There's nobody and nothing that hurts in the water of 5 and 8.

## The slime, a miniboss

*A voriplasm lies round a block of stone with a bronze maul on it, in a room with four pillars. It can't get between the pillars and you can.*

**Why it's here.** It fed on what fell through the offering hole. The priests shut it in the next room and sealed the far door with clay. The maul that they broke clay with was still inside.

It's 3.3 metres wide, 4.7 long and 2.1 high. The pillars stand in a square with 2.2 metres between them. 230 health, set down from the 631 on its record. Its speed is set just over the player's when they walk backwards, so that somebody with a bow can't keep away from it for ever.

| Its attack, by its record | What it looks like | Harm after armour | What answers it |
|---|---|---|---|
| `ForwardPowerShort`, with acid | It gathers itself and falls forward | 47, and a stagger | A step to the side, then hit it while it gathers itself |
| `AttackLeft1`, `Attack2`. What they leave goes on hurting | It bulges to one side and slaps | 26 and a few seconds more | Don't stand against it |
| `AttackLeft2`, with acid | A shiver, then a slap | 26, with acid | The same |

What they look like is the horker's own movements and the second column is put right when somebody has watched them.

**The fight.** In the open it pushes them into a corner. Between the pillars they can always cut across and it has to go round. Then there are two or three good blows at its side before it has turned. That's 6 to 8 openings for a fighter.

**Run straight at it:** 10 metres, two seconds and it's facing them. A brave way to start. **Stand off with a bow:** it comes. **Standing on the block:** it reaches them, since the block is knee high.

The bars lift when one of the two is dead. Then the maul is theirs.

**The maul.** A bronze head like a fist on a short handle, one-handed. It staggers whatever is no bigger than a person and it breaks clay. They use it at the slime room's far door, the great door, the robing room's fight, the egg, a sealed chest in the quiet room, the wamasu's legs if they like a heavy weapon and the wall of warriors. It can't be sold or dropped until the wall's broken.

## The wamasu, the boss

**In three sentences.** It lives in a hole that you can't reach into and it can't swim. Fill the hole and it has to come out. But in the wet its bite hurts twice as much.

**They've heard it already.** At low something barks, far down, under the bars in his mouth. When the water's let down from high it all goes out through that hole, and whatever's down there bellows until it has gone by. That's the clue to the whole fight.

**How it got in.** The last keeper's scroll tells of something that came in with the lake and fitted in his two hands. He put it down the drain, where there were fish. It has lived on what comes down the drain and it's too big now to leave. Nobody has let the water down for a very long time and it doesn't like it.

**The room.** 44 by 32 and 11 high. They come in from the west onto a shelf of flat rock 6 metres wide, at -42.5. From there the floor slopes down to -44 at the east end, where the hole is: 5 metres wide, going down to -48, with a bend in it. Six flat stones stand about the floor, a metre high and 3 across. The beast is 2.9 metres wide, 10.4 long and 3.2 high, and it reaches 1.9 beyond its jaws. It can walk everywhere in the room, up the slope and along the shelf. It reaches the top of every stone. **There's nowhere to stand that it can't get at.** The lever is in the middle of the north wall, in the open.

| What the lever does | The water | What's wet |
|---|---|---|
| Nothing yet | None | Nothing |
| First pull | -43.5, in six seconds. The hole's full | The east third of the floor, to the knee at most |
| Second pull | It runs away again | Nothing |
| After it's broken | It climbs to -42.9 over a minute and a half, and stays | All the floor, 1.1 metres at the deepest. The shelf and the tops of the stones are dry |

It's never deep enough to swim in, except in the hole.

**Its attacks.** Five, all from its own record (`WamasuRace`, King of the Murkmire). Three of them are never chosen there, and we give them a chance. That's a figure on the record.

| Its attack | What it looks like | Harm after armour | What answers it |
|---|---|---|---|
| `Attack1` and `Attack2`. A strike with the left forefoot, or the right, and its shock | It lifts that foot and the shoulder drops | 26 and 26 more of shock, and a stagger. **In the wet, 26 and 52** | Step in past the foot. Stand on something dry |
| `AttackLeft1` and `AttackRight1`. It turns on whoever's at its left side, or its right | Its head goes the other way first | 70, and rot | **Don't stand at its shoulder,** which is where everybody learns to stand with big animals. Get behind its back legs, or stay in front |
| `AttackLeft2`. A bite straight ahead, from the second stage on | It opens its mouth before it moves | 60, and rot. No shock, so the wet doesn't matter | Back, or to the side and on past |

The looks in the second column are what the fight needs to show. They're put right when somebody has watched the sabre cat's own movements, which it uses.

It moves as a sabre cat does, fast in a straight line and slow to turn. So the openings are behind it, for as long as it takes to come round: one good blow for a mage or a thief, two or three for a fighter. That's 8 to 11 openings a stage.

| Stage, each with its own 330 health | What's changed | What the player does |
|---|---|---|
| **1. The dry floor** | It comes out at a run as the gate drops | Learns where not to stand. When its health's gone it turns and goes down the hole and it stays there. From the mouth there's only the dark, and blue light round the bend |
| **2. The wet floor** | They pull the lever. The water goes into the hole and it comes out roaring, with a bite that it hadn't used | Fights it on the two thirds of the floor that are still dry, and never lets it push them east. If they pull the lever again the floor dries and it goes back down its hole |
| **3. The lever's broken** | At the end of the second it turns on the lever and tears it off the wall. Now the water keeps coming | The dry floor shrinks for a minute and a half until there's only the shelf and the stones. It's the same animal with the same five blows, and less and less room to be anywhere but in front of it |

- **One thing it does:** its shock, which the wet doubles. **One thing in the room:** the lever. **One change a stage.**
- **If they pull the lever early,** in the first stage, the hole is already full when it wants it. It stops at the edge, turns round and the second stage begins there. It isn't swapped then, so it never gets the bite straight ahead. They've had to fight the first stage with a wet floor for that.
- **If they never pull it,** it stays in the hole and they're locked in with it until they do. It doesn't heal.
- **If they go down the hole after it,** it's a tunnel 5 metres wide with its front end filling it. They can't hurt it past the bend and it can hurt them.
- **Run straight at it:** 38 metres, over seven seconds, but it's coming too and they meet in three. They've had one look at it. That's meant.
- **Stand off with a bow:** it crosses the whole floor in a few seconds. The stones break its run, since it has to go round them and that's time for one arrow more. That's what they're for.
- **A mage** has the shelf's two wall ends to get magicka back behind, for as long as it takes to come round. And the pause between the first stage and the second is theirs: it won't come out until they pull the lever.
- **A save in the middle.** The stage, the water and the lever are as they were.

**It's nothing like Gemin's.** That one's blind, comes to noise, and is brought under falling water. Here nothing falls, nothing hides them and nobody has to be lured anywhere. What the player decides is when to give up the dry floor.

**When it dies** the gates lift at both doors. On its bed of driftwood and bones, across the doorway of the room of warriors, lies the sword of one of the nine: a sword that we hold, with shock on it.

## Traps

After armour. D2's figure is about 47. A mage at this level has 142.

| Where | What | Harm | What there is to notice | The answer |
|---|---|---|---|---|
| First stair | Darts from the wall, from a plate under one tread | 47 | Every tread is dished by feet except that one | **Step over it** |
| Passage into the hall of trees | A wall of spikes swings across, from a plate | 95 | A curved scrape on the floor, as wide as the passage | **Set it off and step back** |
| Upper hall, in front of a chest | Darts from the mouth of a carved face behind them, from a plate | 47 and poison | It's the only face in the hall with an open mouth and it's opposite the chest | **Stand beside the chest, not in front** |
| Way of the blades | Two blades swing across, with a plate between them that shoots darts along the passage. **Two at once** | 110, 47 | Two grooves in the roof. A flat square of floor with no dust on it | **Time it, and don't stop where you want to stop** |
| Robing room | A gold cup on a pedestal. Lift it and darts come from both side walls at once | 94 | The dust on the bench has been disturbed and the dust on the cup hasn't | **Leave it, or stand behind it** |

Each pedestal, plate, dart port, blade and spiked wall is one that we have (King of the Murkmire's Xanmeer traps), with its harm set to these figures.

## What's worth having

| Where | What |
|---|---|
| Drying loft, on a second peg | Two potions of stamina |
| Cold store | Four jars with potions of healing and the key with a root on it |
| The jar on the shelf, 6 | A necklace that turns a third of any shock. It's for the boss and nobody says so |
| Upper hall's chest | Gold, a soul gem, arrows |
| Robing room | The gold cup |
| Woodcarver's room, 10 | His own bow, an Argonian one that we hold and the little god |
| Quiet room's sealed chest | The best healing potions in the house |
| The beast's bed | The sword of one of the nine |

## What happened here, and where it's learnt

| What | Where |
|---|---|
| A carver, an Argonian woman, cut a red jewel from the sap of a weeping tree | Tablet of the Jewel |
| It joined the trees together, and it cut them off from each other | Tablet of the Trees |
| It lies in another and far greater house, over deep water, where the roots meet | Tablet of the Knot |
| Something enormous in coils guards it. She never saw a face | Tablet of the Coils |
| Nine warriors drank sap and went down. Seven died | Tablet of the Warriors |
| The kings plastered that over | The wall itself, 13 and the letter |
| A man who worked in wood made the god and he'd never seen the real one | The Woodcarver's Words, under his tongue |
| People walked through him so as not to be afraid | The Rule on the Wall, at the lower gallery |
| The warriors did it every morning for a year | The Kings' Bench |
| When the warriors didn't come back the kings shut the yard | The egg and its key. The clay. The bench |
| The bones were called up again by the kings | The Last Keeper's Scroll |
| Something came in with the lake and he fed it | The same |
| The Unbound wanted to know how the warriors got ready | The letter |

**Never said anywhere:** how many heads the real thing has, where the Root is, what the seal is for, or that lifting the Eye does the harm.

### The three Unbound

All Argonian, and all dead before the player comes.

- **The man in the outer washing room.** He lies on the steps, half in the water, white as paper. The leeches bled him. He could breathe down there as well as he could up here.
- **The woman on the ledge.** She got up the stair with four darts in her and pulled them out. She's sitting against the wall two steps from the tablet. Nothing on the stair shows where it happened.
- **Walks-at-Low-Water.** He went in alone by a drain under the lake that came out in the corner of the yard. It fell in behind him. There's a heap of broken stone there with water trickling out of it. The beast was asleep across the floor and he crept past it into the room of warriors, which has one door. When it woke it lay down in front of that door, because it could smell him. He could see the nine with their bowls and the clay under them, which he tried to get off with a knife. There are scratches in it. He never knew there was a tablet behind it, or a way out behind that. He died against the wall. The gate in that doorway was up then and it only drops for a fight.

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
> The same Eye cut every tree off from the rest. I saw that too. The sap went cold in our bowls. Our young lay in their eggs and wouldn't wake. Nobody asked me to carve that. I've carved it larger.

### The Tablet of the Knot

> The kings have another house, far greater than this one. They built it over deep water and were proud of it. The roots were there first. Every tree in the marsh sends one down there, however far it has to go. They meet in the dark and close round the Eye like fingers.
>
> They let me down on a rope to draw it. I could hear the house above me creak. I could hear my own blood. I've never been so far from a fire.

### The Tablet of the Coils

> We went down to the roots in a boat. It was lying there before we came. We took the first loop for a ledge and tied the boat to it. Four of us got out and walked. We walked to the end of the lamplight and it was still under our feet. Then it breathed in.
>
> It lies in coils round the roots with the Eye in the middle. I've carved as much of it as I saw. The kings want me to give it a face. I didn't see one and I won't invent it.

### The Tablet of the Warriors

> I carved the nine warriors while they drank their sap. They stood still for that. Hist sap makes you strong and slow to be afraid. They went singing down to the thing in the coils.
>
> I carved them again when it was over, under the first. Seven of them didn't get up. They'd walked in at the wooden one's mouth every morning for a year, and they had all been so sure of the way.
>
> If you have to go down there, drink first. Then forget the wooden one.

### Smaller things, all optional

**The Rule on the Wall,** at the lower gallery. Cut by the priests for the people who came. New: "and your bronze".

> Leave your sandals and your bronze. Walk in at his mouth and don't touch the teeth. You'll come out at his back and you'll be no worse for it. Send the children first. They laugh, and then nobody else can be afraid.

**The Last Keeper's Scroll,** on the shelf under his slot. The first paragraph is new.

> Nobody breathes in this house now except me. The kings had the others called up when they died, to go on keeping the doors. They don't answer when I talk to them. I asked the kings not to do it to me, before they went away. I don't think they were listening.
>
> I still raise him in the morning and let him down at night, because he looks sad when he's left. The gate still drops behind me when I do it. There hasn't been a child here to run out on him for eleven years.
>
> Something came in with the lake today. It has four feet and it fits in my two hands. I picked it up and my arm was asleep until supper. I've put it down the drain, where there's always fish. I can hear it bark when I let the water go.

**The Woodcarver's Words,** cut in the wood beside the handle.

> She wouldn't give it a face, so they sent for me. I've never seen the thing. I told the kings so. They said that nobody who'd seen it would complain. I gave it my uncle's eyes.

**The Kings' Bench,** cut along the back of it in the robing room. The second part is new.

> We've all been through him and none of us was hurt. Let the nine do it every morning until they're bored. Bored men don't run.

Under it, in another hand:

> Shut the yard. Give the key to the wooden one and cover what she wrote.

### The letter to Cuts-the-Old-Knot

In the dead man's coat, beside an empty sap jar with a cut rope painted on it. Changed, because he never saw the tablet.

> You were right. They drank sap before they went down to it. There's a wall of them here with their bowls, nine in a row. There are nine places on the shelf to put a bowl back and two bowls. They drank what we drink and it wasn't enough. We'll need far more than we have.
>
> Somebody has put clay over the bottom half of the wall. I can't get it off with a knife.
>
> I can't bring you this myself. The drain that I came in by has fallen shut and the thing with lightning in it has lain down across the only door. I've seen all this by its light.
>
> Walks-at-Low-Water

## The quest

| Stage | When | Where |
|---|---|---|
| 50 | The Tablet of the Jewel is read, which opens it | The ledge |
| 55 | The Tablet of the Trees | The hall of trees |
| 60 | The Tablet of the Knot | The hall of roots |
| 65 | The Tablet of the Coils | The robing room |
| 70 | The Tablet of the Warriors | The room of warriors, after the wamasu is dead and the clay's off |
| 75 | They walk out of the front door with all five read | |

Nobody finishes without beating the wamasu. The letter and the jar are in the room of warriors, which is always dry, and nothing waits on them. **The record has to change with this** in step 2: two of the tablets are under water at the brim or at high, long after they've been read; the dead man's story, the letter, the scroll, the bench and the Rule are as they are here.

## Each room, in the order it's walked

What a builder needs that isn't in the tables above.

- **The front.** The Unbound forced the door and it stands open. The whole of the outer washing room's floor is pool, except for a strip 2 metres wide along the south wall.
- **The first stair.** The sky opens over the last three treads and they see him before they've reached the ledge.
- **The ledge.** He must be in plain view 18 metres below, with daylight on his head and the worn line running north and south. The great door is opposite, 4 metres wide, with red clay in every edge. The worn line's second branch can be seen from here and nobody will notice. The watching room is open. There's a stone post in it with a square hole in the top, and no handle.
- **The near stair.** Its walls are wet and green below -9.
- **The upper gallery.** Seven metres high. The shelf along the back wall is at -5 and a metre deep, with an edge 20 centimetres high. The jar is lower than what that hides from anybody standing here. His eyes are at -3.5 when he's up and they look over it. The watching room's gate is locked, with a plain bronze lock and the lever and the keeper's back can be seen through it. Across the gap is a doorway with nothing in front of it. His head is 3 metres below the edge.
- **The lower gallery.** His mouth is 5 metres wide and 3.5 high. There's a step of 0.4 over the gap onto his tongue.
- **Inside him.** A passage 7 metres wide with the bars in the middle of its floor, a metre and a half square. They walk over them. Pitch, worn teeth, two spots of light on the floor, and behind his eyes the four steps.
- **The hall of the bowl.** The spout is a stone lip that runs all day from a crack in the lake's side.
- **The hatching hall.** Nine round nests of black stone, chest high, with moss where the eggs were.
- **The warm room.** Two stone benches, a hollow for hot stones.
- **The hall of trees.** A carved tree on each wall. The tablet is in the west one.
- **The upper watching room.** A stool, a shelf, the slot. He watches through it and doesn't turn until they come in or touch the gate. The lever is a bronze bar as tall as he is.
- **The hall of roots.** The heap of clay and bones lies in the middle under the hole, outside the worn floor. Nothing can be done with it yet.
- **The slime room.** They see the maul from the porch with the beast lying round it. Bars drop when they're 3 metres in.
- **The robing room.** The bench is along the east wall. The cup's on a pedestal at the south end. The tablet is the north door.
- **The foot of the well.** They come down a ladder in the middle of a wet floor, with his coils for a ceiling and the grating beside them. The door is in the east wall. It has the sign of a drop of water, as the key does.
- **The quiet room.** A bed, a basin, the chest. Bellowing, if it's awake. The gate to the yard is the only thing in the house with teeth carved on it.
- **The hoist.** A wooden floor on a rope of flint vine. Step on, pull, the screen goes dark and they're at the top, behind the stone door in the inner washing room. It has no handle outside. From the yard to the open air is a minute.

## Branches and joins

| Where | They | Dead? | Where now | How they go on |
|---|---|---|---|---|
| Front | Climb the pyramid | No | Under the top course, which leans out | Back down |
| Washing rooms | Turn back half way | No: 3 metres | Either end | The steps |
| Ledge | Fall or jump at low | Yes: 18 metres | | The last save |
| Ledge | Jump onto his head at high | No: 9 metres, about 10 health | His head | Down 6 to the upper gallery. They've learnt 9 early, and paid for it |
| Upper gallery | Fall at low | No: 3 metres onto his head, or 10 into 2 of water beside him, about 30 health | | The lower gallery, or the lowest arch |
| Bowl | Get out early | No | The gate's down | Again |
| Warm room | Go back out | No | The hatching hall | The gate behind them shuts and can be opened again |
| Loft | Run out of stamina | 11 metres: about 60 health | The floor | Again |
| Raft hall | Run out of breath | After ten seconds, and then their health | | Up at either end |
| Hall of roots | Fall off the roots | No: 5 metres at most | The worn floor and the gate's shut | Walk off it |
| Under his tongue | Can't find the gap | They can die | | Straight up is air |
| His head | Fall off the side at the brim | No: 7 metres into deep water | The well | The stair |
| Offering room | Break the egg without thinking | No | The same | The key's where the hole goes |
| Kings' floor | Turn back with the tablet unread | No | His head | The ledge |
| Foot of the well | Get there without the key | No | | The ladder |
| Slime room, the yard | Are too weak | Yes | | Their last save |
| Room of warriors | Don't search the dead man | No | | The letter waits. The yard can be reached again from the quiet room |

**Nobody is trapped.** From every state they can walk out of the front door without winning a fight, apart from the two rooms that lock. The checker played it.

**Joins.** The warm room's gate stays up while its door's shut, so the low floor is walked back in under a minute. The slime room's broken doorway comes out in the upper hall, next to his back. The hoist comes out at the front.

## Who might come, and when

| Who | What's different |
|---|---|
| Never heard of the quest | Nothing. The tablets count for later once they've been read |
| In the middle of it | The journal moves on as each is read |
| Left halfway, for a day or a year | Everything's as it was. The place never resets |
| Saves and loads, or dies | The water and the god are put where the save says. In the watching room, while he's moving, a save loads with him where he was going |
| An Argonian, or anybody who breathes water | The swims are easy. Nothing is skipped |
| With a companion | Nothing needs one and nothing stops one. Only the player's weight counts in the bowl and on the worn floor |
| Comes back after the end | Both levers still work. The yard has water over its floor and nothing in it |

## Can we build it?

"Read" means that we've read how Skyrim or a mod does it, in the file named. Nothing in this table has been tried in our own game.

| What the player sees | How it's done | How sure, and where it says so | New | The plainer version |
|---|---|---|---|---|
| **The water goes between three heights** | One sheet of water slid by a script through a list of heights. It snaps to the right one when the place loads | **Skyrim does it.** Nchardak: `DLC2dunNchardakWaterPlane` on the water `019A1A`. Read: `docs/research/skyrim/moving-things.md`, section 5. Whether swimming follows the sheet is trial T5 | Script A | The screen shakes behind the watching room's gate and the sheet is swapped for one at the new height |
| **The god goes with it** | One big piece told the water's height by the same script | Skyrim does it: Nchardak tells other things the height. Read, the same section. A piece this big is to be tried | **The god** | Three of him, one at each height, and only one is switched on. The player's at a slot with the gate down, so the swap can be hidden. Every puzzle still works |
| Halls fill when the well does | The same sheet over each hall, at the same height | As the first | | The same |
| At low it's dry inside him | The sheet in the well is a ring of four strips. The middle has a fifth, switched off at low | Made of known parts | | The ladder is a hatch that loads the player into the foot of the well, which stands somewhere else in the building |
| They walk through him and over him | Only when he's still. He has no walking mesh, so nobody else crosses, and a companion is brought over once the player's across | Made of known parts. To be tried | | The same |
| **A lever works something** | Lever, then a script, then the gate or the water | Skyrim does it everywhere, and King of the Murkmire has a Xanmeer lever (`056D5C`), a large gate (`0468D9`). **Our own builder can't write one yet.** Both levers, both watching rooms, 2, 3, 7 and the yard rest on it | The lever block, owed to every dungeon | None. It's made and tried first |
| The watching room's gate | The same gate, dropped and lifted by script A | As the lever | | The same |
| Smooth stone that can't be climbed | The lining is marked as moving scenery, which our climbing mod refuses | Read in its source: `docs/research/dungeon-design/puzzle-mechanics.md`, section 4. To be tried | The lining, shared by every dungeon | The walls have a lip 2 metres deep every 6 |
| Swimming under a wall, and under the raft | A swim | Skyrim does it. Ten metres is the most we ask: `docs/research/skyrim/minor-place-promises.md` | | The same |
| The bowl | A space over its far half and one over its near half. Each sinks it a different way with a short slide | Made of known parts. Standing on something that sinks half a metre is to be tried | **The bowl** | It doesn't sink. Standing on the far side for four seconds fills it |
| The warm room | The door is asked whether it's shut, and works the gate | Made of known parts, by the lever block | | The same |
| The worn floor and its gate | A space over the floor works the gate | Made of known parts. Skyrim's own plates do as much: `skyrim-measured.md`, the traps | | The same |
| Roots and walls to climb | Ordinary fixed stone | Our climbing mod | | The same |
| The raft | One more piece that's told the water's height | As the god | **The raft** | Shown at its new height |
| The bars, the handle | A hatch that's a door with a place on each side, bolted from one. The handle is taken, and then the lever with a handle is switched on | Made of known parts | | The same |
| Red clay that breaks | The piece is told that the maul has hit it. It's hidden, broken pieces and dust are shown and the way's clear | Made of known parts. Used four times | Script B. **Clay,** whole and broken. **The egg** | Use the maul on it with a press |
| The key falls | The egg breaks, a key is put on the heap below, and a sound plays | Made of known parts | | The same |
| Tablets that are doors | A press shows the words and the slab swings | Ordinary | **The slab,** one model with five faces | The same |
| The five traps | Dart ports `056D58`, plates `056D5B`, the pedestal `056D57`, the blade `401A17`, the spiked wall `406B80`, all King of the Murkmire's. Each gets its own figure for harm | Skyrim does it. Read: `skyrim-measured.md`, lines 1038 to 1053. The pedestal is set off when what lies on it is lifted | | The same |
| The slime | King of the Murkmire's voriplasm, `VoriplasmRace01 000C79`, with its health, speed and level changed on its record | Read: the record, `skyrim-measured-beasts.jsonl`. It keeps out from between the pillars because the walking mesh does | | The pillars are only in its way |
| The maul | A mace that we hold, with a new head | Ordinary | **The maul** | A held mace with our name on it |
| The wamasu, and its five attacks | King of the Murkmire's, `WamasuRace 000800`, at a fixed level, with the chance of three of its attacks raised from nothing | Read: the record. Whether it picks the two that turn, when somebody's at its side, is to be tried | | Without those three: the two strikes with shock, which are the ones that the fight rests on |
| It goes down its hole and another stage comes out | It runs to a spot round the bend and is swapped there for the second one, out of sight, with its own health and its own chances | Made of known parts. A boss in stages is on the guide's list of things to try first | Script C | It doesn't hide. The lever raises the water, and at half of what's left it breaks the lever |
| It breaks the lever | At half health the lever's swapped for a broken one and the yard's water starts to rise | Made of known parts, by scripts A and C | | The same, from across the room |
| In the wet its shock is doubled | While the player's feet are under the yard's water they're twice as weak to shock. Its own spell, `Storm Atronach Attack`, does the rest | Made of known parts. To be tried | | The wet floor costs a little health each second |
| The yard's water | A second sheet with its own three heights, by script A | As the first | | Swapped |
| The bones | `ArgonianSkeletonRace 0611CC`, standing | Skyrim does it. King of the Murkmire's fight this way in its own Xanmeers | | The same |
| The leeches | Giant Leeches, `BW21_SmallLeechRace 000800` and `BW21_MediumLeechRace 000856`, with health set down to 75 | Read: the records. They're made to fight in and out of water. To be tried | | They start on the steps |
| The hoist | A press and the screen goes dark | Skyrim's own lifts are doors: `moving-things.md`, section 3 | | The same |
| The ladder down his throat | A hatch that's a door | Skyrim does it: `FarmBTrapdoor01`, `0E9E07` | | The same |

**What has to be made: 12 things.** Eight models: the god, the lining, the bowl, the raft, the clay, the egg, the slab and the maul. Three scripts: the water and what it carries (A), the clay that breaks (B), the wamasu's stages (C). And the lever block. The lining and the block are owed to every dungeon whatever happens here. The raft's planks serve for the hoist. The little god is the god, made small. Everything else is a piece that we have.

**How much rests on known parts put together anew.** The guide allows one or two such things and one more for each part of the house. Here they're seven: the ring of water that leaves him dry inside, the raft, the bowl, the clay, the hatch with the handle, the wamasu's stages and its shock in the wet. Everything else marked "known parts" is the lever block with something other than a lever to set it off: a door that's shut, a floor that's stood on. Walking through him is his being still at one of three places.

**With every plainer version at once** it's a house where you go to a slot, pull a lever, and the god's on another floor. All thirteen puzzles work. The wamasu is a fast, heavy animal in a room that fills with water because you let it. It's still worth playing.

**To be tried before anything else is built, in this order:** the lever block. Water that moves while the player is beside it, with a save half way. The god as one piece, and somebody climbing at the lining. The wamasu choosing its turning blows. A boss that's swapped out of sight.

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
| Heavy armour has chains that the page doesn't mention | No chains. One swim needs the breastplate off and the Rule says so |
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
| The dead woman gives the dart trap away | She's on the ledge and the darts are out of her |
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
