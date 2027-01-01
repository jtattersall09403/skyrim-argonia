# Sunstone Spire

**Kind.** Small puzzle dungeon. **Where.** `sunken-ruin-30-m101`, the stepped pyramid on the sea bed off Yobesh. **Danger band.** Dangerous (D3), for a character of about level 25. **Length.** Nine areas on six floors, 40 to 60 minutes the first time. That figure and the number of deaths on the page are estimates, and nobody has played it. The page is [spire.js](../../pages/spire.js) and the plan is [spire.js](spire.js).

**In a sentence.** A stone as bright as the sun hangs in the middle of a hollow pyramid, its light kills in two seconds, and you go down round it from shade to shade.

**The three facts.** The light kills anybody who stands in it for two seconds, and anything solid makes shade behind it. A bronze door is open while the light is on its glass eye, or while it isn't if the glass is black. The lizards are quick and hard to hurt in the light, and in the shade they slow, stop and are easy to kill.

**From the lore.** The Root-Whisper Hist had its tribe build a pyramid to gather sunlight, and vakka stones are sun stones (`story/lore/topics/loading-facts.md`, 479 and 480). The top step, the posts, the basin of sap, the divers, the four chains, the dried wardens, the largest lizard and the staff are in the place record.

## The areas

| Area | What the player has to realise | What makes the shade | Who's there |
|---|---|---|---|
| 1 Top step and stair | Nothing. They hear of the place and see a burnt diver | The stair | Two divers, friendly |
| 2 High gallery | Stand where the shadow will be | Pillars | One stiff lizard |
| 3 Warden's walk | The guard they're avoiding is carrying the shade | The warden's shield | The shield warden, a lizard |
| 4 The door that shuts in your face | Their own shade shuts the door | Their own shield | The archer warden |
| 5 Sunken garden | Take away the lizard's bed, and it lies down on the eye | The lizard's body | One lizard, and another if it's killed too early |
| 6 Wardens' cell | Nothing. They learn who the wardens were | No light here | Nobody |
| 7 Low gallery | The nearer the light, the safer they are | The edge of the floor | Two lizards |
| 8 The sand | No new idea. They use what they know in a fight | Four standing stones | The Sunfed |
| 9 Temple's room and way out | Nothing. The reward | No light here | Nobody |

Areas 3, 4 and 5 can be played on the page in 3D. The first leaves out the lizard and the second the archer, so that the idea is easier to judge.

## The enemies

All the lizards are our own copies of the Megalania (21 in the enemy list) at half size, apart from the Sunfed. The wardens are the Argonian skeleton (53) with a dried skin of our own, if we make one.

| Who and where | What the room asks | Their job in it | Lost without them | What answers them | Killed early, led away or never woken |
|---|---|---|---|---|---|
| First lizard, by the chain in the high gallery | Step into the coming shadow as you pull | Shows what lizards do in light and in shade | The garden and the last fight would have to explain lizards from nothing | The new shadow, which stops it | Killed while stiff: the door still opens, and the player learns less |
| Shield warden, behind the bars | Walk in their shade | They carry the shade | The whole room | Nothing. You need them | Shot: they fall, the shade goes, and they get up after about nine seconds. They can't be led away |
| Second lizard, halfway along the walk | Stay in a moving shade while something attacks | Makes the shade a place to fight in | The second half of the walk would be a repeat of the first | The shade slows it in three seconds | Shot from the doorway: blows do half harm in the light and it reaches you first. If it dies, the walk is easier and still works |
| Archer warden, behind the bars of the passage | Let go of the shield | Gives a second reason to keep it | Letting go would cost nothing, and people would do it by accident | The shield, then the door | Shot: they get up again. The door is no easier. They can't be led away |
| Third lizard, in the garden | Get something to lie on the eye | It's the weight | The whole room | The plant beds, and waiting until it cools | Killed on the eye: the body covers it. Killed elsewhere: another comes after a minute. Never woken: the door stays shut |
| Fourth and fifth lizards, on the far ledge | Bring the light close | They wake because of the right answer, so it costs something | The room would be one pull and a stroll | The dark walk, where they slow down | They can be shot while stiff from across the hollow. That's fair, and costs arrows |
| The Sunfed, on the sand | Take its light away, then keep up with the dark | The last test, and the pin is on its collar | The ending | The chain and the stones | It can't be skipped, because the gate needs the pin |

**Nobody on purpose:** the foot of the stair, the cell, the room before the sand, the temple's room and the way out.

**Figures, all to be tried.** A lizard has 130 health and its bite, slash and leap do 39. It slows after 3 seconds of shade and is stiff after 7. Three seconds of light wake it. Blows do half harm in the light and three times while it's stiff. A warden has 170 health. The slab does 88.

## The Sunfed

It's about nine metres long and has 1,380 health in two halves. In the light it heals unless the player is within nine metres. It slows after 4 seconds of dark and is nearly still after 9.

- **Its attacks,** all in its body's own set: two bites that stagger, a slash of either front foot, a short leap and a long leap. A growl and a turn come before each.
- **First half.** The player's chain swaps the bright half and the dark half. They hit it while it crosses.
- **Second half.** It leaps at the chain and breaks the wheel. The stone swings from end to end by itself, and the dark half moves.
- **Running straight at it** means burning in two seconds. **Standing far off with a bow** lets it heal. **Standing in the doorway** is safe from the light, and its leap reaches there.

## How it's built in our game, and how sure

| Thing | How | How sure | The plainer version |
|---|---|---|---|
| The light that kills | Lit squares worked out beforehand for each place the stone hangs, and one script that looks up the player and the lizards four times a second | Made of known parts | Trigger boxes laid over the lit squares |
| The stone moving on a chain | A mesh with no solid part, moved between markers by a held pull chain. The chain's folder is Nordic, so somebody has to look at it first | Made of known parts | It goes dark in one place and lights in the other |
| The warden's moving shade | The same script, with the shade worked out from where the warden stands and faces | Made of known parts | The shade is a box that moves with the warden |
| The dark moving in the last fight | Seven places for the stone, each with its own lit squares | Made of known parts | The stone jumps between the two ends every ten seconds |
| The wardens getting up again | They fall and rise as Skyrim's essential people do | Skyrim does it | They sit down and get up |
| The tall shield on the player's back | A worn shield, and the script asks whether it's on and which way the player faces | Made of known parts | The shield is held up in front, and they walk backwards |
| Doors that drop | Gates with two states, and a box under each that hurts | Skyrim does it | A plain door that shuts |
| A lizard slowing and stopping | A strong slow, then its thinking turned off | Made of known parts | It only gets the slow |
| A lizard going to lie on the eye | Its routine is swapped for one that lies down at the marker, and the door asks whether it or its body is there | Made of known parts | The script opens the door when it arrives |
| A lizard that comes after another dies | One waiting out of sight, let in after a minute | Skyrim does it | None |
| The levers and chains | In the same room as what they work | Skyrim does it, and our tools can't write it yet | None |
| Murals, pyramid pieces, the staff | Held Argonian pieces. The painted wall in the cell is new | We've done it, apart from the painting | A held mural |

The dungeon never resets. There are loading doors at the top step and at the way out only.

**To try first:** the light script with one lizard and one chain in a bare room. If that works, every room here does.

**Climbing.** The hollow's walls are smooth dark stone, and anybody on them is in the light.

**Nobody gets stuck.** Every chain and lever can be pulled again, the garden's eye always gets another lizard, and the shield can be picked up again wherever it was left.

## What was dropped

The three places of the sun, the second kind of stone eye, the beads, the pegs, the stone racks and the warden's rod with its settings. Each needed explaining, and no room here does.
