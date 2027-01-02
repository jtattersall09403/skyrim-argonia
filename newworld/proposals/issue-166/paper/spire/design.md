# Sunstone Spire

**Kind.** Small puzzle dungeon. **Where.** `sunken-ruin-30-m101`, the stepped pyramid on the sea bed off Yobesh. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** Thirteen areas on seven floors with seven puzzles. 30 to 60 minutes the first time is an estimate. The page is [pages/spire.js](../../pages/spire.js), the plan is [spire.js](spire.js), the section is [section.svg](section.svg), the proof that it can be finished is [plan.json](plan.json), and the comparison with the guide's example is [comparison.md](comparison.md).

**In a sentence.** You let a stone as bright as the sun down through a hollow pyramid, floor by floor, and follow it while its light kills anything living that stands in it for two seconds.

**What everything is called.** The page, the plan, the 3D rooms and this file use the same names. The chains are the gallery chain, the thick chain, the chain beyond the two doors, the chain by the burnt wall, the chain by the bars and the chain that lifts the bars, inside the arch. The bronze door at the end of the high gallery is the gallery door. The garden has the lever near the stair and the lever near the slab, with the light near the stair and the light near the door. The dead man behind the walk's side door is the bound warden. The woman in the temple's room is the last warden. The cage runs in the shaft.

**The seven answers** (guide section 13).

1. *What will somebody tell a friend?* "There's a stone as bright as the sun hanging inside this pyramid. Its light kills you. You haul it down on a chain and follow it, and right at the end you find out there's been a cage on the other end of the chain the whole time."
2. *The best moment.* You've climbed back up through the dark floors. You step into the cage and pull the thick chain from inside it. The stone comes up the hollow as you go down, and its light flashes through the slots as you pass each other.
3. *What it looks like from the door, and its one colour.* A drowned pyramid with yellow light in its windows. Inside, one hard white light throws every shadow black and sharp-edged.
4. *What it sounds like, and where that stops.* The walls tick and creak with the heat the whole way down. That stops in the room before the sand, where you hear something large breathing.
5. *Who's in it, and what they want.* Two divers on the top step want to know what became of two customers. The bound warden does the last thing he was told to do. The lizards are at home and you aren't.
6. *The prize. Would you walk back for it?* The last warden's staff, which shoots fire, and her tall shield. A mage would come back for the staff, and a fighter for the shield.
7. *What the player does here that they don't do anywhere else.* They choose where a killing light falls. In the last fight the choice is taken away from them.

## The seven puzzles

| Puzzle | Size | The one thing to realise | The tempting wrong idea | How it's hidden |
|---|---|---|---|---|
| The first stair | Small | You let the light in yourself, by opening the door above and leaving it open | Look for a lever, or push the door | It's behind you |
| The gallery chain | Middling | Wait where the shadow is going to be | Back away from the light into the passage, or run to the door | It isn't there yet |
| The warden's walk | Middling | The thing that blocks the walk is the way along it | Wait until it's out of the way, then run | It looks like an obstacle |
| The two doors | Middling | The light you're hiding from has to come in with you | Block the light completely | It's the danger itself |
| The sunken garden | Middling | The cart stops wherever it is when the light that's pulling it goes | Be at the door when it opens | You only saw it stop at the ends |
| The line of wardens | Middling | One of the shadows hides a hole | Open the bars, or push a statue | In plain sight, as the fifth of six alike things |
| The cage | Big, at the end | The cage hangs on the other end of the stone's chain, so to go down you get in at the top | Pull the chain again to bring the cage back | It's been on show since the second chain, on every floor |

No two answers are the same. The first is about a door, the second about a place, the third about a moving thing, the fourth about letting light past, the fifth about when, the sixth about looking and the last about the whole building. The trap by the burnt wall isn't counted.

**Where this stands in the lore.**

| What | Whose it is |
|---|---|
| The Root-Whisper Hist willed its tribe to build a xanmeer that collects sunlight, called Vakka-Bok | The Elder Scrolls' own (`story/lore/topics/loading-facts.md`, 479). That one is in Murkmire, so it isn't this one. The page says "an Argonian tribe" |
| Some tribes were told by their Hist to worship the sun or collect its power | The Elder Scrolls' own (the same file, 723) |
| "Vakka stones, 'sun stones' in Jel, are bright yellow crystals of cut meteoric glass. Ancient Argonians stored raw magicka from the sun in them. They are known only in Murkmire." | The Elder Scrolls' own (the same file, 480, the whole entry). This pyramid isn't in Murkmire. Our record of this place already puts a vakka stone here, and the design keeps to the record |
| Argonians bask in the sun but don't as a people worship it | The Elder Scrolls' own (the same file, 139 and 910). So the tribe here gathers light because its Hist wanted it |
| The old kings' priests are among the dead who walk, with their attendants. To an Argonian, raising and binding the dead is slavery | Our ecology, `docs/design/ecology.md`, "The walking dead" |
| A pyramid of this kind off Yobesh, with the top step, the posts, the basin of sap, the divers, the pearls, the chains, the dried wardens, the largest lizard and the staff | Our own record of this place, `sunken-ruin-30-m101` |
| Ror-Tzel has a woman as steward, a head diver, a second diver and a cook. It sells potions of waterbreathing to people who want to look for their own pearls | Our own record of the station. The second diver's sex and the young diver are this design's |
| Giant lizards bask on the sand in the stone's light | Our own record of this place |
| One stone that's huge, the doors and machines with eyes, the cage, and a dead man bound to guard a door | New in this design |

**Do our lizards live on sunlight?** Nothing in the lore or in our ecology says that a lizard can. So the page doesn't say so. It makes the smallest claim it can: the magic stored in the stone keeps these ones alive, so they don't grow old and don't need to eat. The stored magic is the lore's own. They bask because lizards do.

**The rules.** The light kills anything living that stands in it for two seconds, apart from the lizards that were raised in it. It doesn't hurt the dead. Walls, pillars, standing stones, statues and tall shields throw a safe shade. Bodies don't, whether the player's own, a lizard's or a dead one's. Nor does anything dropped or thrown. Light that comes through yellow glass can't hurt anybody, but it still works an eye. A bronze door with a clear eye is open while there's sunlight on the eye. One with a black eye is open while the eye is in the dark. Two other machines have clear eyes, the wall on the walk and the drums in the garden. Each runs while there's sunlight on its eye. A lamp, a torch or a spell isn't bright enough to count. The light is our own script and not a blow, so Become Ethereal doesn't protect anybody from it. Whirlwind Sprint shortens a run through it, but every door waits for its own eye or slab, so it opens nothing sooner.

**Why the doors have eyes.** The people made them for safety. A black eye shuts a door that has light behind it, so nobody walked out into it. A clear eye shuts a door when the light has left, so the lizards couldn't wander after it. The first door is different: it stays shut until the one above has been shut, so no child or animal could stray in behind whoever went down. The third carving, just past the first stair, shows a door with a black eye.

**What changes in the place record** when this is built:

- It says the wardens lie where they dried. One of them walks here: an Argonian man, bound to guard the side door of the walk. Two more of the dead are named, one in the cell and the last warden in the temple's room, and others sit along the low gallery.
- It has five giant lizards, apart from the largest. This design has one and the Sunfed.
- It says that a door behind the altar opens on a dry stair and that the top step is waist-deep. Both stay true, because the door is in a low stone house on a plinth. Its floor is two metres above the sea. Check that against the highest tide at Yobesh before it's built. The second door is in the same house.
- It has the chest of vakka stones on the sand. Here it's in the temple's room, and its stones were never filled.
- It has the staff on the lowest terrace. Here it's in the temple's room beside the sand.
- Its mirror shield is the last warden's tall shield. The one in the rack never leaves its two rooms.

## What was studied, and what was dropped

