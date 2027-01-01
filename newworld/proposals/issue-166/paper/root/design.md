# Bled Root

**Kind.** Major dungeon. **Where.** `outpost-1-m75`, a riverbank root, 670 metres by water from Helstrom. **Danger band.** D5, for somebody of about level 50. **Length.** Thirty-one numbered places on six levels. We expect about two and a half hours the first time. Nobody has played it yet.

The maps are [root.js](root.js), the worm's whole road is [road.svg](road.svg), a cut through the building is [section.svg](section.svg), the plan that the checker reads is [plan.json](plan.json) (all three written by [make_plan.js](make_plan.js)), the words are [the page](../../pages/root.js) and four of the rooms can be played in 3D. How it compares with the worked example and with our other dungeons is in [comparison.md](comparison.md).

## The seven answers

1. **What they'll tell a friend.** It had killed me eight times before I worked out what the benches were for.
2. **The best moment.** Walking into the worm's mouth at the benches (16).
3. **From the door.** A grey root as big as a hill, with bone taps stuck in it from end to end. Inside, a round tunnel of brown glass.
4. **The sound.** A rumble, then dust. It stops on the round road once the third way is open.
5. **Who's in it.** Zealots who kill whoever comes near the tree, a gatherer who feeds the worm, and Listens-Below, who wants to hear the Hist again.
6. **The prize.** The sap pot, with a skin of fresh sap to fill it from, and the First Tap. Both are good elsewhere.
7. **What they do only here.** They travel inside the thing that hunts them and look for something in there.

## What it stands on

- *The Elder Scrolls' own.* "Locals call rootworms the 'Underground Express'. A rootworm swallows travellers whole and carries them along with the current" ([loading-facts.md](../../../../../story/lore/topics/loading-facts.md), line 111). "Behemoths are made by drinking Hist sap" (line 468). They "are not mindless. They can speak in simple sentences, refer to themselves in the third person" (line 627). That's why Listens-Below talks as they do and drank what they drank.
- *From our record of the place* (`outpost-1-m75` in `newworld/story/data/db/`). Gatherers tapped the root for three generations "because it lay near the surface where boats could load". They bled it to sell until it died, three summers ago. The newest taps "are set so close that they touch". Seven zealots kill whoever comes and drop the dead person's rings in the cup under the hole. Rootworms once used the round road. Dried sap glazes its walls, "with tools and baskets stuck fast in it". There are voriplasms in the hollows, a behemoth at the knot, flakes that make a strong resistance potion, the First Tap, and the gatherers' chest with the last sap skin hung over it. Our survey adds that the zealots "have hung weights and snares down the whole root road" (`newworld/proposals/issue-166/puzzles.json`). The snare at 13 is what's left of them, because the worm has run through the rest.
- *New here.* The worm that's still there and has gone wild, the bowls and the benches, the old gatherer, Listens-Below's name and their reasons, the third way and the black sap, the dreugh and why it was kept, the centipede, the leeches and the sap pot. How sap behaves, in the next section but one, is ours too. No lore file says that sap sets or that a rootworm is drawn to it.

**Who sends the player.** No quest does yet. Two things in the record point here. The page says both. The gatherers' relatives in Helstrom ask after the last skin of sap (`place_tie`, `outpost-1-m75.last-sap-skin`). One of the captives at White-Tooth Mound was a gatherer here and saw the root die (`tribal-camp-m7-m80.gatherer-from-bled-root`). The skin hangs over the chest (30), where the record puts it. The relatives would be glad of it, but the player can keep it.

**What the owner has ruled on it.** We searched `docs/owner-rulings.md`, `docs/rulings-index.jsonl` and `newworld/places/rulings.jsonl` for the name and the id and found nothing about this place by itself.

## What was looked at

| Where | What it does | What we took, or why we dropped it |
|---|---|---|
| Jabu-Jabu's Belly ([zelda-dungeons.md](../../../../../docs/research/dungeon-design/v2/zelda-dungeons.md)) | The whole dungeon is inside a whale that has swallowed you | Being swallowed on purpose. Ours isn't the dungeon. It's how you get about, one small room of it at a time |
| Sen's Fortress (guide, section 6) | You meet what the machine does, then reach the machine, then turn it on the rooms you've been through | The order of the whole place: killed by the worm, carried by it, then calling it |
| The Forest Temple and its bow (guide, section 6) | The chest is in plain sight long before it can be opened | The black sap across from the benches, and the bench that faces mud |
| The Root Cistern ([our worked example](../../../../../docs/design/dungeon-examples.md)) | One machine, one item | The size, the sections and the item with many uses. The rest is in [comparison.md](comparison.md) |
| Bait and scent, and A beast that does the heavy work ([mechanics.md](../../../../../docs/research/dungeon-design/v2/mechanics.md), 49 and 48) | Bait draws a beast to a marked spot. A beast breaks a wall | Joined into one rule: it goes where the sap is and breaks what's in the way |
| The rootworm as a fight (`enemies.md`, 35) | "Find another way for it or the player; do not make a habit of killing transport" | It's never killed |

**Variants that were dropped.** The player blows a horn to call the worm: a button with a picture on it, and nothing to work out. The worm is steered by opening and shutting gates: a railway, with the player standing at levers. The worm is ridden on its back: nothing that we hold lets somebody stand on a moving thing. The worm is killed at the end: then the benches mean nothing. The sap burns: that would be a second machine. It belongs to the ember lantern.

## Why the benches are a puzzle

The thing with its mouth open has killed the player all evening, so walking into it is the last thing they'd try. Nothing in the room tells them to. What they have to realise is what the room was for, which the benches, the bundles, the worn steps and the picture all show. What has to lose there and does: running at the worm, walking in before it has settled, following it, the door, and both ends of the road.

## The rules of sap

1. **Fresh sap brings the worm.** It goes to the nearest fresh sap that it can get to. It stops at every bowl that has some. It takes a good mouthful in one spot: a full bowl, or a potful on the floor. Less than that doesn't bring it, so it ignores the film that it leaves, a small cup, and a drip that runs away down a crack. Nor does it notice the pot while it's carried, because the pot has a lid. An open bowl it does notice.
2. **Fresh sap holds fast whatever stands in it,** until the worm drinks it, or for about fifteen seconds, when it sets. A small cup holds for about six. The thin film on the road only slows people. In a bowl or a sealed skin it stays fresh.

**Old sap that has set does nothing.** It doesn't hold anybody and the worm doesn't want it. It's only hard: that's the walls, the boots, the amber floor and the black sap.

**How fast it drips.** High up, where the root is nearly dry, a drip takes about two minutes to fill a bowl: the old gatherer's, the benches, the landing. From the dreugh's cave down, a drip gives a potful in about five seconds. The fastest of them all is by the green door.

**Nobody runs out.** In the cave (20) the dreugh licks up most of what falls and a crack takes the rest. In the last part (29) the drip falls on a cracked floor and runs away. So there's never enough lying there to call the worm, but a pot held under it fills.

**The same rule everywhere.** The old gatherer's spill is far more than a mouthful, so it calls the worm as well, but the worm was coming anyway. It drinks it as it passes. If the handle's pulled while the worm is at the bottom, it comes as soon as it has turned round. If it's above, the sap sets first. When the cups fall in the last fight, they leave four small puddles that hold whoever steps in them, the player too, for six seconds.

The player meets the first rule at 7 and the second at 7 (the boots) and 14. They use the first one at 19 and the second at 20. They need both at once at 29.

## The worm's road

It's one road. Where it goes on from one map to the next it goes over a **hump**: a slope as smooth as glass, far too steep to walk or climb and down the other side. The worm gets over and the player doesn't. A hump can't kill anybody and can't be dropped down, so it hides no short cut. That's why there are no more drops at the ends of the roads. A fall has to be about 20 metres to kill everybody. There's nowhere on the round road or at the benches to fit one.

The worm turns round only where the road is wide: the foot of the round road, the old gatherer's hall, the bowl hall, and the rounds of the old road. Follow it on [road.svg](road.svg).

| Part | From, to | Metres down | Who can walk it |
|---|---|---|---|
| 1 | The old gatherer's bowl, all round the round road, the bottom bowl, over a hump | 8 to 12 | The player, as far as the hump |
| 2 | In at the west end of the room with the benches, past them, out at the east end, over a hump | 20 | Between the two humps |
| 3 | The landing and its bowl, north and east over a hump, to the hole in the bowl hall's north wall | 24 to 28 | The landing |
| 4 | Broken at 19. Through the clay in the bowl hall's south wall, over a hump, past the small door that leads to the dreugh's cave, back to the landing | 23 to 28 | From the hump to the landing |
| 5 | Broken at 21. Through the black sap, over a hump, down to the old road | 20 to 44 | As far as the hump. The player goes through the amber hall |
| 6 | The old road's rounds: north to south over the gap, under the far ledge, over a hump, east past the green door, over another hump, and back to the gap | 37 to 44 | Past the green door |
| 7 | From the east end of 6, down past the black sap in the heart's east wall, over a hump, past the last bench, and up to the bank | 42 to 51, then up | Beside the last bench |
| 8 | Once only, at 21. From the old gatherer's hall down the old piece of road behind the bed, through the boards, the hearth room and the wall by the benches, straight at the black sap | 7 to 20 | The player, all of it |

