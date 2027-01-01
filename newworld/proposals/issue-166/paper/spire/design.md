# Sunstone Spire

**Kind.** Small puzzle dungeon. **Where.** `sunken-ruin-30-m101`, the stepped pyramid on the sea bed off Yobesh. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** Eleven areas on six floors. 25 to 45 minutes the first time is an estimate. It hasn't been played by you or by any agents. The page is [pages/spire.js](../../pages/spire.js), the plan is [spire.js](spire.js), the section is [section.svg](section.svg), the proof that it can be finished is [plan.json](plan.json), and the comparison with the guide's example is [comparison.md](comparison.md).

**In a sentence.** You let a stone as bright as the sun down through a hollow pyramid, floor by floor, and follow it while its light kills anybody who stands in it for two seconds.

**What everything is called.** The page, the plan, the 3D rooms and this file use the same names. The chains are the gallery chain, the thick chain, the chain beyond the two doors, the chain by the burnt wall and the chain over the last stone. The bronze door at the end of the high gallery is the gallery door. The garden has the lever near the stair and the lever near the slab, with the light near the stair and the light near the door. The warden on the walk is the dead warden. The one in the temple's room is the last warden.

**The seven answers** (guide section 13).

1. *What will somebody tell a friend?* "There's a stone as bright as the sun hanging inside this pyramid. Its light kills you. You have to haul it down on a chain and follow it. At one point I got past a dead guard by walking home behind them in the shadow of their shield."
2. *The best moment.* You've just run from shadow to shadow along the high gallery. Then you pull the thick chain. The stone rattles away down the hollow. The room goes dark. A door opens on a black stair with light at the bottom of it.
3. *What it looks like from the door, and its one colour.* A drowned pyramid with yellow light in its windows. Inside, one hard white light throws every shadow black and sharp-edged.
4. *What it sounds like, and where that stops.* The walls tick and creak with the heat the whole way down. That stops in the room before the sand, where you hear something large breathing.
5. *Who's in it, and what they want.* Two divers on the top step want their friends back. The dead warden wants everybody out of the light. The lizards want the light. So does the Sunfed.
6. *The prize. Would you walk back for it?* The last warden's staff, which shoots fire, and their tall shield, which is one of the two in the pyramid. The other never leaves its two rooms. A mage would come back for the staff, and a fighter for the shield.
7. *What the player does here that they don't do anywhere else.* They choose where a killing light falls. In the last fight the choice is taken away from them halfway through.

**Where this stands in the lore.**

| What | Whose it is |
|---|---|
| The Root-Whisper Hist willed its tribe to build a xanmeer that collects sunlight, called Vakka-Bok | The Elder Scrolls' own (`story/lore/topics/loading-facts.md`, 479). That one is in Murkmire, so it isn't this one |
| Some tribes were told by their Hist to worship the sun or collect its power | The Elder Scrolls' own (the same file, 723) |
| Vakka stones are sun stones. Raw magicka from the sun was stored in them | The Elder Scrolls' own (the same file, 480) |
| A pyramid of the same kind off Yobesh, with the top step, the posts, the basin of sap, the divers, the pearls, the chains, the dried wardens, the largest lizard and the staff | Our own record of this place, `sunken-ruin-30-m101` |
| One stone that's huge, the doors with eyes, the warden who stands guard after death, and lizards that live on the magic in the light | New in this design |

The page used to say that the Root-Whisper built this pyramid. The lore gives them another one, so the page now says "an Argonian tribe".

**The rules.** The light kills anybody who stands in it for two seconds. Walls, pillars, standing stones and tall shields throw a safe shade. Bodies don't, whether the player's own, a lizard's or a dead one's. Nor does anything dropped. A bronze door with a clear eye is open while there's light on the eye. One with a black eye is open while the eye is in the dark. Lizards go wherever the light is and sleep in it. In the dark they're stiff. That's when a weapon gets through their hide. The Sunfed is different: it's so big that the dark slows it and never makes it stiff. In the light its hide turns most of a blow. In the dark, once it has slowed, a blow goes deep. Nearly all of this is seen on the first floor. The page says that the biggest lizard is too big to go stiff. What that does for you is learnt in the fight.

**What the lizards live on.** Magic from the sun, which gets out of the stone in its light. So they go to the light. That's how they've lived for a thousand years with nobody to feed them. Each clay bowl in the wardens' cell has a chip of sun stone in it with tooth marks, which is how the player can find it out.

**Why the doors have eyes.** The people made them for safety. A black eye shuts a door that has light behind it, so nobody walked out into it. A clear eye shuts a door when the light has left, so the lizards couldn't wander after it. The third carving on the first stair shows a door with a black eye.

**What changes in the place record.** Four things, when this is built:

- It has five giant lizards, apart from the largest. This design has two to meet, the Sunfed, and a spare for the garden. The record's count comes down to three.
- It says that a door behind the altar opens on a dry stair and that the top step is waist-deep. Both stay true, because the door is in a low stone house on a plinth. Its floor is two metres above the sea. Steps lead up to it. Check that against the highest tide at Yobesh before it's built. The second door is in the same house.
- It has the staff on the lowest terrace. Here it's in the temple's room beside the sand.
- Its mirror shield is the last warden's tall shield. The one in the rack never leaves its two rooms.

## What was studied, and what was dropped

An earlier version of this dungeon looked at 24 ways of using one light, each with its source. The whole list is in git, in section 11 of `newworld/proposals/issue-166/paper/puzzle/design.md` at commit fab77f253. This is what became of it here.

| Variant | Where it's from | Here |
|---|---|---|
| The light is the danger. You go from shade to shade | Twilight Sepulcher in Skyrim ([measured](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), line 301) | The high gallery |
| You move the light and never the thing that it falls on | Our [mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md), number 27, turned round | The chains |
| Walk in a big enemy's shadow | A design note by a small developer. The earlier version dropped it, because the enemy would have to be harmless | The warden's walk. This enemy isn't harmless. They're calm on the way home and no longer |
| One thing that blocks the light and has two jobs | The Talos Principle | The two doors. The shield covers you. Then it has to shade an eye and leave a doorway lit |
| Light that opens the way and shuts it | The sun switches of the Spirit Temple in Ocarina of Time | The clear eyes and the black ones |
| Light turns an enemy to stone. The stone is a weight | The Earth Temple in The Wind Waker ([enemies in puzzles](../../../../../docs/research/dungeon-design/v2/enemies-in-puzzles.md), line 101). The earlier version dropped it, because it rested on real physics | The garden, turned round: the dark does it. A script stops the lizard, so no physics is needed |
| Take the enemy's light away and it changes | Jalhalla in the same temple, turned round | The Sunfed |

**Dropped:** chains of mirrors, because Skyrim has no beam that bounces. Two eyes lit at once from one source, because it came out as the same room again. Discs with holes that must line up, because it's about waiting. Harm in pulses, because it turns "where do I stand?" into "when do I go?". Light that grows by itself over minutes, because players of V Rising say that it takes the game out of their hands. A beam carried from stand to stand, because the player only follows it. Sun blocks that vanish in light, because they'd make the eyes pointless.

