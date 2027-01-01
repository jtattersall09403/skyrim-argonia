# Fort Blackdoor

**Kind.** Stealth. **Where.** `imperial-ruin-22-m105`, in the Althii Archipelago, 380 metres by marsh from the boat stop at Nundi. **Danger band.** Dangerous (D3), for somebody of about level 25. **Length.** About an hour to an hour and a half. Nobody has played it yet, so that's a guess.

**In a sentence.** You creep up through a burnt keep full of bandits, from the coal hatch to the top, and come out of the one door their leader has been trying to break down for eleven years, behind his chair.

**This is a proposal.** The place record isn't changed until the owner signs the design off. "What the record has to change" says what would change then.

The page ([pages/stealth.js](../../pages/stealth.js)) is what the owner reads, and its 29 places are the room script. This file holds what a builder needs besides. The numbers below are the page's numbers. The plan, the rounds and the boxes are in `geo.js`, and `node prove.js` plays every crossing against them. `rounds.md` is the history of older versions and describes things that are gone.

## The crossings

"Time to start" is how many seconds in one round you can set off in and not be noticed. The first figure is with every man exact. The second is with every man up to three seconds early or late at each stop.

| Places | What you work out | Time to start, exact / 3 s out | Where you can stop for ever | If you're seen |
|---|---|---|---|---|
| 1 The field | He drinks at regular times, and the leader at the window can see the field as well | 19 to 22 / the same, for a trunk | Outside the outer wall | A horn and arrows, and the man with the spear |
| 2, 3 The gap and the yard | There's nothing to hide behind but his back | 18 / 15 | Outside the gap | One spear |
| 5 The rice store | The dark hides you as long as you don't move | 15 to 31 / 15 to 29 | The wall stub, and the south end | One man |
| 6 The flooded cellar | The water hides somebody else as well | 18 / 18 | The far arch | A swimmer, or a young man who runs for help |
| 7 The drain | He's over your head, and his light comes down to you | 14 to 42 / 14 to 40. All three gratings at once 8 / 5 | Anywhere under solid stone | He runs round for you, and another man closes the other end |
| 9 The stair foot | A safe room is only safe until somebody wants it | Ten seconds of footsteps. Getting behind the barrels takes seven | Behind the barrels | Two of them |
| 11 The kitchen door | You need the cook alive and close | 5 to 13 / 5 to 10 | Behind the barrels | The cook and both men in the hall |
| 12 The front hall | A pillar hides you from only one of them | 5 to 17 / 4 to 17 to the pillar, 7 to 13 on to the cart | The benches, the cart | All three, one of them strong |
| 13 The stable | You'll be up there in a minute | 21 / 21, or more | The doorways | One man, then the one from the moss |
| 14 The guardroom | The bed has somebody in it, and the door hits back | Always, if you keep away from the heap | The west wall | One man, and whoever hears |
| 15 The beams | He's the same man, and it's all different from up here | 11 to 28 / the same to the chimney, then 7 to 10 / 5 to 7 | The landing | He shouts, and three get out of bed |
| 16 The bunkroom | One of them isn't asleep | Always, on the shelf | The shelf | Three at once |
| 17 The offices | The dark moves, because the light does | 5 to 17 / 5 to 12 into the second room, then 3 to 7 / 3 to 6 out by the third. Some rounds have 1 | The corridor by the first door | Two, then a third |
| 19 The wall walk, north | The two rounds drift, so you watch for the moment | 6 to 28 / 4 to 28 to the roll of lead, then 10 / 7 to 9 | The turret | Two bows |
| 19 The wall walk, west | The same man's back, for 35 seconds | 10 / 9 | The turret | Two bows |
| 20 The loot room | The room isn't empty | 5 to 7 / 5 to 7 | Behind the painted cart | He runs for the mess |
| 21 The mess | The moment the hammer starts is the moment to go | 4 / 3 to 4 | Behind the tipped table | One man |
| 22 The slop hole | Only the hammer moves him | 7 / 7 | The end of the passage is safe for most of a round | Him, and the thief |
| 26 Behind the chair | He has to be in the chair when you hit him, and the beer is coming | 8 / 8 | Behind the iron door | All four |