**It fits.** The worm is 3.2 metres across and 14 long. The program that writes the plan goes along every metre of its road and measures how near the rock comes to the middle of it. It never comes nearer than 1.5 metres, which is enough because a worm is soft. It leaves out the last six and a half metres at each end of a part, where one map stops and the next goes on, and the way up to the bank, which no map draws. Those have to be drawn to the same width. Part 8 is as wide as the rest. An opening that the worm breaks is as wide as its road.

**Why it can't break the black sap from the road.** The black sap is in the side wall of a road four metres wide. A worm 14 metres long can only slide along it there. Coming through the hearth room it has a straight run of more than ten metres and hits it head first. Clay, boards and bark give way to less. The black sap in the heart's wall is at the end of a short straight piece of the same kind and takes it longer: it has been beating on that since the lids came off the bowls in there.

**At each bench the room is open to the road** where the worm's mouth stops, with two worn steps down. The program walks it on the squares of the plan, with no step higher than 0.6 metres: 10 squares at the benches, 6 at the landing, 4 at the last bench and 5 on the bank once the mud has gone, and back again at each.

**The worm, stop by stop**

| When | Where there's sap | So the worm |
|---|---|---|
| The old gatherer's alive | The old gatherer keeps the bowls at the top and bottom of the round road full | Runs up and down between them. It turns round at the bottom one. Nothing else is nearer |
| The old gatherer's dead (14 to 20) | Drips at the old gatherer's bowl, the benches and the landing. Each takes about two minutes to fill | The bottom bowl is empty, so it goes on down. It goes from one bowl to the next. In between it lies in its hole at the bowl hall, as near as it can get to the bowls in the side room |
| A bowl is carried (19) | On the player | Comes for whoever's carrying it |
| A bowl is put down within four metres of the clay (19) | On the floor | Goes at it so hard that it can't stop, so it breaks through. It goes on round part 4 to the landing, drinks there and takes up its round again |
| A bowl is put down anywhere else (19) | On the floor | Drinks it dry and goes back to its hole. If that's less than seven metres from the clay, its head hits the clay as it turns away and a piece falls out |
| A potful lands in the cave (20) | On the cave floor | Comes along part 4. The small door and the side passage are too narrow for it. It beats on the rock until the sap has set, then goes away |
| A potful lands behind the black sap (21) | In the dry bowl there | It has just gone up to the old gatherer's bowl. It comes down part 8 and straight at it. If it's still below when the sap lands, it drinks what's on its way, goes up to the old gatherer's bowl as always and then comes |
| The third way's open | The bowl by the green door, under the fastest drip in the root. It's full again each time the worm has gone round | Goes round the old road |
| A potful lands at 23 or 24 | On the floor of a room that it can't get into | Beats on the wall until the sap has set |
| Before the heart (27, 28) | Two full bowls in the hall, each with a lid on | Nothing. A lid keeps sap from it, as the pot's does, so it goes on round the old road. The drips run off the lids and away down a crack |
| In the heart, before the last part (29) | The same two bowls. Listens-Below lifts both lids to drink as the player comes in | Comes to the far side of the east wall and beats on the black sap from that moment |
| The black sap bursts | The same two bowls | Comes in, smashes them and goes back into its hole. The drips now run away down the cracks, so nothing calls it but the player |
| In the last part | At their feet | Comes straight across |
| The last bench (31) | The bench's bowl, and then the one outside | The road is too narrow to turn round in, so it goes on to the bank. It drinks there, with its head out of the mud and the rest of it in the road |
| After that | The bowl by the green door, full again | It can't turn round on the bank, so it slides backwards down the road that it came up by. Where that road joins the rounds of the old road there's room, so it takes them up again. The mud falls in behind it and shuts the hole |

The bowl outside (4) has been full all along. There was always something nearer. There still is afterwards. So nothing that's poured on the bank brings the worm back, nor can anybody come in this way.

**It goes backwards at two more places,** the bowl hall (19) and the room by the green door (27), where the 3D rooms show it. When its head is in a dead end, it slides back out.

## The places, in order

| Place | The one thing to realise |
|---|---|
| **1. Outside: they hold every way in.** 1 River bank | The newest taps touch: they bled it to death |
| 2 Hide shelters | The cover has somebody behind it |
| 3 Under the root | The zealot with the spear is what stops the arrows |
| 4 Bench facing mud | None yet |
| 5 The climb | They guard one side at a time |
| 6 Tapping room | That barred door is where I'll come out |
| **2. The round road: getting out of its way.** 7 First meeting | It goes past regularly |
| 8 Baskets | I can hide |
| 9 Shallow | Polished walls mean that it rubs here |
| 10 Hole in the floor | Get in late |
| 11 Hanging roots | What's in here can be led out in front of it |
| 12 Broken cart | There's room for one |
| 13 Wire | They knew that I'd throw myself in |
| 14 The old gatherer | That handle holds whoever's in the road, and there's one on my side |
| **3. The homes and the deep root: riding it, and carrying sap.** 15 The homes (quiet) | People lived here and left in peace |
| 16 The benches (3D) | They let it swallow them |
| 17 A bench in the dark | There's a room in there, with nothing at the back |
| 18 Flooded cave | They're helpless on land |
| 19 Bowl hall (3D) | It comes for the bowl, so I choose where it goes |
| 20 The round cave | The sap holds it, so I can get behind it |
| 21 The black sap | I can throw where I can't reach |
| **4. The old road and the heart: throwing sap.** 22 The round road again (optional) | It's all changed up here. The centipede isn't at home |
| 23 Amber floor | Sap sets as hard as the floor |
| 24 The heavy door | I need five seconds with my back to it |
| 25 The gap (3D) | It's only a bridge while it's drinking |
| 26 A cave full of mud (optional) | The bit that dropped me in is now the way across |
| 27 The green door (3D) | The key is inside the worm |
| 28 The writing on the wall (quiet) | That's who's down there, and why |
| 29 The heart of the root | Hold them and keep out of the way |
| 30 The small room behind the hall, 31 The last bench | I know how to get home |

Each section ends with something settled for good: the door of the tapping room, the old gatherer's door, the third way, and the last bench.

## The rooms

Sizes are in metres, floor first, then from the floor to the roof. "Down" is below the river bank. The light inside is the old sap itself: where a lamp stands behind it or beside it, it glows brown. Every room's squares are on the maps.

| Place | Size, height, down | Shape and ground | Light | Cover, or why none | What goes on round it | What the player does |
|---|---|---|---|---|---|---|
| 1, 2, 4 The bank | 56 by 21, open sky | Flat mud beside a hill of root | Day or night | Two hide shelters, the root. The open mud is there to be shot across | The taps, the cups, the river | Runs between cover |
| 3 Under the root | 12 by 3, root 2.6 overhead | A low shelf beside water | Shade | The zealot with the spear, as long as they're between the player and the bow | Water on one side and the root on the other | Stays close to a spear |
| 5 The climb | 9 up | Bark, leaning in on one side and out on the other | As outside | Going round the corner | Mud below to fall on | Climbs |
| 6 Tapping room | 10 across, 3, 2 down | Round | A crack of light under a door | Not needed: a rest | Buckets, humming, the cups rattle | Listens |
| 7 to 13 The round road | 215 long, 4 wide, 4 high, 8 to 12 down | A round tunnel that always bends, so they never see more than 20 metres of it | The player's torch, and glints in the sap | Six hollows, all different: deep, shallow, sunk, raised, one person wide, wired | The rumble and the dust | Goes from one to the next |
| 14 The old gatherer's hall | 17 by 15, 5, 7 down | Round, with the road right across it | Lamps | The stone under the bowl stops a swing of the axe. The road is the danger | Two handles, a wall of boards | Fights across the road |
| 15 The homes | 14 by 12 and 14 by 8, 4.7, 18 down | Two soft round rooms | Three small lamps left burning by the old gatherer | Not needed: quiet | Hearths, hammocks, small shoes, a painted frog | Looks |
| 16 The benches | 18 by 9, 4.7, 18 to 20 down | Long, open on one side to the road | One lamp | Six metres back from the road is safe | Benches, bundles, a painting | Thinks |
| 17 Inside the worm | 6 by 3, 2.4 | Ribs | Dim red | None, nobody's there | Baskets, bones, a ring | Is carried |
| 17 The landing | 13 by 6, 4, 27 down | Square, one side open to the road | None. Bring a torch | Not needed | A bench, a drip | Gets out |
| 18, 26 Flooded cave | 20 by 12, 9, water 4 deep, 31 down | A bowl of water with a ledge 0.8 wide round one side. Later mud with a fallen ledge across it | None | The slopes at both ends, where leeches are slow | Mushrooms, a chest under the water | Crosses above, then below |
| 19 Bowl hall | 18 by 15, 5, 27 down, side room 4 by 6 | A plain wide hall, with a small room beside it | Lamps | The side room's narrow door. The hall is bare so that the worm can reach all of it | A shrine, clay with light behind it, grooves in the floor | Carries a bowl |
| 20 The round cave | 19 by 13, 5.5, 28 down | Round, with a narrow way in and a small barred door across from it | None | None: that's what the sap is for | A dead gatherer, baskets of wax, a crack that takes the drip | Holds a dreugh still and gets behind it |
| 23 Amber hall | 16 by 14, 5, 21 down, and 20 under the glass | A flat floor like cloudy glass | One oil lamp at this end, seen in the floor | Not needed | Chopped root, sacks | Walks on a line |
| 24 The gallery | 45 long, 3.8 wide, falls from 21 to 40 down | One long slope | Darkness between two lamps | None: there's nowhere to go but the door | A side hollow, a bowl | Holds what's behind them |
| 25 The gap | 13 by 23, 6, and 22 deep | Two ledges and a drop | An oil lamp on the far side | The stump of the bridge, which hides one person from the bow and is too far back to throw from | Three posts, glazed walls, the worm | Crosses on its back |
| 27 The green door | 18 by 10, 5.2, 40 down | Long, open on one side to the road | The second lamp's glow, and a small one by the bed | Six metres back from the road is safe | A bed, food, a spear, a scrape | Looks for a key |
| 28 The small room | 7 by 6, 3, 41 down | Round | A candle | Not needed: a rest | Torn robes, writing | Reads and gets ready |
| 29 The heart | 34 by 30, 9, 50 down | One great round hall, with a ledge three metres up on its west side | Four cups of sap that glow, then only what's behind the black sap | Four pillars and the ledge, below | Two bowls, a wall that something beats on | Fights |
| 30 The small room | 9 by 6, 4, 50 down | Round | The skin of sap over the chest glows through its hide | Not needed | The First Tap, the chest | Takes what they came for |
| 31 The last bench | 10 by 6, 4, 50 down | Square, one side open to the road | The same glow, behind them | Not needed | A bench, a dry bowl | Goes home |