An earlier version of this dungeon looked at 24 ways of using one light, each with its source. The whole list is in git, in section 11 of the small puzzle dungeon's old design, at commit fab77f253. This is what became of it here.

| Variant | Where it's from | Here |
|---|---|---|
| The light is the danger. You go from shade to shade | Twilight Sepulcher in Skyrim ([measured](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), line 301) | The high gallery |
| You move the light and never the thing that it falls on | Our [mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md), number 27, turned round | The chains |
| Walk in a big enemy's shadow | A design note by a small developer. The earlier version dropped it, because the enemy would have to be harmless | The warden's walk. The shadow is a piece of wall on rails, which the light itself drives |
| One thing that blocks the light and has two jobs | The Talos Principle | The two doors. The shield covers you. Then it has to shade an eye and leave a doorway lit |
| Light that opens the way and shuts it | The sun switches of the Spirit Temple in Ocarina of Time | The clear eyes and the black ones |
| Light turns an enemy to stone. The stone is a weight | The Earth Temple in The Wind Waker ([enemies in puzzles](../../../../../docs/research/dungeon-design/v2/enemies-in-puzzles.md), line 101). The earlier version dropped it, because it rested on real physics | The garden, turned round: the dark stops a cart. It has fixed stops and weighs on a slab, so no physics is needed |
| A lift and its counterweight | Ours, from how the sun stone already hangs | The cage |
| A door you can't see because it's in a shadow | Ours. Six shadows are cast on purpose and one of them is the door | The line of wardens |
| A light that you let in yourself when you opened the door | Ours | The first stair |
| Take the enemy's light away and it changes | Jalhalla in the same temple, turned round | The Sunfed |

**Dropped:** chains of mirrors, because Skyrim has no beam that bounces. Two eyes lit at once from one source, because it came out as the same room again. Discs with holes that must line up, because it's about waiting. Harm in pulses, because it turns "where do I stand?" into "when do I go?". Light that grows by itself over minutes, because players of V Rising say that it takes the game out of their hands. A beam carried from stand to stand, because the player only follows it. Sun blocks that vanish in light, because they'd make the eyes pointless.

**What players disliked elsewhere.** Too many alike puzzles in The Talos Principle, so each idea here is used in one room. Time limits on puzzles that need thought, so in all five 3D rooms the player can stand in the dark and look for as long as they like.

## The areas

Sizes are in metres.

| | Area | Size and height | Shape and way through | Light | Who's there | What's done there |
|---|---|---|---|---|---|---|
| 1 | Top step | 22 by 24, open sky | A square terrace in the sea. Wade, climb out to the stone house | Daylight | Two divers, friendly | Talk |
| 2 | First stair and carved passage | A room of 4 by 4, a stair of 12, a passage of 14 | Straight down, then round a corner | Yellow light to the foot, from a chip behind glass in the roof, then none | Nobody | Shut the door behind you. Look at four carvings |
| 3 | High gallery | 24 and 28 long, 4 wide, 5 high, and a passage of 14 by 2, 3 high | An L with one side open to the hollow. Run from pillar to pillar. The passage runs east from beside the last one | White glare with eight black shadows | One lizard, two dead pearl hunters | Fight, run, pull a chain and get to where the last shadow is going |
| 4 | The thick chain's room | 6 by 4, 4 high | A small box with a barred shaft in its west wall | One thin slanting line, then dark | Nobody | Pull and listen. Come back later and get in |
| 5 | Warden's walk | 25 by 3, 6 high, with a dark room of 12 by 3 beside it | A long straight hall with the light at its far end. Leave by the side | Glare down the whole length, shade behind one wall | The bound warden, in the room behind the side door | Creep behind a moving wall, then get past him or fight |
| 6 | The two doors | 4 by 5, 6 by 8 and 5 by 5, 4 high | Three rooms in a line, dark, bright, dark | A chip in a dish, low on the near wall | Nobody | Carry a shield and choose where to stand it |
| 7 | The room beyond the two doors | 7 by 6, 4 high | Nearly square, one side to the hollow | One line, which crosses the floor and climbs the wall | Nobody | Pull and watch the line move |
| 8 | Sunken garden | 14 by 19, 4 high | A long low room, cut lengthways by thick glass | Two pools of light behind the glass | Nobody | Work two shutters and stop a cart |
| 9 | The line of wardens | 20 by 7, 7 high | A tall hall open to the hollow on one side | Glare with six black shadows across floor and wall | Nobody. Six statues | Look for what's wrong with one shadow before you climb |
| 10 | Wardens' cell | 11 by 7, 3.5 high | A plain room behind the hall | Dark. The player brings a light | Nobody living | Sleep, look, save |
| 11 | Low gallery | 8 by 8, then 27 by 4, 4 high | A dark room, then a long gallery behind a low wall | From high above, then straight in at the door for three seconds, then none | Seated dead | Get out of the way. Work out where the cage has gone |
| 12 | The sand, with the room before it | A passage of 12 and a room of 10 by 4, then 36 by 27 and 14 high | In by an arch on one side, out by a gate on the other | One half bright, one half dark. They change places | The Sunfed | Save, then fight |
| 13 | Temple's room and way out | 9 by 7, 5 high, then a stair | A small room, then a long winding climb of about a minute and a half | Dim yellow through thick panes | The last warden, dead | Take the prize and go home |

Areas 5, 6, 8, 9 and 11 can be played on the page in 3D. Its walking speed is 3.6 metres a second and the game's run is 5.3, so the rooms there are shorter.

## Where the stone hangs, and which doors are open

The stone hangs at 5, 14, 20 and 44 metres below the sea. At 5 it has two places: the middle of the hollow, and the near end. The floors are at 8, 18 and 22, 28, 36 and 52. On each of the first two floors a catch stops the stone. The chain beyond the two doors frees the first catch and the chain by the burnt wall frees the second. Once they're free, the thick chain sends the stone straight to the lowest place it has reached.

**The cage** hangs on the other end of the same chain, in a shaft of its own on the south side.

| The stone at | The cage at | What the player can see of it |
|---|---|---|
| 5, near end | 52, the passage before the sand | Bars and a chain in the thick chain's room |
| 14 | Between floors | The same |
| 20 | 36, the low gallery | Bars and a chain in the hall of wardens. Then the cage itself, standing open in the light at the end of the low gallery |
| 44 | 8, the thick chain's room | Bars across an empty shaft in the low gallery. The cage, open, at the top |

The stops are set by our script, so the two lengths of chain needn't add up to the same figure each time. They're out by four metres at most. Nobody can see both at once. At every floor the bars are open only while the cage is there.

| Chain | First pull | Pulled again | The door that it works |
|---|---|---|---|
| The gallery chain, at the end of the passage | To the near end, in three seconds | It can't be. It jams, with a clank | The gallery door, clear eye. It starts to rise as the stone arrives and takes two and a half seconds |
| The thick chain | Down to the lowest place whose catch is free | Up to the near end | Black eye, lit through a slot: open once the stone has gone down |
| The chain beyond the two doors | Down to 20 | Up to 14 | Black eye, lit through a slot. The stone sinks past the line to the eye. Its light climbs the far wall instead |
| The chain by the burnt wall | Down to 44. The cage goes to the top | Up to 20. The cage comes back | None. The dark is what lets you walk the gallery |
| The thick chain, from inside the cage | The bars drop, the stone goes up and you go down | | The bars at the bottom, when you get there |
| Stepping out of the cage at the bottom | The cage goes up and the stone comes down to 44, over the sand | The chain by the bars brings the cage back | None |
| The chain that lifts the bars, inside the arch | The bars lift for ten seconds, the catch holds the stone over the east half and the Sunfed is healed. Once it's dead they stay up | The same | The bars of the arch |

