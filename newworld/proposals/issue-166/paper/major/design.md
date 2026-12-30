# Bled Root: a major dungeon on paper

**In a sentence.** The hollow root is full of old sap that behaves like candle wax: hot water melts it and floats it up, cold water sets it hard, and then it's your floor.

This is a proposal. No place record, quest, lore or built thing has been changed. Every plan is on squares of one metre. `maps.txt` has every map twice, once with what's in it and once with its heights. `plan.svg` is the plan to scale. `plan.py` writes `plan.json` for the plan checker. `maps.py` writes the maps, and every room's floor and ceiling as boxes in one building, and no two of them touch where they shouldn't. **This is the third version.** What changed since the last is in section 14, and `rounds.md` answers each fault.

## 1. What it is

**Place.** `outpost-1-m75`, Bled Root, on a river bank in Murkwood, north-east of Helstrom. **Kind.** Major. It leans to thinking. **Danger band.** Lethal (D5), for a player of about level 50. **Length.** About 30 minutes for somebody who knows every answer, and two to two and a half hours for everybody else, over 27 areas. **Deaths, very roughly.** Twenty: a third in fights, a third in traps, and a third in the sap.

**What the record says, and what is kept.** All of it.

- The dead grey end of a Hist root stands out of the bank, as thick as a house, with old bone taps far apart on it and new ones touching. Clay cups hang under them, and hide shelters lean on it. It smells of old resin.
- Root-Folk gatherers of Helstrom bled it for three generations, until it died three summers ago.
- Seven zealots live here. They pull out a tap for each person they kill and drop the rings in the cup under it. Their leader went down inside and hasn't come up. *Six are on the bank, and the seventh is the boss.*
- A round road goes down inside, bored by rootworms and glazed with sap that has tools stuck in it, to a hollow knot as high as a hall.
- Three voriplasm in the side hollows. A behemoth at the knot.
- The First Tap, a bronze spike that takes health. The gatherers' chest behind the knot, with the last skin of sap hung over it, which their kin at Helstrom ask after.
- "Flakes of old, hard sap lie at the foot of the taps. An alchemist can make a strong resistance potion from them." *They're at the foot of the taps on the bank, and under the taps in rooms 2, 3 and 4.*
- "The zealots have hung weights and snares down the whole root road for anyone who comes to tap it." *They made the traps in rooms 2, 6 and 10.*
- A captive at White-Tooth Mound (`tribal-camp-m7-m80`) was a gatherer here and saw the root die. *So the gatherers left alive, and that's one of them.*

**What the owner has decided about it.** I searched `docs/owner-rulings.md`, `docs/rulings-index.jsonl` and every file of `newworld/proposals/issue-166/`. The place is named three times: that it "fits", the zealots' snares, and the flakes. Nothing was cut here. The owner's latest word on the dead is that "the dead are a key theme of Argonia identity and lore", so dead gatherers would be allowed here. **I looked at them again and kept the leeches,** for three reasons. The gatherers left alive, and our own records hold one of them. [The walking dead](../../../../../docs/design/ecology.md) gives a cause to the drowned, the badly buried and the raised, and nobody here is any of those. And a leech comes straight out of the rule of the sap: it was drawn by it, set in it and let go by it. **Listens-Below, the boss, is a living person:** an Argonian who drank Hist sap and was changed by it, which is what the lore says a behemoth is.

**What stands on lore, and what doesn't.**

| | |
|---|---|
| **The Elder Scrolls' own** | Boiling sap is one of the worst things anybody does with it: the Aldmeri Dominion "boiled sap" to make skin-stealers (`hist-and-sap.md`). "A Hist's sap is its soul." Behemoths are Argonians "created by the Hist through consumption of Hist sap". They have immense strength, "spew corrosive sludge", are "capable of being sentimental or proud", and speak "in simple third-person sentences". A rootworm "swallows travellers whole and carries them along"; people call it the Underground Express. *Shunatei* is the pain of holding too tightly to what has passed, and the religion is set against it. Too much sap turns a tongue gold for good. (`story/lore/topics/hist-and-sap.md`, `fauna-hazards.md`, `loading-facts.md`) |
| **From our records** | The place and everybody in it, above. Hist-sap resin as "glue, caulk and waterproofing" (`material-culture.md`). Spilt sap from a Hist's root draws the leeches of the water round it (`gap-register.md`, QA11; assumed there, and used by the main quest) |
| **New, to be agreed** | The hot spring. That Hist sap melts and floats, and that boiled sap doesn't melt again. That what's set in it goes on living, very slowly. The horn. The leeches and the crabs being here. That the zealots' leader and the behemoth are the same person. Counts-the-Cups, and what they did. The rootworm behind the knot. The ninth cup. A hole in the marsh where part of the river falls in |

### The seven answers

1. **What will somebody tell a friend?** "I made a floor out of amber, eighteen metres up, and stood on it, and pulled the water out from underneath. Then I had to go down there, and there was a face in the ground."
2. **The best moment, and where.** The sheet at the top of the well, the first time you're on it, when you pull the chain and the water goes out from under you. The light goes down with it, deeper and deeper, and then you can see the bottom, and everything that used to be in the sap is lying there.
3. **What it looks like from the door, how it's lit, and the shape that's only here.** A bottle: a round shaft that swells and narrows three times on the way down, with one disc of clear brown-gold glass across it. **The well is the only lamp in the place.** Its roof is a hump of dead wood that sticks up out of the marsh, with daylight in hundreds of tap holes. The light falls down the shaft, through the sheet, and out by every window into the road. So it's straw at the top and beer at the bottom, and when you melt the sheet, the whole dungeon turns orange.
4. **What it sounds like, and where the sound stops.** Water behind the wood, all the time. Sap ticks as it sets. The sound stops when you shut the spring, and that's how you know that you've done something you can't undo.
5. **Who's in it, and what they want.** Six people outside who want the root left alone. One old gatherer who wants it to be asleep. One enormous person who wants it to be over. Leeches and crabs, which want the sap.
6. **The prize, and would you walk back for it?** A horn that sticks people to the ground, for good. A dagger that takes the life of what it stabs. The last living sap. Yes, for the horn.
7. **What does the player do here that they don't do anywhere else?** They make the floor they stand on, put it where they want it, and take it away.

### The story in the things

- **The taps.** Low down on the root they're a metre apart, and higher up they touch. The people who drove them had stopped being careful.
- **The red sap.** There are two colours. Raw sap is gold. Sap that somebody has boiled is as dark red as a garnet, and it never melts again. The gatherers boiled it, for caulking. Every Argonian knows that you don't do that. It's the oldest and the last thing that went wrong here.
- **The hot pipes** are newer than everything they go through. The root was dying from three generations of being bled. At the end, when it ran thin, the gatherers led a hot spring into it to loosen the last of the sap, and that finished it.
- **The floor of the well** has scorch marks round it like spilt candle wax, and all of them come from one side: from the pipe that leads down from the rendering hall. Somebody poured it.
- **Small stools, a frog drawn on the wall, a line of small shoes** set down neatly in pairs. Families lived here. They left walking, and they left on one day.
- **The tally book** in the tap-master's cell: "Nine cups today from nine hundred taps. The minder came down from Helstrom and stood with a hand on the wall for a long time. They said that it's finished. I asked how they knew. They said, how do you know when anybody is? Counts-the-Cups says that it's sleeping."
- **The cups in the den** each have a number in chalk and the same dried drop in the bottom. The last is 4,106.
- **The wood round the First Tap** is stained in the shape of hands, of more than one size.
- **Listens-Below** went down to pull that spike out, so that the root could be let go of. They couldn't. They drank the last of the sap to hear it once more, and it made them into this, and nothing answered. They lay down with an ear to the floor. **Counts-the-Cups found them there asleep, with a hand on the spike, and poured three years' boiled sap over them.** It set. Then they let the great sheet down on top, and cut the chain that empties the well, so that nobody would ever go down there again. It's in the count, on a cup in the den: "4,031. The big one is in it too now. It's quieter."

So there are three who can't let go, there's an old word for it that every Argonian knows, and you walk in to take things.

## 2. The rules of the sap

They're never told, except for one page of the tally book, which comes after you've worked them out.

1. **Cold sap is as hard as glass.** It's clear and gold, holds any weight, and grips the walls.
2. **Hot water melts it, and it's lighter than water.** So it rides up on top. Molten, it's orange, it glows, and you can't see through it.
3. **It melts only where hot water touches it.** Hot water with a gap of air over it does nothing to the sheet above.
4. **Heavy things sink out of it.** Bronze and leeches go down. Wood stays on top.
5. **What's set in it isn't dead.** It's slow.
6. **Sap that has been boiled is dark red, and hot water never melts it.** Only the spring itself is hot enough, where it comes out of the rock.

A flame or a spell leaves a soft place as wide as a hand, or a white one, and it's gone in a moment. The sheet is half a metre thick.

**The rule kept, everywhere the water goes.** I went through every room that hot water reaches, for each state of the well, the first time included.

| What hot water touches | What it's made of | So |
|---|---|---|
| The great sheet; the sheet in room 3's pit | Raw | They melt, every time |
| The north wall of the skin loft, with a hot duct behind it | Raw | It melted long ago, the first time that you pulled red. Two hollows, and what was in them is out |
| The floor of the well, with Listens-Below in it | Boiled | Nothing happens to it, however often you pull red. Not until the spring's own heat comes up under it |
| The plug to the hollow in the north | Boiled | The same |
| The rinds round the leeches | Dark red as well: whatever a leech has mouthed goes like that | They keep the heat off, and crack when the leech stirs |
| The trough in the rendering hall | Raw, and the pipe to it has a tap, which is shut | It stays hard until you've been in there and opened the tap. After that it's molten whenever hot water stands at the second ring or higher, and hard again when it doesn't |
| The windows, and the well's side of the glass stretch | River glass, or a skin of boiled sap | Nothing happens |
| What the horn has stuck | Boiled | It holds in boiling water. That's what it was made for |

**The well is five numbers.** Nothing in it flows, floats or finds its own level. The sheet is at ring 0, 1, 2 or 3 (0, 6, 12 or 18 metres). It's hard or molten. The water's at ring 0 to 3. It's hot or cold. And the boat is on the sheet, or stuck to the wall at a ring. Each pull of a chain moves it from one state to the next, always in the same way.

| Chain | What it does | How long |
|---|---|---|
| **Red rag, warm links** | The water, hot, comes up by one ring. If it's touching the sheet, or it reaches it, the sheet melts, and goes up with it | 4 seconds |
| **Grey rag, wet links** | The water that's there turns cold. A molten sheet sets where it is | 2 seconds |
| **No rag** | The water goes. A hard sheet stays up. A molten one goes down with the water and sets on the bottom | 3 seconds |

The three hang side by side on the top landing. The third has been cut, so for the first part of the dungeon you can raise a floor and can't empty what's under it.

**What it was for.** The gatherers cleaned the sap by it. Each morning they melted the day's sap on hot water, and the dirt and the bronze sank out. They floated it up to whichever floor was to work it that day, and set it. Then they walked out on it with knives and cut it into skins. The top ring is level with the skin loft, the second with the cutters' gate and the rendering hall, and the first with the low gate and the den. So every door that opens on to nothing opens on to a floor that isn't there today. It needed two people, one at the chains and one at the gate. You're on your own.

**What you see when it changes.** *Melting:* the clear disc clouds, turns orange and starts to glow, and the light in the whole well turns orange with it. *Setting:* the glow goes out and it's clear again. *It ticks* for as long as it's changing. You never have to guess which it is: **if you can see through it, you can walk on it.**

**What the sheet stands on.** Each ring of the well is shaped like the shoulder of a jar. The wall leans in over your head by more than a third of a right angle, from 22 metres across at one ring to under 16 at the neck below the next. A hard sheet sits on that neck like a lid, half a metre thick. *In one place the wall is straight:* a slot in the south-west, two metres deep and six wide, that goes from the top landing to just above the floor. The boats went up and down in it. The boat is still in it.

**The pillar** in the middle has run like a candle. It has skirts of old boiled sap all the way up, each one hanging out half a metre over the last. The lowest is three metres from the floor. Nobody climbs it, and nobody can hang on it higher than a giant can reach.

**Molten sap kills.** It takes 45 health a second from the first moment, and after 2.6 seconds it closes over you, whatever your level and whatever you've drunk. Get out sooner and it stops at once. The air for a metre and a half above it does the same. The vine by the ledge is alive: it draws itself up when the sheet melts, and lets itself down again when it's hard. In the boss's hall the sap is only ankle deep: there it takes 22 a second, never kills outright, and stops when you step off. You can't sprint in it there, and you walk at half speed.

**The water, followed all the way.** *Hot:* from a spring in the rock beside the foot of the well, whose own pressure lifts it to the top ring and no further. *Cold:* down a bark pipe from the river, whose surface is ten metres above the top ring. *Away:* through a throat as wide as a bucket under the south side of the floor, into the cavern of a lower river (room 10), nine metres below. That river falls in through a hole in the marsh a hundred paces off, and goes on under the ground. *Why it doesn't run out at every door:* the round door at the bottom and all three gates open **towards** the well, so whatever stands against them pushes them shut on rims of sap rubber. Molten sap does it as well as water. The windows have a thick pane of river glass. The ninth cup is a sealed closet that simply fills. **How fast.** It roars in through forty old sap ducts round the foot of the wall, and it's much faster than any pipe, on purpose, because waiting for water is what people hate about the Water Temple.

## 3. Who's in it

