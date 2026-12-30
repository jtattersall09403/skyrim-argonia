# Fort Gysilla: a stealth dungeon on paper

**In a sentence.** The soldiers of a lake fort live inside a mountain of old straw, so there's one thing they're all afraid of, and you're the one deciding where the smoke comes out.

This is a proposal. No place record, quest or lore has been changed. The plans are drawn in squares of one metre from `floors.py`. `walk.py` walks every guard second by second and proves each crossing, and its results are in `walk.json`. `plan.py` writes `plan.json` for the plan checker, which finds no fault.

## 1. What it is

**Kind.** Stealth. **Danger band.** Dangerous (D3), for a player of about level 25. **Length.** About ten minutes for somebody who makes no mistake, and 45 to 60 for everybody else. **Areas.** Nine. **Deaths, very roughly.** Five to ten.

**What the record says, and what is kept.** Fort Gysilla stands on an islet in Lake Ulaish, 360 metres over the water from Truowa. The Empire built it, and its last soldiers stayed. They're Archein, the Argonian families who once ran the countryside for the Empire and sold their neighbours. They never had the hands to strip the roof between two rains, so each new coat of thatch went on over the last. The roof is now three times the height of the fort, and the soldiers live in it. No flame is allowed above the first ramp. Jars of torchbugs light it. Twenty people live here. They're paid to lock up runaways until House Ulvarys' barge comes for them. All of that is in the record or in two of our planned quests, "Archein Coin" and "Tolls of Fort Gysilla", and this design is the quiet way through both.

**By day it isn't hostile.** Anybody may walk in at the gate, buy from the smith, train with the captain, and sleep in the bed at the top of the long ramp. The kitchen and the vault stair are shut to visitors. So a careful player can walk the whole building in daylight first and see where everybody sits. At dusk visitors are walked out, and from then on anybody on the ramps is a thief.

### The seven answers

1. **What will somebody tell a friend?** "I filled their house with smoke to get them out of the room, and it was made of straw."
2. **The best moment, and where.** In the vault. After an hour of keeping out of the light, you step into the one bright square on purpose, so that the prisoners can see you, and a woman you've never spoken to starts screaming for the guard.
3. **What it looks like from the door, how it's lit, and the shape that's only here.** A cone of straw as high as a cathedral, with a green-gold light in its point. Inside, everything is reed: this year's coat is yellow, and each floor down is older, grey, then brown, then black. The brick flue goes down through the middle of all of it. The light is green-gold and comes from jars. The only red is at the bottom.
4. **What it sounds like, and where the sound stops.** Dry straw settling, all the time. And about every fifty seconds, very faint, three knocks come up the flue. You hear them on every floor. They stop only when you've met the man who's knocking.
5. **Who's in it, and what they want.** Tired soldiers who want their beds and are frightened of fire. A jailer who wants an answer. Three runaways who want to get out before the barge comes.
6. **The prize, and would you walk back for it?** Three people. The Thatcher's Boots, in which stamina comes back faster. A steel hook two metres long that pulls people to you. The fort's toll chest, if you're greedy. Yes, for the boots and the hook.
7. **What does the player do here that they don't do anywhere else?** They choose where a house full of people will run to.

### The people, all twenty

| Who | Where at night | In this dungeon? |
|---|---|---|
| The captain and the commander | In the gatehouse, asleep | No. Both are wanted by quests, so they're kept away from every fight inside |
| The smith | In the smithy in the yard, asleep | No |
| Two gate guards | On the landing outside the gate, facing the lake | Only for somebody who comes by the gate |
| The wall-walker | On the wall, east side | Area 1 |
| The reed-cutter | In the loft | Area 3. No fighter. She runs for help |
| The smoke-watch | On the long ramp | Area 4 |
| The bed-counter | In the sleeping coat | Area 5 |
| Four soldiers and kin | Asleep in the sleeping coat, in four of its six hammocks | Area 5 |
| The ramp man | At the head of the lower ramp | Area 6 |
| The sergeant, three dicers and the toll-master | In the barracks hall | Area 7 |
| Counts-the-Lids | In the vault | Areas 8 and 9 |

**The prisoners.** Tall-in-Shallows, who shouts. Ukka-Ei, who doesn't speak. An old man who won't give his name.

### The story in the things

Nobody tells it. Somebody who reads nothing still sees the hook, the lids, the knocks and the boots.

- **On both ramps,** a clay tag is pegged where one coat of straw meets the next, with a year and who laid it. "Laid by Reed-Upon-Reed, line held by Counts-the-Lids." The same two names, forty times. Going down, you go back through the years. Then there's a black coat with no tag. **Above** that coat the names are different.
- **In the sleeping coat,** the bed-counter bends to six hammocks. Two are empty. He stops at those as well.
- **The knocks.** Three, and then a long wait.
- **In the hollow behind the third lid** are a pair of boots, side by side, toes to the lid. When the old coats caught, the thatcher went down to shut the flue by hand, and saved the fort, and didn't come out. His friend has knocked on that lid every night since.

## 2. The rule of the smoke

The oldest coats at the bottom have been smouldering for nineteen years. The flue carries the smoke up and out through the point of the roof. It has a small iron door on each floor.

- **When the kitchen's door is open,** air rushes in there and the flue roars and draws. Nothing comes out anywhere else, even from an open door.
- **When the kitchen's door is shut,** which is how they leave it at night, the flue hardly draws. Smoke comes out of any other door that's open. After twelve seconds somebody smells it.
- **What they do about it** is always the same. Whoever's nearest runs to the smoking door with a wet hide and beats at it. One person runs to the kitchen and opens the door there, so that the flue draws. You hear it start to roar, and the smoke stops. Then they shut both. An open flue makes the old coats burn faster, so they never leave it.
- **Nobody asks who did it.** They ask where. Doors have come open before.
- **While they're beating and shouting they hear nothing.** They can still see.

The player is never told this. They can see the smoke-watch open a door a finger's width and wave the wisp away (area 4). The first time they use it themselves, the building shows them the whole drill (area 6). In area 7 they have to use it backwards.

## 3. The plan

![Plan](plan.svg)

In this drawing and in `plan.json` the keep and the vault are split into smaller rooms than the areas below: 7 is the landing, 8 the kitchen, 9 the hall (area 7), 10 the vault and 12 the lock-room (area 8), 11 the gallery and 13 the hollow (area 9). The squares further down are the exact plan. North is up. Heights are in metres above the lake. The thatch is drawn as you face it from the yard. The inside is about a third wider than the first sketch of the outside in the record, so the cone has to be built a little fatter.

`#` solid, `.` floor, `"` dry straw that rustles, `B` something tall to hide behind, `b` something low that hides you while you creep, `|` bars, `%` the wall-walk, `~` the lake.

| Letter | What it is | Letter | What it is |
|---|---|---|---|
| `1` on the islet | Where you climb | `F` | A door in the flue |
| `w` `g` | Wall-walker, gate guards | `s` `e` | The sill you come in by, the slit into the crawl |
| `c` `S` `k` `r` | Reed-cutter, smoke-watch, bed-counter, ramp man | `z` | A bed, or somebody asleep |
| `d` `G` `T` | Dicers, sergeant, toll-master | `t` | A trap |
| `H` | The serving hatch | `Y` | The yard door, barred inside |
| `L` | Counts-the-Lids on his stool | `*` | The lit square |
| `p` `O` | Prisoners, the lock-room door | `K` | The key on its nail |
| `1` `2` `3` in the vault | The three iron lids | `h` | A skeever under the straw |
| `v` `^` | Way down, way up | `<` | The ash chute |
| `$` | Something worth having | `n` `o` `/` `_` `D` on the thatch | Nests, rotten thatch, a lip that leans out, a ledge, the way in |