**Everything answers at once.** Each chain screeches, and whatever it moves is moving before you've let go. The gallery door is the only one that waits, because the light has to get there first, and you can watch it go. When something can't work yet it clanks, rattles or grates.

- **If you don't pull,** the door down stays shut. So nobody reaches a floor before its light does.
- **If you come back up,** it depends on the stone. With it at 44 every floor above is dark and every door with a black eye is open. That's the way to the cage. Two things are left on it. The lit room between the two doors has its own chip. The shield still stands there and holds both doors open, so you cross in its shade and run the last five metres, which is one second. On the walk the wall has no light on its eye, so a weight has drawn it back to its near stop, just past the dark room's doorway. The side door stands open and you run straight down. If you ran past the bound warden on your way in, he's still about. With the stone at 14 or 20 the walk is lit, and the wall takes you along it in either direction.
- **If you want to leave** before the end, go up in the dark to the thick chain's room and pull. The stone comes to the near end, which opens the gallery door. You wait beside the thick chain, where no light reaches, then run back along the gallery from shadow to shadow. The longest stretch in the light is five metres, which is one second. From the room before the sand, the cage takes you up first.
- **From the sand,** the chain inside the arch lifts the bars. See the Sunfed.
- **The first stair** never shuts anybody in. The door at its foot has a handle on the far side.
- **After the Sunfed dies** the halves go on swapping until the chain inside the arch is pulled. Then the stone stays over the east half for good, and the chains above do nothing. The upper floors are dark. The door behind the altar that had no handle stays open once you've opened it.

The checker played all 1,017 states of this and found no fault: from every one of them there's a way on. The quickest way never crosses the far part of the low gallery, which is right, because its cage has gone by the time it's dark.

| Where | What the line from the stone does |
|---|---|
| First stair | The pane is behind and above the open door, with the chip over it. Its light falls straight down the stair onto the eye at any hour. With the door shut there's none |
| High gallery, stone at 5, floor at 8 | The pillars reach the ceiling, so each shadow runs right across the floor |
| The passage to the gallery chain, stone at 5 in the middle | The line past the passage's corner reaches two metres in. The chain is 13 metres in, so it's dark there |
| The passage, stone at 5 at the near end | The stone is level with the passage and in line with it, so it's lit from end to end. The last of it is lit 2.75 to 3 seconds after the pull |
| High gallery after the stone goes down to 14 | A line past the edge of the floor is 2.7 m above the floor at the back wall, and 0.7 m at 1 m in. Anybody standing there is in the dark |
| The thick chain and the chain beyond the two doors, the slot | Its sill is half a metre up. The line to the eye in the floor crosses it between 0.8 and 1.3 m up. The map draws the slots a metre wide, because its squares are a metre |
| The chain beyond the two doors, stone two metres below the floor | Through the same slot, whose top is 1.4 m up, the line meets the far wall between 2.4 and 3.1 m up. That's over everybody's head. It's where the carving is |
| Warden's walk, wall at its far stop, stone 8 m up | The wall is 2.7 m tall, so its shade covers somebody standing within about two metres of it, and the eye |
| Warden's walk, wall at its near stop | The shade behind it is more than five metres long |
| The two doors | The stone doesn't reach them. Their light is a chip of sun stone in a dish, 1.5 m up on the near wall |
| Garden, both lights, stone 8 m up | The line crosses the wall between 1.1 and 2.5 m up. Both pools fall behind the glass |
| Line of wardens, stone 8 m up, statues 15 m away and 4.6 m tall, wall 21 m away | Each shadow climbs the wall to 3.2 m and is 1.4 m wide there. The opening is 1.2 m wide, starts at the ledge 1 m up and ends at 3 m, so no light gets into it from any part of the stone's place |
| Low gallery, stone 16 m up | The line over the edge of the ceiling falls four metres in, so the whole floor is lit |
| Low gallery, by the chain, stone 16 m up | The line to the floor there would cross the doorway 2.4 m up. The doorway is 2.3 m. It's dark |
| Low gallery, stone level with it | The line crosses the doorway between 32.2 and 33.5 on the plan. The doorway runs from 32 to 34. The chain is lit |
| Low gallery, stone 8 m below it | The line over the top of the 1.2 m wall is 1.8 m up where the floor begins and 4.3 m at the back. Everybody on the floor is in the dark |
| The sand, stone 8 m up, 9 m from the row | The stones are 6 m tall. The line over them is still 2 m up at the far wall, 18 m behind, so the floor there is dark. It's lit beside each end of the row, out to about 4.5 m |
| The sand, the arch | It's 12 m to the west of the row, so it's dark with the stone in the east. It would be lit with the stone in the west, but the bars across it are down by then |
| The sand, the slot with the glass | The wall is 4 m thick, the sill is 1.2 m up and the top is 2.3 m. A line from the stone that gets in under the top has dropped 1.6 m by the time it's through, so it lands on the sill. Nobody in the passage is ever lit |

**What would show in the game.** Each floor has its own lamp. Only the one for the height where the stone hangs is on. While the stone moves, a bright ball slides down the chain and one lamp goes off as the next comes on.

## How each puzzle works

**The first stair.** *The player has to realise that* they let the light in themselves, by opening the door above and leaving it open. *Answer:* shut the door at the top of the stair.

| Wrong idea | What happens |
|---|---|
| Push the door, hit it, cast at it | It rings and doesn't move |
| Look for a lever, a plate or a loose stone | There's nothing else on the stair |
| Shoot the eye, or hold a lamp to it | The arrow bounces off. The door stays shut |
| Stand on the stair to shade it | Your shadow isn't wide enough. Bodies don't count anywhere in the Spire |

- *What draws the eye:* you stand at the foot and look at the eye, which looks back past you at the one bright thing behind you. When you turn round, the open door is in the middle of the view. The door at the foot bangs shut as you open the top one, so you've heard the two go together.
- *At any hour* it's the same puzzle. The light is a chip of sun stone over the pane. The two pearl hunters shut the top door behind them, so it's shut when the player comes.
- *How far climbing gets them:* nowhere. The stair is walled and roofed.

**The gallery chain.** *The player has to realise that* they must wait for the door where the shadow is going to be. *Answer:* before you pull the chain, work out where the last pillar's shadow will fall, back in the gallery. Pull, run there at once and wait until the door is up.

The chain hangs at the end of a passage 14 metres long. Before the pull the passage is black. As the stone slides, the light comes in at its mouth and runs to its end. So the dark that's nearest to you shrinks into a dead end, and the new shade is out past the light.

| Wrong idea | What happens |
|---|---|
| Pull and run to the door | The door isn't up until five and a half seconds after the pull. You burn in front of it |
| Pull and stay, or keep stepping back into whatever's still dark | The dark ends at the passage's end wall, within three seconds of the pull. You burn two seconds later |
| Pull, look round, then run | You have just over a second to look. After that there isn't time to get there from every spot |

- *Why the door is slow:* it's the heaviest door in the pyramid. It shuts off the whole gallery.
- *Where the eye is:* in the wall over the door, at the bottom of a slanting socket that points at the near end of the hollow. Light from the middle comes in 24 degrees off that line and stops on the socket's side. So the eye is dark until the stone arrives.
- *How it's proved:* [gallery.js](gallery.js) reads the plan, slides the stone and tries every spot in reach of the chain. It also plays somebody who never thinks ahead and only steps to the nearest dark floor.
- *What draws the eye:* you've just run through eight shadows that all point straight away from the stone. From the mouth of the passage you can see the last one, the eye over the door and the rail that the stone will slide along.
- *How far climbing gets them:* nowhere. A pillar's top is in the ceiling. Its sides are in the light except for the one that you can stand behind anyway.

**The warden's walk.** *The player has to realise that* the thing that blocks the walk is the way along it. *Answer:* when the wall has gone past your doorway on its way up, step in behind it and keep close. Slip out by the side door while the wall stands over its eye at the far end.

