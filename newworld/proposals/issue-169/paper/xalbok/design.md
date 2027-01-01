# Xal-Bok, the House of the Eye

Place `outpost-9-m85`, an island in Lake Ulaish. A major dungeon in Wild country (D2), for a character of about level 15: 27 rooms, twelve puzzles, a
miniboss and a boss in two stages. [The page](../../../../sources/dungeons/outpost-9-m85/page/xalbok.js) has the maps, the numbered places and the 3D rooms. [plan.md](plan.md) came first. Where the two
differ, this is right.

Heights are in metres from the face of the lake (0). The maps are drawn with the front at the bottom. In the game the whole building is turned so that its front faces south-east, towards Truowa.

## The seven answers

| Question | Answer |
|---|---|
| **What's it about?** | Water brings out pictures, and each picture is how you get through the next door |
| **What would you tell a friend?** | "There was one more doorway in the reflection than there was on the wall. It took me ages to see that it wasn't a reflection" |
| **What does the player do?** | They put water on a wall, or take it away, then use what comes up |
| **What's the best moment?** | The still pool, when they see that the trees above have leaves and the trees in the "reflection" have none |
| **What changes halfway?** | They get the gourd and can bring water to a wall themselves. They open the shaft's floor and have a way straight back to the front door |
| **What's the danger?** | A stone as big as a house, darts, spears, leeches, bones that get up, a priest with a mace |
| **How does it end?** | The lake comes in and they swim up through a painting of one tree, from its roots to its crown |

## The idea

**The walls are set with great tablets of a stone that looks grey when it's dry and coloured when it's wet.** Many real stones do this a little. The carvers chose one that does it a lot, then cut the pictures so flat
that they hardly show until the colour comes.

Nedhiel's people say that the carvers put it under the water themselves. This is what they meant.

### The rules, all of them

1. Colour means wet. Nothing else in the house is coloured.
2. A tablet that's splashed goes grey again after about a minute. One that stands in spray or in water stays coloured.
3. Only the carver's stone does it: the tablets, the slabs of one floor, the rims round the priest's pool and the eye on the front. Ordinary walls are ordinary.
4. Something wet leaves a coloured print on that stone.

There are no exceptions. The false painter (5) used the same stone. The chips on the workroom floor are that stone as well.

**The very first hint** is on the front. The rim of the bowl drips all round, though it leans out over the eye and keeps the eye dry. One drip gets to it. A thin line of blue runs down the white of the
eye there. The steps and the paving are ordinary stone and never colour.

## What our lore says, and what's ours

| From the lore | Where |
|---|---|
| Xanmeers are stepped pyramids, far larger inside than they look and full of traps that still work | `story/lore/topics/material-culture.md:37` |
| Argonians can't drown, so dry rooms and air serve other people | `story/lore/topics/moving-things.md:22` |
| The old builders called a xanmeer a bowl, as at Vakka-Bok | `docs/research/place-names.md:39` |
| One dangerous thing shut away in a xanmeer on an island | `story/lore/regions/secondary-settlements.md:30` |
| The old Argonian priests served Sithis as the Destroyer, who waits to return everything to the Void | `story/lore/topics/sithis-nisswo-shadowscales.md:17` |

**Ours:** the stone, the five tablets, the carver, the priest under the lid and the gourd. Nobody in the game says that any of them is history.

## The building

| Section | Heights | What it's like | What its rooms share | How they leave it |
|---|---|---|---|---|
| **The Dry House** | +4 to +10.5 | Warm, daylight through slits, birds | What water does to a wall | By a doorway under a pool |
| **The Tanks** | -9 to -16 | Cold, black, chains and drips | Where the water stands and why | By opening the floor of the shaft |
| **The Practice Ground** | -25 to -38 | A natural cavern with carved things in it | Copies of what a warrior would meet below | With the lake |

**The tie is one square shaft** down the middle of all three. They see down it at number 4, stand in it at 15, walk out at its foot at 17, and go up it at 25.

**Does it fit the outside?** The foot of the pyramid is 46 metres square in four courses, and the Dry House is drawn inside those courses. No ceiling near an edge is higher than the course over it. Everything else is under the lake. The upper bowl is above every room. Its rain comes down a pipe to the trough at number 2. [section.svg](section.svg) is the cut, and [make_plan.js](make_plan.js) proves that no two rooms share a space.

### Every room, in order

| Room | Size, and floor | Light | What moves | Cover |
|---|---|---|---|---|
| Pupil passage | 2 by 6, sloping down from the eye | Day | Birds | None. Nobody's there |
| Blank hall (2) | 20 by 10, +4 | Slits | The trough | None needed |
| Waiting room (3) | 8 by 9, +4 | Slits | Two of the dead | Three benches, waist high. They stop a blow and not an arrow. For ever |
| Barred gallery (4) | 9 by 8, +4 | The shaft | | |
| First store | 3 by 4 | None | | |
| Floor of slabs (5) | 20 by 10, +4, over water at 0 | Two slits at the far end | Slabs swing and come back | None on the floor, on purpose. The doorway at the near side stops her arrows |
| Room of stools (6) | 7 by 9, +4 | A slit | | Nobody comes here |
| Second store | 3 by 4 | None | | |
| Still pool (7) | 14 by 11, shore +1, pool 7 deep. Tablet 9.5 wide | A slit over the water | Spikes in eight doorways | |
| Far steps, landing, long stair (8) | 3 wide, +0.5 down to -9 | Mushrooms at each end | Spikes | The landing at the top is out of the archer's sight |
| Five doors (9) | 14 square, -9 | Two lamps that never go out | Spears | |
| Workroom (10) | 10 by 9, -9 | Mushrooms | | |
| Great stone (11) | Ledge 3 by 8 at -9. Pit 12 by 8, floor -13 | One lamp, mushrooms on the far side | The stone, the water | The bay at the far end is the one place the stone misses |
| Broken pipe (12) | 3 by 16, -9.75 | Mushrooms | | A bank of rubble, 1 high, along one side |
| Keeper's tank (13) | 16 across, rim -9, floor -13 | One lamp | The water, the leech | The rim |
| Quiet room (14) | 12 by 7, -13 | A lamp | | A safe place. Nothing follows into it |
| Haulers' ledge (15) | 2 by 8, -14, in the shaft | Day, far up | Two stone leaves | |
| Keepers' stair (16) | Round the shaft to +0.5, then 2 by 20 to the great door | Day | | |
| Foot of the shaft (17) | 16 square, -26 | Day, a long way up | | |
| Root passages (18) | 2 wide, three forks, three dead ends about 7 square | Streaks of wet colour, mushrooms at the forks, a blue flame past the last one | The flame, which a splash puts out for 4 seconds | Corners. They work for the dead as well |
| Black lake (19) | 37 by 26, water -28, floor -34 | Mushrooms on the roof | Eight leeches | The back, where they can't come |
| Fallen passage (20) | 4 by 5, -25 | Mushrooms | | |
| Hall of nine (21) | 18 by 22, -25 | Spray and mushrooms | Plates and darts | The fallen roof fills one lane from end to end. The dead man in the middle lane is the one thing to stand behind, and he's in a wrong lane |
| Last quiet room (22) | 8 by 7, -34 | One lamp | | Safe |
| Priest's pool (23, 24) | 22 across, rim -34, pool floor -38, dome -27 | Mushrooms, then every wall lit | The lid, the water, the wall | Four high benches, made for this fight. Their tops slope like a roof, so nobody stands on one |
| Old stair (25) | 2 wide, -34 to -26. A stone door at the top, barred on the stair's side | | Water, the bar | |

