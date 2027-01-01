# Sunstone Spire

**Kind.** Small puzzle dungeon. **Where.** `sunken-ruin-30-m101`, the stepped pyramid on the sea bed off Yobesh. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** Eleven areas on six floors. 25 to 45 minutes the first time is an estimate, and nobody has played it. The page is [spire.js](../../pages/spire.js), the plan is [spire.js](spire.js), the section is [section.svg](section.svg), the proof that it can be finished is [plan.json](plan.json), and the comparison with the guide's example is [comparison.md](comparison.md).

**In a sentence.** A stone as bright as the sun hangs in the middle of a hollow pyramid, its light kills in two seconds, and you let it down from floor to floor and follow it.

**The rules, nearly all seen on the first floor.** The light kills anybody who stands in it for two seconds. Walls, pillars, standing stones and tall shields make shade. Bodies don't, whether the player's own, a lizard's or a dead one's. Nor does anything dropped. A bronze door with a clear eye is open while there's light on the eye, and one with a black eye while there isn't. Lizards go wherever the light is and sleep in it. In the dark they're stiff, and only then does a weapon get through their hide. The Sunfed is the one exception: it's so big that the dark only slows it. The page says so in "The last fight", and the player sees it at the first pull.

**Why the doors have eyes.** The people made them for safety. A black eye shuts a door that has light behind it, so nobody walked out into it. A clear eye shuts a door when the light has left, so the lizards couldn't wander after it. The third carving on the first stair shows the black one.

**From the lore.** The Root-Whisper Hist had its tribe build a pyramid to gather sunlight, and vakka stones are sun stones (`story/lore/topics/loading-facts.md`, 479 and 480). The top step, the posts, the basin of sap, the divers, the pearls, the chains, the dried wardens, the largest lizard and the staff are in the place record.

**What changes in the place record.** Four things, when this is built:

- It has five giant lizards, apart from the largest. This design has two to meet, the Sunfed, and a spare for the garden. The record's count comes down to three.
- It says that a door behind the altar opens on a dry stair, and that the top step is waist-deep. Both stay true, because the door is now in a low stone house on a plinth. Its floor is two metres above the sea, and steps lead up to it. Check that against the highest tide at Yobesh before it's built. The second door is in the same house.
- It has the staff on the lowest terrace. Here it's in the temple's room beside the sand.
- Its mirror shield is the last warden's tall shield. The one in the rack never leaves its two rooms.

## The areas

| Area | The player has to realise that… | What makes the shade | Who's there |
|---|---|---|---|
| 1 Top step and stair | Nothing. They hear of the place and see a burnt diver | The stair | Two divers, friendly |
| 2 High gallery | the shadow will move, and they have to be where it's going | Pillars | One stiff lizard |
| 3 The second chain's room | Nothing. They let the stone down for the first time, and the room goes dark | The walls | Nobody |
| 4 Warden's walk | the only safe place is right behind the guard, on the guard's way home | The warden's shield | The dead warden |
| 5 The two doors | the light that they're hiding from has to come in with them | A shield that they stand on the floor | Nobody |
| 6 The third chain's room | Nothing. The line of light climbs the wall and shows them the Sunfed as a hatchling | The walls | Nobody |
| 7 Sunken garden | the lizard stops where the dark catches it | None is needed | One lizard |
| 8 Wardens' cell | Nothing. They learn who the wardens were | No light here | Nobody |
| 9 Low gallery | the light is about to come in where they're standing | The wall of the room, then the floor | Nobody |
| 10 The sand | No new idea. They take a lizard's light away again, in a fight | Four standing stones | The Sunfed |
| 11 Temple's room and way out | Nothing. The reward | No light here | Nobody |

Areas 4, 5 and 7 can be played on the page in 3D. Its walking speed is 3.6 metres a second and the game's run is 5.3, so the rooms there are shorter.

## Where the stone hangs, and which doors are open

The stone hangs at 5, 14, 20 and 44 metres below the sea. At 5 it has two places: six metres north of the middle of the hollow, and the near end. It always goes back to the middle before it goes down. The floors are at 8, 18 and 22, 28, 36 and 52.