**The leeches.** The gatherers drew cold water from the river, and small leeches came in with it. Spilt sap draws them. They fed on it, grew as long as a person, crept into it and were set. A rind of dark red sap, as thick as a finger, keeps the heat off them. So **every time you melt something, you should ask what's in it.** You can always see them first, through the clear sap: a dark thing, curled up.

They have a leech's body, so they're slow on dry ground and quick to turn their heads. What makes them dangerous is where they are: in a box six metres square, between you and a door, or three at once. 410 health: 6 blows for the warrior, 3 for the archer, 5 for the mage. 2.7 metres long.

| What you see | What it does | The answer | What you get |
|---|---|---|---|
| The front third lifts and draws back | **Bites and drinks,** 100, and gets as much back | A step to the side. A shield stops the drinking as well | 2 blows if it misses |
| The head swings out to one side | **Slashes** to that side, 100 | Go to the other side, or be behind its middle | 2 |
| It bunches up along its whole length | **Throws itself forward,** 150, and you stagger | Not straight back. To the side, and then its flank is yours | 3 |

They smell sap, so once you carry the horn, they come to you first.

**Voriplasm,** three, as the record says. 410 health. The small kind, two metres across. It swipes, it falls on you, and it's slow to turn. Fire hurts it twice as much.

**Sap-crabs,** two, in the spring house. They came in down the same pipe, no bigger than a thumb. They're as broad as a door now, two and a half metres, and they've crusted themselves over with red sap as river crabs do with mud. 410 health, but **an ordinary blow only does a third.** A heavy one cracks the crust, and a cracked crab takes everything in full. They pinch to the front and to either side (100), and snap forward with both claws (150, and you stagger). They go sideways faster than you'd think, and turn round slowly. So they ask for the opposite of a leech: one big blow, and then your quick ones.

**The zealots.** Six, 410 health each: four spears, two bows. About 100 a hit, so a warrior takes five and a mage three. *Four are on the bank.* There's bedding for six in the shelters. The other two, a spear and a bow, come down the road behind you later, when they hear their leader's voice in the wood.

**What they all eat.** The zealots have a fire, a rack of river fish and a boat. Counts-the-Cups lives on blind fish from the lower river, and there's a pan of them in the den. The leeches and the crabs live on the sap, and that's why there's so little of it left.

**All the figures here are after armour.** What goes in the record is about twice as much.

## 4. What was studied, and what was made of it