## How they die in each, and what somebody who knows does

| Place | How a first-time player dies, or why it's a rest | What somebody who knows does |
|---|---|---|
| 1 River bank | Stands still in the open and is shot | Keeps moving and is at the shelters in about six seconds |
| 2 Hide shelters | Runs in behind the nearer one, on to a spear | Looks for feet under the hide and goes to the far one |
| 3 Under the root | Backs away from the spear into the line of the bow | Walks right up to the zealot with the spear and stays there |
| 4 Bench facing mud | The bowman on the rock, if nobody has dealt with them | Sits down behind the bench and shoots back |
| 5 The climb | Is shot while climbing and falls nine metres | Shows themselves on one side, then climbs the other |
| 6 Tapping room | A rest: nothing attacks | Lifts the bar on the door to the bank |
| 7 Round tunnel | The worm, within half a minute | Follows it up as soon as it has passed |
| 8 Baskets | A rest, as long as they're in it | Counts one pass, then leaves as it goes up |
| 9 A second hollow | Stops here and is crushed | Sees the polish and runs on |
| 10 Hole in the floor | Jumps in early and wakes the puddle, then can't climb out because the worm is above | Jumps when the dust falls and is out four seconds later |
| 11 Hanging roots | Waits inside. The centipede comes through the wall and throws them on to the road | Steps in when the dust falls, out as the worm goes by |
| 12 Broken cart | Fights the zealot in the road until the worm comes | Goes straight past the shield into the space and fights from there |
| 13 Near the top | Dives in over the wire and the log swings. Or leaves after the worm goes up. It comes back down on them | Jumps the wire and sets off after it has gone down |
| 14 Old gatherer | Stands in the spill as the worm comes | Goes to the second handle and waits for the gatherer to cross |
| 15 The homes | A rest: nobody lives here now | Takes the potions |
| 16 The benches | Runs at the worm before it has settled, or along the road after it | Waits by the steps, then walks in |
| 17 A bench in the dark | A rest, unless they stand in the road when it comes back | Lights a torch and goes on |
| 18 Flooded cave | The ledge breaks in the middle and four leeches are under it | Jumps the dark part, or kills them one by one from the slope |
| 19 Bowl hall | Carries a bowl to the shrine | Puts it down by the clay and is back at the door in four seconds |
| 20 Round cave | Fights it face to face: two bites, a stagger, then the heavy cut | Runs round it to the pot, throws, and hits it from behind |
| 21 The black sap | Stands by the left-hand wall to watch | Throws and goes back to the sleeping room's end |
| 22 Round road again | The centipede, in the open | Shoots it from a hollow, then takes what's in its nest |
| 23 Amber floor | Steps off the line, or jumps the groove | Throws, waits fifteen seconds and walks the line |
| 24 Heavy door | Pushes at the door while the voriplasm comes | Fills the pot first, throws halfway back, then pushes |
| 25 The gap | Stands at the edge to aim and takes two arrows. Or steps on to the worm as it passes | Draws an arrow, hides from it, steps out, throws, steps back |
| 26 Cave full of mud | Wades to the chest and the leeches wake on both sides | Walks along the fallen ledge |
| 27 Green door | Stands by the door after throwing sap at it. Or stays behind the ring when it closes | Goes straight to the back, takes the key and is out with two seconds left |
| 28 Writing on the wall | A rest: the door shuts out even the sound | Drinks, fills the quiver and goes down |
| 29 The heart | Stands behind a pillar and is caught by the arm that reaches round it. In the last part, throws sap with a pillar in the worm's way | Leads them out from behind the pillars first |
| 30 The small room | A rest: everybody is dead | Takes the skin as well |
| 31 The last bench | The mouth, if they don't wait for it to settle | Fills the bowl and sits down |

The seconds are worked out from the plan at a run of 5.3 metres a second. Nobody has timed them.

## The building, cut through

![A cut through the building](section.svg)

The cut looks north, with each level in its own colour. The river is 1.5 metres below the bank. Everything but the top of the tapping room and the slope into it is below that line, so no daylight comes in below 6. No two rooms have less than half a metre of rock between them. The plan checker measures it.

| The water | Height |
|---|---|
| The river | 1.5 metres below the bank, always |
| The flooded cave before 21 | Its surface is 27.25 down and its bed 31.5. It's rain that has come down through the root. As much runs out as comes in, through a crack in the bed no wider than a hand. That's the trickle on the wet slope and the far ledge (25), which the zealots drink |
| The flooded cave after 21 | None. The crack has broken open wide enough to climb through (34 down). The water has run down the wet slope to the far ledge (40), over the edge and to the bottom of the gap (62), where it sinks away among the roots. Only the trickle is left |
| The third way, when the black sap breaks | The roar that they hear is this same water |

## Before and after the third way is opened

| Part | Before | After |
|---|---|---|
| Round road | The worm comes through | Silent. It can be walked |
| The hollows | Hiding places | The voriplasm and the centipede are out on the road, if they're alive. The burrow behind the centipede's wall is empty |
| Hearth room | Whole and quiet | A hole right through it, to the benches |
| The room with the benches | The worm stops there | The bowl is smashed. The side door is a hole |
| Flooded cave | Deep water, a ledge with a rotten part, a chest under the water | Mud. The rotten part has come away from the left-hand wall at one end and lies from there to the chest |
| Old road | Stopped up, nothing runs on it | The worm goes round on it and has taken the zealot from the green door |
| Bench on the bank | A bench facing mud | The worm comes out there, at the very end |

## The sap pot

There's one pot. It's filled at any drip and holds one throw. The sap is thrown and the pot stays in the player's hand. A second pot in the leeches' chest would have let somebody reach the black sap without the bowl or the dreugh, so there isn't one.

| Where | What for |
|---|---|
| 20 | Holds the dreugh, which always turns to face them, so that they can get behind it |
| 21 | Fills a bowl that nobody can reach |
| 23 | Fills the groove in the floor |
| 24 | Holds the voriplasm for the five seconds that the door needs |
| 25 | Stops the worm halfway |
| 27 | A wrong idea: the worm beats on the door |
| 29 | Both at once, in a fight |
| 31 | Fills a dry bowl |
| Away from here | Holds people and beasts in a fight. It's filled from the skin in the chest |

## The four puzzles

| | The idea | The answer | What they try first, and what it shows them | What draws the eye |
|---|---|---|---|---|
| **The benches** | This is where people waited. They let it swallow them | Keep off the road until it has settled, then walk into the open mouth | The door won't move. Both ends of the road go up a slope that nobody can climb. Whoever's beside it before it settles is crushed | Three benches facing an empty bit of road |
| **The bowl** | It comes for the bowl wherever they put it | Put a bowl down in front of the clay wall, no more than four metres from it. Then get out of the way | The empty place in the shrine, where it catches them on the way. Or a bowl put down a little too far from the clay: the worm drinks it and its head knocks a piece out of the clay, so they see what would work | Lamplight through thin cracks, and the same round frame as its hole. It and the shrine can both be seen through the door from the shelf where they pick up the bowl |
| **The gap** | It's only a bridge while it's drinking | Between two arrows, throw sap into the hollow of the post that it passes over. Then walk across its back | They jump on as it goes by. It scrapes them off. Or they throw sap on the ledge to stop it there: the worm can't get up. The sap holds them in front of the bowman | Old posts in plain view from where they first stand. One has a hollow top, right under where the worm passes. The page, the map and the 3D room all show it |
| **The green door** | What they're looking for is inside the worm | Get swallowed, stay in when the mouth opens, take the key from the body and get out | Sap at the door. It beats on the bronze. The door holds. Searching the room finds nothing | Food left half eaten, a spear where it fell, and a scrape to the edge of the road |

