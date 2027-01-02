# The Vaults of Gemin

The full design behind the page ([pages/souls.js](../../pages/souls.js)). The page and its map say the same things; this adds the figures, the branches and how each part is built. Gemin is a ruin in Barsaebica, in the deadly band, D4. It's for a character of about level 35 and takes about an hour and a half. [plan.svg](plan.svg) and [section.svg](section.svg) are its plan and its section. [make_plan.py](make_plan.py) writes both. Then [tiles.py](tiles.py) writes the squares that the page's map is drawn from. [comparison.md](comparison.md) sets it beside the guide's own Dark Souls level. [rounds.md](rounds.md) is the history of earlier versions.

## What it is

The Orma dug it, a people of Men born without eyes ("a tribe of Men native to Black Marsh, born without eyes": [lost-peoples.md](../../../../../story/lore/topics/lost-peoples.md)). A giant centipede lived in the lowest vault, where they dug the clay for their rattles. They stopped its old way up with clay, led a river down on top of it and built the stone pipes, because falling water and the hum kept it from hearing them. To fetch clay, one of them took the silent shoes, so the hum stopped. That was the sign for everybody to stand still. Then they let the shutter down slowly on its chain, which stopped the river. The one in the shoes went down. So it heard nothing and stayed asleep. Now the chain is old and snaps, so the shutter falls with a crash, which is what wakes it. The Orma were gone when the Conclave of Baal stored its tablets here. The Conclave wanted quiet to read in, so it cast a spell on the waterfall. The spell held the river back and then let it all go at once. The flood filled the vaults up to the second floor and drained away. Those who got out went back down for the tablets. The spell did the same once more and drowned them, and then it was spent. Our record says it: "A failed spell sank the vaults. Scholars drowned going back for the fragments" (`place_note`, gemin, history). The dead still walk.

**An ordinary day, and why each thing is here.** Each line ends with what the player can find.

| Thing | Who made it, and why | What shows it |
|---|---|---|
| The wheel, the ball and the gate | The Orma. To fetch clay they stopped the river. The water sank, the ball sank with it and the gate opened, so the way down was open only on those days. Everybody stood still until it ran again | The gate at 18, the words on the wall at 20 |
| The silent shoes and their stone | The Orma. Whoever went down wore them. Taking them stopped the hum, which was the sign for everybody to stand still before the river was stopped | The stone shaped like a foot and the carving of the crowd, 13 |
| The stone seat | Whoever had come down in the shoes listened there until they were sure it was asleep, then went down | The hollow worn in it, clay lumps and broken rattles under it, 28 |
| The chains and showers | The Orma's way to escape if it heard them | The chain near each glowing patch, 27, where the page says it |
| The shells | The Orma, to hear anything that came up from below. They walked on the kerb | The kerb, 25 |
| The jar | The Orma, to keep the air moving so that nothing stored would rot | The shelves and rags, 26 |
| The roots | Nobody. They grew in after the scholars drowned | 25, 26 |
| The clay in its old way up | The Orma stopped it at the bottom of the pool and led the river down on top | The drawing at 20 of a centipede asleep under falling water. You see it come up that way, 21 |
| The hole in the first room's roof | The centipede. It lived up there when it was small, then dug its way down | The hole at 2, the skins that get bigger on the way down, 31 |
| The swinging block | The Conclave, against thieves. The diggers oil its chain now | A stone that rings under the drips, spots of fresh oil, 5 |
| The stone spikes over the bag | Nobody. Dripping water made them. The Orma moved quietly and never brought one down, so they're still there. The bag was a looter's | Broken points on the floor, 4 |
| The chest beside the spider | The diggers put it there, because a thief who walks up to it is bitten. They creep to it themselves, round by the walls | The chest with the spider in front of it, 3 |
| The ledge under the water and the channel | The Orma. On the days when they'd stopped the river the water sank and the ledge was their dry way to the gate. Whenever the river runs the ledge is under water, as it was in their time. The channel lets the river through under the landing's edge to the next tunnel | Both can be seen once the water has sunk, 24 |
| The cords and stone balls | The diggers hung them some weeks ago, so that nobody follows them down. The diggers know where they hang and jump them | The coil of black cord and a spare ball in their rooms, 10 |
| The strongroom | The Conclave. Nobody else would pass the centipede for it. They walled it up with clay themselves before they drowned | The smoothed clay, 30 |
| The lift, and the bronze door at its top | The Conclave, to bring its tablets down. The door is barred from the lift's side against thieves | The cage at 14, where the page says it |
| The torches and bedroll | A ruin-warden of Jal-Veesa, who sleeps there some nights and never goes in | 1 |

**The seven answers.**

1. **What you'd tell a friend.** You have to switch off the waterfall that was hiding you. Then you walk back past the centipedes and diggers you left alive.
2. **The best moment, and where.** The wheel turns and the roar stops. Then something huge comes up out of the hole where the waterfall was. Number 21.
3. **How it looks from the door.** No lamps anywhere, because nobody who built it could see. Carved hands, faces without eyes, and pale weed that glows where water drips. The row of stone pipes is found only here.
4. **How it sounds, and where that stops.** Dripping, then a roar, then a hum. The roar and the hum stop at the wheel. In the vault there are only the centipede's feet.
5. **Who's in it, and what they want.** Three diggers want treasure, the fourth wants to get past the fish, a scholar from Stormhold wants to get off his ledge, and the Keeper wants the river to go on falling. See "The people".
6. **The prize, and would you walk back for it.** Shoes that let you walk in silence. Yes. You can get them before the hard half.
7. **What you do here that you don't do elsewhere.** You choose how much noise to make, by what the room is already covering.

## The one new thing: creatures that go by sound

The spiders, the small centipedes and the giant one are blind. Everything else uses what the game has. **The rule for the player:** standing still and creeping are silent, a walk is heard on a quiet floor, and a run, a fight, a landing, shells and a wet floor are heard further. Falling water and the hum cover a walk.

| Floor | Depth | Sound | Who's there | How they notice you |
|---|---|---|---|---|
| The dripping floor | 6 m | Silent | 6 spiders | Sound |
| The waterfall floor | 18 m | Roar | 9 drowned on their feet, 3 lying in water, 3 diggers, the Keeper | The drowned only when you come within a metre and a half, or fall into their water. The people by sight and hearing, like anybody |
| The humming floor | 32 m | Hum | 3 centipedes, and a fourth hidden in the passage to the shoes | Sound. The hum covers a walk, but not a run or a fight |
| The flooded floor | 44 m | Drips as loud as rain along one wall | 4 slaughterfish, the crocodile | The fish by the splash of somebody swimming, except under the drips. The crocodile sleeps until somebody in the water is within 3 m |
| The shell road and the shelves | 50 m | Silent | Roots | They're traps. They strike whoever comes within reach |
| The vault | 62 m | Silent | The giant centipede | Sound |