## The puzzles, as the player meets them

The words are on the page, at the number. This is only what somebody is looking at.

| Number on the page | Puzzle | Size | In front of them |
|---|---|---|---|
| 1 | The front | Small | Two doors with rings, an eye over them, birds |
| 2 | The blank hall, **tablet 1** | Middling | A wall, a trough, a chain. Then a picture |
| 5 | The floor that drops | Middling | Square slabs, an archer |
| 7 | The still pool, **tablet 2** | Big | A tall painted tablet with what looks like its reflection below it |
| 9 | Five painted doors | Middling | Five pictures with five hands |
| 11 | The great stone, **tablet 3** | Big | A block that fills a pit, and a wheel |
| 13 | The keeper's tank | Middling | A full tank, a door at the bottom, a dead man, a leech |
| 15 | The haulers' ledge | Small | A chain as long as the ledge, painted feet |
| 18 | The root passages | Middling | Forks with stripes |
| 19 | The black lake, **tablet 4** | Middling | Five humps, too far apart |
| 21 | The hall of nine, **tablet 5** | Big | Nine lanes, two painted walls |
| 23 | The carver's seat | Small | A dead woman who faces the wrong way |

## The answers

### 1. The front
**The player has to realise that** the pupil of the eye isn't a carving. It's an open hole and it's the way in.
**Tried first:** the rings. The doors don't stir, and blocks fall from the lintel. Next, a key: there's no keyhole. **What draws the eye:** birds with grass in their beaks, flying straight at it.
**Climbing** is the answer. The flat face is 7 metres up to the pupil and everybody at this band climbs 15 at least. Somebody who won't climb can go up the steps at the side and along the ledge under the eye.

### 2. The blank hall
**The player has to realise that** the one part that doesn't take colour isn't part of the wall. It's a door.
**Tried first:** the jewel, which brings a block down. Then the knife or the bowl, which do the same. **What failing shows:** they're carved in one piece with the wall, and the flagstones in front of the trunk are whole. **What draws the eye:** water parting round the trunk.
**A blind guess** is one in four and the other three kill.

### 3. The floor that drops (5)
**The player has to realise that** the floor shows its marks to somebody with wet feet, so a swim is what they need.
**Tried first:** the worn slabs, which are worn because that's where people fell. Then falling and remembering, which works in the end for somebody patient. Each fall costs them the walk back with an archer shooting. **What draws the eye:** two painted footprints under their own feet as they come back up the steps, with the toes pointing on. Dry slabs are all alike. Nothing colours but the slab they're standing on.
**Choosing blindly,** a fresh guess in each row gets across about once in 9,800 tries (one safe slab in five in four rows, two in five in three). **Climbing** along the side walls: they're polished smooth, which the page says, and FreeClimb is refused there (to be tried). If it isn't refused, they may have it. They miss nothing by it. **The safe path** is the same on the map and in the 3D room. **Running:** a slab drops in less time than a stride. **Jumping** two rows lands on a guess.

### 4. The still pool (7)
**The player has to realise that** it isn't a reflection. It's the other half of the picture.
**Tried first:** the eight doorways above the water, which are painted on solid stone. Then the nearest one below, which is a hole with spikes in it. **What failing shows:** leaves above and none below, roots joined above and cut below. Once they've seen that it isn't a reflection, they can look for what has nothing over it. That's the ninth doorway, under the robed figure.
**A blind guess** is one in nine and the other eight kill. In the 3D room, keys pressed at random got through in 6 lives of 200 at most. Somebody who swims straight at things got through in 9 of 200 at most.
**From above it has to pass for a mirror.** The tablet is in full colour, since rain runs down it, and the lower half is darker with depth as a reflection would be.

### 5. Five painted doors (9)
**The player has to realise that** the hand beside each tablet is the carver's own mark, and one door has it.
**Tried first:** the red eye, because it's what they came for. Its hand has the third finger missing too, but it's a right hand and hers is a left. Then the grandest. The sun has a whole left hand, the king a whole right one and the fish a left with no thumb. **What failing shows:** rock behind the door. **What draws the eye:** the hands are all different.
**A blind guess** is one in five. A wrong one kills.

### 6. The great stone (11)
**The player has to realise that** the stone is what holds the water up, and they want it down again with themselves beyond it.
**Tried first:** winding it up and walking over. The doorway is 3.75 above the floor, under a wall that leans out. Then climbing the chains, which hang from the roof with nothing beside them. The pit's walls are wet polished stone and FreeClimb is refused there, as at 5. **What failing shows:** a pale line that the water has left along the walls, level with the doorway's sill.
**Time.** The chain runs for 12 seconds. The way is 1.5 down the steps and about 14 across. A walk of 1.1 takes 14 seconds, so somebody who walks is killed, and somebody who runs at 5.3 has 9 seconds left.
**Random play:** the wheel has one thing to do. Winding it up and down from the ledge for ever does nothing. In the 3D room, 1 of 200 lives at random at most and 19 of 200 at most for somebody who turns the wheel and runs straight on.