**1. The islet: yard 1 metre above the lake, wall-walk 8**

```text
    0         1         2         3         4         5         
    012345678901234567890123456789012345678901234567890123456789
  0 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  1 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  2 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  3 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
  4 ~~~~~~~~~~~~~~~~~~~~~1~~~%%%%%%%%%%~~~~~~~~~~~~~~~~~~~~~~~~~
  5 ~~~~~~~~~~~~~~~~~~~~~%%%%%%%%%%%%%%%%%%~~~~~~~~~~~~~~~~~~~~~
  6 ~~~~~~~~~~~~~~~~~~~%%%%%%..........%%%%%%~~~~~~~~~~~~~~~~~~~
  7 ~~~~~~~~~~~~~~~~~%%%%%................%%%%%~~~~~~~~~~~~~~~~~
  8 ~~~~~~~~~~~~~~~%%%%......................%%%%~~~~~~~~~~~~~~~
  9 ~~~~~~~~~~~~~~%%%%........................%%%%~~~~~~~~~~~~~~
 10 ~~~~~~~~~~~~~%%%........B...................%%%~~~~~~~~~~~~~
 11 ~~~~~~~~~~~~%%%.........B....................%%%~~~~~~~~~~~~
 12 ~~~~~~~~~~~%%%..........B.....................%%%~~~~~~~~~~~
 13 ~~~~~~~~~~%%%..................................%%%~~~~~~~~~~
 14 ~~~~~~~~~%%%....................................%%%~~~~~~~~~
 15 ~~~~~~~~%%%......................................%%%~~~~~~~~
 16 ~~~~~~~~%%........................................%%~~~~~~~~
 17 ~~~~~~~%%%........................................%%%~~~~~~~
 18 ~~~~~~~%%.........########################.........%%~~~~~~~
 19 ~~~~~~%%..........########################..........%%~~~~~~
 20 ~~~~~~%%..........########################..........%%~~~~~~
 21 ~~~~~%%%..........########################..........%%%~~~~~
 22 ~~~~~%%...........########################...........%%~~~~~
 23 ~~~~~%%...........########################...........%%~~~~~
 24 ~~~~~%%...........########################...........%%~~~~~
 25 ~~~~%%............########################............%%~~~~
 26 ~~~~%%............########################............%%~~~~
 27 ~~~~%%............########################............%%~~~~
 28 ~~~~%%............########################............%%~~~~
 29 ~~~~%%............########################............%%~~~~
 30 ~~~~%%............########################............%%~~~~
 31 ~~~~%%............########################............%%~~~~
 32 ~~~~%%............########################............%%~~~~
 33 ~~~~%%............########################............%%~~~~
 34 ~~~~%%............########################............w%~~~~
 35 ~~~~~%%...........########################...........%%~~~~~
 36 ~~~~~%%...........########################...........%%~~~~~
 37 ~~~~~%%...........########################...........%%~~~~~
 38 ~~~~~%%%..........########################..........%%%~~~~~
 39 ~~~~~~%%..........########################..........%%~~~~~~
 40 ~~~~~~%%..........########################..........%%~~~~~~
 41 ~~~~~~~%%.........########################.........%%~~~~~~~
 42 ~~~~~~~%%%........................................%%%~~~~~~~
 43 ~~~~~~~~%%........................................%%~~~~~~~~
 44 ~~~~~~~~%%%......................................%%%~~~~~~~~
 45 ~~~~~~~~~%%%....................................%%%~~~~~~~~~
 46 ~~~~~~~~~~%%%..................................%%%~~~~~~~~~~
 47 ~~~~~~~~~~~%%%................................%%%~~~~~~~~~~~
 48 ~~~~~~~~~~~~%%%..............................%%%~~~~~~~~~~~~
 49 ~~~~~~~~~~~~~%%%............................%%%~~~~~~~~~~~~~
 50 ~~~~~~~~~~~~~~%%%%........................%%%%~~~~~~~~~~~~~~
 51 ~~~~~~~~~~~~~~~%%%%......................%%%%~~~~~~~~~~~~~~~
 52 ~~~~~~~~~~~~~~~~~%%%%%................%%%%%~~~~~~~~~~~~~~~~~
 53 ~~~~~~~~~~~~~~~~~~~%%%%%%..........%%%%%%~~~~~~~~~~~~~~~~~~~
 54 ~~~~~~~~~~~~~~~~~~~~~%%%%%%%%%%%%%%%%%%~~~~~~~~~~~~~~~~~~~~~
 55 ~~~~~~~~~~~~~~~~~~~~~~~~~%%%%%%%%%%~~~~~~~~~~~~~~~~~~~~~~~~~
 56 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~g~~~g~~~~~~~~~~~~~~~~~~~~~~~~~~~
 57 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 58 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 59 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
```

**2. The outside of the thatch, seen from the yard. The top row is 29 metres above the lake, the bottom row 1**

```text
    0         1   
    01234567890123
  0  ============ 
  1  =====DD===== 
  2  ============ 
  3  ============ 
  4  ============ 
  5  ========//// 
  6  =nnnn===//// 
  7  =nnnnooo//// 
  8  =nnnnooo//// 
  9  =nnnnooo//// 
 10  =nnnnoooo=== 
 11  =nnnnoooo=== 
 12  =nnnn======= 
 13  ============ 
 14  ============ 
 15  ============ 
 16  ____________ 
 17  ============ 
 18  ============ 
 19  ============ 
 20  ============ 
 21  ============ 
 22  ============ 
 23  ============ 
 24  ============ 
 25  ============ 
 26  ============ 
 27  ============ 
 28  ____________ 
 29               
```

**3. The drying loft, 28 metres above the lake**

```text
    0         1         2    
    0123456789012345678901234
  0 #########################
  1 #########################
  2 ########.........########
  3 ######.............#..###
  4 #####................e###
  5 ####..................###
  6 ###...................###
  7 ###...................###
  8 ##........BBBBB........##
  9 ##..BBBB.........BBBB..##
 10 ##..B..................##
 11 ##..B......###.........##
 12 s...B.....F###.........##
 13 ##..B......###.........##
 14 ##..B..................##
 15 ##.....................##
 16 ##..BBB...........BBB..##
 17 ###...................###
 18 #.....................###
 19 #.z..................####
 20 #...................#####
 21 ######......c......######
 22 ########.........########
 23 #########################
 24 #########################
```

**4. The long ramp, and the crawl between two coats beside it, falling from 28 metres to 19**

```text
    0         1         2         3     
    012345678901234567890123456789012345
  0 ####################################
  1 ####################################
  2 ####################################
  3 ##############""""""""##############
  4 ###########""""""""""""""###########
  5 #########""""##########"t""#########
  6 ########"""#####....#####"""########
  7 ######"""###............###"""######
  8 #####"""###.....####.....###"""#####
  9 #####"t##....##########....##""#####
 10 ####""##...##############...##""####
 11 ###""##...################...##""###
 12 ###""##..##################..##""###
 13 ##""##..####################..##""##
 14 #####.S.####################...#####
 15 #######F#####################F######
 16 ####################################
```