| Chain | Where it is | First pull | Pulled again | The door that it works |
|---|---|---|---|---|
| First | End of the high gallery | To the near end, in three seconds | It can't be. The old chain jams | Clear eye: open only with the stone at the near end |
| Second | The room behind that door | Down to 14 | Up to the near end | Black eye, lit through a slot: open once the stone has gone down |
| Third | The room behind the two doors | Down to 20 | Up to 14 | Black eye, lit through a slot. The stone sinks past the line to the eye, and its light climbs the far wall instead |
| Last | Over the south stone of the row on the sand, with an end on each side | To the west end, in two seconds | Back to the east end | None |
| Fourth | The low gallery's small room | Down to 44 | Up to 20 | Black eye in the gallery's floor: open once the stone is below the gallery |

- **If you don't pull it,** the door down stays shut. So nobody reaches a floor before its light does.
- **If you pull it twice,** you're where you started. The first chain can only be pulled once.
- **If you pull the first chain and run back to the stair,** you can still come back. With the stone at the near end, the longest stretch in the light between the stair and the open door is five metres, which is one second. It was six before the pull.
- **If you come back up,** it depends on the stone. At 14 or 20 there's light on the walk and nobody to follow southwards, so you can't get past the warden. With the stone at 44 every floor above is dark, and you can walk up to the second chain's room. That chain then brings the stone up and opens the last door. So nobody is ever shut in, and there's always a way on.
- **After the Sunfed dies** the stone stays at the bottom and the chains do nothing. The upper floors are dark. The door behind the altar that had no handle stays open once you've opened it, and that's the way in and out from then on.

The checker played all 167 states of this and found no fault. It also found that none of the eight acts can be left out: three chains on the way down and the first one, the warden's way home, the shield, the lizard on the slab, and the Sunfed.

| Where | What the line from the stone does |
|---|---|
| High gallery, stone at 5, floor at 8 | The pillars reach the ceiling, so each shadow runs right across the floor |
| High gallery after the stone goes down to 14 | A line past the edge of the floor is 2.7 m above the floor at the back wall, and 0.7 m at 1 m in. Anybody standing there is in the dark |
| Second and third chain, the slot | Its sill is half a metre up. The line to the eye in the floor crosses it between 0.8 and 1.3 m up. The map draws the slots a metre wide, because its squares are a metre |
| Third chain, stone two metres below the floor | Through the same slot, whose top is 1.4 m up, the line meets the far wall between 2.4 and 3.1 m up. That's over everybody's head, and it's where the carving is |
| Warden's walk, warden 18 m from the stone, 8 m up | Somebody 1.75 m tall is in the shade up to 2.5 m behind the shield |
| Warden's walk, warden 39 m from the stone, 8 m up | The same up to 5.5 m behind the shield |
| The two doors | The stone doesn't reach them. Their light is a chip of sun stone in a dish, 1.5 m up on the near wall |
| Garden, both lights, stone 8 m up | The line crosses the wall between 1.1 and 2.5 m up. The sill is half a metre up |
| Low gallery, stone 16 m up | The line over the edge of the ceiling falls four metres in, so the whole floor is lit |
| Low gallery, by the chain, stone 16 m up | The line to the floor there would cross the doorway 2.4 m up, and the doorway is 2.3 m. It's dark |
| Low gallery, stone level with it | The line crosses the doorway between 32.2 and 33.5 on the plan, and the doorway runs from 32 to 34. The chain is lit |
| Low gallery, stone 8 m below it | The line over the top of the 1.2 m wall is 1.8 m up where the floor begins and 4.3 m at the back. Everybody on the floor is in the dark |
| The sand, stone 8 m up, 9 m from the row | The stones are 6 m tall. The line over them is still 2 m up at the far wall, 18 m behind, so the floor there is dark. It's lit beside each end of the row, out to about 4.5 m |
| The sand, the arch | It's 12 m to the west of the row, so it's dark with the stone in the east. It would be lit with the stone in the west, but its jaws are shut by then |
| The sand, the slot with the glass | The wall is 4 m thick, the sill is 1.2 m up and the top is 2.3 m. A line from the stone that gets in under the top has dropped 1.6 m by the time it's through, so it lands on the sill. Nobody in the passage is ever lit |

**What would show in the game.** Each floor has its own lamp, and only the one for the height where the stone hangs is on. While the stone moves, a bright ball slides down the chain and one lamp goes off as the next comes on.