**What players disliked elsewhere.** Too many alike puzzles in The Talos Principle, so each idea here is used in one room. Time limits on puzzles that need thought, so in all three 3D rooms the player can stand in the dark and look for as long as they like.

## The areas

| Area | The player has to realise that… | What makes the shade | Who's there |
|---|---|---|---|
| 1 Top step and first stair | Nothing. They hear of the place and see a burnt diver | The stair | Two divers, friendly |
| 2 High gallery | they must wait for the door where the shadow is going to be | Pillars | One stiff lizard |
| 3 The thick chain's room | Nothing. They let the stone down for the first time. The room goes dark | The walls | Nobody |
| 4 Warden's walk | the only safe place is right behind the guard, on the guard's way home | The warden's shield | The dead warden |
| 5 The two doors | the light that they're hiding from has to come in with them | A shield that they stand on the floor | Nobody |
| 6 The room beyond the two doors | Nothing. The line of light climbs the wall and shows them the Sunfed as a hatchling | The walls | Nobody |
| 7 Sunken garden | the lizard stops where the dark catches it | None is needed | One lizard |
| 8 Wardens' cell | Nothing. They learn who the wardens were | No light here | Nobody |
| 9 Low gallery | the light is about to come in where they're standing | The wall of the room, then the floor | Nobody |
| 10 The sand | No new idea. They take a lizard's light away again, in a fight | Four standing stones | The Sunfed |
| 11 Temple's room and way out | Nothing. The reward | No light here | Nobody |

What each is like to be in. Sizes are in metres.

| | Size | Height | Shape | Way through | Light | Surroundings | What's done there |
|---|---|---|---|---|---|---|---|
| 1 | 22 by 24, then a stair | Open sky, then 3 | A square terrace in the sea, then a narrow stair | Wade, climb out, go down | Daylight, then none but a glow from below | Sea, carved posts, an altar. Hot carved walls | Talk and look at four carvings |
| 2 | 24 and 28 long, 4 wide | 5 | An L with one side open to the hollow | Run from pillar to pillar | White glare with eight black shadows | Bare stone, a drop of 44 | Run, pull a chain, then get back to where the last shadow is going |
| 3 | 6 by 4 | 4 | A small box | In at one side, out at another | One thin slanting line, then dark | A chain as thick as a leg, an eye in the floor | Pull and listen |
| 4 | 25 by 3, with a dark room of 12 by 3 along it | 6, and 4 in the dark room | A long straight hall with the light at its far end | Out on the walk, back, and out again behind the warden. Leave by the side | Glare down the whole length, shade behind one shield | Scorched walls, bronze rails, a burnt skeleton | Lure, wait, then walk close behind somebody |
| 5 | 4 by 5, 6 by 8 and 5 by 5 | 4 | Three rooms in a line, dark, bright, dark | Straight through both doors | A chip in a dish, low on the near wall | A rack, a lit floor, two eyes | Carry a shield and choose where to stand it |
| 6 | 7 by 6 | 4 | Nearly square, one side to the hollow | In at the south, out at the north | One line, which crosses the floor and climbs the wall | A carving high on the wall | Pull and watch the line move |
| 7 | 14 by 19 | 4 | A long low room | Along its length, in the dark beside two pools of light | Two pools of light, each 4 across, in a dim room | Dead plant beds, a pale slab, bronze rods along the ceiling | Work two shutters and lead a beast |
| 8 | 11 by 7 | 3.5 | A plain room | Past the painting and down | Dark. The player brings a light | A bed, bowls, a painted wall, somebody dead | Sleep, look, save |
| 9 | 8 by 8, then 27 by 4 | 4 | A dark room, then a long gallery behind a low wall | Pull in the room, then walk the gallery in the dark | From high above, then straight in at the door for three seconds, then none | A burnt wall with a pale shape, seated dead | Pull and get out of the way |
| 10 | 36 by 27 | 14 | One great hall, cut in two by a row of stones | In by an arch on one side, out by a gate on the other | One half bright, one half dark. They change places | Sand, standing stones, the hollow overhead | Fight |
| 11 | 9 by 7, then a stair | 5, then 3 | A small room, then a long winding climb | Up, for about a minute and a half | Dim yellow through thick panes | A figure on its feet, a chest | Take the prize and go home |

Areas 4, 5 and 7 can be played on the page in 3D. Its walking speed is 3.6 metres a second and the game's run is 5.3, so the rooms there are shorter.

## Where the stone hangs, and which doors are open

The stone hangs at 5, 14, 20 and 44 metres below the sea. At 5 it has two places: six metres north of the middle of the hollow, and the near end. It always goes back to the middle before it goes down. The floors are at 8, 18 and 22, 28, 36 and 52.

| Chain | Where it is | First pull | Pulled again | The door that it works |
|---|---|---|---|---|
| The gallery chain | End of the high gallery | To the near end, in three seconds | It can't be. It jams | The gallery door, clear eye: open only with the stone at the near end. It starts to rise when the stone arrives and takes two and a half seconds |
| The thick chain | The room behind the gallery door | Down to 14 | Up to the near end | Black eye, lit through a slot: open once the stone has gone down |
| The chain beyond the two doors | The room behind them | Down to 20 | Up to 14 | Black eye, lit through a slot. The stone sinks past the line to the eye. Its light climbs the far wall instead |
| The chain over the last stone | Over the south stone of the row on the sand, with an end on each side | To the west end, in two seconds | Back to the east end | None |
| The chain by the burnt wall | The dark room beside the low gallery | Down to 44 | Up to 20 | Black eye in the gallery's floor: open once the stone is below the gallery |

- **If you don't pull it,** the door down stays shut. So nobody reaches a floor before its light does.
- **If you pull it twice,** you're where you started. The gallery chain can only be pulled once.
- **If you pull the gallery chain and run back to the stair,** you can still come back. With the stone at the near end, the longest stretch in the light between the stair and the open door is five metres, which is one second. It was six before the pull.
- **If you come back up,** it depends on the stone. At 14 or 20 there's light on the walk and nobody to follow southwards, so you can't get past the warden. With the stone at 44 every floor above is dark. You can walk up to the thick chain. Pulling it brings the stone up to the near end, which lights the eye in its socket again. The gallery door takes its two and a half seconds to rise. You wait behind it beside the thick chain, where no light reaches. The line through the slot falls on the black eye, nearly three metres away. What comes in by the gallery door stops in the first metre or so of its passage. A lizard that was left alive wakes at the edge of the hollow, two metres from the way through, and has its light where it lies. Then you run back along the gallery, with never more than about a second in the light. The gallery chain is still jammed, which makes no difference, because the thick chain has done its work. So nobody is ever shut in. There's always a way on.
- **After the Sunfed dies** the stone stays at the bottom and the chains do nothing. The upper floors are dark. The door behind the altar that had no handle stays open once you've opened it. That's the way in and out from then on.

The checker played all 167 states of this and found no fault. It also found that none of the eight acts can be left out: the gallery chain, the three that let the stone down, the warden's way home, the shield, the lizard on the slab, and the Sunfed.

In the plan file, the 12 by 3 box is the dark room beside the walk. The 3 by 4 box is the small room behind the side door. They had names that were easy to mix up, so they've been given these.