**How they were tried**, in the real code of the 3D rooms. The naive player presses whatever can be pressed, tries whatever they hold, and walks to every open spot, for five minutes at a time. At the benches, walking into the mouth is the answer, so the naive player stays away from it while it's open. Three times in thirty it was still swallowed by accident. The random player walks and presses without any plan, mouth and all, for five minutes.

| | The answer wins | Naive | Random | Wrong ideas that lose |
|---|---|---|---|---|
| The benches | 20 of 20 | 3 of 30 | 1 of 60 | In before it settles. To the ring at the back first. Along the road both ways, while it drinks and after it. The door |
| The bowl | 20 of 20 | 0 of 30 | 0 of 60 | The shrine, the middle of the hall, beside the door, by the worm's own wall, and everywhere more than four metres from the clay. We put a bowl down at 140 spots all over the hall. It broke the clay at every spot within four metres and at no other |
| The gap | 20 of 20 | 0 of 30 | 0 of 60 | Its back as it passes, from six moments. Throwing from cover: none of 223 hidden spots reaches the hollow, at any angle |
| The green door | 20 of 20 | 0 of 30 | 0 of 60 | Sap at the door. Riding and walking straight out. Searching the room |

**In the gap's room, whoever looks straight at the hollow hits it,** from anywhere on the ledge that's near enough. The room's ring on the floor shows where any other throw comes down.

**The gap's bowman** is part of the puzzle. Two arrows kill. The stump of the old bridge hides the player, but no throw from behind it reaches the post. The bowman never shoots at somebody they can't see. So the player shows themselves, gets back behind the stump as the arrow comes, steps out again once it has gone by, throws in the two seconds that the next one takes to draw and gets back.

**Nobody jumps the gap.** It's nine metres from edge to edge. Nobody has measured how far a jump goes in our game, so these figures are worked out and not tried. Somebody who sprints off the edge at 7.1 metres a second falls 4.2 metres in 0.9 seconds and goes 6.5 metres in that time, before any jump is added. So we assume that a good jumper can reach the posts.

- The nearest post is broken to a point and the second on a slant, 2.6 and 4.4 metres below the edge, so there's nothing to stand on. Both are glazed below the break.
- The hollow post is six and a half metres out and four metres down. It can be landed on. It's in the worm's road, so the next pass kills whoever is on it. The far face above it is glazed and can't be climbed.
- From there, or straight from the edge, somebody might get into the worm's hole under the far ledge. A hump closes that road a few metres in, so it doesn't lead to the green door. The worm comes through it on every round.

The 3D room has no jump. Its card says so in one sentence, because whoever tries it should know that they're missing nothing.

**The green door can't be skipped.** On the earlier rides there are only baskets and bones behind the ring. The zealot who lived at the door had the key on them. The worm took them after the third way was opened and it began to run on the old road. The door holds because it's bound with bronze and set in solid stone. Everything else that the worm has broken was clay, bark or old sap.

**Climbing round them.** The climbing mod takes hold of a slope as well as a wall and lets go only where a wall leans out by about a third of a right angle (`docs/research/mods/climb-anything.md`, section 1). So every wall that matters leans by that much or more and is on the layer that the mod refuses. The humps, the posts and the pillars can't lean, so the layer is what stops a climber there. The clay wall can be climbed and there's nothing above it. Somebody with the stamina can climb along the wall of the flooded cave, past the rotten ledge. That's allowed, because nothing there is a puzzle.

**Walking along the worm's road** to get round a room: each stretch ends at a hump or at the gap. There's one between the gap and the green door. The road past the heart has a hump on each side of the hole, so nobody gets to the last bench or the chest without the key that Listens-Below wears.

## The worm's times on the round road

The road is 215 metres long as it's drawn. The worm is 14 metres long, moves at 14 metres a second and drinks for four seconds at each end, so a full round takes 38.7 seconds.

| From, to | Metres | Seconds if they leave after it goes up | After it comes down | Needed at a run in the film (2.9 m/s) | At a sprint in the film (3.9 m/s) |
|---|---|---|---|---|---|
| Foot to baskets | 14 | 29.9 | 6.9 | 4.8 | 3.6 |
| Baskets to shallow | 28 | 26.9 | 9.9 | 9.7 | 7.2 |
| Shallow to hole | 26 | 23.0 | 13.7 | 9.0 | 6.7 |
| Hole to roots | 30 | 19.0 | 17.7 | 10.3 | 7.7 |
| Roots to cart | 30 | 14.7 | 22.0 | 10.3 | 7.7 |
| Cart to wire | 30 | 10.4 | 26.3 | 10.3 | 7.7 |
| Wire to hall | 26 | 6.4 | 30.3 | 9.0 | 6.7 |

The film takes away 45 in every hundred of somebody's speed (a run is 5.3 metres a second and a sprint 7.1). From the baskets straight to the hole is 54 metres: 18.6 seconds at a run and 13.8 at a sprint, with 23 to do it in. After it comes down there are 13.7, so even a sprint is just too slow.

The film of sap that slows people is a part that needs trying. If it can't be done, we make the worm faster, so that Wire to hall still can't be run after it goes up. Without the film a sprint takes 3.7 seconds, which fits into 6.4. Then stop 13 would lose its point.

Somebody who leaves at the best moment can pass two hollows at once if they sprint and their stamina lasts. That's a brave way through and we allow it.

## Who's here, and why

Health and attacks are from `docs/research/dungeon-design/v2/enemies.md` and `skyrim-measured.md`. In their own mods the levels of the voriplasms, the dreugh, the centipede and the behemoth follow the player's. Ours are fixed: level 50 for the dreugh, the voriplasms, the old gatherer and the centipede, 45 for the zealots and the leeches, and 60 for Listens-Below. Their health is the guide's for this band (section 1, the last table). The zealots and the leeches are ordinary enemies with 410 each. The centipede and the voriplasm at 10 are strong ones with 1,200 each. The bigger voriplasm at 24 has 2,300, because nobody is meant to fight it. The rest have theirs in the table.

| Who | Where | Their job | Lost without them | What answers them | Killed early, or never met |
|---|---|---|---|---|---|
| Zealot with a bow | 1, 2, 5 | Drives them into the shelters, then makes the climb dangerous | No reason to use the cover | Keep moving and change sides on the climb | The climb is quiet |
| Zealot with a spear, hidden | 2 | Punishes the obvious cover | The shelters are just safe | Stop short | They come out and fight |
| Zealot with a spear | 3 | Blocks the shelf and is the only cover on it | Somebody stands and is shot | Stay close. They're between you and the bow | They're on the shelf whenever you come |
| Zealot with a bow | 3, 4 | Makes hanging back from the spear worse than facing it and covers the water | The shelf is one man with a spear | Keep somebody in the way, swim under, or kill them | The shelf and the water are easier |
| Rootworm | 7 to 31 | The dungeon | All of it | Never killed | Never |
| Voriplasm | 10 | Makes going in early wrong | A second easy hollow | In late, out at once | The same one is out on the road at 22, unless it's dead |
| Ashen giant centipede | 11 | Comes out after them, so it can be given to the worm | They never see the worm kill something else | The same | Hunts on the road at 22, unless it's dead. Its burrow is open either way |
| Zealot with a shield | 12 | Takes the one space. Bashes and staggers | An empty hollow | Kill them or get past them | The space is free |
| The old gatherer (1,200 health, long axe) | 14 | Brings sap into a fight and shows that somebody was feeding the worm. Carries the key of the way down | The worm has no reason to run up and down | Pull the other handle | Can't be missed: the way down is locked |
| Four giant leeches | 18, 26 | Own the water, then the mud | Wading is free | Fight on the slope | The dead stay dead. With all four dead the chest is theirs at 18. 26 is a way through |
| Dreugh broodmother (1,200 health) | 20 | It always faces whoever's nearest, so the sap is what gets them behind it. It lies between them and the door | The pot is a gift. Nobody learns what it does | Hold it, then go round | It's shut in, so it's always there. Killed without the sap, the pot is still beside the door |
| Great voriplasm | 24 | Takes away the five seconds that the door needs | A door that's slow to open | Hold it | It can't pass the shut door |
| Zealot with a bow | 25 | Makes them throw between two arrows | Aiming takes no nerve | The stump and keep moving | Shot across the gap: a good archer's reward |
| Listens-Below (5,700 health) | 29 | The end of the story and of the worm | No ending | Below | Can't be missed. As the player comes in they lift the lids and speak. The player has one of two answers: "Come up with me" or "Let me past". Both end in the fight. So does walking away. Shot or stabbed before they speak, they say nothing and attack. The lids are off by then, because one pull lifts both and it's the first thing they do. Their words are on the wall at 28 as well |

**Nobody is at** 6, 8, 15 to 17, 21, 23, 27, 28, 30 and 31, so that they can look, rest or think. The worm, a trap or a drop is enough at the others.

Seven zealots are alive when the player comes: four outside, one by the cart, one at the gap, and Listens-Below. An eighth lives at the green door until the third way is opened. The zealot by the cart came in by the hole at the top after the way down had been stopped up. The worm keeps them in that space. Nothing in the place says how long they've been there, so the page doesn't either. The old gatherer isn't one of them.

