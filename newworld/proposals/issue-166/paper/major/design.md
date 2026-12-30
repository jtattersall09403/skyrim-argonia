# Bled Root: a major dungeon on paper

**In a sentence.** The hollow root is full of old sap that behaves like candle wax: hot water melts it and floats it up, cold water sets it hard, and then it's your floor. Or your roof.

This is a proposal. No place record, quest, lore or built thing has been changed. **This is the fourth version, for round 3.** The building is new. What's kept is the sap, the hardest puzzle, the story and the last fight's ear. `rounds.md` answers each fault of round 2.

**If you're reviewing the puzzles, stop here** and read [views.md](views.md) first. It has what the player sees and no answers. The answers are in [answers.md](answers.md), and from here on this page gives them away.

| File | What's in it |
|---|---|
| `plan.svg` | The plan to scale, one drawing for each height |
| `maps.txt` | Every map on squares of one metre, twice, with what's in it and with its heights. Three cuts through the building from east to west |
| `plan.py`, `plan.json` | Every room's place, floor and ceiling, for the plan checker |
| `model.py` | The machine and every door as data. It finds the shortest answer to each puzzle, and how often play at random gets there |

## 1. What it is

**Place.** `outpost-1-m75`, Bled Root, on a river bank in Murkwood, north-east of Helstrom. **Kind.** Major. It leans to thinking. **Danger band.** Lethal (D5), for a player of about level 50. **Length.** About two and a half hours the first time, and forty minutes for somebody who knows every answer. **Size.** 23 areas. **Deaths, very roughly.** Twenty: half in fights, and the rest in traps and in the sap.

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
| **New, to be agreed** | The hot spring. That Hist sap melts and floats, and that boiled sap doesn't melt again. That what's set in it goes on living, very slowly. The horn. That wasps bore in dead roots, and that these are here. That the zealots' leader and the behemoth are the same person. Counts-the-Cups, and what they did. The worm behind the knot |

### The seven answers

1. **What will somebody tell a friend?** "I made a floor out of amber and stood on it, and pulled the water out from underneath. Then I walked down under it, and it was my ceiling, and there was a face in the ground."
2. **The best moment, and where.** On the sheet over the knot, the first time, when you pull the ring in the far wall and the water goes out from under your feet. The light sinks with it, down and down, and then you can see the bottom. You can't miss it: nobody can reach a ring except from a floor that's hard.
3. **What it looks like from the door, how it's lit, and the shape that's only here.** A split: a cleft sixty metres long and seven wide, bent like a slice of melon, with one line of daylight along its roof and a slope for a floor. Across it lies a dead level sheet of gold. *Everything in the place is a level line against a slope.* So you always know how high the sheet is by how far along the slope its shore lies.
4. **What it sounds like, and where the sound stops.** Water behind the wood, all the time. Wood chopping, somewhere. Sap ticks as it sets. The chopping stops when you stop it, and then somebody comes. The water stops when you shut the spring, and that's how you know that you can't undo it.
5. **Who's in it, and what they want.** Six people outside who want the root left alone. One old gatherer who wants it to be asleep. One enormous person who wants it to be over. Wasps, which want it to be dead: that's what they lay their eggs in.
6. **The prize, and would you walk back for it?** A horn that sticks people to the ground. The last living sap. Yes, for the horn.
7. **What does the player do here that they don't do anywhere else?** They make the floor they stand on, put it where they want it, walk under it, and leave one part of it behind.

### The story in the things

- **The taps.** Low on the root they're a metre apart, and higher up they touch. The people who drove them had stopped being careful.
- **Red sap and gold.** Raw sap is gold. Sap that somebody has boiled is as dark red as a garnet, and it never melts again. The gatherers boiled it, for caulking. Every Argonian knows that you don't do that.
- **The hot pipes** are newer than everything they go through. When the root ran thin, they led a hot spring into it to loosen the last of the sap, and that finished it.
- **Scorch marks** fan out over the red floor of the knot from a pipe in its north wall. Somebody poured it, from the hall.
- **Small stools, a frog on the wall, a row of small shoes** set down in pairs. Families lived here. They left walking, on one day.
- **The sun with a line through it** over the night gate, and a row of small hand marks at a child's height on the post.
- **The tally book,** in 15: "Nine cups today from nine hundred taps. The minder came down from Helstrom and stood with a hand on the wall for a long time. They said that it's finished. I asked how they knew. They said, how do you know when anybody is? Counts-the-Cups says that it's sleeping."
- **The cups in the den** have a number each in chalk. The last is 4,106. On 4,031: "The big one is in it too now. It's quieter."

**What happened, in order.** *Three summers ago* the root died, and the families left. Counts-the-Cups wouldn't. *Last summer* the zealots came, when the floor stood at the lowest height and the low door was open, and they hung their snares down the whole road, as the record says. Their leader went on alone to pull out the First Tap and let the root be dead. They couldn't. They drank the last of its sap, to hear it once more. It made them into this, and nothing answered. They lay down with an ear to the floor. *That night* Counts-the-Cups found them there and poured three years' boiled sap over them. It set. Then they locked the low door, laid the key on the sheet, melted it and floated it all to the top, and went home the long way: out by the bank, and down the hole in the marsh where the river falls in. So the key is in the ceiling, and nobody can go down there again. *This spring* a flood brought the bank down over that hole. Counts-the-Cups still gets their fish from the river, by a door that's barred on their side.

So the zealots had an open door. The hole that Counts-the-Cups used is shut. And everybody in here is holding on to something. *Shunatei* is the word for it, and you walk in to take things.

## 2. Compared with the worked example, before anything was drawn

The guide's own major dungeon is the Root Cistern. Round 2 found six or seven of its jobs done the same way here. I made this table first, and then the building.

| Job | The Root Cistern | Bled Root now | The same? |
|---|---|---|---|
| **The building** | A round well with three rings, and a way winding down round it | A long bent cleft with a slope for a floor, and a round room at its low end. No rings, no ledges. The roads *cross* it, at three heights | **No** |
| **How the machine is read** | How full the well is | Where the shore lies on the slope. The sheet's a floor, a roof and a lid, and all three are used | **No** |
| **What you see on arriving** | Down, through clear water, to where you're going | Across, over a shining floor that you can walk on at once, to a door on the other side. What you want is hanging in the ceiling over the knot, and you'll see it from below later | **No** |
| **What holds back the first half** | The well can't be emptied: the drain has no handle | Nothing. You have the whole machine from the start. You don't know how to think with it | **No** |
| **The middle** | Drowned stairs and floats | The night gate, which opens only for somebody who's *under* a low floor | **No** |
| **The miniboss and the found item** | A gate drops. The Keeper uses the crank on you. You take it, and it lets you out | You open the way to an old person in their own house, by your own cleverness. They fight with a knife, and count. They have the horn on their back and won't use it. You find out why at the end | **No** |
| **The great key** | Past a second, harder guardian, in a half-drowned room | There's no great key. The way on is a lid in the floor, and its weight is on a chain round a sleeper's neck | **No** |
| **The hardest lock** | Two things want the well full and empty at once. Something you left filled does one of them | Two things want the same height hot and hard at once. Something you left behind does one of them | **Yes, the same kind of problem.** Every reader has said to keep it. The answer isn't the same |
| **The last boss** | A huge creature in three stages. The floor changes. The player works sockets in the wall. Raised stones to stand on. What it charges into breaks | A huge person in three stages, which the guide asks for. A slope that it can't stop on. A shore that moves up. Then a dark in which you win by being quiet. Nothing is worked, stood on or broken | **In having three stages, and a floor that changes once** |
| **Small creatures** | Leeches, and a crab at the bottom | Wasps, voriplasm, blind fish. Two crabs. One leech, and it's a miniboss | Partly |
| **Keys, and the way out** | Three that fit any door. A hoist | Two, each with its own lock. A worm | No |