The wall fills the walk from side to side. On its bright side is a clear eye as big as a cartwheel. **While there's sunlight on that eye the wall runs by itself,** up the walk and back, over and over. It has eleven steps of about two metres between its near stop and its far one. It rests for a moment at each and longer at each end. When the light goes, a weight draws it back to its near stop and it stands there.

| Wrong idea | What happens |
|---|---|
| Wait until the wall has come right back, out of the way, then run up the empty walk | It's too far in the light. The side door dropped when the wall left the eye |
| Run at once, past or ahead of it | You burn |
| Push it, to make it go faster or stay | It doesn't change. It's driven |
| Cover its eye, with your body or something from your pack | Bodies and dropped things make no shade. The eye is on the bright side, where you burn |

- *Why it was built:* so that people could still cross the walk in its shade when the stone hung at this height.
- *If somebody stands in its way,* or something that was called up does, it waits. It never crushes anybody. A dead body doesn't stop it. At the far end that means you can hold it there by standing behind it, and the side door stays up while you do. That's allowed: you still have to go through the door.
- *What makes it hard:* you go at the wall's pace, and the shade gets shorter the nearer you are to the stone.
- *What draws the eye:* from the dark room you see the wall go by through the long opening with its shade sliding along the floor behind it, empty. When it stops at the end, the shade covers the eye and the side door grinds open where you can hear it.
- *With the building empty* nothing changes. Nobody works the wall.
- *How far climbing gets them:* the walls of the walk are lit from end to end. A climber has two seconds, which is three metres of wall. The top of the moving wall is in the light. The rails are too close together to squeeze through.

**Who's behind the side door.** The room there is three metres by four. The bound warden stands in it, out of sight of the walk, with a mace and 460 health. You slip in through a door that's about to drop, with a strip of shade behind you that's about to leave. So he meets you where the only way back is a strip of shade one step deep, and he'll follow you out into it. You can run the three metres past him to the steps, and then he comes after you. *The signs,* which are easy to miss: whenever the side door is open you can hear a chain drag on stone, and scratches curve out over its sill. Dying to him costs a walk behind the wall.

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

**The sunken garden.** *The player has to realise that* the cart stops wherever it is when the light that's pulling it goes. *Answer:* close the light that the cart is standing in, so that the other drum starts to pull it. Close the other light just before the cart reaches the slab.

The garden is cut in two by a wall of thick yellow glass. The cart, its track and both pools of light are on the far side. You, both levers and the door are on the near side. The cart has eight places on its track and the slab is under the fifth. A strip of bronze runs from the slab to the door.

**What moves the cart.** At each end of the track is a bronze drum, with a clear eye in the floor beside it, in the middle of that end's light. While there's light on its eye the drum winds in the chain and pulls the cart to its own end. Both drums are on the one chain, so only one can pull at a time. It doesn't let go until its own light is shut off. So opening the first light again doesn't stop the cart halfway. Only shutting off both does. The people used it to send soil and stones across when nobody could walk through the light.

**The door answers the slab at once.** The slab sinks with a thud as the cart rolls onto it, and in that same moment the door grinds and starts to rise. When the cart rolls on, the slab comes up and the door drops. So the first time the cart crosses, the player sees and hears the whole machine work. What's left to find is how to make it stay.

| Wrong idea | What happens |
|---|---|
| Wait by the door while it crosses | The door rises to your shin and drops again |
| Close both lights at once | The cart stays where it is |
| Open the first light again while the cart's on its way | Nothing changes. The other drum still has the chain |
| Close the second light as soon as you get to the lever | The cart stops short of the slab |
| Close it after the slab has sunk | The cart stops beyond the slab |
| Shoot the cart or a drum, or call something up on the far side | Nothing that you throw, shoot or cast gets through the glass |

- *How to try again:* open the light near the stair. The cart goes back to it. Then open the other one too and everything is as it was.
- *With every weapon and spell in the game* the room is the same, because of the glass. A creature that you call up stands on your side with you and has nothing to fight.
- *With the building empty* nothing changes. Nobody is in here at all, and the cart moves from place to place by our script.
- *What draws the eye:* the lever near the slab stands right beside it. The cart goes by at arm's length on the other side of the glass, the slab drops and the door moves, all in one view.
- *How far climbing gets them:* the walls go up to the ceiling and so does the glass.

**The line of wardens.** *The player has to realise that* one of the shadows on the wall hides a hole. *Answer:* climb onto the ledge inside the fifth shadow and walk straight in.

Stone ribs cut the ledge into bays, so each shadow has to be looked into or tried by itself. **Trying the wrong one costs you.** In the other five bays the top of the ledge sinks a little under whoever stands on it. The statue in front of them drops into the floor in less than half a second and its shadow goes with it. They have two seconds to get into the next shadow. The statue rises again when they've left the ledge. The wardens built it so that nobody could hide in a warden's shadow without knowing which one was theirs.

| Wrong idea | What happens |
|---|---|
| Run to the bars at the far end | They rattle and stay shut. There's a chain behind them and no floor |
| Push a statue, to move its shadow | It grates and doesn't move |
| Climb into each shadow in turn | The statue drops and the light falls on you |
| Climb a statue | Its back is in the light |
| Look for a door in the bright parts of the wall | There isn't one, and you burn while you look |

- *What draws the eye:* a band of carved lizards, nose to tail, runs along the whole wall. You can still make them out inside each shadow, apart from one, where they stop. An arrow sticks in the wall or falls in front of it in five of them. In the fifth it's gone.
- *Why it's there:* the wardens put the door to their own room where only somebody standing in a warden's shadow would ever find it.
- *A lamp or a light spell* helps, because it shows the band more plainly. That's a fair use of it.
- *How far climbing gets them:* onto the ledge, which is the answer if it's the right bay. Above 3.2 metres the wall is lit.

**The chain by the burnt wall** is the dungeon's trap. You pull and watch what happens, as the other chains have taught you to do. The stone starts down at once. The light comes in across the chain for three seconds. The pale shape of a person on the burnt wall behind the chain is the sign. It's hard to read beforehand and plain afterwards. *Answer:* pull and go straight back to the foot of the stair.

**The cage.** *The player has to realise that* the cage hangs on the other end of the sun stone's chain, so to go down they have to get in at the top. *Answer:* pull the chain by the burnt wall so that the stone is at the bottom and the cage at the top. Climb back up through the dark pyramid. Get into the cage in the thick chain's room and pull the thick chain from inside it.

| Wrong idea | What happens |
|---|---|
| Pull the chain again to bring the cage back | It comes back and so does the light. The gallery is lit from end to end and the run is five seconds |
| Cross in the dark and wait for the cage | The cage is at the top and the bars are down |
| Pull the chain and stay to watch | The light comes across the chain and you burn |
| Climb down the shaft | The bars are shut on every floor where the cage isn't |
| Climb down the hollow | The light kills anything living below the edge |
| Pull the thick chain from outside the cage | The cage goes down without you. You hear it |

- *The pieces,* all of which the player has seen: a chain that ran up in the barred shaft when they first pulled the thick chain; the same shaft in the hall of wardens; the cage itself, when the stone was high; the empty shaft, when it was low. The lower the stone, the higher the cage.
- *Why it's the big one:* it uses the whole building. Every chain so far has sent the light ahead of them, and this time they have to send it back. The climb goes through six rooms that they've opened themselves, which is how they learn what they've done to the place. It takes about a minute at a run, with nothing to wait for.
- *What draws the eye:* from the bars in the dark gallery you look up the shaft and see a chain going up, still swinging.
- *Does somebody who gives up and walks out win by accident?* No. To get out they need the gallery door, which opens when the thick chain is pulled. They've pulled it before, standing beside it. If they do that now, the cage goes down without them. They only ride if they get into the cage first and pull from in there, and that's the thing to realise. They do see the cage standing open, which is fair: it's the last piece, and they had to come all the way up to see it.
- *If something's called up in the cage with you,* it's left behind when you ride.