**How the zealots got to the old road.** They told the old gatherer that they'd come to pray at the heart. The old gatherer let them through (14 and the wall at 28), which is why the old gatherer now lets nobody through. They went down past the benches and in by the third way, which was open then. They closed it behind them from inside with black sap, to keep the worm out. Then they broke the ways behind them, as Listens-Below told them to on the wall: they chopped six metres out of the root under the amber floor (23) and pulled down the bridge (25). The big voriplasm came up out of a side hollow since. They can't leave and don't mean to. They brought sacks of dried fish (23) and there's water on the far ledge (25), the trickle from the flooded cave. There are no ropes, no holes to the surface and no daylight down there. They light it with oil lamps, one at each end.

**What the others eat and drink.** The zealots outside fish in the river. The old gatherer fishes in the same river, from the bank outside the tapping room's door. They walk there through the tapping room and bar the door to their hall again when they're back. While the player is here they stay in the hall. The leeches, the centipede and the voriplasms live on what comes into the root. The rest is dark and needs a torch.

**How the dreugh got there.** The families kept it. Dreughs are hunted for their wax (`docs/research/dungeon-design/v2/enemies.md`, 10). The skins of sap were sealed with it. Argonians have lived beside them before: "At Bogmother ... dreugh lived peacefully beside the Argonians" ([loading-facts.md](../../../../../story/lore/topics/loading-facts.md), line 242). Keeping one for its wax is ours. It was carried in small, by the side passage. It has lived on the drip in its cave ever since, which is why that drip never leaves a puddle. Now it's 3.3 metres across. The side passage is 2.2 and the door is one, so it can't leave. The gatherer came by the small door with a pot to fetch sap, barred it against the worm and was killed.

## Traps, and what gives them away

| Trap | The sign |
|---|---|
| 9 The shallow hollow | Polished all the way in. The safe one is dusty |
| 13 The wire and the spiked log | A groove rubbed in the bark on both sides |
| 18 The rotten ledge | Dark, with little white mushrooms. The sound part has dry cracks |
| 23 The amber floor | Faint dark lines where it holds |
| 27 The door | Dents from the last time something beat on it |

The log only does harm. Nothing is knocked anywhere. It takes about 237 health after armour ([danger.md](../../../../../docs/design/danger.md), D5), so it kills somebody who's already hurt, and a mage outright.

**What they're made of.** Every trap is something that the people here had for an ordinary use: the wire is a cup cord, the log is a beam that held up a tapping stage. The rest is what the root did by itself. The worm is the biggest trap in the place and has a sign too: the rumble, then the dust, three seconds before it comes.

## What gets past each stop early

| Stop | Somebody who | Gets |
|---|---|---|
| 2, 3 | Goes round by the other side of the root | To the climb, with an archer and maybe two spears behind them |
| 5 | Climbs the far side, out of the bowman's sight | To the top. That's the answer |
| 7 to 13 | Sprints two hollows at a time | Up, if their stamina lasts |
| 14 | Runs past the old gatherer | To a locked door |
| 16 | Walks along the road | To a hump that nobody can climb, with the worm behind them |
| 18 | Swims straight across | Across, past four leeches |
| 19 | Waits | Nothing. Only the worm breaks the clay |
| 20 | Kills the dreugh without the sap, or runs round it to the door | Out. The pot lies beside the door. The door stays open both ways. Somebody who leaves the pot walks back in from the landing for it |
| 21 | Shoots at the black sap | Nothing. It's as hard as stone. Only a potful on the far side brings the worm through it |
| 23 | Jumps the groove | Through the glass. It's six metres long with a bend before it. The far end is a root half a metre wide |
| 24 | Sprints to the door | There first, but the door needs five seconds and the voriplasm doesn't |
| 25 | Jumps | Above, "Nobody jumps the gap" |
| 27 | Goes behind the ring on an early ride | Baskets. The zealot is still alive at the door then |
| 29 | Runs straight through the hall | To a small door that only the key on Listens-Below opens |

## The two minibosses

Both have 1,200 health, which is 18, 9 or 14 good blows for somebody who put their levels into health, stamina or magic ([danger.md](../../../../../docs/design/danger.md), D5).

| Who | What they do | What it takes off | When to hit back | What the room does |
|---|---|---|---|---|
| The old gatherer (14) | Swings the axe across | An ordinary blow, 99 after armour | After the swing, from the side it came from | The road between them is safe for 30 seconds at a time |
| | Brings it down overhead, with a step | 148 | While the blade is in the floor | It carries them into the road |
| | Pulls the handle | The worm kills whoever's stuck | While they walk to it | The second handle does it to them |
| The dreugh (20) | Two bites, each of which staggers | 99 | Between the second and the next | The cave is round, so there's no corner to be held in |
| | A cut from either side, then a heavy one that staggers | 99, then 148 | After the heavy one | Held in sap it can't turn, so go behind it |
| | A lunge at somebody close | 148 | Straight afterwards | Keep more than two lengths away, or hold it |
| | Held, with somebody behind it | Nothing. It can't turn round | For fifteen seconds | Two paths round it, one each side |

The worm does nothing to the dreugh. It's too wide to get in, so it beats on the rock outside.

The dreugh's attacks are its own list in `skyrim-measured.md`. The figures are the guide's for the band and not its mod's.

## The old gatherer

They fight with a long-handled axe, the one that opened the bark for new taps. They know the worm's sound, so they pull their handle when they hear it coming and that's why it's there three seconds later. It was coming anyway, about every half minute. The spill holds whoever's in the road.

The player's handle works the same way. Both handles are on the walls, one each side of the road where it crosses the hall. What puts the old gatherer in the road is that they have to cross it to reach somebody who stands by the other handle. Pull it as the dust falls. Pulled at any other time, it holds the old gatherer for fifteen seconds and no worm comes, which is useful too.

The worm does 1,200 harm to the old gatherer, which is all of their health. It kills the player as well. The key of the door behind the bed is on the old gatherer's body and the body stays.

## Listens-Below

The body is the spiny behemoth's, 4.2 by 5.3 by 3.8 metres, with a reach of 2.1. The hall is 34 by 30 metres and nine high. Four pillars three metres thick stop a charge and a swipe. They're covered in smooth old sap, so nobody can hang on one. They don't stop a power strike that reaches round them. They never break.

**One ledge, for an archer.** It's three metres up on the west side, two metres deep and four long. It can be climbed in a second or two. From up there an archer gets one good shot while Listens-Below comes across the hall. Then both arms together reach it and knock whoever's there back down.