### 7. The keeper's tank (13)
**The player has to realise that** the water is what's holding the door shut, so they have to let it out.
**Tried first:** pulling harder, then looking for a key on the dead man. Searching him is allowed and finds nothing but the gourd, which won't come away while the stone is in its place. **What failing shows:** the door gives by a hair. The silt lies in lines that point to the stone.
**Pressing whatever can be pressed:** there's a second round stone near the steps, with a bronze ring in it that asks to be pulled. Spikes come up round it and kill. The silt lies smooth on it, because no water has ever run out there. Somebody who presses things in the order that they come to them meets the ring first.

### 8. The haulers' ledge (15)
**The player has to realise that** the gap in the painted row is where they have to stand.
**Tried first:** the end of the chain. It flies back for 110 after armour. That leaves a warrior 88, a thief 46 and a mage 32, so a second one without healing kills anybody. Then the middle. **What draws the eye:** the feet that the drips have coloured, and a space among them.
**Random:** one place in ten, and each wrong one leaves them close to death.

### 9. The root passages (18)
**The player has to realise that** the stripes are roots, and roots join as they near the middle.
**Tried first:** the side with more stripes. It ends in a room with somebody dead in it. **What failing shows:** the roots there are as thin as hair.
**Random:** one in eight for all three. Each mistake is seen at once and costs a fight, since the dead get up and follow as far as the foot of the shaft.

### 10. The black lake (19)
**The player has to realise that** the humps are one body, so its back runs between them.
**Tried first:** jumping. The smallest gap is 5.8. How far somebody can jump is measured in the trial, and the humps are moved apart if that's not enough. Then swimming. The water heaves with eight leeches as long as a leg, tearing at something that fell in, so they can see why not before they try. Each bite is 26 after armour and up to three of them reach somebody at once, so a swim of eight metres to the first hump kills most people. The humps and the far shore go straight down into the water, and FreeClimb doesn't start from a swim. **Why the back is safe:** half a metre of water is too shallow for a leech of that size. **What failing shows:** somebody who slips off or jumps short along the line of the body finds themselves standing, up to their shins. That's the idea itself. **The end:** from the last hump the body rises clear of the lake and comes down on the far shore. The way on to it is over that hump, which only the back leads up to.
**How far climbing gets:** nowhere from the water. Along the cavern's walls is further than 15 at every height.

### 11. The hall of nine (21)
**The player has to realise that** both walls show the same nine people.
**Tried first:** the lane that leads straight to one of the two who are standing. It's a wrong one, both times. Of the two lanes that are right, the crab's is buried under fallen roof from end to end and up to the ceiling, so one is left and nobody climbs over the other. Then running, which meets five plates. **What failing shows:** the darts come from the mouths of the ones lying down.
**Random:** one in nine, and the wrong ones kill. A volley is poisoned and costs 110 after armour. The second kills a warrior of 198 as well as a thief or a mage. In the 3D room nobody got across in 400 lives. **Climbing:** the side walls lean out as they go up. **The plates** feel everybody. Light Foot doesn't help.

### 12. The carver's seat (23)
**The player has to realise that** she's looking at something.
**Tried first:** her lap, then the pool, then whichever tablet is nearest. There are five just alike. **What failing shows:** all five show the same hand, so the hand can't tell them which. Every other seat faces the pool, and one has been dragged round.
**Random:** one in five. Spears come out of the other four and kill. Each has a dark hole in the middle of its palm.
**What she has** stays hers until he's beaten. Her fingers are locked round the chisel, and her chest is behind the wall that he breaks.

**Two puzzles mustn't share one realisation.** 2 is about what stays dry. 5 on the page is about wanting to be wet. 7 is about what a reflection can't do. 9 is about who made it. 23 has her hand on all five tablets, so that answer is no use there. 11 and 13 are both about water and are opposites: one is what lifts it, the other is what it presses on. 15, 18, 19 and 21 each ask for one thing out of a picture: a place, a direction, a shape, a person. 23 asks where somebody else is looking.

## Nobody is shut in

| If they | Then |
|---|---|
| Fall in the cistern | Steps lead up to where they began |
| Dive at the still pool and turn back | The steps on the near side |
| Let the stone down with themselves on the near side | The wheel winds it up again, as often as they like |
| Get beyond it and want to go back | A ring on the far side winds it up. They climb down and walk under |
| Have no gourd at 15, 18 or 23 | They can't be there without it. Moving the stone under the keeper puts it in their hands |
| Use up the gourd | It fills at any water. There's some in every room where it's wanted: the drips on the ledge, the trickles in the passages, the basin in the last quiet room and the priest's own pool |
| Fall in the black lake | The near shore slopes, and anybody who gets a foot on the back can stand up |
| Cross the lake and want to go back | The same back |
| Want to leave before the fifth tablet | From 15 on, the keepers' stair to the great door. Before that, the way they came |
| Want to leave once they're through the leaf at 21 | They can't go back. The way out is past the priest. See the next row |
| Are too weak for the priest | They go back through the gap to 22. He won't leave his hall or the passage up to the gap. He never heals, neither his bones nor his ghost, and a stage that's beaten stays beaten. They rest in 22 for as long as they like, fill the gourd at the basin and go again. Fists hurt him too. One blow a visit is enough to beat him in the end, so nobody can be stuck |
| Press the hand and lose heart | The same |
| Save anywhere and load | Every moving thing has two places and remembers which |

## The carver's gourd

**The thing.** A polished black gourd with a mouth like a fish. It's used as a spell is: a splash that carries about 4 metres. It wets any tablet that it hits, makes what it hits stagger, puts out fire and fills at any water.

**How the game makes sure of it.** The splash is a power of our own (`docs/design/blocks.md:380`), and a power isn't a thing in the pack. The gourd itself is in the pack with Skyrim's Quest Object mark on it, which Skyrim puts on things such as the Bards College drum (`docs/research/skyrim/quest-block-precedent.md:33`). That mark is what stops it from being dropped, sold or stored. It's taken off once the player has walked out of the great door, and the gourd is theirs to do what they like with. What the mark does against a thief goes on the list of things to try. The splash costs no magicka. Empty, it says "The gourd is dry."