**Climbing and falling.** The stone is always somewhere in the hollow. So one killing area fills the whole hollow, whatever the height of the stone. A climber has two seconds. That's three metres at the mod's climbing speed. No opening is closer than that to another. **The light kills somebody who falls, before they land.** A box lies across the hollow three metres below each gallery's edge. Whoever goes through it dies of the light at once. Standing on a pillar, on the low gallery's wall or on a stone on the sand puts you in the light.

**If everybody and everything in the place is dead,** each puzzle still works, has the same answer and is as hard to see. None of the seven uses anybody. The stone, the wall, the cart, the doors and the cage are all machines.

**Played by a program, in the page's own code:**

| Room | The answer | Wrong ideas | Random moves, 300 runs of three minutes each |
|---|---|---|---|
| The gallery chain, on the plan at the game's own paces (`node gallery.js`) | Works from all 395 dark spots in reach of the chain if you run and set off within 1.3 seconds of the pull, or sprint within 2.3. It's at most 18 metres to the new shade | Going to the door, at four paces with 25 pauses: 39,500 tries, none got out. Stepping to the nearest dark floor each time the light comes, at four paces from all 395 spots: none got out | |
| Warden's walk | Creeping wins in 28 seconds | Running at once, running up the empty walk, and running up behind the wall when it's already at the far end: all burn | 0 wins |
| The two doors | Wins in 11 seconds, with a rest in each dark place | The shield was stood in 638 places: 172 opened the first door and 18 opened both. Putting it down when something first changes and going straight on: 165 routes, none won | 1 win |
| The sunken garden | Wins in 14 seconds. The second lever has to be pulled while the cart waits at the stop before the slab or makes its last step, which is just under two seconds | Too early and too late: the cart stops short or beyond. Waiting by the door: it starts to rise and drops again. Pulling the near lever twice: the cart goes to the far end. After a miss the next try works | 0 wins |
| The line of wardens | Wins in 20 seconds, with a rest in each shadow on the way | The bars: nothing. The bright wall: burns. The ledge in each of the other five bays: whoever stays burns, and whoever runs to the next shadow lives | 27 to 35 wins before the statues dropped |
| The cage | Wins in 34 seconds, by a short stair in place of the real climb | Staying at the chain: burns. Running to the cage in the light: burns. Going to the bars in the dark: shut. The thick chain from outside: the cage leaves | 2 wins |

One in three is the most that the guide allows by chance. That would be 100 of the 300.

**The cage, played by somebody who tries everything that can be used, in any order.** Each run is five minutes, 60 runs, and 20 is the most the guide allows. Walking straight up past the landings, 18 got out. Trying what's on the landings as well, 11 did. Trying them and knowing to step out of the light's way, 10 did. Over 600 runs each it's 155, 70 and 147, where 200 is the most.

The page's room has a short stair with what the real climb has on the way: bars across the shaft, a chain of its own, a shutter and a shut bronze door. The chain there moves the stone to a stop that leaves the cage between two floors.

**A harsher program** knows every thing that can be used and every spot that can be reached, and takes the way out as soon as there is one. Each game is five minutes. It gets out of the line of wardens in 22 of 90 games. It gets out of the garden in about 40 of 90 games. Of the cage it got out in 4 of 90. Thirty is the most the guide allows.

## Who's here

| Who | Race and sex | Where | What they want or wanted |
|---|---|---|---|
| The second diver of Ror-Tzel | Argonian woman | Praying on the top step | To dive safely, and to know what became of the two who bought her steward's potions |
| A young diver from Lilmoth | Argonian man | Beside her | To learn the work. He'd rather not go in |
| A pearl hunter from Lilmoth | Khajiit man, dead | Two steps out on the high gallery | They'd heard the wardens' room had gold in it. They cleared the boulders and went in one night |
| The other pearl hunter | Argonian woman, dead | Between the last two shadows | She got further. The lamp and two health potions are hers |
| The bound warden | Argonian man, dead and walking | Behind the walk's side door | To let nobody through, because nobody ever told him to stop |
| The dead warden in the cell | Argonian man | Against the painted wall | He waited with the last of them |
| The last warden | Argonian woman, dead on her feet | The temple's room | To stand between the light and everybody else |
| The temple's priest | Argonian man | Only in the painting | To keep the living off the walk |

**Why a dead man stands there.** People crossed the walk in the wall's shade, and every so often one of them stepped out of it and died. No living warden could bear to turn his own people back from it. So the priest raised a warden who had died there and chained him beside the door, to let nobody through. The other wardens turned their backs, because to an Argonian that's slavery. The chain broke long ago. A piece of it is still on his ankle and he could leave, but nobody ever told him so. If you kill him he stays dead. Anybody Argonian would call that a kindness.

## The creatures

| | The bound warden | The lizard | The Sunfed |
|---|---|---|---|
| Whose body | The Xanmeer Skeleton, `ANW_HTBMCoC_CIPHTBMSkeletonXan1`, with arm rings of bronze | The Megalania, `BW21_EncMegalania`, race `BW21_MegalaniaRace`, by Skinwalker21 (number 21 in the enemy list) | The same |
| The mod | Here There Be Monsters, in our list | Megalania, `mods/dependencies.json`, line 4623 | The same |
| Its size | A man's | 2.3 by 8.2 by 2.1 as it comes | As it comes, a little larger if that works |
| What the design asks of it | Stand, walk, follow, and fight with a mace | Stand, walk, run, and bite by Attack1, Attack2, AttackLeft1, AttackLeft2 and AttackRight1. All are in its file with a blow ([measured](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md), line 1330) | The same five |
| What's changed on our copy | 460 health, doesn't get up again, a broken chain on one ankle | 170 health, half size, the light doesn't burn it | 1,380 health, blows raised to this band's boss figure, a hide that changes with the light, a collar |
| What nobody has tried | The chain on his ankle | Half size | A larger size. Slowing in the dark. The two lunges (ForwardPower and ForwardPowerShort), which have no blow in the file |
| If none of that works | No chain is seen on him. The sound of it is played by the door | Full size. The gallery's lizard is then wider than the shade, which makes it easier to hit from there | The fight below. It uses nothing from the row above |

**No puzzle rests on any of these.** The wall, the cart and the doors are machines with fixed places.

| Who and where | What the room asks of you | Its job in it | If it were taken out | What answers it | Killed early, led away or never woken |
|---|---|---|---|---|---|
| The first lizard, round the corner of the high gallery | Fight it from inside a shadow | It shows that the light doesn't hurt lizards and that it's you who has to stay in the shade. That's the last fight in small | The gallery would be running only, and the Sunfed would be a surprise of the wrong sort | A blade, arrows or spells, from a shadow | Killed: it stays dead. Alive: it's a danger as you run. The chain and door don't care |
| The bound warden, behind the walk's side door | Slip through a door that's about to drop, with the light coming back behind you | He stands where there's a step of shade behind you and nothing more | The end of the walk would be a rest. You'd have time to look about you | A hard fight in three metres by four, or a run past him to the steps | Killed: the walk is the same without him. Run past: he follows you up to the two doors and you fight him there. The light doesn't hurt him. If he steps out on the walk, the wall waits for him as it does for anybody |
| The Sunfed | Stay in the moving dark | The last test. The key is on its collar | There'd be no end | The standing stones and your weapon | It can't be skipped, because the gate needs the key |

**Nobody on purpose:** the first stair, the thick chain's room, the two doors, the room beyond them, the garden, the line of wardens, the cell, the low gallery, the room before the sand, the temple's room and the way out. In most of them the room is the machine. In the low gallery the trap is the opponent. The others are for breathing.