**Harder as you climb.** In the cellars you watch one man at a time, most crossings leave 15 seconds or more, and there are four places to stop for ever. On the ground floor three men share the hall. In the offices the light moves as well. On the second floor the starts are 10 seconds, then 5 to 7, then 4 or 7. The last trip has 8 seconds, four men in the room, and nowhere to stop for ever once you're through the door. Three rooms are meant as rests on the way: the stable, the bunkroom for somebody who listens, and the ledge.

**Two crossings never work, and that's meant.** You can't cross the bunkroom's loose boards, and you can't creep to the slop hole while the man stands beside it.

## The story, and how you find it out

- **The soldiers.** The An-Xileel burnt this post when they drove out the Empire, two hundred years ago. Its last soldiers locked themselves in the black tower and got away down the well. None of them is here, as a body or a ghost (the owner's ruling, 28 December 2026). The captain locked her armour behind the grille because she couldn't swim in it. Her black key opened the grille and the pay chest in the hall, and she dropped it as they ran in.
- **Deetum.** He has camped here for eleven years and is sure the tower is full of treasure. He found the black key in the ashes. It opens the pay chest, which he keeps his own gold in now, and he has tried it in every other lock he can find.
- **The young men.** Deetum swears that a young man has wronged him. Somebody who wants a worker pays Deetum for that debt, and the young man has to work it off. The debt is false. Nobody here is a slave, and nobody is bought or sold ([the Owing](../../../../../docs/design/the-owing.md)). A handful of their wristbands hang on nails in the second office as his trophies. Heedul's is one of them.
- **The way in that he has never found.** The slop hole opens into the tower's own well. The old rungs are over your head as you lean in, so nobody sees them without putting their head through and looking up. Heedul did. He has told nobody.

| You learn | From | If you miss that |
|---|---|---|
| Who the bandits are and what they do | Heedul (8) | Deetum says it himself before he fights (28) |
| That the black key opens more than one lock | Heedul (8) | The captain's letter (24) |
| That the tower is hollow and the slop hole leads into it | The sound inside the black wall of the passage (10), where everybody passes | Heedul (8), and the hammer booming out of the hole (22) |
| Who the soldiers were and how they left | The captain's letter (24) | Deetum's side of it (28) |

## How the bandits get about

- Heavy things, the painted cart among them, came up the outside on a hoist that stands on the wall walk.
- People cross the stable on a gangway of planks. They pull it in on the far side when nobody's using it.
- The beam behind the guardroom door swings at whoever stands in front of the door. They stand against the wall on the north side when they open it.
- Nobody uses the slop hole but the man who works there.

## The plan

Squares of one metre. North is up. `#` is wall, `!` somebody, `*` a light, `B` something that hides you, `+` a place to stop for ever, `x` a place that's good for a while, `>` a way up or down, `D` a door that matters, `^` a trap, `$` something worth having. The numbers are the page's.

<!-- maps:start -->

### Outside, on the ground (0)

```text
     0         1         2         3         4         5         6         7
     012345678901234567890123456789012345678901234567890123456789012345678901234
  0                           /////////////~~~~~~~~~~~~~~
  1   ......................../////////////~~~~~~~~>~~~~~.......................
  2   ...............wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww...
  3   ...............w......................................................w...
  4   ...............w.......########################################.......w...
  5   ...............w.......#                                      #.......w...
  6   ...............w.......#                                      #.......w...
  7   ...............w...!...#                                      #.......w...
  8   ...............w.......#                                      #.......w...
  9   ...............w.......#                                      #.......w...
 10   ...............w.......#                                      #.......w...
 11   ...............w....>..#                                      #.......w...
 12   ...............w.......#                                      #.......w...
 13   ...............w.......#                                      #.......w...
 14   ...............w.......#                                      #.......w...
 15   ...............w.......#                                      #.......w...
 16   ...............w...3...#                                      #.......w...
 17   ...............w.......#                                      #.......w...
 18   ...............w.......#                                      #.......w...
 19   ...............w.......#                                      #.......w...
 20   ...............2.......#                                      #.......w...
 21   ...............^.......#                                      #.......w...
 22   ...............w.......#                                      #.......w...
 23   ...............w.......#                                      #.......w...
 24   ...............w.......#                                      #.......w...
 25   ...............w.......#                                      #.......w...
 26   ...............w.......#                                      #.......w...
 27   .............+.w.......#                                      #.......w...
 28   ...............w.......#                                      #.......w...
 29   ...............w.......#                                      #.......w...
 30   .....O.........w.......#                                      #.......w...
 31   ...............w.......#                                      #.......w...
 32   ...............w.......#                                      #.......w...
 33   ...............w.......########################################.......w...
 34   ...............w....*.....................!...........................w...
 35   ...............w......................................................w...
 36   ...............w..........................*...........................w...
 37   ...............w...........................27.........................w...
 38   ...............wwwwwwwwwwwwwwwwwwwwwwwwww....wwwwwwwwwwwwwwwwwwwwwwwwww...
 39   ..........................................................................
 40   .......O..................................................................
 41   ..........................................................................
 42   ..........................................................................
 43   .....................O....................................................
 44   ..............xO......................PP..................................
 45   ...........................O..........P!..................................
 46   .......................................*..................................
 47   ..........................................................................
 48   ........O............................................O....................
 49   ....................O.....................................................
 50   ..........................................................................
 51   ..........................................................................
 52   ...............O..........O...............................................
 53   ..............1...........................................................
 54   .............................................O............................
 55   ..........................................................................
 56   ...........O..................O...........................................
 57   ..........................................................................
 58   ....................................O.....................................
 59   ..........................................................................
 60   ..........................................................................
```

### Under the cells (-6), with the passage over it

```text
     0         1         2         3
     0123456789012345678901234567890123456789
  0                                  ########
  1                                  #......#
  2                                  #......#
  3                                  #......#
  4                                  #......#
  5                                  #......#
  6                            #######......#
  7                            #.+......#####
  8                            #..#######
  9                            #%%#
 10                            #%%#
 11                            #..#
 12                            #.+#
 13                            #%%###
 14                            #%%.8#
 15                            #..###
 16                            #.7#
 17                            #.+#
 18                            #..#
 19                            #..#
 20                            #%%#
 21                            #%%#
 22                            #..#
 23                            #..#
 24                            #..###########
 25                            #............#
 26                           #####.........#
 27                           #.............#
 28                           ##............#
 29                            ##############
```

### The cellars (-6, and the cells at -3.6)

```text
     0         1         2         3
     0123456789012345678901234567890123456789
  0        #####          ####       ########
  1        #...#        ###>>#########..*.!.#
  2  #######...#        #~~~~~~#*...........#
  3  #//////...#        #~~~~~~#!.####......#
  4  #//4///...#        #~~~~~~#..#  #..9BBB#
  5  #######...#        #~~~~~~#..#  #.....+#
  6    #.......#        #~~~~~~#..#  #......#
  7  ###..#########     #~~~~~~#..#  ########
  8  #............#     #~~~~~~#..######
  9  #....+.......#     ########..#....#
 10  #######......#            #..#....#
 11  #............#            #.......#
 12  #............##############..######
 13  #.x.......!..#..*.........#..D....#
 14  #.....5......#............#.......#
 15  #............#~~~~~~~~~~..#..#....#
 16  #............#~~~~~~~~~~..#..######
 17  #............#~~~~~~~~~~..#.......#
 18  #............#~~~!##~~~~..#..#....#
 19  #............#~~~~##~~~~..#..#....#
 20  #x...........#~~~~6~~~~~..#..######
 21  #............#~~~~~~~~~~..#..#
 22  #............#~~~~~~~~~~.*#..#
 23  #............#~~~~##~~~~..#*.#
 24  #............#~~~x##~~~~..##.###########
 25  #............#~~~~~~~~~~!.#............#
 26  #...........+#~~~~~~~~~/..####.........#
 27  #...x........../~~~~~~~/...............#
 28  #............#~~~~~~~~~/..#......+.....#
 29  ########################################
```

### The ground floor (0)

```text
     0         1         2         3
     0123456789012345678901234567890123456789
  0  ##############                     #####
  1  #............#                   ###.>.#
  2  #............#             #######.....#
  3  #......!.....#             #....##.#####
  4  #........#####             #10#.##.#
  5  #............#             #.##.##.#
  6  #............#             #+##....#
  7  #............#            ##.###########
  8  #........#####            #............#
  9  #............#            #............#
 10  #......13....#            #............#
 11  #............#            #............#
 12  #........##################.B........!*#
 13  #..###.......#......*.....#............#
 14  #..#.........#*!..........#.x..tttttt..#
 15  #..#.........#......!.....#....tttttt..#
 16  #............#............#............#
 17  #......B.....#...##..##...#............#
 18  #......B.....#...##..##...#.....11.....#
 19  #......B.....#.B..........#.....B......#
 20  #.......x...+.+B..........#.....B......#
 21  #............#.B....12....#.....B......#
 22  ##.###########....x.......#.....B......#
 23  #............#...##..##...#..+..B......#
 24  #.......!_...#...##..##+..#.BBB.*......#
 25  #......14....#.........B..#............#
 26  #.....########............#............#
 27  #....^///////#............D............#
 28  #.....///////#............#............#
 29  ###################DD###################
```

### The first floor (+6)

```text
     0         1         2         3         4
     012345678901234567890123456789012345678901
  0  ##############            ##############-
  1  #::::::::::::#            #......#.....#$
  2  #::::::::::::#            #......#.....#-
  3  #::::::::::::#            #......#.....#-
  4  #::::::::::::#            #............#-
  5  #::::::::::::#            #....Bx#.....#-
  6  #::::::::::::#            #....B.#.....v-
  7  #::::::::::::#            #....B.#.....#-
  8  #::::::::::::#            #......#.....#-
  9  #::::::::::::#            ###.######.###-
 10  #::::::*:::::#            #............#-
 11  #::::::::::::#            #......17....#-
 12  #::::::::::::###          #....!.......v-
 13  #::###:::::::#.#          #...........*#-
 14  #::#x========..#          #...........!#-
 15  #::#15:::=:::#.#          #######.###.##-
 16  #:::=::::%:::#.##################.#....#-
 17  #:::=::::%:::#+#.ssssssssssssssss.#..!.#-
 18  #:::=::::%:::#.#.ssssssssssssssss+|....#18
 19  #:::=::::%:::#....................#....#-
 20  #:::=::::=:::#....................#....vT
 21  #:::=::::=:::###........16........#....#T
 22  #............# #..........!.......#....#T
 23  #............# #..................#..*.#T
 24  #.+..........# #..................#....#T
 25  #............# #.!.............!..#....#T
 26  #............# #......$...........#.>..#T
 27  #..........>.# #########################>
 28  #............#                         #
 29  ##############
```

### The second floor (+12)

```text
     0         1         2         3
     0123456789012345678901234567890123456789
  0                            ##############
  1                            #.......#....#
  2                         ####.......#....#
  3                         #~~#.......#....#
  4                         #~23.......#....#
  5                         ####.!.....#....#
  6                            #..22...#....#
  7                            #*......#....#
  8                            #.......#....#
  9                            #...BB.x#....#
 10                          ###.......#....#
 11                          #*........#....#
 12               ############.#####.###....#
 13               #.!..........#.......#....#
 14               #>...........#.......#....#
 15               #/..........##......+.....#
 16               #/..........##....B..#....#
 17               #/..........##...20..#....#
 18               #/..........##*!.....#....#
 19               #/.......BBB##.......#....#
 20               #/........+.##....BBB#..!.#
 21               #/.....21...##.......#B...#
 22               #/..........##......$#....#
 23               #########.############x..*#
 24  ######################.############....#
 25  #..................!................####
 26  #...............................19..####
 27  #...........................*.......#.+#
 28  #...................>.................>#
 29  ########################################
```

### The top (+18)

```text
     0         1         2         3
     01234567890123456789012345678901
  0                 #############
  1                 #...._._....#
  2                 #...........#
  3                 #.....24.~~.#
  4                 #........29.#
  5                 #...........#
  6                 ###.#########
  7                 #........#..#
  8                 #........#..#
  9                 #...25...#$.#
 10                 #........#..#
 11                 #...........#
 12               ######D############
 13               #.#...............#
 14               #.#...x.$.........#
 15               #.#...B.26........#
 16               #.#...!...........#
 17               #.#.oo*oo....#....#
 18               #.#.ooooo....#.!..#
 19               #.#.oo28o....#....#
 20               #.#..........#.*..#
 21               #>#.!........#.!..#
 22               #.................#
 23               #.................#
 24               #####vvv###########
 25                   #####
```

### The cut through the keep, from north to south, along x = 24

```text
  24          #########################
  23          #.....#####.#...........#
  22          #.....#####.#...........#
  21          #.....#####.#...........#
  20          #.....#####.#...........#
  19          #.....#####.#...........#
  18          #.....#####.#...........#
  17          ###HH####################
  16          ###HH########..........##
  15          ###HH########..........##
  14          ###HH########..........##
  13          ###HH########..........##    #
  12          ###::########..........##    #
  11          ###::#########################
  10          ###::############..........###
   9          ###::############..........###
   8          ###::############..........###
   7          ###::############..........###
   6          ###::############..........###
   5          ###::#########################
   4          ###::########................#
   3          ###::########................#
   2          ###::########................#
   1          ###::########................#
   0          ###::########................#
  -1  ###########::#################################
  -2  ##########.::....####................#########
  -3  ##########.::....####................#########
  -4  ##########.::....####................#########
  -5  ##########.::....####................#########
  -6  ##########.::....####................#########
  -7  ##########~~~~~~~#############################
  -8  ##########~~~~~~~#############################
  -9  ##########~~~~~~~#############################
 -10  ##########~~~~~~~#############################
```

<!-- maps:end -->

The plan checker has played it as a fighter ([plan.json](plan.json)) and as somebody who's never seen ([plan-sneak.json](plan-sneak.json)), with room numbers of its own. Neither can be stuck.

### Walls nobody climbs

| Where | What stops you |
|---|---|
| The outside of the keep | It leans out by a third of a right angle from 4 to 6 metres up, and again from 9 to 12, all the way round, but for where the fig tree grows |
| The well, from the water up to the slop hole | It widens downwards like a bell, so its walls hang over you |
| The stable, up to the landing and the corridor | Stone brackets stick out a metre and a half under both edges |
| The big window, from the wall walk | The sill is a stone hood that sticks out a metre |

The outer wall is 3 metres of plain stone, and anybody can climb it. That's meant. They come down in the same yard behind the same man.

### Falls and water

| From | How far | What it costs |
|---|---|---|
| A beam, or the ledge, or the big window | 6 metres | No health |
| The wall walk, on the outside | 12 metres | About 99 health |
| The slop hole or the well | 19 to 24 metres into 4 of water | No health. You swim out to the ditch |

The marsh, the ditch, the well and the flooded cellar all stand at 6 metres below the ground. The short drain between the ditch and the well is full of water, with a grating at the ditch end that has rusted through. Somebody who swims in from the ditch gets no further than the foot of the well. The ditch has steps.

## The last room

**What happens.** Deetum sits for 34 seconds, goes to the window, hammers on the iron door, and sits down again. When he leaves the window, one of the dice players goes down for beer. He gets back to the front of the chair about 29 seconds after Deetum sits down. The player has from the one to the other. Out, the blow, the key, the chest (five seconds for key and chest together) and back with the bar down takes 25 seconds.

**The blow.** It kills only him, only while he's sitting in that chair, and only from behind by somebody who hasn't been noticed. It's a large sneak attack bonus on his own record with those conditions. That's made of known parts, and it's to be tried. The plainer version is a box behind the chair that does it when he's hit from inside it.

**His body.** It stays in the chair, and the high back hides it from the door side and from the two at the dice. The guard at the stair looks the other way. The man with the beer finds it when he comes round to the front. He shouts, and the three of them search the hall for a while. They can't open the iron door. Nobody comes to the window again and the hammer never starts again. If the player isn't back yet, they're seen.

**Without killing him.** The key can be picked from his pocket, as from anybody's. The quest isn't done then. The page says so in one line and doesn't offer it as a choice.

**If you're seen,** all four fight.

### Deetum in a fight

870 health. Ordinary blows do 39 and heavy ones 65. If you come up the stair he speaks first, two or three lines, and attacks when he has finished. If you shoot first, he says nothing.

| | What it looks like | What to do | Your opening |
|---|---|---|---|
| Over the top | The hammer goes right back over his shoulder | Step aside, late. Don't block it | 2 seconds |
| Running at you | He leans, and comes from five metres off | Get out of the line, with the oil behind you | 3 seconds, and he's on the oil |
| Round | It's held out low on one side | Be more than three metres off, or close against him | 2 seconds |
| Quick swing | Short, with no warning, when you've stood close too long | Block it, or don't stand there | 1 second |
| The haft | He turns the hammer across his chest | Step back. It staggers you | 1 second |

- **The lamp** comes down once, if it's shot or its chain is let go at the east wall. It takes 220 from anybody under it. Then the oil burns for 30 seconds, five metres by three, at 20 a second.
- **At half his health** he shouts for the bowman, who shoots the lamp down. If it's already down or the bowman's dead, the man with the shield comes and walks in front of him. If both are dead, Deetum's openings get a second shorter.
- **Nobody comes up to help,** and these four don't go down.
- **The window** is the way to run. It puts you on the wall walk, and the sentries haven't heard anything over the wind.

## The front way

Place 27 on the page is the whole of it. The player meets at most three at once until the hall. What's different from the quiet way:

- **The front door** is barred. The porter opens it himself when it's used, and he's standing in it.
- **The door to the big stair** has a man sitting against it. The first push gets a line from him. The second makes him get up and open it, and he fights from the steps.
- **Getting out.** Jump from the big window to the wall walk, and the hoist right below it lets you down to the front door. It hangs at the top, so nobody can use it to come up.
- **The breastplate.** The iron door is barred from inside the tower, so a fighter goes in by the slop hole, with the key from Deetum's body, and leaves by the well.

## What you get

- **Captain Varro's breastplate.** An officer's steel, good for its level. It halves what fire does to you.
- **No Answer,** the signaller's bow, in the niche on the ledge. Its arrows burn.
- **About 640 gold** in the chest.
- **Heedul.** He waits until you've gone, leaves by the drain, and is at Sal-Axan afterwards.

## How far they notice

The page says "about", and uses a distance only where it changes what you do. The distances in the first column are the guide's (section 7), for guards with a Sneak of 30. `prove.js` uses the second column, which is a little stricter nearly everywhere, so what it passes also works with the guide's.

| Indoors | The guide | The proof |
|---|---|---|
| Creeping in the light, in front of him | 17 | 17 |
| Still, in the light | 14 | 16 |
| Creeping in the dark, in front of him | 11 | 12 |
| Still and crouched, in the dark | 4 | 6 |
| Creeping behind him | 4 to 5 | 5 |
| Through a wall | | 1.5 |

- **Everybody sees 190 degrees,** which is the game's own cone.
- **Outdoors** the proof uses 40 metres in view by day, 4.5 behind and 3 through a wall.
- **The old man in the stable** doesn't hear well, and has a low Sneak. So do the four outside.
- **The two in the flooded cellar** have a Sneak of 10, because nobody can creep while they swim.
- **While Deetum hammers,** nobody on the two top floors hears anything.
- **It holds for light clothes.** Somebody in a mailcoat can't follow the cook.

None of this has been measured in the game for this fort. It's the first thing to try.

## If you come at another time

- **Before the quest.** The whole fort is open, and Heedul explains it. If Deetum is already dead when The Shadowscales, quest 6, sends you, the quest counts it.
- **Halfway, and back a month later.** What was done stays done. The dead stay dead and the fort isn't filled again.
- **After it.** There's no hammer, and nobody comes to the window.

## Can we build it?

No new creatures, no new moving models, and nothing that needs our own plugin. The field, the yards, the ledge and the wall walk are out in the world. The rest is three interiors: the cellars, the ground and first floors together, and the second floor and the top with the tower and its well.

| What | How | How sure | The plainer version |
|---|---|---|---|
| Rounds, stops and the way each man faces | Patrol markers with a wait | Skyrim does it | None needed |
| A light somebody carries (5, 7, 17, 21) | A lantern, a torch and a candle in the left hand, with reaches of 4, 4 and 3 metres | To be tried | Fixed lamps at his stops |
| Standing still in the dark (5) | Few lamps, with their reach set by hand | Skyrim does it. To be tried first | None as good |
| A man overhead who looks through iron (7) | A stone floor with three gratings that can be seen through | To be tried | A box under each grating, watched while he stands on it |
| The leader at the window (1, 19) | A second man outside, switched on for 17 seconds and off for 65 | To be tried | A lamp, a voice and a box over the wall walk |
| The hammer hides noise, the man leaves the hole, and the beer (21, 22, 26) | One script that asks where the leader is and never counts seconds | Made of known parts | Each of them has a round of his own |
| The blow from behind (26) | A bonus on his own record, with conditions | To be tried | A box behind the chair |
| The iron door and its bar (25) | Skyrim's own barred door | Skyrim has it | None needed |
| A door only the cook opens quietly (11) | A box on the door that makes a noise when the player opens it, and shuts it after 15 seconds | Made of known parts | The door stands open |
| Somebody who comes while you rest (9), and the thief who gets up (20) | A box, a sound, and a man switched on or started | Skyrim does it | He's there from the start |
| The sleeper in the moss (14), the loose boards (16), the soot (15) | Boxes that make a noise | Made of known parts | Skyrim's bone alarms |
| The swinging beam (14) | Skyrim's ram, set off by the door, at 88 damage | Made of known parts | It hangs outside over the door |
| The lamp and the oil (28) | Skyrim's falling lamp and oil pool | Skyrim does it | None needed |
| Four who don't come down, and nobody who helps another floor | Each man helps only his own party | Skyrim does it. To be tried with two parties | The top floor is an interior of its own |
| Slops falling inside the wall (10) | A sound in the passage, every so often | Skyrim does it | None needed |
| In at the slop hole (22), the hoist (29) | Things you use that put you somewhere else | We've done it with a hatch | None needed |
| Climbing the well (23) | FreeClimb on rough stone | To be tried from the lip | A ladder |
| Deetum speaks before he fights (28) | Our block for somebody who speaks first and then turns on you | We have the block | He attacks at once |
| The porter at the front door (27) | He's put a metre inside before the hall comes into view | Made of known parts | He stands outside his own door |

**The largest single thing** is the outside of the keep, 40 by 30 metres and four storeys with a tower, out of the `imperial-frontier` kit, which is only partly built.

**To try first, in this order:** how far off men notice somebody who creeps and somebody who stands still, in light and dark. Two men on rounds, after ten minutes, after a load and after a fight. A light in a man's hand, all the way round. The blow from behind the chair, with three others in the room. The hammer script, with a save in the middle. If standing still in the dark fails, place 5 has to be thought about again.

## What the record has to change

None of this is made until the owner signs the design off.

| The record says | This proposes | Why |
|---|---|---|
| One windowless block is left, in low broken walls | Three floors of the keep still stand round it. The block is the black tower | There was nothing to climb |
| Six bandits | Twenty-six, never more than four or five in one fight | Five floors with a problem in each room need them |
| The hall and the iron door are at ground level | Both are on the top floor | So that the way there goes up |
| The drain runs from the flooded cellar to the strongroom | It runs from the ditch to the foot of the tower's well | It becomes the way out |
| He sells young men from Sal-Axan | He's paid for false debts that they have to work off | There's no slavery in 4E 201 |

**Its likeness to the Ninth Shaft stays.** Both have a well. There you climb up it, and here you leave down it.

## Review, 1 January 2027

Two readers went over it: one reviewed the design and one walked the page and the map. These are the faults, and what was done.

| The fault | What was changed |
|---|---|
| The last room asked for too much: a mug, a chest that locks itself, five seconds on your knees, and a choice at the end | One blow from behind his chair, the key from his body, the chest, and back. The rest is gone. The chest stands beside the chair |
| The black key opened the grille and nobody could know | Heedul and the captain's letter both tell about the key |
| The young men were sold, and the wristbands were counted | He's paid for a false debt. There's a handful of bands, and Heedul's is one of them |
| "Harder as you climb" wasn't true | The porter and the man at the coals wait longer, so the hall and the offices give fair starts. The page now says only what the proof shows: fewer places to hide, more men to a room, less time. The table above has the seconds |
| The bunkroom had no problem | It's called a rest for somebody who listens first |
| A fighter had no way out, no account of the front way, and missed the story | The hoist, place 27, and Deetum's own words |
| The slop hole had one clue, from one man | The sound in the black wall of the passage (10), and the hammer that booms out of the hole. The slop room says why you'd climb in |
| The way from the stairs to the kitchen wasn't said | Place 10 |
| The keep looked as if it could be climbed | The page says that its walls lean out |
| The loose rung, and the cousin who fell | Both are gone. It's a plain climb, and a fall puts you in the well |
| The mess asked the same as the rice store, and was called safe | You wait behind a tipped table and run when the hammer starts. The front way says that a man still comes down for beer |
| The near and far ends of the flooded cellar were the wrong way round | The page follows the plan |
| The stable and the guardroom had no west wall on the map | The page laid every floor a metre too far west. It's put right |
| A second door led from the wall walk into the slop room and skipped the loot room | It's gone |
| The cook had "gone back by now", and he hadn't | He's a third man to watch in the hall |
| Nobody said how the bandits pass the beam and the stable, or how the cart got up | The side of the door, the gangway, and the hoist |
| The gratings, the light through them, the cord, the ringed stone, the beam, the gangway, the fig, the lilies, the bands and the road weren't drawn | They are, and the jailer shows on the drain's map when he's overhead |
| The first mark was in the wrong place | It's where you start |
| Throwing things | Gone. Our game has no such action |
| The map's data still held a list, slates, an accounts keeper and sales, from an older game played in words | All of that game is cut. The data holds only what the map draws |
| This file counted and repeated too much | It's about a fifth of what it was |

**Left as it was, and why.** The rounds of the spear carrier, the jailer and the man with the buckets are still longer than a minute. Shorter ones were tried, and they made their crossings worse. All three are there to be watched from a place that's safe for ever. Some rounds in the offices give only one second to leave by the third room. The player waits for the next one.

**In doubt.** The blow from behind the chair, the light in a man's hand and standing still in the dark all rest on things nobody has tried in the game. The last trip has eight seconds to start in, and it's the tightest thing in the fort to get wrong.