**Who walks past it?** Nobody can. The stone that empties the tank is under the keeper, and moving it gives them the gourd in the same press. If it weren't there, 15 could be guessed from the feet, 18 from its streaks and 23 not at all.

| Used for | Where |
|---|---|
| Needed | 15 (a guess of one in ten without it), 23 |
| A trap | The blue flame past the last fork at 18. A splash puts it out for 4 seconds. Walking through it costs 110. Gas seeps out of the rock there, so it lights again by itself |
| A fight | The great sword in the passages at 18, which are 2 metres wide. His swing fills the passage. A splash as he lifts it makes him stagger and the swing never comes |
| Helps | Reading the forks at 18 |
| Something they walked past | The tablets at 4 and 6, each with a store behind it |

## Who's here

Every one is an Argonian unless it's a beast. Hit for hit: 35 on the record is 26 after armour at this band. Ordinary enemies have 75 health and the leech 230.

| Who | Where they are | What it does for the room | Without it | What answers it |
|---|---|---|---|---|
| A man's bones with a sword, a woman's with a mace | On benches in 3 | Makes an empty room a question: which of six? | A room you walk through | The benches. Fight one at a time in the trunk's doorway |
| A woman's bones with a bow | The far side of 5 | Stops them from working the floor out by falling at leisure | The patient way is free | Shoot her from the near doorway, or the marks |
| Two mudcrabs | The cistern under 5 | Something to do in the water | Falling costs nothing | They're slow |
| A man's bones with a bronze shield and a sword, a woman's with a bow | The foot of the long stair, 8 | The one ordinary hard fight between 6 and 11. He fills the stair and she shoots past him | A trap with nobody to hurry you over it | The flat step. The spikes don't care who treads on it. Or wait on the landing, where she can't see |
| Two swamp leeches | The stream in 12 | The pipe is an ambush and explains the big one | An empty passage | The rubble on the left |
| The cart-leech, as the boat people call that kind | 13 | Makes the door and the dead man cost something | A puzzle with no hurry | Empty the tank |
| A man's bones with a great sword, a woman's with an axe, a man's with a bow | The dead ends of 18 | A wrong turning is a fight | A wrong turning is a walk | Go the right way |
| Eight swamp leeches | 19 | They're why nobody swims it | They'd swim to the far side | The back |
| The priest | 24 | Below | | |

**Killed early, led away or never woken.** The sitting dead can be shot from the trunk's doorway: the one who's hit dies or gets up, and the other gets up with them. The dead in 18 stay in their rooms unless they see somebody, then follow as far as the foot of the shaft. Leeches don't leave the water. None of them is needed for anything. **Why they walk:** they failed here, and the priest wouldn't let anything lie still while he couldn't. When he dies they all fall down.

**Bodies.** The bones are the Xanmeer's Argonian skeletons that we hold. Leeches and mudcrabs are held. The big leech is the swamp leech at two and a half times the size, and its speed in water and on a floor are two settings of one creature.

### The priest, a major boss

*He wanted everything to end, and he's the one who hasn't.*

**In three sentences.** An Argonian priest made of bones swings a great mace at you, and high stone benches stop it. His ghost does the same when you can hardly see it, though its wet feet leave coloured prints on dry stone. When the ghost is beaten too, his last swing breaks the wall and the lake comes in.

**Every part of it, and what was cut:**

| | Kept | Cut, and why the fight is still good |
|---|---|---|
| What he does to you | The mace | Fire from his hand, fire left on the floor, bowls of fire to put out. They made the benches do two jobs |
| What you use | The high benches, with tops that slope so that nobody can stand on one | The gourd as a special answer. It still staggers him, as it does anybody, and no stage asks for it |
| Stage 1 to 2 | You can't see him well | A ghost that goes through benches |
| The end | He's beaten, and the wall goes | A third stage in plain sight. It was the first stage again and asked for nothing new |

Made again after each round of readers, this list has only got shorter. The two things they asked for (sloping tops and a wall that leans out) are shapes of what was there. The five tablets, the chisel and the chest play no part in the fight.

**Nowhere is out of his reach.** A band of polished stone leans out all round the wall from 2 metres up. The stair out is behind the wall that he breaks, and the doorway to 22 is a place he can walk up to.

**The room.** A circle 22 across. In the middle is a stepped pool 4 deep that's dry from the moment he gets up. A flat rim runs round it with four benches, each 2.2 high and about 4 long, set a third of the way out from the wall so that both of you can go round either end. They last for the whole fight.

| His attack | What it looks like | Harm, before and after armour | What answers it |
|---|---|---|---|
| A swing, then one back | The mace goes round at chest height | 35, 26 each | A bench between you. It strikes the stone and stops |
| The great swing | He sets his feet and turns right round with it | 69, 52 | Step back out of reach, or a bench. He's slow to lift it again: hit him |
| A running swing | He comes at a run with the mace behind him | 69, 52 | Go round the end of a bench. It carries him past |

- **Health.** 330 and 330, which makes 660 in all. That's between the guide's lesser boss (430) and a major boss of three stages (990). In good blows that's 22 a stage for a warrior, 10 for a thief and 11 for a mage.
- **Openings.** After the great swing and after the running one. At two quick blows or one heavy one to each opening, a warrior needs about eleven openings a stage, a thief five to ten. How long each lasts is timed in the game before any number is set.
- **Run straight at him.** He gets up in the middle of the pool, 8 metres from the doorway and 4 below it. They can meet him on the steps, and he has the swing to do it with. It's a brave way to take the first few blows.
- **Stand still with a bow.** The furthest they can be is 20 metres. He runs at them. That's three or four seconds and one arrow, or two. Then he's there. The benches stop their arrows as well as his mace.
- **Stage 2.** His bones fall. Three seconds later prints start up the steps towards them. He's a faint shape, a little brighter as he swings. In the pool everything's wet, so there are no prints to see, and an open pit is a bad place to be anyway. Three swings land on a bench with a crack that tells them where he is.
- **The end.** When the ghost is beaten there's nothing left to fight. Three seconds later prints run across the floor in a straight line to the cracked wall. The mace is seen once, swinging. The wall goes, the roof of the passage behind it gives way and the lake comes in through that. Every tablet in the hall lights. The mace lies under the broken wall.
- **They can't be taken for the thing that guards the Eye.** He's a man, he talks to nobody, he's shut in, and the picture at 19 is of coils.
- **How they know it's him.** The dripping stops in 22. The doorway has been blocked in a hurry from the other side. They've seen him twice: in the practice pieces at 10, and his knock under the lid. There's a bench and a basin of water.
- **Nobody skips him.** The leaf at 21 shuts behind them, and the one way on from there is the wall that he breaks. The old stair beyond it comes up at the foot of the shaft behind a stone door that's barred on the stair's side, so nobody gets to her chest or the back of the wall from there.
- **Shot from 22.** The gap is at the quiet room's end of an L-shaped passage, 5 metres and then 5 more, so nobody standing behind the gap has a line to his hall. He comes as far as the gap after somebody in the passage.