| Where | What the line from the stone does |
|---|---|
| High gallery, stone at 5, floor at 8 | The pillars reach the ceiling, so each shadow runs right across the floor |
| High gallery after the stone goes down to 14 | A line past the edge of the floor is 2.7 m above the floor at the back wall, and 0.7 m at 1 m in. Anybody standing there is in the dark |
| The thick chain and the chain beyond the two doors, the slot | Its sill is half a metre up. The line to the eye in the floor crosses it between 0.8 and 1.3 m up. The map draws the slots a metre wide, because its squares are a metre |
| The chain beyond the two doors, stone two metres below the floor | Through the same slot, whose top is 1.4 m up, the line meets the far wall between 2.4 and 3.1 m up. That's over everybody's head. It's where the carving is |
| Warden's walk, warden 18 m from the stone, 8 m up | Somebody 1.75 m tall is in the shade up to 2.5 m behind the shield |
| Warden's walk, warden 39 m from the stone, 8 m up | The same up to 5.5 m behind the shield |
| The two doors | The stone doesn't reach them. Their light is a chip of sun stone in a dish, 1.5 m up on the near wall |
| Garden, both lights, stone 8 m up | The line crosses the wall between 1.1 and 2.5 m up. The sill is half a metre up |
| Low gallery, stone 16 m up | The line over the edge of the ceiling falls four metres in, so the whole floor is lit |
| Low gallery, by the chain, stone 16 m up | The line to the floor there would cross the doorway 2.4 m up. The doorway is 2.3 m. It's dark |
| Low gallery, stone level with it | The line crosses the doorway between 32.2 and 33.5 on the plan. The doorway runs from 32 to 34. The chain is lit |
| Low gallery, stone 8 m below it | The line over the top of the 1.2 m wall is 1.8 m up where the floor begins and 4.3 m at the back. Everybody on the floor is in the dark |
| The sand, stone 8 m up, 9 m from the row | The stones are 6 m tall. The line over them is still 2 m up at the far wall, 18 m behind, so the floor there is dark. It's lit beside each end of the row, out to about 4.5 m |
| The sand, the arch | It's 12 m to the west of the row, so it's dark with the stone in the east. It would be lit with the stone in the west, but the bars across it are down by then |
| The sand, the slot with the glass | The wall is 4 m thick, the sill is 1.2 m up and the top is 2.3 m. A line from the stone that gets in under the top has dropped 1.6 m by the time it's through, so it lands on the sill. Nobody in the passage is ever lit |

**What would show in the game.** Each floor has its own lamp. Only the one for the height where the stone hangs is on. While the stone moves, a bright ball slides down the chain and one lamp goes off as the next comes on.

**Who can see what on the sand,** worked out with lines drawn on the plan, heights and all:

| From | The Sunfed asleep | The chain | The gate |
|---|---|---|---|
| The passage, at the slot with the glass | 93 to 100 per cent of its body, from most of the glass (not from its two ends) | No | No |
| The arch | None of it | Yes, from the front of the arch | Yes, from anywhere in it |
| The dark half of the sand | None of it, from any of the 1,783 dark spots that were tried | Yes | Yes |
| The high gallery | Yes, close to the edge between two shadows, so only as you run | No | No |

## The puzzles

**The gallery chain.** *The player has to realise that* they must wait for the door where the shadow is going to be. *Answer:* before you pull the chain, work out where the last pillar's shadow will fall, three metres back along the gallery. Pull, run there at once and wait until the door is up.

| Wrong idea | What happens |
|---|---|
| Pull and walk out | You're in the light before the stone has stopped. The door isn't up until five and a half seconds after the pull. You burn in front of it |
| Pull and stay in the dark where you are | The shadow slides off you within three seconds. You burn two seconds later |
| Pull, look round for the nearest shadow, then run | You have about a second and a half to look. After that there isn't time to get there from every spot |

- *Why the door is slow:* it's the heaviest door in the pyramid. It shuts off the whole gallery.
- *Where the eye is:* in the wall over the door, at the bottom of a slanting socket that points at the near end of the hollow. Light from the middle, where the stone hangs at first, comes in 24 degrees off that line and stops on the socket's side. So the eye is dark until the stone arrives.
- *How it's proved:* [gallery.js](gallery.js) reads the plan, slides the stone and tries every spot in reach of the chain, a tenth of a metre apart. Its results are in the table of measurements below.
- *What draws the eye:* standing at the chain and looking back along the gallery, you see every pillar's shadow pointing straight away from the stone. You've just run through all of them. The chain is at the near end of the hollow. So is the door with its eye.
- *How far climbing gets them:* nowhere. A pillar's top is in the ceiling. Its sides are in the light except for the one that you can stand behind anyway.
- *The lizard's job* is to teach the rule about its hide. It lies stiff in front of the chain, so nearly everybody hits it. The blade goes in. That's a right answer. Somebody who leaves it alone finds that a blade slides off it once it's awake. It bites whoever's in reach, crosses to the edge of the hollow and goes to sleep there. That leaves two metres clear on the way to the door. It can't bite until about a second after the light reaches it, by which time somebody who knows the answer has gone past it.

**The warden's walk.** *The player has to realise that* the safe place on the walk is right behind the guard. *Answer:* step out so that they come for you, then go back into the dark room. When they turn round and carry the shield home, walk close behind them in its shade and slip out by the side door as it opens.

- *What goes wrong on the way:* somebody who drops back burns. Somebody who touches the warden is hunted again, with the shield down and the door shut. They go back into the dark room and the warden turns for home once more.
- *Wrong tries:* everything that leaves the eye in the light. A box on the floor of the walk makes them lower the shield as soon as anybody steps on it, seen or not, so creeping and being invisible don't help. The side door is barred the moment the eye is lit and stays so while they hunt you, lie on the floor or get up. So dodging, felling, sprinting and the shout that throws you forwards (Whirlwind Sprint) all end at a shut door.
- *What draws the eye:* from the dark room you look through a long opening with bronze rails across it and see the post, the warden, the shield and the black eye, before you step onto the walk. The shade lies across the eye and a strip of bronze runs from the eye to the open door. When the warden leaves the post, all three change at once. When they come home with the shield up, the same shade slides along the floor behind them, past the opening that you're standing at.
- *How far climbing gets them:* the walls of the walk are lit from end to end. A climber has two seconds, which is three metres of wall. The rails are too close together to squeeze through. The bars at the hollow's end run from floor to ceiling.

**The two doors.** *The player has to realise that* the light they're hiding from has to come in with them. *Answer:* stand the shield off to one side, so that its shade covers the black eye and misses the doorway. Light goes in through the first door and opens the second.

| Wrong idea | What happens |
|---|---|
| Carry it to the door | The shade shrinks as you leave the light, slips off the eye and the door drops. The shield can't go through the doorway in any case. It's too wide. In our game a box there takes it off you and puts it back in the rack |
| Stand it near the light as soon as the door opens | The shade covers the whole wall, the doorway too, so the clear eye is dark |
| Stand it in front of the doorway | The clear eye is dark, or the black one is lit |
| Stand it against the wall under the black eye | The shield is 2.45 m tall and the eye is 3 m up, so the shade is too low |
| Put your own body, or something from your pack, in the way | The eye is too high for a body. What you drop makes no shade |
| Run without it | The door is shut when you get there, a second and a half later. You burn before you can get back |