**5 and 6. The sleeping coat and the ramp head, 19 metres**

```text
    0         1         2         3         4 
    012345678901234567890123456789012345678901
  0 ##########################################
  1 ##########################################
  2 ##########.........#######################
  3 ########.....bzb.....#####################
  4 ######.................###################
  5 #####...................##################
  6 ####..........k..........#################
  7 ####..bzb............bzb.#################
  8 ###.......................#############v##
  9 ###.......................#############.##
 10 ##.........................######.......##
 11 .#..........BBBBB..........######.......##
 12 .#.........BB....B.........######.......##
 13 .#.........B.###..........B.............##
 14 ...........B.###F.........B........r....##
 15 ##.........B.###...........##..##.......##
 16 ##.........BB...BB.........##..##.......##
 17 ##..........BBBBB..........######.......##
 18 ##.........................###############
 19 ###.......................################
 20 ###.......................################
 21 ####.....................#################
 22 ####..bzb............bbb.#################
 23 #####...................##################
 24 ######.................###################
 25 ########.....bbb.....#####################
 26 ##########.........#######################
 27 ##########################################
 28 ##########################################
```

**6b. The lower ramp, falling from 19 metres to 10. Nobody walks it**

```text
    0         1         2        
    01234567890123456789012345678
  0 #############################
  1 #############################
  2 #############################
  3 ######..#####################
  4 #####....####################
  5 ####...######################
  6 ###...#######################
  7 ###..########################
  8 ##...########################
  9 ##..#########################
 10 #...#########################
 11 #..#######################..#
 12 #..#######################..#
 13 #..#######################..#
 14 #..#######################..#
 15 #..#######################..#
 16 #..#######################..#
 17 #..#######################..#
 18 #...#####################...#
 19 ##..#####################..##
 20 ##...###################...##
 21 ###..###################..###
 22 ###...#################...###
 23 ####...###############...####
 24 #####....###########....#####
 25 ######.....#######.....######
 26 ########.............########
 27 ##########.........##########
 28 #############################
```

**7. The keep: landing 10 metres, kitchen and barracks hall 8**

```text
    0         1         2       
    0123456789012345678901234567
  0 ############################
  1 ##v.########################
  2 ##..########################
  3 ##..........###..........$##
  4 ##......................T.##
  5 ##........................##
  6 ##..........###.G.B...B...##
  7 ##..........###...........##
  8 ##.......F..###...........##
  9 ###..##########.....d.....##
 10 ###..##########....bbb....##
 11 ###..##########...dbbbd...##
 12 ###..###.F.####..........Y##
 13 ###..###...####...........##
 14 ##..........###...........##
 15 ##..........###...B...B...##
 16 ##..........###...........##
 17 ##..bbbb....###...........##
 18 ##..bbbb.....H............##
 19 ##..........###...........##
 20 ##..........###...........##
 21 ##..........###...........##
 22 ##..........###...........##
 23 ########################..##
 24 ########################v.##
 25 ############################
```

**8 and 9. The vault, the lid gallery and the hollow, 2 metres**

```text
    0         1         2      
    012345678901234567890123456
  0 ###########################
  1 ####################^.#####
  2 ####################.t#####
  3 ##########............#####
  4 ##########.*..........#####
  5 ##########............#####
  6 ###......|............#####
  7 ###..p...|............#####
  8 ###......O...BB...BB..#####
  9 ###..p...|...BB...BB..#####
 10 ###......|............#####
 11 ###...p..|............#####
 12 ###......|.........BB.#####
 13 ##########.........BB.#####
 14 ##########$.....L.....#####
 15 ##########............#####
 16 ###############..##########
 17 ########.........KB....####
 18 ########..........B....####
 19 ########...............####
 20 ########...............####
 21 #########3###2######1######
 22 ####........###############
 23 ####..h.....###############
 24 ####.h....h.###############
 25 #<..........###############
 26 #..........h###############
 27 ####.$......###############
 28 ####...h.h..###############
 29 ###########################
 30 ###########################
 31 ###########################
```

## 4. How the figures were made

Times assume somebody with little skill, light clothes and no spells. They creep at 0.67 metres a second, hurry at a walk of 1.14, and climb at 1.43. Guards walk at 1.14 and run at 5.3. How far off a guard notices is the guide's worked-out table, and hasn't been tried in the game: 20 metres creeping in plain view, 25 hurrying, 10 to 18 standing still in view by the light, 11 creeping behind somebody's back, 16 hurrying there, and 4 or 8 with a wall between. Two figures are ours. Dry straw underfoot is heard at 8 metres through anything. Outdoors every distance is doubled and a little more, because the game's own setting is 2.1. Each guard has a Sneak skill of 15, set by hand.

**Safe starts** are the seconds in the guard's round at which you can set off and not be noticed. A minus sign means before his round begins again.

## 5. The rooms, in order

### Area 1. The wall. "Go over while he walks away, and be off the skyline before he turns."

**Size.** An islet 52 metres across. Yard at 1 metre, wall-walk at 8. **New here:** the climb, and the whole fort in one look.

**What you see.** You come up out of the lake into reeds on the north side. A round wall, seven metres high, stands on a footing one metre above the water. Behind it is the straw, going up and up, with a green light in its point. A man with a jar on a pole walks the wall to your left and then goes away again.

**Who's there.** The wall-walker. His round is 61.7 seconds. He walks 26 metres along the east wall from the landing side (22.9 seconds), stops 9 to look along the stretch that nobody walks and out at the reeds, walks back, and stops 7 to look for the supply boat. Nobody walks the north stretch because there's nothing out there but reeds. That's the way in.

**What happens.** You climb seven metres of outer wall, where he can't see you, and hang by your hands under the edge for as long as you like. It costs nothing to hang. Then over the top, down the inside onto a heap of cut reed, and behind it.

| Crossing | How far | Takes | Safe starts |
|---|---|---|---|
| Over the wall and down behind the bales | 2 m across the top, 7 m down | 8.3 s | From 20.4 s before he leaves the landing end to 3.9 s after: 24 s in every round |
| Bales, round the corner of the keep, to the west side of the roof | 12.3 m | 18.2 s | From 43.1 s before he leaves the landing end to 1.1 s after: 44 s in every round |

**Places you're safe for ever.** Hanging outside. Behind the bales. Round the corner of the keep.
**Cover.** One heap of cut reed, taller than you, and then the corner of the keep. The reed is there because this is where it's landed and hauled up. It stops a look and an arrow, and it burns. The corner stops everything.
**How a first-timer dies.** They climb over while he's looking straight along the wall. He blows a horn, and there are three of them in the yard in half a minute.
**What somebody who knows does.** Counts to four after he turns.
**What you find.** A salvager's skiff in the reeds with a stamina potion in it.

### Area 2. The outside of the thatch. "Two ways up, and the easy one is the wrong one."

**Size.** 12 metres across, on the west side, from the yard at 1 metre to a sill at 28. **New here:** no guard at all. The whole roof is between you and the wall-walker.

