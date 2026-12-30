# Gandranen

*A major dungeon, on paper. Danger band: Deadly (D4), for a player of about level 35. Designed from [the guide](../../../../../docs/design/dungeon-design.md); nothing here changes the place's record.*

**In a sentence.** The library is a pair of scales. Forty tons of books fly to whichever reading stand was last read from, and wherever they settle, that side of the building sinks and the other side rises.

**The secret of it.** Everybody thinks the woman who built it loved books. She was holding a lid shut. Gandranen is a paperweight on a king's tomb, and to reach him you have to take the weight off.

![Plan](gandranen.svg)

## 1. The seven answers

1. **What will somebody tell a friend?** "You get the whole library to hang in the roof, forty tons of it, and then you go down through the floor and make a king angry enough to follow you back up and stand underneath."
2. **The best moment, and where.** In the dome (room 2), when you throw the ribbon and the books come down on the Fenlord. The next best is in the maker's cell (6), when you see why she did it.
3. **What it looks like from the door, and how it's lit.** Half a white dome, split from top to bottom, with a hillside of books pouring out of the split. Inside it's grey daylight and drifting pages. The one shape that's only here is a reading stand hung from the middle of the roof with nobody able to reach it. At the bottom the light turns to blue frost.
4. **What it sounds like, and where the sound stops.** Hammers, a long way down, two strokes and a rest, from the moment you stand in the split. When you call the books, every page in the building lifts at once, there's a second and a half of silence, and then a roar like a flock of starlings. The hammers stop once, at the very end, and it's the most frightening thing in the place.
5. **Who's in it, and what do they want?** Eight frightened people from Stormhold want to go home and will shoot anybody who goes near a reading stand. Their leader wants the last volume. Something of Hermaeus Mora's wants the shelves kept in order. Eight dead slaves want to be let go. A dead king wants to be let out.
6. **The prize, and would you walk back for it?** The ribbon, which throws a storm of pages out in the world as well. The king's glass sword. The last volume, which teaches any one skill you choose. Yes.
7. **What do you do here that you do nowhere else?** Make a room heavy.

**Kind:** major, leaning slightly to thinking. **Length:** about two and a half to three hours the first time. **Rooms:** 24, on five levels. **Deaths, very roughly:** twenty.

**What was here, and what's here now.** After 1E 198 the Barsaebic Ayleids cut a tomb for a Fenlord, a necromancer king who had put his rebel slaves to death and raised them to work for him. He didn't stay dead. A sorceress who served Hermaeus Mora shut him in with a bronze lid, and built a library over it, because she needed weight that would never stop growing. Then she died at her desk and the spell went on. This keeps to the record: she did die without ending the spell. What nobody knows is that she meant to.

## 2. How the building works

There are only four rules. The first room teaches the first two by nearly killing you.

1. **The books are in one place at a time.** They go to the last stand that was read from, or that the ribbon has touched. There are four stands: the **dome** stand on the floor of the dome, the **east** and **west** stands, one beside each pan, and the **roof** stand, which has no book on it.
2. **Where they settle is heavy.** On each side of the dome a stone floor 14 metres square hangs in a shaft on four chains. These are the pans. With the books in the east, the east pan sinks 8 metres and the west pan rises 8. With the books in the dome or in the roof, both hang level.
3. **Paper flies. Clay doesn't.** The clay tablets at the bottom of the building stay where they are. The ribbon can pull one, if it's aimed at it.
4. **The dead do what's written on the order stone in their hall.** One word, on one tablet, with a picture of a hand on it so that anybody can read it: CUT, KILL, LIFT, GUARD.

**What a call does, second by second.** You read a line aloud. Every page in the building lifts, and for a second and a half nothing makes a sound. They leave in a flock. At **4 seconds** they arrive. By 6 seconds they've settled and the pans have finished moving, however far they had to go. Anybody the flock hits, or lands on, dies. Anybody behind a stone reading screen, or in the niche behind a stand, lives. A heap is 6 metres deep on a pan and 8 metres deep in the dome. You can climb on it, and falling onto it doesn't hurt.

**What each place opens:**

| The books are | In the dome | East | West |
|---|---|---|---|
| **In the dome** (how you find it) | Full to the galleries. You can walk across the top. The floor and its doors are buried | Pan level, bare. You can cross from the porch to the counting room | Pan level, bare. You can cross from the porch to the hide store |
| **East** | Floor bare. The three galleries are cut off from each other | Pan down, buried. A slope of books leads from the porch to the low road | Pan up. You can cross from the upper ledge to the winch room. Under it, an open pit |
| **West** | The same | Pan up. You can cross from the upper ledge to the Cataloguer's room. Under it, an open pit | Pan down, buried. A slope of books leads to the low road |
| **In the roof** (only at the end) | Floor bare **and** both pans level. Only then does the lid open | Level, bare | Level, bare |

**The tooth** is a bronze bar that fits one notch in the great wheel (room 9). While it's in, the east pan stays down and the west pan stays up, wherever the books go.

**Who made it so, and why.** The pans are the lid's lock. When the books leave the dome for either side, the chain pulls two bars across the lid. So she could take the books off to work underneath, and it was never open. The one arrangement that opens it has both pans level and the dome empty, and she hoisted that stand out of reach and kept its book. The key to the tooth's room opens only while the lid is buried, because the tooth could spoil the balance.

**Why no climbing gets round it.** Each storey is 8 metres, which any player at this level can climb, so every gallery and ledge stands out 2 metres from its wall and the wall leans out below it. Nobody gets up to a gallery or an upper ledge except on books, on a pan, or by a stair. The pits can be climbed out of, up to the porches, and that's allowed. The program was also played with the dome's walls climbable and the gaps in the gallery jumpable. Nothing that matters can be left out even then. The two shafts are different: if the upper ledges could be climbed to from the porches, all three small keys could be skipped. So those overhangs are the ones that must be right. An 8-metre fall doesn't hurt: the game's own setting starts at 600 units, about 8.6 metres.

## 3. The plan

One letter or dot is one metre square. x is counted from the west and y from the north. The same maps with every height are in `map.json`. Out of doors, a wall mark is only the edge of what's drawn.

| Mark | What | Mark | What |
|---|---|---|---|
| `#` | wall | `S` | reading stand |
| `.` | floor | `c` | stone reading screen, 1.4 metres high |
| `s` | stair or slope | `o` | stone block, press, bier or desk |
| `:` | open drop, or a pan's shaft | `t` | table, or a rack |
| `+` | door | `e` `h` | enemy in the open, enemy hidden |
| `G` | gate | `^` | trap |
| `L` | the lid | `w` | wheel, winch, bar or order stone |
| `%` | stone the slaves cut through later | `k` `*` `b` `p` | key or found item, prize, bed, person |
| `x` | a way out that can't be climbed back | `=` | barred window |

<!-- maps:start -->

**Crown, 14 metres up** (top left square is x 29, y 42)

```text
################
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#::::::::::::::#
#######..#######
   ####..####
   #........#
   #........#
   #........#
   #........#
   #........#
   #........#
   #...pk...#
   #........#
   ##########
```

**Upper level, 8 metres up** (top left square is x 12, y 23)

```text
                     ################
                     #..............#
                     #............*.#
                     #..............#
                     #.........t....#
                     #.........t.e..#
         #############.........t....#
         #ssssssssssss^.e...........#                   ####
         #ssssssssssss..............#                   #ss#
         #############..............#                   #ss#
                     #..............#         ###########ss####
                     #........h.....#         #..ssssssssss#ss#
                     #..............#         #..ssssssssss#ss#
                     ############..##         #..###########ss#
                                #..#          #w.#         #ss#
                                #..#        ###++###       #ss#
                                #..#     ####......####    #ss#
                                #..#    ##::.......:::##   #ss#
                                #..#   ##:::.......*:::#####ss#               ####################
#################################..#  ##::::::::::::::::#sssss#################..................#
#................#::::::::::::::#..####::::::::::::::::..sssss##::::::::::::::#..................#
#................#::::::::::::::#..+...:::::::::::::::....######::::::::::::::#..................#
#................#::::::::::::::#..w.....::::::::::::::...#    #::::::::::::::#..................#
#....tttttttt....#::::::::::::::######...::::::::::::::...######::::::::::::::#.....o......o.....#
#................#::::::::::::::........::::::::::::::::...#....::::::::::::::#..................#
#................#::::::::::::::........::::::::::::::::...#....::::::::::::::#..................#
#.w..............+::::::::::::::........::::::::::::::::...+....::::::::::::::G..........ek......#
#........p.......+::::::::::::::........::::::::::::::::...+....::::::::::::::G..................#
#................#::::::::::::::........::::::::::::::::...#....::::::::::::::#..................#
#................#::::::::::::::..S.....::::::::::::::::...#....::::::::::::::#..................#
#....tttttttt....#::::::::::::::#...##...::::::::::::::...######::::::::::::::#.....o......o.....#
#................#::::::::::::::######...::::::::::::::...#    #::::::::::::::#..................#
#.*..............#::::::::::::::#    #....::::::::::::....#    #::::::::::::::#..................#
#................#::::::::::::::#    ##....::::::::::....##    #::::::::::::::=..s...............#
#################################     ##.....:::::::....##     ################..s...............#
                         ########      ##......::::::..##                     ####################
                         #......#      #......:::::::.##
                         #.b.p..########...##.:::::####
                         #......ssssssssssss########
                         #######ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ssssssssssss#
                               #ss*sssssssss#
                               #ssssssssssss#
                               ##############
```