**Read again for this version,** because the hardest puzzle wasn't hard: eight dungeons with one machine and few states, two essays about the Water Temple, and what puzzle designers say about small puzzles that go deep. *What came out of it:* in the best of them the machine isn't a lock with positions. It's something you have to leave in one state while you do a thing in another. In the Water Temple a block pulled out now is used only at a later height. In Stone Tower you turn the whole room over, more than once, to bring one block to where it's wanted. In the Ancient Cistern you raise the statue again to get what you uncovered by lowering it. [One essay](https://hapticfeedbackgames.blogspot.com/2014/10/water-temple-analysis-part-1.html) calls it a "Rubik's Cube dungeon": you can't finish a part and leave it. [Another](https://icewyrmgames.github.io/examples/the-puzzle-structure-of-ocarina-of-time) says that its puzzles aren't hard one by one, and that "the difficulty of the dungeon is almost entirely in the navigation", because its middle looks the same all round. So here the machine has one thing that it leaves behind, the boat, and all its controls are in one place with a view of everything.

The sources are also our own studies: [Zelda's dungeons](../../../../../docs/research/dungeon-design/v2/zelda-dungeons.md), Dark Souls [first](../../../../../docs/research/dungeon-design/v2/ds1-levels-a.md) and [second half](../../../../../docs/research/dungeon-design/v2/ds1-levels-b.md), [Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-morrowind.md), [variety inside dungeons](../../../../../docs/research/dungeon-design/v2/variety-within.md), and [mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md), number 19, "Sap that sets hard and melts".

| Where | What it asks there | What became of it here |
|---|---|---|
| Water Temple | Set a tower's water at three heights | *Turned round:* the water isn't what you swim in. It carries your floor |
| Water Temple, the block | Pull a block at one height, and use it at another | *Kept, and it's the heart of the hardest puzzle:* the boat, stuck at one ring, is used when the sheet is at another |
| Stone Tower | Turn the whole place over, again and again, to put one thing where you want it | *Kept:* the sheet has to go up past the boat, be left there, and be out of your way |
| The camel in Breath of the Wild | Three drums that turn, and each door wants two or three of them right at once | *Kept:* the hall wants the sheet, the water, the heat and the boat right at once |
| Water Temple, what people hate | Walking back to change it, and losing track of what it's set to | *Answered:* all the chains in one place, a few seconds, and a pane at every landing that looks into the well |
| Dragon Roost Cavern | Throw a water pot on lava, and it's a stepping stone for a while | *Kept for the boss:* a bung sets the floor for six seconds |
| Great Bay Temple | Freeze a stream to stop a wheel. Later the whole flow is reversed | *Kept:* the drum, stopped by its axle, and the pipe. *And:* you turn the spring itself, once, for good |
| Snowpeak Ruins | Ice walls you passed early become ways through when you've the right weapon | *Kept:* a drum, a roaring door and a broken hook, all passed before the horn |
| Tower of the Gods | A tide comes and goes, and boats go with it | *Kept once:* the ninth cup |
| Forbidden Woods | One flower is a floor, a lift and a raft | *Kept:* the sheet has as many jobs |
| Ancient Cistern | Something huge in the middle is lowered on to what you couldn't reach | *Kept:* the sheet is the roof of the last fight, and it comes down |
| New Londo | Drain the town, and see who was under the water | *Kept:* moving the floor shows you what fell out of it |
| Demon Ruins | Lava turns to rock once, when something dies | *Changed:* here you do it, and you undo it |
| Lost Izalith and the Bed of Chaos | A wide floor that burns, and a floor that falls with no warning. The most disliked parts of the game | *Avoided:* the burning floor is one stage of one fight, with five places to stand, and by then you've been setting and melting floors for two hours |
| Sen's Fortress | One boulder is a danger, a clock, a key and a tool | *Kept as the test:* the sap must change its job in each room |
| Nchardak, in Skyrim | Water at numbered heights, and it wakes things as it drains | *Kept,* and it's how the well would be built |
| The Forgotten Vale's ice, in Skyrim | Creatures frozen in the wall, some of which break out | *Kept,* and it's how the leeches would be built |

**Variants looked at and dropped.** A mould that sap runs into to make a missing part (a workshop bench, and this place is a building). Choosing one of three channels (a switch with a wait in it). Sealing yourself in with something for good (it could shut somebody in). Pushing a block that's set in the sheet (loose blocks). Melting a wall with a torch (then every wall melts). Two sheets in one well (nobody could keep them straight). A lake of molten sap with planks to jump on (Izalith's mistake). An enemy made of sap (it asks nothing). Racing a rising sheet up a shaft (a moving floor under the player). **Riding the sheet down in a boat** (the same: it was in the last draft, and it's now something better). Spraying sap wherever you like, to make steps anywhere (the game can't, and then every wall is a stair). Carrying a warm lump before it sets (a timer with a walk in it).

**What the player has to realise, room by room.** No two of these are the same.

| Room | The sap is | What the player has to see |
|---|---|---|
| 3 | A plug, and then a lid | A floor can be put up out of the way, and the way on is under it |
| 4 | A bridge | It can be raised in steps, and stood on |
| 5 | A wall that something was in | Heat goes through to the other side |
| 4, again | A floor you stand on while you empty what's under it | What's hard stays, even with nothing under it |
| 11 | A roof | What fell out of it is below it, so go under your own floor |
| 7, with the horn | Glue | Something that moves can be made to stop |
| 7, coming back | A door | Something that's open can be made to shut |
| 15 | Something to be put lower | To bring it down, you have to melt it and let it go |
| 16 | Two floors at once | The boat can be left at one height while the sheet is at another |
| 21, a secret | The thing that passes a height where nothing ever stops | Tie something to it that *does* stop there |
| 22, a secret | A floor for its own sake | There's a ring that you've never needed |
| 18 | Glue that has to be faster than you are | You can let go of a thing and still hold it |
| 11 again, the boss | Ground, then fire, then what holds somebody still | All of it, in reverse: now it's the floor under *them* |

## 5. The plan

**The heights,** in metres above the bottom of the well. The bank is at +29, and the river outside at +28. The mouth of the road is at +30, and it falls to +24 at the tapping room, whose roof is the root's own back, at +31, in the air. The top landing, both ledges and the loft are at +18. The cell and its doorway are at +13. The second landing, the cup store, the closet and the cutters' gate are at +12. The ninth cup and the rendering hall are at +9.5. The first landing, the den and the cutters' cupboard are at +6. The slide's foot is at +4. The breach goes from +5 to +2. The bottom of the well and the spring are at 0, and the hollow behind it is down two steps at -1.5. The lower river is at -9.

**No room touches another that it shouldn't.** `maps.py` turns every map into boxes in one building (over two hundred of them), and the plan checker finds at least half a metre of wood between any two that aren't joined. To get there I moved the spring house four metres north, from under the road, lowered the hollow, and gave the slide a foot of its own.

The well, cut through from west to east, with the ground and the water outside. The sheet is drawn where it is at the start.

```
+33                       . . hump, hundreds of tap holes . .
+29 ==== marsh ========.                                      .===== marsh ====
+28 ~~ river ~~        |         |                  |         |     (a hole in
                       |         |                  |         |      the marsh:
+18  4 landing ==ledge=|      top ring              |==ledge==|== 5 loft
     chains, vine |  slot        | chain's end     /              light falls
+13  15 cell =====|  slot |      |                |  neck         to the lower
+12  14 cutters'==|  slot  \   PITH              /   second ring   river)
        gate      |  slot   \  with skirts      |
+9.5 21 ninth ====|  slot    |   |              |  no floor stops here
        cup       |  slot    |   |              |  neck
+6                |  slot     \  |             /== low gate == 10 first landing
                  |            | |            |
 0   11 round door ===[ sheet of sap, gold    ]==== 18 bronze door == 19 spring
                      Listens-Below, in the red floor
-9                                   the lower river, to the south-east
```

No daylight comes in below +29 except down the well, down the hole in the marsh, and through the tapping room's roof.

The well and the road that winds down round it. `t` top landing, `l` ledge, `o` the sheet, `r` road, `e` the strand over the breach, `R` the river below, `C` stacked cups, `S` the slot, `q` ninth cup, `m` the doorway to the cell, `M` cell, `h` a passage to rungs, `s` stair, `T` trough, `H` hall, `D` the slide's foot, `v` the way from it, `j` the cutters' cupboard. The figures 1 and 2 are the first and second rings. `X` something hidden, `k` a key or prize, `!` chain or lever, `O` solid cover. Each room is at its own height, so the landing is above the ninth cup and not beside it.

```
    0         1         2         3         4         5         6         7         8   
  5                                    ###################
  6                                    #22222222222222222#        #######
  7                                    #22222222222222222#       ##22222##
  8                                #####22CCCCCC22CCCCC22#      ##2222222##
  9                                #222222C222222222C2222########222222222#
 10                                #222222C22CCCC222C22222222O222222222222#
 11                                #222222222CCCC222222222222O2222222X2222#
 12                                #####22C22CCCC22CC22222222O222222222222#
 13                                    #22CX2222222CC2XCC########222222222#
 14                                    #22CCCC22CCCCC22CC#      ##2222222##
 15                                    #22222222222222222#       ##22222##
 16                                    #22222222222222222#        #######
 17                                    ########222########
 18                                           #222#
 19                                           #222#
 20                                        ####222####
 21                                     ####rrrrrrrrr###########################
 22                                   ###rrrrrrrrrrrrrrrnnnnnnnnnnnnnnnnnnnn111#
 23                                  ##rrrrrrrrrrrrrrrrrrrnnnn+nnnnnnnnnnnnn111#
 24                                 ##rrrrrrrrrrrrrrrrrrrrrnnnnnnnnnnnnnnnnn111#
 25                                ##rrrrrr###j$jjj###rrrrrr################111#
 26                               ##rrrrr###   #j#   ###rrrrr##            #111#
 27                              ##rrrrr## #####o##### ##rrrrr##           #111#
 28                             ##rrrrr#####ooooooooo#####rrrrr##          #111#
 29                             #rrrrr####ooooooooooooo####rrrrr#        ###111###
 30                            ##rrrr####ooooooooooooooo####rrrr##      ##1111111##
 31                            #rrrr####ooooooooooooooooo####rrrr#    ###111111111###
 32                            #rrrr# #ooooooooooooooooooo# #rrrr#    #1111111111111#
 33                            #rrr####oooooooooooookooooo####rrr##  ##1111111111111##
 34                      #######+### #ooooooooooooooooooooo# #rrrr# ##111O1111111O111##
 35                      #tttttttt#  #ooooooooooooooooooooo# #rrrr# #11111111111111111#
 36                      #tttttttt####oooooooooo#oooooooooo###rrrr###11111111111111X11#
 37                      #tttttttt!l!lloooooooo###oooooooollllrrr11+|11111111111111111#
 38                      #>tttttttlllllooooooo#####ooooooolll+rrr1!1111111111O11111111#
 39                      #tttttttt!l!SSoooooo!o###oooooooollllrrrr###11111111111111111#
 40                      #tttttttt###Soooooooooo#oooooooooo###rrrr# #1111111111k111111#
 41                      #tttttttt###Sooooooooooooooooooooo# #rrrr# #11111111111k11111#
 42                      #######>#qqqSooooooooooooooooooooo# #rrrr# ##111O1111111O111##
 43                             h#$qqSSooooooooooooooooooo####rrr##  ##1111111111111##
 44                             h#qqqSSooooooooooooooooooo# #rrrr#    #1111111111111#
 45                             h####SSSooooooooooooooooo####eerr#    ###111111111###
 46   #################         h    SSSSooooooooooooooo####ReeR##      ##1111111##
 47   #HHHHHHHHHHHHHHH#         h    SSSSSSoooooooooooo####ReeeR#        #########
 48   #HHHHHHHHHHHHHHH#         h####mm#####ooooooooo#####ReeeR#########
 49   #H!HHHHHHHHHHHHH#          #MMMMMMMMMM####o##### ##ReeeRRRRRRRRRR###
 50   #HHHTTTTTTTTTHHH#          #MMMMMMMMMM#  ###   ###ReeeRRRRRRRRRRRRR###
 51   #HHHTTTTTTTTTHHH############MMMMMMMMMM#  #######ReeeeRRRRRRRRRRRRRRRR###
 52   #HHHTTTTXTTTTHHHsssssssssss+MMMMMMMMMM#  #+rrrrrreeeRRRRRRRRRRRRRRRRRRR##
 53   #HHHTTTTTTTTTHHHssssssssssssMMMMMMMMMM#  #rrrrrrreRRRRRRRRRRRRRRRRRRRRRR#
 54   #HHHHHHHHHHHHHHH############MMMMMMMM$M#  #rrrrrrrrRRRRRRRRRRXRRRRRRRRRR##
 55   #HHHHHHHHHHHHHHH#          #MMMMMMMMMM#  #rrrrr###RRRRRRRRRRRRRRRRRRRRR#
 56   #HHHHHHHHHHHHH>H#          ############  #v##### ##RRRRRRRRRRRRRRRRRXR##
 57   ##########################################v#####  #RRRRRRRRRRRRRRRRRR##
 58                   #DD!DDD###################v#####  #RRRRRRRRRRRRR$RRRR#
 59                   #DDDDDD###################v#####  ##RRRRRRRRRRRRRRRR##
 60                   #D>DDDDvvvvvvvvvvvvvvvvvvvv#####   #RRRRRRRRRRRRRRR##
 61                   #DDDDDD#########################   #################
```

The cutters' gate (14), under the top landing. The slot begins at its east end.

```
    0         1   
  0 ############
  1 #>cccccccc##
  2 #ccccccccc+#
  3 #ccccccccc##
  4 ############
```

Under the tapping room (3), with the pit in the middle. `c` is the low arch, and the way on is east.

```
    0         1         2     
  1 #############
  2 #....#......############
  3 #....#......##vvvvvvvvv#
  4 #....+...X..ccvvvvvvvvv#
  5 #...........ccvvvvvvvv>#
  6 #>...#......##vvvvvvvvv#
  7 #....#......############
  8 #############
```

The bottom of the well (11), the spring house and the spring (18), and the hollow behind the knot (20). `b` are the root ribs, a step high. The three `O`s in the hall are the kettles. The bungs are in the wall at 6,17, at 25,17 and at 6,27. The plug is at the north, in rows 9 and 10.

```
    0         1         2         3         4     
  0         #################
  1         #KKKKKKK$KkKKKKK#
  2         #KKKKKKKKKKKKKKK#
  3         #KKKKKKKKKKKKKKK#
  4         #KKKKKKKKKKKKKKK#
  5         #KKKKKKKKKKKKKKK#
  6         #KKKKKKKKKKKKKKK#
  7         #KKKKKKKKKKKKKKK#
  8         #######kkk#######
  9               #OOO#
 10               #OOO#           ########
 11            #####d#####        #......#
 12          ###ddddddddd###      #......#
 13         ##ddddddddddddd##     #...x..#
 14        ##dddddddXddddddd##    #......#
 15       ##dbdddddddddddddbd##   #......#
 16       #dbbbdddddddddddbbbd#   #......########
 17      ##dbbdddddddddddddbbd##  #......#......#
 18      #dbbbdddddddddddddbbbd#  #......#......#
 19      #dbbdddOdddddddddddbbd#  #......#......#
 20      #dbbddddddd#ddddOddbbd####......#......#
 21     ##ddddddddd###ddddddddd#................#
 22     #ddddddddd#####ddddddddd+...............#
 23     ##ddddddddd###ddddddddd#................#
 24      #dbbddddddd#ddddddXbbd####......#......#
 25      #dbbdddddddddddddddbbd#  #......#......#
 26      #dbbbdddddddddddddbbbd#  ########.!....#
 27      ##dbbdddddddddddddbbd##  ########......#
 28       #dbbbddddddddkddbbbd#   ###############
 29       ##dbddddOddddddXdbd##   ########
 30        ##dddddbbbbbddddd##    ########
 31         ##ddddbbbbXdddd##
 32          ###dddbbbddd###
 33            #####d#####
 34               #...#
```

**Every upright thing, and every wall that only works one way.** The best climber in Lethal country gets 55 metres, and nothing here is that high. So they're closed by their shape, and the slippery ones are made of the kind of solid that the climbing mod won't take hold of. The plan checker has played it all again for somebody who gets up each of them, once, at any moment. They can always finish.

| What | How it's closed | Where somebody comes out who gets up it anyway |
|---|---|---|
| The well, ring to ring | Leans in by more than a third of a right angle for 5 metres, glazed | At the next gate or ledge |
| The slot | Straight, and polished by boats | In the cell. The scrapers' key stops them there. Rungs take them up to the landing |
| The pillar | A skirt every metre and a half, each half a metre wider than the last | At the caught chain, early. They pull it from there, and miss the best moment in the dungeon. Nothing else is lost |
| The ninth cup's lip | Polished, leaning out | In the ninth cup. The rungs take them up to the landing |
| The slide, from its foot up to the hall | Polished, comes out through a hole in a roof 3 metres up | At a lid that's shut until the Old Drinker is beaten |
| The door with no handle, room 9 | Barred from the den's side | |
| The hatch in the landing's floor | Bolted from beneath. The rungs from the cell and from the ninth cup both come up by it | |
| The vine, the cutters' rope | They're for climbing. The vine isn't there while the sheet's molten | |
| The hole in the marsh | Choked with live roots. Light and water get through | |

**Every fall.** The sheet is always somewhere below you in the well, so nobody ever falls past it. From the landing on to a hard sheet at the bottom it's 18 metres, and takes 435 health. From the cutters' gate to the floor it's 12, and takes 100, but there's a rope. From the low gate it's 6, and does no harm. All of them are links in the plan. The quickest way to the end leaves out only the side hollow, the wormhole, the river and the two secrets.

**Ordinary climbs** that anybody can make are all right: the outside of the root (11 metres, by the taps), the pit in room 3 when it's empty, the wormhole (6 metres, old pegs), and the cavern wall out of the river (13 metres of old taps).

## 6. The rooms, compared

| | Room | Size, height | Shape | How you move through it | Light | Round you | What's done |
|---|---|---|---|---|---|---|---|
| 1 | The river bank | 46 x 30, open sky | A strip of mud, a house of a root in the middle | Round cover, then a dash | Day | Reeds, shelters, river, a grey hump beyond | Get past four |
| 2 | Upper road | 26 x 4, 4 high | Sloping pipe | Down, watching your feet | Light from both ends | Glaze with a sandal in it | Two traps |
| 3 | Tapping room, and under it | 17 x 14, 7 high; then 6 x 6, 3.5 high | A bright room with a square hole; then a glowing box | Round it, below it, out by an arch | Full sun, then honey | Stools, chains, a frog | Lift a lid and go under it, to something that fell out |
| 4 | Top landing and the well | 13 x 8; the well 22 across, 28 high | Bottle | Out over the drop | Shafts from the roof | One pillar, one disc | Decide the floor |
| 5 | Skin loft | 20 x 12, 4 high | Low, cut in strips by hanging skins | Pushing through blind | Brown and dim | Skins, a sweating wall | Find what isn't a skin |
| 6 | Road, closed | 30 along the bend, 4 high | Curved pipe | Down, always bending right | Very little | Water behind the wood | Don't fall through it |
| 6b | The wormhole | 6 across, 7 high | Pot | Fall in, climb out | None | Small bones | Fight in the dark |
| 7 | Cup store | 17 x 11, 5 high | Maze of crooked lanes | Round corners | Gold spots, from old taps driven through to the well | Walls of clay cups | Find the bed. Come back, and choose which way they come from |
| 7b | Scraper passage | 8 x 3, 3 high | A throat with a drum in it | You can't, and later between blades | Almost none | Bone blades | See it early, stop it later |
| 8 | Scrapers' closet | 9 across, 10 high | Upright tube | Round a rim | A gold spot, high up | Pegged hides | Don't touch the water |
| 9 | The glass stretch | 25 along the bend, 4 high | Pipe with one clear wall | Down, past a window as long as a cart | The brightest road there is, gold, and whatever colour you've made the well | Something alive in the wall | Look. Nothing happens |
| 10 | The breach | 28 x 17 cavern, 17 high, 13 of drop | A strand 2 wide, curving down in the open | In runs, between swinging logs | Green daylight down a shaft, on falling water | River, wind | Cross it |
| 11 | Bottom of the well | 22 across, 5.5 high or more | Round, with a pillar | Round the pillar | Beer | Your own floor for a ceiling, a face below | Three leeches |
| 12 | Counts-the-Cups' den | 17 across, 6 high | Round, four posts | Circling | Red-brown, from a pot | Thousands of numbered cups | A duel with a clever old person |
| 13 | Pipe way | 3 x 8, then 14 long | Bent passage full of a jet | You can't, and then you can | None | Boiling water | Use what you just won |
| 14 | The cutters' gate | 9 x 3, 2.5 high | A low cellar with a door on to nothing | Along it, and out | Round the edges of the gate | Knives on hooks, an iron ring, a broken hook | See what this door is for |
| 15 | Tap-master's cell | 10 x 7, 3 high | Square, dry | Plain walking | From the well, by the doorway | Table, book, coat | Rest, read |
| 16 | Rendering hall | 15 x 10, 9 high | Tall vault, split down the middle by a trough | Round and round the trough | Dark, or lit from below in orange | Ladles, a tap on a pipe, one cord | Something that goes into the sap in front of you and comes out behind |
| 17 | The slide, and its foot | 14 metres, then 6 x 4 | Twisting chute into a cupboard | Down, on your back | None | Polished wood, a drain | Let the water out from below |
| 18 | Spring house and the spring | 6 x 15, then 6 x 11, 5 high | An L of black stone | Fast, and back | Dim red | Heat, roar, then none | Two crabs. Then hold a wheel you've let go of |
| 11 again | The boss's floor | 22 across | Changes three times | Changes three times | Orange, then sun | Ribs, kettles, slabs | Listens-Below |
| 20 | Behind the knot | 15 x 7, 10 high | A chimney with a worm standing in it | Round it, and into it | The worm's own light, beating | Chest, skin | The prize, and the way home |
| 21 | The ninth cup | 3 x 3, 2 high | Closet like the inside of a candlestick | Down a vine to a hanging boat, across a step, out up a shaft | From the well | Drips on drips | A secret |
| 22 | The cutters' cupboard | 5 x 1, 2 high | A slot in a wall | Out on a floor you've never used | From the well | Children's drawings | A secret |
| 23 | The river's bed | 26 x 14 | Deep water under a fall | Under water, and out up a wall | Green | The gatherers' lost boat | A secret, with teeth |

*What was redrawn when I read down the columns.* The road was three stretches of the same pipe with a trap in each. Now the first is closed, the second has a wall you see through and no trap at all, and the third has no walls. The den and the closet were square, and so was the hall. The cup store was a room with shelves. **In this version** the cutters' gate, the slide's foot, the cupboard and the river's bed are new, and the spring's mouth isn't a room of its own any more.

## 7. The rooms, in the order they're met

### 1. The river bank

**From where you start.** You come along the water to the west end, behind a bed of reeds taller than you are. Past them there's a strip of mud, and in the middle of it the end of the root, eleven metres high. Beyond it the root's back goes away through the reeds like an upturned boat, to a grey hump as wide as a barn, bristling with taps. Three shelters lean on it. Somebody's hammering, slowly, on wood. In the foot of the root there's a black split.

**Who.** Three spears and a bow, who's on the roof of the right-hand shelter, over everything. One spear walks between the fire and the reeds. *There's bedding for six.*

**What happens.** To an Argonian they say one thing before they start: "Go home. Somebody has died here." They say nothing to anybody else. All four at once kill a level 50 warrior in seconds in the open.

**Cover.** Two shelters and a stack of bark floats at the west end, and a boat keel up in the east. The reeds stop a look and no arrows. There's nothing for the last ten metres to the split, on purpose. The top of the root is out of reach of the spears, and in full view of the archer on the roof.

**How a first-timer dies.** They fight the first pair at the fire, where the bow can see. **What somebody who knows does.** They take the walker behind the reeds and wait for the second. Then they run for the split along the root's own wall. Inside, nobody follows: "Let the root have them." *Somebody who shoots at them from the split* gets one shot. They walk out of its sight, and wait at both sides of it.

**What you find.** A cup under a pulled tap by the split: five rings and a silver knife. Flakes of sap at the foot of the taps.

### 2. The upper road

**From the door.** A round pipe of dead wood going down, glazed brown-gold, with a basket, a ladle and a sandal in the glaze.

- **The hollow on the left.** Six metres across, with a jar of flakes against the far wall. When you're at the jar, voriplasm comes down off the roof behind you, between you and the road. *What there is to notice:* everywhere else has dust on the floor, and here it's clean. There's a wet shine on the roof.
- **The log.** Twenty metres on, a cord of root fibre as brown as the floor is stretched a hand above it. It lets go a log of ironwood hung in the roof: 237. *What there is to notice:* the glaze has a fresh scrape at shin height on both walls, two metres short of it, where somebody knelt to tie it.

**Cover.** None. It's a pipe. **Somebody who knows** steps over the cord, and leaves the hollow alone or throws fire at its roof from the door.

### 3. The tapping room, and under it

**From the door.** The brightest room in the place. Sun falls through the tap holes on a square pit, six metres across and four deep, with no rail. A clear sheet of sap fills it from wall to wall, near the bottom. **In the sheet there's something dark, as long as a person, curled up like a sleeping dog.** Three chains with bone handles hang on the north wall. The end of each handle is carved: a flame, a fish, an open mouth. A stair goes down in the corner.

**How it works.** It's the great well, small, and nobody says so. The stair goes down to a low door that opens *into* the pit. With the sheet on the bottom the door meets something hard. With water in the pit it's pushed back at you. The way on is an arch in the pit's far wall, two metres high, whose sill is below the sheet: the sheet lies across the bottom of it, and the water stands in it.

**The answer.** Red: the sheet clouds, melts and rises to the brim. Grey: it sets, level with the floor, and there's nothing dark in it now. No rag: the water goes, and the pit under the sheet is empty. Down the stair, through the door, under your own sheet, and out by the arch.

**And what you've done by it.** You're in a glowing box six metres square with a roof you made, and there's a leech in it with a cracked shell. There's nothing to get behind. The best place to fight it from is the doorway, where it has to come at you nose first. The arch is on the far side of it.

**It isn't a practice room.** The pit has no rail, and the sap in it kills in 2.6 seconds, exactly like the big one. **Wrong tries:** *Red, then no rag:* it goes down again with the water, and sets where it was. *Red, grey, and down to the door:* there's still water behind it, and it spits at you round the rubber.

### 4. The top landing and the well

**From the stair.** The best view in the dungeon. Twenty-two metres across, and light coming down it like the inside of a church. One thick pillar, all drips and skirts. Eighteen metres down, a disc of gold glass with things in it: a glint of bronze, three kettles, **three dark curled shapes.** Straight across, level with you, there's a ledge with a plain door. Three chains again, and the one with the mouth on it ends in the air. The rest of it is caught on a spur of the pillar, in the middle of nothing. A small door goes north. A stair goes down in the corner, to a gate with a flat bronze lock (room 14). By the ledge the wall is straight, in a slot as wide as a cart, and a vine hangs in it. There's a flat boat stuck in the sheet at the bottom of the slot. A beam sticks out over it, with an iron ring worn bright, and a coil of line. Halfway up the slot there's a dark round hole.

**First, the bridge.** Red three times and grey once, and there's a floor from ledge to ledge. The first time it melts, everything heavy in it falls out, and you hear it go, one splash after another. The boat stays on top. When it sets, you can't see down: there's eighteen metres of dark water under it.

**Wrong tries:** *Walking out while it's orange.* It kills you. *One red and one grey, and climbing down the vine:* you can stand on it at the first ring, and there's nothing in reach. The vine takes you back.

**Then the chain** (after room 5). From the ledge you can't reach it. From the sheet, when that's at the top, you can. Pull it: the drain opens **under the floor you're standing on.** It roars for three seconds. The light under the sheet goes deeper and deeper, the whole disc cracks once from end to end, and it holds. **And now you can see the bottom:** the kettles, the key, three dark shapes moving a little, and under all of it, in a floor as red as wine, a shape that's far too big. That's what "hard stays" means, and you learn it with your knees bent. The chain swings free as the pull ends, right back to the landing, and hangs there with the other two.

**Cover.** None on the sheet, and nothing attacks you there. It doesn't need to.

**The other times.** Every change to the well is made here, except one (room 17). The cutters' gate is one stair down, ten metres away. **The second time you need the chains, there's somebody at them:** the two zealots who weren't on the bank, a spear and a bow. They've come down because they heard their leader, when you opened the tap in the rendering hall and the whole root groaned. The bow sees the ledge, the vine and the hatch. The spear will pull the red chain while you're down in the well, if they see you there. You hear the links go first.

### 5. The skin loft

**From the door.** A low wide room with five rows of old sap-skins hung from wall to wall, down to knee height, brown and stiff. The north wall is all sap, with two long hollows in it. Their edges are wet, and there's nothing in them. A duct goes up behind that wall, and it had hot water in it for the first time in three years when you made the bridge.

**What happens.** Two leeches are lying along the floor behind the third and fifth rows, where the skins hide them. They come when you pass the third row, one from each side. *What there is to see:* a wet track goes from each hollow, under the skins. Anybody who crouches sees them.

**The key** hangs on a hook at the far end, over a bench. A gut line goes up from the hook, where a nail would be, to a beam loaded with stones. Take the key and it comes down on whoever's at the front of the bench: 237. Look up along the line, and take it from the end of the bench instead.

**Cover.** The skins stop a look, and a leech doesn't look. The bench stops one that throws itself. **What you find.** Small key A. A chest behind the bench, with four potions.

### 6. The road, first stretch (door 1, key A), and the wormhole

The road bends right and goes down. Across the bend the zealots have covered a hole with a skin of sap as thin as a plate, and thrown dust on it. It breaks. It's 6 metres to the bottom, and that wouldn't hurt, but they've set old bone taps there with the points up: 237. There's voriplasm in it as well, and no light at all. *What there is to see:* a ring of floor one shade paler than the rest. Jump it, or go along the wall. **Cover.** None. In the pit there are old pegs to climb out by, and they bring you up on the far side of the hole.

### 7. The second landing and the cup store

**From the landing.** A slit in the inner wall, a hand wide and three metres deep, with a pane at the end: the well, as it stands. To the north there's a steady, wet chopping.

**The store.** Clay cups by the thousand, stacked mouth down from floor to roof, with crooked lanes two metres wide between. The stacks hide you, and they hide everything else.

- **The bed.** In the west wall of cups, a few have no dust on them, and air comes through. Move them, and there's a hole behind with a mat in it and a child's wooden frog. It's the only bed inside.
- **The drum (7b).** The chopping is a drum of black wood that fills the scrapers' passage from wall to wall, set with bone blades. The river turns it. It kills. Its axle runs in an open bronze cup on this side, and the cup has a dark red rim. You can't stop it yet.
- **The hole in the north wall,** low down, as wide as a person, where the drum's water used to run off. It has the same dark red rim.
- **When you come back with the horn,** two leeches have smelt it. One's in the lane ahead of you. The other comes in by the hole in the north wall, a few seconds later, behind you. *What there is to notice:* cups ringing against each other, faintly, where nobody is. *Somebody who's understood the red rims* shuts the hole with one squeeze, and has one leech to fight instead of two.

**Cover.** Nothing but cover, at first. The second time it's what keeps you in.

### 8. The scrapers' closet

Behind the drum, once it's stopped. A round shaft of a room with hides pegged up the walls and a basin of still green water across nearly the whole floor. The key's on the bottom, in plain sight. It isn't water. It's the third voriplasm, lying flat, and it stands up when you come within two metres. *What there is to notice:* everything else in the root that's wet has a gleam on it, and this has none. There are small clean bones round the rim. **Cover.** None, and a rim one stride wide. **What you find.** The scrapers' key, flat and bronze. It fits the two flat bronze locks: the cutters' gate (14) and door 3.

### 9. The glass stretch

One wall is clear sap, half a metre deep, with a skin of red on the far side, and the light of the well behind it. It's the only bright piece of road, and it's whatever colour you've left the well. There's something in the wall: a rootworm, a young one three metres long, standing on its tail, as clear as water, with a light in it like a coal. If you wait ten seconds, the light beats, once.

**Nothing happens.** It never moves, and there's no trap. Most people will creep past with a weapon out. **The second time you come by, it has turned its head.** That's all. It's a rest, and it's where the player finds out that the things in the sap aren't dead, before they meet the one in the floor. A door on the same side has no handle. It's hot, and something roars behind it.

### 10. The breach

**From the first landing** (a window on the well, a low gate with a bar on this side, and a door to the east) the road goes on into a wind. Then the outer wall is gone. There's a cavern thirty metres wide, with a river falling into it down a shaft of green daylight, and deep water thirteen metres down. What's left of the floor is a strand two metres wide, curving down to the right for twelve metres. Two ironwood logs swing across it on long ropes, the second two seconds behind the first, every five seconds.

**What it asks.** To wait, and then run: 6 metres between the logs is 1.1 seconds, so if you go as the first one clears, you're past the second with nearly a second to spare. A log takes 237 and staggers you, and a stagger on a wet strand usually means the water. The fall does no harm, and what's in the water does: two leeches, and in water they're as quick as you are. Old taps in the cavern's wall bring you back up to the road, above the breach. *With the horn,* the beam that the second log swings from has a dark red rim round its pin. Stick it, and that log hangs still for good.

**The low gate.** Unbar it, and you're looking into the well from the first ring. With the well empty you can drop to the floor. With the sheet at this ring you can walk out (room 22).

**Cover.** None at all, right after the closed road. The first log swings against a dark wall, so you'll see the second before you see that one.

### 11. The bottom of the well, the first time

**The door.** Round, black, banded with bronze, at the end of the road. It opens *into* the well. With water in the well, drops squeeze out round the rim, hot or cold as the water is, and nothing moves it. With the sheet on the bottom, it meets something hard. **The answer** is to have the sheet up, at any ring, with the well empty. If you pulled the chain in room 4, you did that already without knowing what it was for. Beside it there's a cupboard door with no handle (room 17).

**From the door.** A round hall with your own floor for a roof, and the light coming through it like beer. In the middle there's the foot of the pillar, with a bronze spike in it. Three kettles have fallen here. Five ribs of root curve along the foot of the wall. A round bronze door in the east is hot to touch. In the north there's an opening stopped with dark red sap, with light behind it, and something very tall standing in the light. **Three bungs** stick out of the wall behind the ribs, as thick as a leg, each with a grey rag and a fish carved on its end. Pull one, and river water goes over the whole floor, up to your ankles, and runs away down the throat. It does nothing else, today. The bung swings shut by itself. Small key B lies on the floor with three dark curled shapes round it.

**What happens.** They stir when you touch the key, or come within two metres of one: all three. *What there is to notice:* the shells have split along the back.

**And under your feet.** The floor is boiled sap, as red as wine, and two metres down in it somebody four metres tall is lying on their side, with a hand stretched out towards the spike, and their eyes open.

**The spike.** Take hold of it, and it takes 100 health, and doesn't move. It screeches while you pull, like a nail coming out of wet wood.

**What the wall says about the floor.** The scorch marks like candle wax all come from the north-west, under the pipe from the rendering hall. Somebody poured it.

**Cover.** The pillar and three kettles. A leech is slow to go round either.

### 12. Counts-the-Cups (door 2, key B). The first miniboss

**From the door.** A round room, the warmest and driest in the root, with a fire under a black pot and four thick posts. Clay cups stand along the walls from the floor to as high as an arm can reach, each with a number in chalk. A few have a word as well. Near the door: "4,031. The big one is in it too now. It's quieter." The last is 4,106. There's a pan of blind fish, and one bed. Section 9 has the fight.

A gate of root bars drops behind you. Its lever is in the passage *outside*, so there's one way on, and it's past a jet of boiling water. **You can't get past them.** The horn is in their hand until they're beaten, it can't be stolen, and nothing else stops the jet.

**What you find.** The caulker's horn. The Last Share, a long flensing knife with a blade like a paring of the moon. Two cups of raw sap: a mouthful gives back 100 magicka and takes 40 health. There are more of them in the cell, in the hall and on the ribs in the well.

### 13. The pipe way, and the horn

**The jet.** A pipe has split. A flat sheet of boiling water crosses a passage three metres wide. It kills. There are three old dark red patches on the pipe already. **The answer** is the horn, from four metres off, on the split. *Wrong tries:* running through it, and a shield. Behind it the passage turns west and comes out at the door with no handle, in room 9. The gate's lever is ten seconds further on.

**The horn.** It's what a caulker uses to stop leaks: a curved horn lined with sap rubber, held in one hand and squeezed. It throws a gob of boiled sap 8 metres. Then it wants four seconds to warm the next. You'd call it a caulking horn, and every boatyard in Black Marsh has something like it, with pitch in it.

**One law, and you can see where it holds: new red sap sticks for good to old red sap.** To anything else it sticks for ten seconds, and then it dries, cracks and drops off. So the player learns to look for one colour. There are about thirty dark red places in the root, wherever the caulker ever mended anything: rims, seams, pins, the boat's edges, the walls behind it. They aren't marks for the horn. They're what a caulker leaves behind. Most of them hold something that doesn't need holding, and a gob there just stays.

| Job | Where | What it does |
|---|---|---|
| Stop a leak | The split pipe, 13 | The jet is gone |
| Stop what turns or swings | The drum's axle, 7b. The second log's pin, 10 | It stands still |
| Shut a hole | The hole in the cup store, 7 | Whatever would have come by it doesn't |
| **Leave something behind** | **The boat, at any of the three rings, 14** | **The boat stays there while the sheet goes on. This changes the well itself** |
| Hold what you have to let go of | The wheel on the spring's lid, 18 | The spring stays shut, and that changes the well for ever |
| Catch somebody | Any floor, anywhere, and nothing marks it. It lies there for ten seconds, a hand high and two metres wide | Whoever treads in it can't take a step for 4 seconds. They can still turn and hit. The very big ones, the Old Drinker and Listens-Below, get out in 3. Half as long each time it happens again within twenty seconds |
| Undo it | Anything the horn has stuck | Hit it hard, with a blade, an arrow or a spell, and it cracks off |

On a person or a beast it runs down to their feet, and does the same. On a chain, a lever, a chest or a door it lies for ten seconds and does nothing. **It stays good after the dungeon,** because it goes on catching feet, and because anywhere that boats are built there's red sap.

### 14. The cutters' gate

**From the stair.** A low cellar under the landing, with flensing knives on hooks. At the end there's a gate, as wide as a cart, with a flat bronze lock and a slit to look through. It opens on nothing: a drop down the slot, and the boat somewhere below or above. **Straight across the slot, six metres off, there's a doorway in the wall** at the same height. Between the two there's an iron hook in the slot's back wall, for a boat, broken off short. Round the stump the wall is dark red. There's another stump like it at the top ring and at the first.

You can come here from the start, and see all of that. The key's behind the drum. **With the gate open** there's a rope in it, down to the bottom: with the well empty and the sheet at the top it's the quick way to the round door. The gate opens towards the well, so water above its sill holds it shut, and so does molten sap at this ring.

**The puzzle, the first time.** The sheet's at the top, and you want it here, a ring lower. *Wrong try one:* the drain. It's hard, so it stays. *Wrong try two:* red once, and grey. The hot water stops at the first ring and never touches it. *Wrong try three:* red twice more, until it melts, and grey. Now it's back where it was. **The answer:** red three times, until it melts at the top. Then the drain, and it all goes down, molten, and sets on the bottom. Then red twice and grey once. It's the first time you have to *undo* the floor to move it. Seven pulls take about 24 seconds. Played at random from the chains it takes 60 tries to do it one time in twenty.

### 15. The tap-master's cell

**A rest.** A table with the tally book, a cot, and a coat of varnished scale on a stand, which halves what fire and heat do. The book says why the great key is where it is: "I've hung it where it takes two to fetch it, one at the chains and one on the hook. Counts-the-Cups would go in there and open the spring wider." There's no drawing. Rungs go up to a hatch in the landing, bolted on this side. **Cover.** Not needed. **Door 3** has a flat bronze lock.

### 16. The rendering hall. The second miniboss, and the hardest puzzle

**The first time.** A narrow vault, fifteen metres long and nine high, as dark as a cellar. A trough of clear sap runs down the middle, nine metres by four, with no rail and three metres of floor each side. A cord comes down from a beam in the roof and goes straight into the sap. **Something is in there, longer than the trough is wide, and as thick as a barrel, and the cord goes into its mouth.** The gatherers hung the great key in the sap, and it swallowed the lot. In the corner there's a round hole with a lid on it, locked. High on the end wall, level with the sill of the doorway you came by, a pipe comes in from the well. It has a tap on it. It's shut. *You know by now what comes out of sap when it melts.*

**Turn the tap.** The handle breaks off in your hand. Far down in the wood somebody groans, and it goes on for a long time. That's Listens-Below, in the floor of the well. And nothing happens to the trough, because what's in the well is cold.

**What the hall wants.** The pipe's at the second ring, so there has to be **hot water at the second ring.** But hot water at the second ring melts whatever sheet is there, and that sheet was your floor.

| What a sensible person tries | What it does |
|---|---|
| Red, from here | The sheet melts at the second ring, and goes up to the third. The trough's molten. The doorway's across six metres of boiling water, and the gate's held shut by it |
| Set the sheet at the top, drain, and red twice, so that the hot water stops short of it. Everything's right: the floor's out of the way, the hall's hot, the gate opens | **There's nothing to stand on.** You're looking across six metres of boiling water, and the boat's over your head, in the glass. *This is the good plan that fails at the very end* |
| Stick the boat at the second ring, drain, and go across it | You can. The hall's cold |
| Stick the boat, and red twice under the sheet where it lies | The sheet melts at the same ring as the boat. The gate's held shut by the sap |

**The answer.** You need somewhere to stand at the second ring that isn't the sheet.

1. With the sheet at the second ring, **stick the boat** to the red wall by its stump.
2. **Red.** The sheet goes up to the top, and leaves the boat behind.
3. **Grey.** It sets there, out of the way.
4. **Drain.** The boat hangs in the empty slot.
5. **Red, red.** Hot water comes up to the boat's keel, and stops six metres under the glass.
6. Down the stair, through the gate, into the boat, and across.

It's a gold ceiling, and black water, boiling, under your heels, and it all holds because you thought of it in the right order. **It's the ordinary day's work, done by one person.** They had a hook.

*Proof.* On the plan's own links it's eight moves, and there's no shorter one from any state. A program that does things at random near the chains, 120 of them, gets there one time in five hundred. With the sheet at the top it's twelve moves, and one time in fifteen hundred. **Somebody clever** sticks the boat before they ever go into the hall.

**When you come back,** the hall's lit orange from below, and the trough heaves. Section 9 has the Old Drinker. **The great key is inside it, so there's no having the key without beating it.** It opens the lid in the corner as well.

### 17. The slide and its foot

A round hole, polished by sleds. It drops you in a cupboard behind the round door, on your back. There's a fourth chain here, with a mouth carved on it: the same drain, worked from below, for whoever had to clean the floor. **So you never go back up.** One pull, and the well's empty, with the sheet at the top, and the door's in front of you.

### 18. The spring house (the great key)

**From the door.** Black stone, heat, and a red glow from round the corner. Two boulders, dark red and as broad as a door.

**The sap-crabs** are the boulders. They get up when you're between them. *What there is to notice:* there's a clean arc on the floor in front of each one, where claws have swept. The room's six metres wide, and a crab goes sideways, so it's across it before you are. The corner is the only cover, and it's what lets you get to a flank.

**The spring** comes up in a stone basin round the corner, and all round its lip boiled sap hangs in long soft drips. It's the only place where you see it run. **A bronze lid** stands over it on a screw, with a wheel. Turn the wheel, and the lid comes down, and the roar drops to a growl. Let go, and the spring throws it up again in one second. The pawl that held it is broken, and there's a dark red rim on the axle.

**The answer.** The horn, while you still have hold of the wheel. It's in your other hand, and it has to be warm: four seconds since the last gob. *Wrong tries:* letting go first, and then the horn. The axle's spinning and it throws the gob off. Using the horn on the lid itself: it's too hot, and it runs.

**The trap.** One flagstone in front of the wheel sits a finger's width low. Tread on it, and a spout throws boiling water across the room: 237. *What there is to notice:* a tide mark on the wall beside it, at the height of your chest. The gatherers made it, to keep Counts-the-Cups away from the wheel. In a fight with two crabs, it's under somebody's feet sooner or later, and it does the same to them.

**What you've done.** **The roar stops, and you can hear your own feet since you came through the wood.** Then something cracks a long way down, towards the well. You have eight seconds before the pipes in here burst. It's twelve metres to the bronze door, and the low flagstone is on the way. The heat has nowhere to go but up, under the red floor of the well, where somebody's lying. From now on the red chain does nothing, and nothing needs it to. *It says so on the wheel:* an old hand has cut a fish and a line through it, and under it, "for good". The secrets that need hot water are lost from here on.

### 20. Behind the knot

Section 10.

### 21. The ninth cup, a secret

**The puzzle.** The dark hole halfway up the slot is at nine and a half metres. The rings are at six and twelve. *No floor you can ever set comes level with it,* and its lip leans out, so most people will decide that it isn't for them. The lip is worn, as wide as a boat.

**What passes it?** The sheet, when it goes down molten, with the boat on it. And it can't stop there. **But the boat can.** On the beam at the top there's the worn ring and the coil of line, and the line's eight and a half metres long. So: bring the sheet to the top, where the boat lies against the ledge. **Tie the boat.** Melt the sheet, and pull the drain. The sheet goes down past the hole and takes the boat with it, until the line goes tight with a crack like a whip. The sheet goes on down without it. The boat hangs there, turning a little, and then it's still, in front of the hole. Climb down the vine beside it, step in, and step across.

**Wrong tries:** *Tying it when it's at another ring:* the line doesn't reach. *Tying it and draining while the sheet's hard:* nothing goes down. *Sticking it with the horn:* there's no red on the wall there. *Tying it, and then raising the sheet from the bottom:* the sheet picks it up at the second ring, and it floats again.

**It comes before the horn,** for anybody who sees it. So it's also the hint for the hardest puzzle: the boat can be somewhere that the sheet isn't.

**What you find.** The gatherers' own shrine: nine cups with names, and a ring of clear amber that halves what fire and heat do. Rungs go up to a hatch in the floor of the landing, bolted on this side.

### 22. The cutters' cupboard, a secret

**The puzzle.** Nothing in the dungeon ever needs the sheet at the first ring. Somebody who's noticed that will ask what it's for. Across the well from the low gate, on the north side, there's a dark slot in the wall at the first ring, and you can see it from the gate. **The answer:** the sheet hard at the first ring, and out by the low gate, or down the vine. **What you find.** Where the children sat while the cutting was done. Drawings of frogs, of a worm with people in it, of a tall person with their hand on a wall. And **the Small Share,** a boning knife no longer than a hand: anybody who's held fast takes twice as much from it. It's made for the horn.

### 23. The river's bed, a secret

Deep water under the breach, with the fall coming down in the light at one end. There's a boat on the bottom there, broken in half, with a chest in it. **What's in the way:** the two leeches, in water, where they're fast. The horn doesn't work under water. *What there is to notice:* from the strand, when the sun's on the fall, something square and bronze flashes. **What you find.** What the gatherers were taking to sell on the last day. Forty skins of sap, all spoilt, 600 in silver, and **the loader's belt:** you can't be staggered while you're standing still.

## 8. The answers, in one place

1. **Room 3:** red, grey, drain, down the stair.
2. **The bridge:** red three times, grey.
3. **Key A,** in the loft. On the way back, the chain on the pillar. Now the well's empty, with the sheet at the top.
4. **Door 1,** the road, the breach, the round door.
5. **Key B,** off the bottom. **Door 2,** the den, the horn.
6. The pipe. The road up. The drum, and **the scrapers' key.**
7. **The sheet to the second ring:** red three times, drain, red twice, grey. The cutters' gate, over the sheet, the cell, **door 3,** the hall, the tap. Up the rungs. The two at the chains.
8. **Two floors and a boat:** stick the boat, red, grey, drain, red, red. The gate, the boat, the hall, the Old Drinker, **the great key,** the slide.
9. Drain, from the slide's foot. The round door, the bronze door, the crabs, the wheel and the horn.
10. Listens-Below.

Each key has its own lock. Two that fitted either door was how somebody who'd climbed could spend the wrong one and be stuck.

**It can't be left unfinishable.** The sheet can always be melted and moved, until the spring is shut. After that nothing needs it moved, because the only way to the spring is with the sheet up and the well empty. The boat can always be knocked loose, and if it ends up under the sheet, it comes up through it the next time that it melts. The plan checker has played all of it, in 95,709 states, and again with every climb, in 485,768. It finds no fault, and none of the acts it calls needed can be left out.

## 9. The bosses

**None of the three can be skipped.** Nobody creeps past them, talks them round or runs through. Counts-the-Cups has the horn in their hand. The Old Drinker has the great key in its belly. Behind Listens-Below there's a plug that only opens with what runs out of them when they're beaten, and the prize and the way out are behind it. What you've found and understood makes each fight easier, and that's all it does.

**How the openings were counted.** Each is given in seconds, from the end of the blow to when they can hurt you again. Take off half a second to a second to get there. Then I've used a blow every 0.8 seconds for the warrior, 1.7 for a drawn bow and 1.3 for a spell. Those three figures are guesses, and nobody has timed them. They agree with [danger](../../../../../docs/design/danger.md), which allows a blow every 5 seconds or so over a whole boss fight, if an opening comes about every 12 seconds. The three figures in the last column are the warrior, the archer and the mage.

### Counts-the-Cups, the first miniboss

**Who.** The last gatherer. Old, thin as a rake, with a tongue gone gold for good. They keep the hot spring running because they won't believe that the root's dead. "It's only sleeping. You'll wake it." They count aloud while they fight. You came in as four thousand, one hundred and seven.

**What you have to work out.** The black pot in the middle of the room is what keeps their horn full. **1,200 health:** 18, 9 or 14 blows. **The room:** round, 17 metres, four thick posts.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| The left arm comes up with the horn in it, and it gurgles for a second | **Squirts,** 8 metres. It lies on the floor for ten seconds, and if you're in it you can't take a step for 4. They come in at once behind it | Keep moving across, or have a post between. If it hits, turn and face them with your guard up | A post stops it. **They can tread in it too:** get it between you | 2 s, or 4 s if they tread in it | 1, 1, 1, or 4, 2, 2 |
| Both feet set, the blade low and behind them | **Flenses,** a heavy cut from the knee to the neck, 150 | Past them on the left, or back. A shield, if you've the breath for it | | 3 s | 3, 1, 2 |
| Two or three quick cuts | 60 each | A shield, a parry, or step out after the first | | 1.5 s | 1, 0, 1 |
| Blood on their chest | **Kneels, and drinks** a mouthful from a cup, 150 health back. Three times, no more | Hit them while they drink. It breaks it off | | 3 s | 3, 1, 2 |

**The pot.** Strike it, and it goes over. They've no more squirts for the rest of the fight. The hot sap covers three metres of floor round it for ten seconds. *But* then they fight with the knife alone, faster, and without the pauses. So it isn't simply better. **How many openings.** Eight or nine for everybody, and about a minute. **Cover.** The four posts. They stop the horn, and they last. **At the end:** "I poured it. They were asleep. They didn't feel it." If you haven't been to the bottom, you don't know yet who that was.

### The Old Drinker, the second miniboss

**What.** The largest of the leeches, 4.8 metres long. It came in down the pipe when it was as long as a finger, drank from the trough, grew, and was set in it. It could never get out by the stair.

**What you have to work out.** The trough isn't in its way. It's its way. **1,200 health:** 18, 9 or 14 blows. **The room:** a ring of floor round nine metres by four of molten sap, three metres wide on the long sides and three or four at the ends. It lies on one side, and fills it. It only comes out when somebody's in the hall and the trough's molten, so you're always there to see it.

| What you see | What it does | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| The front third lifts and draws back | **Bites and drinks,** 150, and gets as much back | Step out of the strip, round the corner of the trough | It has to come right round to follow | 3 s | 3, 1, 2 |
| The head swings out | **Slashes** to that side, 100 | You can't get past on the inside: that's the sap. Go when the head's towards the wall | The strip is as wide as the slash | 2 s | 2, 1, 1 |
| Bunches along its whole length | **Throws itself** down the strip, 150, and you stagger. Beside the sap, a stagger can be the end | Be at a corner before it does | At a corner it goes straight on, and lies there | 4 s | 4, 2, 2 |
| **It pours itself over the edge into the sap, and it's gone.** The sap's still. Then a hump runs along under the surface, towards one side | **Comes out** on that side, all of it at once, and throws sap 3 metres in front of it: 150 | Be on the *other* long side when it lands. The hump tells you which one it's chosen, a second before | You have a second to get round an end, and it's 5 metres. Or stay, a stride behind where the head will come | 4 s, along its flank | 4, 2, 2 |
| *At half health* | **Two smaller ones** come up out of the trough, one at each end, 410 health each. You saw them in there, curled up beside it | Now the ends aren't free | They're at the corners, where you were safe | | |

**With the horn.** The floor's three metres wide, so a gob covers it. It can't take a step out of it for 3 seconds. It can still turn its head. If it's in the way of a hump, it's stuck as it lands. **How many openings.** Seven or eight for a warrior, seven for an archer, eight for a mage. **Wherever it falls, the key's on the south side,** in a pool of what it had drunk: it brings it all up as it dies. Even if the body goes into the sap.

**Cover.** Only the trough, and the trough also kills you. No post and no bench, on purpose, after the den. **From the stair,** an archer or a mage can see one end of the south side. It takes two hits from there, goes into the sap, and stays under till they come down. If they leave altogether it goes back in, and has its health again.

### Listens-Below, the boss

**Who.** The leader of the zealots. A living person with a mind, who came down to pull out the First Tap and let the root be dead, and couldn't. They drank the last of its sap to hear it, and it made a behemoth of them. They're near four metres tall, with scales gone grey like bark, gold light in the cracks between, and a face that's still a person's. They came in by a door two metres wide, and grew after that. They'll never leave by it. They call themselves by name. "Quiet. Listens-Below is listening."

**What you have to work out.** The floor, and then the ear. The floor has been yours to change all this time, and now it's under both of you. Then everything's still, and what matters is who's making the noise. **5,700 health** in three parts of 1,900: 28, 14 or 22 blows each.

**The body.** The Argonian behemoth of King of the Murkmire (`ArgonianBehemothRace`, 4.2 by 5.3 by 3.8 metres, on the werewolf's skeleton). [Its measured attacks](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md) are a swipe with either hand, straight or at 45 degrees to either side; a power swipe with either; a backhand; both hands together, standing, running or sprinting; a sprinting blow with either hand that knocks down; and a howl that bursts. **Every attack below is one of those,** and between them it stands, walks, runs, staggers or goes down, and nothing else. The spit is a spell let go at the howl.

**The room.** The round hall, 22 metres across: more than four times their length. **The roof** is your own sheet at the top or the second ring, twelve metres up or more. If you left it at the first ring, the heat has cracked it by the time you come in, and it's lying about in four pieces: a giant needs more than six metres over its head.

**What covers what.** Measured on the squares: wherever they stand, the pillar hides about a fifth of the floor, and a kettle or a slab hides one person who's right behind it.

**One rule for everything that breaks.** Whatever isn't the pillar stops a spit, never a hand. It lasts until they walk or run into it. Then it's gone, and they stagger.

**Everything upright.** The pillar's skirts begin at three metres, and nobody can hold on to them. The ribs are a step high. The slot's polished, and the low gate and the cutters' gate have both swung shut: when the pipes burst, the hot breath coming up the well does what water would. The cutters' gate has cut its rope. The chain's at the top. The vine has gone up. **So nobody can hang on anything.**

**How they come in.** You shut the spring. Twelve metres back, the bronze door has swung to, and you push it open. The floor to the north is split from wall to wall, with orange light in the crack. **They're standing by the pillar with their back to you.** You have as long as you like. When you hit them, or come within six metres, they turn round. The bronze door has shut behind you, and hot sap has run down the round one and set.

**Stage one: the hard floor.** Three kettles, and each is good once.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| One shoulder drops | **Swipes,** 100, straight or to the side | Past the other arm | The pillar: they have to come round | 1.5 s | 1, 0, 1 |
| Up on their hind legs with both arms over their head | **Both hands down,** 150, and you stagger | *Forward,* past the hip. Straight back is the worst | | 3 s | 3, 1, 2 |
| Down on their knuckles, and then they're coming | **Runs** at you, 150, and knocks you flat | Sideways, late | **A kettle in the way: they go through it, stop, and stagger** | 2.5 s, or 4.5 s with a kettle | 2, 1, 1, or 4, 2, 3 |
| The throat swells, and gold light runs up it | **Spits,** 100, up to 12 metres | Behind anything | The pillar, or a kettle | 2.5 s | 2, 1, 1 |

About ten openings, for all three. Three of them can be kettles, if you choose where to stand and don't let them blunder into one first. A kettle that's been run through lies there flat.

**Then the floor goes.** They drop to their hands and howl. The spring's own heat has come up under it, and that's the one thing that melts red sap. The floor clouds, turns orange and glows. The kettles sink to their rims. It takes six seconds, and nobody can hurt anybody. "There. It's warm. It was warm like this."

**Stage two: the molten floor.** Five ribs of root to stand on, two metres wide. Going round, the gaps are 3 to 3.2 metres. In the north there's no rib, and it's 11 metres across. So the row has two ends, **and the end rib is a place to be caught.** It's meant. They wade in the sap as if it were a river, and they don't run.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| A shoulder drops | **Swipes** at whoever's on the rib, 100 | Along the rib, past the other arm | | 1.5 s | 1, 0, 1 |
| Both arms up | **Both hands** on the rib, 150 | The next rib, as they come down | The gap: you jump it, they have to turn | 3 s, less the jump back | 2, 1, 2 |
| They howl at the sap | **The sap leaps up** all round them for 6 metres, 150 | Get 6 metres away, which is two ribs, or have the pillar between | The pillar | 3 s, and they're far off | 0, 1, 2 |
| The throat swells | **Spits,** 100, and where it lands burns for eight seconds | To the side, and not to the end of the row | It takes that rib from you | 2.5 s | 1, 1, 1 |
| **You pull a bung,** as in the first visit | River water goes over the whole floor and sets it for 6.5 seconds. **If they're standing on it, it has them by the shins for 5** | Run across it, and hit them | Three bungs, once each, each behind a rib | 5 s, less up to 2 to get there | 4, 3, 4 |
| **You throw the horn at the hard floor, while it's hard** | They walk into it, and it's set round them when the floor melts again: 3 seconds more | | It's the same red sap | 3 s | 3, 2, 2 |

Two ways are open, and they can be mixed. Three bungs are about half of the stage. The rest is six or seven ordinary openings, from the ribs. **The mistake everybody makes** is to pull a bung when they need the floor to run on, while the giant's at the far side.

**Then the light goes out of them.** The roar in the walls stops: the spring has found another way out. They rear up and howl. What's left of your sheet comes down in four slabs that stand on edge, and there's daylight right down to the floor. The floor goes hard, with the rims of the three kettles sticking out of it. **The gold goes out of their eyes, and they were seeing by it.** Eight seconds. "Dark. Quiet now. Listens-Below will listen."

**Stage three: the ear.** They're blind. They stand quite still, and go to whatever they hear, and hit it. *So you win it by being quiet, after an hour in which you never had to be.*

| What makes a noise | How far they hear it |
|---|---|
| Creeping, or standing | Not at all |
| Walking | 5 metres |
| Running, a blow that lands, a bowstring, a spell | Everywhere |
| **Broken sap** under anybody's foot: it lies round each slab, and glitters | Everywhere |
| **The rim of a kettle, struck** with a blade, an arrow, a spell or the horn's gob | Everywhere, and it rings for four seconds, over anything else |

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| Their back to you, quite still | **Listen.** They turn to the last noise, and come at it in two seconds, at a walk | Get within reach, creeping. Hit twice, and creep off sideways | | 2 s | 2, 1, 1 |
| A shoulder drops, a long way | **A power swipe,** 150, at the place the noise came from | Not to be there | | 2.5 s | 2, 1, 1 |
| The arm comes back the way it went | **A backhand,** 100, at whoever's hit them from behind | Two blows, never three | It takes people who learnt the first two stages too well | 1.5 s | 1, 0, 1 |
| A slab between them and the noise | They walk into it, it breaks, and they stagger | Make the noise on the far side of one | Four slabs | 4 s | 4, 2, 3 |
| **A kettle ringing** | **Both hands,** 150, on the kettle, over and over till it's quiet | Be behind them | Three rims, once each | 4.5 s | 4, 2, 3 |
| The horn's gob on the way to it | They tread in it, and can't take a step for 3 seconds | Lay it first, without a sound, and then make the noise | | 3 s | 3, 2, 2 |

**An archer** shoots, and moves: every arrow says where it came from. But an arrow into a kettle across the room is the best thing in the stage. **A mage** is the same, and has two cups of sap on the ribs. **Somebody who's loud and heavy** stands behind a slab, and shouts.

**What a clever player does here.** While the slabs are coming down they say, "Pull it out. Listens-Below could not." Any time in this stage, take hold of the First Tap and hold on for three seconds. **It screeches,** and they can hear it everywhere. So they have to be stuck, or busy with a kettle. It takes 100 health. It comes. The last of the gold goes out of them, they go down on their knuckles for four seconds, and for the rest of the fight there's no backhand: you can stay behind them. **They still have to be beaten.** The sap in them fights on, whatever they'd like.

**It ends** after ten or eleven openings, or about eight with the Tap out. They fall where they are. "There. There. Now it's finished." They were alive until then. Nothing gets up. **Then the gold runs out of them.** It's the last living sap in the root, and it's been lying over the spring with them, and it's as hot as the spring. It goes along the old gutters in the floor, all of them, to the lowest place: the foot of the red plug in the north. The plug goes soft, and runs.

**Where somebody could stand and shoot.** Both doors are shut. The opening in the north stays plugged until it's over. On a rib you can shoot as much as you like, until they spit on it. In the third stage there's nowhere they can't walk to. There's nothing else.

**With everything somebody could be carrying.**

| If they have | What it does here |
|---|---|
| The horn | It holds them for 3 seconds, then 1.5, then almost nothing, until twenty seconds have gone by. It's worth four or five openings in the whole fight |
| The amber ring, the varnished coat, a potion of the flakes | Together they reach the game's own limit on resistance, so the floor takes 3 or 4 a second in stage two. They can stand in it. They still go at half speed and can't sprint, so the hands catch them. It's the reward for finding all three |
| The Small Share | Twice as much from it while they're held. It's short, so you have to be right against them |
| The loader's belt | A blow doesn't stagger you while you stand still. Useful with the Tap |
| Something summoned | In stage two it burns, unless it's on a rib. In stage three it's a noise that walks about, and it's worth having |
| A spell or potion that muffles your feet, or makes you unseen | Unseen does nothing in stage three, because they're blind. Muffled feet let you walk, and even run. Blows and broken sap are still heard. It makes the stage easier, as a purse of silver spent on it should |
| A shout that throws a voice | It's a kettle that you can use as often as the shout comes back. The slowest shouts give you two in the stage. All right |
| A shout or spell that slows time | Longer openings. All right |
| Frost | It doesn't set the floor. Only the river does, and you're not carrying one. It says so: the ice goes at once |
| Fire | Takes half on somebody who's been in this for three years |
| A shout that pushes, something that paralyses | They stagger once in each stage. They don't fall |
| Climbing | Nothing to hold on to, above |
| A very strong first blow | Each stage has its own health, and nothing carries over |

**If the game is saved and loaded** in any stage, the stage, their health, the floor, the kettles, the bungs, the slabs and the Tap come back as they were. In one of the changes, it comes back at the start of the stage that follows.

## 10. The end, and the way out

The red plug in the north has run away down the gutters. **The hollow** behind it is a chimney ten metres high, and a rootworm is standing in it: nearly nine metres of it, as clear as glass. There's no daylight here. All the light is its own, beating slowly, from its foot to its head. It was set here for three years, and everything in it is slow. You've seen a small one, and the light in it. The opening is five metres wide, and the last of the red sap is still dripping from its top.

**The prize.** The gatherers' chest: 900 pieces of silver in rolls, with nine names inside the lid and a share beside each, and three potions. Over it, **the last sap-skin,** as warm as a hand. The First Tap, which comes away now as if it had been greased, if you haven't pulled it already. *The skin is a choice.* Jaxuul-Em, Heeshu or the apprentice Veexa-Oon, the sap-gatherers at Helstrom, will take it, and that's the hook in our records. Or you can drink it, and you've seen what that did to somebody. (I'd give it a strong blessing for an hour, and it would close the hook. New, for the owner to say.)

**The way out.** Put a hand on the worm. It's dark. You hear forty slow heartbeats, and roots going past. Then you're on your back in the river mud at the old loading place, in the sun. If any of the zealots are left, they're twenty metres off, and they've put their spears down. They heard it stop. Its bore leaves the top of the chimney, two and a half metres wide, turns under the bank and comes up at the landing, and it's gone when you look. Listens-Below could never fit it. If you want to walk, the sap on the round door has cracked, and the road's still there.

**It isn't a lever and a gate.** None of the other designs in the list ends in an animal.

## 11. Every trap, and what gives it away

All of it to the band's own figure. A trap that's just for show isn't here.

| Room | Trap | Harm | Who made it | What there is to notice |
|---|---|---|---|---|
| 2 | Voriplasm behind you at the jar | A fight, with no way out | Nobody | A clean floor in a dusty place. A wet shine on the roof |
| 2 | Log on a cord | 237 | The zealots | A scrape in the glaze at shin height, two metres before it |
| 3 | What sinks out of the sheet | A fight in a box | Nobody | You can see it in the sap |
| 5 | Two leeches behind the skins | A fight, from both sides | Nobody | Wet tracks from the hollows |
| 5 | Loaded beam over the key | 237 | The gatherers, against thieves | A gut line where there'd be a nail |
| 6 | False floor over old taps | 237, then a fight in the dark | The zealots | A ring one shade paler |
| 7 | Leeches, one ahead, one behind | A fight | Nobody | Cups ringing where there's nobody. A hole with a red rim |
| 7b | The drum | Kills | The gatherers | It's the noise in the room |
| 8 | The water that isn't | A fight | Nobody | No gleam |
| 10 | Two logs | 237 each, and the water, with two leeches in it | The zealots | One's seen before the other. Wait |
| 11 | Three shapes round a key | A fight with three | Nobody | The shells have split |
| 11 | The First Tap | 100 | Whoever drove it | Hand-shaped stains |
| 13 | The jet | Kills | Nobody. It's a split pipe | It's in plain sight |
| 4, later | Two at the chains, and the floor moved from under you | Kills | The zealots | The links rattle first |
| 16 | The Old Drinker | A fight | You | You saw it in the trough |
| 18 | Two boulders | A fight, between them | Nobody | Swept arcs on the floor |
| 18 | Low flagstone, boiling spout | 237 | The gatherers, against one of their own | A tide mark at chest height |
| 18 | The pipes burst | Kills | You | It goes quiet |

**Cover, for the whole place.** You start with plenty, on the bank, and lose all of it in the last ten metres. The road has none, anywhere. The loft and the cup store look like cover and aren't. The den gives you four honest posts, and the hall after it gives you none. Then the boss's room has some that's good once, then only height, then only silence.

**Every surprise: what sets it off, where the thing is then, and where you are.**

| Surprise | Set off by | Where the thing is | Where you are | Can you see it happen? |
|---|---|---|---|---|
| Leech in the pit, 3 | The sheet melting | Taken out of the sheet, put on the pit's floor | At the chains, with an orange sheet between | No, and that's the point |
| Three at the bottom, 11 | The first melt | The same, eighteen metres down | On the landing | No. You hear them fall |
| Two in the loft, 5 | Hot water at the top ring, for the first time. They attack when you pass row three | Behind rows three and five | On the landing, then between them | No |
| Two in the store, 7 | Leaving the den with the horn. They attack when you're in the lane | One in the lane. One in the water race, behind the hole | In the den, then in the lane | No |
| Two zealots at the chains, 4 | Opening the tap in the hall | On the landing | In the hall, or on the stair up | No. You hear them on the road |
| The Old Drinker, 16 | **You're in the hall, and the trough's molten.** Both. If you melt it from the chains, it's still in there when you come | It heaves up out of the trough | At the hall's west end | Yes, all of it |
| Two smaller ones, 16 | It's at half health | They come up at the trough's two ends | Fighting it | Yes |
| Voriplasm, 2 | You reach the jar | Falls from the roof by the door | At the far wall, with your back to it | You hear it |
| Two crabs, 18 | You're past the first one | Where they've been all the time | Between them | Yes |
| Listens-Below | The spring shut for good | Standing at the pillar | In the spring house, behind a shut door | No |

**Every big thing, and how it got there.**

| What | Its way | Does it fit? |
|---|---|---|
| The leeches, the crabs | Came in with the river water, down a pipe as wide as a hand, when they were small. They grew here | The three at the bottom never leave it. The two in the store come from the river side, through the drum's water race, which is a metre wide. The two in the lower river live in it. The crabs can't leave |
| The Old Drinker | The same, by the pipe to the trough | It can't leave |
| Listens-Below | In by a door 2 metres wide, as an ordinary Argonian | They can't leave, and they know it |
| The rootworm | Its own bore, 2.5 metres wide | Yes |
| The kettles | 1.6 metres across, let down the well on ropes from the landing, and lost in the sap | Yes. There are rope grooves in the ledge |
| The boat | Built here. 5.4 by 1.8, and it only ever goes up and down in the slot | The slot is 6 metres wide and 2 deep, and it's straight from the top landing to three metres above the floor |
| The wheel and the lid over the spring | In pieces, by the round door and the bronze one | The largest piece is 1.8 metres across |

## 12. The times

At the game's own speeds: a walk is 1.1 metres a second, a run 5.3, a sprint 7.1.

| What | Metres | Seconds | To spare |
|---|---|---|---|
| Between the two logs | 5.7 | 1.1 at a run | 0.9 |
| From the spring to the bronze door | 12 | 2.3 at a run, plus a step round the flagstone | 5 |
| Letting go of the wheel, and the horn | | The lid's up after 1.0 | You can press the horn while you're still holding |
| Round the end of the trough, when you see the hump | 5 | 0.9 at a run | 0.1, or stay and be behind its head |
| Across the hardened floor, from a rib to them | Up to 12 | 2.3 | 4.2 before it's molten again |
| From the round door up to the chains | About 100 | 25, with the logs | Only before the horn. After that there's the slide's foot |
| All seven pulls of the first hard puzzle | | 24 | |
| The last four pulls of the hardest | | 13 | |

**The road, and how often you walk it.** Down the whole of it once. Then up from the den to the cup store and the landing, once, with the leeches in it. That's all. The hardest puzzle ends with a slide to the round door, and the last change of the well is made from there.

It hasn't been played out on the squares since it was changed. I'd guess an hour and a half to two hours for somebody new to it, and it'll be timed in the playable version.

## 13. Can we build it?

**In short: yes, after eight trials, and with nothing that needs a plugin of our own.** The well is one thing at the heart of it, made of parts that Skyrim uses in Nchardak. The player never stands on anything while it moves. Nobody but the player ever walks on the sheet. Every other odd thing is something switched on in the place of something else, nearly always while a wall, a door or an orange sheet is in the way. **None of it has been tried by us yet.** The reader who asked "can it be built?" counted a longer bill than mine, and the bill below is that one, with what this version adds.

**Four things are "made of known parts",** where the guide allows one or two: the well, holding somebody still, things that break when they're walked into, and the boss's stages. Each has a plainer version that would still be a good dungeon. The other bosses and any second dungeon like this would use the last three.

Where I write *measured*, it's in [what's in Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md). *Moving* is [how things move](../../../../../docs/research/skyrim/moving-things.md). *Beasts* is `skyrim-measured-beasts.jsonl`.

### Before anything else: a lever that works something in its own room

Nearly everything here is a chain that changes something in the same room. Our own quest form refuses exactly that (`tools/questform/rules.py`, 1084), and our place builder writes no link from a lever to what it works (*moving*, lines 73 to 77). It's a job on our tools. Every dungeon with a lever needs it, and nothing here can be tried without it.

### The well and the sap

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| **The sheet goes up and down while they watch from the landing** | A disc with an orange look and no floor in it is moved by a script between four fixed heights, as Nchardak's water is (`DLC2dunNchardakWaterPlane.psc`; *moving*, section 5). A round sheet of water, 22 metres across, moves under it. Skyrim's own is a square of 14.6 metres, and nobody has moved a round one of ours. The disc is wider than the necks, so its edge goes through solid wood on the way, and nobody sees that. The slot's part of the disc goes with it | **Made of known parts** | The disc fades out at one ring and fades in at the next, with the surge of water between |
| **It melts and sets** | A plain fade of the whole disc from one look to the other, in two seconds. Not "from the wall inward": that would need a model that changes by itself, and none of our tools makes one | Skyrim does it | |
| **It's a floor, and then it isn't** | Four clear discs with real floors stand at the four rings, all switched off but one. The floor's there before anybody can reach it | Skyrim does it. To be tried with ours | |
| **The orange light travels with it** | A set of lights at each ring, switched. No more than can reach one spot | Skyrim does it | |
| **It kills** | The script asks twice a second where the player is, whether the sheet's moving or not. If they're in the well and within a metre and a half above it, they're harmed, and after 2.6 seconds they're dead. A box of harm that's switched on round somebody who's already in it can't be trusted | Known | |
| **What it looks like:** a clear sheet, over black water, over a clear floor with somebody in it, seen through a pane | **This is what I'd worry about most.** In these games the nearest see-through thing can hide the ones behind it. So: river glass in the windows is nearly opaque, and shows colour and no shapes. Water's black. The red floor has a solid model of the giant's outline right under its surface | To be tried first of all | Never more than one clear thing in front of another. Clear sheet over black water, and over a floor that's painted |
| **It's how you left it** | The numbers are kept in a quest, and the dungeon is marked as one that never resets. Otherwise doors and creatures would go back after ten days and the sheet wouldn't. When a game's loaded everything's put at its height at once. Saving is never forbidden | Skyrim does it. To be tried in the middle of a change | |
| **The third chain** | It hangs from the landing's beam, and its lower end is caught on a skirt of the pillar, a stride away from it. That's one model. When it's pulled it's switched off and one that hangs at the landing is switched on, with a swing | Known | |
| **The trough, and room 3's pit** | The same discs, smaller. The trough's look follows the well's numbers and the tap's | The same | |
| **Day and night in the well** | Skyrim's insides don't know the hour. A small script reads it and switches two sets of lights | Known | Always day |
| **Doors that won't open** | A door that asks the well's numbers, and says why it won't | Known | |
| **The vine that draws itself up** | Switched off as the sheet melts, on when it's set. It's a "use it, and you're at the other end" rope | Known | |
| **The boat at a ring, or at the end of its line** | Seven boats that never move: one lying in the clear disc at each ring, one stuck to the wall at each of the three upper rings, one on its line at 9.5. One's switched on. While the sheet's moving it hides behind the orange glow and the splash. **So you always stand on something that has never moved** | Known | |

**Where people can walk.** Nobody but the player ever goes on the sheet. The leeches from the loft stop at the ledge, and you can shoot them from the sheet in safety. That's harmless, and an archer will like it. Something summoned that's standing on the sheet when it melts is lost.

**There are no companions in our game,** so nothing here waits for one.

### Creatures

| What | How it's done | How sure | The plainer version |
|---|---|---|---|
| **A leech in a rind, which stirs** | Dawnguard's creatures frozen in ice (*measured*: `DLC1CharusFrozenInIcePose01`, `dlc1_bf_icechunkscript`). A still pose of the leech in two sizes, a rind that breaks, and the real one switched on in its place | Skyrim does it. Ours to be tried | Awake when you get there |
| **The leeches fight** | Giant Leeches, which we have, 1.8 to 4.8 metres. *Measured:* a draining bite, a slash either way, a power rush that staggers. Their reach has to be set for each size: 1.1 metres is short for the big one | Yes | |
| **A leech going round corners** | Nobody's tried a body that long at a two-metre door. In the store the lanes are 2 metres | To be tried | The one behind comes at the lane's mouth, and waits there |
| **The Old Drinker goes into the trough and comes out on the other side** | It rushes at the edge, there's a splash, and it's switched off. A lump under the surface slides along (the disc has it as a separate piece, moved between fixed spots). Another splash, and it's switched on at one of four fixed spots, with a burst of harm in front of it. It never has to turn a corner | **Known,** and it cures the worry about corners | No lump: it's gone, and there's a second of bubbles where it'll come out |
| **It can't be lost with the key in it** | It can only die outside: at the last tenth it can't be harmed while it's in the sap. When it's dead, by whatever means, a script switches the key on, on the south strip | Known | |
| **It stays out of the stair** | It has no way up there, and the script sends it into the trough when nobody's in the hall | Known | The door at the top is shut while it lives |
| **Voriplasm** | Ours is the small one, 1.7 by 2.3 metres. Every voriplasm that we hold carries the flame atronach's abilities, so those come off. It's switched on by the roof in the hollow and falls | To be tried | It's lying across the doorway when you turn round |
| **The sap-crabs** | Skyrim's giant mudcrab, 2.5 metres, with a red skin and its measured pinches and lunge. The crust is a number: until a heavy blow, or three light ones in the same second, only a third gets through. It's a script on being hit. They start as Skyrim's own mudcrabs do, sunk in the ground | Skyrim does all but the crust | A lot of armour, and a power attack goes through more of it |
| **The rootworm** | Curse of Cipactli's, 8.9 metres, standing. **It doesn't bow or swallow:** no movement in its list does. It stands, you touch it, the screen's dark. It needs a clear skin and a light that swells, and both are new. The young one is two still poses, and the second's switched on when you've been to the den | Known | An ordinary skin |
| **The zealots stay outside** | They have no way in. Whether somebody in a fight can be kept from following through a door hasn't been found out | To be tried | Let them come |
| **The two who come later** | Two switched on at the top of the road, with orders to stand at the chains. The spear walks to the red chain and pulls it if they've seen you in the well | Known | They wait on the landing and fight |

### Counts-the-Cups

A person with a one-handed blade, and **a spell** in the other hand, not a staff. The horn hangs at their hip as a model, and its gob flies from the hand. A fighter with a spell and a blade may never cast at all until their style of fighting's changed, so that's to be tried. The pot is a thing that can be struck; when it is, the spell's taken from them, and a patch of harm is put on the floor for ten seconds. **They drink where they stand:** a kneel from Skyrim's own movements, three seconds long, and the health comes at the end of it. Nothing's said any more about not being able to roll: if you're stuck in the sap, you can't take a step, and what a roll does there is to be tried with the rest. They fall where they are.

### The horn

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| **It throws a gob, and waits four seconds** | A staff with its own model. The spell has a condition, that four seconds have gone by | Skyrim does it | |
| **On old red sap it sticks for good** | About thirty red places, each with an unseen target. When the horn's spell strikes one, a lump's switched on. At nine of them something goes with it: the jet stops, the still drum takes the turning one's place, the log hangs still, the hole's shut, the boat's the stuck one, the lid stays down. Telling this spell from another is new work for us, so the script asks what's in your hand | To be tried | **Use the red place with the horn in your hand.** That's certain |
| **Anywhere else, it lies there for ten seconds and catches whoever treads in it** | Skyrim's runes do this: a spell put on a floor or a wall, which goes off when somebody comes near ([Ash Rune](https://en.uesp.net/wiki/Skyrim:Ash_Rune), [Frost Rune](https://en.uesp.net/wiki/Skyrim:Frost_Rune)). Ours goes off as a slow so strong that nobody can take a step. *Not a copy of Ash Shell:* somebody in that can't be hurt. *What a copy would bring with it that we don't want:* a rune can be set off by the one who laid it, or not, and it goes off once. We want the first, and ours should catch the next one too, so its own spell puts it back until ten seconds are up | **Made of known parts** | It goes off once |
| **They're held, and can be hurt** | A slow, a shell of sap at the feet for show, and a count that halves the time. A small script stops the very big ones' run and charge while it lasts | **Made of known parts** | They go at a crawl |
| **Hit a lump, and it cracks off** | The lump's a thing that can be struck | Known | |

### Traps and machines

| What the player sees | How it's done | How sure |
|---|---|---|
| Log on a cord, beam over the key | Skyrim's tripwires, its mace on a chain (`TrapMace01`) and its falling weights | Skyrim does it |
| Two swinging logs | The swinging blade (`TrapBladeSwinging01`) with a log's model. How long its swing takes isn't measured, and whether two stay in step after a load is to be tried. *Plainer:* one log | To be tried |
| False floor | A skin that's switched off when somebody's on it. **The harm is a box of points at the bottom,** because the game takes nothing for a fall of 6 metres | Known |
| The drum | *Plainer first:* two of Skyrim's blades on a rail (`TrapDweThresher`), in wood. A drum that turns would be the first turning thing we've ever made | Known, in the plainer version |
| The jet, the spout, the burst pipes | Steam with a box of harm (`DLC1LD_SteamDamageTrigger`). Dawnguard's does very little, so the figure's ours | Skyrim does it |
| The lid on the spring | Two lids, up and down, and a wheel. Let go and the up one's switched on with a burst, a second later, unless the lump's there. **It isn't a gate that falls,** whose speed nobody has measured | Known |
| The bungs | Three levers that shut themselves. On the first visit there's a sheet of water a hand deep, for five seconds | Known |
| The slide, the bore, the vine, the ropes | You use it, the screen's dark for a second, and you're at the other end | Ordinary |
| Light through sap skins, taps, tap holes | Lights and beams. No light that moves | Ordinary |

### Listens-Below

| What | How it's done | How sure | The plainer version |
|---|---|---|---|
| **Three stages** | Three actors with the same body, in three copies of the race, each with only that stage's attacks and its own 1,900 health. **The first two can't die,** and the script takes "down" as well as "down to a tenth", because one great blow can go straight past a tenth. The next is put in its place during the howl | **Made of known parts.** It's trial 3 in [the plan for the next big session](../../../../../docs/phases/next-big-session.md) | One actor, who gains attacks at two thirds and one third |
| **The body and its blows** | By name, from the measured list: `plainLeft`, `plainRight`, `LeftSide`, `RightSide`, `LeftPower`, `RightPower`, `BackHand`, `Dual`, `LeftSprinting`, `RightSprinting`, `HowlExplode`. The race comes with a vampire's drain and a weakness to fire, and both come off, or it would suffer from its own floor. A fixed level. **What a blow reaches is decided by where the arm really goes** (Precision), so it has to be seen | Yes, and the reach to be tried | |
| **How it stands, and how it ends** | It stands with its back to you at the start. No head on the pillar, no shake of the head, no bending to the sap: there are no such movements. A stagger does for all of them. It falls where it is | Yes | |
| **The floor turns molten** | *The floor itself never changes.* An orange skin with five holes fades in on top of it, and the script asks twice a second whether anybody's feet are off the ribs. The ribs are higher | To be tried | |
| **Rib to rib** | 3 to 3.2 metres, edge to edge. Nobody has measured how far a player jumps in our game. If it's less, the ribs get longer. That's a change of a number | To be tried | |
| **The spit, and the sap leaping up** | A spell let go from the howl. A gob, a patch, a ring of splashes | To be tried | The howl hurts whoever's near |
| **The kettles and slabs** | The giant's way goes straight through them, as if they weren't there. Each has a box a little bigger than itself: when the giant's in it, it's switched off with a crash and pieces, and the giant staggers. They stop a spit. **They never stop a hand,** and nothing's said to the contrary any more | **Made of known parts** | They last till the stage ends |
| **The roof comes in** | While it howls and nobody can be hurt. The sheet's switched off, dust and pieces, and four slabs are there. If somebody's standing on one of the spots, that slab waits | Known | A flash of daylight, and the slabs are standing there |
| **It's blind, and goes to noises** | Its sight in the record is nothing, and it's told where to go. A script notes the last noise: a run, a blow, a shot, a box of broken sap, a kettle. It walks there, swipes at that place, and stands still again. Skyrim has a call that makes a noise at a spot (`CreateDetectionEvent`; [what's possible](../../../../../docs/research/dungeon-design/v2/mechanics.md), number 31), and which creatures come to it hasn't been tried. **The stealth dungeon in this set needs the same thing** | To be tried | They can see, at half their speed. A struck kettle still turns them round for four seconds, and the rest of the stage is the same |
| **The Tap comes out** | You use it and hold for three seconds. A blow that staggers you breaks it off. Then the backhand's condition isn't true any more | Known | They stagger once |
| **The gold runs to the plug** | Four stretches of an orange line in the floor, switched on one after another. Then the plug fades | Known | The plug fades |
| **They speak** | Lines with a voice, not in time with the mouth | Known | |
| **Saving in each stage** | Which actor, how much health, the floor, three kettles, three bungs, four slabs, the Tap. In a change it comes back at the start of the next stage | To be tried, and the hardest saving here | |

**How many fight at once.** Four on the bank. Three at the bottom of the well. Three in the hall. Two crabs. One boss. **How much is in view.** The well is one big room with one pillar and hardly anything in it, and none of the road can be seen from it. The bank is outdoors, so it's a place of its own.

### The whole bill

| | How many | Who else could use them |
|---|---|---|
| Work on our own tools | 1: the lever and what it works | Every dungeon with a lever |
| New models that are the place itself | About 24: three rings of the well, the slot, the pillar, road, breach, ribs, landings, gates, trough, the spring's basin, cups in stacks, the hump outside | Any hollow root. We've several |
| New models that are switched or moved | About 32: the disc in two looks, the round sheet of water, two small discs in two looks, the boat in three (loose, stuck, tied), the caught chain and the free one, two leech poses, rind and pieces, the giant's outline, the cracked floor, the orange skin, kettle, slab and lid with their pieces, the cord, the pot, the plug, a lump, a splash, a ring of splashes, the gutter's line, a skin of thin sap, the clear worm in two poses, the crab's crust | The discs: any room with a floor of something |
| New models that move by themselves | None, in the version I'd build | |
| New movements for creatures | None | |
| New scripts | About 12: the well; doors that ask it; the red places; being held; the lying gob; harm by asking where you are; things that break when they're walked into; the boss's stages; going to noises; the trough and what's in it; the crust; dark screens | The well does for the Root Cistern and any drowned hall. Six of the others do for most bosses and any found item |
| New things to hold or wear | 6: the horn, the two knives, the Tap, the belt, the ring | |
| Records of creatures | About 10: three leeches, a voriplasm, a crab, a worm, a person, the giant three times | |
| Plugins of our own | None | |

**Is it too much?** It's the largest bill of the five, and it's for the one major dungeon. If something has to go, it goes in this order, and what's left still works: the two secrets at the first ring and in the river; the crabs' crust; the gob that lies anywhere; the third stage's ear. **What can't go** is the well and the boat stuck at a ring.

**To be tried first, in this order:**

1. A lever tied to something in the same room by our own builder.
2. One disc and one round sheet of water at four heights. *Look at it as well as moving it:* from above, from below, through a pane, with the water clear and with it black. Save in the middle. **This decides whether it's as beautiful as it's meant to be.** *If not: black water, and one clear thing at a time.*
3. A floor of harm that goes on and off under somebody who's standing on it, and a jump from rib to rib.
4. Holding a person and the giant by a slow, and hurting them while they're held. A gob lying on the floor.
5. The change from one stage to the next, with an enormous blow, and with a save in the middle.
6. The giant running through a kettle, and its swipe near a slab. Then blind, and sent to a noise.
7. The Old Drinker going into the trough and coming out on the other side.
8. A leech switched on in a cracked rind, and the two logs still in step after a load.

## 14. What changed, and why

**In this version, after the first review.** `rounds.md` answers every fault, one by one.

- **The sap keeps its own rule.** There are two saps now, gold and red, and one line tells them apart. Section 2 goes through everything that hot water touches.
- **The hardest puzzle is hard.** The hall wants hot water at the ring where your floor is. The answer is to leave the boat at one height while the sheet's at another. The first good plan fails at the last step, and it was proved on the plan with a program.
- **The horn isn't a key.** It obeys one law about one colour, which is all over the root. It changes the well twice, and it can be used on any floor, in any fight.
- **The well has a reason.** It's a work floor. The doors on to nothing are the cutters' gates.
- **Listens-Below was put there.** Somebody poured it, and you've fought them, and you find out.
- **The last stage of the last fight is about listening.** It was the first stage again with slabs.
- **You walk the road once.** The slide ends at the bottom, with a chain.
- **The second half has somebody in it who minds:** two zealots at the chains, two crabs, and an Old Drinker that uses its trough.
- **The pillar, the daylight, the ground outside, the arch, the chain, and every fall** are drawn, and in the plan.
- **Three secrets, not one,** and the wheel says that shutting the spring shuts them.
- **The figures:** every trap to the band's own, openings in seconds, a mage's magicka.

**Earlier.**

- *After the owner's words on variety:* the road's stretches, the round den, the tube of a closet, the tall hall, the maze of cups, the breach and the boat.
- *The dead:* an earlier draft had dead gatherers who got up when the sap melted. They went when the dead were to be rare. The owner has since said that the dead are at the heart of Argonia. I looked again, and the leeches stay, because they come from the mechanic.
- *After the ruling that a boss can't be skipped:* pulling the First Tap used to end the last fight. Now it makes it easier.
- *After the owner asked whether it can be built:* section 13. What went: a ride down in the boat, sap sprayed anywhere, a wave across the floor, a kettle thrown, a leech that hung from a roof, a giant breaking out of the floor in front of you, a river that carried you.

**`major.js`, the version for playing, is still the first draft.** It has the dead gatherers and the boat ride. It follows when this has passed.

## 15. If the guide got in the way

- **"Can we build it?" came last, and it should come first.** It changed the boss, the item, the secret and four traps, after they'd all been drawn and checked. Four sentences on the first page would have saved most of that: nothing moves under the player; nobody walks on what moves; a creature does only what's in its measured list; anything can be switched for anything else when nobody's looking.
- **The most useful question I was asked was "where does the world break its own rule?"** Going through each state and each room took an hour, and it gave me the second kind of sap, which then gave me the horn's law, the plug, the well's floor and the story of who poured it. The guide has the question now. It should say that the answer is often worth more than the cure.
- **"First good plan fails late" is a test. It isn't a way to get there.** What got me there was one sentence that I'd add: *look for something that the machine has to be doing in two places at once, and give the player one thing they can leave behind.*
- **A small program found the hard puzzle.** I described the well in thirty lines and asked for the shortest answer from every state, and for how often random play gets there. That's a different use of the checker from "can it be finished". It would be good to have it as a command, so that nobody writes their own.
- **Seconds for an opening rest on how long a blow takes,** and nobody has measured it. Every design in this set has guessed, each in its own way. One afternoon with a stopwatch would settle it for all of them.
- **A major dungeon's bill will always be more than "one or two" things made of known parts.** The guide could say: one or two that are only for this dungeon.
- **The guide asks for a boss's room to be built for the boss, and in this kind of dungeon it's also the middle of the building,** seen from above the whole time. Nothing says which gives way. I let the size give way: 22 metres is a little tight for something that runs.
- **It's long.** I missed things in it that somebody then had to point out. A one-page list of questions to ask of a finished design would be used more than any chapter.