**What you see.** Straw as steep as a church roof. Twelve metres up, the edge of an older coat sticks out and makes a ledge a metre deep. Above it on the left the straw is full of nests, all asleep. In the middle there's a clean stretch, five metres high, with no nests on it. On the right are old thatchers' pegs, and above them the straw bulges out over your head. At the top is a dark opening where a hatch has been left off to let the reed dry.

**The climb.** Twelve metres to the ledge, then fifteen to the sill. The band allows 22 in one go. A warrior or an archer has plenty. From the ledge, the careful way takes about 120 stamina and the nests about 117. A warrior has 172. A mage has 124, so they can do either with nothing spare, and one wrong move on the pegs drops them. The potion in the skiff is for them.

| Way | What it asks | What happens |
|---|---|---|
| **The clean stretch** in the middle | Nothing. It looks best | It's rotten. When you're two metres into it the whole sheet comes away, and you go down with it to the yard: 88 health, and the wall-walker comes to look |
| **The nests** on the left | 15 metres straight up, 10.5 s | Forty marsh finches go up at once. The reed-cutter puts down her knife and comes to the sill to see, and she's there in 8 seconds, before you are. Anybody who climbs on meets her face to face. Anybody who hangs still under the sill for half a minute hears her go back to her bench |
| **The pegs** on the right, and a leap | Up seven metres, leap three metres left over the top corner of the rotten stretch, up, and across to the hatch | Nobody ever knows. This is the hard one |

**What there is to notice about the trap.** Birds have nested in every part of that roof but one. The clean stretch is a shade greener than the rest, and has a few toadstools no bigger than a fingernail. If you hang beside it for some seconds a drop of water falls out of it, on a night with no rain.
**Safe for ever.** The ledge.
**Cover.** None, on purpose. Nobody can see you, and you don't know that. You're a dark shape on pale straw with the whole lake behind you.
**How a first-timer dies.** The clean stretch.
**What you find.** On the ledge, one of the thatcher's iron pegs, and the first clay tag, the newest.

### Area 3. The drying loft. "Go along behind the hung reed while she's at her bench."

**Size.** A round room 22 metres across and 7 high, at 28 metres. **New here:** somebody working, and hiding places that somebody made.

**What you see from the sill.** Yellow reed hanging in long rows from the roof to the floor. The flue goes up through the middle, a brick pillar three metres thick, warm. On the far side a woman sits at a bench with her back to you, cutting reed, with a jar in front of her. She's singing under her breath. Three knocks come from somewhere very far down. She stops singing until they've finished, and goes on.

**Who's there.** The reed-cutter, 59.7 seconds.

| Seconds | What she does | Faces |
|---|---|---|
| 0 to 14 | Cuts a bundle at the bench | South, away from you |
| 14 to 20.7 | Walks to the west rack | North-west |
| 20.7 to 25.7 | Feels the bundles to see which are dry | West |
| 25.7 to 32.3 | Walks back | |
| 32.3 to 41.3 | Ties it | South |
| 41.3 to 48 | Walks to the east rack | North-east |
| 48 to 53 | Hangs it up | North |
| 53 to 59.7 | Walks back | |

| Crossing | How far | Takes | Safe starts |
|---|---|---|---|
| Sill to the first row | 8.2 m | 12.1 s | Any time |
| First row to the second | 7.1 m | 10.5 s | -18.8 to 7.7, and 26.6 to 35.2: 26 and 9 seconds |
| Second to the third | 6.4 m | 9.4 s | -6.4 to 6.8, and 9.9 to 34.2: 13 and 24 seconds |
| Third to the slit | 5 m | 7.4 s | Any time |

**Safe for ever.** Every row, the sill and the slit.
**Cover.** Three rows of hanging reed. It stops a look and nothing else: an arrow goes through it, and a flame would take the whole loft.
**How a first-timer dies.** She doesn't kill them. She sees them in the second gap, screams and runs down the long ramp, and the smoke-watch comes up it with a spear while the player's still in a room with one way out.
**What somebody who knows does.** Follows her with their ears. She sings only at the bench.
**What you find.** The visitors' bed, in the bay on the west side. A door in the flue, on the west face. If you open it, smoke comes out, and she's the one who comes, with the smoke-watch behind her. It gains you nothing here. It's a cheap way to learn the rule. In the slit behind the third row, where one coat has shrunk away from the next, there's a gap wide enough for a person.

### Area 4. The crawl between the coats. "You're inside the wall. Move when his light is far away."

**Size.** The long ramp is two metres wide and falls nine metres round a bend 27 metres long. The crawl runs beside it, a metre and a half behind the straw, 36 metres long, a metre and a half high. **New here:** noise, traps, and a guard you see only as a light.

**What you see.** Nothing, at first. Then a green glow comes through the straw on your right and slides along the wall towards you, and you can hear boots, and a man clearing his throat. He passes three metres from your face. The light slides away.

**Who's there.** The smoke-watch, 63.2 seconds. He opens the flue's door at the top a finger's width, sniffs, waves the wisp away and shuts it (5 seconds). He walks down (24.6), does the same at the bottom and has a pull at his flask (9), and walks up again.

**What happens.** The straw under you is dry. He hears it at 8 metres. Keep still and he never knows.

| Crossing | How far | Takes | Safe starts |
|---|---|---|---|
| Into the straw | 8.4 m | 12.5 s | 10.7 to 39.3 |
| To the top of the bend | 9.5 m | 14.2 s | 16.4 to 31.1 |
| Down the far side | 9.0 m | 13.3 s | -6.7 to 4.5 |
| The last of it | 9.0 m | 13.3 s | -12.8 to 10.7 |
| *Bold:* the first two in one go | 18 m | 26.7 s | 10.7 to 18.7 |
| *Bold:* the last two in one go | 18 m | 26.7 s | 56.5 to 60.5 |
| *Wrong:* all of it in one go | 35.8 m | 53.2 s | Never |

**The traps.** Two iron jaw traps for skeevers, which gnaw up from below. One is nine metres in, one ten metres from the end. Each does 88 and holds you for two seconds, and the snap brings the smoke-watch, who puts his spear through the wall. They're under the chaff, from side to side, and have to be stepped over. *What there is to notice:* the chaff lies in a shallow drift everywhere, but there it's been smoothed with a hand. And there's a smell of smoked eel, which is the bait. At the second there's no smell, because something has eaten the eel and got away. A tuft of fur is left.
**Safe for ever.** Anywhere, if you don't move.
**Cover.** The wall itself. It stops a look. It doesn't stop a spear.
**How a first-timer dies.** The first trap, or by hurrying to get away from the light.
**What you find.** The tags, on the straw's inner edge, close enough to read. A dead runaway's bundle, with a paper in it: a debt of eleven days' work, signed over to House Ulvarys. Somebody else once tried this wall from the other end.

### Area 5. Round the flue. "Keep the flue between you, and go round with him."

**Size.** A round room 26 metres across, 5 high, at 19 metres. **New here:** nowhere to stop. It's one crossing, and it's long.

**What you see.** Grey-brown straw. Six hammocks round the wall. In the middle the flue stands inside a ring of bedding hung up to air, three and a half metres out from its middle and higher than your head. A thin man with a jar walks round and round it, and bends over each hammock, and his lips move.