**Main level, the dome's floor** (top left square is x 5, y 7)

```text
                                               #################
                                               #.k.............#
                                               #.............k.#
                                               #oooooooooooo...#
                                               #..^............#
                                               #...............#
                                               #oooooooooooo...#######
                                               #...............ssssss#
                                               #...............ssssss#
                                               #oooooooooooo...####ss#
                                               #...............sss#hs#
                                               #...............sss#ss#
                                               #...............#ss#ss#
                                               #...............#ss#ss#
                                               #######..########ss#ss#
                                                     #GG#      #ss#ss#
                                               #######..########ss#ss#
                                               #...............#ss#ss#
                                               #..oo.....ooo.*.#ss#ss#
                                               #...............#ss#ss#
                                               #^..............#ss#ss#
                                               #..oo.....ooo...#ss#ss#
              ####                             #...............#ss#s^#
              #ss#                             #..............^#ss#*s#
              #ss#                             #..oo.....ooo...####ss#
              #ss#                             #...............#  #ss#
              #ss#                             #^..............#  #ss#
              #ss#                             #...............#  ####
              #ss#                             #...............#
              #ss#                             #...............#
              #ss#                             #######++########
              #ss#                                 ###..###
####          #ss#                              ####......####
#ss#          #ss#                             ##............##
#ss#          #ss#                            ##..............##
#ss#   ########ss#######################     ##.....c....c.....##     ################
#ss#   #................#::::::::::::::#    ##..................##    #::::::::::::::################
#ss#   #................#::::::::::::::#    #....................#    #::::::::::::::#..............#
#ss#   #....t..t..t.....#::::::::::::::#    #...c............c...######::::::::::::::#..............#
#ss#   #....t..t..t.....#::::::::::::::######......LLLLLLLL......##...#::::::::::::::#..............#
####   #....th.t..t.....#::::::::::::::............LLLLLLLL.........S..::::::::::::::#.h............#
       #....t..t..t.....#::::::::::::::............LLLLLLLL............::::::::::::::#..............#
       #.............^..+::::::::::::::............LLLLLLLL............::::::::::::::+..e.........w.#
       #................+::::::::::::::............LLLLLLLL............::::::::::::::+..............#
       #....t..t..t.....#::::::::::::::............LLLLLLLL............::::::::::::::#..............#
       #....t..t..t.....#::::::::::::::............LLLLLLLL............::::::::::::::#..............#
       #....t..t..t.....#::::::::::::::######......LLLLLLLL......######::::::::::::::#..............#
       #.ke.t..t..t.....#::::::::::::::#    #...c............c...#    #::::::::::::::#..............#
       #................#::::::::::::::#    #..........S.........#    #::::::::::::::#..............#
       #................#::::::::::::::#    ##..................##    #::::::::::::::################
       #################################     ##................##     ################
                                              ##..............##
                                               ##............##
                                                ####......####
                                                   ###..###
                                                     #..#
                                                     #..#
                                                   ###..#############
                                                   #................#
                                                   #................#
                                                   #................#
                                                   #......h.........#
                                                   #................#
                                                   #............h...#
                                                   #................#
                                      ##############................#
                                      #ssssssssssss#...h............#
                                      #ssssssssssss#................#
                                      #sssss^ssssss#................#
                                      #ssssssssssss#..............*.#
                                      #ssssssssssss#................#
                                      #ssssssssssss##########xx######
                                      #ssssssssssss#        #xx#
                                      #ssssssssssss#        #xx#
                                      #ssssssssssss#        ####
                                      #ssssssssssss#
                                      #ssssssssssss#
                                      #ssssssssssss#
                                      ##############
```

**Low level, 8 metres down** (top left square is x 5, y 13)

```text
                                                          ######
                                                          #ssss#
                                                          #ssss#
                                                          #ss###
                                                          #ss#
                                                          #ss#
                                                          #ss#
                                                          #ss#
                                                          #ss#
                                                          #ss#
            ########                                #######ss######
            #......#                                #.............#
            #......##################################.............#
            #.....................e................##.............#
            #......................................##.............#
            #.*....########..#########..#########..##.............#
            #......#      #..#       #..#       #..##.............##############
            #......#      #..#       #..#       #..........^............^......#
            ########      #..#       #..#       #..............................#
                          #..#       #..#       #..##.............###########..#
                          #..#       #..#       #..##.............#         #..#
                          #..#       #..#       #..##.............#         #..#
                          #..#########..#########..##.............#         #..#
                          #..................e.....##.............#         #..#
                          #........................################         #..#
                          #####..###################                        #..#
                              #..#                                          #..#
                              #..#                                          #..#
                              #..#                                          #..#
                        #######..#######                              #######..#######
                        #..............#                              #..............#
                        #..............#                              #..............#
                        #..............#          ##########          #..............#
####                    #..............#          #ssssssss#          #..............#
#ss#                    #..............#          #ssssssss#          #..............#
#ss#                    #..............#          #ss::::ss#          #..............#
#ss#                    #..............#          #ss::::ss#          #..............#
#ss#                    #..............#          #ss::::ss#          #.......e......#
#ss#                    #..............#          #ss::::ss#          #..............#
#ss#                    #..............#          #ssssssss#          #..............#
#ss#                    #..............#          #ssssssss#          #..............#
#ss#                    #..............#          ##########          #...........k..#
#ss#                    #..............#                              #..............#
#ss#                    #..............#                              #..............#
#ss#                    ################                              #######++#######
#ss#                                                                        #ss#
####                                                                        #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            #ss#
                                                                            ####
```

**Tomb level, 16 metres down** (top left square is x 3, y 45)

```text
                                                    ##########
                                                    #ss:sssss#
                                                    #ss:sssss#
                                                    #ss....ss#
                                                    #ss....ss#
                                                    #ss....ss#
                                                    #ss....ss#
                                                    #ssssssss#
                                                    #ssssssss#
                                                    ####..####
                                                       #..#
                                                       #..#
                                                      ##..##
  ####                                                #....#
  #ss#    #############################################....######
  #ss#    #........................................##...........#
  #ss#    #........................................##...........#
  #ss#    #........................................##...........#
  #ss#    #........oo.....oo.....oo.....oo.........##...........#
  #ss#    #........oo.....oo.....oo.....oo.........##...........#
###ss######........................................##.e.........#
#........##........................................##...........#
#........##........................................##...........#
#........##........................................++...........#
#........##..e.....................................++...w.......#
#..*.....##........................................++...........#             ####
#........##........................................++...........#             #ss#
#........##........................................##...........#             #ss#
#........##........................................##...........#             #ss#
#........##........................................##.e.........#             #ss#
#........##........oo.....oo.....oo.....oo.........##############             #ss#
#####%%####........oo.....oo.....oo.....oo.........#                          #ss#
    #%%#  #........................................#                          #ss#
    #%%#  #........................................#                          #ss#
    #%%#  #........................................#                          #ss#
    #%%#  ##########################################                          #ss#
    #%%#    ################### ################# ################### #########ss#########
    #%%#    #.................# #...............# #.................# #..................#
    #%%#    #.................# #.............*.# #.................# #..................#
    #%%#    #.................# #...............# #.................# #..................#
    #%%#    #.................# #...............# #..........o......# #..................#
    #%%######.......e.........###...............# #......e..........# #..................#
    #%%%%%%%%..........................ttt......###.................###.....^............#
    #%%%%%%%%.........w.........................%%%....o.................................#
    #########.................###...............%%%....o.................................#
            #..........e......# #...............###.................###.^................#
            #.................# #...............# #......e..........# #.......w..........#
            #.................# #...............# #..........o......# #............^.....#
            #.................# #...............# #.w...............# #..................#
            #.................# ################# #.................# #....e....e........#
            #.................#                   #.................# #..................#
            ###################                   ################### ####################
```

<!-- maps:end -->

**Heights.** Crown +14. Galleries, ledges and rooms 5, 20 and 21: +8. The dome's floor, the porches and rooms 7 to 11: 0. The low road and the pits: −8. The tomb: −16. The roof stand hangs at +17, and at +10 once it's let down. The dome is 20 metres from floor to crown. The pans' shafts run from −8 to +20.

**Times,** worked out from the map at the game's speeds (`times.py`):

| Stretch | Metres | Run | Sprint | You have |
|---|---|---|---|---|
| West stand to its niche | 3 | 0.5 s | 0.4 s | 4 s |
| Dome stand to the niche in the east porch | 17 | 3.2 s | 2.4 s | 4 s |
| Dome stand to the west porch | 17 | 3.1 s | 2.3 s | 4 s |
| Dome stand to the far side of the north door | 21 | 4.0 s | 3.0 s | 4 s, so a run is just too slow |
| The tooth to the end of the aisle | 14 | 2.7 s | 2.0 s | 2.2 s |
| The LIFT stone to the door | 9 | 1.7 s | 1.3 s | 1 s, so nobody makes it |
| The maker's desk to the west ledge | 20 | 3.8 s | 2.8 s | 20 s, and nothing says so |
| West stand to the east ledge, by the low road | 93 | 18 s | 13 s | |
| East porch to the great wheel, over the heap | 30 | 5.7 s | 4.3 s | |
| The lid to the king's door | 56 | 11 s | 8 s | |
| Throne back up to the lid | 92 | 17 s | 13 s | |