**Who can see what on the sand,** worked out with lines drawn on the plan, heights and all:

| From | The Sunfed asleep | The chain | The gate |
|---|---|---|---|
| The passage, at the slot with the glass | 93 to 100 per cent of its body, from most of the glass (not from its two ends) | No | No |
| The arch | None of it | Yes, from the front of the arch | Yes, from anywhere in it |
| The dark half of the sand | None of it, from any of the 1,783 dark spots that were tried | Yes | Yes |
| The high gallery | Yes, close to the edge between two shadows, so only as you run | No | No |

## The puzzles

**The first chain.** *Answer:* look where the last pillar's shadow will fall once the stone has moved, pull, and run there. That's 2.5 metres, and you're never in the light on the way if you go within a second of the pull. *Wrong tries:* stay where you are, and burn; pull first and then look for shade, which takes too long. **The lizard's job here** is to teach the rule about its hide. It lies stiff in front of the chain, so nearly everybody hits it, and the blade goes in. That's a right answer. Somebody who leaves it alone finds that a blade slides off it once it's awake. It bites whoever's in reach, crosses to the edge of the hollow in front of the stone, and goes to sleep there. That leaves two metres clear on the way to the door, so it never stands in it. Nobody sees a lizard stopped while it's walking. The garden's shutters are the first thing that can do that.

**The warden's walk.** *Answer:* step out, let them chase you back to your doorway, then follow close behind in the shade. As they get home the shade falls on the black eye at their post, the side door opens, and you slip out. *Wrong tries:* everything that leaves the eye in the light. A box on the floor of the walk makes them lower the shield as soon as anybody steps on it, seen or not, so creeping and being invisible don't help. The door is shut within half a second and stays shut while they hunt you, lie on the floor or get up. So dodging, felling, sprinting and the shout that throws you forwards (Whirlwind Sprint) all end at a shut door, and no distance has to be measured. *What draws the eye:* from the doorway you see them turn, lift the shield and walk off with the dark behind them.

**The two doors.** *Answer:* stand the shield off to one side, so that its shade covers the black eye and misses the doorway.

| Wrong idea | What happens |
|---|---|
| Carry it to the door | The shade shrinks as you leave the light, slips off the eye and the door drops. The shield can't go through the doorway in any case. It's too wide, and in our game a box there takes it off you and puts it back in the rack |
| Stand it near the light as soon as the door opens | The shade covers the whole wall, the doorway too, so the second eye is dark |
| Stand it in front of the doorway | The second eye is dark, or the first is lit |
| Stand it against the wall under the eye | The shield is 2.45 m tall and the eye is 3 m up, so the shade is too low. **This was the lead's answer, and it's changed:** with an eye low enough for that, any shield beside the wall worked, and nobody had to look at the shade |
| Put your own body, or something from your pack, in the way | The eye is too high for a body. What you drop makes no shade |
| Run without it | You burn before the first door |

There's no hole back to the rack room, because the shield can't go through and both doors stay open while it stands. So nobody can be on the wrong side of it.

**The garden.** *Answer:* shut the light that the lizard is in, go to the second lever, and shut the other light when its head comes to the slab. It slows down over about three steps and turns stiff on the slab, which holds the door open.

| Wrong idea | What happens |
|---|---|
| Wait by the door while it crosses | The door lifts slowly and drops fast. It's less than a third open when the lizard steps off |
| Stand on the slab | You aren't heavy enough, and it says so |
| Shut both lights at once | It goes stiff in its bed |
| Run to the second lever and pull at once | It stops short of the slab |
| Pull when the door begins to lift | It stops past the slab |
| Open the nearest light again | It wakes beside you and bites. Open the first light from the first lever, and it goes back to bed |

**If somebody kills it.** Awake, its hide turns weapons, so it can only be killed while it's stiff. On the slab, the body holds the door open, which is fair because the puzzle is already solved. The page says this behind the button, because it gives the answer away. Anywhere else, another one comes in by the gap behind the bed after a minute, out of sight.

**It's the same thing that the last fight needs.** A lizard on its way to the light slows down when the light goes. In the garden that decides where it stops. On the sand it decides when you can hurt it.