**Who's there.** The bed-counter, 61.8 seconds, walking clockwise. He stops three seconds at each hammock with his back to the room: at 5.5 (north-east), 19.4 (south-east), 27.9 (south), 36.4 (south-west), 50.3 (north-west) and 58.8 (north). With the stops he goes round no faster than you creep. Four people are asleep. A sleeper wakes if you run, or walk within two metres. Creeping doesn't wake them. The hammocks to the south-east and south are empty. He counts them too.

| Crossing | How far | Takes | Safe starts |
|---|---|---|---|
| From the crawl's mouth, round by the north, to the gap in the bedding on the east side | 34.2 m | 50.7 s | From 12.2 s before he starts his round to 9.8 s after: 22 s |
| *Wrong:* the other way, by the south | 35.8 m | 53.1 s | Never |

**Safe for ever.** The mouth of the crawl. Inside the bedding, behind the flue.
**Cover.** The ring of bedding, which stops a look and nothing else, and the hammocks, which hide you only from low down. The room has plenty to hide behind and nothing that hides you from a man who's walking round it. That's the point.
**How a first-timer dies.** They go by the south because it looks shorter, and meet him.
**What somebody who knows does.** Sets off when he bends to the north hammock, and walks round after him, close to the bedding.
**What you find.** Three purses, for a thief with nerve. The empty hammock to the south-east has a folded blanket and a dried reed flower on it. The gap in the bedding, and in it the flue's door.

### Area 6. The ramp head. "Everybody will run towards you, so choose where to stand."

**Size.** A passage six metres long and two wide, then a square room 7 by 8. **New here:** the smoke is yours.

**What you see.** The only way down is behind a man on a stool. He's broad, he has a crossbow across his knees, and he looks straight up the passage at a mat that hangs over its end. He never moves. There's a recess on the south side of the passage, big enough for one.

**What happens.** You can't get by him, and he can't be waited out. Open the flue's door inside the bedding. Smoke starts to come. After twelve seconds the ramp man smells it and comes through the mat at a run, and so does the bed-counter, from wherever he is. They beat at the door for 32 seconds. Then the kitchen's door opens far below and the flue roars.

**The answer, in steps.**

1. Wait inside the bedding until the bed-counter has gone by the south-east hammock and is on the far side, 37 to 53 seconds into his round.
2. Open the flue's door.
3. Go at a walk, not creeping, to the empty hammock on the south-east side, and get down behind it. It takes 11 seconds. You have 12.
4. The ramp man runs past, nine metres away. When he starts to beat at the door, he can't hear.
5. Leave between 13.2 and 21.4 seconds after you opened it, creep out through the mat, down the passage and past his stool. He's looking at the flue.

**Wrong tries.** *The recess in the passage,* where everybody goes first: he runs past it two metres away and sees you. *Staying behind the flue:* they don't find you, but they stand in the only gap until it's over, and you've gained nothing. *The nearer hammocks on the north-east:* somebody's asleep in one, and you haven't time to creep. *Opening it at the wrong moment:* the bed-counter meets you on the way.

**If you miss it.** He goes back to his stool after about a minute. The kitchen's door is shut again. You can do it as often as you like.
**Cover.** The recess lies. It's the only cover in the passage and it's no good. The hammock is poor cover, and it's right.
**How a first-timer dies.** In the recess, with a crossbow bolt at two metres.
**What you find.** His supper, a stamina potion, and a horn. If you've taken the horn, he can't call the hall next time.

**The lower ramp,** 53 metres long, falls nine metres to the landing. Nobody walks it and you can walk upright. It's the rest after the hardest thing so far. Halfway down is the black coat with no tag. Below it the straw is as hard as wood and the tags are the oldest of all.

### Area 7. The landing, the kitchen and the hall. "Make the smoke come out behind them."

**Size.** The landing is 10 by 6 metres, at 10. The kitchen is 10 by 9, at 8. The hall is 11 by 20 and 6 high, at 8. This is the Empire's stone keep, under the straw. **New here:** thinking. Nobody walks about, and you have all the time you want.

**What you see.** From the landing, through an open doorway, you see a slice of a long stone hall, and hear dice. A back stair goes down to a dark kitchen. Both have a door in the flue. From the kitchen a serving hatch, a metre high and three long, goes through the wall into the hall, and from inside it you can see everything: three men dicing at a table, a sergeant leaning by the doorway, an old officer writing on the lid of an iron chest. And in the far corner is the stair down to the vault, 14 metres away over bare floor.

**What happens.** They don't move. One of the three always faces you. So all of them have to be somewhere else, and that somewhere can't be where you are.

**The answer, in steps.**

1. In the kitchen, open the flue's door. It roars.
2. Go up to the landing and open the door there. Nothing comes out. Air goes in.
3. Come back down and shut the kitchen's door. Now the smoke has only one way to go, and it's upstairs.
4. Creep into the hatch, 12.1 seconds. Nobody has noticed yet, or they're just getting up.
5. Two dicers run up to the landing. The third runs through the landing and down the back stair, and he's in the kitchen 17 seconds after you shut the door, so you mustn't be. The sergeant stands in the doorway and shouts up at them. The toll-master kneels to try the locks on his chest, with his back to the hall, until 40 seconds.
6. Leave the hatch between 12.8 and 19.4 seconds. It's 14 metres to the stair, 20.8 seconds.

**Two likely wrong tries.** *Open the landing's door straight away,* because it worked upstairs: the kitchen's is shut, so it smokes at once, and they all run to where you're standing. The far corner of the landing, the back stair and the space behind the kitchen table have each been checked, and somebody sees you in every one. There's no time to get from the landing to the vault, at any pace. *Open the kitchen's door and wait for them to come:* it roars, and nobody looks round, because it does that whenever anybody cooks.

**How the player could work it out.** They saw in area 6 that the smoke stopped when the flue began to roar. Here they can make it roar. The two doors are half a minute apart.

**If it goes wrong.** They settle again after about a minute, with both doors shut. If you go back up the ramp or out of the fort and leave doors open, somebody shuts them.
**Safe for ever.** The landing by the flue, the kitchen and the hatch, while nothing's smoking.
**Cover.** The hall has four oak posts and a table. The posts stop a look and a bolt, but they're spaced for holding up a roof, so none is on your line. The hatch is the best cover in the fort and it's a trap for anybody caught in it, because it has two ends.
**How a first-timer dies.** On the landing, with three men and a sergeant coming through the door.
**What you find.** In the kitchen: food, two healing potions behind the salt, and three bowls set out on a tray with one spoon. In the hall, the toll chest. It has an Expert lock, and its key is on the toll-master. Nobody in a hurry gets it. The guard book is on the table, for the quest.

### Area 8. The vault. "Be seen, by the right people."

**Size.** A stone room 12 by 13 metres and 4 high, at 2 metres above the lake, with no window. A lock-room 6 by 7 behind bars on its west side. An arch leads south into a gallery 15 by 4. **New here:** the light. All night it's been the thing to keep out of.

**On the stair: an alarm.** A cord crosses the third step from the bottom, at the height of a shin, and ends in a row of hawk-bells up in the hall. The jailer put it there, for runaways. If you break it, the sergeant and whoever's with him come down. *What there is to notice:* the cord is the colour of straw, and a wisp of chaff has caught on it, so that it seems to hang in the air.