**How it's done.** Each creature is blind (an ordinary value on its record, which removes sight only). Its own hearing is turned down so far that by itself it only notices somebody about two metres away. That is the one figure for somebody who stands still, on the page and the map too. **A noise of the player's carries 22 m and no further** (`v2/stealth.md`, line 150: the distance that the page of the mod RAID lists for the player, which we haven't measured ourselves), which is the one reach in this level. `make_plan.py` checks that somebody walking or running anywhere in the hall of pipes is within it of at least one centipede, before the wheel and after. A small script on the player then makes the noise: twice a second, if you're moving and not sneaking, it calls `CreateDetectionEvent` at your feet with a loudness for that floor. The hum and the roar are one number that lowers it. Nobody has tried this yet, so it's the first trial.

**Loud things don't rest on that reach.** The block and the stone spikes on the first floor, the splash in the pool, the crash of the shutter, the lift, Vant's scream, and the shells on the fifth are each set off once by a box or a plate. That same signal sends the creatures the page names, wherever they are. From the block the spiders are 23 to 35 m away, so their own hearing wouldn't do it. The crash of the shutter goes down the waterfall's hole to the pool. Under the clay at the bottom of that is the giant's own tunnel, which is open all the way to the vault. So 22 m stays true for a step. Nothing depends on who's alive in the hall.

**A climb counts as a walk,** because nobody can climb while they creep. The hum and the roar cover it. A silent floor doesn't.

**If that fails,** the creatures use the game's own hearing. By the sum we have, creeping is then only a little quieter than walking. Distance counts for more. The level still works, because its answers are mostly about where you go and when: the line along the north wall stays 3.8 m or more from every centipede, standing still is silent in the game's own sum, a thrown rattle draws them off, and a box on each quiet patch wakes its centipede whatever you do. What's lost is walking in the hum and creeping past in the silence as two clearly different things. The page would then say "keep away from them and stop when one turns".

**Who it isn't.** The drowned, the crocodile and the roots don't hunt by sound. The fish wake at a splash, but a rattle that breaks on dry stone is nothing to them. So a rattle does nothing to any of these. It brings spiders and centipedes. Living people come to look.

**Muffle, and everything like it.** A player can buy Muffle, wear muffling boots or use Hide in the Reeds. All of them do what the silent shoes do and no more: they make a walk silent on dry stone. They don't help with a run, a jump, a fight, wading, shells, a wet floor, a light or a thrown rattle. The giant still goes for the spot the last blow came from. Invisibility does nothing against something blind, though it helps against the diggers and the Keeper until the first blow. The script asks one question, "is this player muffled or wearing the shoes", so the cases can't drift apart.

| Floor | What a muffled player is spared | What it still asks of them |
|---|---|---|
| The dripping floor | The creep past the spiders | The stone spikes, which fall at the shake of a step, the block, the cords. Opening the bag clinks whatever you wear |
| The waterfall floor | Nothing, because the roar already hides them | The drowned go by nearness, the diggers by sight, the Keeper by sight |
| The humming floor | The creep after the wheel | Vant's rattles at a light, a centipede within two metres |
| The flooded floor | Nothing. A swim splashes | The fish, the crocodile, the climb |
| The shells and the shelves | Nothing | Shells, roots and the gust |
| The vault | Walking about unheard, so the first minutes are easier | Every blow gives the spot away. From half health it comes into the water. Wet floors splash |

So it eases the first floor and the way back through the third. It skips no floor.

**The Throw Noise spell** is in our game (Illusion, Apprentice, 75 magicka, in Magic Expanded). It counts as a clay rattle that doesn't run out: our script gives it the same noise, for the same two seconds, where it lands. What its own noise does to a blind creature hasn't been tried, so that goes into the second trial.

| Where | What a rattle without end gets you | Is that fine? |
|---|---|---|
| 2 | The spiders drop and run to it, then hunt you. It doesn't put them back | Yes. Creeping is better |
| 11 | The centipedes go to it for about ten seconds and come back. While they stand at the door after a splash, it does nothing, as a rattle does nothing | Yes. The line by the wall was already free |
| 22 | The diggers come out one at a time, as with a rattle | Yes. It's still three fights |
| 23 | About ten seconds each time. Across the hall at a creep takes half a minute, so three casts, 225 magicka | Yes. It's what the spell is for |
| 25, 27 | It draws the giant away from the door to the ledge | Yes. So does any of the rattles at 18 and 26 |
| 29 | It leads the giant under a shower as often as you like | Yes. What limits the chokes is the water. Each bowl needs 40 seconds to fill, so a second cast brings no second choke |

**Called creatures and raised dead.** Nobody joins the player in our game, for hire or otherwise (owner, 26 August 2026), so these are the only helpers. The small script makes the same noise for them as for the player: a walk, twice a second, wherever a called creature moves. They can't creep and nothing muffles them. The hum and the roar cover their walk as they cover yours. Their fights are heard. The drowned wake only for the player or for a blow.

| Where | What a called creature does | Is that fine? |
|---|---|---|
| 2, 3 | Its steps bring the spiders down, on to it or you | Yes. The page says so at 2 |
| 4, 5, 7 | The spikes answer only to the player. The ringing stone and the cords answer to whatever touches them. So a creature that walks ahead springs the block, or a ball, and takes the 142. The crash brings the spiders all the same | Yes. It's a fair use for one, and each trap can also be jumped |
| 10, 22 | The diggers see it or hear it and attack it. At 22 the one with the pickaxe strikes at it first, so you know where he stands | Yes. All three are awake then, as they are after any fight |
| 9 | It attacks the line if it sees it, and each one that it hits wakes | Yes. It's a loud way to fight the six, and they're more than it can beat |
| 11, 23 | It draws the centipedes to itself and fights them. You can walk past behind them | Yes. It costs a spell and lasts a minute |
| 15 to 17 | The fish and the crocodile answer only to the player in the water | Yes |
| 19 | It can't climb. You call another at the top | Yes |
| 20 | It fights the Keeper beside you | Yes |
| 21 | The giant hears it and bites it, 118. Nothing hurts the giant here | Yes |
| 25 | Its steps on the shells send the giant to the ledge | Yes |
| 27, 28 | If it's called on to the vault's floor, the giant comes to it. Nothing hurts the giant while the player is on the ledge or the stair, so it can't be won from there | Yes |
| 29 | The giant goes for it as for any noise, so it works as a rattle that hits back. It lives for one or two bites of 118 | Yes. It makes the fight easier, as a friend should |

**Nobody walks blind.** Where your own light has to be out, something else shows the way: the diggers' lamps, turned low, or the weed that grows where water drips.

## The places in order

The numbers are the page's. Sizes are in metres, and the last figure is the height.

| No. | Place | Size | What's there, and what it costs |
|---|---|---|---|
| 1 | The way in | Clearing 22 x 28 | A hand and an eyeless face on a slab, as beside every later stair |
| 2 | The round room | 20 x 16 x 5 | **Ambush.** Three spiders in the dark of the roof drop if you walk or run. Nothing gives them away. Shooting one brings the others. Nobody holds a torch and a bow together, so an archer finds one by torchlight, changes to the bow and shoots the same spot. A hole 2 m wide goes up through the roof, 4 m from the nearest wall. The roof curves over, so nobody climbs to it. The bronze door is barred from the far side |
| 3 | The low hall, optional | 8 x 13 x 2.4 | One spider sits between the door and the diggers' chest: a lantern, 200 gold, lamp oil. The straight way to the chest passes 0.8 m from it. It notices somebody creeping at 2. The way round by the walls keeps 2.3 m off (`make_plan.py`). Somebody who walks wakes it from anywhere in the room |
| 4 | The open hole | 8 x 8 x 5 | Thin stone spikes hang over the far side, where the bag is. Walking, running or climbing under them, or opening the bag, brings them all down a second later: 142, once. A noise anywhere else doesn't, such as the crash of the block at 5. The crash sends the three spiders of the round room and the one at 3, those still alive. An arrow or a spell that hits one brings them down too. From the doorway nothing falls on you. Somebody who runs in under the edge and straight back is clear in less than a second. Nothing else holds anybody up here, so the room can be left alone. The hole is 15 m down to water 4 m deep. In it three drowned get up. You climb 4 m to the low door and come out at 8. Going back up, you meet the cords at 7 from below. The drowned can't climb after you |
| 5 | The narrow passage | 2 x 19 x 8 | 142. Drips fall on every stone. They tap on the others and ring on this one, which is hollow underneath. Whoever plays without sound has the spots of oil. The same plate sends the three spiders of the round room and the one of the low hall, those still alive, 7 seconds later. The stone is jumped. Walking onto it sets it off |
| 6 | The first bed | 10 x 10 x 4 | Four clay rattles |
| 7 | The long stair | Stair 18 x 3 | A cord a hand's length above the step fires a stone ball on a chain, 142. Two of them, three steps apart. Running hits both, 284, which kills all but a character with 338 health. Jump each, or set them off with an arrow. Walking into one sets it off. Creeping doesn't help |
| 8 | The drowned | 3 x 17 x 3 | One walks the passage close to the east wall. **Ambush:** another stands in a niche in the west wall. A hit is 59 and slows you to a walk for four seconds. A dead Imperial woman has the strip of bronze. She wrote it after the first flood and went back down |
| 9 | The six | 20 x 20 x 14 | See "The six". The hole has no rail. Nothing pushes you. In the south-west a stair goes up to the Keeper's door, barred on the other side |
| 10 | The doorway with the lamp | Passage 12 x 3, four rooms 4 x 4 | The one on watch turns her lamp low and steps aside for about 25 seconds when the six go past. The other two are at work with pickaxes in the side rooms. A rattle brings one digger. Three gold rings that they've found, a scroll and the leader's mace, an ordinary good one |
| 11 | The hall of pipes | 30 x 16 x 11 | A walk is covered outside three quiet patches of 2.4 m. A light brings a rattle from the ledge. The stair down is 18.4 m from the door, 2.6 s at a sprint. The nearest centipede lies 6.8 m from that stair and hears a run at once, so it is there first and the other two are behind you |
| 12 | Somebody on the ledge: Aurel Vant | 6 x 5 x 2.6, 7 m up | Not an enemy. He is the colleague that a scholar in Stormhold is waiting for (tie `stormhold.scholar-swim`). That scholar pays for tablets. A man and a woman died of his rattles. He took them for looters. A bed and three rattles. Once the centipedes are dead and you've left the hall, he's gone and the rope hangs down. If he's attacked he screams, which is one noise. If he's killed, nothing later needs him |
| 13 | The grey shoes, which are the silent ones | 6 x 7 x 6 | **Ambush:** a fourth centipede lay under the shed skins in the passage you came by. The price is a fight with it, or the old sandals left on the stone within 12 seconds. If the hum stays off, the other three get up and hear a walk anywhere, as they do at 23. After the wheel there's no hum to lose. The fourth one comes anyway |
| 14 | The lift, optional | 10 x 10 x 6 | The cage shuts at once and nothing reaches you in it. The scream wakes the two spiders at the top. Ride or call it down and the centipedes are round the cage, after the wheel too. Oil stops all of it. At the top is the bar of the bronze door |
| 15 | Swimming | Three tunnels, 10 x 3, 28 x 4 and 10 x 3. Water 3 m deep, 1.5 m of air over it | Nobody can swim quietly. Along the left wall of each tunnel the roof drips as loud as rain, so a swimmer there isn't heard, as nobody is under the showers at 29. This is where the player learns that. The weed shows where it drips. Four fish: one in each of the first tunnel and the water by the quay, two in the long tunnel. They lie 2 to 4 m from the drips. One that's woken bites for 30 every two seconds until you're out of the water, then goes back. Nobody has to fight one. Somebody in full heavy armour sinks, so a ledge runs under the drips the whole way, 1.2 m below the surface and a metre wide, with no gap (`make_plan.py`). They walk along it with their head out and nobody hears them either. If they step off it they're on the bed, 3 m down. Then they walk on to the next steps, which is 14 m at most. The flooded room under 4, the pool under 9, the foot of the climb and the pond have steps from the bed as well |
| 16 | The wide steps and the narrow ones | Landing 16 x 10 | The landing has a pool of 10 x 4 in it. **Ambush.** The crocodile, 4.7 m long, sleeps at the far end, across the foot of the wide pale steps. Nothing shows it. 59 a bite. The weed leads to the narrow dark steps in the near corner. `make_plan.py` measures 5.1 m from it to that way. It wakes at 3. Once you're out it goes back to where it lay, 3 m down in the dark. A channel, 2 m wide and as deep as the tunnels, leads from there to the next tunnel and cuts the landing in two. The wide steps come out on its far side, so whoever used them jumps across. Somebody who swims down the channel passes over the crocodile |
| 17 | Somebody on a shelf: Ress | Tunnel 28 x 4, shelf 2 x 5 | Dry rock with steps, 0.4 m above the water, in the left wall, right beside the drips. Unarmed, has left the other three, so doesn't attack. Gives you the key of their strongbox. She's been stuck for two days because she never noticed what the drips do. Gone when you come back. The side tunnel on the right has no drips, so the nearest fish hears whoever swims in |
| 18 | The stone gate | Quay 6 x 16 x 5 | One set of steps. Everywhere else the quay's edge leans out by a third of a right angle or more. Over the low water it's 3 m high, so its foot is cut back 1.7 m. That leaves 0.3 m of stone beside the ball's well, with holes as wide as a hand that let the water through. Bars lie across the ball's well, so nobody falls in. A niche holds three clay rattles. Nothing attacks up here |
| 19 | The tall shaft | 8 x 2, 30 m high | Black, wet, solid rock with a shelf at 14 m. The roar covers the climb, so nothing comes. A character climbs 17 to 42 m without a rest ("What a climber can do"), so most have to stop on the shelf. The Keeper attacks at the top, so whoever hurries arrives with nothing left. A fall from 12 m costs about 100, one from the top kills |
| 20 | The bronze wheel, and the Keeper | 9 x 7 x 4 | See below |
| 21 | Turning the wheel | The same room | See "The change" |
| 22 | The silent hall | As 9 and 10 | **Ambush:** the diggers still alive heard the place go quiet and something huge in the hall. Their lamps are out. The Dunmer man stands in the first side opening on the left with a pickaxe, 118. That brings the other two. Ress's key fits the box, which one of them is sitting beside |
| 23 | The pipes without the hum | As 11 | The centipedes walk about and hear a walk anywhere. One walks to and fro before the stair, so a sprint runs into it with the others behind |
| 24 | Back to the gate | As 15 to 18 | Waist-deep, with the ledge dry above it, but for a hole in the bed, 8 x 5 m and 3 m deep, between the tunnel's mouth and the steps. The ledge crossed it on a wall that the current had eaten away below. When the water sank, nothing held that last piece up and it fell in. The crocodile is in the hole. It swam there from its pool by the channel and the tunnel, which have a metre of water or more and are 2 m wide or more all the way (`make_plan.py`). It has eaten any fish you left. The rock leans out over the hole on every side by a third of a right angle or more, for the first 4 m above the water, so nobody climbs round it. That brings the walls 2.3 m in and leaves 5.7 m open (`make_plan.py`). The crocodile is held at a marker in the hole, so it doesn't follow anybody up the tunnel. It's lit by the weed beside the hole. It can be shot from the tunnel's mouth, about 5 m away, or hit from the steps as it comes up to bite. Steps lead out of the hole for somebody who sinks |
| 25 | The shell road | 4 x 23 x 3 | Shells crunch and the kerb doesn't. In the middle 3 m its stones lie flat over the shells and can be crept over. The root hits for 59, half a second after you come within reach. Then it needs 10 seconds. Stepping on the shells or running sends the giant to the ledge at 27, where it stays. Waiting doesn't help. The root hitting you doesn't count. Both walls lean in by a third of a right angle or more for the whole length, so nobody climbs along them. The 4 m is at the height of a head. That makes the passage 6.2 m wide at the floor and 2.7 m at the roof. The kerb stands out from the foot of the wall, so somebody upright on it has room beside them (`make_plan.py`). The root's hole is at the height of a head |
| 26 | The hall of shelves | 22 x 21 x 7 | Shelves to the roof, one row against the east wall, so no way round and nothing to climb over. Roots, 59 a hit, drawn back for 4 seconds in every 12. The gust does only that and covers no noise. The rags deaden your steps the whole time, so nothing below hears a run in here. 17.4 m, 3.3 s at a run. At the wrong time four or five hits, 236 to 295. A niche at the west end holds three clay rattles |
| 27 | The ledge | 4 x 23, roof 3, 12 m up | See below |
| 28 | The stone seat | 3 x 3 | Out of reach and hearing. The last stair goes down between two stone heads. No other stair has them |
| 29 | The giant centipede | 48 x 36 x 18 | See below |
| 30 | The room behind the clay | 5 x 4 x 6 | Glass armour, four scrolls, gold as the record has it, and tablets worth money in Stormhold, one of which teaches you to move more quietly. Plates of the giant's shell come off its body: chitin, a stuff our own gear is made from (`docs/design/items.md`) |
| 31 | The way out | One tunnel, about 105 m long | From -62 up to -1. It ends at the hole in the roof of the round room, 5 m over the floor. A fall of less than 8.6 m does no harm (`docs/research/skyrim/minor-place-promises.md`, line 74). A landing wakes them however softly you move, so any of the three spiders still in the roof attack. So does a walk in the last stretch, after which they wait below. A rattle thrown to the north end of the room first wakes them too. They drop and run to it, about 10 m from you. The stair out is about 7 m from where you land. Somebody with a bow may shoot them from the hole, where they can't reach. That's allowed, because the fight that mattered is over |

**There are no puzzles.** The shoes are a find with a price, the gate is a shut way. The shelves are a crossing you have to time.

**Ambushes that nobody gives away:** 2, 8, 13, 16 and 22. The last is after the wheel. The crocodile at 24 is lit and seen, so it isn't one. Each can be seen coming by somebody who looks closely the second time.

## The table of rooms

The last column says what there is to get behind or on top of, what it stops, and why it's so.

| Room | Size, height | Shape | How you move | Light | What's round you | What's done | Cover |
|---|---|---|---|---|---|---|---|
| Round room, 2 | 20 x 16, 5 | Oval under a high roof | Creep across | Your own | Dark overhead, a shut door | An ambush from above | None. The spiders come from every side, so you back into a doorway |
| Low hall, 3 | 8 x 13, 2.4 | Low and long | Creep round by the walls | Your own | A spider in the way | A find behind a sleeper | The chest, which keeps you more than 2 m from the spider. Nothing else. One spider needs none |
| Open hole, 4 | 8 x 8, 5 | Ring round a hole | In and back | Weed on the wet wall | Drips, thin stone points overhead | Making a noise on purpose, from a safe spot | The doorway, which the spikes don't reach. The low door of the flooded room below. The drowned don't climb the 4 m up to it |
| Narrow passage, 5 | 2 x 19, 8 | Narrow and tall | Straight, one jump | Your own | Drips that tap, one that rings | One big trap | None, on purpose. The block fills the passage |
| Long stair, 7 | 3 x 18, 3 | Stair | Down, over two cords | Your own | A roar from below | Looking at your feet | None, on purpose, as at 5 |
| Passage of the drowned, 8 | 3 x 17, 3 | Straight, one niche | Behind somebody | Weed in the spray | Spray | Following | The niche, which has somebody in it |
| Hall of the six, 9 | 20 x 20, 14 | Square round a hole | Along two walls in step | The diggers' lamp, weed | A waterfall | Following a line | None. The drowned go by nearness, so only distance helps. Afterwards the Keeper's stair stops the giant, which spits through the bars |
| Diggers' rooms, 10 | 12 x 3, four of 4 x 4 | Passage with rooms off it | Straight through | Lamps, later none | People's things | Slipping past, or a fight | Each side room's doorway stops a look and a blow. Later one of them is using it |
| Hall of pipes, 11 | 30 x 16, 11 | Wide, pillars, one open side | Along the glowing wall | Weed | Hum, dust that jumps | Choosing where to walk | Four pillars, 1.5 m thick. They stop a charge and the spit for good. None stands on the line by the wall |
| Shoe room, 13 | 6 x 7, 6 | Small, one door | In and out | Your own | Pipes, shed skins | A find with a price | One pipe, too thin to help. You're cornered, which is the price |
| Lift, 14 | 10 x 10, 6 | Shaft | Ride | Your own | Rust | A short way, and who hears it | The cage, while it's shut. Nothing when it opens |
| Flooded tunnels, 15 to 17 | 3 to 4 wide, 4.5 | Tunnels with landings | Swim under the drips, later wade | Weed on the left wall | Dark water, a patter like rain | Keeping to the noise, a choice of steps | The drips, which hide a swimmer's noise. The dry landings. Nothing that swims leaves the water |
| Quay, 18 | 6 x 16, 5 | Open to water on one side | Walk | Your own | The ball, the gate | Seeing what opens it | The height of the quay, out of reach of anything in the water. Somebody with a bow may use it at 24, which is meant |
| Climb, 19 | 8 x 2, 30 | A tall shaft | Climb | Your own | Water behind the rock | A long climb in two goes | The shelf at 14 m. Nobody attacks |
| Keeper's room, 20 | 9 x 7, 4 | Small, one side open | Fight | A lamp | A fall, bars | A miniboss, the wheel | None, on purpose. The stair to the barred door stops the bow. It brings her to you |
| Shell road, 25 | 4 x 23, 3 | Straight with a kerb | Creep on the edge | Your own | Shells | Quiet feet, one root | None. The root is beaten by its ten seconds |
| Hall of shelves, 26 | 22 x 21, 7 | Aisles | One run | Your own | Rags, a gulp | Timing | The ends of the shelves are safe from the roots. The shelves themselves are where the roots are |
| Ledge, 27 | 4 x 23, 3 | Gallery over a drop | Creep, stop | Glow below | Feet going round | Looking before the fight | None until the corner of rock at 28, which stops everything |
| Vault, 29 | 48 x 36, 18 | Great oval | Everywhere | Four glowing patches | Darkness | The boss | Three pillars for the charge and the spit. Four showers that hide your noise for 20 seconds and wet the floor |
| Way out, 31 | 100 long, 2 to 4 | Winding, rising | Walk | Your own, then day | Shed skins | Leaving, past whoever you crept by at the start | The height of the hole. Nothing in the room reaches it |

**Across the whole level,** the top floor gives you nothing to hide behind, the middle floors give you a noise to hide in. The wheel takes the noise away. Only then do the pillars of the hall of pipes matter. The vault gives back both, a little at a time.

## The figures, in one place

D4, for a character of about level 35. **Every creature and person here has the fixed level 35 and the health below on our own copy of its record.** None rises with the player. Several of the records they're copied from do: the crocodile and both centipedes are listed at the player's level (`v2/skyrim-measured-beasts.jsonl`, lines 146, 196 and 197). Health is counted after armour. The health of an ordinary enemy, a strong one and a stage is the guide's figure for the band. Where it differs, the last column says why.

| Who | How many | Health | A hit | Why |
|---|---|---|---|---|
| Blind spider | 6 | 270 | 59 | Ordinary |
| The drowned | 12 | 270 | 59, and a walk for 4 seconds | Ordinary |
| Digger | 3 | 270 | 59. The one with the pickaxe, 118, once | Ordinary |
| Centipede | 4 | 270 | Bite 59 (`Bite1`). Spit 59. Charge and lunge 118 (`AttackStartLungeBite`) | Ordinary health. They come three at a time |
| Slaughterfish | 4 | 90 | 30, every two seconds | Weak, because several bites come before you're out |
| Crocodile | 1, met twice | 770 | 59 | A strong one |
| The Keeper | 1 | 770 | 59, heavy 118 | A strong one |
| The giant centipede | 1 | 2,300, two stages of 1,150 | 59, heavy 118 | Two stages, because the level has one idea and two stages use it up |
| Vant, Ress | 1 each | 270 | None. Vant has no weapon and Ress has none | Neither fights |
| A root | 1, then the shelves | Can't be killed | 59 | A trap |
| The stone spikes, the block, each stone ball | 1, 1 and 2 | | 142 | The band's figure for a trap |
| A fall from 12 m up the shaft, the jump from the ledge | | | About 100 | A fall of 12 m |
| The edge of the hall of pipes, after the wheel | | | About 150 | A fall of 13 m |

## The people

Our records give Barsaebica 86 Argonians in a hundred, 7 Imperials, 4.5 Dunmer and 2 Khajiit (`region_race.jsonl`). The Conclave of Baal is a foreign body in Stormhold, so its scholars are mostly Imperials.

| Who | Race and sex | Why |
|---|---|---|
| The warden's camp (1) | Argonian woman of Jal-Veesa | The tribe guards these ruins |
| The digger on watch, Tem (10, 22) | Argonian woman | Most people here are |
| The digger with the pickaxe, Dagh (10, 22) | Dunmer man | There are a few on this frontier |
| The diggers' leader, Orle (10, 22) | Imperial man | The same |
| Ress, the fourth digger (17) | Khajiit woman | She can't breathe water, so the fish keep her on her shelf |
| Aurel Vant (12) | Imperial man | A scholar from Stormhold |
| His colleague in Stormhold | Imperial woman | The same |
| The Keeper (20) | Old Argonian woman | She came as a warden of these ruins, which people of this country guard |
| The drowned scholars (4, 8, 9) | Men and women, most of them Imperials, with some Dunmer. None are Argonians, because an Argonian doesn't drown | |
| Dead: with the strip of bronze (8) | Imperial woman, a scholar | The same |
| Dead: on the stair (7) | Khajiit man, a looter | |
| Dead: in the hall of pipes (11) | Imperial man and Dunmer woman, looters | |
| Dead: at the bars (17) | Imperial man, a looter | |
| The Orma | Men, born without eyes | The lore |

What they're seen doing is in the guide's tables: walking, standing, sitting, mining, fighting with what they carry, throwing a rattle as a spell, screaming and talking. Vant eats the bread and dried fish that he brought. The Keeper eats fish that the river brings down to the bars of her room. Nobody living is seen climbing. Vant went up his rope before you came and goes down it while you're away.

## The creatures

The names are in [what's been measured](../../../../../docs/research/dungeon-design/v2/skyrim-measured-beasts.jsonl). Each one's health and blows are in the table above, fixed.

| Creature | Whose body | What we ask of it, by its name there | What's changed | If nothing untried works |
|---|---|---|---|---|
| Blind spider (2, 3, 14) | Skyrim's frostbite spider | Waits in the roof and drops, as 28 of Skyrim's do (`LandStart`). Walks (`moveStart`). Bites and chops: `attackStart_Bite1`, `attackStart_Bite2`, `AttackStart_LeftChop`, `AttackStart_RightChop`, and a lunge, `AttackStartLungeBite` | Blind, no poison, a pale skin | It wakes by the boxes and has its own skin. The room plays the same |
| Centipede (11, 13, 23) | The Ashen Giant Centipede of *King of the Murkmire*, 1.4 x 2.8 x 5.2 m. It moves like a chaurus | Stands or lies still (`IdleSleepStart`, `idleSleepStop`), walks a round (`moveStart`). Bites: `attackStart_Bite1`, `AttackStart_LBite4`, `AttackStart_RBite3`. A lunge: `AttackStartLungeBite`. Its own spit | Blind | It stands still in place of lying. The rest as under "If that fails" |
| The giant centipede (21, 27, 29) | The Pale Giant Centipede of the same mod, 3.2 x 6.3 x 11.9 m | The same, with `AttackStart_ComboChop`, `AttackStart_LeftSide` and `AttackStart_RightSide`. It staggers again and again when it chokes (`staggerStart`) | Blind, a longer reach, no harm from the ledge or the stair | See "The giant centipede" and the last column of "Can we build it" |
| Slaughterfish (15, 17) | Skyrim's own | Swims (`combatSwimStart`). Bites: `AttackStart_LCross`, `AttackStart_LSlash`, `AttackStart_RCorss`, `AttackStart_RUppercut` | 90 health, a bite of 30 | The same |
| Crocodile (16, 24) | `mihailcrocodile` from *Journey to Baan Malur*, 4.7 m. It moves like a slaughterfish | Lies still in the water, swims and bites, by the same four names | No disease on its bite, a fixed level | It lies across the steps and bites whoever comes within reach |
| The drowned scholars (4, 8, 9) | Skyrim's bare skeleton. It moves like a draugr | Walk, run, turn. Two blows with its hands: `AttackStartH2HLeft`, `AttackStartH2HRight`. Gets up from the ground: `IdleSleepGroundExitStart` | Blind and deaf until you're close, rags, a cold blow | Four in the line, fixed boxes for those who stand, and the ones in the water are on their feet |
| Roots (25, 26) | `HistRootTrap01` from *King of the Murkmire* | Strikes whoever comes near | A fixed harm | A spear trap with a root's shape |

**What our lore says of them.** Marsh centipedes are canon ([loading-facts.md](../../../../../story/lore/topics/loading-facts.md)). Our record of Gemin has giant ones here that hunt by sound, and slaughterfish on the fourth level. Blind spiders are in other records of ours, in a yard and a gatehouse and at the end of a buried road. Crocodiles lie in ambush in this country's water and attack people ([fauna-hazards.md](../../../../../story/lore/topics/fauna-hazards.md)). Nobody has written of a white one, so this one is the ordinary colour. The roots are a thing of Black Marsh that we hold. The drowned have a cause, the Conclave's spell. A Bog Blight has a tail because it's an Argonian's body, so it isn't used for these. Nothing here contradicts the lore.

## The six

They walk 1.4 m apart at 1.14 m a second: out along the walls, and back on a second path two metres nearer the hole, so that nobody has to turn round in the line. A round is 98 m and 86 seconds. At the diggers' doorway they take 6 to 8 seconds to go by. The first is back 16 seconds after it passed. The digger on watch is away from the doorway from a second before the first comes until the last has come back, 27 seconds. The seventh walks the edge of the hole by itself.

A woken one runs at 5.3 m a second and doesn't give up. It follows through doorways and down stairs, because from then on it can see. It can't climb and doesn't follow into deep water. A hit is 59. The cold slows you to a walk for four seconds, so the ones behind it catch up. That replaces holding on, which the guide says nobody in our game does.

`make_plan.py` plays each way through:

| What you do | Woken | Health lost | Then |
|---|---|---|---|
| Follow 2.5 m behind the last, down to the doorway | 0 | 0 | At the far stair in 22 seconds, while the watch is away |
| Sprint past them into the doorway | 1 to 3 | 0 at the doorway | They're behind you in the hall of pipes, where a run or a fight brings three centipedes |
| Sprint along the edge of the hole, keeping clear of the six, without waiting for them | 0 to 6, counting the seventh | 0 at the doorway | In 71 starts of 100 the watch is at the doorway with the lamp up, so all three diggers attack. In 46 of those somebody has woken as well. In 24 more you get past the watch but somebody has woken. In 5 you get past clean. In all of those the last of the six has just reached or left the doorway |
| Sprint through the line itself | 6 | 1,416 | Nobody has that much |
| Draw the last one back into the passage at 8 | 1 | 59 to 118 | 270 health, six blows with a sword, so a fighter wins. Nothing else hears it |

So running gains nothing. The six are only ever in 7 m of their 98 m round, so a runner can keep clear of them, but the doorway is free only just behind them. Somebody who waits for that and then sprints has done what the follower does. The program tries every second of the six's round with every second of the seventh's, 4,845 starts. It stops if more than one start in ten gets past clean, or if following ever costs anything.

## The change

Turning the wheel drops a stone shutter across the river above the waterfall. The river backs up, fills the pond and runs away down its old bed. The falling water used to drag air down with it. That air came out through the pipes, so the hum stops as well. The chain of the wheel is old and snaps, so the shutter drops all at once. The Orma let it down slowly. They also stood still, because one of them was on the shell road or the ledge, within 22 m of the creature. A crowd's feet are louder than one person's. Its weight hangs in the shaft of the climb. The chain and the weight go down it and take the loose rock with them, so the shaft is shut at once. Nobody can be in it then, because the wheel is turned by hand at the top. The Orma could lift the shutter again. You can't. The Keeper believes that it's the walking dead who would wake it. She's wrong about that, but right that stopping the river does.

**Nobody can turn it while the Keeper lives.** The wheel has no handle. It's found only on the Keeper's body. If the Keeper falls down the open side, the body lies on the ledge at 19. You can climb down for it because the shaft is still open.

| When | What happens |
|---|---|
| At once | The shutter falls with a crash, which wakes the giant centipede. The roar and the hum stop. The shaft of the climb and the tunnel to the quay are buried |
| 40 seconds | It breaks up through the clay under the pool, climbs the shaft and comes up over the hole's east edge, at the end beside the bars, 2 to 10 m from them. There's no floor between the hole and the bars, so this is the edge in front of them. The Keeper's door is on the other side of the hole, which leaves the way back to it free. It goes along the north side and down the west side. It's caked in the clay that it broke through, set as hard as stone, so no blade, arrow or spell hurts it while it's up here. On the way back it goes through the pool's water in the lowest part of its tunnel, which washes the clay off. At 29 it can be hurt. It bites any drowned still walking in the hall to pieces. If you killed them all, it finds nobody and does the rest just the same |
| 80 seconds | It goes back down the hole over the same edge. Its weight breaks off a piece of 3 x 8 m. That brings loose rock down from the sides of the shaft as well, so stones fill the pool and bury its tunnel. The pool's water, 672 cubic metres, has run down into the lowest part of that tunnel, 4 m below the vault's floor, and away by a crack into the same hole as the drain. `make_plan.py` follows it |
| 2 to 3 minutes | The water on the fourth floor has sunk. The gate is open |

**The water, by height,** in the order it runs. `make_plan.py` follows each run and stops if any piece is higher than the one before it or runs through rock. Heights are in metres from the path outside.

| Where | While the river runs | After the wheel |
|---|---|---|
| The pond | -1.5 | -0.8, brimming |
| The old bed past the slabs | Dry | -0.9, running away to the stream outside at -1.5 |
| The bars, the channel and the lip over the hall | -2, -2.6 and -3.2 | Dry behind the shutter |
| The fall | From -4 down to the pool | None |
| The flooded room under 4, which drips fill | -21.7 | -21.7 |
| The pool under the hall of the six | -45, bed at -52, 7 m deep. Clay under the bed | Run away down the giant's tunnel and a crack at its lowest part. Then filled with stones |
| The foot of the tall shaft | -45, steps from the bed | Buried |
| The surface in every tunnel and beside the quay | -45 | -47 |
| The floor of every tunnel, and beside the quay | -48, so 3 m deep | 1 m deep, to the waist |
| The hole in the bed at the quay | -50, so 5 m deep | 3 m deep |
| The roof of the tunnels | -43.5, 1.5 m above the water | 3.5 m above the water |
| The ledge under the drips | -46.2, so 1.2 m under | 0.8 m above the water. Its last 6 m, over the hole, have fallen in |
| The channel from the pool at 16 to the long tunnel | Bed at -48, 3 m deep | 1 m deep |
| Ress's shelf | -44.6, dry | Dry |
| The quay and the landings | -44 | -44 |
| The ball, and the gate's foot | Afloat at -45, gate shut | Sunk to -47, gate open |
| The hole behind the bars, in the side tunnel at 17 | The water stands 2 m over its sill and pours in | The water sinks to the sill, -47, and stops |
| The tank in the vault's roof, which drips fill | -39 | -39 |
| The showers, and the slot in the vault's floor | From -42.3 to -62, and out at -62.5 | The same. The river never fed them |

**The same heights in every age.** All of this is ours, and `make_plan.py` has the figures.

| When | The water on the fourth floor | The ball and the gate | The ledge | The drips and the weed |
|---|---|---|---|---|
| The Orma's day, the river running | -45 | Afloat. Shut | 1.2 m under | They come from rain in the hill and never from the river, so they drip in every age |
| The Orma's day, the river stopped | -47 | Sunk. Open | 0.8 m above, whole | The same |
| While the spell held the river back, a few hours each time | -47 | Sunk. Open. Nobody went down, and nothing crashed, so the centipede slept on | 0.8 m above, whole | The same |
| Each of the two floods of the spell | To the roof and up to the second floor, then back to -45 | Afloat. Shut | Under | The same |
| From then until you turn the wheel | -45 | Afloat. Shut | 1.2 m under | The same |
| After the wheel | -47 | Sunk. Open | 0.8 m above. The piece over the hole has fallen | The same, so the weed still glows at 22 to 24 |

The spell held the river back in the rock for a while, which was the quiet that the Conclave wanted. Then it all came down at once. That happened twice, some days apart: the first flood drained away and the scholars who had got out went back in, and the second caught them. Each time it filled the fourth, third and second floors faster than the hole at 17 could swallow it. The first of the water lifted the ball and shut the gate, so the floors below it stayed dry. Over the next days the flood ran away down that hole and the river fell as before.

**Where it all goes.** Down the hole behind the bars at 17, where the dead man lies. It's a natural shaft under the hill with no bottom that anybody has seen. The plan gives it a box down to -80. The river brings more than it can swallow, which is why the water stands 2 m over its sill. When the river stops, the hole takes those two metres and no more. The slot in the vault's floor leads to the same hole lower down. All of this is ours.

**While it's in the hall** it comes to any noise. The hall is 14 m high and it's 11.9 m, so it fits. Through the bars beside the Keeper's room it can't bite, but it spits at a sound, 59, until you're round the corner on the stair. Creeping or standing still, you're not noticed. Somebody who unbars the door at once and is out in the hall when it comes up can go back to the Keeper's stair. The diggers' passage is too small for it as well, but the one with the pickaxe is waiting there. Both are 3 m wide and 3 to 4 m high. It's 3.2 m wide.

**There's one way on.** The climb is buried from the moment the wheel turns. The bars by the waterfall stay shut. Somebody who climbs down the shaft afterwards finds a heap of stone and has to climb back. A fall onto the stones is 27 m from the second floor and 13 m from the third. The first kills anybody. The second costs about 150 and leaves you beside the pool's stair, which leads back up to the hall of pipes. So you go out by the Keeper's door and down through both floors again. Only somebody who's ridden the lift, and so lifted the bar and seen where it goes, can go round by the first floor. Then they miss the diggers and come down in the lift, with the centipedes round the cage unless it's oiled.

**No climber or jumper skips the fourth floor.** Between the waterfall and the climb is one wall, 8 m wide and a metre thick. It is solid rock from the pool's floor at -52 up to -19. From there up to the roof at -4 it is stone bars 10 cm thick and a hand apart, so you can see the wheel's room from the hall and can't get to it. The slots that the river leaves by, in the foot of that wall, are a hand high. Nothing rests on a lean or on falling water. `make_plan.py` checks that the wall has no gap on any side of either shaft, then takes away each of 16, 17 and 18 in turn, and stops if anybody still gets to the wheel. The quickest way through the plan never enters it from the hall.

## The Keeper

An old Argonian woman who came to guard Gemin, found out what the river was for, and stayed by the wheel. She lives on fish. 770 health, a strong enemy at D4. She attacks on sight.

| What they do | Harm | What beats it, and the opening |
|---|---|---|
| A thrust with the spear | 59 | Get in past the point. One blow |
| A heavy thrust, drawn right back first | 118 | Step to the side. About two seconds, two blows |
| The bow, from more than about six metres | 59 | Close in, or go down the stair to the barred door and make her come. She needs a second to change back to the spear, one blow |

That's 18 ordinary blows with a sword, 8 arrows or 9 spells, so about a minute. The room is small and has no cover, on purpose: the danger is the open side, 30 m above the ledge you climbed from. Bars stand on its far side. Stepping over it is death, before the wheel and after. The fight ends with her death. **Run straight at her:** 3 to 7 m from the shaft's edge, about a second. She has time for one thrust. That's a good way to fight her. **Stand off:** the room is 11 m from corner to corner. She answers a bow with a bow.

## The giant centipede

The Pale Giant Centipede: 3.2 m wide, 6.3 m long and 11.9 m high, upright, as it stands at rest. Blind, with 2,300 health in two stages of 1,150. The attacks are the ones its body has in our list (`skyrim-measured.md`). Its reach is set on its record, because the biggest bodies come with short ones.

| What it does | How it looks | Harm | What beats it | The opening |
|---|---|---|---|---|
| Bites where it last heard you (`Bite1`, `LBite4`, `RBite3`) | The head goes back | 59 | Having moved off quietly | One blow |
| Chops with its front legs (`ComboChop`) | The front legs go up | 118 | The same | Two seconds, two blows |
| Charges at a sound and lunges (`AttackStartLungeBite`) | The feet speed up | 118 | One of the three pillars, or stepping aside | It stands for 4 seconds at the pillar, three blows |
| Swings its side at anybody next to its middle (`LeftSide`, `RightSide`) | The body curls | 59 | Standing by the head, or right out of reach | None |
| Spits at a sound more than 10 m away | It stands still | 59 | A pillar, or falling water | None |
| Bites at the spot a blow came from, while you're in the water | A second after your blow | 59 | Strike and step | One blow each time |
| **Chokes,** with the water on its back | It staggers, again and again | None | | **9 seconds, 7 to get there and use: seven blows with a sword, four arrows or five spells** |
| From half health: the same charge, but it no longer stops at the edge of the water. It goes for the spot your last blow came from | The feet speed up, as before any charge | 118 | Step out of the water when you hear them | It's in the water, so it chokes |

**How many openings that makes.** A choke is worth about 315 to a swordsman, 390 to an archer and 450 to a mage. A charge into a pillar is worth 135 or more. So it takes about five chokes and five charges, in about four minutes. Four chains, each with 20 seconds of water and then 40 to fill, give a choke every 15 seconds or so at best. Nobody will get them all. Somebody with no rattles left can stand in the water, strike and step, or wait for the second half, when it comes in by itself.

**The order of a rattle and a shower.** The rattle first, onto a dry patch. The centipede comes. Then you pull or shoot the chain. A shower drowns a rattle that breaks right under it, so that one brings nobody. The waterfall at 9 doesn't drown one, because nobody throws it into the fall: it breaks on dry stone some metres away, and it's much sharper than a step.

**How you know that this is it.** The drip of the floors above stops at the door to the ledge. All you hear is its feet. The last stair goes down between two stone heads. No other stair has them. You've seen it at 21. You look down on it at 27. The stone seat at 28 is where you get ready, out of its reach.

**Who it is, and what makes the fight different.** It's the thing that the whole place was built to keep asleep. You fight it by choosing where the next noise is. **What it leaves** is its own shell: plates that you take from the body.

**What the room does.** The pillars stop a charge and the spit. They last. The showers come from a tank in the roof that drips fill slowly. It runs into a stone bowl over each patch. A chain empties its bowl in 20 seconds and the tank fills it again in 40, so stopping the river makes no difference to them. Each one wets more of the floor. A wet floor is loud, so the quiet ground you started with gets smaller. There's nowhere to shoot from in safety.

- **From the ledge, and from the door onto it,** nothing hurts it. The plates on its back turn every shot and spell. It spits at the spot the shot came from, 59. So the fight can't be won from up there.
- **Run straight at it.** From the foot of the stair it's 8 to 29 m away, 1.4 to 5.4 seconds at a run, depending on where it is in its round of 45 seconds (`make_plan.py`). It hears you from 22 m and charges, so the two of you meet halfway and you take 118 unless you step aside. A brave fighter gets one blow for it. Nothing stops them trying.
- **Stand as far off as you can with a bow or a spell, first half.** The furthest two spots are 48 m apart. Each hit sends it at the place where you stood, at 6 m a second, so it's there in 8 seconds at most. An archer has loosed one or two arrows by then, of the 12 that this half takes. If you've moved off quietly it bites the empty place, which is the fight as it's meant. If you stand in a shower with the bow, it comes to the edge and bites at the spot after each shot.
- **The same, second half.** It no longer stops at the edge, so the shower isn't a place to stand. It charges through the water to the spot. There it chokes.
- **From the stair** it can't be won either. The same box covers the steps, so the plates turn every shot. The stair runs along the side of the vault with its north side open, so the centipede walks beside it and its head reaches every step, 118. At the top you go behind the corner of rock to the seat, from where nothing can see it or be reached. Creeping down, you aren't heard.
- **From the top of a pillar** it reaches you. It is 11.9 m high. The pillars can be climbed. It bites at the spot a blow came from, so nobody sits up there for the fight.

**From the ledge.** The gallery is 4 m wide under a 3 m roof, so it can't come up there. It bites over the edge, 118, if it hears a walk. If the shells at 25 or a run at 26 gave you away, it's already standing there with its head over the ledge outside the door. It stays until a rattle draws it off. Somebody without a rattle runs past to the seat, 23 m in 3.2 seconds, with one bite. Everybody this place is for lives through that at full health. A fall or a jump costs about 100. Climbing down is free, but it reaches you before your weapon's out.

It can't be skipped. The bank of clay in front of the strongroom is broken only by its dying body.

**Where it goes, and that it fits.** Its tunnel from the vault runs north under the lift and the Keeper's room to the pool. It's 4 m wide and at least 12 m high. The hole through the pool's bed is 6 x 10 m and the shaft above is 8 x 12 m. Nobody sees it climb. Dust and spray blow up out of the hole first. It's put at the east edge behind them. The floor there is 6 m wide, as it is on the north and west sides, so it can walk round. The tunnel you leave by is the one it came down when it was small. It's too narrow for it now. Small centipedes stand upright too, as their body does in the game: 1.4 m wide, 2.8 m along the floor and 5.2 m high. Every passage they use is at least 5.4 m high.

## Falls and branches

Each row ends where it has joined the main way again, led out, or killed somebody.

| If | Dead? What it costs | Where you are, and what's with you | How you go on | What you've missed |
|---|---|---|---|---|
| You walk or run at 2 | 59 a bite, three spiders | The round room | On by the north door, or back out | Nothing |
| You walk at 3, or creep within two metres of the spider | 59 a bite, one spider. A fight brings those of the round room | The low hall, 2.4 m high, one door | Fight in the doorway, then out the same way | Nothing |
| The spikes at 4 fall on you | 142, then up to four spiders | Beside the hole | Fight in the doorway, with one way for them to come. Or jump into the hole | Nothing |
| You jump into the hole at 4 | No harm, you land in water | The flooded room, with three drowned. No spider follows | Steps from the bed, 4 m up to the low door, and out at 8. They can't climb after you | 5, the bed and rattles at 6, and 7. The stair at 7 goes back up to them, past its two cords from below |
| You tread on the ringing stone at 5 | 142, then four spiders after 7 seconds | The passage, either side of the block | On to 6, or back | Nothing |
| You run down 7 | 284, which kills all but somebody with 338 health | The stair | Down to 8 | Nothing |
| You wake a drowned one and run | 59 a blow, and a walk for 4 seconds | Wherever you run on the two floors. It follows down the stairs | Kill it, climb, or swim | Nothing |
| You run through the hall of the six | See "The six" | The doorway, with three diggers, or with the woken behind you | Fight, back to 8, or down to 11 | Nothing |
| You step or jump into the hole at 9 before the wheel | No harm | The deep pool. The stair from it comes up in the low passage at the door of 11, with the three centipedes inside the door | Fight all three there: 810 health, which is 18 blows with a sword, 9 arrows or 9 spells. A rattle doesn't move them. Waiting doesn't either. Or go up the other stair, through the diggers' rooms from behind, and out | The six and the diggers, with their rattles, bars and scroll |
| You jump off the south side of 11 before the wheel | No harm | The same. The three are at the door again | The same fight | Nothing. You were past them already |
| You run, fight or show a light at 11 | Up to three centipedes, 59 a bite | The hall, or the passage, where they can't follow | Stand still, get behind a pillar, or fight from the low passage | Nothing |
| You attack Vant | One scream, all the centipedes | His ledge, 7 m up. They're 5.2 m tall and spit | Wait until they've gone quiet, then climb down in the dark | His talk, three rattles, the bed. 8 and 20 tell the same story |
| You take the shoes and put nothing back | A fight with one centipede, and three awake | The shoe room, one door | Out by the same passage | Nothing. In the shoes you can walk back |
| You ride or call the lift without oil | Two spiders at the top, or three centipedes round the cage at the bottom | The cage, or beside it | Pull the lever again, or fight | Nothing |
| You swim away from the drips at 15 or 17 | 30 every two seconds, one fish or two | The water, never more than about 9 m from steps or the shelf | Out by the nearest steps. It loses you there | Nothing |
| You take the wide steps at 16 | 59 a bite until you're out | The far side of the landing, dry | Jump the 2 m channel, then on by the second tunnel | Nothing |
| You swim down the channel at 16 | 59 a bite. The crocodile keeps to the pool and the channel, so two or three bites | The long tunnel | Under the drips to the shelf at 17 | The dry landing |
| You take the right-hand tunnel at 17 | 30 every two seconds. There's air over the water | Bars, and a dead man | 5 m back to the fork | Nothing |
| You fall from the climb at 19 | About 100 from 12 m, dead from the top | The dry ledge at the foot | Climb again | Nothing |
| You drop from the hole at 31 with spiders left in the roof | 59 a bite, up to three spiders | The round room | Up the stair and out, or fight in the doorway | Nothing |
| You fall from the Keeper's room | Dead, 30 m | | | |
| You turn the wheel and go out into the hall at once | 59 a spit, 118 a heavy blow | The hall of the six with the giant | The Keeper's stair, or the diggers' passage, where the one with the pickaxe is | Nothing |
| You fall from 9 after the wheel | Dead, 27 m | | | |
| You fall from 11 after the wheel | About 150. Everybody here lives through it at full health | Stones, beside the pool's stair | Up the stair to the passage at the door of 11. The centipedes there walk about as at 23 | Nothing |
| You run at the wrong time at 26 | The roots, 236 to 295 | The far door, or dead | On at once. The giant hasn't heard | Nothing |
| You tread on the shells or run at 25 | Nothing there | The giant waits at the door to the ledge | A rattle over the edge, or run past it to the seat for one bite, 118 | The quiet look from the ledge |
| You fall or jump from the ledge | About 100 | The vault, with the giant | The fight. The stair goes back up | The seat |
| You leave the last fight | Nothing stops you | The stair and the seat | It goes back to its round once you're quiet. Start again when you're ready | Nothing |
| You kill everybody | Nothing | | Every room works. The giant still comes up at the crash, finds nobody and goes back | Their talk. 1, 8, 13, 20 and 30 tell the story without them |
| You never meet Ress, or Ress dies | Nothing | | The strongbox stays locked unless you pick it | Why the lamp is turned down |
| You have no rattles left | Nothing | | Every room can be done without one | The easier chokes |

**If each creature dies.** No way on, no key that's needed and no machine depends on any of them but two. The handle drops from the Keeper. The clay at 30 breaks only when the giant dies.

## What a climber can do

Somebody at this level climbs 27 m with health first, 42 with stamina first and 17 as a mage. Sideways it's about nine tenths of that. A climb is as loud as a walk.

| Where | What climbing gets them |
|---|---|
| 2, the round room | Nothing. The spiders hear it as they hear a walk |
| 4, the open hole | Nothing. A climb is as loud as a walk, so the spikes fall |
| 5, the narrow passage | Past the ringing stone, by going 3 m along the wall above it. So does a jump, which costs less |
| 7, the long stair | Past each cord, along the wall. So does a jump |
| 9, the hall of the six | Along the north wall over the line and round to the doorway is 29 m, so only the archer gets there. They come down at the doorway with the watch in front of them, unless they wait for the six to go by, as everybody does. It spares them the walk and costs them their stamina |
| 9, the open hole | Nothing. On the three sides where you can stand, the floor is 3 m thick and the rock under its edge is cut back 1.7 m, which is a third of a right angle. The fourth side is stone bars 10 cm thick, which are too thin for the mod to hold (`docs/research/mods/climb-anything.md`, line 31). Under the bars is solid rock down to the bed of the pool |
| The pool | Nobody can start to climb while they swim. From its steps the floor of the hall of pipes sticks out over them |
| 11, the north wall | The same line as the weed, higher up. While the pipes hum it's as quiet as walking there. At 23 it's heard |
| 11, the pillars | Nothing. The centipedes are 5.2 m tall and spit |
| 12, the ledge | Up to Vant, 7 m, which is meant |
| 2, the hole in the roof | Nothing. It's 4 m from the nearest wall and the roof curves over |
| 14, the lift | Nothing. You can't get into its shaft |
| 15, 16 and 17, the flooded tunnels | Nothing. The water comes to 1.5 m under the roof, so there's no wall to hang on. Nobody can start to climb while they swim. At the landing of 16 they could go along the walls from the top of one flight to the other, which gains nothing |
| 18, the gate | Nothing. It fills its doorway |
| 19, the tall shaft | The way on, which is meant |
| 24, the tunnels again | Nothing. The ledge is dry, so there's no need. Over the hole by the quay the rock leans out on every side by a third of a right angle or more |
| 25, the shell road | Nothing. Both walls lean in by a third of a right angle or more for the whole length |
| 26, the shelves | Nothing. They reach the roof. Somebody on their face hangs in front of the holes that the roots strike from |
| 27, the ledge | Down to the vault, 12 m, which is allowed. It hears you |
| 29, the pillars | It reaches the top of each |

If somebody gets up a wall that's meant to be too much for them, they come out in a room that they can walk on from. The plan checker plays it with every such wall open.

## From each place to the next

| From, to | The way | How you arrive, and what you do next | What you see first, and who notices you | Going back |
|---|---|---|---|---|
| 1, 2 | The stair between the slabs, down to the first floor | On foot | An empty room. The spiders, if you walk | Free |
| 2, 3 | The north door, then the door on the left | Creeping | The chest with the spider in front of it, if you walk or come close | Free |
| 2, 4 | The north door, then straight ahead | On foot | The hole and the bag. Nobody, until the spikes fall | Free |
| 2, 5 | The north door, then right and round the corner | On foot | A long passage. Nobody | Free |
| 5, 6 | The end of the passage | Having jumped, or hurt. A bed is next | A bed. Nobody | Over the stone again |
| 6, 7 | The west door, onto the stair | Rested | Steps going down. Nobody | Free |
| 7, 8 | The foot of the stair, second floor | On foot, in the roar | One of the drowned going away from you. It doesn't see you | Up, over the cords |
| 8, 9 | The south end of the passage | Behind the one that walks | The waterfall, and the last of the six. Nobody, unless you touch them | Free |
| 9, 10 | The doorway in the west wall | With no light, behind the six | A lamp turned low. The one on watch, if she's back | Into the hall, where the six come round again |
| 10, 11 | The stair at the west end, down to the third floor | At a run, so out of breath. The low passage at the bottom is a place to stop | The glowing wall. Nobody, until you walk into a patch | Up. The diggers are as you left them |
| 11, 12 | Up the east wall, 7 m | Creeping or walking in the dark. Nobody attacks at the top | Vant, who talks | Down the same wall |
| 11, 13 | The passage from the west wall | Walking, in the hum | Shed skins, then the shoes. The one under the skins waits | Past it |
| 11, 14 | The passage from the south-east corner | Walking, in the hum | The cage. Nobody | Free |
| 11, 15 | The stair at the north-east, under the ledge, down to the fourth floor | On foot | Dark water, with weed along the left wall. Nobody | Free |
| 15, 16 | The first tunnel, ten metres | Swimming. Steps to stand on are next | The pale steps. The fish, if you leave the drips | Free |
| 16, 17 | Steps from the landing into the second tunnel | Dry and rested | The weed, and the fork. Two fish, if you leave the drips | Free |
| 17, 18 | The rest of the tunnel | Swimming. The quay's steps are next | The quay. One fish, if you leave the drips | Free |
| 18, 19 | The third tunnel, ten metres, from the south end of the quay | Swimming. Steps and a wide ledge come before the climb | A black wall, streaming with water. Nobody | Free |
| 19, 20 | The wall, 30 m with a rest at 14 | Out of breath, nothing in your hands. The Keeper attacks at once. That's meant: you die of it once, then rest on the ledge at 14 and come up with stamina left | The Keeper and the wheel. She sees you | Down the shaft, until the wheel turns |
| 20, 21 | The same room | After the fight. You can rest as long as you like before the wheel | The wheel. Nobody | The climb is shut for good |
| 21, 22 | The Keeper's door, which you unbar, and the few steps down | On foot. The weed gives light enough | The empty hall. Nobody until the passage | Free |
| 22, 23 | The stair at the west end of the diggers' passage | Creeping | The weed. The centipedes, if you walk | Free |
| 23, 24 | The stair under the ledge | Creeping | Low water. The crocodile, when you're near | Free |
| 24, 25 | The open gate and the stair behind it, down to the shell road | Wet, maybe hurt. The quay is a place to drink first | White shells. Nobody, until you crunch | Free |
| 25, 26 | The south end of the road | Creeping | Rags that hang still. Roots, when you pass them | Over the shells again |
| 26, 27 | The door in the south-east corner | At a run, so you stop in the doorway | The dark, and the glow below. The giant, if it has heard you | At the next gust |
| 27, 28 | Along the ledge and round the corner | Creeping, or bitten once | The seat. Nobody | Free |
| 28, 29 | The stair between the two heads, down to the vault | Rested | The glowing patches. The giant, when you make a noise | Up, at any time in the fight |
| 29, 30 | Through the broken clay in the east wall | After the fight | The chest. Nobody | Free |
| 30, 31 | The round hole in the far wall | With the prize | Shed skins, each smaller than the last. Nobody | Free, until you drop through the roof |
| 31, 1 | The hole in the roof of 2, a drop of 5 m, then the front stair | On your feet, with a noise | The stair, and daylight. The spiders, if you crept past them at the start | Not by the hole. By the front stair |

## Everybody and everything, to the end

| Who or what | First met | Afterwards | At the end |
|---|---|---|---|
| The spiders | 2, 3, 14 | The block, the stone spikes and the lift bring those still alive | They stay where the last noise left them. The three of the round room are there when you drop in at 31, if they never heard you |
| The drowned | 4, 8, 9 | Those in the flooded room and the passage stay. The seven in the hall walk until the wheel | The giant bites the seven to pieces. The others are as you left them |
| The diggers | Their chest and cords at 3 and 7, themselves at 10 | Any still alive lie in wait at 22 | Dead, or waiting. Nobody comes out after you |
| Ress, the fourth digger | 17 | Gone once the water sinks, because the fish no longer keep them there | Away out of the vaults, and not seen again |
| The centipedes | 11, and the one at 13 | At the door after a splash, round the cage after the lift, walking about at 23 | Dead, or still walking |
| Vant, the scholar | His rattle at 11, himself at 12 | Throws at a light until you've talked. Gone once the centipedes are dead | On his way to Stormhold |
| The fish | 15 | Asleep again once you're out | The crocodile eats them |
| The crocodile | 16 | By the channel and the long tunnel to the hole at 24, while you're with the Keeper and on the way down | Dead, or still in the hole if you swam past it |
| The Keeper | 20 | | Dead. The handle is yours |
| The giant | The drawing at 20, its feet at 27 | It comes up at 21 and goes back | Dead at 29 |
| The lamp oil | The chest at 3 | The wheel beside the lift, 14 | Used up |
| The strongbox key | Ress, 17 | The strongbox, 22 | Yours |
| The rattles | 6, 10, 12, 18 and 26 | 2, 10, 11, 22, 23, 27 and 29 | Each breaks once |
| The shoes | 13 | Dry floors at 2, 11, 23 and 29 | Yours |
| The bar of the bronze door | The shut door at 2 | Lifted from the lift's side, 14 | Open for good |
| The dead man and woman with lanterns | 11 | | They lie there |
| The warden's torches and bedroll | 1 | | They're there when you come out |

## How the story is learnt

| The fact | Where |
|---|---|
| People without eyes dug this | The carvings at 1 and beside each stair, and Vant |
| They were called the Orma. They stood still whenever the river was stopped | The words at 20, which nobody can miss, the carving at 13, and Vant |
| The Conclave drowned itself, going back for its tablets | The strip of bronze at 8, written between the two floods, and Vant |
| The Orma went down to fetch clay | The one with the empty basket in the carving at 13, the lumps of clay under the seat at 28 |
| The river keeps something below from hearing | The drawing and the line at 20, which nobody can miss, and Vant |
| It came down when it was small | The round hole at 30, the skins at 31 |
| The river falls on its old way up | The drawing at 20 and what you see at 21 |
| The scholars got past the centipede by a spell of silence. They walled up their own strongroom | The tablet that can still be read, the smoothed clay and their chest behind it, 30 |
| The diggers set the cords | The coil and the ball in their rooms, 10 |
| The diggers turn their lamp down because they think the dead come to a light | Ress says it, 17 |
| The Orma let the shutter down slowly and stood still. A crash wakes the centipede | You hear the crash and see what comes, 21. The words at 20 tell of the standing still |
| A man and a woman died of Vant's rattles | They lie in the hall beside their lanterns, 11. Vant throws one at your own light |

## The research

"Summary" means that a search summary was read and not the page.

| Where it's from | What it does | What was taken, or why not |
|---|---|---|
| Skyrim, the Falmer | Blind. They hunt by ear in lit caves. People complain that they still seem to see you (summary) | The complaint. Here a light held in front of a blind thing does nothing |
| Skyrim, spiders that drop (`skyrim-measured.md`) | Most wait for a walk into an unseen box | The round room |
| Skyrim, tripwires and falling stones | Something you touch or wake hurts you | The cords, the stone spikes. Its bone alarm was dropped, because Ninth Shaft's cups do the same |
| Zelda, the Molduga ([zeldadungeon.net](https://www.zeldadungeon.net/wiki/Molduga), summary) | Hears footsteps. You throw it something to bite | You choose where it goes, with a rattle. Its bombs were dropped |
| Zelda, Dead Hand | Shows itself when you let a hand take hold of you | Dropped. Nobody is held in our game |
| Dark Souls, Tomb of the Giants | Real darkness, and big things just outside your light | A light that reaches 8 m. People tire of one darkness, so each floor's is different |
| Dark Souls, New Londo (`v2/ds1-levels-b.md`, section 7) | One lever drains the water for good. A new floor with new trouble is laid bare | The shape of the change. Its lack of any bed was dropped |
| Dark Souls, Blighttown (`v2/ds1-levels-a.md`, section 8) | The floor gives way beside the safe way down | Dropped. Ninth Shaft has the rotten boards |
| Demon's Souls, the Old Hero (summary) | A blind boss who loses you if you're quiet | The start of the last fight, turned round: here you stand inside a noise |
| Resident Evil 4, the Garrador ([wiki](https://residentevil.fandom.com/wiki/Garradors), summary) | A blind man who charges at noise, with bells to shoot | A chain in the room that an arrow can work |
| Cave divers ([Cave diving](https://en.wikipedia.org/wiki/Cave_diving), summary) | They follow a line by hand when the light fails | One thing to follow in the dark, which here is the weed. Pockets of air were dropped, because Ninth Shaft has them |
| Sirenroot and the Water Temple | Water moved between fixed heights | The ball and the gate. More than two heights was dropped |
| Our own stealth study (`v2/stealth.md`) | How Skyrim's hearing adds up, and what a script can do to it | The whole of the new thing |

**Dropped along the way:** roots that feel moving air, splashes as a lure, a blind crocodile, a Keeper with a chain, a web that burns, a quiet mace, a centipede that heals, and a whistle that stops.

## What shakes the camera

By the guide's section 1, "When the camera shakes", with the starting figures in [the blocks](../../../../../docs/design/blocks.md#camera-shake). This is where to begin. Whoever builds it decides each case in the room.

| Where | What's felt | Why |
|---|---|---|
| The stone and the swinging block (5), and the stone spikes (4) | A jolt as the block strikes the wall, and a small one as the spikes land | The crash is what wakes the spiders, so the player should feel how loud it was |
| Turning the wheel (21) | The shutter's fall is a hard jolt. Then a tremble that dies away as the roar and the hum stop | The whole place changes here. It ought to be felt on any floor |
| The giant centipede before the fight (21) | Trembles from below that grow for the last ten of the 40 seconds. A strong jolt as it breaks through, another as the floor falls with it | It's under them before they see it. The place is shaking apart round the hole, so the jolts are uneven |
| The giant centipede in the vault (27, 29) | A light patter when it runs at them, a jolt when it chops or runs into a pillar, a long heavy one as it dies and the clay breaks | Twelve metres of it. It has a great many feet, so the run is a patter and not a stamp |
| The gate at the quay (18) | Nothing is felt. It opens while they're on another floor | They find it open |

**A shake isn't a noise.** What the creatures hear is set by the noise script alone. And the player's own steps never shake the picture, because in this place they'd take it as a sign that they'd been heard.

## Can we build it

**How sure** uses the guide's words. "All" means that other dungeons need the same thing, so it's built once.

**Two new things, and no more.** The first is hearing, which is also the rattle, the shoes and the hum: one script and one number. The second is water that moves on a signal, which is also the gate, the showers, the choking and the jar's gust. Everything else below is the plainer version from the start. Where the last column says "this is it", the grander one was dropped.

| What the player sees and does | How it's done | How sure | New things to make | The plainer version |
|---|---|---|---|---|
| Blind creatures that hear a walk and not a creep | As above: blind on the record, `CreateDetectionEvent` from a small script (`v2/stealth.md`, section 3). The stealth dungeon needs it too | Made of known parts. First trial | One script | The game's own hearing. What's lost is said above |
| A rattle you throw, that shakes where it lands | A scroll or lesser power cast with the spell button, whose thrown thing makes the same noise where it lands. Any dungeon with guards can use it | Part of the hearing. Second trial | The pot, the sound, a scroll that isn't drawn as paper | A noise-making spell scroll as the game has it |
| Hum and roar that hide a walk | One number in the noise script, and ordinary sounds on each floor. On the second floor the player is also muffled while the river runs, by the same effect that the Muffle spell puts on them, switched by a box round the floor and by the wheel. So the diggers and the Keeper should still see like anybody but hear no steps. Nobody's own hearing or sight is changed. We have no file that says how much of a run the spell covers, so that is tried first, with one digger and somebody running behind them | Part of the hearing. To be tried | The hum | If the diggers still hear a run, you creep past the lamp instead. The passage is 12 m, 18 seconds at a creep. The watch is away for 25. On the third floor the muffling covers a walk. The three patches are boxes without it |
| The drowned wake when you're close, run, and don't give up | Asleep on their feet: blind and deaf, with a check of how far you are from each, twice a second. Within 1.5 m, that one gets its sight and hearing back and the fight starts. From then on it finds you as any enemy does. Its record lets it follow through doors. If it loses you, the same check starts the fight again every few seconds while you're on its floor or the one below | Made of known parts. To be tried with one of them | None | Each gets its senses back in the same way and searches as any enemy does, so somebody fast can lose it. The ones who stand still have fixed boxes |
| Six in a line | One patrol that is a closed loop, started a few steps apart. They're allowed to bunch up | Skyrim does it | None | Four, further apart |
| A cold blow that slows you | A slowing effect on the blow, as frost has in Skyrim | Skyrim does it | None | The blow alone |
| Spiders that drop | Spiders asleep above, woken by a box that asks whether you're sneaking, muffled or neither. `skyrim-measured.md` counts 28 spiders that drop from a roof | Skyrim does it | None | This is it. No web, no fire |
| The splash brings the centipedes | A box in the pool's water. While you're swimming, the three are put just inside the door. Nobody in the pool can see them there or where they lay: `make_plan.py` draws the line from an eye anywhere on the water past the edge of the hall's floor. It goes over the head of each by 1 m or more. **What keeps them there:** each is given a package that says stay at this marker, a copy of the game's `DefaultStayAtEditorLocation`, which our held people already use (`docs/design/blocks.md`, "a held person"). Ours leaves out the part that ignores a fight, so they attack whoever comes to the door. **What keeps a rattle from them:** the rattle's noise is made by our own script where it lands. While the three are at the door, that script plays the sound and makes no noise that creatures hear. Turning the wheel ends both | Part of the hearing. The package is seen working on a person who stands still. To be tried on a creature that then has to fight | One copied package | They come to the door, but a rattle can draw them off it as it does anywhere in the hall. Somebody who fell in then pays with a rattle or with the fight. Nearly as good, because it still costs more than following the six, which costs nothing |
| The cords, and the stone balls | `TrapTripwire01`, which hangs 27 cm up, fires `TrapMace01`, a weight on a chain. Skyrim pairs the two (`skyrim-measured.md`). Our own copy of the weight, with a stone ball's look and a flat 142. Touching the cord, hitting it or an arrow fires it once | Skyrim does it. Not in our records yet | The ball, the black cord | A plate on the step |
| The spider by the chest | A spider that sits where it is and wakes at 2 m by its own hearing, or at any walk by the noise script | Skyrim does it | None | This is it |
| The stone and the swinging block | A plate and `TrapBatteringRam01`, with the crash as a noise. Drips fall all along the passage. Two sounds are placed on the floor: a tap in several spots and a ring on the plate | Skyrim does it. Not in our records yet | A stone ram, the ring | The game's own ram |
| The stone spikes that fall | `TrapFallingRockSm01`, falling rocks let go by a box (`skyrim-measured.md`), in our own copy with a flat 142 and a stone point's look. The box covers the far side of the room and asks only whether you're sneaking, so muffled boots don't help. Opening the bag lets them go as well, as a chest's lid sets off 121 of Skyrim's traps. A hit on one does the same, as with the hanging oil lamp `TrapFallingOilLamp01`. They fall a second after the crack. The crash is a noise with its own signal. They fall once | Made of parts that Skyrim has. To be tried once | The stone point, whole and broken, a crack and a crash | A box that asks nothing, with the bag and the hit left out: whoever goes under sets them off, so you run in and back first |
| The open hole | A hole in the floor with water under it | Skyrim does it | None | This is it |
| The lamp turned low, and seeing your light | One lamp with two lights, swapped when the watcher walks to the side room. Her walk is timed to the six. The diggers use ordinary sight, in which your own light counts | Skyrim does it | The low lamp | The lamp never changes. You pass while she is in the side room |
| The digger with the pickaxe | `masterAmbushScript`, with a box in the passage that starts it. The three are put in their new places while you're with the Keeper. Their lamps are off | Skyrim does it | None | This is it |
| The leader's mace | An ordinary good mace from our lists | Skyrim does it | None | This is it. The quiet one was dropped |
| Vant throws at a light | When you carry a light into the hall he throws one at you from the ledge, as he'd throw a spell. A box over the hall, which leaves out the doorway, asks twice a second whether you hold a torch or a lantern or have a light spell on you | Part of the rattle | None | A noise at your feet and a pot that breaks |
| Vant's scream | When he's hit, one noise of level 100 | Part of the hearing | The scream | The centipedes don't come |
| Vant and Ress gone | Taken away while you're on another floor | Skyrim does it | A rope hanging | They stay |
| The shoes and their stone | Taking them raises the stone and stops the hum. Putting something back is one prompt, "Put the old sandals on the stone". They lie beside it, so everybody has them. The shoes set the player's own loudness to none for a walk, as Muffle does | Part of the hearing | Shoes, stone | The hum stops for good and you fight |
| The lift | A loading door dressed as a cage, with a lever and a scream. The cage shuts, the screen goes dark and you hear the wheel until you're at the other end. Nobody sees it rise. The page says so. Whoever should be waiting is put there as you arrive | Skyrim does it. All | The cage | This is it |
| Oiling the lift's wheel | The wheel beside the cage is a thing you use. If you have the lamp oil, one prompt takes it. From then on the scream isn't played and nobody is put at either end | Skyrim does it: an activator that asks for an item | None | This is it |
| The wheel's handle | On the Keeper's body, as something they drop when they die, so it can't be picked from their pocket. The wheel asks for it | Skyrim does it, as with a key | The handle | The wheel can't be used until the Keeper is dead |
| A lever or wheel that works something in its own room | As in Skyrim, everywhere | Skyrim does it. Our tools can't write it yet. All | None | None. It has to be built |
| Fish that don't hear you under the drips | They sleep until you're in a box of water that the drips don't fall on. There are four of these, one round each fish. Once awake they're ordinary slaughterfish, each with a short range. They go back to sleep when you've been out of the water for a few seconds | Skyrim does it: slaughterfish, and creatures woken by a box | The patter, the drips | This is it |
| The crocodile | Both are our own copy of `mihailcrocodile` (Journey to Baan Malur, 4.7 m long, the slaughterfish's body), at 59 a bite and with no disease. Its race has the same swimming body and the same flags as the water crocodile of King of the Murkmire (`v2/skyrim-measured-beasts.jsonl`, lines 146 and 187), whose kind can attack in water (`minor-place-promises.md`, 1b). The record is at the player's level, so our copy is fixed at level 35 and 770 health. The first sleeps until a box in the water wakes it. It goes back when you're out. When the wheel turns it's taken away and the second is put in the hole by the quay, which is 3 m deep then, so it has water to swim and bite in. **What keeps it there:** the copied package that says stay at this marker, which the three centipedes at the splash have too. Ours leaves out the part that ignores a fight, so it bites whoever comes near. The way between is open and deep enough, so what the page says is true though nobody sees it swim | Skyrim does it with slaughterfish. To be tried once in a pool this small, and that the package holds it there in a fight | Our copy of its record. The package is made once for both | It lies still across the steps and bites whoever comes within reach |
| The last piece of the ledge fallen in | Two states of the same room, swapped while you're on another floor, with the water | Skyrim does it | The broken piece | This is it |
| The blind spiders' bodies | Skyrim's own frostbite spider, whose kind already drops from roofs (`skyrim-measured.md`), in our own copy, blind and with no poison, at 270 health | Skyrim does it | A pale skin, on a copy of its record | The spider's own skin |
| The drowned scholars' bodies | Skyrim's bare skeleton, `EncSkeleton01Melee1H`, with nothing it carries, in our own copy with a scholar's rags, at 270 health. That's the body that [our ecology](../../../../../docs/design/ecology.md) gives to drowned sailors and to Imperials | Skyrim does it | Rags | The bare bones |
| The three in the flooded room get up | They lie in the water until you're near, then stand | Their body has a way of getting up from the ground (`IdleSleepGroundExitStart`). We've never used it, so to be tried | None | They stand in the water from the start |
| The small centipedes' bodies | The Ashen Giant Centipede of King of the Murkmire, 1.4 x 2.8 x 5.2 m, in our own copy at level 35. The giant is the same mod's Pale Giant Centipede (`skyrim-measured.md`) | A mod we have does it | None | This is it |
| The water and the ball sink and the gate opens | Water moved between two fixed heights, as in Nchardak (`moving-things.md`), with the ball and gate timed beside it. It happens while you're on another floor, so it can be a swap. The major dungeon does it too | The second new thing | The ball | The swap |
| Dust that jumps in the hum | A drifting dust effect, left out of the patches | Skyrim does it | None | The patches are bare stone |
| The Keeper's spear and bow | Ordinary weapons. The game changes between them by distance | Skyrim does it | A spear, if the combat mods we use don't give one | A two-handed staff |
| It comes up in dust and water at the edge of the hole | Dust and spray fill the hole and hide its east edge beside the bars. The creature is put on the floor at that edge, facing away from the hole. It walks out of the dust. The pool's water is swapped for the empty bed under the same dust | Skyrim does it: a creature put in place by a signal, behind an effect | The column of dust and spray | It's already in the hall when you look |
| It bites the drowned to pieces | You see it bite. The drowned are taken away under a splash | Skyrim does it | None | This is it |
| It goes back down | Forty seconds after it comes up, the script ends any fight it's in, turns off what it hears and sends it to a marker at the edge of the hole. Dust and water go up again and it's taken away behind them. If it hasn't reached the marker in ten seconds it's taken away under dust where it stands | Made of known parts. To be tried while it's fighting | None | It never leaves the edge of the hole. It bites and spits from there, then is taken away under the dust |
| A spell that throws a noise, and creatures you've called up | The noise script treats the spell as a rattle. It makes the noise of a walk for each called creature that moves near the player | Part of the hearing. Second trial | None | The spell makes its own noise as the game has it. Called creatures are heard by the game's own hearing |
| Nothing hurts it from the ledge or the stair | While you're in a box that covers the ledge, its door and the whole stair, our copy of its record takes no damage from anybody. The same is true the whole time that it's up in the hall at 21, where it has a skin of clay. A shot still makes its noise, so it spits at the spot | A number on a creature, switched by a box. To be tried | None | No switch at all. The low roof hangs down over the edge, so that from the ledge you see the glowing patches but never the creature below you. A wall of rock closes the open side of the stair, which then turns a corner at its foot. From the steps you see only that wall. Whoever wants to shoot has to come round the corner onto the vault's floor, where it can reach them. It would be nearly as good: you lose only the bite on the stair |
| From half health it comes into the water | While a shower runs and you're in it, the centipede has lost you and is sent to a marker at the patch's edge (the row "It can't hear you in the water"). When its health passes half, it's no longer sent there, so each blow's noise brings it in. The charge is its own. Nothing solid stands at the edge, so nothing stops the player | Part of the hearing. A change at half health is to be tried (the guide, section 14) | None | It stays at the edge all through the fight. Only rattles bring it under the water |
| It bites over the ledge, and spits | The bite is its own, with its reach set on our copy. Its spit is listed with one of its blows (`ComboChop`) and as a spell it carries | Both are to be tried | None | It only spits, by the carried spell |
| The floor breaks, stones fill the shafts, its tunnel falls in | Two states of the same room, swapped under dust | Skyrim does it | The heap of stone | The stones fall from the roof. The floor stays |
| Roots that strike | `HistRootTrap01`, from King of the Murkmire: it strikes when somebody comes near (`skyrim-measured.md`). It is listed at 100 to 350 by the player's level, so ours is our own copy at a flat 59 | A mod we have does it | Our copy of its record | A spear trap with a root's shape |
| Shells that give you away | A box on the shells, which also asks whether you're running on the kerb. It puts the centipede at a marker under the ledge, by the door. A box in the doorway makes it bite. A rattle that breaks anywhere in the vault sends it back to its round | Part of the hearing | The shells | It's always there when you come out |
| A run that isn't heard among the rags | The noise script makes no noise for your steps in this hall, as for somebody under the drips | Part of the hearing | None | A run is heard as anywhere else. The giant is then at the ledge for everybody. A rattle from the niche here draws it off |
| The gulp and the gust | The same timer as the showers: a sound, moving rags, and the roots switched off for 4 seconds | The second new thing | Rags that lift | The roots keep their own ten seconds. You run between them |
| Chains that bring water | A chain worked by hand or by an arrow, a sheet of falling water, and a box for 20 seconds. For 40 seconds after that the chain plays a rattle, which is a noise to the giant, and brings nothing. Sirenroot has water on a timer | The second new thing | The shower | The chain by hand only |
| A wet floor | The box under each shower adds to your loudness for the rest of the fight. A puddle is shown | Part of the hearing | A puddle | The floor stays dry |
| It can't hear you in the water | The box sets your noise to none. It's made to lose you and waits at the edge | Part of the hearing. Third trial | None | It backs away from the water and spits. For a choke, you then shoot the chain as it crosses a patch on its round, which needs no rattle |
| It bites at the spot your blow came from | Each hit makes one noise where you stood | Part of the hearing | None | Ordinary fighting: it turns on you when you hit it. You lose the trick of stepping aside, and have to step right out of the water |
| It chokes | A stagger, played again until nine seconds are up, while it's under the water | The second new thing. Fourth trial | None | One stagger, three seconds, and 1,500 health |
| A pillar stops a charge | The pillar is solid. It has the end of its lunge to get over | Skyrim does it | None | The same |
| It breaks the clay as it dies | When it dies the vault shakes and the clay is swapped under dust, wherever the body lies. The page says so | Skyrim does it | None | This is it |
| The tablet that teaches you to move more quietly | A skill book with a tablet's look, for Sneak | Skyrim does it | The tablet | This is it |
| The hole in the roof | An open hole over the round room. Nothing moves. The spiders' own box also covers the last stretch of the tunnel, so a walk there wakes them | Skyrim does it | None | This is it |
| A landing or a rattle wakes the spiders of the first room | A second box hangs under the hole, from 3.5 m above the floor up to the roof. Nobody who walks about below is in it, so only a falling body goes through it. It's to be tried that a jump from the floor doesn't reach it. It asks nothing: sneaking, muffled or not, you wake them. A rattle that lands in the round room sends the same wake signal from its own script, as the block and the spikes do. They drop and go to its noise. Once a spider is awake neither box does anything more to it | Skyrim does the box. The rattle is part of the hearing. To be tried once | None | The box under the hole without the rattle's signal. A rattle then does nothing to a spider that's still asleep. You shoot them from the hole first, or drop in and run for the stair, 7 m away. The page would say that |
| The river back in its old bed | Swapped while you're underground. The water in the bed is a still sheet with a flow drawn on it | Skyrim does it | The bed's water | The pond is fuller. The bed is wet |

**What's ours to model: 30 pieces,** besides the Orma kit of rounded passages.

- *The Orma's (15):* the carving of the crowd at 13, the leaning slab, the raised hand, the head without eyes, the stone pipe, the shoes, the stone shaped like a foot, the wheel, its handle, the floating ball, the gate, the clay rattle (whole and broken), the hollow shelf, the stone seat, the snail shells.
- *For the traps (3):* the block, the stone ball on its chain, the stone spike (whole and broken).
- *The rest (12):* the strip of bronze (8), the sheet with the drawing and the words at 20, the clay wall (whole and broken), the shed skin, the lift's cage, the piece of ledge that falls, the heap of stones, the scholars' rags, the rags on the shelves, a tablet, Vant's rope, the glowing weed.

Not models: the falling water, the puddle, the river in its bed, the dust, the low lamp, the black cord, the pale skin for the spider, and the sounds. **The glowing weed is ours.** No lore names it. It grows in many of the wet places, though not all. The passage at 5 has none. And the page names it at 4, where it's first seen.

**Why the ball can lift the gate.** The gate is a slab 3 m by 3 and 10 cm thick, about 2.2 tonnes. The ball is 1.8 m across and hollow. It weighs 2.6 tonnes and would push aside 3 if it went right under, so it floats. When the water sinks it hangs on the chain and outweighs the gate.

**After a save or a long absence.** The place never puts itself back. Somebody who leaves halfway and comes back in a month finds it as they left it: before the wheel the six still walk and the river runs; after it the halls are silent, the diggers wait in the dark and the gate is open. The lift's door stays unbarred if they opened it. The Keeper, once dead, stays dead. The wheel, the gate, the clay and who's dead are all remembered. Loading a save while the giant is in the hall starts it again from the hole.

**Trials, in order, before anything else is built:** the noise a walk makes, the rattle, losing you in the water, the choke, the muffling on the second floor, the damage switch on the ledge and the stair, the change at half health, the three who stay at the door, the stone spikes, the bite and the spit at the ledge, the crocodile in a small pool and whether it stays there, and a drowned one that follows. Each has its plainer version in the table.

**To change in the place record after sign-off.** Nothing in the records has been touched.

- "None live here" becomes three diggers, Ress, a scholar on a ledge and the Keeper, and the creatures above. Vant gets a row as the colleague in `stormhold.scholar-swim`. The drowned scholars go back in: the row `gemin` in `province.json` (2026-12-28) took them out.
- **Six giant centipedes.** The record gives six on the third and fifth levels besides the largest (`place_give`, gemin, 1). The design has four, all on the third, and the largest. It gives blind spiders on the first level, which the record hasn't got.
- **The ridge and the niches.** The record has "a ridge along the wall at the height of a resting hand", a warning "carved deep at the head of each stair" and a niche on each level "worn smooth by hands" (`place_note`, gemin, look and people). The ridge goes along every passage that the Orma dug. It changes nothing in play, so the page leaves it out. The warning is the raised hand beside each stair. The niches are at 6, 10, 18 and 26, with rattles in them. The one on the third level is where the shoes stand. The vault has the stone seat.
- **The people** get the races and sexes in "The people".
- **The ecology's table** ([74-ecology.md](../../../../../story/design/world/74-ecology.md)) has no row for the giant centipede or for the blind spider, which other records have too. Its row for slaughterfish names only coasts. They get rows, and inland water.
- **The quest tie.** `jal-veesa.ruin-wardens.gemin` says that the main quest's fifteenth quest sends the player into Gemin. That quest now goes to Orestheia (`newworld/story/quests/main/mn15.yaml`), so the sentence goes. The tie's wardens get the camp at the entrance.
- **The flooded level.** "Short dives lead from one dry landing to the next" (`place_note`, gemin, under) becomes short swims with air above them.
- **The tablet.** The record says that one "teaches how to move in silence" (`place_note`, gemin, economy; `place_give`, gemin, 3; and the row in `province.json`). Here it teaches you to move more quietly, because silence is what the shoes give.
- The missing scholar's pack on the vault's floor goes, because the scholar is alive.

**What the scholar in Stormhold's errand finds.** The tie `stormhold.scholar-swim` may become a small quest: find the colleague and bring tablets.

- **Somebody who has never heard of it** finds the same dungeon. Vant says that a colleague in Stormhold pays for tablets, so they can go there afterwards.
- **Somebody who's been asked** finds Vant on his ledge at 12. He says that he'll go home once the centipedes are dead. If he's dead, his body is there. The tablets are at 30.
- **Somebody who finished Gemin before they were asked** already has the tablets, or finds them where they left them. Vant has gone home if the centipedes are dead. Otherwise he's still on his ledge.

**The drowned scholars stay. This is decided.** The row for `gemin` in `province.json`, applied on 28 December 2026, took them out of the vaults while the walking dead were being kept rare. On 30 December the owner changed that: "no I changed my mind they don't have to be, the dead are a key theme of Argonia identity and lore" (`docs/owner-rulings.md`, "The dead are a key theme"). They have a cause here, the Conclave's own spell. The best moment of the level rests on them.

## Review, 1 January 2027

**First round.** The tunnel out was in two pieces, the silence after the wheel was never played through, several answers weren't actions in our game, and the map left out most of what the words describe. After the wheel the way on is now back through the three floors above, the tunnel out is one tunnel, and the map draws what the page says.

**Second round: faults found.** Most of what hunted by touch, splashes or moving air was new to the game. The water was still too deep to wade. The giant centipede didn't fit its own tunnels. A climber could miss the fourth floor. Two stretches had to be walked in the dark. The Keeper's chain couldn't be done simply. Vant climbed, which nobody but the player can. This design had no build table, no openings and no comparison.

**What changed.**

- One new thing is left: creatures that go by sound. Splashes as a lure, roots that feel the air, a blind crocodile and the quiet way out at the quay are gone.
- The fourth floor is 3 m deep, and afterwards 1 m. The crust drops you 12 m onto dry stone, for 100.
- The Keeper has a spear and a bow and no chain. The fall from the open side is 30 m, so the page now says it kills.
- The tunnels fit the centipede. The ledge doesn't.
- The treasure is the Conclave's strongroom. Vant's pack and his bad leg are gone. He has a rope.
- Low lamps and glowing weed show the way wherever your own light has to be out.
- The last stair goes down between two heads without eyes.
- The shoes are a find. Only the drowned one you come close to attacks.
- The map shows the block at 5, both ways past the crocodile, the hum in the passage to the shoes, the centipede's way to the Keeper's open side, and the vault from the ledge.

**What was left, and why.**

- The lead's list of lines to change wasn't among the files, so the whole page was read through again for plain wording.
- The quiet patches stay, because they're what makes you look before you put your light out. They're a box on the floor each.

**Third round: faults found.** Muffle wasn't mentioned. The wires had nothing behind them to do harm. Several things on the page had no row. The lift's hurry made no sense. The flood, the centipede's nearness and the opening claim contradicted each other. Running past the drowned cost nothing. Almost nothing lay in wait. Much had no reason to be there. The reader could walk round the shelves and might jump to the wheel. The six jammed on the map, because a line can't turn round on its own path.

**What changed.** All nineteen decisions are done.

- Muffle and its like have their own part above, and a sentence at 13.
- The cords are low. Each fires a stone ball. The mace is ordinary, the tablet is a skill book. The healing, the whistle, the web and the cutting of wires are gone.
- The lift shuts at once. What's at stake is who is waiting.
- Two metres is the one figure for a centipede beside somebody still. The opening says who hunts by sound.
- The drowned run, slow you and don't give up. The six walk a loop that doesn't turn back on itself, the watch is timed to it, and "The six" has the figures.
- Five ambushes, one of them after the wheel.
- A reason for everything, in the first table. The centipede no longer builds with clay.
- Every fish has steps beside it. Ress's shelf is dry. Nothing promises a hit while swimming.
- A wall of rock and bars parts the waterfall from the climb. The plan proves it.
- A shelf row stands against the east wall. The shelves reach the roof.
- The stair from the vault that led nowhere is gone.
- Vant is the colleague Stormhold waits for. The camp is a Jal-Veesa warden's. Ress has a use.
- The research and the table of rooms are back.

**What's left, and why.**

- Four things need a trial before anything rests on them: the noise, the rattle, losing you in the water, and the choking. The bite over the ledge and the spit need one each as well.
- The second new thing covers the gate, the showers, the choking and the gust. If that is thought too many for one, the gust goes first, because the roots' own ten seconds already make a crossing.
- The drowned's box has to walk with each of them. If it can't, they stand at fixed spots.

**Fifth round: faults found.** The Orma stopped the very noise that kept them safe. Heavy armour sinks. Nothing said how it gets out. Somebody could turn the wheel and climb back down before the rock fell. Running through the hall of the six looked free. Crunching on the shells cost only a minute's wait. Several answers were a "step over", which nobody can press. Several things had no row above.

**What changed.**

- While the river was stopped the Orma all stood still. The words at 20 say so. The carving at 13 shows it.
- The shaft shuts the moment the wheel turns. The Keeper has the wheel's handle.
- The bed rises to air wherever there is some. Every pool has steps from its bed.
- The runner is played out in `make_plan.py`. They meet the watch at her lamp, or wake somebody, in 95 starts of 100.
- A centipede that has heard you on the shells waits at the door to the ledge and stays there.
- It can't be hurt from the ledge, so it no longer has to hide underneath. It doesn't rear. From half health its ordinary charge comes into the water.
- One reach for hearing, 22 m. Loud things send their creatures by a signal.
- Rows for the drowned who follow, the oil, the handle, the second crocodile, the plates and the half-health change.
- The older water line on the quay's wall is gone, to keep the page short.

**What's left, and why.** The two new things are still the hearing and the water. Five smaller things need a trial of their own. Each has a plainer version that the level can stand on: the drowned who follow, the white crust, the crocodile in a small pool, the plates, and the bite and spit at the ledge.

**Sixth round: faults found.** The boss could be shot from the stair. A jump into the pool missed the six for nothing. The shoes stopped a hum that the stopped river had already stopped. The crocodile at the quay was a land animal that can't attack in water. The one at 16 lay a metre from the safe way. The diggers couldn't both see and not hear. Some labels and names told the player what was coming.

**What changed, and why.**

- The plates and the centipede's head cover the whole stair.
- The splash brings the three centipedes to the door of the hall of pipes. The plan puts the pool's stair there instead of on the open south side. They stay until a rattle draws them, because a wait would cost a careless player nothing.
- The Orma took the shoes first. The quiet was the sign to stand still before the river was stopped. The head of the page and the carving at 13 say so.
- Both crocodiles are the swimming kind, 4.7 m long. The quay has a hole in its bed. The landing at 16 is wider, with the two flights far apart.
- The player is muffled on the second floor. Nobody's hearing is turned down.
- Nine and ten say the same about the six: one for each you pass within a metre and a half, three if you cut the line, six if you run along it.
- The drop south of the hall of pipes is onto stones after the wheel, said at 23 and drawn in its picture.
- Labels and the names of places say only what somebody standing there sees. What's behind the pale clay is no longer drawn on the second floor.
- The small ones: niches with rattles are named, beads rattle, the sandals lie by the stone, the wheel's chain is seen at 20, pillars are seen at 11, the charge has its cost and the shell road's walls lean in. The readable tablet tells how the scholars got past.

**Seventh round: the bar is now a 10 in every row.** Two readers read the sixth version, a reviewer and somebody who walked through the page.

**What changed, and why.**

- **The pool.** A rattle no longer moves the three centipedes from the door. Somebody who fell in has to fight them. The line of the six costs nothing, so the jump costs more.
- **What wakes the giant.** The crash of the shutter, which the old chain lets fall. It no longer depends on who's alive in the hall. A step is still heard at 22 m and no further.
- **The boss's stair** has a plainer version with no switch: a wall along its open side and a corner at its foot.
- **On the page:** the way into 3, 4, 5, 11, 13, 14 and 25, the niches at 18 and 26, the way through the hole at 24 in heavy armour, why the lamp is turned down, who Ress is, and what the giant leaves. A dead man and a dead woman lie beside their lanterns at 11. The page is as long as it was.
- **Light.** The round room with the boards and the passage of the drowned have glowing weed now.
- **In this file:** the cover of every area, one table of figures, fixed levels, the water at every point, the branches with their five answers, what a climber can do, the joins, and where everybody ends.
- **The shower's edge** no longer uses a box that cuts the walking mesh. `moving-things.md` leaves that to a trial. It might have stopped the player too.

**What was answered and not changed.**

- Several rooms have no cover. The guide allows it: "No cover at all is a good answer when you chose it."
- The giant has two stages where the guide says that a major dungeon's boss has several. This is a Dark Souls level. The guide says of other dungeons that "many good fights do and some don't".
- The Keeper is met out of breath at the top of a climb. The guide allows "decide that they'll die of it and learn". There's a ledge to rest on at 14 m.

**What can't be met on paper.** Everything in the list of trials above, each with its plainer version.

**Eighth round: nothing that another dungeon has.** On 1 January 2027 the owner ruled that no dungeon may repeat another's things. Two readers had read the seventh version as well.

**What was replaced, and by what.**

- **Rotten boards over a hole** (Ninth Shaft's) at 4. Now the hole is open and thin stone spikes hang over the bag. A noise brings them down, so the player makes one on purpose from the doorway. It's the first place where making a noise is the answer. The flooded room and its three scholars stay, for whoever jumps in.
- **Pockets of air with a mark at each, and fish fought from dry stone** (Ninth Shaft's) on the fourth floor. Now there's air all the way. The fish hear a swimmer, except along the wall where the roof drips as loud as rain. The weed shows that wall. It's the level's own idea again. It teaches the player what the showers do in the last fight. Ninth Shaft's heavy armour walks on the bottom. Here it walks on a ledge with its head out, under the same drips.
- **The string of bones** in front of the chest at 3 (the same alarm as Ninth Shaft's tin cups). The chest has nothing on it now. The spider sits in the way and notices somebody creeping within two metres, which is the rule that the player needs for the centipedes at 11 and 23.
- **The splash** stays, because Ninth Shaft gives its own up. The digger with the pick at 22 stays too.

**What else changed.**

- The crocodile has a channel from its pool to the long tunnel, so it can swim to the quay. The plan checks the whole way.
- Ress's shelf is in the left wall, beside the drips, where it leaves the tunnel free.
- The build table says what keeps the three centipedes at the door, with a trial and a plainer version. It has a row for the body of every creature.
- At 16 the crocodile lies too deep in the dark to be shot. At 24 the weed lights it in a small hole, so there it can be.
- At 23 one centipede walks before the stair because people with lights always made for it.
- The south-west chain in the vault hangs clear of its shower. So does the south-east one.
- The one with the basket in the carving at 13 shows that the Orma went down for clay.
- The Keeper's words say why the dead matter. The dull stone and the cords can be climbed past. The page says so.
- The list of changes owed to the record has the six centipedes, the ridge, the niches and the quest tie. The Stormhold errand has its three cases.

**Ninth round: the same trick in two dungeons.** Two readers had read the eighth version. The guide now says what counts as the same (section 13): "What can't come back is what the player has to find out."

**What was replaced, and by what.**

- **The shaft with a good side and a side that breaks.** Fort Blackdoor's well asks the same thing. There's one wall now. It's a long climb in two goes, which the roar covers, with the Keeper at the top.
- **The gust that covered your feet.** Fort Blackdoor's hammer does that. The gust now only draws the roots back. The rags on the shelves deaden a run the whole time, so the timing at 26 is about the roots alone.
- **The giant that breaks through a clay wall.** Bled Root's worm breaks clay from beginning to end. Here the giant climbs out of the hole that the waterfall fell down. The Orma had let the river fall on its old way up, which is also why the drawing at 20 shows it asleep under the water. So the thing that hid you and the thing that it kept down are in the same place.
- **The dull stone among worn ones.** Ninth Shaft's feathers give a stone away by where nobody has trodden. This one rings when a drip lands on it. The player listens, as they do everywhere else here.
- **The clay plug over the pond.** Bled Root's ride ends by coming out through a bank of mud beside where you started. The tunnel of skins now ends at the hole in the roof that the first spiders hang beside. You drop into the first room as they did. If you crept past them they're still there, so the last thing that you do is to be heard, or to throw a rattle and not be.

**What else changed.**

- The rock leans out over the crocodile's hole. The crocodile keeps to it. "What a climber can do" has rows for the flooded tunnels, for 24 and for the hole in the roof.
- The spikes at 4 fall if somebody walks or runs under them, or opens the bag, or hits one. A noise elsewhere doesn't bring them down. Muffled boots don't help there.
- Ress never noticed what the drips do. The weed lights the crocodile at 24. The hole by the quay is named at 18. The spider of the low hall comes to the spikes too.
- From 21 on, the map shows the vaults as they are after the wheel: the water, the gate, the stones, no waterfall and no Keeper. The hole at 4 is drawn as a hole with water in it. The hum is one shape over the whole floor.

**What was answered and not changed.**

- **Following the last of the line** at 8 and 9. Fort Blackdoor follows a cook and a torch. It stays by the lead's call, as an ordinary part. What Gemin asks of the player is to see that the watch turns her lamp down for the dead.
- **The cords at 7.** A wire across a floor is one of the ordinary parts that section 13 names. The sign is different as well: here drops of water hang on the cord, while in Bled Root one string runs down to the wire.
- **The clay in front of the strongroom** at 30 still comes down when the giant falls. The player has nothing to work out there and can do nothing to hurry it. In Bled Root, bringing the worm to the clay is the trick.
- **A hole in the roof, and out by the first room.** Ninth Shaft also ends at a gate that you met at the start. The guide asks for a way out "to the outside or to the front door" (section 1). What isn't in another dungeon is who may be waiting there.

**Tenth round: two readers of the ninth version.** One row was short of a 10, "Making sense".

**What changed, and why.**

- **31.** What drops the spiders is now built. A high box under the hole wakes them for anybody who falls through it. A rattle that lands in the room sends the same signal. It has a row of its own with a plainer version.
- **Every lean** is a third of a right angle or more, as the guide's sections 1 and 10 ask. `make_plan.py` checks that the rock and the rooms have space for it, at 9, 18, 24 and 25.
- **The ledge at 18** was under water whenever the river ran, in the Orma's time too. So the gate, the ball, the ledge and the drips agree in every age. There's a table of them. It says what the spell did as well.
- **The giant's way up** is one edge of the hole, the east one beside the bars, on the page, in the plan, in the picture and here.
- **The pool's water** has somewhere to go. The plan has the crack.
- **The crocodile at 24** is held by the package that holds the centipedes at the splash.
- **The map from 21 to 31** takes what the wheel changed from one place in the page's file, in the plain view and in every picture. That's the water, the gate, the waterfall, the stones, the broken edge, the fallen ledge, the buried tunnel and the dead Keeper. 22 and 23 draw the diggers and the centipedes where the words put them. 30 draws the dead giant. 31 has a picture of the river in its old bed. A picture leaves out what lies more than 8 m outside it, such as the stones at 25, so that it isn't made too small to read.
- **Words on the map** stand clear of what they name on a phone. The clay wall is named as a clay wall from the vault.
- **The small ones:** the diggers jump their own cords, Vant is gone at 23 if the centipedes are dead, the tablet is on the list of changes owed to the record, Ress is called Ress at 17, and sentences that joined two things are split.

**What was answered and not changed.** The clay at 30 still falls as the giant dies. It stays by the lead's call.

**What can't be met on paper.** The trials above, each with its plainer version.

**After the round of 1 January 2027 on people, creatures and movements.** Same rooms, same fights, same order.

- **Everybody has a race and is a man or a woman.** The Orma are named as a people of Men.
- **The drowned scholars are bones in rags.** They had the body of a drowned Argonian, with a tail, but Argonians don't drown.
- **The crocodile isn't white.** The diggers have gold rings in place of moonstone, which is fine Dunmer work. The strip is bronze, as their wheel is, because our records have bronze here and no lead.
- **The giant** bites over the ledge without lifting or laying down its head, because its body has no such movement.
- **Nothing takes it for granted** that the player has a light or a bow.

**After two fresh readings of that version.** Same rooms, same fights, same order.

- **How the scholars drowned** is as our record has it: one flood, which drained away, and a second that caught them when they went back for their tablets. The strip was written between the two.
- **The Throw Noise spell and called creatures** have a table each under "The one new thing", and a row in the build table.
- **The giant can't be hurt** while it's up in the hall, and its going away has a row.
- **Vant** throws at anybody who carries a light into the hall. He can't see into the doorway. The page and the build table agree.
- **The spider by the chest (3)** and Ninth Shaft's old mother alit are both crept round close to the wall. There you pass the beast to reach a door that's too narrow for her. Here it's a lock on a chest, which you open from the side it can't notice. Each card says so.
- **Smaller.** Why the lift was built, what Vant and the Keeper eat, how the ball can float and still lift the gate, the tank's 40 seconds, the way on from the south drop, the crash that still brings the spiders, the weed's name, and a full count of models.

**After the last reading.** Eight faults, all cured.

- **At 21** the giant can't be hurt because it's caked in the hard clay that it broke through. The pool's water washes that off on the way back.
- **The showers** have a bowl to each chain, filled from the tank. They drown a rattle that breaks right under them.
- **The weed** grows in other wet places too, not in every one.
- **The water table** has a row for while the spell held the river back. Called creatures have rows for the traps and the diggers. The count of models has the carving, the drawing and the strip.

**Who has read this version.** Only the designer, since those cures.