**If you run straight at them.** The first lizard is 20 metres from the stair and you can't stay in the light that long, so you go from shadow to shadow and it meets you on the way. The bound warden is three steps from the door that you come in by. The Sunfed comes to you.

## The Sunfed

It's about nine metres long and has 1,380 health. It doesn't heal while you're on the sand. **This is the version that we'd build first,** and it's good by itself.

- It attacks you wherever you stand, in the light or the dark. The light doesn't hurt it.
- In the light its hide turns three quarters of a blow. In the dark a blow counts three times. Nothing about how it moves has to change for that.
- Four standing stones cut the sand in two. The half under the sun stone is bright and the stones shade the other.
- Every twenty seconds the sun stone swings to the other side and the two halves swap. It goes across in a moment and the change is at once.
- For five seconds before that it sways and creaks on its chains. The furthest spot in the dark half is 24 metres from the last stone, which is four and a half seconds at a run.
- Higher up, a catch holds the stone still. Here the bars of the arch let go of that catch as they drop.
- **Giving up.** A chain inside the arch lifts the bars for ten seconds. The catch holds the stone over the east half meanwhile and the Sunfed is healed in full, at once. So nobody gains anything by pulling it in the fight. If they've left when the bars would drop again, the bars stay up until they're next on the sand. The Sunfed is too big for the arch.

So the fight is this: fight it in the dark half. When the stone sways, run behind the last standing stone, then round it into the new dark with the Sunfed behind you. The floor beside each end of the row is always lit, so they wait behind the stone and go round as the halves swap, which is a second in the light. Somebody who stays in one half burns. Somebody who fights it in the light does a twelfth of the harm.

| Attack | In the file | What you see first | What answers it | What you get for it |
|---|---|---|---|---|
| Two bites, one straight down in front of it and one swung across | Attack1 and Attack2, 20 each | It growls and lifts its head, or turns it aside | Step back, staying in the dark | It has followed you into the dark. The next blow counts three times |
| Two slashes in front, with the left forefoot and then the right | AttackLeft2, 32 | It lifts its left foot | Step to its side | A second and a half at its flank, for one blow |
| A slash to either side | AttackLeft1 and AttackRight1, 32 each | It turns its shoulder to you | Stand behind the back leg | The same. Nothing of its set reaches behind it, so one more blow if you stay there |
| A short lunge | ForwardPowerShort, no blow in the file | It sinks down | Put a stone between you | It stops against the stone. Two blows while it draws back |
| A long lunge | ForwardPower, no blow in the file | It sinks down and draws back | The same | The same. Or it has come right through into the dark.  |


The two lunges have no blow in the file, so they're extras. The plainer version is a running bite. Every blow is raised on our copy to the boss figure for this band, which takes 65 from somebody in armour. The second and a half is ours and has to be tried.

**How many openings it needs.** The blows are the band's own: 29 for a sword, 67 for an arrow and 60 for a fire spell ([danger](../../../../../docs/design/danger.md)). In the dark they count three times, so it takes 16 blows of a sword, 7 arrows or 8 fire spells. A sword gets about three in each dark turn of fifteen seconds. So it takes five or six turns, which is about two minutes if nothing goes wrong.

| Where somebody might shoot from safety | What stops it |
|---|---|
| In the passage, at the glass | The glass stops arrows and spells |
| In the arch or the room, before the fight | The stones hide all of it |
| In the arch, during the fight | Bronze bars drop across the arch as they step onto the sand. Somebody who lifts them and goes through ends the fight, and it heals |
| Deep in the dark half | It comes for them |
| On top of a stone | They're in the light |

**Better still, if the trials work:** it lies asleep in the light until you step onto the sand, it slows in the dark, and it lunges through the gap. None of these is on the page.

**When it dies** the halves go on swapping. The chain inside the arch lifts the bars, which stay up this time, and holds the stone over the east half. The gate is in the west half, so it's in the dark. The key from the collar opens it.

## From one place to the next

| Into | How they arrive and what they see first | The way back | How a first-time player dies, or why it's a rest | What somebody who knows does |
|---|---|---|---|---|
| The first stair | Out of the water, full health. A door that they open, a bang below, a bright stair, a shut door, an eye | Open | A rest. Nothing here hurts | Shuts the door and goes down |
| The high gallery | From a dark passage into glare. A burnt man, then the row of shadows | The stair, by the same shadows | Stops in the open, or fights the lizard in the light | Runs shadow to shadow. Takes the potions |
| The gallery chain | From the last shadow. The shut door, and a black passage with a chain at its end | As above | Pulls and backs away from the light, or runs to the door | Pulls, runs 18 metres out to the last pillar's new shadow and waits |
| The thick chain's room | At a run through the light, less than a second. A thin line, an eye, a barred shaft | The gallery, until the thick chain is pulled, and again when it's pulled back | A rest | Pulls |
| The dark room by the walk | Down a dark stair, not hurt. The long opening and the wall going by | Up to the thick chain | Runs up the empty walk, or meets the bound warden at the side door | Waits for the wall to pass and steps in behind it. Hears the chain and goes through the door with a weapon out |
| The two doors | Through a side door with the glare behind them, past or over the bound warden, and up the steps. The rack, with the bright room beyond it | The side door, the next time the wall stands at the far end | Runs for the far door without the shield. It's shut | Takes the shield, stands it off to one side and walks round the lit strip |
| The room beyond | On foot, having left the shield standing. The line of light and the eye | Both doors stay open while the shield stands | A rest | Pulls and looks up at the carving |
| The garden | Down dark steps. The cart, the drums and two lights behind glass | Up to the last chain | Nothing here kills. It's the breather before the hall, and it's the hardest to time | Two levers, about seven seconds apart |
| The line of wardens | Along a dark passage into glare again. Six backs and six shadows | The garden. Its door stays up while the cart stands on the slab | Runs for the bars, or climbs into a shadow without looking at the band | Runs to the fifth shadow and climbs in |
| The cell | Out of the light, perhaps hurt. The painted wall | The hall, by its shadows | A rest, with a bed | Sleeps |
| The low gallery | Down dark steps, rested. The burnt wall, the chain, the lit gallery and the cage | Up to the cell | Pulls and watches | Pulls and goes back to the stair, then straight up to the top |
| The climb back | Through the hall, the garden, the two doors and the walk. All dark but the lit room between the two doors. The wall stands at its near stop | It is the way back | The lit room, or the bound warden in the dark, if they only ran past him before | Crosses in the shield's shade. Runs down the walk. A minute at a run |
| The cage | The thick chain's room, with the cage open in it | The stair | A rest, and the best view in the place | Gets in and pulls |
| The room before the sand | Out of the cage. The Sunfed through the glass | The chain by the bars | A rest. They can save | Drinks, saves, goes in |
| The sand | Out of the arch into the dark half | The chain inside the arch lifts the bars. The Sunfed heals | Stays where they are when the stone sways, or fights it in the light | Runs round the stones at each swap, hits it in the dark |
| The temple's room and the way out | After the fight, perhaps badly hurt. The last warden on her feet and the chest | The sand is open and its north-west side is dark | A rest | Takes the staff, the shield and what's in the chest, then climbs out by the altar |

## The branches