- *What draws the eye:* the black eye has a white glint in it, high on the far wall. You can see it from the opening beside the rack. As you walk in with the shield, a huge black shape with a hard edge moves across that wall. When the edge passes the eye, the glint goes out and the door grinds up. When the edge moves on, the glint comes back and the door drops. So the thing to watch is the edge. Through the open door you can see a strip of light on the floor of the dark room, and the clear eye at the end of it.
- *How far climbing gets them:* nowhere. The walls go up to the ceiling. A climber beside the eye is in the light and throws no shade on it.

There's no hole back to the rack room, because the shield can't go through and both doors stay open while it stands. So nobody can be on the wrong side of it.

**The garden.** *The player has to realise that* the lizard stops where the dark catches it. *Answer:* shut the light that the lizard is in, so that it sets off for the other one, then go to the lever near the slab. Shut the other light when its head comes to the slab, so that the dark catches it there.

It slows down over about three steps and turns stiff on the slab. The door opens once it has stopped there.

| Wrong idea | What happens |
|---|---|
| Wait by the door while it crosses | The slab sinks under its feet and comes back up. The door doesn't move |
| Stand on the slab | You aren't heavy enough. It says so |
| Shut both lights at once | It goes stiff in its bed |
| Run to the lever near the slab and pull at once | It stops short of the slab |
| Pull after its head has passed the slab | It stops beyond the slab |
| Open the light near the door again from the lever near the slab | It wakes beside you and bites |

- *How to try again:* use the lever near the stair to open that light again. The lizard goes back to bed there. Then open the light near the door too. Everything stands as it did at the start. If you forget the second part and shut the light near the stair again, the lizard goes stiff in its bed, because there's no other light to go to. Nothing is lost. You can still open both.
- *What draws the eye:* from the lever near the slab, the lizard walks past about two metres away. When the last light goes, its brown hide turns grey as it slows. You see it stop halfway through a step. The pale slab sinks a little when it walks over it. The strip of bronze runs from the slab straight to the door.
- *How far climbing gets them:* the walls go up to the ceiling. The two openings that the light comes in by lead out into the hollow, where the light kills. Standing on a plant bed gets them out of the lizard's way and no further. The door stays shut in every case.

**If somebody kills it.** Awake, its hide turns weapons, so it can only be killed while it's stiff. On the slab, the body weighs the door open, which is fair because the puzzle is already solved. Anywhere else, another one comes in by the gap behind the bed after a minute, out of sight.

**It's the same thing that the last fight needs.** A lizard on its way to the light slows down when the light goes. In the garden that decides where it stops. On the sand it decides when you can hurt it.

**The low gallery.** You pull the chain and watch what happens, as the other chains have taught you to do. The light comes in across the chain for three seconds. The pale shape of a person on the burnt wall behind the chain is the sign. It's hard to read beforehand and plain afterwards. *Answer:* pull and go straight back to the foot of the stair. *How far climbing gets them:* up the walls of the same dark room, which is no better than standing at the foot of the stair.

**Climbing and falling.** The stone is always somewhere in the hollow. Nothing in the hollow shades its sides. So one killing area fills the whole hollow, whatever the height of the stone. A climber has two seconds. That's three metres at the mod's climbing speed. No opening is closer than that to another. **The light kills somebody who falls, before they land.** A box lies across the hollow three metres below each gallery's edge. Whoever goes through it dies of the light at once. So it makes no difference that heavy armour or a shout can soften a fall. Standing on a pillar, on the low gallery's wall or on a stone on the sand puts you in the light. The bars at the hollow's end of the walk run from floor to ceiling.

**What was measured in the 3D rooms,** in the page's own code, on this version:

| Room | The answer | Wrong ideas | Random moves, 300 runs of three minutes each |
|---|---|---|---|
| The gallery chain, on the plan at the game's own paces (`node gallery.js`) | Works from every spot in reach of the chain, with the lizard dead or alive, if you set off within 1.35 seconds of the pull. It's at most 4.2 metres to the new shade | Pulling and going to the door, from 448 spots, at a walk, the 3D rooms' pace, a run and a sprint, with pauses of up to six seconds: 44,800 tries, none got out. The program also tried every path at any pace up to a sprint. No path that stays out of the new shade reaches the open door alive | |
| Warden's walk | Wins. 15 seconds from the moment the warden turns for home, and no more than 0.9 seconds of light in one go | Running, and felling and running: lose. 540 ways of leading them out, waiting and running: none won | No wins, 7.1 deaths a run |
| The two doors | Wins in 5 seconds | The shield was stood in 638 places: 172 opened the first door and 18 opened both. All 18 can be walked through. Putting it down when something first changes and then going straight on: 165 routes, none won | 2 wins, after 71 and 84 seconds, and 7.0 deaths a run. Before the carrier stopped burning there were none |
| The garden | Wins. The second pull has to come between about 4.2 and 5.6 seconds after the first | Every wrong idea in the table: loses. Pulling the lever near the slab over and over, at 29 different speeds: never opened it | No wins, 3.0 deaths a run |
| The garden, after a pull that came too early or too late | Wins at the next try, by "How to try again" above. Six different misses, from 1.7 seconds too early to 1.8 too late, and no deaths | Opening the light near the door while beside the lizard: it bites | |

## The enemies

The lizards are our own copies of the Megalania (21 in the enemy list) at half size, apart from the Sunfed. The warden is the Argonian skeleton (53) with a dried skin of our own, if we make one.

| Who and where | What the room asks of you | Their job in it | What answers them | Killed early, led away or never woken |
|---|---|---|---|---|
| The first lizard, by the gallery chain | Notice that it's stiff. Deal with it before you pull | Shows that lizards are stiff in the dark, can only be hurt then, and wake in the light. Without it nobody would know how to hurt the Sunfed | A blade before the pull, or leaving it alone after | Killed while stiff: the door still opens. Left alive: it sleeps at the edge. The door shuts behind you when the stone goes down |
| The dead warden, on the walk | Find out what they're for | They carry the shade. They chase you off it | Nothing. You need them | Killed: they get up where they fell after seven seconds. They won't leave the walk |
| The garden's lizard | Get something heavy to lie on the slab | It's the weight. It stands in your way | The two levers | See "If somebody kills it" above |
| The Sunfed, on the sand | Take its light away, then stay in the moving dark | The last test. The pin is on its collar | The chain and the stones | It can't be skipped, because the gate needs the pin |

**If you run straight at them.** At the game's run of 5.3 metres a second and its sprint of 7.1, on the plan:

| Who | The run | What happens |
|---|---|---|
| The first lizard | It lies in the same shade as you, two steps away | The blade goes in. This is the one time that running in is right |
| The dead warden | 21 metres from the doorway, all of it lit | You burn after about 11. So they have to come to you, which takes them seven seconds. You can beat them in the dark with about six blows. They get up again. The door was shut the whole time |
| The garden's lizard | Under a second from the lever | It's in the light, so the blade slides off. One bite kills |
| The Sunfed | 19 metres from the arch round the south end of the row, 3.6 seconds or 2.7 at a sprint. The last 5 metres are lit | You arrive with about one second of light left. A sword does 7 of its 1,380 health, it wakes. Running back is another second in the light. So you burn, or you pull the chain's other end, which hangs on your way. That's the fight's answer |