**What you see from the foot of the stair.** Four things to stand behind: three square pillars and the shadow of the stair. On a stool in front of the arch sits an old man with a long iron hook over his knees. One side of his face is burnt smooth. A single jar hangs in the north-west and lights one square of floor. Behind the bars three people are sitting on the ground. Then all three look up, past the old man. They've seen you. He hasn't. One of the women puts her hand out through the bars, into the edge of the light, and holds it there.

**Who's there.** Counts-the-Lids, 49.6 seconds. He sits 12 seconds facing the stair. He gets up, goes through the arch and along the gallery to the third lid. He knocks three times, and stands there with his head on one side for 14 seconds. Then he comes back. Smoke doesn't move him. He knows the lids are shut. He's just counted them.

| Crossing | How far | Takes | Safe starts |
|---|---|---|---|
| Stair to the east pillar | 4.9 m | 7.2 s | Any time |
| East pillar to the lit square | 10.1 m | 14.9 s | 9.2 to 35 |
| South-east pillar to the lock-room door | 11.8 m | 17.5 s, and 2 to turn the key | 14.7 to 28.9. Go by 21 to be away in time |
| Lock-room door to the lit square | 4.2 m | 6.3 s | 15.2 to 40.5 |
| *Wrong:* for the key, with nobody shouting | 16.2 m | 24.1 s | Never |

**The answer, in steps.**

1. The key hangs on a nail just inside the arch. From his stool he'd hear you. From the third lid he'd see you.
2. While he's sitting down, step out of the west pillar's shadow into the lit square. After a second and a half Tall-in-Shallows starts to scream at him.
3. Step back behind the pillar, at a walk, before he's crossed the room. He goes to the bars and beats on them with the hook, for 24 seconds, with his back to you and too much noise to hear.
4. Don't creep now. Hurry: past his stool, through the arch, take the key, and back behind the south-east pillar. It's 23 metres and 20 seconds, and you can leave your pillar up to 12 seconds after you were seen. Creeping, there's no moment at which it can be done.
5. He sits down again. When he's next at the third lid, go and unlock the bars. The prisoners hold the door shut with their hands, so that it looks locked.
6. Stand in the light again. She screams again. He goes to the bars. They let go of the door and pull him in by the hook, and slam it on him.

Nobody has said they'd do that. The player finds out by asking for the same thing twice.

**Two likely wrong tries.** *Going for the key while he's knocking.* He's looking along the gallery, and it's eight metres. *Creeping for the key under the noise,* because creeping has been right all night.

**If you're cut off in the gallery** when he comes back, stand behind the buttress. He walks by and sees nothing. After one more round she shouts again without being asked, because she saw where you went.
**Safe for ever.** The foot of the stair, behind each pillar, and in the lit square while he keeps to his round, because the west pillar stands between it and his stool.
**Cover.** Three pillars. They stop a look, a bolt and the hook, and they last for ever. They're where the Empire put them, and each has one side that's wrong.
**For somebody with skill.** The lock-room is an Adept lock and can be picked, in 14 seconds, while he's at the lid. That saves the first scream and the key. He still has to be got rid of, because the lids make a noise.
**What you find.** The vault's own chest, in the south-west corner: a steel tower shield, bolts, and sealed brandy.

### Area 9. The lids and the hollow. "The third one."

**Size.** The gallery, 15 by 4 metres. Behind the third lid is a hollow in the old coats, 8 by 7 metres and 2 high, black, with a red glow under the ash. **New here:** nobody's watching, and it's the most dangerous room.

**What you see.** Three round iron lids in the south wall, each a metre across, with a ring in it. Light shows red through the pinholes of the first two. In the third it doesn't.

**The trap.** Behind the first and second lids the fire has been starved for nineteen years. Whoever opens one from in front gets 88 in the face, and four seconds of burning unless they roll. It can be opened from beside its hinge, with an arm out, and then it's only a fire, and there's nothing behind it. *What there is to notice:* the wall opposite the first two has a pale shape on it like an open fan, where the soot's been burnt off. There isn't one opposite the third. And three rings of a worn path in the dust all stop at the third.

**What happens.** The third lid takes four seconds to lift, and it shrieks. It's no use lifting it while he's on his round. Inside, the ash is over your boots. A pair of boots stands on a flat stone, toes towards you. When you take them, or when you reach the middle, six skeevers come up out of the straw: two in front, two from the walls, and two that let you pass and come from behind.

**How a first-timer dies.** The second lid, because something seems to glint behind it. Or the skeevers, with their back to the open floor.
**What somebody who knows does.** Takes the boots from the west side, turns their back to the lid, and has all six in front of them in a hole one metre wide. Skeevers catch fire. A kick into the glow sends up sparks and finishes any that are standing in it.
**Cover.** One flat stone, waist high. It stops nothing, and the skeevers jump it. The hole you came in by is the only good place, and it costs you your way back.
**Safe for ever.** Nowhere until they're dead. Afterwards, all of it.
**What you find.** The Thatcher's Boots. A clay tag in one of them, blank, for that year's coat.

## 6. The short way out

At the west end of the hollow, an ash chute a metre wide slides four metres down through the foot of the wall and drops you in the lake, in the reeds where you came in. The three go first. At its mouth is an iron flap, hinged at the top, that opens only outwards and has nothing on the outside to pull. So nobody can come in by it. The boat in the reeds takes all of you.

## 7. Being seen

- **Whoever sees you** shouts and comes at once.
- **Who else comes** depends on the floor. Straw swallows sound, so a fight in the loft or on the long ramp brings only the people of that floor. The horns are what carry. The wall-walker and the ramp man each have one, and a horn brings the sergeant and the dicers, up the ramp or out of the yard door, in 20 to 30 seconds.
- **They're soldiers.** They shut the mat and the doorway behind them, one holds the way, and the others search in pairs for a minute and a half. They look behind the hammocks. They don't look inside the wall.
- **They won't use fire,** or fight near a jar if they can help it.
- **Then they go back.** The dead stay dead, and their round has nobody on it. The bed-counter covers a hammock over.
- **From outside,** the captain sends nobody in until morning. The next day there's a price on your head at Gysilla, and the smith won't trade with you, as the quests already say.

## 8. For somebody who would rather fight

All twenty at once would kill anybody of this level. Inside there are twelve, on five floors, and each floor is a fight of its own.

| Where | Who comes | Where to stand, and what to use |
|---|---|---|
| Yard | Wall-walker, then two gate guards | The gap between the bales and the wall. One at a time |
| Loft | The smoke-watch, called by the reed-cutter | Cut the cord of a hanging row and it drops on him |
| Sleeping coat | Bed-counter, four just out of bed with no armour, the ramp man with his crossbow | Kill the four while they're getting up. Keep the bedding between you and the crossbow. It doesn't stop a bolt, but he can't see you |
| Lower ramp | Nobody | |
| The hall | Sergeant, three dicers, toll-master | The doorway from the landing, two metres wide. Or shut the kitchen's flue door first with the landing's open: two of them arrive with a wet hide in their hands and no shield, and their shields are still by the table |
| Vault | Counts-the-Lids | Below |

**What it brings.** The toll-master's key, and so the toll chest, which somebody sneaking will hardly ever get. The ramp man's crossbow. No waiting. **What it costs.** The bounty, the smith, and the captain's training.

**The front way.** A fighter can also break in at the yard door, straight into the hall. All five are waiting, and the three outside come in behind.

## 9. The fights