## Traps, and the sign of each

Each can be seen by somebody who looks hard. Nobody says a word about any of them.

| Trap | Harm | Sign | What to do |
|---|---|---|---|
| 1. Blocks from the lintel | 69, 47 after armour | The paving is cracked in one straight row under it. There's a clean dark line in the lintel | Don't pull the rings, or stand to one side and use a long reach |
| 2. A block by the picture | Kills | Chipped flagstones along that stretch | Press from the far side of the trunk |
| 8. The flat step | 47 | Every other step is worn hollow | Step over |
| 7. Spikes in eight doorways under the water | Kill | Pale scratches on the eight sills | The ninth |
| 9. Spears | Kill | Small dark holes in the pictures on the four false doors, and thin scratches on the floor straight out from them. The pot has neither | Her door |
| 11. The stone | Kills | Crushed shell in the floor of the pit. The chains rattle for 12 seconds | Run, or don't be there |
| 13. The ring | Kills | Smooth silt over it, and a circle of small holes under the silt | Leave it |
| 15. The chain | 110 | A groove worn in the wall where it has struck | The gap |
| 18. The blue flame | 110 | None needed. It's in plain sight and soot marks the roof over it | A splash, then run |
| 21. Darts | 110 a volley, poisoned | The mouths that shoot are open and black. The two standing have theirs shut | The right lane |
| 23. Spears from four tablets | Kill | A small dark hole in each palm | The one that she faces |
| 5. The slabs | A fall of 4 into water, nothing | No moss in the joints of the ones that move | The marks |

## What happened here, and where it's learnt

| What | Where |
|---|---|
| A carver cut a red jewel from the sap of a weeping tree | 2 |
| It can fill every tree and it can cut every tree off. Nothing says what makes the difference | 7 |
| She had an enemy, a priest who wanted things to end | 10: the practice pieces |
| She cut a piece out of her own warning, because the priest was learning from it. What was it? | 7: the gap in the great tablet, in plain sight beside the knot. 10: the hole in the small copy. What she scratched on the table says why, for whoever reads it. **Nothing in the house answers that.** The piece isn't here, and the chips are too small to tell |
| False doors were made to catch thieves | 9 |
| The last keeper sat down on the drain so that nobody could go further | 13: his bones on the drain. His scroll at 14 says the rest |
| Three of the Unbound swam in by a crack and were caught | 20, 21, and the letter |
| The old people drank and most of them died anyway | 21, and the letter |
| She shut the priest under a lid, painted how to open it and then sat in front of it until she died | 23 |

Somebody who notices none of it still knows that a dead woman was guarding something and that they've let it out.

**About the jewel,** the second tablet has it in the same knot in both halves. There's no hand on it in either. What the picture shows is that the Eye can do both.

## What there is to read

The owner, on #169: "I'm imagining reading stone tablets and slabs, maybe some books and/or old parchment scrolls or notes or whatever. All needs to be embedded in the quest stages/milestones so the player has to find them."

**Who can read it.** The old words are in Jel, which is still written with the same signs, so anybody of any race who's been in Argonia long enough to reach this island has learnt to read them off boats and boundary stones. This is ours. The lore that we hold says nothing either way.

**The five tablets tell the player all that they need,** for the quest and for every puzzle, along with what there is to see. The five smaller things are flavour for somebody who likes to read. Nothing opens on one, no stage waits on one and no marker or journal line points at one.

**How a tablet is read.** Her painted hand is on each of the five, with the words under it. The player lays a hand on hers and the words come up as a page. Dry, there's no hand and there are no words.

**How the place asks for each one:**

| To be read | Where | What asks for it | When it counts as read | If they go past |
|---|---|---|---|---|
| The Tablet of the Jewel | 2 | Her hand is at the near end of the wall that they have to look at | Their hand on hers | The journal sends them back. The Dry House never floods |
| The Tablet of the Trees | 7 | Her hand is where the steps go down into the pool | Their hand on hers | As above |
| The Tablet of the Knot | 11 | They walk right up to it when they cross under the raised stone. It stays up until they turn the wheel, so there's no hurry | Their hand on hers | The journal sends them back. The Tanks never flood |
| The Tablet of the Coils | 19 | It shuts the way to the lake and turns under their hand | The same press that opens it | Nobody can |
| The Tablet of the Warriors | 21 | It's on the leaf that shuts the hall, which swings in under their hand | The same press that opens it | Nobody can |
| The keepers' slab | 2 | It's beside the way in | Using it | Nothing waits on it |
| The Breton woman's notebook | 6 | It lies on a stool in a room that they cross | Using it | As above |
| The carver's table | 10 | It's the table in the middle of her workroom | Using it | Nothing waits on it |
| The last keeper's scroll | 14 | It's on the bed beside the chest | Using it | Nothing waits on it |
| The letter to Cuts-the-Old-Knot | 21 | It sticks out of the coat of the man beside the door | Using it | The quest goes on. The record owns its words |

The quest isn't finished until the first three have been read as well. Somebody who swam out with the lake and had walked past one comes back in through the eye for it. The fourth and fifth are behind the lake by then, but nobody gets that far without them. The letter goes under as well. The slab, the notebook, the table and the scroll stay dry for good.