**The low gallery** costs a life instead of being cut. You pull the chain and watch what happens, which is what three chains have taught you to do, and the light comes in across the chain for three seconds. The pale shape of a person on the burnt wall behind the chain is the sign. It's hard to read beforehand and plain afterwards.

**Climbing and falling.** The stone is always somewhere in the hollow, and nothing in the hollow shades its sides. So one killing area fills the whole hollow, whatever the height of the stone, and a climber has two seconds. That's three metres at the mod's climbing speed, and no opening is closer than that to another. **Falls are fatal by the light and not by the fall.** A box lies across the hollow three metres below each gallery's edge, and whoever goes through it dies of the light at once. So it makes no difference that heavy armour or a shout can soften a fall. Standing on a pillar, on the low gallery's wall or on a stone on the sand puts you in the light. The bars at the hollow's end of the walk run from floor to ceiling.

**What was measured in the 3D rooms,** in the page's own code:

| Room | The answer | Wrong ideas | Random moves, 300 runs of three minutes each |
|---|---|---|---|
| Warden's walk | Wins in 26 seconds, following 0.9 to 2 m behind | Running, felling and running: lose. 540 ways of leading them out, waiting and running: none won. 1,394 other ways lost in the round before | No wins, 9.9 deaths a run |
| The two doors | Wins in 5 to 7 seconds | The shield was stood in 638 places: 172 opened the first door and 18 opened both. All 18 can be walked through. Putting it down when something first changes and then going straight on: 165 routes, none won. One won in the round before | No wins, 7.3 deaths a run. In a first set, whose random numbers repeated themselves, one path won after 115 seconds |
| The garden | Wins in 13 seconds at the quickest. The pull has to come between about 4.2 and 5.6 seconds after the first | Every wrong idea in the table: loses. Pulling the second lever over and over, at 29 different speeds: never opened it | No wins, 3.0 deaths a run. One win in the first set, after 54 seconds |

The one exception in the two doors is somebody who walks in zigzags from the left, and puts the shield down as the first door opens for the second time. They're standing in the right place by then.

## The enemies

The lizards are our own copies of the Megalania (21 in the enemy list) at half size, apart from the Sunfed. The warden is the Argonian skeleton (53) with a dried skin of our own, if we make one.

| Who and where | What the room asks | Their job in it | What answers them | Killed early, led away or never woken |
|---|---|---|---|---|
| First lizard, by the chain in the high gallery | Notice that it's stiff, and step into the coming shadow as you pull | Shows that lizards are stiff in the dark, can only be hurt then, and wake in the light. Without it nobody would know how to hurt the Sunfed | A blade before the pull, or leaving it alone after | Killed while stiff: the door still opens. Left alive: it sleeps at the edge, and the door shuts behind you when the stone goes down |
| The dead warden, on the walk | Find out what they're for | They carry the shade, and they chase you off it | Nothing. You need them | Killed: they get up where they fell after seven seconds. They won't leave the walk |
| The garden's lizard | Get something heavy to lie on the slab | It's the weight, and it stands in your way | The two levers | See "If somebody kills it" above |
| The Sunfed, on the sand | Take its light away, then stay in the moving dark | The last test, and the pin is on its collar | The chain and the stones | It can't be skipped, because the gate needs the pin |

**Nobody on purpose:** the foot of the stair, both chain rooms, the two doors, the cell, the low gallery, the room before the sand, the temple's room and the way out.

**Figures, all to be tried.** A lizard has 130 health and its bite does 39, apart from the garden's, which kills. The warden has 170 health, and three blows of the mace kill. They chase at about 2.8 metres a second and walk home at 1.1, which is the player's own walk. In the 3D room they walk home at 1.5, because the player there has only one speed.

## The Sunfed

It's about nine metres long and has 1,380 health. It doesn't heal. In the light it takes a quarter of the harm, and in the dark, once it has slowed, three times. The room is 36 by 27 metres. The hollow is in the middle of its roof, and the roof on each side of it is 14 metres up. The four stones stand edge to edge, and the row leaves a gap of 4.2 metres at each end. The Sunfed is 2.5 wide. Its name comes up over its health when the fight starts. Nothing in the building has it written down.

Its attacks are the Megalania's (`docs/research/dungeon-design/v2/skyrim-measured.md`, line 1330).