Figures are for D3. An ordinary soldier's good hit takes 39 after armour, and kills a warrior in seven, an archer in five and a mage in three. A heavy blow takes 65: five, three, two. "Blows" below means good hits by a player of the right level with the right gear.

### The soldiers

| Who | How they fight | They die after |
|---|---|---|
| Wall-walker | Bow, 24 per arrow, then a short sword | 4 blows |
| Smoke-watch | Spear. Reaches 2.5 metres | 4 |
| Bed-counter | A cudgel and a jar. He throws the jar | 3 |
| Four sleepers | Knives, no armour, on their feet in 3 seconds | 2 each |
| Ramp man | Crossbow, 39 a bolt, 5 seconds to load. Then a hand axe | 6 |
| Dicer | Sword and steel shield. No shield when he comes with the hide | 5 |
| Sergeant | Sword and shield, and he waits for the others to go first | 7 |
| Toll-master | Won't leave the chest. A good sword | 5 |

| Attack | What it looks like | What beats it | What doesn't | What in the room stops it | Blows you get in |
|---|---|---|---|---|---|
| Sword cut, 39 | The elbow comes up | Block, roll left or right | Backing off one step | A post, a hammock's rope | 1, or 2 after a block |
| Shield shove, 15 and you stagger | He drops his chin behind the rim | Step back, roll to either side | Blocking | The table | 2 to his side |
| Spear thrust, 39 | He turns side on and draws the butt back | Step in past the point, roll right or left | Rolling straight back. It's longer than you think | A row of hanging reed catches the head for a second | 2 |
| Crossbow, 39 | He lifts it to his cheek and stops breathing, one second | Break the line, roll late | Running straight at him before he's shot | A post, a stone wall. Not reed and not bedding | He needs 5 seconds to load: up to 3 |

### Counts-the-Lids

**Who he is, and why he's here.** An old soldier who held the rope for the thatcher for forty years, and has gone on knocking since. He takes the coin for the prisoners because the vault is where the lid is, and it's the only post he wants.

**What you have to work out.** Get him to stand where his own fire comes out.

**The room.** The vault and the gallery together, 12 by 13 metres and 15 by 4. It's small for a duel, because he's slow and his hook is long. The floor is flagstones. The cover is three pillars, two metres square, which last for ever. In the gallery there's one buttress, and nothing else but the lids. He's the first boss here whose cover you don't hide behind so much as hook him onto.

**How he comes in.** You've heard him for an hour. If you attack him or he sees you, he gets up slowly, looks at the arch before he looks at you, and says: "Quietly. I'm listening."

**His figures.** 16 blows. He's level 24. There's no second stage, but at 10 blows left he backs into the gallery and fights there. If you won't follow for ten seconds, he opens the first lid and lets smoke into the vault, which takes 5 a second until you come or leave.

| Attack | What it looks like | What beats it | What doesn't | What in the room stops it | Blows you get in |
|---|---|---|---|---|---|
| **The haul,** 39, and you're dragged to his feet | He lets the pole run out through his hand until he's holding the very end | Roll in, towards him, or left or right late | Backing off. It reaches 4 metres. Blocking: it takes the shield and you with it | A pillar. The hook goes round it and sticks for 2 seconds | 3 if it sticks, 1 if you rolled |
| **The chop,** 65 | Both hands go to the top of the pole and he breathes in | Roll left or right. Walk to his burnt side | Rolling back, late. Blocking takes 40 | A pillar | 2 |
| **The butt,** 39, quick | He shortens his grip. It's only when you're close | Block, or roll back now | Rolling in | Nothing | 1 |
| **Ash,** no harm, and you can't see for 3 seconds | He scrapes the hook along the floor. In the gallery only | Turn away, or roll through him | Standing to see what it is | The buttress | 1 |
| **The lid,** 88, and you burn for 4 seconds | He puts the hook in a ring and looks at the lid, not at you. 1.2 seconds | Get to the hinge side, or past him. Roll left or right now | Going back. It reaches 5 metres and fills the gallery from wall to wall | The buttress, and the arch | 3. He's holding the lid and can't let go |
| **The stool,** 15 and a stumble | Once, at the start. He kicks it at you as he gets up | Step aside | | A pillar | 1 |

**How to use the room.** After a haul he has you in front of him, and after a chop he's two steps further forward. If that puts him in front of the first or second lid, hit its ring, or shoot it. It takes any weapon, spell or arrow. The lid flies open in his face: that's worth 4 blows, he drops the hook for 4 seconds, and you get 3 more. Each lid does it once. So at most half of him can be burnt, and it can be wasted. He knows where the lids are and never walks in front of one by himself.

**For each sort of player.** A warrior hooks him on a pillar and hits him. An archer stands in the vault and shoots along the gallery at the rings, until the smoke starts. A mage in robes is dead after two chops, and needs the pillars. The arch gives them about three seconds to cast each time he turns to a lid.

**There's nowhere to stand and shoot all night.** The pillars are inside his reach, and the smoke empties the vault.

**Won another way.** The prisoners take him (area 8). He sits down on the cell floor and says nothing for a while. Then, through the bars: "Did he answer?"

**The other way, which nothing points to.** While he's at the bars the first time, somebody quick can leave the key, run to the third lid, lift it under the noise, get in and pull it shut. They have the skeevers to themselves in the dark. Then he comes along the gallery and knocks three times, a hand's breadth away. If the player hits the lid three times from the inside, there's no sound for a long time. Then the hook falls on the stones. When they come out he's sitting with his back against the wall and his eyes shut. He won't get up again, or speak, or stop anybody. The key's on its nail.

**What he leaves.** The Lid-Hook, a steel polearm. Its heavy attack drags a light enemy two metres towards you.

## 10. Cover, over the whole dungeon

It starts good and gets less honest. The heap of reed and the corner of the keep are perfect. The roof has none, and doesn't need it, and doesn't say so. The loft's rows are as good as walls. In the crawl you *are* the wall. Round the flue, cover works only if you keep moving. At the ramp head the obvious cover is the one that kills you. In the hall there's nothing on your line, so you have to empty the room. In the vault the last hiding place is a square of light. In the hollow there's nothing at all, because nobody's looking.

Nearly everything stops a look and nothing else, because it's made of reed. Somebody who's learnt to feel safe behind it finds out about bolts at the ramp head.

## 11. Climbing, and the ways round

- **The outside.** The whole roof can be climbed, but it has only one opening besides the lantern in its point, and that has an iron grate over the flue. The hall's windows are arrow slits.
- **The wall inside the ramps** is straw behind a lattice of poles, and leans in. There's nothing to climb to.
- **The flue** has doors half a metre square, and it's full of smoke.
- **The hall's posts** can be climbed to the beams, six metres up. There's no way on from there, and the climb takes four seconds in plain view.
- **The gallery and vault** have ceilings of four metres. Climbing doesn't help.
- **By day** a visitor may be anywhere above the hall. They're walked out at dusk. Somebody who hides in the crawl until night has skipped areas 1 to 3, and that's a good idea and allowed. The kitchen is watched all day by the cooks, so nobody can hide there.
- **Invisibility** gets you past the ramp man, or over the hall, but not both on one spell. **A thrown voice** draws the bed-counter or the reed-cutter. The ramp man doesn't leave his post for a noise, only for smoke. **An arrow** into a jar puts out that light, and the nearest person comes to see to the bugs.
- **A torch or a fire spell** in the straw. Everybody in the game will try it once. The coats are packed too hard to burn quickly, so it smoulders and smokes, and the drill starts, at that spot, with everybody. Anything stronger than a flame held for five seconds takes hold, and the whole floor is on fire in ten more. Nobody gets out of that, and nobody has to: it's a load.