**Nobody on purpose:** the foot of the stair, both chain rooms, the two doors, the cell, the low gallery, the room before the sand, the temple's room and the way out. "Leave it empty when the room is the machine, when the thinking takes a lot of moves, when the trap is the opponent, or when they need to breathe" (guide, section 9). The two doors are the machine. In the low gallery the trap is the opponent. The others are for breathing.

**Figures, all to be tried.** A lizard has 170 health and its bite takes 39, apart from the garden's, which kills. The warden has 170 health. Three blows of the mace kill. They chase at about 2.8 metres a second and walk home at 1.1, which is the player's own walk. In the 3D room they walk home at 1.5, because the player there has one speed.

## The Sunfed

It's about nine metres long and has 1,380 health. It doesn't heal. In the light it takes a quarter of the harm, and in the dark, once it has slowed, three times. The room is 36 by 27 metres. The hollow is in the middle of its roof. The roof on each side of it is 14 metres up. The four stones stand edge to edge. The row leaves a gap of 4.2 metres at each end. The Sunfed is 2.5 wide. Its name comes up over its health when the fight starts. It isn't written anywhere in the building.

Its attacks are the Megalania's (`docs/research/dungeon-design/v2/skyrim-measured.md`, line 1330).

| Attack | In the file | What you see first | What answers it | What you get for it |
|---|---|---|---|---|
| Two bites, left and right | Attack1 and Attack2, 20 each | It growls and turns its head | Step back into the dark | It has followed you out of the light. It slows. The next blow counts three times |
| A slash in front | AttackLeft2, 32 | It lifts a foot | Step to its side | A second and a half at its flank, for one blow |
| A slash to either side | AttackLeft1 and AttackRight1, 32 each | It turns its shoulder to you | Stand behind the back leg | The same. Nothing of its set reaches behind it, so one more blow if you stay there |
| A short lunge | ForwardPowerShort, no blow in the file | It sinks down | Put a stone between you | It stops against the stone. Two blows while it draws back |
| A long lunge | ForwardPower, no blow in the file | It sinks down and draws back | The same | The same. Or it has come right through into the dark. It's slow for as long as the dark lasts |

That's six, with the two side slashes as one. Every blow is raised on our copy to the boss figure for this band, which takes 65 from somebody in armour. The second and a half is ours and has to be tried. **The two lunges have no blow in the file,** so we set one on our copy. That has to be tried too. The plainer version is a running bite.

**How many openings it needs.** The blows are the band's own: 29 for a sword, 67 for an arrow and 60 for a fire spell ([danger](../../../../../docs/design/danger.md)). In the dark they count three times. Each half is 690 health.

| | Blows for each half | In one crossing, or one swing | So each half takes |
|---|---|---|---|
| Sword | 8 | Two. It crawls for six seconds. It takes one to reach it | Four |
| Bow | 4 | One | Four |
| Fire spells | 4 | One | Four |

- **First half.** Your chain swaps the bright half and the dark half. The stone takes two seconds to slide. You run four and a half metres round the south end of the row to the other face, where the other end of the chain hangs. You're in the light for less than a fifth of a second on the way if you run at once. The Sunfed goes after the light round the north end, fast at first and then slower and slower. If you pull while it's far from the gap, it's crawling in the dark for about six seconds. If you pull while it's near, it's through. It takes about four crossings.
- **Second half.** At half health a script plays its growl and the chain falls. The stone swings by itself, about ten seconds each way. Now it hunts you. You stand in the moving dark, let it come in, hit it as it slows, then go before the light does.
- **When it dies** the stone rolls to the east end and stays there, so the gate is in the dark.

**Shooting from safety** was tried from everywhere on the plan.

| Where they stand | What stops it |
|---|---|
| In the passage, at the glass | The glass stops arrows and spells |
| In the arch or the room, before the fight | The stones hide all of it |
| In the arch, during the fight | Bronze bars drop across the arch as they step onto the sand and rise when it's dead |
| Deep in the dark half, before half health | It lies close against the far side of the stones, where no dark spot has a line to it. If it's hit and nobody's in the light with it, it goes back there. When it crosses, everybody can shoot it, which is what the chain is for |
| On top of a stone | They're in the light |
| Anywhere, after half health | It comes for them. No spot stays dark for more than about ten seconds |

## The room script

1. **Top step,** 22 by 24, water to the waist. Altar, two divers. Steps up to a stone house on a plinth, with two doors.
2. **Foot of the stair,** 3 by 4. Carvings on the left as you go down. A burnt diver two steps out in the light. A rest.
3. **The high gallery,** 24 and 28 metres long, four wide, five high. Eight pillars. Each run is about five metres, one second. The second diver lies between the last two shadows. The lizard is curled up two metres from the chain. Three seconds for the stone to slide, then two and a half for the door to rise.
4. **The thick chain's room,** 6 by 4, four high. Nine seconds of rattle, dark. The door opens.
5. **The warden's walk,** 25 by 3, six high. A dark room runs beside it for twelve of those metres, three wide, with a doorway onto the walk at its near end and a long opening with rails across it further along. The side door is 19 metres along on the left. A small room of 3 by 4 is behind it. The eye is in the floor three metres past the door, just behind the warden's post. From the small room, steps climb four metres.
6. **The two doors.** Rack room 4 by 5, lit room 6 by 8, dark room 5 by 5, all four high. The chip is in a dish on the near wall, behind the opening from the rack room, so the rack is in the dark.
7. **The room beyond the two doors,** 7 by 6, four high, beside the hollow. Nine seconds of rattle, while the line of light goes from the eye across the floor and up the west wall to the carving.
8. **The garden,** 14 by 19, four high. Two lights, each four metres across, twelve metres apart. The slab is between them, 7.6 metres from the one near the stair. The lever near the slab is two metres from the lizard's path.
9. **The cell,** 11 by 7, three and a half high. A bed, bowls, the painted wall, a dead warden.
10. **The low gallery.** A dark room 8 by 8 with the chain in its far corner, four high. Ten seconds from the pull until the light comes in, three seconds of light, then dark. The gallery is 27 by 4, with a wall 1.2 metres high.
11. **The room before the sand.** A passage 15 by 2 from the stair, with the slot and its glass four metres wide in the north wall. Then the room, 10 by 4, its arch, then **the sand.**
12. **The temple's room,** 9 by 7, five high, then the stair up, about 90 seconds.

## From one place to the next

What changes as the player goes from each place to the next, how somebody dies there the first time, and what somebody who knows does.