| Attack | In the file | What you see first | What answers it |
|---|---|---|---|
| Two bites, left and right | Attack1 and Attack2, 20 each | It growls and turns its head | Step back into the dark |
| A slash in front | AttackLeft2, 32 | It lifts a foot | Step to its side |
| A slash to either side | AttackLeft1 and AttackRight1, 32 each | It turns its shoulder to you | Stand behind the back leg |
| A short lunge | ForwardPowerShort, no blow in the file | It sinks down | Put a stone between you |
| A long lunge | ForwardPower, no blow in the file | It sinks down and draws back | The same |

That's six, with the two side slashes as one. Every blow is raised on our copy to the boss figures for this band. **The two lunges have no blow in the file,** so we set one on our copy, and that has to be tried. The plainer version is a running bite.

- **First half.** Your chain swaps the bright half and the dark half. The stone takes two seconds to slide, and you run four and a half metres round the south end of the row to the other face, where the other end of the chain hangs. You're in the light for less than a fifth of a second on the way if you run at once. The Sunfed goes after the light round the north end, fast at first and then slower and slower. Pull while it's far from the gap, and it's crawling in the dark for about six seconds. Pull while it's near, and it's through. It takes three or four crossings.
- **Second half.** At half health a script plays its growl and the chain falls. The stone swings by itself, about ten seconds each way. Now it hunts you. You stand in the moving dark, let it come in, hit it as it slows, and go before the light does.
- **When it dies** the stone rolls to the east end and stays there, so the gate is in the dark.

**Shooting from safety** was tried from everywhere on the plan.

| Where they stand | What stops it |
|---|---|
| In the passage, at the glass | The glass stops arrows and spells |
| In the arch or the room, before the fight | The stones hide all of it |
| In the arch, during the fight | The jaws shut as they step onto the sand, and open when it's dead |
| Deep in the dark half, before half health | It lies close against the far side of the stones, where no dark spot has a line to it. If it's hit and nobody's in the light with it, it goes back there. When it crosses, everybody can shoot it, which is what the chain is for |
| On top of a stone | They're in the light |
| Anywhere, after half health | It comes for them, and no spot stays dark for more than about ten seconds |

## The room script

1. **Top step,** 22 by 24, water to the waist. Altar, two divers. Steps up to a stone house on a plinth, with two doors.
2. **Foot of the stair,** 3 by 4. Carvings on the left as you go down. A burnt diver two steps out in the light. A rest.
3. **High gallery,** 24 and 29 metres long, four wide, five high. Eight pillars. Each run is about five metres, one second. The second diver lies between the last two shadows. The lizard is by the chain. Three seconds for the stone to slide.
4. **The second chain's room,** 6 by 4. Nine seconds of rattle, dark, and the door opens.
5. **The warden's walk,** 25 by 3, six high, with a side room at the south end. The side door is 19 metres along on the left. Its eye is in the floor three metres past it, just behind the warden's post. Steps behind the door climb four metres.
6. **The two doors.** Rack room 4 by 5, lit room 6 by 8, dark room 5 by 5, all four high. The chip is in a dish on the near wall, behind the opening from the rack room, so the rack is in the dark.
7. **The third chain's room,** 7 by 6, beside the hollow. Nine seconds of rattle, while the line of light goes from the eye across the floor and up the west wall to the carving.
8. **The garden,** 14 by 19, four high. Two lights, each four metres across, twelve metres apart. The slab is between them, 7.6 metres from the first. The second lever is two metres from the lizard's path.
9. **The cell,** 11 by 7. A bed, bowls, the painted wall, a dead warden.
10. **The low gallery.** A room 8 by 8 with the chain in its far corner. Ten seconds from the pull until the light comes in, three seconds of light, then dark. The walk is 27 by 4, with a wall 1.2 metres high.
11. **The room before the sand.** A passage 15 by 2 from the stair, with the slot and its glass four metres wide in the north wall. Then the room, 10 by 4, its arch, then **the sand.**
12. **The temple's room,** 9 by 7, then the stair up, about 90 seconds.

## The branches