## 12. If you wear heavy armour

The program was run again with the guide's heavier distances. The wall, the crawl and the vault still work. The loft's gaps shrink to 8 seconds and the hall's crossing to under one. The ring round the flue and the smoke at the ramp head can't be done at all. Take it off, or fight.

## 13. What to build it from

- **Kits.** Woven reed for the coats, ramps, hammocks and racks. Imperial frontier for the keep, vault and wall. Both are on the place's record. New pieces: the brick flue with its iron doors, the lids, the crawl.
- **People.** Archein, all Argonian, in the fort's own steel. Fixed levels: soldiers 20, sergeant 22, Counts-the-Lids 24.
- **Creatures.** Six skeevers, as the record says.
- **Sounds.** Three knocks, carried by the flue to every floor. The flue's roar. Rustling. Hawk-bells.
- **Mechanics from the catalogue.** Air that is sent somewhere (34), noise that calls (31), props that fall, and the game's own bear trap, tripwire, flame jet and bone alarm.

**Not yet seen working in the game,** and each of these has to be tried first:

1. A guard sent to a set place by a flue door, by script, and back to his round. Everything rests on it.
2. How far off guards notice, and that they keep their timetable after a save.
3. People who hear nothing for 32 seconds and still see.
4. The straw that makes a noise. It copies the bone alarm.
5. A prisoner who reacts to where the player stands.
6. Three people pulling a fourth through a door. If it can't be done, the screen shows him go in after them and the door swing to.
7. A hook that drags the player. The Dragonborn tentacles do something like it, to be measured.
8. Birds that go up when you climb past them.

## 14. What the checks say

- **The plan checker** finds no fault. It plays two versions. For somebody who may kill, 14,190 states. For somebody who kills nobody, 3,046 states, in which none of these can be left out: the smoke upstairs, each of the three moves with the flue's doors, the lit square, the key, the lock and the third lid. In both, the end can be reached from every state.
- **It found two real faults on the way.** If the kitchen's door stayed open after the first alarm, somebody who had missed their moment could never make smoke upstairs again. So the soldiers shut it. And somebody who left doors open and went out for potions came back to the same dead end. So somebody shuts those too.
- **The timing program** finds a way through every crossing, and catches every wrong try named above.
- **The narrowest moments,** in order: 24 seconds at the wall, 13 in the loft, 11 in the crawl, 22 round the flue, 8 at the ramp head, 6.6 in the hall, and 9 for the key.

| Area | Seconds without a mistake, not counting waits |
|---|---|
| 1. Wall | 26 |
| 2. Thatch | 25 |
| 3. Loft | 39 |
| 4. Crawl | 53 |
| 5. Round the flue | 51 |
| 6. Ramp head, and the lower ramp | 95 |
| 7. Keep | 87 |
| 8. Vault | 80 |
| 9. Lids, hollow and out | 60 |
| **Sum** | **516, about eight and a half minutes, and ten to eleven with the waits** |

## If the guide got in the way

The worst first.

1. **A stealth puzzle can't obey "a puzzle has to be solved".** Section 1 says there's no way round a puzzle, except very rarely, hidden, and at least as hard. Section 2 and section 7 say somebody in heavy armour can walk in and kill everybody. Both can't be true. Every act that I'd want the plan checker to prove necessary can be left out by killing somebody. I ended up writing two plans, one for people who kill nobody. The guide should say that, and the checker should do it by itself. The worked example hides the problem: its list of needed acts is empty.
2. **It gives no figure for how much enemies can take.** There are careful tables of what hits the player, and nothing on what a player of each band does to an enemy, or how much health a soldier or a boss should have. So I couldn't design the length of a single fight. I counted in "good blows" and guessed. This is the biggest hole for all five kinds, since every kind has fights.
3. **The stealth distances leave out the cases that matter most.** There's nothing for somebody asleep, though a sleeper is in the list of parts. By the table's own figures he'd hear you creep at 11 metres, so no room with a sleeper could be crossed. There's nothing for outdoors, where the game multiplies distance by 2.1, though the research file has it. There's nothing for hanging, climbing, or people who are making a noise themselves. I had to invent four rules.
4. **The program it tells you to use doesn't exist.** Step 7 says to work out each crossing "with the program", and section 14 checks times. There's a plan checker, but nothing that walks guards. I wrote one, and so will the next agent. `walk.py` in this folder does it for any map, and should become a tool.
5. **The program that does exist can't see time.** A smoke door that empties a room for 28 seconds has to be told to the checker as "away". It proved that nobody is stuck, but it would have passed a design in which the room emptied for two seconds. Only the timing program can catch that. My first drafts of the ramp head, the hall and the vault could not be walked at all, and the checker has no way to say so.
6. **Windows of "3 to 6 seconds at the end" are measured the wrong way.** A window says when you may set off. It says nothing about how long you're exposed. My 22-second window round the flue is the most frightening crossing in the building, because it takes 51 seconds with nowhere to stop. The guide would call it too easy. It should ask for both.
7. **"Creep everywhere" is built in, and I nearly missed the best thing here.** Under a loud noise the right answer is to hurry. The guide mentions crossing "under a louder noise" once, in a table, for floors. The two best moments in this dungeon come from it.
8. **"A sentence for each area" pushed me towards ten small tricks in a row.** It's a good rule for clarity. But the example and the rule together make a corridor of one-room puzzles. The guide says that what you do in one wing should matter in another only for major dungeons. A stealth building needs one idea too. Mine got better when I threw out four areas' tricks and let the flue run through everything.
9. **It says nothing about a place that isn't hostile.** All the stealth advice assumes enemies. Of the four places I was offered, the best one is a lawful garrison where you may walk in by day, with quests that need its captain alive. Who may be killed, what the law does, and what a daytime visit gives away are all missing.
10. **Boss advice doesn't fit a stealth boss.** Section 9 wants five to seven attacks and a room built for the fight. In a stealth dungeon most people should never fight him, and the room is built for hiding first. I'd have liked one line: design how he's got past, then the fight, and make both use the same thing in the room. Its circle of 20 to 28 metres for a duel would have made the vault impossible to sneak across, and too big for the fort.
11. **"One list for the whole province" isn't there.** Section 13 sends you to a list of dungeons that nobody has made. I had five rows, being written at the same moment as mine. My first boss was a blind man who hunted by sound, until the Dark Souls design put one on the list first.
12. **Too much of it is for somebody else.** I read some 90 kilobytes to use perhaps a third: ore, communion powers, the hydra, the table of countries and creatures. A page for each kind, with the common rules in front, would have been quicker and I'd have kept more of it in mind.
13. **Climbing is dear to check and cheap to say.** "Write in as a way any wall that can be climbed" is right. But the figures for stamina per metre, speed, leaping and pulling yourself over aren't in the guide. I dug them out of a research file. They belong beside the table of heights: about 7 stamina a metre, 1.4 metres a second, 15 for a leap, 12 for an edge.