| Into | What they've just done and how they arrive | What they see first. Who sees them | The way back | How a first-time player dies, or why it's a rest | What somebody who knows does |
|---|---|---|---|---|---|
| The first stair, from the top step | They wade to the steps and climb out of the water, so they're on dry stone before they reach the door. Full health | A dark stair with a glow at the bottom. The divers watch them go in and do nothing | Open the whole time | A rest. The light starts two steps beyond the last stair | Goes down |
| The high gallery, from the stair | On foot, from dark into glare | A burnt diver, then the row of shadows. Nobody sees them | The stair, by the same shadows | Stops in the open, or looks over the edge for too long | Runs shadow to shadow. Takes the potions from the second diver |
| The end of the gallery | From the last shadow but one, at a run | The stiff lizard, the chain and the shut door. The lizard is asleep | As above | Pulls and walks to the door, or stays put | Kills the lizard, pulls, runs three metres back and waits |
| The thick chain's room | Four metres at a run through the light, out of the last pillar's shade. Less than a second. The room is dark, so they can stop | The thin line of light and the eye. Nobody | The gallery, until the thick chain is pulled. After that the gallery door is shut until it's pulled again | A rest | Pulls |
| The dark room by the walk | Down a dark stair, not hurt | The long opening and the warden's post. The warden doesn't come until somebody steps out | Up to the thick chain, which puts everything back | Steps out and runs for the side door | Steps out, steps back, waits, follows |
| The two doors | Through a side door with the glare behind them, then up dark steps. They may be hurt by the mace | The rack, with the bright room beyond it. Nobody. The warden doesn't leave the walk | Down to the side door. The warden is home, so it's open. The walk beyond it is lit | Runs for the far door without the shield. It's shut | Takes the shield, stands it off to one side and walks round the lit strip |
| The room beyond the two doors | Out of the dark room on foot, having left the shield standing | The line of light and the eye. Nobody | Both doors stay open while the shield stands | A rest | Pulls and looks up at the carving |
| The garden | Down dark steps, with the stone now level with the next floor | Two pools of light, with a lizard asleep in the nearer. It can't see them in the dark and wouldn't leave the light | Up to the last chain | Stands beside the lizard when a light comes back, or walks into it | Two levers, about five seconds apart |
| The cell | Past the stiff lizard and through the door it holds open | The painted wall. Nobody | The lizard stays on the slab until a light is opened | A rest, with a bed | Sleeps |
| The low gallery | Down dark steps, rested | The burnt wall and the chain. Nobody | Up to the cell | Pulls and watches | Pulls and goes back to the stair |
| The room before the sand | Along the gallery in the dark, then down. Nothing has hurt them if they weren't at the chain | The Sunfed through the glass. It's asleep. Nothing they do behind the glass wakes it | Up, and out by the thick chain | A rest. They can save | Drinks, saves, goes in |
| The sand | Out of the arch into the dark half | The row of stones, the chain and the gate. The Sunfed is asleep behind the stones | The bars drop. There's no way back until it's dead | Stays where they are after a pull, or hits it in the light | Pulls when it's far from the gap |
| The temple's room and the way out | After the fight, perhaps badly hurt. The sand by the gate is dark | The last warden on their feet, and the chest. Nobody attacks | The bars have lifted, so the sand is open | A rest | Takes the staff, the shield and what's in the chest, then climbs for a minute and a half and comes out on the steps by the altar |

## The branches

| If the player… | Then |
|---|---|
| drinks the sap | The divers stop talking to them. Nothing else changes |
| attacks the divers | They fight back and can die. What they know is lost. The way in is open all the same. With nobody left to carry them out, the two burnt divers stay where they fell |
| falls into the hollow | The light kills them three metres down, on every floor |
| is killed or runs out of potions on the sand | They load the save from the room before it. Once the bars have dropped, the way out is past the Sunfed |
| goes back up | They can leave once the stone is at the very bottom, and not before. See "If you come back up" |
| dies with the shield, or leaves it standing | It's where it was. At the doorway and at the rack room's stair it's taken off and put back in the rack |
| saves, loads or leaves halfway | What can differ is which of its five places the stone is at, which shutters are open and where the shield stands. Those are kept. The lamps, shade and doors are set from them on loading. The warden starts from the post and the lizard from the biggest open light |
| comes back later | The Spire never resets. What's dead stays dead, apart from the warden on the walk |
| drops things on an eye or in the light | Nothing. Only the shields, the walls, the pillars and the stones make shade. The page says so in the rules |
| brings a follower | They burn too, so they wait at the top step. This has to be tried |

## The story, and where you learn it

| What | Where |
|---|---|
| A Hist had its tribe build this, for the sun | The first carving on the stair |
| They moved the stone from floor to floor | The second carving, and every chain |
| It began to kill them. The doors were made to shut it out | The third carving |
| The wardens stood in between | The fourth carving, and the walk |
| A warden at that post shaded the eye, so the door stayed open for everybody else | The eye, the strip and the side door |
| They raised the lizards and stayed to the last | The cell: bowls, painting, bed |
| The sea came over the roof while one was still there, leaning on a staff | The last picture in the cell |
| That one is the last warden | The temple's room, where they still lean on the staff. Nobody else is called that |
| The Sunfed was hand-raised | The carving beyond the two doors, and the same collar on it now |
| Why the dead warden still stands guard | The start of the painting in the cell: the wardens swear an oath to the temple's priest. Later some of them are bones and still standing. In our lore the old priests' attendants are among the dead who walk (`docs/design/ecology.md`, "The walking dead") |
| The divers' grandparents blocked the door, because people who went in didn't come out | The divers |
| The black bones on the walk are somebody from the people's own time | The bronze arm rings, which the people in the carvings wear too |
| Two divers went in yesterday | The top step, and the two bodies |

## How it's built in our game, and how sure

**Two new things, and no more.** The first is the light. One script knows where the stone hangs. It works the burning, the shade, the eyes, the lizards and their hide. The second is the warden, who stops fighting and walks home. Everything else uses its plainer version from the start. The last column says what we'd like instead if the trials go well.

**How the light is done, in the version that always works.** Fixed lamps switch on and off. The lit ground and the dark ground are our own flat pieces laid on the floor. The same flat areas say who burns, which eye is lit and where a lizard goes. A dark piece slides along with the warden, and another with the player's shield. What we'd like is one real lamp on each floor with real shadows. At most four lamps can throw shadows at once. No more than six may reach one spot.

**Trials, in this order:** the warden walking home with somebody close behind, who stays calm until they're touched; a dark piece that slides with a walking warden; a lizard that slows, stops and wakes; the lunges with a blow of our own; what the script says against what you see at the edges. Before any of them, our own tools have to be able to link a chain or a lever to what it works in the same room, which they refuse today.

The files are [how things move](../../../../../docs/research/skyrim/moving-things.md) (M), [what's measured in Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md) (S), [the mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md) (C), [the creatures](../../../../../docs/research/dungeon-design/v2/enemies.md) (E) and [the blocks we've built](../../../../../docs/design/blocks.md) (B). "How sure" uses the guide's words.