## 4. Who is here

| Who | How many | Health | How they hit (after a stamina-first player's armour) | Where |
|---|---|---|---|---|
| **Naga skeletons,** the king's slaves, 2 metres tall, with mauls. Each has a small silver-and-clay sign set in the back of its skull | 8 | 420 | Overhead 118, sweep 59 | The tomb |
| **Giant centipedes** | 4: one in the book tunnel (5 m), two in the scroll tunnels (3 m), the brood-mother (6 m long, rears to 12) | 460, 300, 1,300 | Bite 59, spit 40 and it blinds for a second. The mother's drop 118 | The low road |
| **The party from Stormhold,** scholars and hired guards | 8 | 300 each. Ilvani 420 | Bolt 59, sword 59, shield shove 20 and it knocks you down | The west rooms, the counting room, the winch room |
| **The Cataloguer,** a seeker left by Hermaeus Mora | 1 | 1,300 | Below | Room 20 |
| **The Fenlord** | 1 | 1,000, then 1,200, then blows don't count, then 500 | Below | 23, then 2, then a pan |
| **Giant leeches** | 3 | 160 | Bite 40, and hold | Room 8 |

**The party.** They came four days ago to fetch the last volume for a buyer. Ilvani Serethi had the east stand read and crossed the raised west pan to the winch room. Somebody then read the dome stand to bring the pan back for her. Three of them were on the dome's floor. The pan came down and left her on the far side. The rest have sworn to shoot anyone who goes near a stand, you included. They aren't bandits, they're right to be afraid, and they attack on sight.

**How they fight, blow by blow.** The king and the Cataloguer have their own tables in section 9.

| Who and what | How it looks | What beats it | What doesn't | What in the room stops it | Then |
|---|---|---|---|---|---|
| **Slave, overhead** | The maul goes up over the skull and hangs there for a second | Sideways | Blocking. It goes through a shield | A bier or a block, once or twice | 2 s, two or three hits |
| **Slave, sweep** | The maul drags on the floor behind it, scraping | Inside its arms, or 3 m back | Sideways | A wall within 2 m of it | One hit |
| **Slave, second swing** | It doesn't put the maul down after the sweep | Wait for it | Going in after the first | | Two hits |
| **Centipede, bite** | The front third lifts and leans back | Sideways, or a block | Backing down a tunnel: it follows | A corner too tight to turn in | Two hits |
| **Centipede, spit** | The jaws open wide and it goes still | Anything between you | Standing off to drink | A pier, a pile | It has to come to you: one hit |
| **Centipede, out of the wall** | Nothing. Paper dust falls a moment before | Being past already | | | It hangs half out: three hits |
| **Brood-mother, the drop** | She rears to the height of the porch and blocks the light | Under her, to the tail. 118 | Back: she's longer than the pit | The drain. The pan | 3 s flat, five hits |
| **Brood-mother, the coil** | Her tail comes round behind you | Over it before it closes | Hitting the head | | Two hits |
| **Shield man, the shove** | He dips behind the rim | Step aside. A heavy blow breaks his guard | Blocking near the stair | The stair, if he's the one who's on it | Three hits |
| **Crossbow** | The click. Then a second | Move after the click | Moving before it | Anything solid. Not hides | 5 s to wind it: get to them |
| **Swordsman** | Two quick cuts and a long one | Block two, and hit him in the long one | Rolling from the first | A doorway | Two hits |
| **Ilvani, three bolts** | Three points of ice open round her hand | Sideways, or down behind a table | A ward from too far off drains you | The table | Two hits |
| **Ilvani, the cloak** | Her breath smokes. 15 a second within 3 m | Off for 6 s | Trading blows | Get a table between you | |
| **Leech** | The mattress lifts | Off the wet, onto stone. When held, hit the one that's holding | Running over the wet | The west wall | Two hits |

**When things die.** The puzzles need no creature alive. A slave that's cut down gets up again when a new order is laid on its stone, as long as the sign is still in its skull. If signs have been pulled, those slaves lie down for good and others walk in from the next hall when an order is laid, so there are always two to do the work.

## 5. The way it's played

Up to the ribbon the order is loose. There are three keys, three small doors and three positions of the scales, and no wrong order: the program has played all of them.

1. **In at the split.** The dome is full. You can walk over the books to three galleries. Straight on is the west ledge, and across the shaft a woman shouts at you not to read. *You find out what a stand does by reading it.*
2. **Two keys can be had in either order:** one from the hide store (10), one from the pit under the east pan. They fit the east ledge and the copying room.
3. **The east ledge** leads to the Cataloguer's room, but only while the east pan is up. The stand that raises it is on the far side of the building. When you've beaten the Cataloguer, the gate stays shut until you've used the ribbon.
4. **The copying room** (7) has a gate at its far end that opens only while the dome is full, and the dome's stand is on the floor you'd be burying. Behind it are the tooth and the third key.
5. **The tooth** holds the east pan down with no books on it, which clears the tomb door.
6. **In the tomb,** two orders have to be moved, and the third pulled out from a distance.
7. **Up again.** The west pan is up. Let the roof stand down in the winch room. Then put forty tons on the *high* pan, and climb to the maker's cell for the last volume.
8. **Hang the book, throw the ribbon,** and the library goes up into the roof. The lid lifts by itself. He's been pushing at it for four thousand years.
9. **The king,** in his hall, in the library and on the pan.

**What the ribbon does.** You walk past most of these before you have it: the roof stand (room 2), the tome in the soft wall (12), the caged shelf (8), the case of glass (21), and, if you've been down there, the LIFT stone (19).

| Use | How it grows |
|---|---|
| Call the books to a stand you can see, within 26 metres | Out of the Cataloguer's low window, under the pan, at a stand across the pit. Then from a gallery, so the dome fills without you in it. Then at a stand that nobody could ever read from. Then with a king chasing you |
| Pull one clay tablet out of its stone | From across a room full of mauls. Then from the only place that isn't under the roof. Then from the arms of a throne |
| Pull the sign out of a slave's skull | From behind, at up to 8 metres, once every 8 seconds. It lies down for good |
| Pull a book, scroll or tablet from where your hand shouldn't go | The tome, the cage, the case |
| A storm of loose pages, anywhere in the world | Everyone within 4 metres of where you aim staggers for 2 seconds and can't cast. Ready again in 8 seconds. It also brings any loose note, letter or map to your hand |

It's a silver bookmark as long as a sword belt. It's worn on the wrist and thrown with the shout button. It needs no skill and no magicka.

## 6. Cover, thought about for the whole dungeon

- **On the hill there's none,** and nothing shoots at you. It teaches you that the danger here is what you stand on.
- **In the dome** the cover is six stone reading screens, and what they're for is books. They also stop the crossbow in the counting room. You learn to trust them, and in the third stage of the king he breaks them one after another.
- **The party's rooms** have the cover people make in a hurry: tables, hides, a stair head. All of it can be broken or seen past.
- **The pans have nothing on them,** ever. Crossing one is always crossing open ground.
- **In the tunnels** there's no cover and no room to swing. The walls themselves are what something comes through.
- **In the tomb** the cover is stone that somebody else has a hammer for.

## 7. The rooms

Each room has the same items. **Dies** is how a first-time player could die there. **Knows** is what somebody who has been before does.

### 1. The hill of books. 12 by 24 metres, rising 8. Open sky, light rain

- **From the foot:** a slope of book covers under the broken dome, ferns on the lower half, one path trodden up it by scholars. Wet pages in the reeds. Two hammer strokes and a rest, from inside.
- **Here:** nobody. A satchel lies 3 metres left of the path, half under covers.
- **What happens:** two thirds of the way up the path crosses three smooth boards. Standing on them starts a slide. You go down with it for 3 seconds, and it buries you at the bottom.
- **To notice:** the path bends half a metre round the boards. These covers are shiny and lie face up, and the trodden ones are dull and lie spine up. No fern grows below them.
- **Cover:** none, on purpose.
- **Dies:** on the boards (142), or on the second go at the satchel, which lies on the edge of the same slide and starts it if you come from above.
- **Knows:** walks on the spines, and takes the satchel from below.
- **Finds:** the satchel, with two scrolls of ward and two of fire. **The bed:** at the split, don't go in. Go left round the *outside* of the dome along a shelf of old roof.  A bedroll, a covered fire and Tumma-Shah, the party's guide and cook. He says that a voice reading aloud made the noise, that Ilvani told them never to stand in front of a stand, and that nobody has come out for four days. He sells food and potions. He'll come no further. Nothing points to him but a smell of frying.

### 2. The dome. A circle 22 across, 20 high, with a broken gallery 8 metres up

- **From the split:** books to the level of your feet, wall to wall. Half a roof. In the middle of the half that still stands, a reading stand hangs on a chain 9 metres above you, upside of nothing, with no book on it. Three stretches of gallery with shelves still up. West, an open arch and a lit stand. North, a barred door. East, a small locked door and a round black hole in a wall of books.
- **When the books have gone:** the floor 8 metres down, a bronze disc 8 metres across in the middle of it, two bars across the disc, six stone screens, the dome stand, and arches on all four sides. The hammers are louder. If you stand on the disc, you feel them in your feet.
- **Here:** three dead from the party, flat, on the floor.
- **What happens:** the first time you cross the line between the east and west arches, a bolt comes from your east: the crossbow man in room 9, thirty metres off, through the arch and over the empty pit. He goes on shooting every 5 seconds while he can see you.
- **Traps:** none but the stand.
- **Cover:** the six screens, 1.4 metres high. They stop bolts, and the books if you kneel. The lid and the stand have none within 6 metres.
- **Dies:** reads the dome stand to see what it does, and is under it when it lands. Or is standing in the way when the books cross from one side to the other. Or the third bolt.
- **Knows:** before reading, decides which arch to be behind in 4 seconds, because that's the side they'll be cut off on.
- **Finds:** on the north gallery, three skill books (Alteration, Enchanting, Illusion) and the shelf of spell tomes.

### 3. The east pan. A shaft 14 by 14 and 28 high, with a porch 5 by 6 and an upper ledge over it

- **From the porch:** depends on the books. A bare stone floor on four chains as thick as your leg, hanging level. Or a pit with something pale turning over in it, and the pan far overhead. Or a slope of books going down.
- **Here:** **the brood-mother,** in the pit. She fills most of one side of it. She sleeps for 20 seconds and turns for 5. She has been eating the guard who fell in.
- **What happens:** if you call the books east, the pan comes down in 2 seconds and kills whatever is under it. That's the easy way to kill her, and it means that you have to raise the pan again before you can get at the key. If you fight her, she rears, spits, and drops the length of her body on you.
- **To notice:** the pan's underside has old stains, all the same shape as the pit's floor.
- **Cover:** a stone niche behind the stand, 3 metres wide. In the pit there's a drain in the south-east corner, a metre deep, too narrow for her.
- **Dies:** stands in the porch to watch the books arrive, and is swept off the edge and buried. Or drops into the pit without looking. Or is in the pit when they've left the mother alive and somebody (they themselves, by reading) brings the pan down.
- **Knows:** crushes her first.
- **Finds:** the **second small key,** on the dead guard in the drain, where the pan can't crush it. The door in the south wall of the pit is the tomb's. It has a small lock, and it's held by a stone tongue that only the pan's weight presses back. When the books are on the pan, they bury it.

### 4. The west pan. The same shaft, with an open upper ledge that has the stand on it

- **From the ledge:** across 14 metres of air, a door with a lamp in it, and a woman standing in the doorway. "Don't read it! For pity's sake, don't read it!" Then, when you go up to it: "If you must, not that one. The east one. Read the *east* one, and I can walk out of here."
- **What happens:** she's telling the truth. If you read this one, the flock comes over your head through the arch and down the shaft, the pan sinks in front of you, and a groan from the other side of the dome tells you something else has gone up. If you're standing at the front of the ledge, you go with it.
- **To notice:** the front metre of the ledge has been swept clean, and there's a shoe on it.
- **Cover:** the niche behind the stand.
- **Dies:** at the front of the ledge, admiring it.
- **Knows:** reads it, steps behind it, and jumps onto the heap afterwards.
- **Finds:** the way down. Far above on the south wall, at +14, a small door opens on nothing at all.

### 5. The bindery. 14 by 12, 4.5 high

- **From the stair:** a warm room, a brazier, presses and hanging spines. A table on its side near the far end. A man in the corner by the stair head, too late to see.
- **Here:** a guard with a tall shield, on your right as you come up. A crossbow woman behind the table. A boy of sixteen under the binding table with a pot of hot glue. They've been awake for four days.
- **What happens:** the shield man shoves you back down the stair. If you get past him, the woman shoots. When you go for her, the boy throws the pot behind you and kicks the brazier over: a strip of fire 2 metres wide across the room, for 20 seconds.
- **To notice (the glue on the stair head):** the top two steps shine, and the smell stops making sense in a room with no pot in sight.
- **Cover:** her table takes four bolts, then it breaks. The presses are hers and yours alike. The fire is a wall that nobody shoots through.
- **Dies:** goes down the stair with a shield in the face and a bolt after it. Or stands in the glue.
- **Knows:** stops 3 metres below the top and makes the shield man come down. Shoots the brazier over first, while all three are behind the glue.
- **Finds:** the strongbox. The bar on the gallery door, lifted from inside: from now on the west side is a loop. The boy gives up when the other two are dead, and he'll tell you where they lost the man with the other key.

### 6. The maker's cell. 8 by 8, 3.5 high, 14 metres up

- **From the door:** a white room, a desk, a window slit a hand wide with rain in it (Tumma-Shah's fire is straight below it), and a woman in a grey robe who has been dead for four thousand years, with a pen in her hand. On the wall, a drawing of the building as a pair of scales, with something small and crowned underneath the middle.
- **Here:** she is harmless. The last volume is open in front of her. It's a count of weights, one line a day, and the last line reads: "Enough for today. More tomorrow. It must never be less."
- **What happens:** when you lift the book, the tooth begins to slip under a load it was never made for. A groan, then a groan every 5 seconds, each louder. At **20 seconds** the tooth jumps out and the west pan falls 16 metres with the books on it.
- **To notice:** the first groan came when you climbed up.
- **Cover:** none, and no fight. This is a rest that turns into a run.
- **Dies:** reads the book there and then, and walks out onto the books as they go. Staying in the cell is safe. You jump down onto the heap afterwards, because a heap never hurts.
- **Knows:** takes it and goes, and reads it on the ledge.
- **Finds:** the **last volume,** which is the great key.

### 7. The copying room. 15 by 13, 5 high

- **From the door:** three rows of stone desks. A finger of blue light on each side. A gate at the far end, and through it, tall black presses.
- **Here:** nobody has been in for an age.
- **The trap:** three reading lights, blue crystals in the wall, each looking along one row at the height of your knee. Break the beam and the crystal sends a bolt of frost down it. The beams cross at 3, 6 and 9 metres from the door. The first looks from the west, the second from the east and the third from the west.
- **To notice:** the beam itself shows only where there's dust in the air. There's a ring of old frost on the wall opposite each crystal, and a copyist's stool lies in the second row with its legs sheared off at knee height.
- **Cover:** the desks stop a bolt, if you're on the right side of one. The beams come from alternate sides, so the side that saved you in one row kills you in the next.
- **Dies:** comes through the door at a sprint with the library behind them, and goes through the first beam before they can stop (142).
- **Knows:** pulls up inside 3 metres. Jumps each beam. Before calling the books, unlocks the door and leaves it open.
- **Finds:** the copyist's drawer, with inks worth money and a drawing of the maker's stand with its chain running to a winch.
- **The gate** has a chain that goes back through the wall to the dome's floor. It hangs slack when the dome is empty.

### 8. The damp stacks. 16 by 13, 4 high. Off the way, and easily missed

- **From the arch:** a low room open to the swamp at its far corner. Books rotted to a black mattress. Rain. A cage of iron bars against the south-east wall with a shelf in it.
- **Here:** three giant leeches under the wet books.
- **What happens:** they come up under you when you're past the middle.
- **To notice:** nothing. It's an ambush.
- **Cover:** shelving that comes apart when you touch it.
- **Dies:** held by two at once.
- **Knows:** keeps to the west wall, where the floor is stone.
- **Finds:** in the cage, out of arm's reach, forty different tellings of The Lusty Argonian Maid. The ribbon fetches them one after another, and behind the last is a flat case with a map to a landmark in the region. In the south wall is a hole onto a steep slip of books that puts you outside, at the foot of the hill. It can't be climbed back, so from the dome's floor you can always leave.

### 9. The counting room. 14 by 12, 5 high

- **From the pan:** a doorway with a man in it, kneeling behind a crossbow. Behind him a bronze wheel twice your height with a chain over it.
- **Here:** the crossbow man, and a swordsman against the wall on your left as you go in. They've had nothing to eat for three days.
- **What happens:** the crossbow has 14 metres of bare pan to shoot along. The swordsman lets you go one step past him.
- **Cover:** none on the pan when it's level. When the books are here, the crest of the heap hides you until the last 4 metres. So the way to come at them is with the scales down.
- **Dies:** crosses the bare pan. Or reaches the archer and is stabbed from behind.
- **Knows:** comes over the heap. Throws something through the door first.
- **Finds:** **the great wheel.** Round its rim is one square notch. It stands beside the axle housing only when the east pan is down, and there's a socket in the housing the length of a forearm.

### 10. The hide store. 16 by 14, 5 high

- **From the pan:** rows of racks with calfskins hung to dry, nearly to the floor. Between two rows, a pair of boots.
- **Here:** an archer among the hides. The quartermaster asleep in the far corner. The boots are empty.
- **What happens:** a thread across the way in rings a bell. The archer has moved by then. He shoots from behind the hide *next* to the boots, moves one rack, and shoots again. If the quartermaster wakes, he runs for the stair to warn the bindery, with the key.
- **To notice (the thread):** the end rack stands half a hand out of line, because the thread is pulling it.
- **Cover:** hides, which stop a look and nothing else. His too: an arrow through the leather finds him.
- **Dies:** shot from the wrong hide, twice.
- **Knows:** steps over the thread and creeps along the south wall to the sleeper.
- **Finds:** the **first small key.**

### 11. The locked stacks. 15 by 13, 6 high

- **From the gate:** three stone presses, 12 metres long and 3.5 high, across the room. One narrow way up the east side.
- **Here:** nobody.
- **The trap:** the tooth stands on a bronze plate at the closed end of the furthest aisle. When it leaves the plate, the nearest press falls north against the second, the second against the third, and the third across the aisle you're standing in. You have 2.2 seconds. The way out of the aisle is 14 metres.
- **To notice:** the plate stands a finger's width above its rim. There are two curved scrapes in the floor at the foot of each press. The third key hangs at the *open* end of the same aisle, so most people take it first and are relaxed.
- **Cover:** the last press comes to rest against the north wall. There's a gap under it at the very east end, one metre wide, and that's where to be if you haven't cleared it.
- **Dies:** picks up the tooth and stops to read what it is.
- **Knows:** sprints as they lift it.
- **Finds:** the **tooth** and the **third small key.** After the fall, the backs of the presses make a ramp to the stair door. The stair goes up to the north gallery, and the bar is on this side.

### 12. The book tunnel. 2 wide, 2.2 high, 47 metres long, going down 16

- **From the hole:** covers, spines and page edges, pressed as hard as wood. It bends out of sight. You can touch both walls.
- **Here:** a centipede five metres long in a side hole, two thirds of the way down, at the height of your chest.
- **What happens:** it lets you go by, and comes out behind you. The only way is down, and it's faster than your walk and slower than your run.
- **The trap:** at 15 metres a tome of Alteration sticks half out of the wall, clean and dry. The wall behind it is soft. If you pull it by hand, four metres of tunnel come in (142). The next time you pass, it's the same: another book has slid into the place.
- **To notice:** the wall bulges by a hand's width, and paper dust lies along the foot of it and nowhere else.
- **Cover:** none. You can't swing a long weapon.
- **Dies:** the tome. Or turning to fight in the tunnel with a two-handed sword.
- **Knows:** leaves the tome until they have the ribbon and 6 metres to stand off. Runs to the sorting hall, where there's room.
- **Finds:** later, the tome.

### 13. The sorting hall. 13 by 13, 6 high

- **From the tunnel:** walls of pigeonholes with a clay tablet in each. A floor of broken clay. Three ways on.
- **Here:** nobody.
- **The first trap:** a square of floor in the exact middle, 2 metres wide. A thin plate under it opens a chute in the ceiling, and a hundredweight of tablets comes down (142).
- **To notice:** the sherds on that square are all smaller than your thumbnail, and the ceiling over it is darker than the rest.
- **The second trap,** in the passage to the east pit: a plate from wall to wall. A bronze-headed ram swings down the passage from in front of you a second later, and throws you back into the hall.
- **To notice:** a straight line in the dust across the whole passage. The far end of the passage is a shade too dark, and it's the ram's head.
- **Cover:** the piers between the pigeonholes stop the centipede's spit.
- **Dies:** runs in from the tunnel with something behind them, and crosses the middle. It works on the centipede too.
- **Knows:** goes round the edge with the centipede following, and through the middle last. Jumps the line.
- **Finds:** tablets with pictures of hands on them. This is where the orders were sorted, and it's the first time you see CUT, LIFT, GUARD and KILL.

### 14. The scroll tunnels. A ring 24 by 12 of passages 2 wide and 2.5 high, with a way across the middle

- **From any of the ways in:** rolled scrolls stacked to the roof on both sides, like the ends of a woodpile. They rustle.
- **Here:** two centipedes, three metres long, going round the ring the same way. One round takes them 40 seconds, and they're always half a ring apart.
- **What happens:** if one hears you, it comes round. The other comes *through*, out of the scrolls beside you.
- **To notice:** nothing for the ambush.
- **Cover:** the way across the middle. They don't use it until they've noticed you.
- **Dies:** fights one with their back to the scrolls.
- **Knows:** steps into the crossing as one goes by, and follows it round.
- **Finds:** ways to the west pit, the sorting hall and the brothers.

### 15. The brothers' tunnel. A passage and a room 6 by 7, 2.2 high

- **From the passage:** a lamp, out. Three men sitting in a row against the end wall, each with a hand on the next one's sleeve. Three packs in front of them, tidy.
- **Here:** the dead. Behind you, on the floor, scratches going *towards* the way out, under a drift of scrolls.
- **What happened:** somebody read a stand while they were in here, and the scrolls slid. By the time they'd shifted enough to breathe, there was one lamp of oil left. The eldest wrote what day it was until he couldn't.
- **What happens now:** nothing. This is a rest. It's also the first place that says how long this has been going on.
- **Cover:** not needed. The centipedes can't turn in the last bend.
- **Finds:** scrolls, soul gems, gold, and an unburnt map of the dome with four stands marked on it. One is in the wrong place, in the middle of the roof, with a question mark.

### 16. The cutting face. 18 by 14, 7 high

- **From the stair:** cold blue light, stone dust, and two huge skeletons with their backs to you, swinging mauls at the south wall. Two strokes and a rest. They don't turn round. In the middle of the floor is a low stone with a clay tablet standing in it: a hand and a chisel.
- **What happens:** they ignore you, whatever you do short of hitting them. On every sixth stroke a stone falls from the roof at one of three places, in turn. If you pull the tablet out, they stop. They turn round, both together, and look at you. They go on looking at you for as long as you're there, and they don't do anything else.
- **To notice (the falling stones):** three white bruises on the floor, and a trickle of dust one stroke early.
- **Cover:** none. A maul on the backswing reaches 2 metres behind them.
- **Dies:** attacks them, and has two mauls and a rockfall to deal with in the same room (118 and 142). Or walks behind the left one on the wrong stroke.
- **Knows:** counts strokes. Takes the word and leaves them.
- **Finds:** **CUT.** When they stop, you can still hear hammers, further off, to the west. There are eight of them, and these are two.

### 17. The guarded hall. 17 by 14, 7 high

- **From the door:** four stone biers, two skeletons facing you, and in the furthest corner an order stone with a hand and a knife on it. The west wall has a doorway drawn on it in chalk, and no door.
- **What happens:** they come for you at once, one from each side of the biers, and there's no end to it. While KILL is on the stone, one that's cut down gets up when the other strikes the floor, unless you've had its sign.
- **To notice:** the wall sounds hollow when a maul hits it, and it's the only wall with no frost on it.
- **Cover:** the biers, waist high. Each takes two blows and is rubble. They stop a sweep. An overhead blow comes over.
- **Dies:** fights them both in the open (two overheads kill).
- **Knows:** throws the ribbon at the stone from the doorway, and they stop where they are. Then lays CUT in its place, and stands back. They walk past you to the chalk line and cut the door in 20 seconds.
- **Without the ribbon:** possible and very hard. Lead them to the east end, sprint 14 metres to the stone and pull KILL out by hand.
- **Finds:** the way on. If both signs have been pulled, two others come from the cutting face.

### 18. The room of signs. 15 by 12, 5 high

- **From the breach:** three stone tables with clamps at the head end. Jars of small silver plates. On the middle table is half a skull, sawn through from front to back, with the sign still in it: a piece of clay the size of a coin, set in the *back* of the head, with one word on it.
- **Here:** nobody. No trap. A rest, and the worst room in the building.
- **What it tells you:** what holds them, and that it's writing, and where it is.
- **Cover:** none needed.
- **Dies:** nobody does, unless the two from the last hall have been hit while they were cutting and follow you in.
- **Finds:** the box of signs. The maker of the signs kept a list of names, crossed out one at a time. There are eight on the last page.

### 19. The roof hall. 17 by 14, 4 high

- **From the door:** two skeletons in the middle of the room with the ceiling on their shoulders. Their knees shake. Between them, an order stone: two hands under a line.
- **What happens:** if LIFT comes out, they let go. The roof is down in one second, wall to wall.
- **To notice:** one crack runs all the way round the ceiling, a hand in from the walls. The dust on the floor ends in a straight line at the door.
- **Cover:** the doorway is the only place that isn't under it.
- **Dies:** walks up and takes it. Everybody does once. The stone is 9 metres from the door.
- **Knows:** throws the ribbon from the doorway. The tablet comes to your hand and the room is gone.
- **Finds:** **LIFT.** When the dust has settled, the west wall is cracked from top to bottom. Air comes out of the crack. It smells of reeds, and there are old chisel marks *inside* it.

### 20. The Cataloguer's room. 18 by 16, 7 high. The miniboss

- **From the raised pan:** perfect order. Four cases three metres high, every spine in line. In the middle something tall in rags with its back to you, putting a book back.
- **Here:** below, in section 9.
- **What happens:** the gate drops behind you. It hangs from the pan's chain, and lifts only when the pan goes down.
- **To notice:** the raised pan hides everything below it. But in the corner by the gate, three steps go down to a sunken seat with a barred window, and that looks *under* the pan, across the pit to the porch. The east stand is in it, 20 metres off.
- **Cover:** the four cases. Books fly out of them, and they stay standing with empty shelves that you can see and be hit through.
- **Dies:** below.
- **Knows:** below. Afterwards, goes down to the window, throws the ribbon through the bars at the east stand, waits 6 seconds, and jumps from the gate onto the heap.
- **Finds:** **the ribbon.**

### 21. The winch room. 16 by 14, 5 high

- **From the raised pan:** two long stone tables, a lamp, a bed made of coats, and Ilvani Serethi, a thin Dunmer woman with ink on her hands. She laughs when she sees you.
- **What happens:** the pan has been up since you read the east stand, and she could have walked out. She waited to see what you'd bring. She thanks you. She tells you what the winch does, and that the last volume is in the little room above the shaft, and that she's worked out everything except how to get up there. She asks to see what's on your wrist. If you show her, or if you walk past her to the winch, she puts a wall of frost across the door and tries to kill you. You can also let her cross and go home. Then you'll meet her again on the hill afterwards, asking what you'll take for the book.
- **To notice (she's an ambush, so she owes you nothing):** she has moved the lamp, so that whoever stands at the winch has their back to her.
- **Cover:** the tables. You can slide over them or crawl under. Her bolts come along the top, and her frost creeps along the floor, so you want to be on one for the second and under it for the first.
- **Her fight:** ice bolts in threes, 40 each. A cloak of frost if you come within 3 metres. At half health she turns a table over with a word and stands behind it. The ribbon stops her mouth for 2 seconds.
- **Dies:** at the winch, from behind.
- **Knows:** talks to her with the table in between, and doesn't show her the ribbon.
- **Finds:** **the winch.** Turn it and, across the building, the roof stand comes down 7 metres on its chain. You hear it, and see it through the far arch. A case with a glass front that has no lid or lock: a scroll of Mass Paralysis, and the ribbon will have it out through the gap.

### 22. The tablet stair and the king's door. A well 8 by 8, 16 deep, and a landing 11 by 15

- **From the lid:** steps made of clay tablets, two metres wide, twice round a square well. No rail. Every wall is tablets. From below, a cold breath, and then nothing for nine seconds, and then another.
- **The danger on the stair:** he's breathing. Every 9 seconds a gust comes up the middle of the well and pushes anything on the inner half of the stair. It takes 40, and it takes you off your feet if you're within half a metre of the edge. The fall takes the rest.
- **To notice:** the inner edge of the tread is furred with ice, and the outer isn't.
- **Cover:** a shallow niche at each of the eight corners.
- **The landing:** a bronze door 4 metres wide. On either side a skeleton holds a chain that goes up over a beam to the top of the door. An order stone stands in front of it, with an open hand on it: GUARD.
- **What happens:** they let go of the chains and come for you at 6 metres, both together. If the ribbon has GUARD out first, they never move. With LIFT on the stone, they take up the chains and haul, and stand holding the door up over your head as you go under. They look at you.
- **Cover on the landing:** the foot of the stair, where only one can come at you.
- **Dies:** runs down the inside of the stair. Or fights two at the door with the king's breath on their back.
- **Knows:** walks on the outside. Throws from the last step, 11 metres off.

### 23. The king's hall. 40 by 20, 12 high. The boss, stages one and two

- **From under the door:** a hall that's still being cut. Eight square blocks in two rows, taller than you, rough on one side and finished on the other. At the far end four white steps, a white throne, blue fire in two bowls, and somebody sitting in it.
- **Cover:** the eight blocks, each 2 metres square and 2.4 high, in two rows with 6 metres between. What they're for changes with each stage.
- The fight, and how you die in it, is in section 9. The hall has no other way out. The door stays up as long as LIFT is on its stone.

### 24. Behind the throne, and the way out. 8 by 10 and 4 high, and a tunnel 24 metres long going up 16

- **From the breach:** the king's stone chest. Beyond it, a tunnel just wide enough for one of *them,* going up, and at the end of it, daylight.
- **What it tells you:** for four thousand years they were told to cut halls. On the quiet, they've been cutting this. They were two metres short.
- **Cover:** none, because there's nobody left. Nobody dies here. It's a rest.
- **Finds:** the chest, with glass arms and gold.

## 8. The puzzles, and their answers

**A. What the stands do (4).** Read the west stand from behind it. *Wrong:* reading it and staying at the front (dead). Going round every door first; they're all shut, or lead down to centipedes.

**B. The key under the pan (3).** 1. Get the books to the east, by hand, from the porch. The pan crushes the brood-mother. 2. Send them anywhere else, to lift it. 3. Go in by the low road, or by the porch if the pan's all the way up, and take the key from the drain. *Wrong:* looking for the key with the pan still down; you can see one corner of the drain and can't get in. Going in under a *level* pan while she's alive.

**C. The gate that wants a full dome (7).** 1. See that the gate's chain runs to the dome's floor. 2. Have the books east or west. 3. Unlock the copying room and leave it open. 4. Read the dome stand and run **north**. 5. Stop within 3 metres. *Wrong:* filling the dome from anywhere else and finding the door buried. Running to the nearer arch: you live, and you're on the wrong side. It asks you to bury the only way back, and trust that there's another.

**D. Across the raised pan (20).** The Cataloguer's room needs the books in the *west,* and you in the *east,* upstairs, when the galleries are cut off from each other. 1. Read the west stand. 2. Jump onto the heap and take the low road under the dome, through the scroll tunnels and the sorting hall. 3. Go up the book tunnel to the east gallery. 4. Cross. It's 93 metres. *Wrong:* unlocking the ledge first and finding the pan 8 metres down. Reading the west stand and dropping to the dome's floor, from which there's no way up on the east.

**E. Out of the Cataloguer's room (20).** Find the low window, and throw the ribbon through it at the stand in the porch. The gate opens because the pan falls. *Wrong:* throwing it at the gate, or at the pan. Looking for a lever.

**F. The tomb door (3).** The tongue wants the pan down. The books that hold it down bury the door. 1. Call the books east. 2. Go over the heap to the wheel and put the tooth in. 3. Go back over the heap to the porch, and send the books to the dome, with the ribbon from the porch. 4. Drop 8 metres to the bare pan and unlock the door. Without the ribbon, read the dome stand by hand and run east. *Wrong:* trying the tooth with the pans level; the notch isn't at the housing. Digging.

**G. The two words (16, 17).** 1. Take CUT. 2. Get KILL off its stone from a distance. 3. Lay CUT. *Wrong:* bringing nothing, and killing them again and again. Laying CUT at the face it came from, to see whether they'll cut faster.

**H. The roof (19).** From the doorway, with the ribbon. *Wrong:* by hand (dead). By hand and faster (dead).

**I. The maker's cell (6). The hardest.** Its door is 6 metres above the *raised* pan, under an overhang. A heap is 6 metres deep. But a pan with books on it always sinks. 1. The books go east and the tooth goes in, so that the west pan is locked at the top. 2. Get round to the west side: across the dome's floor, down the west pit, up to the hide store, up the stair, through the bindery. 3. Read the west stand. This time the books come *up,* and the heap covers the ledge, so read it and step back into the gallery, or throw the ribbon from the east gallery. 4. Climb it. *Wrong:* reading the west stand with the tooth in your pocket, and watching the pan leave. Climbing from the winch room with a potion; the wall leans out. Nothing in the building says that the tooth can be used for a second thing.

**J. The lid (2).** It needs the dome empty and both pans level. The dome is empty only when the books are on a pan, and the pans are level only when they aren't. 1. Let the roof stand down. 2. Fill the dome, and walk out over the books to the stand. 3. Hang the last volume on it. 4. Go back to a gallery and throw the ribbon. *Wrong:* looking for a way to lift the lid. Leaving the tooth in: the books go up, the pans stay crooked, and the bars stay shut across the lid. It's put right by calling the books east, going back over the heap and pulling the tooth out.

**K. The king's door (22).** GUARD out, LIFT in. *Wrong:* fighting the doorkeepers and trying to raise the door by its chains. Laying CUT: they turn to the door with their mauls, and it's bronze.

**What can't go wrong.** The program has played 64,986 states of this dungeon, and the end can be reached from every one. None of the 21 steps can be left out. The shortest way through is 85 moves, 30 of them something done and the rest walking. A player who has reached the tomb without the ribbon can always walk out and go and get it. The tooth can't be lost: when it's thrown out of the wheel, it comes back to the player's hand.

## 9. The miniboss and the boss

### The Cataloguer (room 20)

**Who.** A seeker, one of Hermaeus Mora's, two and a half metres of rag and arms. He has been putting back whatever anybody moves. **What you have to work out:** his books go to where the ribbon lands, and he doesn't care who's in between, himself included. **How he comes in:** he goes on shelving until you touch a book or come within 4 metres, and then he says, quite politely, "That isn't yours." 1,300 health.

| What he does | How it looks | What beats it | What doesn't | What in the room helps | Then |
|---|---|---|---|---|---|
| **The call** | He throws the ribbon. It sticks in the floor where you're standing. The cases rattle | Leave that spot by 3 metres within 1.2 s. The books from the two cases *furthest* from you hit it | Rolling back towards a case. Blocking | An empty case has nothing left to throw. Each has three calls in it | He walks to fetch the ribbon: 2 s of his back, two hits |
| **The call, with him in the way** | The same, when he's between you and a full case | Stand still until it's thrown, then step aside | | You choose the case by where you stand | His own books knock him flat. 4 s, five hits. **This is the fight** |
| **Two of him** | He folds and there are two | Only the real one makes the cases rattle | Hitting the nearer one. It bursts, 40 | Look at the shelves and not at him | |
| **The long arms** | Both arms drawn up into the rags | Roll in, under them | Rolling back: 3.5 m of reach | A case stops them | One hit |
| **"Quiet, please"** | A finger to where a mouth would be | Get a case between you | Casting. For 6 s nobody can, and nobody's potion works | | He's slow while he does it: two hits |

Damage: the call 142, the arms 118. A mage dies to either, so a mage stays the width of the room away and lets him knock himself down. **What he leaves:** the ribbon, and a room where nothing will ever be put back again.

### The Fenlord

**Who.** A king who killed his slaves for rebelling and then couldn't do without them. 2.6 metres tall, dried black, white gold on his head. He has been pushing at a lid. **What you have to work out:** he has never done anything himself. Take away the hands that do it for him, one stage at a time. **How he comes in:** you've heard him breathe the whole way down. He doesn't get up.

**The four stages.** Nobody tells the player how many there are. Each is its own fight with its own health.

| Stage | Where | What you're doing |
|---|---|---|
| **1. The throne** | The hall, 40 by 20 | Getting to a man who doesn't move, while the room obeys him |
| **2. On his feet** | The same hall, what's left of it | A duel with somebody who can step out of the stone you're hiding behind |
| **3. Under the library** | The dome, 22 across | You can't hurt him. Get him to the middle, and be somewhere else |
| **4. The pan** | A stone floor on four chains, 14 by 14 | Staying alive while somebody finishes it for you |

#### Stage one. The throne. 1,000 health

Three tablets stand in the arms of the throne: LIFT, CUT and KILL. When he says one, it rises out of its slot and glows for 3 seconds, and the ribbon can have it, from anywhere in sight within 26 metres. Each one lost costs him 300 health and that attack for good. He can also simply be hit, by anybody who gets up the steps.

| What he does | How it looks | What beats it | What doesn't | What in the room answers it | Then |
|---|---|---|---|---|---|
| **The long cold** | He lays his right hand flat on the arm. A white line 3 m wide runs down the hall to you in 1.2 s, then stands up in spikes. 118 | Step aside, not back | Blocking. Running from it | A block splits it. The 3 m behind the block are clear | His hand has frozen to the stone. 2.5 s when he can't cast: move up |
| **LIFT** | The left hand closes. The flagstone under you, 3 m square, goes up to the ceiling in 2 s | Get off it in the first second | Holding on: crushed | It's also the only way onto the top of a block, for a mage or an archer. They have about 10 s up there | LIFT is showing |
| **CUT** | A finger pointing past you. Two of his slaves come and take the nearest block down in three blows, 6 s | Leave it, or use the time: their backs are to you and their signs are showing | Hiding there | It's how you lose the blocks | CUT is showing |
| **KILL** | A finger pointing at you. The other two come | Put a block between them, and go round | Standing against both | The row is wide enough for one maul at a time | KILL is showing |
| **Three spears of ice** | He breathes in. More than 15 m away only. 59 each, half a second apart | Sideways across them | Straight back | A block | Nothing |
| **The sword, sitting** | He leans. Reach 4 m, across the steps. 118 | Wait on the third step until it's gone by, then two up | Jumping it | The cheek walls of the steps stop it, if you're against one. There's room for one person | Three hits, then he does the long cold at your feet |

**His answer to the blocks:** CUT. **To somebody on top of one:** the spears. **It ends** when all three words are gone or his health is. The bowls go out. For four seconds nobody can hurt anybody: he looks at the empty arms of the throne, and at his hands, and he gets up. The steps break under him.

#### Stage two. On his feet. 1,200 health

He takes the glass sword down from the back of the throne. The slaves are standing along the walls, with no orders, looking.

| What he does | How it looks | What beats it | What doesn't | What in the room answers it | Then |
|---|---|---|---|---|---|
| **Overhead, both hands** | The sword goes right behind his back. 118 | Sideways at the last moment | Early. He waits half a second longer than you'd like | With a block in between, the sword sticks in it | 3 s, four hits. The block's gone afterwards |
| **The wide sweep** | The sword held out low. 118 | In close, inside his arm | Rolling back | A stump, if CUT has left one: get down behind it | Two hits |
| **The grey step** | He goes to mist. A block near you turns white with frost, 0.8 s before he comes out of it, swinging | Get away from the white one | Putting your back to a block, which is what you learnt in stage one | The more blocks are left, the less you know where he'll be | One hit. If he comes out of a stump, he stumbles: three |
| **The kick** | He's right against a block. It goes over towards you in pieces. 59 across a wide cone | Go *round* the block towards him | Back | | Two hits |
| **"No"** | You drink, or start a spell, where he can see. A shard of glass, 59 | Do it behind something | | A block | |

**Pulling a sign.** He keeps forgetting they aren't his. When he backs to within 3 metres of one of the slaves, throw the ribbon at it from behind it. It doesn't lie down. It takes hold of his sword arm, for 3 seconds, and lets go, and *then* it lies down. There are up to four of them, and each does it once. A slave whose sign was pulled earlier isn't here.

**What's left to hide behind:** whatever CUT, the sword and his boot haven't had. Somebody who hid well in stage one has nothing in stage two. Somebody who stole CUT early has eight blocks, and he can come out of any of them.

**It ends** at no health. He sits down on the broken steps. He looks up. There's no weight on the lid. He says the only thing he says in the whole dungeon: "It's off." He goes out over your head as a grey wind, up the stair.

#### Stage three. Under the library. Blows don't count

It's 92 metres back to the lid, and everything you've done tonight is up there, hanging in the roof. He stands on the bronze disc with his face to the rain. When you've come up, he shuts the lid behind you both, and puts ice over the north and south arches. A blow opens him, and the wound fills with frost and shuts.

| What he does | How it looks | What beats it | What doesn't | What in the room answers it |
|---|---|---|---|---|
| **The ring** | Only from the middle of the lid. He puts the point of the sword down and leans on it for 2.5 s. A ring of cold goes out to the walls. 90, and it slows you for 4 s | Behind a reading screen, kneeling. Or behind the arch's jamb | Rolling through. It's 2 m thick | A screen. It cracks, and the next one breaks it. Six screens, twelve rings |
| **The walk** | He comes for you with the sword trailing. If he passes a screen, he puts his hand on it and it bursts | Keep the disc between you | A corner | |
| **The rush** | The sword comes up beside his ear. He crosses 12 m in a second. 118 | Sideways, late | | A whole screen trips him: 2 s flat |
| **The hand** | An open left hand. He takes you by the throat, 59, and throws you at a wall | Anything but standing still | Blocking | |

**What ends it.** The ribbon, at the dome stand, while he's within 5 metres of the middle. The books take 2 seconds to come straight down, and you can't be under them. So you have to be in the east or the west porch, where you can still see the stand. He'll follow you there if you wait. **The ring** is the only thing that keeps him in the middle, so: get to a porch, let him start it, throw, and take the ring in the chest or get behind the jamb.

- **He never looks up.** That's the only sign there is.
- **If it misses him,** he's knocked down at the edge for 3 seconds. Then he's in the porch with you, there are books where the room was, and you still can't hurt him. In the east, call the books to the stand beside you, which clears the dome, and send them up to the roof again. In the west, run over the pan and up the back stair to a gallery, and do it from there. It's all still there.
- **A save loaded here** finds the books in the roof and him on the disc.

**The change:** it comes down. White, and then a long roar, and then a page or two, and nothing. Six seconds. Then something is digging, and it's coming your way.

#### Stage four. The pan. 500 health

He comes out through the wall of paper in the porch: on all fours, no sword, one arm that works. He's quick now. You're on the pan. It hangs level, over 8 metres of nothing. And under your feet, the hammers start. They've come up the tomb stair to the pit. Nobody has told them to.

| What he does | How it looks | What beats it | What doesn't | Then |
|---|---|---|---|---|
| **The leap** | He gathers. 59 | Under it, towards where he was | Back: he lands on you | Two hits |
| **Three claws** | He scuttles, and the bad arm drags. 40 each, and the third is late | Back, back, then in | | Two hits |
| **The breath** | His ribs open. Half the pan goes white for 5 s, and it's slippery | Behind him | The edge | Three hits |
| **On the chain** | He climbs a chain and swings round the outside | Watch the *other* chain. That's where he comes over | Standing near an edge | |

**The hammers.** Two strokes and a rest. Every 12 seconds a chain lets go of its anchor, and that corner drops by the length of a hand. After the fourth, at about 48 seconds, they stop. **The hammers have been going since you stood in the split. This is what it sounds like when they stop.** You have two seconds. Step off onto the porch or the sill of the far door.

He doesn't step off. He's looking down. A hand of bones is round his ankle.

- **If you kill him first,** he lies there, and they finish it anyway.
- **If you're still on it,** you go with him.
- **Every slave whose sign you pulled is down there too.** They got up for this.
- **If you fled west,** it's the west pan and they come by the low road. It's all the same.

#### What's left to use, stage by stage

| | What it is | What becomes of it |
|---|---|---|
| 1 | Eight blocks taller than you | He has them taken down, if you use them |
| 2 | The same blocks and their stumps | They're his doors |
| 3 | Six screens, two arches, and forty tons of paper overhead | He breaks the screens. The rest is yours |
| 4 | Nothing at all, on purpose. You've had a building to hide in for three hours | The floor goes |

**For each kind of player.** A warrior can take the throne by the steps, and holds the porch in stage three by blocking the hand. A mage casts from the top of a raised flagstone in stage one, and has the porch and its niche in stage three. An archer uses the blocks in stage one and the length of the hall in stage two. In stages one to three a heavy blow kills a mage in robes outright, so they need a ward up or a screen in front of them every time.

**How it's built.** Four actors, each brought in as the last one goes. Stage two begins in the throne, three in a grey wind that carries nobody, and four under the books.

**What he leaves:** the glass sword, stuck in the lid. It chills whatever it cuts, and slows it.

## 10. The short way out

When the pan has fallen, you climb down the wreck of it. The tomb door is off its hinges, because they came through it. It's 116 metres to the chest behind the throne: past the cutting face, where nobody's cutting; past the hall with the chalk door; over what's left of the roof; and through the crack in the west wall, which has been opened. Then 30 metres up their tunnel and out through the last two metres of rock into the reeds, 20 metres from the foot of the hill. That's 27 seconds at a run. It opens from the inside, and only when the king is gone.

They're standing in the mouth of it, all of them, looking at the light. They let you by. The next time you come, there are eight piles of bones there, lying down.

The books are back on the lid, and more arrive every day. The record is as true as it was.

## 11. What it asks of the player, in order

| Death, roughly | Where | What they know now |
|---|---|---|
| 1 | The boards on the hill | Look at what you're standing on |
| 2, 3 | The west ledge; the dome stand | A stand calls it *here* |
| 4 | The crossbow through the arch | The screens |
| 5, 6 | The hide store, the bindery | These are people, and they're ready |
| 7 | The tome | |
| 8, 9 | The brood-mother | The pan |
| 10, 11 | The Cataloguer | Get him to do it to himself |
| 12 | The first reading light | Stop as hard as you ran |
| 13 | The tooth | |
| 14 | The guarded hall | The word, not the men |
| 15 | The roof | |
| 16 | Ilvani | |
| 17 to 22 | The king, twice in each of the first three | |
| 23 | The pan | Listen |

This is only a guess at the shape of it.

## 12. The numbers, in one place

| What | First figure |
|---|---|
| Books: silence, arrival, settled | 1.5 s, 4 s, 6 s. Straight down from the roof: 2 s |
| A pan moves | From 4 s to 6 s after the call, 8 or 16 m |
| Being under the books or the pan | Kills |
| A trap that hits squarely | 142 after nothing: traps ignore armour |
| Ordinary hit, heavy hit | 59, 118 after armour (records say 107, 215) |
| Ribbon: reach at a stand or tablet, at a skull, wind-up, ready again | 26 m, 8 m, 1 s, 8 s |
| Tooth slips after the last volume is taken | 20 s |
| Presses fall | 2.2 s |
| Roof comes down | 1 s |
| The king's breath on the stair | Every 9 s, 40 |
| The king: health by stage | 1,000, 1,200, none, 500 |
| Chains cut | One every 12 s, starting when he breaks through |
| Slaves cut the chalk door | 20 s |

## 13. What to build it from

- **Kits:** `ayleid-white` for the dome, the shafts, the rooms and the tomb. The place's own four pieces: the split half dome, the slope of books in sections, the tunnel of pressed books, and tomb halls finished and half cut. A scroll version and a tablet version of the tunnel wall.
- **New models:** the two pans with their chains; the lid; the reading stand and its screen; the great wheel and the tooth; the order stone and four tablets; the ribbon; three sizes of book heap (dome, pan, roof).
- **Creatures we hold:** the naga skeletons (Curse of Cipactli), the Pale and Ashen Giant Centipedes (King of the Murkmire), leeches, the seeker from Dragonborn, people. The Fenlord is a draugr body, scaled, in his own skin. His last stage wants a body that goes on all fours, and that one hasn't been found.
- **Sounds:** the hammers, which have to be placed so that they come from the right side in every room, and can be stopped. The pages lifting. The silence.

**Nobody has seen these working in our game:**

1. A flock of books: a moving effect that kills, and a heap that appears under it.
2. A floor of stone 14 metres square that moves 8 metres with nobody on it, and then with somebody on it, and enemies who can walk on it at each height.
3. The ribbon: a thing thrown at a marked target that works it. A blow or an arrow at a marked target would do instead.
4. Enemies who change what they do when a tablet is put in a stone.
5. Slaves cutting a door: stone that's there and then isn't, with a walking mesh for both.
6. One roof, one row of presses and one pan that fall as one animation and end in the same place every time.
7. A boss who leaves by a way the player can follow, and is there when they arrive.
8. The hall, the stair, the dome and both shafts have to be one interior, because he goes from one to the other. That's a large cell with a great many books in it.
9. Two people held off their feet by one another: the slave who takes his arm.

**What the record would have to add,** if this is taken: the party from Stormhold, the Cataloguer, the leeches, the four words, what the library is for, and the slaves' tunnel. Nothing it says now has to change. Eight slaves, four centipedes, the three brothers' packs, the tome half out of the wall, the tomes under the dome, the glass and the chest behind the throne are all where it puts them. An earlier note said that the Fenlord's door was a puzzle in clay tablets found at different depths; here it's opened by a tablet from the deepest hall, and the tablets are what the dead obey.

## 14. For the playable version

- **The plan** is in `map.json`: rows of squares for each level, the height of every sloping square, every thing with its square, its height and its kind. `puzzle.py` holds every link and act with its conditions, and is what the checker plays.
- **The floors that move** are in `build.py`, `heap(state)`: for each place the books can be, the height of every square of the dome and both pans.
- **The things that matter most to get right:** the second and a half of silence; seeing both pans move; the view up at the roof stand from everywhere in the dome; the hammers, as a line of text or a sound, in every room and from the right direction; and saying nothing at all when they stop.
- **A woman's voice, a bolt out of an arch and a smell of frying** are the only things that point anywhere.

---

# If the guide got in the way

Blunt, in the order of how much each one cost.

**1. The plan checker can't express the player moving because of what they did.** An act can only change the state of the building. In this dungeon the best move is "read the stand and run north", where the act *is* going somewhere. I had to write it as something done from the far side of the door. The same goes for being thrown, dropped or carried by a lift. Acts need an "ends at". It also can't say how long anything takes, or that a link kills you, so the most important fact in the building (you have 4 seconds) isn't in the thing that's supposed to prove the design.

**2. The section on major dungeons gives you a skeleton and says "argue with it", and the checks then can't tell whether you did.** Ten steps in order, a crank, three keys, and one example whose last lock is "it has to be wet and dry at the same time". I noticed late that my last lock is "level and empty at the same time", which is the same trick. I kept it, because it's the right end for a pair of scales. But the guide has one worked example of each kind, and every designer will be pulled towards its shape. It needs a second major example that breaks the skeleton, or a list of last locks that have been used.

**3. It never says how hard a puzzle should be, or how to tell.** For a small puzzle dungeon there's a test: at least three steps, and more than twenty settings. For a major dungeon, which is meant to be harder than any Zelda, there's nothing. The checker counts 64,986 states, and that says nothing about difficulty. What I wanted was the length of the shortest answer, how many wrong roads look right, and how much of it can be got by trying everything. I wrote the first of those myself. It's ten lines, and the checker should print it.

**4. The climbing rule and the storey height fight each other.** Everybody at this level can climb 17 metres, so no storey in a Deadly dungeon keeps anybody in or out. The guide says to use an overhang, so every gallery, ledge and sill in the building needs one, whatever the style. That should be said at the *start,* where the shape is drawn, with a standard answer for each kit. I found it after I'd drawn the shafts, and it decides the look of the whole place.

**5. Nothing on how far a fall hurts.** I needed it in the first hour, because it decides whether a dome is a wall or a way down. It's in another document (600 units, about 8.6 metres). It belongs beside the climbing table.

**6. "Two or three mechanics that change each other" and "the found item" read as separate lists.** The best thing I found was an item that's a new way of using the first mechanic, and that also turns out to work on the second one. The guide has this buried in its account of the Earth Temple. It should be the first line about found items: *it should make you better at something you're already doing.* Where it says "four things you've already tried", it pushed me towards adding things for the ribbon to fetch. The caged shelf in room 8 and the glass case in 21 are there because of the count, and they're the weakest things in here.

**7. The form in section 14 is made for rooms, and this dungeon's subject isn't a room.** The dome is a different place in each of four states. "What you see from the door" has four answers for it, and so does cover. There's nowhere to put the table in section 2 of this page, which is the most useful thing on it. The form should ask for *states* first, if the building has them, and rooms second.

**8. It asks for a boss's room before the rooms round it, and for a boss who uses everything the dungeon taught.** Those pull apart. The guide thinks of a boss as something at the end of a corridor. It took me a long time to let him leave his hall, and that's the best idea in the design. One sentence would have done it: *the boss's room can be a room the player already knows.*

**9. The traps section is good at hiding them, and has nothing about traps in a place where nobody comes.** Who resets the ram? Who made the reading lights, and against whom? "Whoever built it had a reason" sent me round in circles for the copying room. My reasons are thin there: a sorceress who doesn't want her library read, and a wall that has simply gone soft.

**10. The bands.** The figures are clear, and I used them as they stand. But the table gives an enemy's blow and never an enemy's health, so every health figure here is a guess, and how long a fight lasts matters as much as how hard it hits. It also says that a boss kills a mage in one blow in this band, and gives no idea how many blows a *player* lands in three seconds. So "four hits" in the boss tables is a guess too.

**11. Small things.** "Say what happens if each creature dies" is asked for in the checker's rules and has no place in the form. "Length: 2 to 4 hours, 17 to 30 rooms" and "about 20 deaths" are easy to meet and don't help. The list of the province's dungeons (section 13) has fifteen columns, and the one that's been used here has seven. The guide says to look at it before drawing, and the first time I looked it was empty.

**What it got right,** so that nobody takes it out: the seven questions before drawing; "write the reason down if there's no cover", which is why the pans are bare; the staged boss section; and "from every setting of the machinery there's a way out", which is the one rule that a program could hold me to, and did.