**Help for the rooms in the words,** each a step short of the answer: 2 (water does nothing for stone that isn't hers), 7 (the second picture is larger), 19 (they walked on the thing), 21 (the way of somebody who came back). 11's tablet is read after its puzzle, so there's none in it. The notebook at 6 mentions a door too many, which anybody can count for themselves at 7.

### The Tablet of the Jewel (2)

*Under her painted hand. Cut in the tablet's own stone and painted, so it shows as the picture does.*

> A great Hist tree wept, though nobody had hurt it. Its red sap ran down into a lump as hard as stone. The kings gave me the lump and I cut it into a jewel. I call it the Eye because it seemed to look at me while I worked. The tree has made no more since.
>
> Rain brings out the colours in my stone. It does nothing for other stone.

### The keepers' slab (2)

*Cut as deep as a finger into the wall beside the way in. It's ordinary stone, and there's nothing in it to wash off.*

> Pupils. Leave your sandals here and your noise with them. The birds came before you and they stay.
>
> Go through and sit on the benches. You'll be called in when you're called. Nobody has ever died of waiting.

### The notebook on a stool (6)

*Paper, wrapped in oiled cloth and left in a warm, dry room. The covers have rotted. It belonged to a Breton woman who came to draw the pictures.*

> I can't make my drawing of the pool agree with itself. I sat on the stairs and drew the wall. Then I drew the water under it, and I've put in a door too many. I've done it twice now. My eyes are tired.
>
> Every door that I can reach from the edge is paint. I beat on them until my hands hurt. The ones in the water look so much blacker. I'll leave this here where it's dry and swim down to the nearest.

### The Tablet of the Trees (7)

*Under her painted hand, where the steps go down into the pool. Cut in the tablet's own stone and painted, so it shows as the picture does.*

> The Eye joined the trees together. I saw it. Every tree in the marsh was in leaf and none was alone. Our young hatched already knowing their tree. The kings asked me to paint that.
>
> The same Eye cut every tree off from the rest. I saw that too. The sap went cold in our bowls. Our young lay in their eggs and wouldn't wake. Nobody asked me to paint that. I've painted it larger.

### What the carver scratched on her table (10)

*Scratched into a stone table top with the point of a chisel. It's dry in here and nobody has used the table since.*

> He came again with his chain. He stood in front of my small picture from dusk until the birds woke. I thought that the warning had reached him at last. Then I saw his hands move. He was practising.
>
> So I've cut out the part that he was learning from. I won't paint it again, on this or on the great one. They'll see the hole and ask me what was in it. Let them ask.

### The Tablet of the Knot (11)

*Under her painted hand, in the narrow place beyond the stone. Cut in the tablet's own stone and painted, so it shows as the picture does.*

> The kings have another house, far greater than this one. They built it over deep water and were proud of it. The roots were there first. Every tree in the marsh sends one down there, however far it has to go. They meet in the dark and close round the Eye like fingers.
>
> They let me down on a rope to draw it. I could hear the house above me creak. I could hear my own blood. I've never been so far from a fire.

### The last keeper's scroll (14)

*Eel skin, written on with soot and fat. He left it rolled in a stoppered clay jar on the bed, in a room that stays dry.*

> No more pupils come. The others have gone home and I've told them that I'll follow.
>
> I won't. The door at the bottom of the tank is only a door, and a strong man could open it. So I'll let the water in on top of it and go and sit on the drain. Water doesn't trouble me. I'll be hungry, then I won't be.
>
> If you're reading this, you've moved me. I don't know if you're better than the ones I was afraid of. There's oil in the lamp and the bed is sound. Sleep first. Then go home, if you've any sense.

### The Tablet of the Coils (19)

*Under her painted hand, on the tablet that shuts the cave. Cut in the tablet's own stone and painted, so it shows as the picture does.*

> We went down to the roots in a boat. It was lying there before we came. We took the first loop for a ledge and tied the boat to it. Four of us got out and walked. We walked to the end of the lamplight and it was still under our feet. Then it breathed in.
>
> It lies in coils round the roots with the Eye in the middle. I've carved as much of it as I saw. The kings want me to give it a face. I didn't see one and I won't invent it.

### The Tablet of the Warriors (21)

*On the outside of the leaf of stone that shuts the hall, under her painted hand. Cut in the tablet's own stone and painted, so it shows as the picture does.*

> I painted the nine warriors while they drank their sap. They stood still for that. Hist sap makes you strong and slow to be afraid. They went singing down to the thing in the coils.
>
> I painted them again when it was over, on the wall across from the first. Seven of them didn't get up. They had all been so sure of the way.
>
> If you have to go down there, drink first. Then go the way of somebody who came back.

### The letter to Cuts-the-Old-Knot (21)

*Paper, folded and tucked into the front of the dead man's coat with its edge showing. The coat is oiled and he hasn't been dead long.*

> To Cuts-the-Old-Knot, who leads us.
>
> You were right. They drank sap before they went down to it. There's a wall of them here with their bowls, nine in a row, and it's the last thing that I needed to see.
>
> You should know the rest. Most of them died anyway. They drank what we drink, and it wasn't enough. We'll need far more than we have.
>
> I can't bring you this myself. The crack that we swam in by has fallen in and one of us is under the stones. The door has shut behind me. The other one tried to cross this hall. Something in the water got its teeth into my leg and I can't stand.
>
> Walks-at-Low-Water

## The quest

`mn05`, *The House of the Eye*. The needs are met at 2, 7, 11, 19 and 21, and the way out at 26 ends this part of it. [One command](../../../../../docs/design/paper-playtest.md) puts the two side by side.

- Nobody finishes without beating the priest. The fifth tablet's leaf shuts behind them, and from there the way out is the wall that he breaks. The stage after the fifth tablet begins once they've read it and are standing in the hall, with the leaf shut. Somebody who reads it and turns away is still at the stage before.
- All five tablets are on the way through, so nobody reaches the end without them. Each counts once it's been read, sent or not, in any order.
- The five tablets' words are what the quest must have. The dead man, his jar and his letter can be missed.
- Nedhiel waits on the broken jetty. She doesn't come inside. She has never brought anybody here before, and she still stands there after she's felt the island shake. Somebody who swam finds nobody.

## Each room, in the order it's walked

The page has the scene at each number. What follows is what the room's builder needs that the page doesn't say.

- **1.** The birds must be seen from the boat. They come out when somebody lands.
- **2.** The trough refills in a minute from the bowl. The water runs over the whole wall at once, and the splash covers the change of picture.
- **3.** Nests, droppings and feathers on four of the six. Nothing at all on the two.
- **5.** Only the slab under their feet colours. It lasts 20 seconds after they leave the water. Crossing takes 14 metres of walking, 13 seconds at a walk of 1.1, 3 at a run.
- **7.** The water has to be clear to the bottom. One lamp is hidden under it, shining on the lower half. The water's surface mustn't reflect here, or there'd be two reflections. All nine doorways are equally black from in front. The eight false ones are an arm's length deep.
- **11.** The water rises and falls in four steps of about 0.7.
- **13.** The tank empties in four steps, over ten seconds, with a roar from under the floor. The stream from the pipe runs on into it for good and straight down the drain, which is 2 metres wide. Before that the stream spilt through the slot in the rim. Both lead down to the black lake at 19, which seeps away through the rock as fast as it fills. The leech comes to rest wherever it is.
- **15.** From here the sound of the birds can be heard again, far up.
- **19.** The back is half a metre under, the colour of the water, with weed on both sides of it.
- **23.** Nothing starts until the hand is pressed. There's no time limit.
- **25.** The lake rises in ten steps of about 4.

## Branches and joins

| Where | They | Dead? | Where now, and with what | How they go on | What they've missed |
|---|---|---|---|---|---|
| 1 | Swim round the island and look for another way | No | The lake, with crocodiles in it | Back to the landing. The crack the Unbound used is shut | Nothing |
| 3 | Run past the two of them | No | The gallery, with both behind | They follow as far as 5, and the slabs drop them in the cistern as well | Nothing |
| 4 | Shoot or shout through the bars | No | The same place. Nobody hears | | |
| 5 | Fall | No | The cistern, two crabs | The steps | Nothing. It's what they needed |
| 7 | Breathe water | No | The bottom of the pool | The doorway | Nothing |
| 7 | Swim into a wrong doorway | Yes | | The last save | |
| 9 | Pull a wrong door | Yes | | The last save | |
| 10 | Walk straight through | No | 11 | | The story of the two of them |
| 11 | Are in the bay with the stone up | No | The bay | A ring there starts the chains too, so nobody waits for ever | |
| 11 | Are in the pit as it lands | Yes | | The last save | |
| 13 | Fight the leech in the full tank | Perhaps: 35 a bite, and it's faster | The tank | The steps | It's harder. That's all |
| 15 | Jump down the shaft | It's shut by the leaves. 2 down, nothing | On the leaves | A step back up to the ledge | |
| 15 | Jump after it's open | Not at full health. It's 12 metres, and a fall of 12 costs 100 before any armour or skill. That leaves a warrior of this level 98, a thief 56 and a mage 42 | The foot of the shaft | On to 18 | |
| 17 | Shoot down the grating | No | The same place. The arrow lands in water | | |
| 19 | Fall in | In a few seconds, unless they get back on the back or the shore | Deep water, eight leeches | The back, or the near shore | |
| 21 | Step into a neighbouring lane | A volley, 110. The second kills | That lane | Back, or on | |
| 21 | Read the fifth tablet and turn away | No | The fallen passage | The leaf stays open. They can leave by 15 and come back. The quest waits at the stage before | Nothing |
| 21 | Go in and want to go back | No | The hall, with the leaf shut and no handle | On to 22, where they can rest | |
| 21 | Run past the dead man | No | | On | The letter |
| 24 | Run back out | No | 22 | He stays and doesn't heal. They rest and go again | |
| 17 | Try the stone door | No | The same place. It's barred from the other side | On to 18 | Nothing |
| 25 | Stay below | No. It rises to the ceiling. Somebody who can't breathe water drowns after about ten seconds without air | The shaft | Swim up. There's air over the water the whole way | |

**Joins.** The short cut is the one place where two ways meet. From the great door by the keepers' stair they come to the ledge at 15 with everything above either done or skipped. Nobody can come that way first, because both doors are barred on the inside. Somebody who comes back by it finds 1 to 14 as they left them. The stores are then a minute's walk away.

## The way out

The stair behind the broken wall leads to a stone door, barred on the stair's side, and the foot of the shaft. The water follows. It comes in through the roof of the passage behind the wall. In the shaft they swim up, and the water goes up ahead of them in steps, so there's no wait. Somebody in heavy armour walks up the keepers' stair round the walls. Both come out at +0.5, a step above the lake, and go along the passage to the great door, which unbars from this side.

## Who might come, and when

| Who | What's different |
|---|---|
| Never heard of the quest | Nothing in here. Nedhiel takes no money. It's three drinks and a hard word that get her to row, or they swim. The five tablets count for later, once they've been read |
| In the middle of it | The journal moves on as each tablet is read |
| Finished it some other way | They can't have. The quest needs the tablets |
| Left halfway | Everything is as it was. The tank stays empty, the leaves stay open, the dead stay dead |
| Comes back after the flood | The great door is open. The shaft is a square pool, level with the lake. The stone doors at the ledge and at the foot hall are held shut by the weight of the water, by the same rule as number 13. The Dry House and the Tanks are dry, and they reach them through the eye. Tablets 1, 2 and 3 are still there. 4, 5, the jar and the dead man are behind the lake for good. All the bones lie still |
| Comes back without having finished, by the eye | As "left halfway" |
| A werewolf or a vampire | Nothing changes. The water kills neither |
| With a called-up creature | It can set off a plate and can hold the leech's attention. It doesn't solve anything |

## Can we build it?

Four things here are untried by us. The plan had six.

| What the player sees | How it's done | How sure, and where it says so | New things | The plainer version |
|---|---|---|---|---|
| **A grey tablet turns to colour.** The dungeon rests on this | Two copies of a flat picture in the same place, one shown at a time. They change behind a splash or a sheet of water | Made of known parts. Hiding one piece and showing another by script: `docs/research/skyrim/moving-things.md:114`, `:193`. The Dry House's one | Six tablets, each painted twice. The tree in the shaft, in four pieces | It's already the plainest. If a throw can't hit a picture, a press says "Wet the tablet" |
| A trough tips and water runs down a wall | One moving model and a sheet of falling water switched on | Skyrim does it for bridges and gates: `docs/research/skyrim/moving-things.md:59-64` | A trough | The water starts with no trough moving |
| Slabs that drop and come back | The slab is hidden when somebody steps into an unseen box over it, then shown again | Skyrim's mods do it, hiding a thing by script: `docs/research/skyrim/moving-things.md:114` | A slab | They stay gone until the next visit |
| The slab under wet feet is coloured | The same two copies, for the eleven sound slabs. A box round each, and a timer that starts when the player leaves the water | The same script as the tablets | | The whole floor is coloured for 20 seconds |
| A lower half under clear water, with nine openings in it | A picture in full colour, always, and water with no reflection | To be tried: how far down a picture reads through our water | | The lower half stands nearer to the surface, with lamps along it |
| Spikes, spears, darts, falling blocks | Skyrim's own traps, set to our harm | Skyrim does it: `docs/research/skyrim/moving-things.md:66` | | |
| **Water that goes up as a stone goes down** | Flat sheets of water at four heights, one shown at a time | Skyrim moves its own: `docs/research/skyrim/moving-things.md:161` and `docs/research/dungeon-design/v2/mechanics.md:44`. We haven't done it. The Tanks' one, used again at 13 and 25 | | Two heights, behind a black second |
| The great stone | One big piece between two places. It drops when the 12 seconds are up. A box under it kills whoever's in it at that moment. It never has to push anybody | Skyrim moves placed pieces between two places: `docs/research/skyrim/moving-things.md:59-64` | The stone | |
| The tank's door gives by a hair | One short movement | As above | | A line of words: "It gives a little. Something's pressing on it" |
| The big leech, quick then slow | One creature with its speed changed when the tank is empty | To be tried | The leech at a larger size | Two creatures, swapped behind the roar |
| The chain at ten places | Ten boxes along one chain. Nine fling it back | Made of known parts. Each is an ordinary press | | Three places |
| A blue flame that a splash puts out | A flame and its harm, hidden when the splash hits and shown again 4 seconds later | The same script as the tablets | | It burns in bursts, and they run between two |
| Darts from plates in seven lanes | Skyrim's plates and dart traps | `docs/research/skyrim/moving-things.md:66` | | |
| The priest in two stages | Two creatures that don't heal. As one dies the other stands up. His last swing is prints set down in a line, the mace shown once and the wall hidden | The guide asks for a trial of this before any major boss: `docs/phases/next-big-session.md` | | One creature with twice the health, whose look changes |
| **A faint ghost who leaves coloured prints** | Our own ghost shader at its faintest. A print is put down where he is every half second and taken away after 10 | Ghosts: `docs/design/blocks.md:94`. The prints are made of known parts. The Practice Ground's one | A wet footprint | He's only faint. He's seen well enough to fight |
| The lake climbs the shaft | The same sheets as at 11, ten of them. The player swims by themselves. Nothing carries them | As at 11 | | They walk up the stair with water falling in beside them |
| A door held shut by water for good | It locks | Ordinary | | |
| The gourd | A power with a thrown splash, and a quest thing in the pack | Made of known parts, as a power of ours: `docs/design/blocks.md:380`. The hit on a tablet is to be tried | The gourd | A press on each tablet |

**Untried by us, to be tried before anything is built, in this order:** a thrown splash that changes a tablet; water that changes height with the player in it; two creatures, one after the other, as one boss, with neither of them healing; climbing refused on polished stone. The smaller questions go with them: how well the picture under the pool reads, how far somebody jumps, how long the priest's openings last.

### What has to be made

Six tablets with two looks each, the front with the eye, the trough, the slab, five false and true door fronts with their hands, the great stone, the painted row at 15, the striped walls at 18, the long back with its humps, two walls for the hall of nine, the turned seat, the tree for the shaft, the gourd, the priest's collar. Everything else is from the Xanmeer stone and the drowned Xanmeer that we have. Nothing is Nordic.

## What was looked at, and what was dropped

- **A drain to close at 13, so as to float up.** It was the great stone's answer over again.
- **Fire for the priest, and bowls of it.** See the fight.
- **A full ghost that can't be seen at all.** It depended on one more untried thing and was no better.
- **Being carried up by the water.** They swim.
- **A hand on the Eye in the second tablet.** It answered a question that the story has to keep open.
- **A body that the flood brings up with its letter.** The quest doesn't need the letter now.
- **Levers for high and low water.** The Root Cistern has them, and so will the end of the main quest.

## The rounds

| Round | What was found | What changed |
|---|---|---|
| The plan, read by the lead | The letter held up the quest. Six untried things were a lot. The second tablet gave something away | The letter may be missed. The list above. No hand on the Eye |
| The guide's new rule on last fights | The fight had three attacks of different kinds and two things in the room | One weapon, one kind of cover, one change a stage |
| The place's record | The bowl drips all round | The eye is sheltered by the rim, apart from one drip |
| My own walk through the page and the 3D rooms | Ceilings near the edge stood higher than the pyramid. The door in the hall of nine was behind the picture. Map labels gave away the still pool | Lower ceilings. The picture is over the door. The labels say what's seen |
| Two fresh readers and the quest's own reviewer | Seven puzzles could be passed by pressing everything or swimming at it. One lane in four was safe. The chest could be taken before the fight. The gourd did little. Nothing to fight from 6 to 11 | Nine doorways under the pool and one of them real. One lane. Leeches and sheer sides at the lake. Wrong presses kill at 2, 9, 13 and 23. 13 has a false ring and 23 has four false tablets. A fight on the long stair. The gourd puts out a flame and stops a swing. Chisel and chest wait for him |
| A fresh walk through the page and the 3D rooms | The old stair gave a way to the chest and round the boss. Somebody could finish without meeting him. The first two tablets told their own rooms' answers. His third stage asked for nothing new. The room and the map had two different safe paths | A barred door at the top of the old stair. The fifth tablet's leaf shuts behind you. The words of all five tablets made plainer. Two stages. One safe path |
| The owner | The player should read as well as look: tablets, slabs, books, scrolls and notes | Words on all five tablets and five smaller things to read. The fourth and fifth tablets are doors that open under the reader's hand |
| The owner | Ten things to read was a lot. Five tablets for what matters, the rest as flavour | Nothing waits on the smaller things. The gap in the warning can be seen on the great tablet itself |