| Thing | How, from the start | How sure, and the file | New | What we'd like instead |
|---|---|---|---|---|
| **The light:** it kills | Flat areas for each height, and one script that looks up the player, the lizards and summoned creatures four times a second | Made of known parts. C, 26 and 27: read which lamp is lit and never how bright a spot is | One script, flat pieces | Real shadows |
| The light: shade that moves with somebody | A flat dark piece moved by the same script | Part of the light. M, "How the game does it": a script moves a thing between markers | One piece | Real shadows |
| The light: the sun stone on its chains | A bright ball with no solid part, moved between markers. Lamps change over as it goes | Part of the light. M, section 2, and Sirenroot's stones in section 3 | One model | The same |
| The light: the line that climbs the wall beyond the two doors | Four flat bright pieces, from the floor to the carving, switched in turn | Part of the light | Flat pieces | One lamp that moves |
| The light: the last fight's swing | Seven places for the stone, each with its own flat areas | Part of the light | Flat pieces | One lamp that moves |
| The light: a lizard that slows and stops | A strong slow, then its thinking turned off. A frozen creature may let people walk through it. No room here minds | Part of the light. Trial | None | The same |
| The light: a lizard that leaves a fight for the light, and the Sunfed going back to lie by the stones | Its routine is swapped. Its fight is stopped | Part of the light. B, the fight that ends, for the stopping. Trial, for a beast | None | The same |
| The garden's lizard bites, though its fight is stopped | A box moves with its head. The light script asks whether the player is in it. If so it plays the bite. The script ends the player. It does the same to whoever's near when a light comes back | Part of the light. Trial, for the bite played on order. Plainer: the script ends the player with the lizard's growl and no bite | None | The same |
| The light: hide that turns weapons | One perk of ours, switched by the script. A quarter of the harm for the Sunfed in the light, and three times once it has slowed | Part of the light. Trial | One perk | The same |
| **The warden's walk home** | A script ends the fight, makes them blind to the player on the way home, and watches for somebody within touching distance. Then they hunt again | Made of known parts. Whether a creature stays calm hasn't been tried, so it's the first trial. Plainer: they don't fight. The box on the floor still lowers the shield. They walk down to the doorway and back and hurt whoever they touch. So the door is shut from the moment you step out until they're home with you behind them. It still has to be solved | One script | The same |
| The warden lowers the shield when you step out | A box over the whole floor of the walk. It doesn't ask whether they've noticed you | Skyrim does it. S, `TrapTriggerBox`, for the box | None | The same |
| The warden hunts inside the walk only | The same script turns them home when you've left the box | Part of the warden | None | The same |
| The warden gets up | They fall. After seven seconds the script raises them with full health | Part of the warden. Plainer: they kneel for seven seconds and can't be hurt | None | The same |
| The warden's shield | A worn piece, upright in front of them. Its shade goes off while they hunt | Part of the warden. Trial, for how it looks | One worn shield | Held up to the light, and lowered |
| Eye doors | Gates with two states, worked by a signal from the light script. How long such a gate takes to shut hasn't been measured, so nothing rests on it: an unseen solid stands in the doorway from the moment the door is to shut until the gate is up again. At the gallery door the script leaves it there for two and a half seconds after the eye is lit | Skyrim does it. S, section 2: an Argonian gate (`default2stateactivator`, `XanmeerPortcullisLarge01`), and 343 working gates indoors. M, line 69: the gate's own script switches a linked solid. Trial, for the time and for how the solid feels. Plainer: the unseen solid alone decides. The gate follows as fast as it can | An eye, clear and black | A gate that shuts within half a second |
| The bars of the arch | The same kind of gate. A box on the sand drops them once. When the Sunfed dies, its own script sends the gate the signal to rise | Skyrim does the gate. Our scripts already run a list of effects when somebody dies (`papyrus/ARG_AliasEffects.psc`, line 72). Trial, for the two together. Plainer: the bars stay down. The way out is past the temple's room | An arch with bars | The same |
| A door that drops | It only shuts. Nothing that moves in Skyrim hurts by itself (S, section 2) | Skyrim does it | None | It hurts whoever's under it, as in the 3D rooms |
| Chains and levers | Skyrim's pull chains and levers. The gallery chain works once | Skyrim does it. S, section 2: 202 chains and 192 levers indoors. Our tool change comes first (M, section 2) | None | The same |
| The garden's two shutters | We looked for a held one. The ones in our lists are Whiterun's window shutters (`wrshuttersingle01` and its kind), which are Nordic and too small. So each is a flat bronze leaf of ours with no solid part, slid between two markers in front of its opening by a script. The light script switches the lit pieces when the leaf gets there | Skyrim does it. M, line 67: a block that slides between two markers and back (`dunPinewatch2stateMover.psc`). Plainer: the leaf is there or it isn't, switched with a grinding sound | One bronze leaf, used twice | The same |
| The player's tall shield | **Taking it up:** the player presses the use button on the standing shield. It goes into the pack and onto the arm. The standing copy is switched off. **Letting go:** they drop it from the pack, as they would any shield. Our script for a thing that changes hands notices it only when it reaches the player (`OnContainerChanged`, `papyrus/ARG_AliasEffects.psc`, lines 78 and 79). It needs a second branch, for when it leaves them. The script takes the dropped shield away and moves the standing copy to just in front of the player, facing them, with the `MoveTo` that we already use (`papyrus/ARG_Effects.psc`, lines 274 and 318). From the place and height of the chip, the shield and each eye, it works out the edges of the shade and who's in it. Whoever has the shield on their arm is never burnt. The shade is shown by flat pieces on the floor and wall, switched in steps | Part of the light. Trial, for the drop, the sum and the look. Plainer: pressing use on the floor of the lit room stands the shield there, by an unseen plate in each of its 48 squares. The player still has to choose the place. By the 3D room's own sum, two of the 48 squares are right | One shield | One press lets go of it. The dark slides smoothly |
| Falls into the hollow | A box across it, three metres below each edge. The light script ends whoever goes in. It asks no armour, perk or shout | Part of the light. Trial, with a perk and a shout that soften falls | None | The same |
| The slab | The script opens the door once the lizard on it has stopped, which is when its thinking has been turned off. A lizard that walks over it makes it sink a little. The door stays shut | Part of the light. Plainer: the slab doesn't sink | One slab | The same |
| Lizards curled up asleep | The sabre cat's sleeping pose. The Megalania has the sabre cat's body (S, line 1330) | Skyrim does it, for the sabre cat. Trial, for this body. Plainer: a smaller lizard, lying flat with its eyes shut | None | The same |
| The spare lizard | It waits out of sight and is let in | Skyrim does it. S, the ambushes | None | The same |
| The Sunfed's first and second half | At half health there's a growl and a sound. The chain is swapped for a broken one | Skyrim does it. M, section 8 | A broken chain | The chain falls |
| The Sunfed seen before the fight | A still pane with a solid body, in a slot in the wall. The passage and the sand are one indoor place | Our own still model. Trial, for the view through it | One pane | The same. Plainer, if the view doesn't read: a panel painted with the Sunfed asleep, lit from behind |
| The collar and its pin | The Sunfed wears the collar. The pin is in its body when it dies | Made of known parts. Plainer: the collar is a still piece on the sleeping Sunfed. It's gone when it wakes | One collar, one pin | The same |
| The last warden, leaning on the staff | A still figure, with the staff as a thing beside it that you take | Our own still model | One figure | The same |
| The divers' bodies | Once the Sunfed is dead, a diver on the top step is alive and the player is away, they're gone from the gallery and laid on the top step. Nobody is seen to carry them | Skyrim does it. B, a set that changes together | None | The same |
| Followers wait at the top step | A script tells them to wait at the door | Trial. Plainer: they come and can't be hurt by the light | None | The same |
| The large lizard seen from the top gallery | The whole Spire is one indoor place. The drop is 44 metres | Trial. Plainer: a haze, with the lizard's shape in it | None | The same |
| Yellow windows in the sea at night | Glowing panes on the outside, switched when the stone has gone down | Skyrim does it. B, a set that changes together | Panes | The same |
| The panes on the way out | Yellow glass that you can't see through | Our own still model. We haven't made one yet | The same panes | The same |
| Carvings and paintings | Held Argonian pieces where they fit | Our own pictures | See below | The same |
| The staff | A held staff with its own fire spell | Skyrim does it | None | Our own spell |

