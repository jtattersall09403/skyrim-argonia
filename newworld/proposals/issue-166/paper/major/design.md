# Bled Root: a major dungeon on paper

**In a sentence.** The hollow root is full of old sap that behaves like candle wax: hot water melts it and floats it up, cold water sets it hard, and then it's your floor. Or your roof.

This is a proposal. No place record, quest, lore or built thing has been changed. **This is the sixth version, for round 5.** The building, the story, the puzzles and the fights are the ones of round 4. What's new is small: the hall can't be outrun or jumped to, the night gate's ring is out of reach, the ramp is drawn, and the last boss comes to you. `rounds.md` answers each fault of round 4.

**If you're reviewing the puzzles, stop here** and read [views.md](views.md) first. It has what the player sees and no answers. The answers are in [answers.md](answers.md), and from here on this page gives them away.

| File | What's in it |
|---|---|
| `plan.svg` | The plan to scale, one drawing for each height |
| `maps.txt` | Every map on squares of one metre, twice, with what's in it and with its heights. Three cuts through the building from east to west |
| `plan.py`, `plan.json` | Every room's place, floor and ceiling, for the plan checker |
| `heights.py` | Every height, once. The plan, the model and the tables in section 4 are all made from it |
| `model.py` | The machine and every door as data, and every crossing that's refused, with what the player sees stopping them. It finds the shortest answer to each puzzle, and what happens if each refusal is let through |

## 1. What it is

**Place.** `outpost-1-m75`, Bled Root, on a river bank in Murkwood, north-east of Helstrom. **Kind.** Major. It leans to thinking. **Danger band.** Lethal (D5), for a player of about level 50. **Length.** About two and a half hours the first time, and forty minutes for somebody who knows every answer. **Size.** 22 areas. **Deaths, very roughly.** Twenty: half in fights, and the rest in traps and in the sap.

**What the record says, and what is kept.** All of it.

- The dead grey end of a Hist root stands out of the bank, as thick as a house, with old bone taps far apart on it and new ones touching. Clay cups hang under them, and hide shelters lean on it. It smells of old resin.
- Root-Folk gatherers of Helstrom bled it for three generations, until it died three summers ago.
- Seven zealots live here. They pull out a tap for each person they kill and drop the rings in the cup under it. Their leader went down inside and hasn't come up. *Four are on the bank, two come later, and the seventh is the boss.*
- A round road goes down inside, bored by rootworms and glazed with sap that has tools stuck in it, to a hollow knot as high as a hall.
- Three voriplasm in the side hollows. A behemoth at the knot.
- The First Tap, a bronze spike that takes health. The gatherers' chest behind the knot, with the last skin of sap hung over it, which their kin at Helstrom ask after.
- "Flakes of old, hard sap lie at the foot of the taps. An alchemist can make a strong resistance potion from them." *On the bank, and in rooms 2b and 3.*
- "The zealots have hung weights and snares down the whole root road for anyone who comes to tap it." *They made the traps in rooms 2, 6 and 10.*
- A captive at White-Tooth Mound (`tribal-camp-m7-m80`) was a gatherer here and saw the root die. *So the gatherers left alive.*

**The dead.** The owner says that "the dead are a key theme of Argonia identity and lore", so dead gatherers would be allowed. I've left them out, because the gatherers walked away, and our own records hold one of them. **Listens-Below, the boss, is a living person** who drank Hist sap and was changed by it, which is what the lore says a behemoth is.

| What it stands on | |
|---|---|
| **The Elder Scrolls' own** | The Aldmeri Dominion "boiled sap" to make skin-stealers (`hist-and-sap.md`). "A Hist's sap is its soul." Behemoths are Argonians "created by the Hist through consumption of Hist sap"; they "spew corrosive sludge", are "capable of being sentimental or proud", and speak "in simple third-person sentences". A rootworm "swallows travellers whole and carries them along". Giant wasps "the size of ponies" (`fauna-hazards.md`). *Shunatei* is the pain of holding too tightly to what has passed. Too much sap turns a tongue gold for good |
| **Our records** | The place and everybody in it. Hist-sap resin as "glue, caulk and waterproofing" (`material-culture.md`). Spilt sap draws the leeches of the water round it (`gap-register.md`, QA11; assumed there, and used by the main quest) |
| **New, to be agreed** | The hot spring, and that its water comes up again in the marsh. That Hist sap melts and floats, and that boiled sap doesn't melt again. That what's set in it goes on living, very slowly. The horn. That wasps bore in dead roots, and that these are here. That the zealots' leader and the behemoth are the same person. Counts-the-Cups, and what they did. The worm behind the knot |

### The seven answers

1. **What will somebody tell a friend?** "I made a floor out of amber and stood on it, and pulled the water out from underneath. Then I walked down under it, and it was my ceiling, and there was a face in the ground."
2. **The best moment, and where.** On the sheet, the first time, when you pull the ring by the raft and the water goes out from under your feet. The light sinks with it, down and down, and then you can see the bottom. You can't miss it: nobody can reach a ring except from a floor that's hard.
3. **What it looks like from the door, how it's lit, and the shape that's only here.** A split: a cleft sixty metres long, eleven wide at its deep end and five at the other, bent like a slice of melon, with one line of daylight along its roof and a slope for a floor. Across it lies a dead level sheet of gold. *Everything in the place is a level line against a slope.* So you always know how high the sheet is by how far along the slope its shore lies.
4. **What it sounds like, and where the sound stops.** Water behind the wood, all the time. Wood chopping, somewhere. Sap ticks as it sets. The chopping stops when you stop it, and then somebody comes. The water stops when you shut the spring, and that's how you know that you can't undo it.
5. **Who's in it, and what they want.** Six people outside who want the root left alone. One old gatherer who wants it to be asleep. One enormous person who wants it to be over. Wasps, which want it to be dead: that's what they lay their eggs in.
6. **The prize, and would you walk back for it?** A horn that sticks people to the ground. The last living sap. Yes, for the horn.
7. **What does the player do here that they don't do anywhere else?** They make the floor they stand on, put it where they want it, walk under it, and leave one part of it behind.

### The story in the things

- **The taps.** Low on the root they're a metre apart, and higher up they touch. The people who drove them had stopped being careful.
- **Red sap and gold.** Raw sap is gold. Sap that somebody has boiled is as dark red as a garnet, and it never melts again. The gatherers boiled it, for caulking. Every Argonian knows that you don't do that.
- **The hot pipes** are newer than everything they go through. When the root ran thin, they led marsh water through a hot spring and into it, to loosen the last of the sap, and that finished it.
- **Scorch marks** fan out over the red floor of the knot from a pipe in its north wall. Somebody poured it, from the hall.
- **Small stools, a frog on the wall, a row of small shoes** set down in pairs. Families lived here. They left walking, on one day.
- **The sun with a line through it** over the night gate, and a row of small hand marks at a child's height on the post.
- **The tally book,** in 15: "Nine cups today from nine hundred taps. The minder came down from Helstrom and stood with a hand on the wall for a long time. They said that it's finished. I asked how they knew. They said, how do you know when anybody is? Counts-the-Cups says that it's sleeping."
- **The cups in the den** have a number each in chalk. The last is 4,106. On 4,031: "The big one is in it too now. It's quieter."

**What happened, in order.** *Three summers ago* the root died, and the families left. Counts-the-Cups wouldn't. *Last summer* the zealots came, when the floor stood at the lowest height and the low door was open, and they hung their snares down the whole road, as the record says. Their leader went on alone to pull out the First Tap and let the root be dead. They couldn't. They drank the last of its sap, to hear it once more. It made them into this, and nothing answered. They lay down with an ear to the floor. *That night* Counts-the-Cups found them there and poured three years' boiled sap over them. It set. Then they locked the low door, laid the key on the sheet, melted it and floated it all to the top, and went home the long way: out by the bank, and down the hole in the marsh where the river falls in. So the key is in the ceiling, and nobody can go down there again. *This spring* a flood brought the bank down over that hole. Counts-the-Cups still gets their fish from the river, by a door that's barred on their side.

So the zealots had an open door. The hole that Counts-the-Cups used is shut. And everybody in here is holding on to something. *Shunatei* is the word for it, and you walk in to take things.

## 2. Compared with the worked example

The table is in [comparison.md](comparison.md), so that a reader can make theirs first. I made mine before the building.

## 3. What was studied, and what was made of it

**The question for this version** was how great dungeons are put together when they aren't a well.