| If the player… | Then |
|---|---|
| drinks the sap | The divers stop talking to them, and nothing else changes |
| attacks the divers | They fight back and can die. What they know is lost, and the way in is open all the same |
| falls into the hollow | The light kills them three metres down, on every floor |
| is killed or runs out of potions on the sand | They load the save from the room before it. Once the jaws have shut, the way out is past the Sunfed |
| goes back up | See "Where the stone hangs" |
| dies with the shield, or leaves it standing | It's where it was. At the doorway and at the rack room's stair it's taken off and put back in the rack |
| saves, loads or leaves halfway | The stone is at one of five places, each shutter is open or shut, and the shield is somewhere. Those are kept, and the lamps, shade and doors are set from them on loading. The warden starts from the post and the lizard from the biggest open light |
| comes back later | The Spire never resets. What's dead stays dead, apart from the warden on the walk |
| drops things on an eye or in the light | Nothing. Only the shields, the walls, the pillars and the stones make shade, and the page says so in the rules |
| brings a follower | They burn too, so they wait at the top step. This has to be tried |

## The story, and where you learn it

| What | Where |
|---|---|
| A Hist had the Root-Whisper build this, for the sun | The first carving on the stair |
| They moved the stone from floor to floor | The second carving, and every chain |
| It began to kill them, and the doors were made to shut it out | The third carving |
| The wardens stood in between | The fourth carving, and the walk |
| A warden's work was to stand in the light so that the door stayed open for others | The eye at the warden's post |
| They raised the lizards, and stayed to the last | The cell: bowls, painting, bed |
| The sea came over the roof while one was still there, leaning on a staff | The last picture in the cell |
| That one is the last warden | The temple's room, where they still lean on the staff. Nobody else is called that |
| The Sunfed was hand-raised | The carving in the third chain's room, and the same collar on it now |
| Why the dead warden still stands guard | The start of the painting in the cell: the wardens swear an oath to the temple's priest. Later some of them are bones and still standing. In our lore the old priests' attendants are among the dead who walk (`docs/design/ecology.md`, "The walking dead") |
| The divers' grandparents blocked the door, because people who went in didn't come out | The divers |
| The black bones on the walk are somebody from the people's own time | The bronze arm rings, which the people in the carvings wear too |
| Two divers went in yesterday | The top step, and the two bodies |

## How it's built in our game, and how sure

**Two new things, and no more.** The first is the light. One script knows where the stone hangs, and it works the burning, the shade, the eyes, the lizards and their hide. The second is the warden, who stops fighting and walks home. Everything else uses its plainer version from the start, and the last column says what we'd like instead if the trials go well.

**How the light is done, in the version that always works.** Fixed lamps switch on and off. The lit ground and the dark ground are our own flat pieces laid on the floor. The same flat areas say who burns, which eye is lit and where a lizard goes. A dark piece slides along with the warden, and another with the player's shield. What we'd like is one real lamp on each floor with real shadows. At most four lamps can throw shadows at once, and no more than six may reach one spot.

**Trials, in this order:** the warden walking home with somebody close behind, who stays calm until they're touched; a dark piece that slides with a walking warden; a lizard that slows, stops and wakes; the lunges with a blow of our own; what the script says against what you see at the edges. Before any of them, our own tools have to be able to link a chain or a lever to what it works in the same room, which they refuse today.

The files are [how things move](../../../../../docs/research/skyrim/moving-things.md) (M), [what's measured in Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md) (S), [the mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md) (C), [the creatures](../../../../../docs/research/dungeon-design/v2/enemies.md) (E) and [the blocks we've built](../../../../../docs/design/blocks.md) (B). "How sure" uses the guide's words.