| If the player… | Then |
|---|---|
| has never heard of the place | The top step, the divers and the first stair tell them all they need |
| comes at night | The first stair is the same. Its light is a chip of sun stone and burns at any hour |
| shuts the top door as soon as they come in | The door at the foot opens and they go down. The next door down has a handle on its far side |
| gives up during the last fight | They pull the chain inside the arch and go. The Sunfed is healed when they come back |
| gives up at the empty shaft and climbs out | They pass the cage at the top, standing open. Pulling the thick chain from beside it, as they did before, opens the gallery door and sends the cage away |
| drinks the sap | The divers stop talking to them. Nothing else changes |
| attacks the divers | They fight back and can die. What they know is lost. The way in is open all the same. With nobody left to carry them out, the two pearl hunters stay where they fell |
| falls into the hollow | The light kills them three metres down, on every floor |
| is killed or runs out of potions on the sand | They load the save from the room before it, or lift the bars and leave |
| goes back up | See "If you want to leave" |
| runs past the bound warden | He follows them up to the rack room. They fight him there or lead him about. Nothing waits for him to die |
| stops halfway along the walk | The wall goes on without them and the light comes in behind it. They burn |
| dies with the shield, or leaves it standing | It's where it was. At the doorway and at the rack room's stair it's taken off and put back in the rack |
| opens the garden's lights again | The cart rolls off and the door drops, with them on the levers' side of it. They stop the cart again |
| calls up a creature | The light kills it in two seconds if it's living. If it's dead it can walk about in the light and fight for them. It can't press, pull or push anything |
| saves, loads or leaves halfway | What's kept: the stone's place, which catches are free, the wall's stop, the cart's stop, the shutters and where the shield stands. The lamps, shade, cage and doors are set from them on loading |
| comes back later | The Spire never resets. What's dead stays dead |
| comes back when it's finished | The upper floors are dark and quiet. The sand is lit. The staff and shield are gone if they took them |
| drops things on an eye or in the light | Nothing. Only what's built makes shade. The page says so in the rules |

## The story, and where you learn it

| What | Where |
|---|---|
| A Hist had its tribe build this, for the sun | The first carving |
| They moved the stone from floor to floor | The second carving, and every chain |
| It began to kill them. The doors were made to shut it out | The third carving |
| The wardens stood in between | The fourth carving, the six statues and the tall shields |
| They raised the lizards by hand | The carving beyond the two doors, the bowls in the cell and the collars |
| The wardens hid their own room in one of their shadows | The line of wardens |
| Why a dead man guards a door | The painting in the cell. The player has met him by then |
| The sea came over the roof while one was still there, leaning on a staff | The last picture in the cell, then the temple's room |
| The first divers blocked the door, because people who went in didn't come out | The second diver. Ror-Tzel was founded after 4E 48, so that's within three lifetimes |
| Two pearl hunters went in one night | The top step, and the two bodies |

## What shakes the camera

By the guide's section 1, "When the camera shakes", with the starting figures in [the blocks](../../../../../docs/design/blocks.md#camera-shake). This is where to begin. Whoever builds it decides each case in the room.

| Where | What's felt | Why |
|---|---|---|
| The sun stone moving between floors | A low tremble while it travels, and a knock as its chain goes tight at each stop | It weighs as much as a house and hangs from the building itself. It tells somebody who can't see the hollow that it has moved |
| The wall on rails (5) | A very faint tremble while it slides, a knock when it stops | Stone on rail. It's kept faint because the player is walking in its shade, and the knock tells them that it has stopped |
| The garden's slab (8) | One small knock as it sinks | The door answers in the same moment, so the two are felt as one thing |
| A statue that sinks into the floor (9) | A small tremble for as long as it drops | They feel it go before the light reaches them |
| The eye doors | A jolt as each drops. A faint drag as it rises | They're slabs of stone |
| The cage | A jolt as it lets go, a faint tremble all the way down and a knock at the bottom | Nobody really moves, so this is a good part of what makes it feel like a lift |
| The Sunfed | A jolt when a lunge ends in a standing stone, or when it falls dead. Nothing for its steps, which are quick and low | The stone stopping it is how the fight is won |
| The sun stone swinging over the sand | A faint tremble for the five seconds that it creaks | It goes with the sway and the creak, which are the warning |

Nothing shakes while somebody climbs into a shadow or runs the low gallery, apart from what's above.

## How it's built in our game, and how sure

**Three new things.** The first is the light: one script knows where the stone hangs and works the burning, the shade and the eyes. The second is a thing that moves along a track from stop to stop, which serves the warden's wall and the garden's cart. The third is the two halves of the sand changing places, which is two states and a timer. Everything else uses its plainer version from the start.

**How the light is done, in the version that always works.** Fixed lamps switch on and off. The lit ground and the dark ground are our own flat pieces laid on the floor. The same flat areas say who burns and which eye is lit. A dark piece slides with the warden's wall, and another stands with the player's shield. What we'd like is one real lamp on each floor with real shadows. At most four lamps can throw shadows at once. No more than six may reach one spot.

**Trials, in this order:** the wall, with somebody creeping behind it, somebody in front of it and a save made halfway; the Xanmeer Skeleton fighting in a room of three metres by four; the Megalania at half size; what the script says against what you see at the edges. Before any of them, our own tools have to be able to link a chain or a lever to what it works in the same room, which they refuse today.

The files are [how things move](../../../../../docs/research/skyrim/moving-things.md) (M), [what's measured in Skyrim](../../../../../docs/research/dungeon-design/v2/skyrim-measured.md) (S), [the mechanics](../../../../../docs/research/dungeon-design/v2/mechanics.md) (C), [what people and creatures can do](../../../../../docs/research/dungeon-design/v2/people-and-creatures-can.md) (P) and [the blocks we've built](../../../../../docs/design/blocks.md) (B). "How sure" uses the guide's words.