**One is the same, and one is half the same.** Two is the most that's allowed.

## 3. What was studied, and what was made of it

**The question for this version** was how great dungeons are put together when they aren't a well.

| Where | How it's put together | What became of it here |
|---|---|---|
| **[Temple of Time, Twilight Princess](../../../../../docs/research/dungeon-design/v2/zelda-dungeons.md)** | A climb, and then the same rooms again on the way down with something new in hand | The low road is walked three times. Each time it's a different road (section 6, room 9) |
| **Snowpeak Ruins** | A home, not a temple. A courtyard in the middle is crossed again and again, and each crossing opens another part | *The heart of it.* The Split is the yard. You cross it over the top, at the middle, at the bottom and underneath. It was people's home, and its doors make sense as a home's doors |
| **Ancient Cistern** | A huge thing in the middle is lowered on to what you couldn't reach, and raised to get at what's under it | The sheet as a roof, and under it a gate that wants it low |
| **The Sandship** | One switch changes the whole ship | One machine, in one place, with the whole of it in view |
| **Goron Mines** | Nearly a line, and nobody minds, because each stretch asks something new | The road isn't a maze. The thinking is about the Split |
| **[The Great Hollow](../../../../../docs/research/dungeon-design/v2/ds1-levels-a.md)** | The inside of one dead tree. "No architecture at all: a living thing as the level" | A slope, a crack, a knot, a wormhole and a pocket. The only right angles are where the gatherers cut some |
| **Water Temple, and two essays about it** ([one](https://hapticfeedbackgames.blogspot.com/2014/10/water-temple-analysis-part-1.html), [two](https://icewyrmgames.github.io/examples/the-puzzle-structure-of-ocarina-of-time)) | A block moved at one height is used at another. Its middle looks the same all round, and people get lost | *Kept:* the boat. *Avoided:* here one end is high and bright and the other is deep and red, so you always know which way you're facing |
| **Stone Tower** | The whole place is turned over to get one thing where you want it | A floor that's a roof when you come back |
| **Lost Izalith** | A wide floor that burns. The most disliked part of the game | The burning floor is one stage of one fight, and there's dry ground at the edge of it |
| **Nchardak and the Forgotten Vale, in Skyrim** | Water at numbered heights. Creatures frozen in the wall, some of which break out | How the Split and the wasps would be built |

**What a root is like inside.** It isn't a pipe. It's rings of wood, laid on year by year, dead in the middle and alive at the edge ([heartwood](https://extension.psu.edu/what-is-heartwood-in-trees)). Two of the rings can come apart, along the curve, and foresters call it [ring shake](https://research.fs.usda.gov/treesearch/14696). In resin trees the gap fills: a **pitch pocket** is "a lens-shaped space in the wood", between two rings, with resin in it ([Somerville](https://www.scionresearch.com/__data/assets/pdf_file/0018/59220/NZJFS1021980SOMERVILLE439_444.pdf)). Wood wasps bore into dead wood and lay their eggs there. **So this isn't a well that somebody dug in a root. It's a pitch pocket, sixty metres long, and it was full when the gatherers found it.** That gives it its bend, its tapering ends, its slope, and the sap.

**Variants looked at and dropped.** *Of the building:* three separate shafts joined at the top (nobody could keep three sheets straight). A spiral (it's the well again). A root lying flat with rooms like a train (nothing to look back at). A sheet that stands upright, as a wall (nobody can read which way it moves). *Of the machine:* a mould that sap runs into. Two sheets in one cleft. Pushing a block that's set in the sheet. A lake of molten sap with planks (Izalith's mistake). Racing the sheet up the slope (a clock, with no thought in it). Riding the sheet in the boat (a moving floor under the player). Spraying sap wherever you like. *Of the gate:* a gate that floats up with the water, which would let anybody swim in. A gate that's weighed down by the sheet lying on it, which is the same thought and looks like a lever.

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

**It's six facts, and nothing flows.** Where the water stands (0, 1, 2 or 3 steps). Whether it's hot. Where the sheet is. Whether it's molten. Whether the boat's in the sheet, stuck to the wall at a height, or hanging on its line. Whether the line's tied. Each pull goes from one state to the next, always in the same way, in six seconds or so.

| Pull | What it does | Why it can |
|---|---|---|
| **Up,** red, on the landing | Boiling water rises one step. If it touches the sheet, the sheet melts and goes up on top of it. When the Split is full the chain's slack | It opens the pipe from the spring |
| **Down,** black, on the landing | Hot water goes down one step, and a molten sheet goes with it. If the water's cold the chain's slack | It lets the water back by the pipe it came by. Grey shuts that pipe |
| **Cold,** grey, on the landing | The water that's there turns cold, and a molten sheet sets where it is | River water runs in at the top, the hot runs out by the same pipe, and then both are shut |
| **The plug,** by a bronze ring in the knot's far wall. There's one above each of the three heights, on one wire | All the water goes, hot or cold. A hard sheet stays | It lifts a bronze plug in the bottom. The gatherers put the rings there so that *nobody could empty the Split except from on top of a sheet that was hard.* That's how they knew that it was |

**There's a second handle on the plug,** in the spring house, for whoever's down there. If the sap's molten when you pull that one, it comes down with the water, and the last of it sets on the bottom.

**No chain works while something is moving.** None can be pulled by anybody but you.

**What it was for.** The gatherers cleaned the sap by it. They melted the day's sap on hot water, and the dirt and the bronze sank out. They floated it to whichever floor was to work it, set it, let the water go to save the heat, and walked out on it with knives. 18 is level with the skin loft, 12 with the hall and the boat's ramp, 6 with the low door and the cup store. At night they let it down to 6 and slept under it, warm, in the den. It wanted two people. You're on your own.

### The heights, all in one place

Metres above the floor of the knot. The ground outside is at 29, and the river's top is at 28. The roof of the Split is a ridge of dead wood that stands out of the marsh, at 31, and that's where the daylight comes in.

| Step | Top of the water | Top of the sheet | Where the shore lies | What's level with it | What's shut by the water |
|---|---|---|---|---|---|
| 0 | none | 0.5: the last of the sap lies on the red floor | The knot's edge | Everything at the bottom, half a metre up | Nothing |
| 1 | 5 | 6 | 37 metres along | The low door | The round door, the bronze door, the night gate's inner door |
| 2 | 11 | 12 | 49 metres along | The hall's doorway, the ramp of the wide gate | And the low door, the lobby's door, and the ninth cup's panel |
| 3 | 17 | 18 | 60 metres along | The landing, the loft | And the hall's door and the wide gate |

**Every way into the Split below 18 has a door, and every door opens into the Split.** So the water shuts it, and the more there is, the harder. The gatherers built it like that on purpose. When the hall's doorway is open at 12, the water's at 11 or lower.

**Every wall of the Split leans in at three places,** where a lip of old red drips stands out half a metre. They mark the three heights. Nobody can climb past one.

### Following what runs

| What | Comes from | Its highest | Goes where | When it stops |
|---|---|---|---|---|
| **Hot water** | The spring, at -2, in the spring house. By its own pressure it could reach 19 | 17 | Back down its pipe, or out by the plug to the lower river | When you shut the lid. It finds another way out, *into the lower river,* and you'll see that on your way home |
| **Cold water** | The marsh, at 28, by a pipe down the back wall of the landing | 17 | The same | It never does, and nothing needs it to |
| **The heat of the trough** | A closed pipe that goes in at 10, under the trough and back. Hot water at 11 or higher goes round in it by itself. *Nothing pours into the hall* | 10.5 | Back to the Split | When the water at 11 is gone, or cold. The trough's hard again in six seconds |
| **Molten sap** | Rides on the water | 18 | It never goes down the plug. The hole stands a hand higher than the red floor, so the last hand of water stays in the knot, and the sap sets on that | |
| **The drum's water** | The marsh, by an old wormhole at 8 | 8 | Under the closet's floor, and down an old bore to the lower river | You stop the drum, and it runs on, past it |
| **The lower river** | The fall in the breach, from 28 | -9 | On, underground. A shelf and a stair come up out of it | Never |

**The plug's hole** is in the knot's floor, under the red. Nothing melts there until the last fight, and by then the plug's shut.

**What an Argonian can do in cold, still water.** Swimming is allowed. I looked at every setting.

| Setting | Where you can get in | What you can reach | How you get out |
|---|---|---|---|
| Water at 5, sheet at 12 or 18 | The slope | The knot, drowned. Its three doors are pressed shut. The low door's sill is a metre up, and leans out | The slope |
| Water at 11, sheet at 18 | The ramp | The hall's doorstep, a metre up, leaning out. **The dry cupboard** | The ramp. The slope too, but the sheet's lid is on it |
| Water at 5, 11 or 17, with the sheet lying on it | Nowhere. It's a lid | | |
| Boiling, anywhere | | It kills as fast as molten sap, whatever you're wearing and whatever you've drunk. In the boat you're out of it: the keel's a hand above | |

**Nobody can be shut in.** Wherever the water stands there's a slope or a ramp out of it.

**What molten sap does.** An unseen floor holds you, up to the shins, and 2.6 seconds later you're dead, whatever your level. Get off sooner and it stops. The landing, the ramps and the doorsteps are left out of it. If you fall in while it's moving it's over at once.

**What hot water touches, and what happens.** The great sheet and the trough are raw, and melt. The red floor, what the horn has stuck, and the husks round the wasps are boiled or chewed to red, and don't. The dark wall of the bright stretch (9) never touches the water at all.

## 5. The rooms, compared

The maps use one set of squares: x runs east and y south.

| | Room | Size, height | Shape | How you move | Light | What's done |
|---|---|---|---|---|---|---|
| 1 | River bank | 46 x 22, open | A strip of mud with a house of a root in it | Round cover, then a dash | Day | Get past four |
| 2 | Upper road | 27 x 4, 4 high | A pipe going down | Watching your feet | Both ends | One trap |
| 2b | Side hollow | 6 x 6, 4 high | A pot on its side | In, and out if you can | None | Leave it alone, or don't |
| 3 | Tapping room | 12 x 12, 7 high | A tent of roots | Round it | Full sun through a thousand taps | Look. It's a rest |
| 4 | Landing | 15 x 7, 4 high | A gallery | You stand and think | The Split's | Set the floor |
| S | **The Split** | 62 long, 5 to 10 wide, 31 high | A bent slice with a slope | Over it, under it, along it, up it | One line of day, through gold | Everything |
| 5 | Skin loft | 19 x 11, 4 high | Low, cut in strips by hanging skins | Pushing through blind | Brown | Find what isn't a skin |
| 6, 6b | Low road, and the hole | 5 x 8; 6 x 6 | A bend, and a pot under it | Don't fall. Then climb out | None | A trap, a fight in the dark |
| 7 | Cup store | 18 x 11, 5 high | A maze of crooked lanes | Round corners | Specks | Quiet the first time. Hunted the second |
| 8 | Closet | 10 x 9, 5 high | A square room behind a drum | One way in | A glow | Turn round |
| 9 | Bright stretch | 25, then 30 | A long L, 4 high | Straight | The worm's | Nothing. It's a rest |
| 10, 23 | Breach, lower river | 22 x 16, 24 high | A torn hole with a fall in it | Along a strand, over a drop | Green day from far up | Time it |
| 10b | Bar room | 9 x 6, 3 high | A lobby | Through | A lamp left burning | Think |
| 11 | **The knot** | 23 x 17, 31 high | A round hall, open at one side to the slope | From above first | Through your own ceiling | See who's in the floor |
| 12 | Den | 16 across, 6 high | Round, four posts | Round posts | Forty lamps in cups | One opponent, counting |
| 14 | Boat shed | 12 x 7, 3 high | A shed with a ramp | Out over the Split | The Split's | The boat |
| 15 | Book room | 7 x 7, 3 high | A cell | | A lamp | Read, sleep |
| 16 | Hall | 15 x 10, 9 high | High, with a hole down the middle | Round a trough | Orange from the floor | A sleeper |
| 17 | Spring house | 13 x 7, 5 high | A furnace | You arrive through the roof | Red | Shut it, for good |
| 20 | Behind the knot | 10 x 12, 10 high | A chimney with somebody in it | | Its own | |
| 21 | Ninth cup | 4 x 3, 2 high | A hole you crawl on from | | Gold | A secret |
| 22 | Dry cupboard | 5 x 4, 2.5 high | A bell of air | Up, out of water | One crack | A secret |

**What the player has to realise.** No two are the same.

| Where | The thought |
|---|---|
| The key | It's a roof as well |
| The low door | It stays where I left it. I have to fetch it |
| The night gate | I want to be under it, and I've been standing on it |
| The cup store | It was quiet because it was loud |
| The hall | One thing has always come along. It needn't |
| The ninth cup | It can hang |
| The dry cupboard | Water isn't everywhere that's below the water |
| The lid | Before I let go |
| The last stage | I've been making all the noise |

## 6. The rooms, in the order they're met

### 1. The river bank

**From where you start,** behind reeds taller than you are, at the west end of a strip of mud. In the middle of it is the end of the root, eleven metres high. Its back goes away through the marsh like an upturned boat, with a long ridge of dead wood on it, bristling with taps. Three shelters lean on it. In its foot there's a black split.

**Who.** Three spears, and a bow on the roof of the right-hand shelter, over everything. One spear walks between the fire and the reeds. *There's bedding for six.* To an Argonian they say one thing before they start: "Go home. Somebody has died here."

**Cover.** Two shelters and a stack of bark floats in the west, and a boat keel up in the east. The reeds stop a look and no arrows. There's nothing for the last ten metres to the split, on purpose. **How a first-timer dies.** They fight the first pair by the fire, where the bow can see. **What somebody who knows does.** They take the walker behind the reeds, wait for the second, and run for the split along the root's own wall. Inside, nobody follows: "Let the root have them." **What you find.** A cup under a pulled tap: five rings and a silver knife. Flakes of sap.

### 2. The upper road, and its side hollow

A round pipe of dead wood going down, glazed brown-gold, with a basket, a ladle and a sandal in the glaze.

- **The log.** Seven metres in there's a cord of root fibre as brown as the floor, a hand above it. It lets go a log hung in the roof: 237. *What there is to notice:* the glaze has a fresh scrape at shin height, on both walls, where somebody knelt to tie it.
- **The hollow (2b).** Six metres across, with a jar of flakes against the far wall. At the jar, voriplasm comes down off the roof between you and the road. *What there is to notice:* everywhere else has dust on the floor, and here it's clean.

**Cover.** None. It's a pipe.

### 3. The tapping room

**A rest.** Twelve metres square and seven high, and full of sun: its roof is the root's own back, with a thousand holes in it, and a thousand threads of light come down on small stools. Buckets hang from the taps. On a cold hearth there's a pan with a ladle standing up in it, stuck fast in clear gold, and next to it another, with something dark red in it that somebody has tried to chip out. There are teeth marks on the gold. **Nothing happens.** A stair goes down.

### 4. The landing, and the Split

**What you see** is in [views.md](views.md), part 1. It's the one place in the dungeon where you stand and think, and nothing ever comes for you there while you do. *Once, that isn't true.*

**The first thing most people do is walk out on the sheet,** because it's there. It's harmless, it leads to the loft, and it takes them over the husks and the key and the red floor with an outline in it.

**The nest.** On the wall of the stair that goes down to the lobby there's a grey paper thing as big as a barrel. It hums. You pass it every time you go down under the sheet. *What there is to notice:* the lobby's door has boiling water behind it whenever the water's at 11 or more, and then that stair's as hot as an oven. After the first time there's a hole in the paper, and the hum's higher. **The next time you do it, with the horn in your pack, two wasps come out,** and up the stair, at whoever's holding the chains. For most people it's the last pull but one of the hardest puzzle. Somebody who burnt the nest when they first saw it met them then, one at a time, on a narrow stair. *The well did it, and you did it to the well.*

**Cover.** The gate's two posts. The chains hang against the wall, so there's no way back from them.

### 5. The skin loft

**From the door.** A low wide room, with five rows of old sap-skins hung from wall to wall, down to knee height, brown and stiff. You push through each. **One of the third row isn't a skin.** It's voriplasm, hanging, and it folds itself round whoever pushes at it. *What there is to notice:* the others clatter when you've come through, and this one's still wet. **At the far end** a chest stands on a bench under a beam loaded with stones. A gut line goes up from the lid, where there'd be a hinge: 237. Open it from the end of the bench. **What you find.** Four potions, 200 in silver, and the cutters' apron, which halves what fire does. **Nobody has to come here.** With the sheet anywhere but the top you can drop out of the door to the slope, five metres, unhurt.

### 6. The low door, the low road, and the hole

The door takes the key from the ceiling. The road bends left at once. Across the bend the zealots covered a wormhole with a skin of sap as thin as a plate, and threw dust on it. It's six metres to the bottom, and that wouldn't hurt, but they've set old bone taps there with the points up: 237. The third voriplasm is down there, in no light at all. *What there is to notice:* a ring of floor one shade paler. Jump it, or go along the wall. Pegs in the wall bring you back up.

### 7 and 8. The cup store, the drum and the closet

**The store.** Clay cups by the thousand, stacked mouth down from floor to roof, with crooked lanes between. And a noise: a steady, wet chopping, which you've heard since the landing. **The first time, nothing's here.** The noise is a drum of black wood that fills a short passage to the west, set with bone blades. The river turns it, and it kills. Its axle runs in a bronze cup on this side, with a dark red rim. A child's bed is made up in the south-west corner, behind a wall of cups with no dust on them, with a wooden frog in it. **You can sleep in it.**

**With the horn** you stick the axle. The chopping stops. *It's the first time that the root has been quiet for three years.* In the closet hides are pegged up, and on a hook is the scrapers' key, flat and bronze.

**When you turn round, the store isn't empty.** The two zealots who weren't on the bank have come in after you, over your own floor. They were following the noise, and it stopped. Now there's a spear in one lane and a bow in the other, and they hung their snares here: they know the maze. *What there is to notice:* cups ringing against each other, faintly, before you've come out. **What somebody who knows does.** They knock the lump off the axle again with one of them in the passage. *Or* they come out by the lane on the right and take the bow first.

**Cover.** Nothing but cover. Theirs, too.

### 9. The bright stretch

**A rest, three times.** A long L of road. The short arm is dark. On the long arm the left wall is clear as water, and behind it is a light, like a lamp behind a curtain, that swells and sinks about as often as you breathe. There's something in there, upright, taller than you can see. Under the wall is a row of small shoes, set down in pairs.

*The first time* it's slow. *When you come back with the horn* it's quicker, and it's turned from amber to white. *If you come by again after the hall,* it's quicker again. That's all. Nobody tells you anything about it. It's a rootworm, set there the summer the root died, and the sap round it is getting warm because of you.

### 10 and 23. The breach, and the lower river

**From the end of the road** you walk into a wind. The outer wall of the root is gone. There's a cavern twenty-two metres wide, with a river falling into it from far up in green daylight, and black water thirteen metres down. What's left of the floor is a strand two metres wide, eighteen metres long. Two ironwood logs swing across it on long ropes, the second two seconds behind the first, every five seconds.

**What it asks.** To wait, and then run: seven metres between the logs is 1.3 seconds. A log takes 237 and staggers you, and that usually means the water. The fall does no harm. **Two blind fish as long as your leg** do, for as long as you're in there. A shelf of rock with a slope comes up out of the water in the south-east, and from it a stair, to a door that's barred on the other side, and pegs up to the strand's foot.

**With the horn,** the pin that the second log hangs from has a red rim. Stick it, and that log's still for good. **Cover.** None at all, right after the closed road.

### 10b. The bar room

A lobby at the foot of the strand, with a lamp burning, a pan of fish bones, and the round door with its bar. **Somebody was here today.** You can hear them, through the wood, counting. It's where the night gate's best wrong answer ends, and where you work out why.

### 11. The knot, the first time

You come down the slope, under your own ceiling. The light's gold, and it moves when you do. The floor's as clear and dark as wine. Three husks, three bronze kettles on their sides, and the key.

**The husks** are wasps. They're split along the back by the time you're near enough to see. They come one after another, a few seconds apart, and the third when you've picked up the key. *What there is to notice:* the brown's cracked, and something inside is getting dry.

**The First Tap** stands up out of the middle of the floor, a bronze spike as thick as an arm. Touch it and it takes 100. The wood round it is stained in the shape of hands, of more than one size. **And under the floor,** with one hand on the spike and an ear to the ground, somebody is lying who's nearly four metres long. Their eyes are open. *Later you know why: they weren't asleep. They were listening.*

**Cover.** Three fins of wood, as tall as you are and three metres long, that the gatherers cut round and left. They last.

### 12. The den. The first miniboss

A round room with four posts and forty lamps, each in a cup, each with a number. A bed. Behind it a door, barred on this side, and the stair to the river. **Counts-the-Cups** is sitting with their back to you. "Four thousand, one hundred and seven." Section 7.

**Afterwards** it's a room you can sleep in, with a short way to the river and the strand. The night gate's still open, because you left the floor low.

### 14. The boat shed

The wide gate's lock is flat and bronze, like the scrapers' key. Inside, oars, a stone ramp down into the Split, red drips on everything, and half a row of iron hooks. Both the boat's ends and the wall have old red patches, at all three heights. *They used to stop it drifting while they caulked it.* The gate's open for the rest of the dungeon, unless the water's at 17. **Cover.** A keel on trestles.

### 15. The book room

The tally book, a bed, a coat. You can come here as soon as you've laid a floor at 12, and most people will, early. The way to the hall is open too.

### 16. The hall. The hardest puzzle, and the second miniboss

A high room, the only one in the root that anybody squared, with a bronze pipe over the trough. That's where they boiled it. Another pipe, dark red inside, goes down through the wall towards the knot. **In the trough lies the Old Drinker,** curled up, as big as a cart. A bronze lid in the south-west corner has a chain on it. You can follow the chain with your eye into the gold, and round its neck.

The puzzle's in `views.md`, part 4. The fight's in section 7. **When it dies,** its weight goes off the chain, and the lid stands open.

### 17. The spring house

You come down a chute, through the roof, and land in red light. You can't go back up. **Two crabs,** as broad as a door, crusted all over with old red sap, get up on both sides. *What there is to notice from above,* before you jump: clean arcs on the floor where claws have swept.

**The horn's own reward.** Red sticks to red for good. One squeeze glues a crab to the floor *for the rest of its life.* It still pinches in front. Somebody who's understood what they're holding has one crab to fight.

The bronze door to the knot has its bar on this side, and it won't move while there's water behind it. Beside it is the plug's second handle. And there's the lid, with "for good" on it. When it's shut, **the roar stops, and you hear your own feet for the first time since you came through the wood.** Nothing needs hot water after that, except the two secrets, and the wheel says so.

### 20. Behind the knot

Section 8.

### 21. The ninth cup, a secret

The gatherers' own shrine: nine cups with names, and **a ring of clear amber:** what holds you, holds you half as long.

### 22. The dry cupboard, a secret

Where the children hid. A bell of air that's never been wet. Drawings of frogs, of a worm with people in it, of a tall person with their hand on a wall. And **the Small Share,** a boning knife no longer than a hand: anybody who's held fast takes twice as much from it. It's made for the horn.

## 7. The bosses

**None of the three can be skipped.** Counts-the-Cups has the horn on their back. The Old Drinker has the lid's chain round its neck. The plug to the prize breaks when Listens-Below is beaten, and not before. What you've found and understood makes each one easier, and that's all it does.

**The figures** are after armour. A warrior has 443 health, an archer 296, a mage 247. Openings are in seconds, from the end of the blow to when they can hurt you again. The last column is how many blows that gives a warrior, an archer and a mage, with a blow every 0.8, 1.7 and 1.3 seconds and up to a second to get there. Nobody has timed those three, so they're guesses.

### Counts-the-Cups

**Who.** The last gatherer. Old, thin as a rake, with a tongue gone gold. "It's only sleeping. You'll wake it." **1,200 health:** 18, 9 or 14 blows. **What you have to work out.** They count. Aloud, all the time, a number for each thing they do. *Every fifth is the heavy one.* If you listen, you can fight them with your eyes shut. And if you hurt them they lose their place.

| What you see and hear | What they do | The answer | Open for | Blows |
|---|---|---|---|---|
| "One. Two." | Two quick cuts, 60 each | A shield, or a step out | 1 s | 0, 0, 0 |
| "Three." | A thrust, 100, with a long step | To the side. A post stops it | 1.5 s | 1, 0, 1 |
| "Four." They draw back, blade low | Nothing. It's to make you come | Don't | | |
| **"Five."** | **Flenses,** from the knee to the neck, 150, and you stagger | Behind a post, or past them on the left | 3.5 s | 3, 1, 2 |
| *You hit them on "three" or "four"* | "Was that… One." They start again | It's how a careful player keeps the five from ever coming. It also means that you never get the long opening | 1 s | 1, 0, 1 |
| *Below a third* | They stop counting aloud. Their lips still move | You know the rhythm by now, or you don't | The same | |

**About eight long openings, or twice as many short ones.** The room: 16 metres, four posts, and they know where every one is. If you leave they don't follow. They go back to one.

**The horn's on their back the whole time, and they never touch it.** When they're down: "Not that. I said I wouldn't, again. I poured it. They were asleep. They didn't feel it." If you've looked into the red floor, you know who. If you haven't, you will.

### The Old Drinker

**What.** A leech, 4.8 metres long. It came in with the river water when it was as long as a finger, drank from the trough, grew, and was set in it. The gatherers hung the lid's weight on it, for a joke, the first winter. **What you have to work out.** The trough isn't in its way. It's its road. **1,200 health:** 18, 9 or 14 blows. **The room:** a ring of floor round nine metres by four of molten sap.

| What you see | What it does | The answer | Open for | Blows |
|---|---|---|---|---|
| The front third lifts and draws back | **Bites and drinks,** 150, and gets as much back | Out of the strip, round the trough's corner | 3 s | 3, 1, 2 |
| The head swings out | **Slashes** to that side, 100 | On the wall's side, when the head's over the sap | 2 s | 2, 1, 1 |
| It bunches up | **Throws itself** down the strip, 150, and you stagger. Beside the sap, that can be the end | Be at a corner. It goes straight on, and lies there | 4 s | 4, 2, 2 |
| **It pours itself over the edge, and it's gone** | The sap's still. Then bubbles, on one side. It **comes out** there, all at once, and throws sap three metres in front of it: 150 | Be on the *other* long side. Or stay, a stride behind where the head will be | 4 s | 4, 2, 2 |

**With the horn.** The strip's three metres wide. A lump at its head as it lands from the sap holds it for three seconds. **Seven or eight openings.** **Cover.** Only the trough, and it kills you too. **What it does if you leave:** goes back into the sap, and has its health again.

### Listens-Below

**Who.** The leader of the zealots. They're near four metres tall, with scales gone grey like bark, gold light in the cracks between, and a face that's still a person's. "Quiet. Listens-Below is listening."

**The body.** The Argonian behemoth of King of the Murkmire (`ArgonianBehemothRace`, 4.2 by 5.3 by 3.8 metres, on the werewolf's skeleton). [Its measured attacks](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md) are swipes with either hand, power swipes, a backhand, both hands together, a sprinting blow that knocks you down, and a howl that bursts. Everything below is one of those. The spit is a spell let go at the howl.

**5,700 health,** in three stages of 1,900: 28, 14 or 22 blows each, and two to two and a half minutes. **The room** is the knot and the foot of the slope, forty metres together, under your own sheet. *If your sheet was at 6 when you shut the spring, the heat has already brought it down:* they can't stand under it. **What you have to work out:** first the slope, then the shore, then your own feet.

**How they come in.** You shut the spring, and lift the bar of the bronze door. The red floor's split from wall to wall, and there's a trench where they lay. **They're standing in the middle with their back to you, looking up at your ceiling.** You have as long as you like. When you come nearer than eight metres, they turn round. Every door has swung shut.

**Stage one: the slope.** The floor is hard.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| One shoulder drops | **Swipes,** 100 | Past the other arm | A fin stops you being chased | 1.5 s | 1, 0, 1 |
| Up on their hind legs, both arms up | **Both hands down,** 150, and you stagger | *Forward,* past the hip | | 3 s | 3, 1, 2 |
| Down on their knuckles | **Runs** at you, 150, and knocks you flat | Sideways, late | **If they started above you on the slope they can't stop. They go on to the bottom of it, down on their hands** | 2 s on the flat. **5 s from the slope** | 1, 1, 1, or 5, 2, 3 |
| The throat swells | **Spits,** 100, 12 metres | Behind a fin | | 2.5 s | 2, 1, 1 |

So a clever player goes *up,* lets them follow, and goes past. It's frightening, because up there the ceiling comes down to meet you. About ten openings, and five can be long ones.

**Then the floor goes.** They drop to their hands and howl. The heat that you shut in has come up under the knot, and the gold that was lying in the plug's throat comes up with it through the split. It fills the low part, orange, to the knee. Six seconds, and nobody can hurt anybody. "There. It's warm. It was warm like this."

**Stage two: the shore.** The knot is molten. The slope is dry, and there's a doorstep to the north and one to the south, a stride wide. They wade, and it doesn't hurt them. It takes 22 a second from you, at half speed.

| What you see | What they do | The answer | What the room does | Open for | Blows |
|---|---|---|---|---|---|
| A shoulder drops, from the shallows | **Swipes** at the shore, 100 | Up, two steps | | 1.5 s | 1, 0, 1 |
| They howl at the sap | **It leaps up** along the shore, 6 metres in, 150 | Get up the slope before it | | 3 s, and they're far off | 0, 1, 2 |
| The throat swells | **Spits,** and it burns where it lands for eight seconds | Not backwards | It takes a piece of the slope from you | 2.5 s | 1, 1, 1 |
| **You go up. They come after you, out of the sap** | **It's running down their legs, and up here it's cool.** Three seconds later it clouds, clears and sets. *You can see through it* | You've known this since the landing. Stay just out of reach, and count three | They're stuck, in their own floor | **4.5 s** | 4, 2, 3 |
| *When it cracks* | A backhand, 100, and they go back down to the warm | Don't be greedy | | 1 s | 1, 0, 0 |

About seven of the long ones, or fourteen of the others. **The mistake everybody makes** is to stand high on the slope and shoot. They come up for you, and that's the answer. But if you run *down* past them you're in it. **The horn** holds them three seconds. On the red floor of stage one it's stuck to old red sap, so it would hold for good, and nobody's that strong but them: they tear up a piece of the floor with it, and take 100 from it.

**Then the light goes out of them.** The roar stops: the spring's found another way out. Your ceiling has been cracking for some time. It comes down, all of it, in a fall of gold that hurts nobody, and there's grey daylight down to the floor. The knot goes hard. **The gold goes out of their eyes, and they were seeing by it.** Eight seconds. "Dark. Quiet now. Listens-Below will listen."

**Stage three: the ear.** They're blind. They stand quite still, and go to whatever they hear, and hit it.

| What makes a noise | How far they hear it |
|---|---|
| Creeping, or standing | Not at all |
| Walking | 5 metres |
| Running, a blow that lands, a bowstring, a spell | Everywhere |
| **Broken sap** underfoot: six wide patches of it, glittering | Everywhere |
| **A bronze kettle, struck** with a blade, an arrow, a spell or the horn | Everywhere, and it rings for four seconds over anything else |

| What you see | What they do | The answer | Open for | Blows |
|---|---|---|---|---|
| Quite still | **Listen.** They turn to the last noise and come at it, walking | Within reach, creeping. Hit twice, and creep off sideways | 2 s | 2, 1, 1 |
| A shoulder drops, a long way | **A power swipe,** 150, at where the noise was | Not to be there | 2.5 s | 2, 1, 1 |
| The arm comes back the way it went | **A backhand,** 100, at whoever hit them from behind | Two blows, never three | 1.5 s | 1, 0, 1 |
| **A kettle ringing** | **Power swipes,** 150, at the kettle, over and over till it's quiet | Be behind them. It rings again whenever it's hit, and *they* can't tell | 4.5 s | 4, 2, 3 |
| They walk on broken sap | They hear themselves, and turn round, and swipe at it | Stand on the far side of a patch | 3 s | 3, 1, 2 |

The kettles are the three that fell out of the ceiling the first time that you melted it. You walked past them to get the key.

**What a clever player does.** In the dark they say, "Pull it out. Listens-Below could not." Take hold of the First Tap and hold on for three seconds. It screeches, so they have to be busy with a kettle. It takes 100. The last of the gold goes out of them, and for the rest of the fight there's no backhand: you can stay behind them. **They still have to be beaten.**

**It ends** after ten or eleven openings. "There. There. Now it's finished." They were alive until then. Nothing gets up. **It's quiet. Then, behind the red wall in the west, the light that you've walked past three times starts to beat fast,** and the wall cracks, from the other side.

**Where somebody could stand and shoot.** The doors are shut. The slope goes up to your sheet, or to the shut gate, and there's nowhere on it that they can't walk. The doorsteps are in reach of a swipe. **If you die** you're back at your last save. The spring's shut, and they're standing there again.

## 8. The end, and the way out

**The hollow** behind the wall is a chimney ten metres high. A rootworm is standing in it: nearly nine metres of it, as clear as glass, with the light going up and down inside. The wall of the bright stretch is behind it. It's been here for three years, and it's just woken up.

**The prize.** The gatherers' chest: 900 pieces of silver in rolls, with nine names inside the lid and a share beside each, and three potions. The First Tap, a dagger that takes health and gives it to you. Over the chest **the last sap-skin,** as warm as a hand. *It's a choice.* Jaxuul-Em, Heeshu or the apprentice Veexa-Oon, the sap-gatherers at Helstrom, will take it, and that's the hook in our records. Or you can drink it, and you've seen what that did to somebody. (A strong blessing for an hour, and it closes the hook. For the owner to say.)

**The way out.** Put a hand on the worm. It's dark. You hear forty slow heartbeats, and roots going past. Then you're on your back in the river mud, in the sun. The river's warm where it wasn't, and mist is standing on it: *that's where the spring has gone.* If any of the zealots are left they've put their spears down. They heard it stop. If you want to walk, the slope's bare, and the doors are open.

**The horn, afterwards.** In any fight it holds somebody for four seconds. And wherever people have caulked anything there's old red gum, and it holds for good. Two real places that could use it, both to be agreed: **Delta Ferry** (`delta-ferry`), where "giant leeches are in the tunnel this year": they come in by a split in the clay that somebody once mended, and you can shut it, and the ferry family's walk is dry again. **Hixinoag** (`hixinoag`), five households on one old raft: its hull was caulked by somebody who boiled sap, and the seam that's opening is theirs.

## 9. The item, and its jobs

A curved horn lined with sap rubber, held in one hand and squeezed. It throws a lump of boiled sap eight metres. Then it wants four seconds to warm the next. Every boatyard in Black Marsh has something like it, with pitch in it.

| Job | Where | Pointed out? | Does it change the machine? |
|---|---|---|---|
| Stop something that turns | The drum | By the noise | |
| Stop something that swings | The second log | No | |
| **Leave something behind** | **The boat, at any of three heights** | **No** | **Yes** |
| Hold what you have to let go of | The spring's lid | By the broken pawl | Yes, for ever |
| Glue somebody who's crusted with red | The crabs | No | |
| Hold somebody | Anybody: 4 seconds. The very big, 3. Half as long each time within twenty seconds | No | |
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
| 5 | Beam over the chest | 237 | Gatherers. They stood at the end | A gut line where there'd be a hinge |
| 6 | False floor | 237, then a fight in the dark | Zealots. They went along the wall | A ring one shade paler |
| 7, 8 | The drum | Kills | Gatherers. They lifted the sluice at night | It's the noise in the room |
| 7 | **Two people in the maze** | A fight, from two sides | They heard it stop | Cups, ringing |
| 10 | Two logs | 237 each, and the river | Zealots. They waited, or went by before they hung them | Wait and watch |
| 11 | Three husks | A fight with three, one by one | Nobody | They've split |
| 11 | The First Tap | 100 | Whoever drove it | Hand-shaped stains |
| 16 | The Old Drinker | A fight | You | It's asleep in there |
| 17 | Two crabs | A fight, from both sides | Nobody | Swept arcs, seen from above |

**What sets each surprise off, and where everything is.**

| Surprise | Set off by | Where the thing is | Where you are | Can you see it happen? |
|---|---|---|---|---|
| The husks fall | The first melt | In the sheet, then on the knot's floor | At the chains, behind an orange sheet | No. You hear them |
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
| All the pulls of the hardest puzzle | | 30, in four goes |
| From the chains to the plug's ring, over the sheet | 50 | 10 |
| From the chains to the low door, down the slope | 70 | 14 |
| From the low door to the round door | 95 | 18, and the logs |
| Between the two logs | 7 | 1.3, with two to spare |
| Along the boat | 6.5 | 1.3 |
| Down the slope, them after you | 20 | 3.8 for you, and less for them |

**How the two and a half hours are made up,** as a guess until it's been played: the bank 15 minutes; the roads and their traps 25; standing at the chains and thinking 35; the three bosses and dying to them 45; the store, the loft, the crabs and the wasps 20; secrets 10. **Loud and quiet:** loud, quiet (3), puzzle, loud (11), quiet (9), loud (10), puzzle, one opponent, quiet (9), loud (7), the hardest puzzle, loud (4), one opponent, loud (17), silence, the end. **The low road is walked three times:** there, back with the horn, and, for most people, once more to try something. It's 95 metres, and it isn't the same twice.

## 12. Can we build it?

**In short: yes, after eight trials, and with nothing that needs a plugin of our own.** The reader of round 2 said so of the last version. This one has one room with four settings at its heart instead of a well with three rings, and fewer things that move. Nobody ever stands on anything while it moves. Nobody but the player ever walks on the sheet. **None of it has been tried by us yet.**

*Measured* is [what's in Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md). *Moving* is [how things move](../../../../../docs/research/skyrim/moving-things.md).

| What the player sees | How it's done | How sure | The plainer version |
|---|---|---|---|
| **A chain works something in its own room** | Our quest form refuses this (`tools/questform/rules.py`, 1084), and our place builder writes no such link (*moving*, 73 to 77). It's work on our tools, and every dungeon with a lever needs it | To be tried first | None |
| **The sheet goes up and down** | One long orange sheet, with no floor in it, is moved by a script between four heights, as Nchardak's water is (`DLC2dunNchardakWaterPlane.psc`; *moving*, 161 to 164). It's made as long as the top height needs. Lower down, its end goes into the wood of the slope, and nobody sees that. So one model does for all four. Six metres in six seconds is 70 units a second, which is the fastest that we've read of anywhere else | **Known parts** | It fades out at one height and in at the next, behind steam |
| **It's a floor, and then it isn't** | The same clear sheet, with a real floor in it, stands at all four heights, and all but one is switched off. It fades over two seconds. The floor's there before you can reach it | Skyrim does it. To be tried | |
| **Things in it** | It's a metre thick, and the husks, kettles and key are in the first one only, sticking out of the underside. The boat's a thing of its own | Known | |
| **It's hot** | An unseen floor a hand under the surface while it rests. A script asks twice a second whether you're in the Split and at that height. The landing, the ramp and the doorsteps are left out by the shape of the zone. Boiling water's the same script. Somebody on the boat stands above both | Known | |
| **The water** | A sheet of black water moves under it, and stops below the underside. It's black so that there's never more than one clear thing in front of another. Steam lies on it when it's hot | Skyrim does it | |
| **The crack under your feet** | A thin picture laid over the floor. The floor isn't changed | Known | |
| **The boat** | Five boats that never move, all one model: at the bottom, at 6, at 12, at 18, and on its line. One's switched on. *Stuck* is the one at that height, with the lumps switched on, and it stays when the sheet goes. While anything moves it's behind an orange glow | Known | |
| **The night gate, and the arm** | Two settings each. The gate's asked by the machine's numbers | Known | |
| **Doors that the water shuts** | A door that asks the machine's numbers, and says why it won't open | Known | |
| **The trough** | The orange and the clear sheet again, smaller | The same | |
| **It's how you left it** | The numbers are kept in a quest, and the dungeon's marked never to reset. On a load everything's put at its height at once | Skyrim does it. To be tried halfway through a change | |
| **Wasps in husks** | Skyrim's flying chaurus waits in a cocoon that bursts when somebody comes near (*measured*, 890 and 917). *Curse of Cipactli* has one of its own, 2.8 metres at our size, with a dive that staggers, a stinging blow and a swipe either way. They keep to the slope, the knot and the landing. They need a wasp's colours | Skyrim does it. The skin's to be made | Its own colours |
| **The nest** | A box and a condition. Two are switched on inside a grey shell | Known | |
| **Voriplasm as a skin** | It's switched on in the place of a still skin | Known | It drops from the roof |
| **The two in the store** | Switched on in the lanes while you're round two corners | Known | |
| **Counts-the-Cups** | A person with a one-handed blade, whose attacks are given in order by a script, with a line for each. *The order's the thing to try.* | To be tried | They count, and the heavy blow comes when it comes, with "five" said at its start |
| **The Old Drinker's dive** | It rushes at the edge, there's a splash, and it's switched off. Bubbles. A splash, and it's switched on at one of four spots, with the same health. It can't be killed while it's under | Known | |
| **The crabs** | Skyrim's giant mudcrab with a red skin and a lot of armour. A power attack goes through more of it. *Glued:* a lump, and it's told never to move from the spot | Skyrim does it. The last bit's to be tried | It's held for longer |
| **The horn on a red place** | Use the place with the horn in your hand. That's certain. A shot that does it from eight metres is a trial | Known, the plain way | |
| **The horn on somebody** | A slow so strong that they can't take a step, a shell at the feet for show, and half as long the second time. *Not a copy of Ash Shell:* somebody in that can't be hurt | **Known parts** | They go at a crawl |
| **Listens-Below, three stages** | Three actors with the same body, each with only that stage's attacks. The first two can't die. The next takes its place in the howl | **Known parts** | One actor, who gains attacks |
| **They can't stop on the slope** | When a run starts from above, and only then, they're made to stagger at the bottom, by a box across the slope's foot | Known | |
| **The sap sets on them** | A box on the dry slope. Three seconds in it, and they're held by the horn's own spell, with a clear shell on their legs. Then they're sent back down | Known | |
| **The knot goes molten** | The orange sheet, at its lowest height. It's the same model and the same script | Known | |
| **They go to noises** | They're blind in the record, and *told* where to go: a script notes the last run, blow, shot, patch or kettle. `mechanics.md`, 296, says not to trust a creature's own hearing, so nothing here does | To be tried, and the least sure thing in it | They can see, at half speed. The kettles still turn them |
| **The ceiling comes down** | While it howls. The sheet's switched off, with dust, and heaps of broken sap are switched on. If you're standing on one, it waits | Known | |
| **The wall cracks, the worm** | A red wall is switched for a heap. The worm's a still thing with a light in it that swells. You touch it, and the screen's dark | Known | |
| **Logs, cord, drum** | Skyrim's swinging blade, its mace on a cord, its blades on a rail, with one new log and one drum | Skyrim does it. A new shape on a moving model is to be tried | One log |

**"Known parts" rests on four things:** the sheet, holding somebody, the boss's stages, and going to noises. The guide allows one or two. The last three are wanted by most bosses in the set, so they won't be made for this. Going to noises has a plainer version that's still a good fight.

### The whole bill, line by line

| | How many | What |
|---|---|---|
| Work on our tools | 1 | The chain and what it works |
| **New models that are the place** | **30** | Bank: root's end, ridge, shelter 3. Road: straight, bend, hollow, stair 4. Tapping roof 1. The Split: three stretches of wall, slope, lip, roof 6. Knot, red floor, fin 3. Landing 1. Loft, a hanging skin 2. Cup stack 1. Den 1. Boat shed with ramp 1. Hall, trough 2. Spring house, basin 2. Breach, strand 2. Chimney 1. |
| **New models that are switched or moved** | **30** | Orange sheet, clear sheet, the first sheet with its things, black water, crack, boat, line 7. Arm, gate, bar 3. Trough's two sheets 2. Husk whole, husk split, nest 3. A lump, a shell for feet 2. Drum, log, cord 3. The skin over the hole 1. Kettle, a heap of broken sap 2. The red floor split, the outline under it 2. The red wall 1. Lid of the spring, wheel 2. The worm 1. The last skin 1. |
| *Of those, on Skyrim's own moving models* | 3 | Drum, log, log on a cord |
| **New scripts** | **12** | The machine. What's hot. Doors that ask it. The trough and its sleeper. Red places. Holding. Things that come when you're near or when something's changed. Counting. The boss's stages. Its slope and its shore. Its ear. The worm |
| Records of creatures | 11 | Zealot with a spear, with a bow, voriplasm, wasp, crab, leech, Counts-the-Cups, the giant three times, the worm. The fish are Skyrim's |
| Things to hold or wear | 5, and 5 small | Horn, First Tap, Small Share, ring, apron. Two keys, a jar, the skin, a cup |
| Plugins of our own | **0** | |

Round 2's reader counted 36, 50, 3, 18 and 12, and asked for 35 and 13. **All nine cuts are taken:** the hump, the running gold, day and night, the crabs' crust, the lying lump, the splashes, the worm's second pose, one log, one heap. So are the cupboard at the first ring and the chest in the river. *More went with the building:* two of the well's rings, the pillar, the vine, the third chain caught on it, the pit of room 3 with its own water, the jet and the pipe, the tap in the hall, the pot, the bungs, the ribs, the slabs, the slide, the great key, the low flagstone, the hatch. **If more has to go:** the drum (a gate that you stick shut), then the nest, then the loft. **Never** the Split, the drain under your feet, or the boat.

**To be tried first, in this order:**

1. A chain that works something in its own room.
2. **One long sheet and one sheet of water at four heights over a slope.** *Look:* from above, from below, and along it. *Move:* 70 and 105 units a second, and 150 for the drain. Its end sliding along the slope, and whether that edge flickers. *Stand* on the hard one, and in the molten one. *Save* halfway. If only one trial's ever done, it should be this.
3. Harm that's switched on under somebody.
4. Holding a person, a crab and the giant, while they attack and after a jump.
5. One stage changed for the next, with one enormous blow, and a save in the middle.
6. The giant running down a slope and being stopped at the bottom of it. Then blind, and sent to a noise.
7. The Old Drinker's dive.
8. A person who attacks in a set order. A wasp in a cleft seven metres wide. One log's shape on a moving trap.

## 13. How it was checked

- **The plan checker** finds no fault: 31,416 states, and again with every climb. The end can be reached, nobody can be shut in, and nothing that's called needed can be left out. No two rooms run into each other.
- **Every bolt, bar and gate is a thing with two states** in the plan. The ways that only go one way are falls, the chute, and the round door and the slope's foot during the last fight. Each has its reason beside it.
- **It found three things that I hadn't seen.** Somebody who went down the chute with the sheet at the bottom had no way out, and the bronze door now opens on to it. Somebody who left molten sap over the knot was shut in the spring house, and that's why the plug has a second handle that works for molten sap too. A climber who left in the middle of the last fight couldn't get back in, and the round door lets them.
- **The quickest way through never enters** the side hollow, the loft, the hole, the river, the ninth cup or the cupboard. So five of the ten things worth having are off it.
- **Nobody has tried the puzzles cold.** The next reader should, from `views.md`.
- **`major.js`, the version for playing, is still the first draft.** It follows when this has passed.

## 14. What changed since the last version

- **The building.** A cleft with a slope, where there was a well with rings.
- **You have the whole machine from the start.** The third chain that was cut is gone.
- **The middle has a puzzle,** the night gate, and its best wrong answer fails at the last door.
- **The hatch is gone,** and with it the way round the hardest puzzle. There's no way into the hall but over the Split.
- **The water has been followed,** on the cut through the building, in every setting, and cold as well as hot.
- **Counts-the-Cups counts.** They don't use the horn on you, no gate drops, and there's a reason.
- **One leech.** Wasps, fish and people where the others were.
- **The last fight** has a slope and a shore instead of kettles, slabs, ribs and bungs.
- **The second half answers back:** you stop the drum, and somebody hears. You heat the Split, and something hatches. You shut the spring, and somebody wakes.

## 15. If the guide got in the way

- **"Compare it before you draw" was the most useful line in it,** and it came a version late for me. It should be the first thing on the page about major dungeons. The table took an hour, and it gave me the slope: I asked, of each likeness, "what would a root do here?"
- **"What does it look like when it isn't a room?" would help.** The guide asks for shapes. It doesn't say to go and read what the thing is really like. Twenty minutes with foresters gave me a better building than three versions of my own ideas.
- **Two-state bolts found real faults, and one that was about to be built.** But then every short way that stays open has to be played with everything else, and the plan grows. The checker took it. A person couldn't. The guide should say plainly that nobody should trust their own reading of this.
- **A machine that can be left in any state costs more in the last room than anywhere else.** Four of the checker's complaints were about somebody arriving at the bottom with the machine in a state that I hadn't thought of. I'd add a line: *for the last three rooms, write what each looks like in every setting of the machine.*
- **"Nothing holds back the first half" may be a rule worth having.** All my versions had a part missing until the middle. Giving the player everything at once made the first puzzle better, and I'd only kept the missing part because dungeons have one.
- **Keeping what the player sees apart from the answers is harder than it sounds.** The key to a map gives away half of them. The guide should say that the player's view needs a map of its own.
- **Seconds for an opening still rest on how long a blow takes,** and nobody has measured it.
- **It's long.** A one-page list of questions to ask of a finished design would be used more than any chapter.