| Thing | How, from the start | How sure, and the file | New | What we'd like instead |
|---|---|---|---|---|
| **The light:** it kills | Flat areas for each height, and one script that looks up the player, the lizards and summoned creatures four times a second | Made of known parts. C, 26 and 27: read which lamp is lit and never how bright a spot is | One script, flat pieces | Real shadows |
| The light: shade that moves with somebody | A flat dark piece moved by the same script | Part of the light. M, "How the game does it": a script moves a thing between markers | One piece | Real shadows |
| The light: the sun stone on its chains | A bright ball with no solid part, moved between markers. Lamps change over as it goes | Part of the light. M, section 2, and Sirenroot's stones in section 3 | One model | The same |
| The light: the line that climbs the wall by the third chain | Four flat bright pieces, from the floor to the carving, switched in turn | Part of the light | Flat pieces | One lamp that moves |
| The light: the last fight's swing | Seven places for the stone, each with its own flat areas | Part of the light | Flat pieces | One lamp that moves |
| The light: a lizard that slows and stops | A strong slow, then its thinking turned off. A frozen creature may let people walk through it, and no room here minds | Part of the light. Trial | None | The same |
| The light: a lizard that leaves a fight for the light, and the Sunfed going back to lie by the stones | Its routine is swapped, and its fight stopped | Part of the light. B, the fight that ends, for the stopping. Trial, for a beast | None | The same |
| The light: hide that turns weapons | One perk of ours, switched by the script. A quarter of the harm for the Sunfed in the light, and three times once it has slowed | Part of the light. Trial | One perk | The same |
| **The warden's walk home** | A script ends the fight, makes them blind to the player on the way home, and watches for somebody within touching distance. Then they hunt again | Made of known parts. Nobody has tried whether a creature stays calm, so it's the first trial. Plainer: they don't fight. The box on the floor still lowers the shield, and they walk down to the doorway and back and hurt whoever they touch. So the door is shut from the moment you step out until they're home with you behind them, and it still has to be solved | One script | The same |
| The warden lowers the shield when you step out | A box over the whole floor of the walk. It doesn't ask whether they've noticed you | Skyrim does it. S, `TrapTriggerBox`, for the box | None | The same |
| The warden hunts inside the walk only | The same script turns them home when you've left the box | Part of the warden | None | The same |
| The warden gets up | They fall, and after seven seconds the script raises them with full health | Part of the warden. Plainer: they kneel for seven seconds and can't be hurt | None | The same |
| The warden's shield | A worn piece, upright in front of them. Its shade goes off while they hunt | Part of the warden. Trial, for how it looks | One worn shield | Held up to the light, and lowered |
| Eye doors, and the jaws of the arch | Gates with two states, worked by a signal. The jaws shut once, from a box on the sand, and open when the Sunfed dies | Skyrim does it. S, "portcullis" in section 2: 1,035 of them indoors | An eye, clear and black. An arch with jaws | The same |
| A door that drops | It only shuts. Nothing that moves in Skyrim hurts by itself (S, section 2) | Skyrim does it | None | It hurts whoever's under it, as in the 3D rooms |
| Chains, levers and shutters | Skyrim's pull chains and levers. The first chain works once | Skyrim does it. S, section 2: 202 chains and 192 levers indoors. Our tool change comes first (M, section 2) | None | The same |
| The player's tall shield | Worn while it's carried. It's put into one of seven sockets in the floor that all look alike, and two of them are right. A box at the doorway and one at the rack room's stair take it off and put it back in the rack | Part of the light. Trial | One shield | It stands anywhere on the floor, as in the 3D room |
| Falls into the hollow | A box across it, three metres below each edge. The light script ends whoever goes in, and it asks no armour, perk or shout | Part of the light. Trial, with a perk and a shout that soften falls | None | The same |
| The slab | The script opens the door when the lizard is on it | Part of the light | One slab | The same |
| Lizards curled up asleep | The sabre cat's sleeping pose. The Megalania has the sabre cat's body (S, line 1330) | Skyrim does it, for the sabre cat. Trial, for this body. Plainer: a smaller lizard, lying flat with its eyes shut | None | The same |
| The spare lizard | It waits out of sight and is let in | Skyrim does it. S, the ambushes | None | The same |
| The Sunfed's first and second half | At half health a growl, a sound, and the chain is swapped for a broken one | Skyrim does it. M, section 8 | A broken chain | The chain falls |
| The Sunfed seen before the fight | A still pane with a solid body, in a slot in the wall. The passage and the sand are one indoor place | Our own still model. Trial, for the view through it | One pane | The same |
| The collar and its pin | The Sunfed wears the collar. The pin is in its body when it dies | Made of known parts. Plainer: the collar is a still piece on the sleeping Sunfed, and it's gone when it wakes | One collar, one pin | The same |
| The last warden, leaning on the staff | A still figure, with the staff as a thing beside it that you take | Our own still model | One figure | The same |
| The divers' bodies | Gone from the gallery once the Sunfed is dead and the player is away, and laid on the top step. Nobody is seen to carry them | Skyrim does it. B, a set that changes together | None | The same |
| Followers wait at the top step | A script tells them to wait at the door | Trial. Plainer: they come, and can't be hurt by the light | None | The same |
| The large lizard seen from the top gallery | The whole Spire is one indoor place, and the drop is 44 metres | Trial. Plainer: a haze, with the lizard's shape in it | None | The same |
| Yellow windows in the sea at night | Glowing panes on the outside, switched when the stone has gone down | Skyrim does it. B, a set that changes together | Panes | The same |
| The panes on the way out | Yellow glass that you can't see through | Our own still model. We haven't made one yet | The same panes | The same |
| Carvings and paintings | Held Argonian pieces where they fit | Our own pictures | See below | The same |
| The staff | A held staff with its own fire spell | Skyrim does it | None | Our own spell |