| Thing | How, from the start | How sure, and the file | New | Plainer, or what we'd like instead |
|---|---|---|---|---|
| **The light:** it kills | Flat areas for each height, and one script that looks up the player and called-up creatures four times a second. It leaves out the lizards and the dead | Made of known parts. C, 26 and 27: read which lamp is lit and never how bright a spot is | One script, flat pieces | Liked: real shadows |
| The light: the sun stone on its chains | A bright ball with no solid part, moved between markers. Lamps change over as it goes | Part of the light. M, section 2, and Sirenroot's stones in section 3 | One model | |
| The light: the line that climbs the wall | Four flat bright pieces, from the floor to the carving, switched in turn | Part of the light | Flat pieces | Liked: one lamp that moves |
| The light: on the first stair | The eye is lit if the top door is open, at any hour. One fixed lamp behind a yellow pane. The top door starts shut | Skyrim does it. A script can ask a door if it's open | One yellow pane | None needed |
| **The wall on rails** | One solid piece with still rails. Twelve stops. It runs while the light script says that the stone hangs at 14 or 20, and otherwise goes back to its first stop. A script with one stop number moves it a step at a time, slower than a creep, then waits. If an unseen box ahead of it has somebody in it, it stays. | Made of known parts. P, section 4. M, lines 69 to 73 and 87 to 94. Trial: does it push somebody who leans on it, and what does a save made halfway do | One wall, one script | Plainer: portcullises in a row that drop and lift in turn. The safe piece of floor is between two of them |
| The bound warden | Somebody who stands in a room and fights whoever comes in | Skyrim does it | A broken chain for his ankle | Plainer: no chain is seen |
| The chain that's heard, and the scratches | One sound, played by the door whenever it opens while he's alive. Scratches are a flat piece on the sill | Skyrim does it, as any sound played by a script | One flat piece | Plainer: the scratches alone |
| Killed, he stays dead | Nothing raises him | Skyrim does it | None | |
| Eye doors | Gates with two states, worked by a signal from the light script. An unseen solid stands in the doorway from the moment the door is to shut until the gate is up again. At the gallery door the script leaves it there for two and a half seconds after the eye is lit | Skyrim does it. S, section 2: an Argonian gate (`default2stateactivator`, `XanmeerPortcullisLarge01`), and 343 working gates indoors. M, line 69. Trial, for the time it takes | An eye, clear and black | Plainer: the unseen solid alone decides. The gate follows as fast as it can |
| A door that drops | It only shuts. Nothing that moves in Skyrim hurts by itself (S, section 2) | Skyrim does it | None | In the 3D rooms it hurts whoever's under it |
| Chains and levers | Skyrim's pull chains and levers. The gallery chain works once. Each plays its sound and starts its machine in the same moment | Skyrim does it. S, section 2: 202 chains and 192 levers indoors. Our tool change comes first (M, section 2) | None | |
| The player's tall shield | **Taking it up:** the player presses the use button on the standing shield. It goes into the pack and onto the arm. The standing copy is switched off. **Letting go:** they drop it from the pack, as they would any shield. Our script for a thing that changes hands notices it only when it reaches the player (`OnContainerChanged`, `papyrus/ARG_AliasEffects.psc`, lines 78 and 79). It needs a second branch, for when it leaves them. The script takes the dropped shield away and moves the standing copy to just in front of the player, facing them, with the `MoveTo` that we already use (`papyrus/ARG_Effects.psc`, lines 274 and 318). From the place and height of the chip, the shield and each eye, it works out the edges of the shade and who's in it. Whoever has the shield on their arm is never burnt. The shade is shown by flat pieces on the floor and wall, switched in steps | Part of the light. Trial, for the drop, the sum and the look. Plainer: pressing use on the floor of the lit room stands the shield there, by an unseen plate in each of its 48 squares. The player still has to choose the place. By the 3D room's own sum, two of the 48 squares are right | One shield | One press lets go of it. The dark slides smoothly |
| **The garden's cart** | The wall's script again with eight stops. At the fifth it signals the slab and the door. When it leaves, it signals again | Made of known parts, the same as the wall | One cart, a track | Plainer: a cart at each of the eight places, one shown at a time with a rumble |
| The garden's two drums | They turn while the cart moves towards them. The chain is a still model along the track | Skyrim does turning machinery. Nothing rests on it | One drum, used twice | Plainer: they don't turn, and there's only the sound |
| The garden's glass | A wall of thick glass with a solid body. Spells and arrows stop on it | Skyrim does it, as any wall. Our own model | One pane, used five times | Plainer: a close bronze lattice |
| The garden's two shutters | Each is a flat bronze leaf of ours with no solid part, slid between two markers in front of its opening. It starts to slide as the lever moves | Skyrim does it. M, line 67 (`dunPinewatch2stateMover.psc`) | One bronze leaf, used twice | Plainer: the leaf is there or it isn't, switched with a grinding sound |
| The line of wardens | Six statues with still black pieces on the floor and wall, and a hole in the wall with a black mouth. Five of the statues have two places, up and down in the floor. A box over the ledge in each of those five bays sends its statue down and switches its black pieces off, and the other way when it's left | We've done the still pieces and the doorway. A thing that moves between two places when somebody stands in a box is Skyrim's own (M, section 2). Trial, for a statue of this size | One statue, a ledge with ribs | Plainer: the statue stays and only its black pieces and the light change, with a shutter's sound |
| The ledge | As high as a waist, climbed by FreeClimb or by a jump | We've done it | None | Plainer: two steps in every bay |
| **The cage** | You get in and pull. The bars drop and there's a long rumble, and lamps outside the slots go by one after another. Then you're moved to a second cage just like it at the bottom while the view is dark for a moment between two slots. The cage in each place is shown or hidden by where the stone is | Skyrim does it. Its own Dwemer lifts are doors that take you elsewhere (M, lines 81 to 101, `blackreachExitElevatorScript.psc`) | One cage, used four times | Liked: a floor that carries you, which needs a plugin of our own. The owner has agreed to one for moving floors |
| Bars at each floor | The same gates as the arch, set from the stone's place | Skyrim does it | None | |
| The stone that comes down when you step out | A box outside the cage at the bottom | Skyrim does it. S, `TrapTriggerBox` | None | |
| The bars of the arch | A box on the sand drops them and starts the timer. A chain inside lifts them for ten seconds, stops the timer and fills the Sunfed's health. When it's dead they stay up | Skyrim does the gate and the chain. Filling its health is one line of script. Trial, for the three together | An arch with bars | Plainer: the bars lift and stay up until the player steps onto the sand again |
| **The two halves of the sand** | Two places for the stone, each with its own flat areas and its own lamp. A timer of twenty seconds switches them in one moment. Five seconds before, a creak plays and the stone sways. The chain by the arch stops the timer with the stone in the east | Part of the light, in the version that always works. Trial, for how the change looks | Flat pieces | None needed |
| The Sunfed's hide | One perk of ours, switched by the script by which half it's in. A quarter of the harm, or three times | Made of known parts. Trial | One perk | Plainer: its armour is raised and lowered |
| Falls into the hollow | A box across it, three metres below each edge. The light script ends whoever goes in. It asks no armour, perk or shout | Part of the light. Trial, with a perk and a shout that soften falls | None | |
| The Sunfed seen before the fight | A still pane with a solid body, in a slot in the wall. The passage and the sand are one indoor place | Our own still model. Trial, for the view through it | The garden's pane again | Plainer: a panel painted with the Sunfed, lit from behind |
| The collar and its key | The key is in its body when it dies. The collar is a worn piece | Skyrim does it | One collar | Plainer: no collar is seen |
| The last warden, leaning on the staff | A still figure, with the staff as a thing beside it that you take | Our own still model | One figure | |
| The pearl hunters' bodies | Once the Sunfed is dead, a diver on the top step is alive and the player is away, they're gone from the gallery and laid on the top step. Nobody is seen to carry them | Skyrim does it. B, a set that changes together | None | |
| The windows at night | The top ones are lit until the end, then dark. The lowest stay lit | Skyrim does it. B, a set that changes together | Yellow panes | |

## Checks, and what's left

Everything on this page was played or measured by a program, and the designer went through section 15's table, the build question and a walk from the top step to the way out. What those found last, all mended:

- The opening in the line of wardens looked black against a grey shadow, which gave it away. It's now the shadow's own colour and the stop in the carved band is the clue.
- A program that moved at random found that opening more than half the time. The ledge and its ribs were added and it's now about one run in ten.
- The chain by the burnt wall could be pulled in the page's room from outside the light's reach. It has moved.
- The garden's door needed the cart to stop before it stirred. It now starts as the slab goes down.

Three fresh readers then went through it. What they found that was a fault, and what was done:

- Backing away from the light at the gallery chain led straight into the new shade. The chain now hangs at the end of a passage that fills with light from its mouth, and the new shade is out past it. `gallery.js` plays that player.
- The first stair was open at night. Its light is now a chip of sun stone that burns at any hour.
- In the page's room for the cage, somebody trying things at random got out 48 times in 60. The light now crosses the chain, the climb has other things to try and it's 18 times or fewer.
- The bars behind the last fight couldn't be lifted. There's a chain.
- The page said the whole climb back was dark. It now says what isn't and how to pass it.

The last two readers found the puzzles sound. What they asked for, and what was done:

- The last fight was too complicated. The chain over the last stone, the rattle, the tipping beam and the pin are gone. The halves swap at once, after five seconds' warning.
- In the line of wardens, climbing into each shadow in turn cost nothing. Now the statue drops and its shadow goes with it.
- In the garden, somebody trying things at random got out a little over one time in three. The second lever in the page's room is further from the first, and the door is slower.

**Nothing alive works a puzzle.** The owner ruled on 2027-01-02 that no puzzle may depend on anything living. The light drives both the wall and the cart. The dead man stands where he makes the walk's last step harder, and the garden has nobody in it.

**What's left, and why.**

- The times of the fight, the wall's pace with somebody leaning on it and how the changing light looks can only be settled in the game. Each has its trial and its plainer version above.
- In the 3D rooms the wall moves at 1.5 metres a second, because the page's walking speed is shared by every puzzle there. In the game it's slower than a creep. In the two doors, a dropping door there kills whoever's under it. In our game it only shuts.
- The staff isn't seen before the end, except in the last picture in the cell.