| Where | How it's put together | What became of it here |
|---|---|---|
| **[Temple of Time, Twilight Princess](../../../../../docs/research/dungeon-design/v2/zelda-dungeons.md)** | A climb, and then the same rooms again on the way down with something new in hand | The low road is walked again with the horn, and it's a different road (section 6, room 9) |
| **Snowpeak Ruins** | A home, not a temple. A courtyard in the middle is crossed again and again, and each crossing opens another part | *The heart of it.* The Split is the yard. You cross it over the top, at the middle, at the bottom and underneath. It was people's home, and its doors make sense as a home's doors |
| **Ancient Cistern** | A huge thing in the middle is lowered on to what you couldn't reach, and raised to get at what's under it | The sheet as a roof, and under it a gate that wants it low |
| **The Sandship** | One switch changes the whole ship | One machine, in one place, with the whole of it in view |
| **Goron Mines** | Nearly a line, and nobody minds, because each stretch asks something new | The road isn't a maze. The thinking is about the Split |
| **[The Great Hollow](../../../../../docs/research/dungeon-design/v2/ds1-levels-a.md)** | The inside of one dead tree. "No architecture at all: a living thing as the level" | A slope, a crack, a knot, a wormhole and a pocket. The only right angles are where the gatherers cut some |
| **Water Temple, and two essays about it** ([one](https://hapticfeedbackgames.blogspot.com/2014/10/water-temple-analysis-part-1.html), [two](https://icewyrmgames.github.io/examples/the-puzzle-structure-of-ocarina-of-time)) | A block moved at one height is used at another. Its middle looks the same all round, and people get lost | *Kept:* one thing that's left behind. *Avoided:* here one end is high and bright and the other is deep and red, so you always know which way you're facing |
| **Stone Tower** | The whole place is turned over to get one thing where you want it | A floor that's a roof when you come back |
| **Lost Izalith** | A wide floor that burns. The most disliked part of the game | The burning floor is one stage of one fight, and there's dry ground at the edge of it |
| **Nchardak and the Forgotten Vale, in Skyrim** | Water at numbered heights. Creatures frozen in the wall, some of which break out | How the Split and the wasps would be built |

**What a root is like inside.** It isn't a pipe. It's rings of wood, laid on year by year, dead in the middle and alive at the edge ([heartwood](https://extension.psu.edu/what-is-heartwood-in-trees)). Two of the rings can come apart, along the curve, and foresters call it [ring shake](https://research.fs.usda.gov/treesearch/14696). In resin trees the gap fills: a **pitch pocket** is "a lens-shaped space in the wood", between two rings, with resin in it ([Somerville](https://www.scionresearch.com/__data/assets/pdf_file/0018/59220/NZJFS1021980SOMERVILLE439_444.pdf)). Wood wasps bore into dead wood and lay their eggs there. **So this isn't a well that somebody dug in a root. It's a pitch pocket, sixty metres long, and it was full when the gatherers found it.** That gives it its bend, its tapering ends, its slope, and the sap.

**Variants looked at and dropped.** *Of the building:* three separate shafts joined at the top (nobody could keep three sheets straight). A spiral (it's the well again). A root lying flat with rooms like a train (nothing to look back at). A sheet that stands upright, as a wall (nobody can read which way it moves). *Of the machine:* a mould that sap runs into. Two sheets in one cleft. Pushing a block that's set in the sheet. A lake of molten sap with planks (Izalith's mistake). Racing the sheet up the slope (a clock, with no thought in it). Riding the sheet on the raft (a moving floor under the player). Spraying sap wherever you like. *Of the gate:* a gate that floats up with the water, which would let anybody swim in. A gate that's weighed down by the sheet lying on it, which is the same thought and looks like a lever.

## 4. The rules of the sap

They're never told, except on one page of the tally book, which comes after you've worked them out.

1. **Cold sap is as hard as glass.** It's clear and gold, holds any weight, and grips the walls. So it stays up when the water goes.
2. **Hot water melts it, and it's lighter than water.** So it rides on top. Molten, it's orange, it glows, and you can't see through it.
3. **It melts only where hot water touches it.** With air between them, nothing happens.
4. **Heavy things sink out of it.** Bronze, and beasts. Wood stays on top.
5. **What's set in it isn't dead.** It's slow.
6. **Boiled sap is dark red, and water never melts it.**
7. **New red sap sticks for good to old red sap.** That's the horn's rule.

You never have to guess: **if you can see through it, you can walk on it.**

### The machine

**It's six facts, and nothing flows.** Where the water stands (0, 1, 2 or 3 steps). Whether it's hot. Where the sheet is. Whether it's molten. Whether the raft is with the sheet, stuck to its rail at a height, or hanging on its line. Whether the line's tied. Each pull goes from one state to the next, always in the same way, in six seconds or so.

**The three chains have to be held down until it's done.** Under each there's a weight that shuts the pipe again. Let go early, and the chain goes back up with a clank, and the water sinks back to where it was. *So nobody's ever running anywhere while the water moves.* The ring's different: pull it, and the plug stays out till it's all gone.

| Pull | What it does | Why it can |
|---|---|---|
| **Up,** red, on the landing | Boiling water rises one step. If it touches the sheet, the sheet melts and goes up on top of it. When the Split is full the chain's slack | It opens the marsh pipe that runs through the hot spring |
| **Down,** black, on the landing | Hot water goes down one step, and a molten sheet goes with it. If the water's cold the chain won't move | At each height there's a drain in the wall, and in its mouth there's a cage of raw sap. Hot water has melted it. Cold sets it, and then the drain's stopped. *It's the rule of the place, used by a plumber* |
| **Cold,** grey, on the landing | The water that's there turns cold, and a molten sheet sets where it is | It opens the other marsh pipe, which doesn't go through the spring. The hot runs out by the drain as the cold runs in, till the drain sets |
| **A ring,** on the wall of the Split | All the water goes, hot or cold. A hard sheet stays | It lifts a bronze plug in the bottom, by a wire down the wall |

**There are two rings, and not three.** One's a metre above the sheet when that lies at 18, and one's a metre above it at 12. So nobody can empty the Split under people who are working unless they're on the sheet themselves, and it's hard. **The plug's as heavy as a cart,** so a ring wants somebody with their feet on something. Pulled by anybody in the air, it only swings. When the floor had been let down for the night, the last cutter pulled the lower ring from the raft, stepped off into the ninth cup to say goodnight, and went home by the lobby.

**There's a second handle on the plug,** in the spring house, for whoever's down there. If the sap's molten when you pull that one, it comes down with the water and sets on the red floor.

**No chain works while something is moving.** None can be pulled by anybody but you.

**The raft.** Slats of ironwood, five metres by two, with a bronze collar at one end that runs up and down a rail in the south wall. So it's always in the same place, and only its height changes. **Ironwood floats with its back just under.** In the clear sheet you see it lying a hand below the surface, and you walk over it on the sheet. When the sheet's molten the sap runs through the slats and over them. It was made like that so that cut blocks would drain on it.  It can't drift, tip or turn, and it fits: five metres long, in a place where the ramp and the pier are five and a half apart.

**The gate on the pier.** Across the pier's end stands a gate of ironwood bars, from over your head down to the water's edge, as wide as the pier, and the same bars run down both its sides. The cutters shut it so that no child walked off the end. It isn't locked. **It has to be lifted by somebody who's standing at it,** and it drops again behind them. From the pier, that's easy. From outside there are two things that you can ever be standing on: a hard floor at 12, or a raft that's stuck there. Without either, you can only jump, or swim, at a gate.

**The gate on the shed.** The wide gate opens outwards, like every door in here, and over the raft's end it hangs half a metre lower than its sill. When the sheet lies at 12 it's against the gate. Molten, it leans on it. Hard, it's set round its foot. So you walk to the pier *over* a sheet at 12 from the slope, and you go through the shed when the sheet's somewhere else.

**What it was for.** The gatherers cleaned the sap by all this. They melted the day's sap on hot water, and the dirt and the bronze sank out. They floated it to whichever floor was to work it, set it, let the water go, and walked out on it with knives. 18 is level with the skin loft, 12 with the hall, 6 with the low door and the cup store. At night they let it down to 6 and slept under it, warm, in the den. It wanted three people. You're on your own.

### The heights, all in one place

Metres above the red floor of the knot. These two tables, the plan and the model are all made from `heights.py`.

<!-- heights -->
| Step | Water stands at | The sheet's underside, and its top | Its shore, metres along | The raft's deck, in it | What the water shuts |
|---|---|---|---|---|---|
| 0 | none | 0 and 0.5 | the knot | aground on the slope, at 3.7 | Nothing |
| 1 | 4.9 | 5 and 6 | 37 | 5.8 | The round door, the bronze door, the den's inner door |
| 2 | 10.9 | 11 and 12 | 49 | 11.8 | Those, the low door, the lobby's door, the ninth cup's panel. If the sheet's on it, the raft shed's wide gate as well |
| 3 | 16.85 | 16.95 and 17.95 | 60 | 17.75 | Those, the hall's door and the wide gate |

| What | Height |
|---|---|
| The roof of the Split, the ground, the river outside | 31, 29, 28 |
| Landing and loft | 18 |
| Hall, pier, raft shed, book room | 12 |
| The trough's top, and the closed pipe under it | 11.8 and 10.5 |
| The raft on its line, and the ninth cup | 9.5 |
| The two rings | 19 and 13 |
| The highest that somebody can reach from the sheet at 6, standing and jumping | 10.3 and 11.4 |
| The highest that they can reach from the raft on its line, standing | 13.8 |
| The step outside the raft shed, and the foot of its ramp | 11.6 and 10 |
| Lobby, low door | 8 and 6 |
| Sills of every door at the bottom, above the sheet at its lowest | 0.6 |
| The spring's brim, the lower river, its bed | 0, -9 and -13 |
<!-- /heights -->

**Every way into the Split below 18 has a door, and every door opens into the Split,** so the water shuts it, and the more there is, the harder. At the bottom the sills are higher than the sheet at its lowest, so sap never lies against those doors, and there's a step down to the red floor.

**A lip of old red drips** runs round every wall at 18, 12 and 6, and stands out half a metre. It hides the edge of the sheet, and nobody can climb past it. The same drips lie across the slope at each height, where the shore comes. Between 5 and 18 the walls are plumb.

### Following what runs

**There's one source for everything that rises: the marsh, at 28.** It's eleven metres higher than the water ever has to get, and it only ever runs down. **There's one spring, and it stands at one height:** 0, the brim of its basin. It gives heat, and nothing in this place asks its water to go up.

| What | From | To | Highest it stands | When it's stopped |
|---|---|---|---|---|
| **Hot water** | The marsh, at 28, down the back wall of the landing, through a coil of bronze pipe that lies in the spring's basin, and into the bottom of the Split | By the drains in the wall, or by the plug, to the lower river | 16.9 | Red does nothing once the spring's shut: the coil's cold |
| **Cold water** | The marsh, by a pipe of its own | The same | 16.9 | Nothing needs it to stop |
| **The spring itself** | Deep rock | It wells up in the basin and runs off over the brim, at 0, down a gutter to the lower river at -9. You see it go | 0 | You screw the lid down. It can't rise, so it pushes: up through the red floor of the knot for as long as the last fight's second stage, and then it breaks out lower down, straight into the lower river. That's easier for it, and it stays there |
| **The heat of the trough** | A closed loop of pipe, in at 10.5, under the trough and back. Hot water standing at 10.9 goes round in it by itself. *Nothing pours into the hall* | Back | 10.5 | It's cold as soon as the water is. The trough sets two seconds after you pull grey |
| **Molten sap** | Rides on the water | It never goes down the plug: the hole has a rim a hand higher than the red floor, so the last hand of water stays, and the sap sets on that | 18 | |
| **The drum's water** | The marsh, by an old wormhole at 8 | Under the closet's floor, down an old bore, to the lower river | 8 | You stop the drum, and the water runs on, past it |
| **The lower river** | The fall in the breach, from 28, and all of the above | **Down.** The river outside is the level of the whole country, and nothing at -9 can drain to it. It goes into a crack in the bed, a kilometre down, on to the same hot rock that feeds the spring, and comes up again in the marsh as warm pools. That's how hot springs do work: a column of cold water goes down, and a column of hot, which is lighter, is pushed up higher than the place where the cold went in | -9, on a bed at -13 | Never |

**In the root you can't see where it goes.** At the end you can: the warm pool by the worm's landing place. *Its mist was there on the first day, too.* It isn't the spring that you shut, and nobody says that it is. What you've shut, you hear: the roar stops in the walls, and starts again far off, through the river's door. Anybody who walks home by the breach sees the mist on the black water.

**What an Argonian can do in cold, still water.** Swimming's allowed, in every setting, and it never solves anything.

| Setting | Where you can get in | What you can reach | How you get out |
|---|---|---|---|
| Water at 4.9, sheet at 12 or 18 | The slope | The knot, drowned. Its doors are pressed shut | The slope |
| Water at 10.9, sheet at 18 | The ramp | The pier's gate, a metre up. You can't lift it from the water | The ramp. It goes down along the wall from the shed's step, at 11.6, to 10, a metre under water. It's in the plan |
| With the sheet lying on it | Nowhere. It's a lid | | |
| The lower river | Off the strand | The shelf, the den's river door | A slope of rock, wide enough to walk, from the water back to the strand's foot |
| Boiling, anywhere | | It kills as fast as molten sap, whatever you're wearing and whatever you've drunk. On the raft, a metre above it, you're only wet | |

**What molten sap does.** An unseen floor holds you, up to the shins, and **within half a second you're dead,** whatever your level. A sprint takes you three and a half metres in that. The landing, the ramp, the pier and the doorsteps are left out of it, and each is higher than the sap. If you fall in while it's moving it's over at once. *The gold in the last fight is another thing:* a hand of broken sap on warm water, thin, and cooling all the time. It takes 22 a second.

**What hot water touches, and what happens.** The great sheet, the trough and the drains' cages are raw, and melt. The red floor, what the horn has stuck, and the husks round the wasps are boiled or chewed to red, and don't. A wasp that you left alive in the knot dies in it. The wall of the bright stretch (9) never touches the water at all.

## 5. The rooms, compared

The maps use one set of squares: x runs east and y south.

| | Room | Size, height | Shape | How you move | Light | What's done |
|---|---|---|---|---|---|---|
| 1 | River bank | 46 x 22, open | A strip of mud with a house of a root in it | Round cover, then a dash | Day | Get past four |
| 2 | Upper road | 27 x 4, 4 high | A pipe going down | Watching your feet | Both ends | One trap |
| 2b | Side hollow | 6 x 6, 4 high | A pot on its side | In, and out if you can | None | Leave it alone, or don't |
| 3 | Tapping room | 12 x 12, 7 high | A tent of roots | Round it | Full sun through a thousand taps | Look. It's a rest |
| 4 | Landing | 15 x 7, 4 high | A gallery | You stand and think | The Split's | Set the floor |
| S | **The Split** | 62 long, 11 wide for the first eighteen metres of slope and 5 at the top, 31 high | A bent slice with a slope | Over it, under it, along it, up it | One line of day, through gold | Everything |
| 5 | Skin loft | 19 x 11, 4 high | Low, cut in strips by hanging skins | Pushing through blind | Brown | Find what isn't a skin |
| 6, 6b | Low road, and the hole | 5 x 8; 6 x 6 | A bend, and a pot under it | Don't fall. Then climb out | None | A trap, a fight in the dark |
| 7 | Cup store | 18 x 11, 5 high | A maze of crooked lanes | Round corners | Specks | Quiet the first time. Hunted the second |
| 8 | Closet | 6 x 7, 3 high | A small square room behind a drum. You've been looking into it since you first came | One way in | A glow | Take what you wanted. Turn round |
| 9 | Bright stretch | 25, then 30 | A long L, 4 high | Straight | The worm's | Nothing. It's a rest |
| 10, 23 | Breach, lower river | 22 x 16, 20 high, and water 4 deep | A torn hole with a fall in it | Along a strand, over a drop | Green day from far up | Time it |
| 10b | Bar room | 7 x 6, 3 high | A lobby | Through | A lamp left burning | Think |
| 11 | **The knot** | 23 x 17, 31 high | A round hall, open at one side to the slope | From above first | Through your own ceiling | See who's in the floor |
| 12 | Den | 16 across, 6 high | Round, four posts | Round posts | Forty lamps in cups | One opponent, counting |
| 14 | Raft shed | 12 x 6, 3 high | A shed with a ramp down one side | Out over the Split | The Split's | The raft |
| 15 | Book room | 7 x 6, 3 high, and a pier | A cell | | A lamp | Read, sleep |
| 16 | Hall | 15 x 10, 9 high | High, with a hole down the middle | Round a trough | Orange from the floor | A sleeper |
| 17 | Spring house | 13 x 7, 5 high | A furnace | You arrive through the roof | Red | Shut it, for good |
| 20 | Behind the knot | 10 x 12, 10 high | A chimney with somebody in it | | Its own | |
| 21 | Ninth cup | 4 x 3, 2 high | A hole you crawl on from | | Gold | A secret |

**What the player has to realise.** No two are the same.

| Where | The thought |
|---|---|
| The key | It's a roof as well |
| The low door | It stays where I left it. I have to fetch it |
| The night gate | I want to be under it. And then: the floor needn't be what I'm standing on |
| The cup store | It was quiet because it was loud |
| The hall | One thing has always come along. It needn't |
| The lid | Before I let go |
| The last stage | I've been making all the noise |

**How hard they are.** The first two teach, and most people get them. The night gate has nine acts in it and beats the plan that most people make at the very last door. The hall has nine as well. At random, somebody gets the first in 15% of 60 moves, the night gate in 0.2% of 120, and the hall in 0.1% of 120. *There were seven in the last version, and five fell at the first go.* The dry cupboard's gone, and the ninth cup's no longer a puzzle of its own: it's on the way for anybody who looks behind them.

## 6. The rooms, in the order they're met

### 1. The river bank

**From where you start,** behind reeds taller than you are, at the west end of a strip of mud. In the middle of it is the end of the root, eleven metres high. Its back goes away through the marsh like an upturned boat, with a long ridge of dead wood on it, bristling with taps. Three shelters lean on it. In its foot there's a black split.

**Who.** Three spears, and a bow on the roof of the right-hand shelter, over everything. One spear walks between the fire and the reeds. *There's bedding for six.* To an Argonian they say one thing before they start: "Go home. Somebody has died here."

**Cover.** Two shelters and a stack of bark floats in the west, and a boat keel up in the east. The reeds stop a look and no arrows. There's nothing for the last ten metres to the split, on purpose. **How a first-timer dies.** They fight the first pair by the fire, where the bow can see. **What somebody who knows does.** They take the walker behind the reeds, wait for the second, and run for the split along the root's own wall. Inside, nobody follows: "Let the root have them." **What you find.** A cup under a pulled tap: five rings and a silver knife. Flakes of sap.

### 2. The upper road, and its side hollow

A round pipe of dead wood going down, glazed brown-gold, with a basket, a ladle and a sandal in the glaze.

- **The log.** Seven metres in there's a cord of root fibre as brown as the floor, a hand above it. It lets go a log hung in the roof: 237. *What there is to notice:* the glaze has a fresh scrape at shin height, on both walls, where somebody knelt to tie it.
- **The hollow (2b).** Six metres across, with a jar of flakes against the far wall. At the jar, voriplasm, lying flat by the mouth, gathers up behind you, between you and the road. *What there is to notice:* everywhere else has dust on the floor, and here it's clean.

**Cover.** None. It's a pipe.

### 3. The tapping room

**A rest.** Twelve metres square and seven high, and full of sun: its roof is the root's own back, with a thousand holes in it, and a thousand threads of light come down on small stools. Buckets hang from the taps. On a cold hearth there's a pan with a ladle standing up in it, stuck fast in clear gold, and next to it another, with something dark red in it that somebody has tried to chip out. There are teeth marks on the gold. **Nothing happens.** A stair goes down.

### 4. The landing, and the Split

**What you see** is in [views.md](views.md), part 1. It's the one place in the dungeon where you stand and think, and nothing ever comes for you there while you do. *Once, that isn't true.*

**The first thing most people do is walk out on the sheet,** because it's there. It's harmless, it leads to the loft, and it takes them over the raft, the husks and the key.

**The nest.** On the wall of the stair that goes down to the lobby there's a grey paper thing as big as a barrel. It hums. You pass it every time you go down under the sheet. *What there is to notice:* the lobby's door has boiling water behind it whenever the water's at 11 or more, and then that stair's as hot as an oven. After the first time there's a hole in the paper, and the hum's higher. **The next time you do it, with the horn in your pack, two wasps come out,** and up the stair, at whoever's holding the chains. For most people it's the last pull but one of the hardest puzzle. Somebody who burnt the nest when they first saw it met them then, one at a time, on a narrow stair. *The well did it, and you did it to the well.*

**Cover.** The gate's two posts. The chains hang against the wall, so there's no way back from them.

### 5. The skin loft

**From the door.** A low wide room, with five rows of old sap-skins hung from wall to wall, down to knee height, brown and stiff. You push through each. **One of the third row isn't a skin.** Voriplasm lies behind it, and comes out at whoever pushes through there. *What there is to notice:* the others clatter when you've come through, and this one's wet at the foot. **At the far end** a chest stands on a bench under a beam loaded with stones. A gut line goes up from the lid, where there'd be a hinge: 237. Open it from the end of the bench. **What you find.** Four potions, 200 in silver, and the cutters' apron, which halves what fire does. **Nobody has to come here.** With the sheet anywhere but the top you can drop out of the door to the slope, five metres, unhurt.

### 6. The low door, the low road, and the hole

The door takes the key from the ceiling. The road bends left at once. Across the bend the zealots covered a wormhole with a skin of sap as thin as a plate, and threw dust on it. It lies on the inside of the bend, where everybody cuts the corner. It's six metres to the bottom, and that wouldn't hurt, but they've set old bone taps there with the points up: 237. The third voriplasm is down there, in no light at all. *What there is to notice:* a ring of floor one shade paler. Jump it, or go along the wall. A cutter's rope hangs at the back. Take hold of it and you're at the top, past the hole.

### 7 and 8. The cup store, the drum and the closet

**The store.** Clay cups by the thousand, stacked mouth down from floor to roof, with crooked lanes between. And a noise: a steady, wet chopping, which you've heard since the landing. **The first time, nothing's here.** The noise is a drum of black wood that fills a short passage to the west, set with bone blades. The river turns it, and it kills. Its axle runs in a bronze cup on this side, with a dark red rim. **Through the blades you can see into the closet behind it, and there's something on the wall there:** a knife, no longer than a hand, in a frame of small bones, with a lamp under it. A child's bed is made up in the south-west corner, behind a wall of cups with no dust on them, with drawings of frogs, of a worm with people in it, and of a tall person with their hand on a wall. **You can sleep in it.**

**With the horn** you stick the axle. The chopping stops. *It's the first time that the root has been quiet for three years.* In the closet is **the Small Share:** anybody who's held fast takes twice as much from it, so it's made for the horn. And on a hook, the scrapers' key, flat and bronze.

**When you turn round, the store isn't empty.** The two zealots who weren't on the bank have come in after you, over your own floor. You've had a sign of them already, in the bright stretch. Now there's a spear in one lane and a bow in the other, and they hung their snares here: they know the maze. *What there is to notice:* cups ringing against each other, faintly, before you've come out. **What somebody who knows does.** They knock the lump off the axle again with one of them in the passage. *Or* they come out by the lane on the right and take the bow first.

**Cover.** Nothing but cover. Theirs, too.

### 9. The bright stretch

**A rest, the first time.** A long L of road. The short arm is dark. On the long arm the left wall is clear as water, and behind it is a light, like a lamp behind a curtain, that swells and sinks about as often as you breathe. There's something in there, upright, taller than you can see. Under the wall is a row of small shoes, set down in pairs.

*The first time* it's slow. *When you come back with the horn* it's quicker, and it's turned from amber to white. Nobody tells you anything about it. It's a rootworm, set there the summer the root died, and the sap round it is getting warm because of you.

**And the shoes have been moved.** They're in a heap against the wall. Where they stood, a cord as brown as the floor is stretched a hand above it, and there's a log in the roof: 237. *It's the same snare that you stepped over an hour ago,* in the one place where nothing has ever happened. The two from the bank have been through here since you were, and they were in a hurry. *What there is to notice:* the shoes.

*If you come by a third time* there's only the light, and it's quicker again. The walk from the round door to the chains is a hundred and fifty metres, and nobody has to do it more than twice.

### 10 and 23. The breach, and the lower river

**From the end of the road** you walk into a wind. The outer wall of the root is gone. There's a cavern twenty-two metres wide, with a river falling into it from far up in green daylight, and black water thirteen metres down. What's left of the floor is a strand two metres wide, eighteen metres long. Two ironwood logs swing across it on long ropes, the second two seconds behind the first, every five seconds.

**What it asks.** To wait, and then run: seven metres between the logs is 1.3 seconds. A log takes 237 and staggers you, and that usually means the water. The fall does no harm. **Two blind fish as long as your leg** do, for as long as you're in there. The water's four metres deep. On the east side a slope of rock comes up out of it, turns back on itself and brings you to the strand's foot, on your own feet. In the south-east there's a shelf with a stair, and a door that's barred on the other side.

**With the horn,** the pin that the second log hangs from has a red rim. Stick it, and that log's still for good. **Cover.** None at all, right after the closed road.

### 10b. The bar room

A lobby at the foot of the strand, with a lamp burning, a pan of fish bones, and the round door with its bar. **Somebody was here today.** You can hear them, through the wood, counting. It's where the night gate's best wrong answer ends. The bar lifts. The door doesn't move, and there's a line of water beads down its edge. You left five metres of it on the other side, holding up your floor, and there's no ring down there. *That's when you look up.*

### 11. The knot, the first time

You come down the slope, under your own ceiling. The light's gold, and it moves when you do. The floor's as clear and dark as wine. Three husks, three bronze kettles as high as your waist, standing where they fell, and the key.

**The husks** are wasps. They're split along the back by the time you're near enough to see. They come one after another, a few seconds apart, and the third when you've picked up the key. *What there is to notice:* the brown's cracked, and something inside is getting dry. If you bring hot water in again first, they never get up.

**The First Tap** stands up out of the middle of the floor, a bronze spike as thick as an arm. Touch it and it takes 100. The wood round it is stained in the shape of hands, of more than one size. **And under the floor,** with one hand on the spike and an ear to the ground, somebody is lying who's nearly four metres long. Their eyes are open. *Later you know why: they weren't asleep. They were listening.*

**Cover.** Three fins of wood, as tall as you are and three metres long, that the gatherers cut round and left. They last. *From above the red floor's only dark. It's from down here that you can see in.*

### 12. The den. The first miniboss

A round room with four posts and forty lamps, each in a cup, each with a number. A bed. Behind it a door, barred on this side, and the stair to the river. **Counts-the-Cups** is sitting with their back to you. "Four thousand, one hundred and seven." Section 7.

**Afterwards** it's a room you can sleep in, with a short way to the river and the strand. The night gate's still open, because you left the floor low.

### 14. The raft shed

At the foot of the landing's stair is the shed's own door. Its lock is flat and bronze, like the scrapers' key. The wide gate is on the other side of the shed, over the Split. It isn't locked: it opens outwards by hand, and a sheet at 12 or water at 17 holds it shut. Inside there's a workbench with a new collar half made, slats in a stack, and a doorway on to the Split. A stone step goes down from it to a ramp along the wall, four metres long, which ends in the air at 10. The rail runs past it. Where a collar would rest at each height, the rail has a thick dark red ring on it: *they glued the raft when they had to mend it.* So have a hundred other things in this root. **Cover.** The stack.

### 15. The book room, and the pier

The tally book, a bed, a coat. From its door a pier of old wood goes out five metres over the Split, towards the raft shed, and ends in a gate of bars that you lift. You can come here as soon as you've laid a floor at 12, and most people will, early. The way to the hall is open too.

### 16. The hall. The hardest puzzle, and the second miniboss

A high room, the only one in the root that anybody squared, with a bronze pipe over the trough. That's where they boiled it. Another pipe, dark red inside, goes down through the wall towards the knot. **In the trough lies the Old Drinker,** curled up, as big as a cart. A bronze lid in the south-west corner has a chain on it. You can follow the chain with your eye into the gold, and round its neck. The rest of it lies in a loop across the west end of the floor.

**The loop.** In the fight, the first time that the Drinker goes under, the chain goes with it, all at once, across three metres of floor at the height of your shin: 100, and you stagger. *What there is to notice:* the boards at that end have been worn bright. It isn't a creature and nobody made it. Stand anywhere else.

The puzzle's in `views.md`, part 4. The fight's in section 7. **When it dies,** its weight goes off the chain, and the lid stands open.

### 17. The spring house

You sit down in a polished chute, it's dark for a second, and you're on your feet in red light. You can't go back up. **Two crabs,** as broad as a door, crusted all over with old red sap, get up on both sides. *What there is to notice from above,* before you jump: clean arcs on the floor where claws have swept.

**The horn's own reward.** Red sticks to red for good. One squeeze glues a crab to the floor: it drags itself along at a tenth of its pace *for the rest of its life.* It still pinches in front. Somebody who's understood what they're holding has one crab to fight.

The spring wells up in its basin, in a hollow two steps down, over a great coil of bronze pipe, and runs off in a gutter through a hole in the wall. The bronze door to the knot has its bar on this side, and it won't move while there's water behind it. Beside it is the plug's second handle. And there's the lid, with "for good" on it. When it's shut, **the roar stops, and you hear your own feet for the first time since you came through the wood.** Nothing needs hot water after that, and the wheel says so.

### 20. Behind the knot

Section 8.

### 21. The ninth cup, a secret

It's behind you when you're standing on the raft to pull the ring, and it's one step. The gatherers' own shrine: nine cups with names, and **a ring of clear amber:** what holds you, holds you half as long. A crawl goes on to a panel with a bar, on your side, and to the lobby. After that you can reach the ring without the raft.

## 7. The bosses

**None of the three can be skipped.** Counts-the-Cups has the horn on their back. The Old Drinker has the lid's chain round its neck. The plug to the prize breaks when Listens-Below is beaten, and not before. What you've found and understood makes each one easier, and that's all it does.

**The figures** are after armour. A warrior has 443 health, an archer 296, a mage 247. Openings are in seconds, from the end of the blow to when they can hurt you again. The last column is how many blows that gives a warrior, an archer and a mage, with a blow every 0.8, 1.7 and 1.3 seconds and up to a second to get there. Nobody has timed those three, so they're guesses.

### Counts-the-Cups

**Who.** The last gatherer. Old, thin as a rake, with a tongue gone gold. "It's only sleeping. You'll wake it." **1,200 health:** 18, 9 or 14 blows. **What you have to work out.** They count. Aloud, all the time, a number for each thing they do. *Every fifth is the heavy one.* If you listen, you can fight them with your eyes shut. And if you hurt them they lose their place.

| What you see and hear | What they do | The answer | Open for | Blows |
|---|---|---|---|---|
| A number, and a cut | They fight as anybody with a short blade does: quick cuts, 60 each, a step in, a step out. **Each one gets the next number, aloud** | A shield, or a step out | 1 s | 0, 0, 0, or 1, 0, 1 if you're quick |
| **"Five."** They draw back, blade low, while they say it | **A great upward power cut,** 150, and you stagger | Behind a post, or past them on the left | 3.5 s | 3, 1, 2 |
| *You hit them after "three", before "five"* | "Was that… One." They start again | It's how a careful player keeps the five from ever coming. It also means that you never get the long opening | 1 s | 1, 0, 1 |
| *Below a third* | They stop counting aloud. Their lips still move | You know the rhythm by now, or you don't | The same | |

**About eight long openings, or twice as many short ones.** The room: 16 metres, four posts, and they know where every one is. 

**Run straight at them:** seven metres from the inner door, a second and a half. Two quick cuts, and you've spoilt nothing. **Stand off and shoot.** The den's sixteen metres across and they run at your own speed, so inside it you get two arrows, and then a new two each time you've got clear. Nine are wanted. From *outside,* down the passage or in the river stair, the first arrow lands, they're at the door in two seconds, and shut it and bar it. "One." When they open it again, ten seconds later, or when you knock, they've all their health. You can't shoot anybody through their own front door.

**The horn's on their back the whole time, and they never touch it.** When they're down: "Not that. I said I wouldn't, again. I poured it. They were asleep. They didn't feel it." "Go and look, when you go out. Down by the spike. You'll want to hold a light to it."

### The Old Drinker

**What.** A leech, 4.8 metres long. It came in with the river water when it was as long as a finger, drank from the trough, grew, and was set in it. The gatherers hung the lid's weight on it, for a joke, the first winter. **What you have to work out.** The trough isn't in its way. It's its road. **1,200 health:** 18, 9 or 14 blows. **The room:** a ring of floor round nine metres by four of molten sap.

| What you see | What it does | The answer | Open for | Blows |
|---|---|---|---|---|
| The front third lifts and draws back | **Bites and drinks,** 150, and gets as much back | Out of the strip, round the trough's corner | 3 s | 3, 1, 2 |
| The head swings out | **A wide bite** to that side, 100 | On the wall's side, when the head's over the sap | 2 s | 2, 1, 1 |
| It bunches up | **Surges** down the strip in one long lunge, 150, and you stagger. Beside the sap, that can be the end | Be at a corner. It goes straight on, and lies there | 4 s | 4, 2, 2 |
| **It rushes the edge, splashes in, and it's gone** | The sap's still. Then bubbles, on one side. It's **suddenly there** on that side, and sap splashes three metres ahead: 150 | Be on the *other* long side. Or stay, a stride behind where the head will be | 4 s | 4, 2, 2 |

**With the horn.** The strip's three metres wide. A lump at its head as it lands from the sap slows it to a crawl for three seconds. **Seven or eight openings.** **Cover.** Only the trough, and it kills you too. **Stand off and shoot:** there's nowhere. The farthest you can be is across the trough, about twelve metres. It crosses a strip in a second and a half. When it's hurt from beyond four metres it goes under, and four seconds later it comes out within three of wherever you are. So you get one arrow for each dive, and then the long opening, like everybody. **What it does if you leave, or shoot from the doorway or the book room:** goes back into the sap, and has its health again.

### Listens-Below

**Who.** The leader of the zealots. They're near four metres tall, with scales gone grey like bark, gold light in the cracks between, and a face that's still a person's. "Quiet. Listens-Below is listening."

**The body.** The Argonian behemoth of King of the Murkmire (`ArgonianBehemothRace`, on the werewolf's skeleton): 4.2 metres wide, 5.3 long and 3.8 tall, and it reaches 2.1. [Its record](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md) has a swipe with either hand, straight or to that hand's side; a power swipe with either; both hands together; a run that ends in a blow and knocks you flat; and a howl that bursts. *Its backhand goes forwards,* so nothing here uses it behind them. In the last stage they do only the three blows that can be started by order: the plain left, and a power swipe with either hand. The spit is a spell let go at the howl.

**5,700 health,** in three stages of 1,900: 28, 14 or 22 blows each, and two to two and a half minutes.

**The room was drawn for them.** The knot is 22 metres by 17. Out of it goes the slope, **eleven metres wide for its first eighteen metres,** and then it narrows to five at the top. They're 4.2 wide, so on the wide part there are more than three metres to go past them on either side. From the west wall to the landing's gate is 62 metres. They run at 6 metres a second (to be set: that's a little more than your run, 5.3, and less than your sprint, 7.1).

**What you have to work out:** first the slope, then the shore, then your own feet.

**How they come in.** You shut the spring, and lift the bar of the bronze door. The red floor's cracked from wall to wall, and has sunk by a hand. *There's nobody in the room, and nobody under the floor either.* You step over the sill, and the door falls shut behind you, and stays shut till it's over. So do the landing's, the lobby's and the round door. **Then they get up in the broken floor, in the middle, with their back to you.** Nine metres. Till then there's nobody to shoot, and after it there's no doorway to shoot from. *If your sheet was at 6 or lower,* they've stood up through it, and it's lying about in pieces.

**Stage one: the slope.** The floor is hard.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| One shoulder drops | **Swipes,** 100 | Past the other arm | A fin stops you being chased | 1.5 s | 1, 0, 1 |
| Up on their hind legs, both arms up | **Both hands down,** 150, and you stagger | *Forward,* past the hip | | 2 s | 2, 1, 1 |
| Down on their knuckles | **Runs** at you, 150, and knocks you flat | Sideways, late | **If they started above you on the slope they can't stop. They go on to the bottom of it, down on their hands** | 2 s on the flat. **5 s from the slope** | 1, 1, 1, or 5, 2, 3 |
| The throat swells, and gold runs up it | **Spits,** 100, as far as they can see, and it burns where it lands, three metres across, for eight seconds | Behind a fin, or to the side | On the slope it takes the ground from you | 1.5 s | 1, 0, 1 |

**The trick, with the body in it.** Go up the wide part, ten or twelve metres. They follow. Go past, on the side of the arm that's just swiped: you've three metres. Now you're below them, and they run. Sidestep. *What each attack does to somebody who's halfway through it:* the swipe is what you go past, and it reaches half of that three metres. Both hands down is the best moment to go. The run, when they're below you, is an ordinary run uphill, and they do stop. The spit makes one of the two sides useless, so look which. On the flat a warrior gets five blows out of all four attacks, so it can be won there, in six rounds. From the slope, one run gives five by itself.

**Stand off and shoot.** *They come and hit you.* From the knot's middle to the landing's gate is 42 metres, and that's seven seconds: four arrows, and then they're there. To get away you go past them, down, and that's the slope's own trick. There are two places where you fit and they don't, four metres of slope under a sheet at 18, and as much by the lobby under a sheet at 12. There they stop below you and spit, every four seconds. In four metres there's room for one burning patch, and not for a second.

**Then the roof goes.** They rear up, with both arms over their head, and howl. The whole sheet cracks across and comes down round them in a fall of gold. Behind it is the day, right down to the floor. The heat you shut in has come up: boiling water wells out of the split floor, to the knee and no higher, and all that broken gold melts in it. Six seconds, and nobody can hurt anybody. "There. It's warm. It was warm like this."

**Stage two: the shore.** The knot is molten, half a metre deep. The slope is dry. They wade, and it doesn't hurt them. It takes 22 a second from you, at half speed. **While they stand in it the gold climbs up inside the cracks in their scales, and they get well: 40 health a second.** You can see it rise, and you can see it stop when they leave.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| *You, anywhere on the slope* | **They come up out of the sap for you,** running | Go at once, and up. In three seconds they do 18 metres | **It's running down their legs, and up here it's cool. It clouds, clears and sets.** *You can see through it* | **4.5 s,** dragging their feet in their own floor | 4, 2, 3 |
| *When it cracks* | **They run on,** to wherever you are, and it ends in a power swipe, 150. Then the gold goes out of the cracks, and they go back down to the warm | Sideways, late | | 1.5 s | 1, 0, 1 |
| A shoulder drops, from the shallows | **Swipes** at the shore, 100 | Up, two steps | | 1.5 s | 1, 0, 1 |
| They howl at the sap | **The howl throws molten gold** up the shore, six metres in, 150 | Up the slope before it | | 3 s, and they're six metres off | 0, 1, 2 |

**Stand off and shoot.** *They come and hit you.* From the shore to the top of the slope is forty metres. They run eighteen, and the gold sets on them, and that's two arrows, for an archer as for everybody. It cracks. They do the other twenty-two in four seconds. While they're down in the warm an arrow does 141 every 1.7 seconds, and they get 40 back every second, so it's hardly worth it, *and you can see why:* the gold goes down when you hit, and climbs again. **The best thing the horn does** is keep them crawling for three seconds more while they're dry. About seven of the long openings.

**Then the light goes out of them.** A roar goes by under the floor, and away. The spring's broken out lower down. The water sinks through the cracks, and the gold clouds, clears and sets. **The gold goes out of their eyes, and they were seeing by it.** Eight seconds. "Dark. Quiet now. Listens-Below will listen."

**Stage three: the ear.** They're blind. They stand quite still, and *run* to whatever they hear, and hit it.

| What makes a noise | How far they hear it |
|---|---|
| Creeping, or standing | Not at all |
| Walking | 5 metres |
| Running, a blow that lands, a bowstring, a spell | Everywhere |
| **Broken sap** underfoot: six wide patches of it, glittering, in the knot and on the slope | Everywhere |
| **A bronze kettle, struck** with a blade, an arrow, a spell or the horn | Everywhere, over anything else, **once:** they beat it flat |

| What you see | What they do | The answer | Open for | Blows |
|---|---|---|---|---|
| Quite still | **Listen.** They turn to the last noise, and run at it | Within reach, creeping. Hit twice, and creep off sideways | 2 s | 2, 1, 1 |
| A shoulder drops, a long way | **A power swipe,** 150, at where the noise was | Not to be there | 2.5 s | 2, 1, 1 |
| *You've hit them three times from the same place* | **They turn round** and power swipe, 150 | Two, never three | | |
| **A kettle ringing** | They run to it, and **beat it flat:** three power swipes | Be behind them. There are three kettles, so there are three of these | 4.5 s | 4, 2, 3 |
| They run over broken sap | They hear themselves, stop, and swipe at it | Stand on the far side of a patch | 3 s | 3, 1, 2 |

**Stand off and shoot.** The room is 62 metres from end to end, and they do that in ten seconds. The first arrow tells them where. You've time for three or four more from the far end, and then they're on you, and the last one told them exactly where you are. To get clear you have to stop shooting while they're still two seconds off, and creep, across a slope five metres wide, past somebody who fills four of them. So nobody shoots from the top twice. *From the wide part it's a real way to win:* an arrow, four steps to the side without a sound, and they go by. Fourteen arrows are five or six of those, and the kettles are three of them.

**A blow from hiding is only a blow.** They're listening for you the whole time, and they know that you're there. So the first arrow's 282 and a dagger's more than that don't count in any of the three stages.

The kettles are the three that fell out of the ceiling the first time that you melted it. You walked past them to get the key. They're a metre tall and stand on the red floor, so half a metre of gold set round their feet leaves the rims clear. So does the First Tap, which is as tall as you are.

**What a clever player does.** In the dark they say, "Pull it out. Listens-Below could not." Take hold of the First Tap and hold on for three seconds. It screeches, so they have to be busy with a kettle, and there are only three. It takes 100. The last of the gold goes out of them, and for the rest of the fight they don't spin round: you can stay behind them. **They still have to be beaten.**

**It ends** after ten or eleven openings. "There. There. Now it's finished." They were alive until then. Nothing gets up. **It's quiet. Then, behind the red wall in the west, the light that you've walked past starts to beat fast,** and the wall cracks, from the other side.

**If you die** you're back at your last save. The spring's shut, and they're standing there again.

## 8. The end, and the way out

**The hollow** behind the wall is a chimney ten metres high. A rootworm is standing in it: nearly nine metres of it, as clear as glass, with the light going up and down inside. The wall of the bright stretch is behind it. It's been here for three years, and it's just woken up.

**The prize.** The gatherers' chest: 900 pieces of silver in rolls, with nine names inside the lid and a share beside each, and three potions. The First Tap, a dagger that takes health and gives it to you. (It's the spike from the floor, and it isn't as big as it looked.) Over the chest **the last sap-skin,** as warm as a hand. It's for the families at Helstrom: Jaxuul-Em, Heeshu and the apprentice Veexa-Oon, the sap-gatherers there, ask after it, and that's the hook in our records. There's nothing to choose. You beat them, take the prize and leave.

**The way out.** Put a hand on the worm. It's dark. You hear forty slow heartbeats, and roots going past. Then you're on your back in a warm pool among the reeds, in the sun, with mist on the water. *It was there when you came. It's where all that water goes, in the end.* If any of the zealots are left they've put their spears down. They heard it stop. If you want to walk, the slope's bare, and the doors are open.

**The horn, afterwards.** In any fight it slows somebody to a crawl for four seconds. And wherever people have caulked anything there's old red gum, and it holds for good. Two real places that could use it, both to be agreed: **Delta Ferry** (`delta-ferry`), where "giant leeches are in the tunnel this year": they come in by a split in the clay that somebody once mended, and you can shut it, and the ferry family's walk is dry again. **Hixinoag** (`hixinoag`), five households on one old raft: its hull was caulked by somebody who boiled sap, and the seam that's opening is theirs.

## If you come at another time

**No quest sends anybody here yet.** The one hook is that the gatherers' kin at Helstrom ask after the last sap-skin. Nobody has to have heard it, and nothing in the place says that you have.

| Who | What they find |
|---|---|
| **Never heard of it** | All of it. The horn, both keys, the knife, the ring and the apron are inside, and each is where it's needed |
| **Has heard of the skin from the kin** | The same. The skin is where it always was |
| **Takes the skin and the Tap before meeting the kin** | A later quest has to accept them as already taken |
| **Left halfway and came back in a month** | The sheet, raft, doors and dead stay as they were left. The place never resets |
| **Finished it** | A quiet root, an empty knot, and the worm still there to carry them out |

**What they might bring.** Another pickaxe, bow, horn of their own or any spell changes nothing: the sap can't be cut, a ring wants feet on something, and only boiled red gum sticks. A climbing mod is refused on the Split's walls. No potion or armour lets anybody stand in molten sap. Raw sap flakes already owned are only more of the same.

## 9. The item, and its jobs

A curved horn lined with sap rubber, held in one hand and squeezed. It throws a lump of boiled sap eight metres. Then it wants four seconds to warm the next. Every boatyard in Black Marsh has something like it, with pitch in it.

| Job | Where | Pointed out? | Does it change the machine? |
|---|---|---|---|
| Stop something that turns | The drum | By the noise | |
| Stop something that swings | The second log | No | |
| **Leave something behind** | **The raft, at any of three heights** | **No** | **Yes** |
| Hold what you have to let go of | The spring's lid | By the broken pawl | Yes, for ever |
| Glue somebody who's crusted with red | The crabs | No | |
| Slow somebody to a crawl | Anybody: 4 seconds, at a tenth of their pace. The very big, 3. Half as long each time within twenty seconds | No | |
| Ring a bell | A kettle, from across the knot | No | |
| Undo it | Hit any lump, hard | | |

On anything that isn't old and red it dries and drops off, and does nothing.

## 10. Every trap and surprise

| Room | What | Harm | Who made it, and how they get past | What there is to notice |
|---|---|---|---|---|
| 2 | Log on a cord | 237 | Zealots. They step over | A scrape at shin height |
| 2b | Voriplasm behind you | A fight | Nobody | A clean floor |
| 4 | **The nest** | A fight at the chains | You, by heating it | It hums. It's in plain sight. After the first heat there's a hole in it |
| 5 | A skin that isn't | A fight, and it starts with you inside it | Nobody | It doesn't clatter |
| 9, later | **The same log, in the place where nothing happens** | 237 | The two from the bank. They'd just gone through | The shoes have been moved |
| 5 | Beam over the chest | 237 | Gatherers. They stood at the end | A gut line where there'd be a hinge |
| 6 | False floor | 237, then a fight in the dark | Zealots. They went along the wall | A ring one shade paler |
| 7, 8 | The drum | Kills | Gatherers. They lifted the sluice at night | It's the noise in the room |
| 7 | **Two people in the maze** | A fight, from two sides | They heard it stop | Cups, ringing |
| 10 | Two logs | 237 each, and the river | Zealots. They waited, or went by before they hung them | Wait and watch |
| 11 | Three husks | A fight with three, one by one | Nobody | They've split |
| 11 | The First Tap | 100 | Whoever drove it | Hand-shaped stains |
| 16 | The Old Drinker | A fight | You | It's asleep in there |
| 16 | The loop of chain | 100, and a stagger | Nobody. It's the joke of the first winter | Boards worn bright |
| 17 | Two crabs | A fight, from both sides | Nobody | Swept arcs, seen from above |

**What sets each surprise off, and where everything is.**

| Surprise | Set off by | Where the thing is | Where you are | Can you see it happen? |
|---|---|---|---|---|
| The husks fall | The first melt | In the sheet, then on the knot's floor | At the chains, behind an orange sheet | No. You hear them |
| The snare in 9 | You've got the horn, and you're in the bar room | Across the long arm of the road | Two rooms away | No |
| The nest | Hot water at 11, for the first time since you got the horn | On the lobby stair, six metres from the chains | At the chains | Yes |
| The two in the store | You take the key from its hook | One in each lane | In the closet, round two corners | No |
| The wall in the west | Listens-Below is beaten | Where it's always been | In the knot | Yes, all of it |

**Cover, for the whole place.** Plenty on the bank, and none for the last ten metres. None on any road. The store's nothing but cover, and it's theirs too. The den gives you four honest posts, and the hall gives you a trough that kills you. Then the knot has three fins that last, then a slope, then only silence.

## 11. The times

A walk is 1.1 metres a second, a run 5.3, a sprint 7.1.

| What | Metres | Seconds |
|---|---|---|
| Up or down one step, with everything that moves | 6 | 6 |
| Cold | | 2 |
| The plug, from the top | 17 | 8 |
| All the pulls of the hardest puzzle | | 42, in four goes |
| From the round door back to the chains, when it wouldn't open | 150 | 28 |
| From the chains to the upper ring, over the sheet | 32 | 6 |
| From the chains to the pier, over a sheet at 12 | 35 | 6.6, or 4.9 at a sprint |
| From the chains to the low door, down the slope | 70 | 14 |
| From the low door to the round door | 95 | 18, and the logs |
| Between the two logs | 7 | 1.3, with two to spare |
| Along the raft | 5 | 1 |
| Down the slope, them after you | 20 | 3.8 for you, and less for them |

**How the two and a half hours are made up,** as a guess until it's been played: the bank 15 minutes; the roads and their traps 25; standing at the chains and thinking 35; the three bosses and dying to them 45; the store, the loft, the crabs and the wasps 20; secrets 10. **Loud and quiet:** loud, quiet (3), puzzle, loud (11), quiet (9), loud (10), puzzle, one opponent, quiet (9), loud (7), the hardest puzzle, loud (4), one opponent, loud (17), silence, the end. **The low road is walked twice by somebody who gets the night gate right, and four times by somebody who doesn't:** there, back when the door won't move, there again, and back with the horn. The first two are a hundred and fifty metres each. The last has the snare, the store and the closet on it. That's how the third walk earns its place.

## 12. Can we build it?

**In short: yes, after eight trials, and with nothing that needs a plugin of our own.** Both readers of round 3 said that the machine and the room can be built, and named nine things that had to be put right on paper first. They've been put right here. Nobody ever stands on anything while it moves. Nobody but the player ever walks on the sheet. **None of it has been tried by us yet.**

*Measured* is [what's in Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md). *Moving* is [how things move](../../../../../docs/research/skyrim/moving-things.md).

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| **A chain works something in its own room** | Our quest form refuses this (`tools/questform/rules.py`, 1084), and our place builder writes no such link (*moving*, 73 to 77). It's work on our tools, and every dungeon with a lever needs it | To be tried first | None |
| **The sheet goes up and down** | An orange sheet with no floor in it, **in three pieces,** one for the knot and two for the cleft, is moved by a script between four heights, as Nchardak's water is (`DLC2dunNchardakWaterPlane.psc`; *moving*, 161 to 164). It's made as long as the top height needs. Lower down, its end goes into the wood of the slope, and nobody sees that. **For that the walls have to be plumb between 5 and 18 metres, to well under half a metre,** and a lip of drips hides the joint. Where the shore comes at each height a strip of the same drips lies across the slope, and steam follows the edge while it moves. At 18 it lies half a hand below the landing. Six metres in six seconds is 70 units a second, which is the fastest that we've read of anywhere else | **Made of known parts, the first of two** | It fades out at one height and in at the next, behind steam |
| **It's a floor, and then it isn't** | The same clear sheet, with a real floor in it, stands at all four heights, and all but one is switched off. It fades over two seconds. The floor's there before you can reach it | Skyrim does it. To be tried | |
| **Things in it** | It's a metre thick, and the husks, kettles and key are in the first one only, sticking out of the underside. The raft's a thing of its own | Known | |
| **It's hot** | An unseen floor a hand under the surface while it rests. A script asks twice a second whether you're in the Split and at that height, and you're dead the first time that it says yes. It's several boxes, because a box can't bend, and the landing, the ramp, the pier and the doorsteps lie outside them all. Boiling water's the same script. Somebody on the stuck raft stands above the boiling water. If the sap's at 12, they'd be in it, and no gate lets them get there. In the last fight it's the same script with 22 a second in it | Known | |
| **The water** | Three pieces of black water move under it, and stop a hand below the underside. Its boxes stay inside the walls, and there's none under the den, the shed or the lobby. It's black so that there's never more than one clear thing in front of another. Steam lies on it when it's hot | Skyrim does it | |
| **The crack under your feet** | A thin picture laid over the floor. The floor isn't changed | Known | |
| **The raft** | Five rafts that never move, all one model: aground, at 6, at 12, at 18, and on its line. One's switched on. *Stuck* is the one at that height, with the lump switched on, and it stays when the sheet goes. *Tied:* the one at 9.5 is switched on while the sheet, a metre thick, is going past it. *Awash* is only where its deck lies: a hand below the sheet's top. While anything moves it's behind an orange glow. Five metres long, where the ramp and the pier are 5.5 apart and the Split is eleven wide | Known | |
| **Going up a rope, down a chute, off with the worm** | You use the thing, the screen's dark for a second, and you're there. One script for the raft's rope, the rope in the hole, the chute and the worm. *Nobody's asked to climb a rope or a peg* | Known | |
| **You can see into the red floor only from below** | The red floor is solid to the eye. When you're down there it's changed for a clear one, with the figure under it | Known | It's always dark, with an outline |
| **The night gate, and the arm** | Two settings each. The gate's asked by the machine's numbers | Known | |
| **Doors that the water shuts, and the two gates by the raft** | A door that asks the machine's numbers, and says why it won't open. The pier's gate asks from outside: is the sheet hard at 12, or the raft stuck there? *It rests on no distance, so nobody has to measure a jump* | Known | |
| **A chain that's held** | You take hold, and you can't walk till you let go. The water moves while you do | Known. The same script as the lid's wheel | The water moves behind the landing's gate, which shuts till it's done |
| **The trough** | The orange and the clear sheet again, smaller | The same | |
| **It's how you left it** | The numbers are kept in a quest, and the dungeon's marked never to reset. On a load everything's put at its height at once | Skyrim does it. To be tried halfway through a change | |
| **Wasps in husks** | Skyrim's flying chaurus waits in a cocoon that bursts when somebody comes near (*measured*, 890 and 917). *Curse of Cipactli* has one of its own, 2.8 metres at our size, with a dive that staggers, a stinging blow and a swipe either way. They keep to the slope, the knot and the landing. They need a wasp's colours | Skyrim does it. The skin's to be made | Its own colours |
| **The nest** | A box and a condition. Two are switched on inside a grey shell | Known | |
| **Voriplasm as a skin** | It's switched on behind a still skin | Known | It lies on the floor behind it |
| **The two in the store** | Switched on in the lanes while you're round two corners | Known | |
| **Counts-the-Cups** | A person with a one-handed blade, who fights as people do, and has no heavy blow of their own. A script counts each cut as it comes, with a line for it, and orders only the fifth, which is a power attack | Skyrim does it. To be tried: that one order | "Five" is said when a heavy blow of their own begins |
| **They shut their door on an archer** | They go to the door and shut it, and their health's set to full while it is | To be tried: walking anywhere while they're being shot | The door slams by itself when an arrow comes from outside, and they're back by their bed |
| **The Old Drinker's dive** | It rushes at the edge, there's a splash, and it's switched off. Bubbles. A splash, and it's switched on at one of **eight** spots round 38 metres of edge, so there's always one within three metres of you. It can't be killed while it's under | Known. A short trial that its health comes back the same | |
| **The crabs** | Skyrim's giant mudcrab with a red skin and a lot of armour. A power attack goes through more of it. *Glued:* a lump, and it's slowed for good | Skyrim does it | |
| **The horn on a red place** | Use the place with the horn in your hand. That's certain. A shot that does it from eight metres is a trial | Known, the plain way | |
| **The horn on somebody** | A slow, down to a tenth of their pace, with a shell at the feet for show, and half as long the second time. Skyrim's own traps slow by half for three to five seconds (*measured*, 365 to 367) | Skyrim does it | |
| **Listens-Below, three stages** | A new actor for each stage, with the same body and only that stage's attacks. The first two can't die. The change is hidden by the ceiling coming down, and then by the dark. **In our copy of the giant two things are changed:** the rests between the howl (15 seconds) and the power swipes (10) are nought, and the two sprinting blows, which knock you flat and are never used in the record, are switched on | A mod does it: the hydra that we hold is four actors. To be tried, and it's the first job of the next big session, for every boss | One actor, who gains attacks |
| **They can't stop on the slope** | When a run starts from above, and only then, they're made to stagger at the bottom, by a box across the slope's foot. *The knot and the slope are one room, with no step between them* | Known | |
| **The sap sets on them** | A box on the dry slope. Three seconds in it, and they've the horn's own slow, with a clear shell on their legs | Skyrim does it | |
| **The knot goes molten** | The orange sheet's piece for the knot, at its lowest height, and the same script. While they're in it they get well, 40 a second, by the same script again | Known | |
| **They spit at somebody they can't reach** | A box at the top of the slope and by the lobby. While you're in it they stay below, and the spit's let go by order | To be tried: standing still while they're being shot | They walk up and down below, and the spit comes from the script |
| **Blows from hiding don't count** | An ability on the giant that takes the extra away | To be tried | They count, and the last stage is shorter for somebody who creeps |
| **You can go behind them** | They turn, and use a power swipe. The backhand in the record goes forwards | Skyrim does it | |
| **They go to noises** | They're blind in the record, and *told* where to go: a script notes the last run, blow, shot, patch or kettle. `mechanics.md`, 296, says not to trust a creature's own hearing, so nothing here does | **Made of known parts, the second of two,** and the least sure thing in it | They can see, at half speed. The kettles still turn them |
| **The ceiling comes down** | While it howls. The sheet's switched off, with dust, and heaps of broken sap are switched on. If you're standing on one, it waits | Known | |
| **The wall cracks, the worm** | A red wall is switched for a heap. The worm's a still thing with a light in it that swells. You touch it, and the screen's dark | Known | |
| **Logs, cord, drum** | Skyrim's swinging blade, its mace on a cord, its blades on a rail, with one new log and one drum. The pull chain is ours too, because Skyrim's is a Nordic one | Skyrim does it. A new shape on a moving model is to be tried | One log |

**"Made of known parts" is two things:** the sheet over a slope, and sending somebody blind to a noise in the middle of a fight. The other four of round 4 have gone to their plainer versions, or were never in doubt. A hold is a slow. A set order is one order in five. The dive is a thing switched off and on. The stages are a new actor each time.

### The whole bill, line by line

| | How many | What |
|---|---|---|
| Work on our tools | 1 | The chain and what it works |
| **New models that are the place** | **35** | Bank: root's end, ridge, shelter 3. Road: straight, bend, hollow, stair, the bright stretch's clear wall 5. Tapping roof 1. The Split: three stretches of wall, slope, lip, roof 6. Knot, red floor, fin 3. Landing 1. **One square bay,** which makes the closet, the book room, the bar room, the lobby, the raft shed and the loft 1. A hanging skin 1. Pier 1. Cup stack 1. Den 1. Hall, trough 2. Spring house, basin with its coil 2. Breach, strand 2. Chimney 1. A wooden door, a bronze door 2. A run of taps and pipe 1. A wide gate, which is the landing's as well 1 |
| **New models that are switched or moved** | **35** | Orange sheet 3, clear sheet 3, black water 3. The unseen floor 1. The crack 1. Raft 1. Arm, gate, bar 3. The trough's two sheets 2. Husk whole, husk split, nest 3. A lump, a shell for feet 2. Drum, log, cord 3. Kettle, a heap of broken sap 2. The clear red floor, the figure under it 2. The red wall 1. The lid, the wheel 2. Pull chain, ring 2. The worm 1 |
| *Of those, on Skyrim's own moving models* | 4 | Drum, log, log on a cord, pull chain |
| **New scripts** | **14** | The machine. What's hot. Doors that ask it. The trough, and the loop. The dive, with its eight spots. Red places. Slowing somebody. Things that come when you're near or when something's changed. Counting, and the door. The boss's stages. Its slope and its shore. Its ear. Holding on for a time (the chains, the wheel, the First Tap). Going somewhere by using a thing |
| Records of creatures | 10 | Zealot with a spear, with a bow, voriplasm, wasp, crab, leech, Counts-the-Cups, the giant three times. The fish are Skyrim's. The worm's a still thing |
| Things to hold or wear | 5, and 5 small | Horn, First Tap, Small Share, ring, apron. Two keys, a jar, the skin, a cup |
| Plugins of our own | **0** | |

**Round 4's reader counted 38, 37, 14 and 10. This is 35, 35, 14 and 10,** with the pier's gate in it. *By that reader's cuts:* the beam over the loft's chest is the log again. The loop is the lid's chain, switched off. The rail is a run of the pipes, with the lump on it at three heights. The slope of rock by the river is a piece that we have. *By mine:* the ramp is the road's stair, and the pier's gate is the night gate. *What went:* the dry cupboard, with its water. Four square rooms that were four models. *What does two jobs:* one lid, in the hall and on the spring. The First Tap in the floor is the dagger, made bigger. The strip of drips on the slope is the lip, laid flat. The skin over the hole and the last skin are the ones from the loft. The raft's line is a rope that we hold. The nest's hole is a dark patch on it, and the split red floor is the crack, made bigger.

**If more has to go:** the drum (a gate that you stick shut), then the nest, then the loft. **Never** the Split, the drain, or the raft.

**To be tried first, in this order:**

1. A chain that works something in its own room, held down.
2. **One sheet in three pieces, and one of water, at four heights over a slope.** *Look:* from above, from below, and along it, and whether the raft's slats show in the orange. *Time* how soon the sap kills. *Move:* 70 and 105 units a second, and 150 for the drain. *Stand* on the hard one, in the molten one, and in the lobby while the water's behind its door. *Swim. Save* halfway. If only one trial's ever done, it should be this.
3. How far a player jumps, at a run, at a sprint and with a jumping spell. *For every dungeon. Nothing here waits for it.*
4. A person and the giant, told to stand, or to walk to a door, while they're being shot.
5. One stage changed for the next, with one enormous blow, and a save in the middle. Then the giant running down the slope, stopped at the bottom of it, and turning on somebody behind.
6. The giant, blind, sent to a noise.
7. A person who's told to do one heavy blow.
8. The leech's health, before and after a dive. A wasp on a narrow stair, made two and a half times as big as it is. One log's shape on a moving trap.

## 13. How it was checked

- **The plan checker** finds no fault: 42,701 states, and again with every climb. The end can be reached, nobody can be shut in, and nothing that's called needed can be left out. No two rooms run into each other, and the water has boxes of its own that no floor is in the way of. The ramp is in the plan, and it's how a swimmer under a high sheet gets out.
- **Every "no" in the plan has a reason that the player can see, and a time.** The list's in `model.py`: how long you have, and how long the crossing takes at a sprint. The program lets each one through in turn and looks for the shortest way again. The table's in `answers.md`. **Nothing that guards the hall rests on a distance, and nothing on a race.** A sprinting jump is taken as 6.7 metres.
- **Every height is written once,** in `heights.py`. The plan, the model and the tables here are made from it.
- **The quickest way through never enters** the side hollow, the loft, the hole, the river or the ninth cup. So four of the nine things worth having are off it, and the ninth cup is one step off it.
- **The version for playing** is `major.js`, written from this design at its full size. `major.play.txt` plays it from the bank to the end with nothing but what the program itself can do.

## 14. What changed since the last version

- **A chain has to be held till the water's arrived.** So nobody can race it.
- **Molten sap at rest kills in half a second,** and not in 2.6.
- **A gate of bars stands on the pier's end,** and only somebody standing on something can lift it. **The shed's gate is shut by a sheet at 12,** as the water shuts every other door in here. Between them, nobody can jump, wade or swim to the hall.
- **The hanging chain's gone.** The lower ring is out of reach from the sheet at 6, jump and all.
- **The ramp is drawn.**
- **The last boss comes to you.** There's nobody to shoot till the door's shut behind you. In stage two they run on when the gold cracks. A kettle rings once, and then it's flat.
- **Two known parts, where there were six.**
- **The comparison is in a file of its own.**

## 15. If the guide got in the way

- **"Compare it before you draw" was the most useful line in it,** and it came a version late for me. It should be the first thing on the page about major dungeons. The table took an hour, and it gave me the slope: I asked, of each likeness, "what would a root do here?"
- **"What does it look like when it isn't a room?" would help.** The guide asks for shapes. It doesn't say to go and read what the thing is really like. Twenty minutes with foresters gave me a better building than three versions of my own ideas.
- **Two-state bolts found real faults, and one that was about to be built.** But then every short way that stays open has to be played with everything else, and the plan grows. The checker took it. A person couldn't. The guide should say plainly that nobody should trust their own reading of this.
- **A machine that can be left in any state costs more in the last room than anywhere else.** Four of the checker's complaints were about somebody arriving at the bottom with the machine in a state that I hadn't thought of. I'd add a line: *for the last three rooms, write what each looks like in every setting of the machine.*
- **"Nothing holds back the first half" may be a rule worth having.** All my versions had a part missing until the middle. Giving the player everything at once made the first puzzle better, and I'd only kept the missing part because dungeons have one.
- **"The plan's no needs a reason" is the best line added since round 2.** I'd go further, and say *let each one through and see what happens.* It took twenty lines, and it told me which pictures the whole place rests on.
- **A cure that's a picture isn't a wall.** In round 4 I shut two short answers with one fact, that the raft lies awash, and it was a good picture. It stopped nobody who ran. A reason that the player can see is half of a "no". The other half is something solid, or a hand that's busy.
- **Keeping what the player sees apart from the answers is harder than it sounds.** The key to a map gives away half of them. The guide should say that the player's view needs a map of its own.
- **Seconds for an opening still rest on how long a blow takes,** and nobody has measured it.
- **It's long.** A one-page list of questions to ask of a finished design would be used more than any chapter.