**What has to be made:** the stone, its chain and its broken chain, the chip in its dish, the eye (clear and black), the flat pieces, two shields, the slab, the panes, the arch and its jaws, the collar and pin, the last warden's figure, the dried skin and the plant beds. Seven pictures: four carvings on the stair, the carving by the third chain, the painted wall, and the pale shape by the fourth chain. Five scripts: the light and shade, the stone and its lamps, the warden, the shield, the Sunfed. That's a lot for a small dungeon, and nearly all of it is the light.

**Who else could use it.** The lit and dark floor pieces with their script suit Fort Blackdoor's lanterns. Levers and chains, the gates with two states, the creature that's let in out of sight and the guard who calms down and goes home are needed by nearly every dungeon.

## Review, 1 January 2027

| What was wrong | What changed |
|---|---|
| The page gave the warden, the two doors and the garden away | "The best moment" is now the building going dark. The head of the page, the stops, the picture of the garden and the 3D help say only what's seen at first and what the first wrong tries do |
| "Anything solid makes shade" wasn't true | The rule says what makes shade, and that bodies and dropped things don't |
| "Nothing is added later" wasn't true | The sentence is gone, and the Sunfed's difference is stated in "The last fight" |
| The first chain showed the garden's answer | It can be pulled once. The lizard is met stiff, and killing it there is a right answer. Measured: nobody is stuck after one pull |
| Nobody could see the Sunfed before the fight | A slot with thick glass in the passage. The arch shows the row, the chain and the gate |
| Somebody could shoot it from safety | The glass, the jaws of the arch, stones that stand edge to edge, and a bed close behind them. See "Shooting from safety" |
| The sand's chain was in the light for every second pull | It hangs over the last stone, with an end on each side |
| The two chain rooms were the same | At the third chain the light climbs the wall to a carving of the Sunfed as a hatchling |
| Nothing made the warden lower the shield for somebody unseen | A box on the floor of the walk. The plainer version has to be solved too |
| Falls depended on fall damage | The light kills, three metres down |
| The build table didn't use the guide's words or say where anything was found | Made again, with two new things and the plainer version of the rest |
| The map had the warden walking up and down | They stand at their post |
| The slots were drawn wrong and the garden's hollow was the darkest thing on its floor | The first slot runs on a slant with the light, and the hollow is bright |
| The start rooms in 3D seemed to have another piece of the sun stone in them | The lamps are small flames in a pan |
| Small things | The reason about the sap, the oath in the cell, slide times, the stairs' carving, the wall that doesn't shade you, and the divers, who are carried out while you're away |

**What was left, and why.**

- The 3D warden walks home at 1.5 metres a second, because the page's walking speed is shared by every puzzle there.
- In the 3D rooms a dropping door kills whoever's under it, and the shield stands anywhere. In our game the door only shuts, and the shield starts with sockets.
- The low gallery still catches only somebody who stays to watch. That's its sign and its lesson, and the guide lets a trap be fair to somebody who walks away.
- The staff isn't seen before the end, except in the last picture in the cell. The temple's room is behind a gate, so there's nowhere to show it from.
- Somebody who reads the whole page can guess the garden from the Sunfed's stop, which has to say that it slows down in the dark.
- Nobody has played the 3D rooms by hand on a phone. The pictures were looked at in both sizes, and the answers were played by script.