**What has to be made:** the stone, its chain and its broken chain, the chip in its dish, the eye (clear and black), the gallery door's slanting socket, the flat pieces, two shields, the slab, the garden's shutter, the panes, the arch and its bars, the collar and pin, the last warden's figure, the dried skin and the plant beds. Seven pictures: four carvings on the stair, the carving beyond the two doors, the painted wall, and the pale shape on the burnt wall. Five scripts: the light and shade, the stone and its lamps, the warden, the shield, the Sunfed. That's a lot for a small dungeon. Nearly all of it is the light.

**Who else could use it.** The lit and dark floor pieces with their script suit Fort Blackdoor's lanterns. Levers and chains, the gates with two states, the creature that's let in out of sight and the guard who calms down and goes home are needed by nearly every dungeon.

## The reviews

**Rounds 1 to 5, up to 1 January 2027.** What they changed, for whoever wonders why something is as it is:

| What was wrong | What it is now |
|---|---|
| The gallery chain could be pulled over and over. A lizard could be seen to stop in the gallery, which gave the garden away | It can be pulled once. The lizard there is met stiff |
| The Sunfed couldn't be seen before the fight. Could then be shot from safety | The slot with the thick glass. The bars, the row of stones set edge to edge, and the bed close behind them |
| The chain on the sand was in the light for every second pull | It hangs over the last stone, with an end on each side |
| The two chain rooms were the same | Beyond the two doors the light climbs the wall to a carving |
| A warden who didn't see you kept the shield up | The box on the floor of the walk |
| Falls depended on damage from the fall | The light kills, three metres down |
| The warden's post couldn't be seen from the dark | The dark room with its long opening |
| The shield had seven sockets in the floor, two of them right, so trying them all worked | It can stand anywhere |
| The garden door lifted while the lizard walked over the slab | It opens once the lizard has stopped |

**Round 6.** The fifth reading found the design file behind the page and the page hard to follow in places. The rooms and the three 3D puzzles are as they were. What changed:

| What was short | What was done |
|---|---|
| Two stops told the answer | The gallery chain and the low gallery now have theirs behind the button. So does the fight. The pictures and labels beside them no longer show where to stand |
| "The second chain", "the last door to the top" | Every chain, door and lever has one name, listed at the top of this file |
| The build row opened the garden door for a walking lizard | The row, the wrong ideas and the code agree |
| The printed answer for a failed try in the garden left out half of it | Both printed answers now say to open both lights. It was played after six different misses. Each time the next try won |
| No sizes, shapes or ways through in one place | The second table of areas |
| No eye line or climbing for the two doors, the garden and the gallery | Added to each puzzle |
| No run straight at the enemies, and nothing gained for answering an attack | The table of runs, the column in the attacks, and the count of openings |
| The seven answers disagreed with the page | Written again |
| Two lines quoted from the guide that aren't in it | Taken out |
| The eye doors rested on a gate that shuts in half a second, which hasn't been measured. No press was named for the shield. Nothing made the garden's lizard bite | The unseen solid in the doorway, the press, and a row for the bite |
| The tribe was given the name of one that built another pyramid | The name is gone. See "Where this stands in the lore" |
| The lizards had 130 health here and 170 on the plan | 170, which is what the band gives an ordinary enemy |

**Round 7.** The sixth reading gave nine rows a 10 and two a 9. What changed:

| What was short | What was done |
|---|---|
| Somebody who pulled the gallery chain and walked out lived, with about 1.3 seconds to spare | The last pillar stands two metres further from the door, so the new shade is away from the chain. The gallery's end wall is level with the hollow's edge, because the old corner beside the door stayed dark. The door takes two and a half seconds to rise. The other two pillars on that side were moved to even out the runs |
| The plan let light onto the door before the pull | The eye is at the bottom of a socket that points at the near end |
| "You burn before you reach the far wall" wasn't true at the game's run | The page and this file say what happens: the door is shut when you get there. You burn on the way back. Every other "you burn before" was worked out again and stands: the side door of the walk is 19 metres from the doorway, 2.7 seconds at a sprint |
| The page said that nothing you drop makes shade. The shield does | It says "nothing else that you drop" |
| The page hinted at the biggest lizard | It says what's different: it's too big to go stiff |
| No joins and no line for how each room kills | "From one place to the next" |
| The shutters had no piece. The drop of the shield was said to be noticed already | A row of their own. A new branch for the script |

**Round 8.** The walk of the sixth version gave eight rows a 10 and three a 9, with six small faults. What changed:

| What was short | What was done |
|---|---|
| The page said that the thick chain brings the stone "back up" and didn't say where to | It comes back to the near end and opens the gallery door. Both places say so. "If you come back up" now follows the light through the small room behind the door and back along the gallery |
| The chain beyond the two doors was used before it was mentioned | It hangs on the wall when you come in. Both pictures of that room label it |
| The divers carried out their friends even if they were dead | They do it if one of them is alive. The top step says that they can be attacked |
| Every picture showed a room before its puzzle was solved | All six places with an answer have a picture of the room afterwards, which waits behind "Show the answer" |
| Answers ran to a paragraph | Each is two sentences, here, on the page and in the 3D rooms. What goes wrong on the way is under each puzzle here and under the idea in the 3D rooms |
| The light burned the player in the 3D room for about a second while they carried the shield in | Whoever carries the shield is never burnt |

**Answered with a line of the guide.**

- *There's one trap.* "What we ask is that everything is on purpose" is the test in section 1. It gives no number. The low gallery's trap keeps section 8's rule: "It must be possible to spot a trap before it goes off, but very hard to."
- *The box in the plan that used to be 3.5 by 4.* That's the small room behind the side door. It's right to within half a metre of wall, which has been taken off. The dark room is the other box. It was already 12 by 3.

**What's left, and why.**

- This version hasn't been read by you or by any reviewer. The 3D rooms were played by script, in a browser and without one, and not yet by hand.
- The times of the fight, the lunges, and how the moving dark looks can only be settled in the game. Each has its trial and its plainer version above.
- The 3D warden walks home at 1.5 metres a second, because the page's walking speed is shared by every puzzle there. In the 3D rooms a dropping door kills whoever's under it. In our game it only shuts.
- The staff isn't seen before the end, except in the last picture in the cell. The temple's room is behind a gate, so there's nowhere to show it from.