| Attack (from the body's own list) | What the player sees | When to hit back |
|---|---|---|
| Left and right swipe, and to the side | One arm goes back | Little time. Step in under the other arm |
| Left and right power strike | One arm goes right up. It staggers through a shield | About a second afterwards |
| Both arms together | They rear up. Don't block it | The best moment |
| Backhand | Only at somebody behind them | None. Don't stay behind them |
| Running and sprinting strikes | They run at the player and strike at the end of the run. It isn't a leap across the hall | If a pillar is in the way, they stop against it |
| Howl | They stand still and the hall shakes | Run in, or drink a potion |

1. **The cups (1,900).** Four clay cups full of fresh sap hang on cords. Each cord runs over the roof and is tied off at chest height on a pillar. Shoot a cup, or cut its cord with any weapon, when they're under it. The sap falls and holds them for about six seconds. *It ends* when they howl and every cup in the hall falls and smashes. There are no cups left, so the player can see why that stops working. Each leaves a small puddle that holds whoever steps in it for about six seconds.
2. **The pot (1,900).** The player throws the sap. There's a drip with a full bowl at the north-west and another at the south-east. Filling the pot takes a second with their back to the hall. Since the lids came off, the worm has been beating on the black sap in the east wall, louder each time, because it wants those two bowls. *It ends* at the next howl, when the black sap bursts. The worm comes in, smashes both bowls and goes back.
3. **Both (1,900).** The same throw holds them and brings the worm, in about five seconds. A hit takes a third of this part, so three hits finish them. The player's own blows count as well, in any mixture. Anybody in the worm's way dies. The pillars stop the worm too. From its hole it has a clear way to two thirds of the floor (494 of 749 squares), so the player has to lead them out from behind one. That turns the pillars round: in the first two parts they help the player. In the last they get in the way.

Without a bow or a spell, they cut the cords. Whoever does it stands at a pillar with their back to somebody who runs.

**What in the room answers each attack**

| Attack | Part 1 | Part 2 | Part 3 |
|---|---|---|---|
| The run, and the strike at the end of it | A pillar stops it | A pillar stops it | A pillar stops it, but it stops the worm as well |
| Swipes | The far side of a pillar | The same | The same |
| The power strike | Nothing: it reaches round a pillar. Step back | Nothing, but sap at their feet stops them stepping after it | The same |
| Both arms, which reach the ledge as well | Step under, or a cup holds them out of reach | Sap | Sap, and the worm |
| The howl | The cups fall. Stay clear of the puddles | The wall bursts. Stay out of the line from the hole | There isn't one |
| What's left to use | Four cups, the pot they came with | Two bowls, the pot | The drips, the pot, the worm |

**How much the pillars hide.** They stand ten to twenty metres apart. Each hides a strip as wide as a person from somebody in the middle of the hall, about a fourteenth of the floor between them. From the middle that isn't much, which is why the fight never settles behind one.

**Counting the openings.** Each part is 1,900 health: 28, 14 or 22 good blows. On a boss we count one blow in five seconds for a fighter, one in eight for an archer and one in seven for a mage, which allows for getting away ([danger.md](../../../../../docs/design/danger.md)). For somebody who's held we count a blow every second and a half. Nobody has timed any of it.

| Part | Each opening | So it takes |
|---|---|---|
| 1 | A cup holds them for six seconds: four blows. Four cups are 16 blows | The rest, 12 for the slowest, come after the rears and the power strikes |
| 2 | A potful holds them for 15 seconds, less two to get there: eight blows. Then they need about ten seconds to fill the pot and get a throw in | Four potfuls for the slowest, two for the quickest |
| 3 | A potful holds them for four seconds until the worm comes, which takes 633. Then they're down for five: three blows | Three hits by the worm, or two and a few blows |

The band asks for a fight of five and a half to seven and a half minutes.

**Run straight at them.** It's 25 metres from the foot of the slope to the middle of the hall, five seconds at a run. They come to meet whoever does it, so they meet halfway with a pillar on each side. The first cup hangs nearer to the door than that. Nothing is skipped.

**Stand off with a bow.** The hall is 30 metres long, which is under six seconds at a run. We count one arrow in eight seconds for an archer on a boss. So somebody who stands still gets an arrow or two for each run. The slope bends before it reaches the hall, so nobody can shoot in from it. They're too big for it. If they can't get at anybody for eight seconds, they go back behind the pillars and heal.

**However they die,** the key is on the body. The body stays. What they say is also on the wall at 28.

## Branches

| If they | Dead? | Where, and with what | How they go on | What's missed |
|---|---|---|---|---|
| Fall from the root (5) | No, but hurt | The mud, with any zealots that are left | Climb again | Nothing |
| Swim round the shelf (3) | Only if the bowman hits them | The far bank | Up a slope | The fight on the shelf |
| Run past the old gatherer (14) | No | At a locked door | Back to the fight | Nothing |
| Stay in the worm (17) | No, if they're in front of the ring | The next bowl along | Wait for it there | Nothing |
| Look behind the ring on an early ride (17) | Yes, if they stay when it closes | In the worm | Baskets and bones. They know how it opens | Nothing |
| Pour sap by the bench on the bank, before the end or after it (4, 31) | No | The bank | There's always sap nearer to the worm, so nothing comes | Nothing |
| Jump down to the posts or into the worm's hole (25) | Yes | The gap | Again | Nothing |
| Fall in with the leeches (18) | Perhaps | The pool | Slopes at both ends | Nothing |
| Put the bowl down in the wrong place (19) | Perhaps | The hall | The drip over the shelf keeps the bowls there full, however many are taken | Nothing |
| Kill the dreugh themselves (20) | No | The cave | Out by the small door, with the pot beside it | They see what the pot does at 21 |
| Leave the cave without the pot (20) | No | The landing | Back in by the small door, which is open now | Nothing |
| Carry a bowl out of the hall (19) | No | The broken clay | It's in their pack. The script takes it out there and puts it back on its shelf | Nothing |
| Throw the sap early at 21, with the worm below | No | The room with the benches | It comes when it has been up to the old gatherer's bowl | Nothing |
| Step on the patch before it has set (23) | No | Stuck for a few seconds | It sets | Nothing |
| Don't hold the voriplasm (24) | Yes, if it catches them | The gallery | Again | Nothing |
| Cross the gap and want to go back (25), before the end or after it | No | The far ledge | Fill the pot by the green door and throw sap down into the post from there. It's two and a half metres out from that edge and four down. The worm still goes round the old road after the end, so it still stops there | Nothing |
| Go back through the heavy door (24) | No | The gap's first ledge | The slab opens from both sides in the same five seconds. They fill the pot first, at the drip by the gap's way in. The voriplasm is in the gallery or its side room. They throw a potful in front of it and run past. It's slower than they are and it stops at the amber hall, because the glass wouldn't carry it | Nothing |
| Leave the last fight (29) | No | The last wall | Down again. The fight starts from the beginning | Nothing |

Nobody who has taken the pot can lose it. It can't be dropped. There's a drip in every room that needs it.

## Joins

| From, to | How | How they arrive |
|---|---|---|
| Bank to round road | The slope from the top of the root, or the tapping room's door once it's unbarred | In the quiet tapping room |
| Round road to homes | The old piece of road behind the old gatherer's bed, by a door in the boards that the old gatherer has the key to | After a fight, with beds and potions |
| The homes to the benches | A passage from the sleeping room. The roof falls in behind them | Unhurt. The worm is the way on, and the way back up to the old gatherer's hall |
| Benches to landing, and back | In the worm | In the dark, with nothing there |
| Flooded cave to bowl hall | The ledge or the slope, then a passage into the side room | Wet. The passage is dry and empty |
| Clay wall to the dreugh's cave | A few steps of the worm's road and a side passage | Straight into a fight |
| Cave to landing | The small door and a few steps of the worm's road | After a fight, at the bench |
| Benches to old road | Through the black sap | The amber hall is still. They can stop at its edge |
| The gap's far ledge to the drained cave | A wet slope going up | On the mud's edge, before the leeches can reach |
| The writing to the heart | The slope, three metres wide | Rested |
| Heart to bank | In the worm, which shuts the way behind it, or on foot by the way they came | In daylight |

Nobody is shut in. Between 15 and 21 the way out is the worm, which comes about every two minutes. After that, all six levels join up on foot.

**The water.** The bed of the flooded cave is 31.5 metres down. It runs out through a crack in the bed, down the wet slope to the far ledge of the gap at 40 metres, and over the edge to the bottom at 62.

## How they find out the story

| Fact | Where |
|---|---|
| The families bled it to death | The taps (1), the farewell (15) |
| They sold the sap | The farewell (15) |
| They left in good time | The farewell, no blankets (15) |
| The old gatherer stayed to feed the worm | The answer under the farewell, the bed by the bowl (14), their own words |
| The worm carried people | The benches (16), and then the ride |
| The zealots kill whoever comes, for their leader | The rings (1), the wall (28) |
| The zealots stopped up the worm's road behind them | The handprints on the inside (21) |
| The zealots went through the old gatherer's hall to get down and broke the ways behind them | What the old gatherer shouts (14), the chopped root and the sacks (23), the bridge (25), the wall (28) |
| The worm has taken one of them | The half-eaten food, the spear and the scrape (27), the body |
| The families kept a dreugh for its wax | The baskets of wax (20) and the sealed skin (30) |
| Listens-Below drank the sap, why, and what it did | The wall and the robes (28), their own words (29) |

## If you come at another time

- **You've never heard of it.** Nobody has to send them. It's the same place. The zealots attack whoever comes.
- **You've been to Helstrom or White-Tooth Mound first.** The relatives or the captive have said that the root died and that one last skin of sap was left in it. Nothing inside changes.
- **Halfway through.** What's dead, broken or opened stays so. The worm is wherever its sap is.
- **After the end.** The worm still goes round the old road. The hole on the bank has fallen in and nothing brings the worm back to it, so the last bench is a way out and never a way in. Somebody who comes back walks in by the tapping room. The zealots outside are as they were left.

## Coming at any time

If somebody saves, leaves and comes back: the worm starts its round again from its hole. Broken walls stay broken, handles go back, a bowl that was carried is back on its shelf, the clay keeps the piece that was knocked out of it, a pool of sap is gone, the mended floor stays mended. The dead stay dead. Somebody who saves on the worm's back is put back on the ledge. Somebody who saves inside it is let out at the next bowl. The boss starts again from the first part. The place never resets.

## Can we build it?

The grades are the guide's (section 14). Where the file doesn't settle it, the row says what has to be tried. **How many new things there are.** The dungeon is about two: the worm and the sap. Each section may add one. Outside, it's the archer's two spots. On the round road, it's the old gatherer pulling a handle. In the homes and the deep root, it's a floor that breaks. On the old road, it's the door that takes five seconds. The heart adds none. Everything else uses its plainer version from the start. Those rows say "plainer from the start".

| What the player sees, and what it's for | How | How sure, and the file | The plainer version |
|---|---|---|---|
| **The worm.** Being swallowed and let out | A box in the mouth, a fade and a shake. They're moved to another room | Made of known parts. Our ride does the fade and the shake, but from a talk line and with a fast travel (`docs/design/blocks.md`) | Use the mouth, with "Get in" |
| The inside of the worm (17, 27) | A small still room of ribs. The ring at the back is a piece that's swapped for an open one. The body and the key are put there when the third way opens. A save made in there loads in there. The script lets them out at the next bowl | Made of known parts | The ring is always open. The back is further away |
| The worm running past | A model moved by a script, with killing boxes that switch on in turn | Made of known parts (`docs/research/skyrim/moving-things.md`). The bend and the humps have to be tried | It shows in the dark at one end and vanishes at the other |
| The worm settling, then standing with its mouth open | A still model that shakes, with a killing box down its side. When the box goes off, the dust stops and the open mouth is swapped in | Made of known parts. Nobody is knocked down | The same |
| Its back as a bridge (25) | The same still model, with an unseen floor for twelve seconds. The top of its back is half a metre below the ledges, so it can be stepped onto. Somebody who saves there is put back on the ledge when they load | Made of known parts | Old planks fall across when it stops |
| Being scraped off | While it moves there's no floor on its back. Whoever drops onto it is in a killing box | Made of known parts | The same |
| Breaking a wall | The wall is swapped for a broken one behind dust | Skyrim does it (`docs/research/skyrim/moving-things.md`) | The same |
| Beating on a wall or the green door (23, 24, 27, 29) | Sound, dust and a killing box on its side. The door doesn't move | Made of known parts | Plainer from the start |
| The worm runs over a creature, a person or Listens-Below | The same killing boxes. Each hit takes its share when the worm has passed | Made of known parts | Plainer from the start |
| It goes for the bowl carrier (19) | A script watches for the bowl leaving the side room. The worm's model is sent to where they are | Made of known parts | Ten seconds after the bowl leaves the side room, it fills the whole hall. That's long enough to put the bowl down by the clay and get back |
| The shelf of bowls | A bowl is a thing in the pack. The script sees it leave the shelf. Each time the player comes back into the side room, the script puts one back. At the broken clay, which is the only way out of the hall, the script takes the bowl out of the pack and puts it back as well | Made of known parts: a script that adds and removes a thing | Three bowls that stay on the shelf. Using one takes a mark called "full bowl". The mark goes when they leave |
| Sap on the bank's bench (4, 31) | The patch tells the worm where it is. The worm's script picks the nearest, which is never this one. Nothing new | Made of known parts | The pot can't be thrown on the bank. The bowl there can't be filled, because it's full |
| The worm backs away from the bank (31). The mud shuts | The player is put down in front of the bench, looking away from the mud. The still head is swapped for the whole bank of mud behind dust and a rumble | Skyrim does it (things switched on and off) | The same |
| A piece falls out of the clay (19) | The clay has a second, cracked state, swapped in behind dust | Skyrim does it | Plainer from the start |
| **The sap.** The pot | A spell that costs nothing, with a lump of sap for its missile. The pot stays in the hand. It can't be cast while sitting down. It leaves a patch where it lands and takes the "full" mark off the player. Our own, and the clay rattle in the Dark Souls level wants the same thing | Made of known parts, to be tried first of all | It can be thrown only at marked places, by using them. Away from here it's then a spell that slows |
| The patch brings the worm | The patch tells the worm's script where it is | The same trial | Marked places only |
| The patch holds people and beasts, the player too and stops a jump | A box that stops whoever's in it from moving | Made of known parts. A held beast mustn't become something you can walk through (the guide's warning), so that's tried | It slows them by nine tenths |
| The patch mends the floor (23) | One marked spot. Fifteen seconds after a pot lands on it, the missing piece is switched on | Made of known parts | The same |
| Cups that fall on Listens-Below | A cup that's hit, or a cord that's struck at its pillar, puts a small patch under the cup. At the howl they're all swapped for broken ones | Made of known parts | The first part goes without cups |
| Filling the pot: at a drip, and from the skin after they leave | Use the bowl. The skin is a thing in the pack that puts the "full" mark back | Made of known parts | The same |
| Filling a dry bowl (31) | Use the bowl with a full pot | Made of known parts | The same |
| The film on the round road | The same box, weaker | The same trial | A faster worm |
| **Outside.** The bowman guards one side of the root | They stand at one of two marked spots, whichever is nearer to the climber, near enough to the edge to see down the bark | Made of known parts. That they can hit somebody that far below them has to be tried | They stand still. The other side is free |
| **Round road.** The old gatherer pulls a handle | They step to it and play the movement. The script pours | Made of known parts | The old gatherer steps off the road when the rumble starts. The script pours by itself |
| The player's handle | A handle that works something in its own room | Made of known parts. Our quest tools refuse a switch and its work in one room today (`tools/questform/rules.py`, lines 1083 and 1084), so that rule has to be changed first. Count on it and list it | The same |
| The centipede breaks out of its wall (11) | The same swap as any broken wall, with the creature behind it. The bulge and the crumbs are part of the wall's own model | Skyrim does it | Plainer from the start |
| The zealot with the spear stays on the shelf (3) | They're told to hold their spot until somebody is within three metres or hits them | Skyrim does it | They stand on a shelf that their walking ground doesn't join to |
| They stop the bowman's arrows (3) | Nothing is made for it. Somebody's body is in the way. Nobody has tried whether our arrows stop in it, so that comes first. The guide lists it as cover (section 10, "Somebody else") | Made of known parts | A screen of hide stands beside the spot and hides one person from the rock |
| Leeches that lie still in the mud (26) | They lie in plain sight until somebody steps near. The script that wakes things in ambush does that (`skyrim-measured.md`, "How it is built") | Made of known parts | Plainer from the start |
| The lids over the two bowls (29) | Two lids hang on one cord. As the player comes in, the lids go up and the sound of the worm in the wall is switched on | Skyrim does it (`docs/research/skyrim/moving-things.md`) | The lids are switched off behind a pillar's edge with a creak |
| The puddle that gets up (10) | The voriplasm, lying still, in a dip in the floor as deep as it is. The bones are ours. It's 3.3 metres by 4.7 and 2.1 high when it's up (`skyrim-measured.md`, section 7), so how flat it lies has to be tried | Made of known parts | A puddle that's switched off as the voriplasm rises from under it |
| The voriplasm and the centipede after the change | If they're alive, they're moved onto the road when the third way opens | Skyrim does it | The same |
| **Homes and deep root.** The rotten ledge (and later the amber floor) | Our own pieces, that fall when stepped on | Made of known parts | A gap in the ledge, and openings with thin sap drawn over them |
| The falling roof (15) and the shutting way in (19) | A heap of rubble switched on behind dust and a loud noise, out of the player's sight | Skyrim does it | Plainer from the start |
| The door in the boards behind the bed | A locked door and a key on a body | Skyrim does it | The same |
| Putting the bowl down | It's a thing in the pack. There are six marked spots | Made of known parts | Plainer from the start |
| The dreugh's lunge | Its own lunge bite, at short range (`skyrim-measured.md`). Nothing shows how far its jump attack goes, so nothing depends on it | Skyrim does it | Plainer from the start |
| The small door (20) | A door with a bar on one side. It stays open once it has been opened | Skyrim does it | The same |
| The centipede's burrow (22) | A passage behind the broken wall, as wide as the centipede | Skyrim does it | Plainer from the start |
| The water running out (26) | Two states of the cave: water, or mud and a fallen ledge | Skyrim does it | The same |
| Mud that slows | The box that the film uses | The same trial | No slowing |
| **Old road.** The stone door that takes five seconds (24) | Using it starts a wait of five seconds with a sound. Moving away stops it. Then the door opens | Made of known parts | The door opens five seconds after it's used |
| Roots that show in the floor | Dark lines painted in the floor's own picture, always there | Skyrim does it | Plainer from the start |
| The bowman stops when they can't see | Ordinary sight, with a solid stump | Skyrim does it | The same |
| Smooth walls, humps and pillars that nobody can climb | Their shape is on a layer that the climbing mod refuses. It never looks at what a wall is made of (`docs/research/mods/climb-anything.md`, section 1). The walls also lean out by a third of a right angle or more, which it can't take hold of | Made of known parts | Killing boxes lie above the humps |
| The swinging log (13) | Skyrim's own trap with our model | Skyrim does it | The same |
| Listens-Below speaks, the player answers, then they fight (29) | Our block for a person speaking first, with two answers. Each one turns the speaker on the player (`docs/design/blocks.md`, "a person speaking first" and `speaker_hostile`). It has been used for people. A behemoth's body has to be tried | Made of known parts | The lines are a voice in the hall with nothing to answer, then the fight |
| Three parts to the fight, and healing when nobody can be reached | Their health stops at each third until the howl is over | Made of known parts | Plainer if the trial fails: one long fight. The worm comes from the start. The stages aren't a new thing of the heart's own. They're the worm and the sap, which are counted already |

The worm and the patch of sap are tried first. The plainer versions carry the dungeon if either fails.

**Why not the rootworm that we already hold.** One of our mods has a rootworm, 2.4 by 4.1 by 8.9 metres (`skyrim-measured.md`). It's a living creature with legs, on a chaurus's body. Ours has to fill a tunnel, lie across a gap of eight and a half metres with its tail still in the rock, be walked on, and be hollow. None of that is something a living creature's body can do here. So ours is a moved model about 14 metres long. The held one's skin is the look to match.

**What has to be made.** The long worm: one that moves, and four still ones (mouth open, across the gap, curled in its hole, head out of the mud). The room inside it, with a ring in two states. The pot, and the patch of sap. Seven broken walls: the clay (with a cracked state), the boards behind the old gatherer's bed, the wall by the benches, the black sap, the black sap at the heart, the centipede's wall and the mud bank. The amber floor with its missing piece, the rotten ledge in two states, the posts and the stump at the gap, the cups, two bowls with lids on a cord, the log trap, the green door with its bronze and its dents, and the glazed humps. About 30 killing boxes for the round road and ten for the other rooms. Scripts: the worm's round, the pot and its patch, the bowl, the inside of the worm, the handles, the slow door, the third way's change, and the boss.

## Owed once this is signed off

- `outpost-1-m75` says that rootworms once used the road. One still does, gone wild.
- The root is dying and drips in a few places. The record calls it dead.
- An old gatherer lives there too, besides the zealots. An eighth zealot lives at the green door until the worm takes them.
- Listens-Below leads the zealots and is the behemoth at the heart.
- One dreugh, which the families kept for its wax, and two voriplasms.
- The relatives in Helstrom and the captive at White-Tooth Mound need their lines of talk. The record already has both (`place_tie`).

## Review, 1 January 2027

**This is the eighth version, and it passes.** One person walked through the sixth and another marked it. The marker gave seven rows a 10. The challenge, the enemies and the story got a 9 and making sense got an 8. The walker gave every row a 10 except making sense, which got an 8. What the marker found was mended in the seventh.

**The last check** read only what had changed since the sixth. It gave every row a 10 except making sense, which got a 9 for four small faults. The lead mended all four and nobody has read them again: how far out the hollow post is, where to fill the pot before you go back through the heavy door, which way the worm faces in the picture at 25, and the broken wall in the picture at 29.

**What the walk found, and what was changed.**

- *The map forgot.* Tapping a floor put the black sap, the bowl and the water back. Now the changes of the last place looked at stay until another place is chosen. The picture at 21 shows the room after the worm has come through. The rubble in the sleeping room lies there from 16 on.
- *The worm's way at the top of the old road (23)* looked like a way round the amber hall. It goes over a hump. The words say so and the map names that hump and the one between the gap and the green door.
- *The bowman at the gap (25)* shoots only at somebody they can see. The answer in the 3D room now says to draw an arrow first.
- *The fallen ledge (26)* lay in the wrong place on the map. It comes away from the left-hand wall, where the ledge is.
- *The way back on foot (31).* The gap can be crossed from the far side by the same answer. The table of branches says how, with the heavy door.
- *The side room (19)* has its narrow door and its shelf of bowls on the map. *The way down to the old road* is named at 23.
- *Each of the five puzzles* has a picture of what its answer does. Its button waits inside "Show the answer".

**What was wrong with the sixth, and what the seventh changed.**

- *The gap (25).* The answer needs a hollow post and only the 3D room showed one. The page and the map now show it. They don't say what it's for.
- *The amber floor (23).* A sentence there said that every room on the old road wants sap. It wasn't true and it gave the gap away. It's gone.
- *The heart (29).* The two bowls stood open while the worm went round elsewhere, which broke the first rule. Now they have lids. Listens-Below lifts them to drink and the worm comes at once.
- *Listens-Below* says why they drank. The player has an answer.
- *The bowl (19)* is in the pack everywhere. *The leeches (26)* lie in plain sight. Every enemy has its health. *The gatherer* fishes outside the tapping room.
- *The worm in four puzzles.* The guide lets a major dungeon come back to its one big thing "as long as each room makes the player realise something new about it" (section 4). Here it can carry them (16), it goes where they put the sap (19), its back is a floor (25) and what it swallowed is still inside it (27).

**The sixth version,** from here down, answered the fifth. The fifth was read by two people. One read it for the rules and for whether it can be built. The other walked through the map and played the four rooms. They gave a 10 to the idea, the pull, the areas and the pace, so what earned those is as it was.

**What was wrong with the fifth.** Nothing could bring the worm back to the bank for a ride down. Nothing said how it left the bank. Three walls in a row were broken by putting sap behind or in front of them (19, 20, 21), with a fourth at 22. Three places had names that said what the trap was. The map showed water at 26, where the words say mud. A bowl put down three metres from the clay failed, with no sign of why. The dreugh couldn't have got into its cave. In the gap's room, looking straight at the hollow threw short. Several things were too much like something in another dungeon.

**What was changed.**

- *The end.* The worm takes them out and that's all. It slides back down and the mud shuts the hole. Nothing brings it back to the bank.
- *The dreugh's cave (20).* No wall breaks here. The dreugh always faces whoever's nearest. The sap is how they get behind it. The way out is a small door, barred on the inside, which a dead gatherer lies beside. The worm still comes for the sap, because that's the rule, but it can't get in. So they hear at 20 that thrown sap calls it and use that at 21.
- *The way out of that room* could have been made to need the pot. It doesn't, because only one more wall or one more slow door would have done it. What the guide asks for is that they've used the thing before they leave. The dreugh's face makes nearly everybody do that.
- *The baskets' hollow (8 and 22)* has no second breach. What's worth going back up for is now in the centipede's burrow, behind a wall that it broke itself at 11.
- *Under the root (3)* has no trap. It's a fight on a narrow shelf where the one with the spear is the only cover from the bow. The guide lists that as cover ("Somebody else: a shield-bearer you keep between yourself and the bowman"). We looked for something made of sap or of the worm, but outside everything is dry and the worm doesn't come there until the end. That's the point of 4.
- *The bowl (19).* Any bowl within four metres of the clay breaks it. Up to seven metres, the worm's head knocks a piece out of the clay.
- *The gap (25).* Looking straight at the hollow hits it. Nobody can do that from behind the stump, which is still too far back.
- *The map* shows what has changed for good, from the stop after it on: the broken walls, the mud, the ledge across it, the chest, the open doors, and who's gone.
- *Names.* "The round tunnel", "A second hollow", "A hollow near the top", "A flooded cave". No place's words open with what the last one's answer was. What it's like inside the worm is behind the button at 16. How to ride home is behind the one at 31.
- *The voriplasm (10)* is a flat green puddle with small bones in it. "Leaves small bones" and "a dead-end chamber with a flat green floor" are from our notes on it (`enemies.md`, 15).
- *Small ones.* Where the far ledge's water comes from before 21. Food half eaten, because warm food would have gone cold by then. The gatherer's bed is by the bowl. What the zealot at the cart had been through is gone, because nothing there shows it. The skin has to be taken to be used. A ledge in the heart. What Listens-Below does if they're shot first. A second wrong try at the gap. The table of how they die in each place. The walls at the gap lean further.

**Answered, and not changed.**

- *The key round the boss's neck, the pillars, the rotten ledge, the archer over the climb and the shield in the one refuge.* The guide says that "ordinary parts come back in many of them: a key that the boss carries ... a pillar to stand behind ... a long climb. Nobody minds meeting those again" (section 13). What can't come back is what the player has to find out. Here the pillars turn from help to hindrance, the rotten piece is used again at 26. The shield is there because the worm is coming.
- *The wire at 13.* It's told by a groove rubbed in the bark. It's in the one place where they throw themselves in. Gemin's cords are told by drops of water and a body and lie across a stair.
- *The way out through the mud.* It's what the bench at 4 has been for since the start. Gemin ends by falling through a roof.
- *Sap holds somebody at 20 and again at 24.* First to get behind a thing that turns, then to buy five seconds from one that can't be fought. The guide wants an item's uses to grow "against the clock" (section 6).
- *"Pillars don't change between the boss's parts."* The guide asks what in the room answers each attack "together with what's left of it in each stage". The table above does that.
- *Behemoths spew sludge in the lore* (`fauna-hazards.md`, line 28). The body that we hold has no such attack in its list, so they don't here.

**Section 15, row by row**

| Row | What the guide asks | Where it's met |
|---|---|---|
| The idea | One sentence, makes sense, belongs here | The worm goes where the sap is. The lore and our record, quoted above |
| Pull | Always something to go and see | The bench facing mud (4), the humming behind the door (6), the black sap (16), the small door that won't move (17), the chest under the water (18), the beating on the wall (29) |
| The areas | They differ in shape, height, light and how you move | "The rooms": one round tunnel, two homes, a lake, a hall, a glass floor, a gap, a round hall |
| The challenge | The building as a puzzle, the found item, a boss in stages | What 21 changes in the rooms before and after it. Seven uses of the pot here and one elsewhere. Sap breaks a wall twice: once by where they put it, once by where they throw it and where the worm is. Three parts to the fight |
| Enemies and bosses | Each part of its room, something for each sort of player | "Who's here, and why", column by column. The ledge for an archer (29) |
| Traps and surprises | They catch, they differ, they can be seen afterwards | Five, each with its sign, and four ambushes. No name or label gives one away |
| Making sense | Nothing contradicts itself | "The worm, stop by stop" from the first pass to after the end. The dreugh's way in and its food. The water, before and after |
| Pace and length | No stretch drags | Four sections of six to eight places, each ending with something settled. Quiet at 6, 15, 17 and 28. The length is a guess until somebody plays it |
| Story and people | It can be found out | "How they find out the story" |
| Reward and end | Worth getting to, short way out that opens only from the inside | The First Tap, the skin, and a ride home from the bench that they wondered about, with the way shut behind them |
| Being remembered | Unlike the others | [comparison.md](comparison.md) |

**What was left.**

- Somebody who waits for the mouth to open and then walks in has solved the benches. That's the answer. No form of the room can tell it from luck. A random player does it in 1 of 60 runs of five minutes.
- The maps show one height for each square. In three places a passage crosses over the worm's road, with at least half a metre of rock between. The map shows only the passage.
- The long way from the last bench up to the bank is on [road.svg](road.svg) and not on the floor maps, because nobody walks it.
- The worm on the map goes at one steady speed, because that's how the map draws a moving creature.
- Still to be tried in the game: the worm and the patch of sap, before anything else is built. Each has its plainer version.
