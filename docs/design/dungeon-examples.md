# Dungeons worked through

One finished design for each kind of dungeon in [dungeon-design](dungeon-design.md), and a second small puzzle dungeon that shows a communion
power at work. **None of these is a place in the game.** They show how much a design has to say. No agent copies one: a tower with a bell in it, or stones on tracks, is already taken. The same goes for how they're put together. Where the enemies hide, when the bell falls, how each one ends: those were choices for that place, and yours will be different.

The plans are drawn and tested from one file, `newworld/proposals/issue-166/dungeon-examples.json`, by
`tools/newworld/dungeon_plan.py`. The program goes through every order in which a player could pull the levers, use the keys and kill the creatures that a puzzle needs. In all of these the end
can always be reached, and no essential step of a puzzle can be left out. It can also play somebody who gets up a wall that was meant to be too high. None of these six needs that, because every wall that matters here leans out. The guards in the last one were walked second by second in a second program. Distances are in metres. The speeds are the game's own, from its files: a person walks
at 1.1 metres a second, runs at 5.3 and sprints at 7.1 ([measured](../research/dungeon-design/v2/skyrim-measured.md), section 8). Every other time is a first figure, to be changed when it is tried.

## 1. A plain dungeon: the Pitch Cut

![Plan](dungeon-plans/pitch-cut.svg)

**In a sentence.** Pitch-boilers dug too far and broke into an old tomb, and their foreman barred the gate with his own people on the wrong side.
**Where.** A low danger band, in peat country. They boil pitch and dig bog iron. **Length.** About twenty minutes. **Deaths, very roughly.** A few, because the band is low.
**Looks and sounds.** The first half is black timber, dripping pitch and orange lamps. The second is grey stone and ankle-deep water, with no lamps. The boilers sing at their work, and
you can hear it from room 2. By room 6 it has stopped.

| Room | What you see | What happens | What you learn or gain |
|---|---|---|---|
| 1. The shed, 8 by 7 | A cold hearth, four bunks, a door standing open | A lookout stands in the corner behind the door and hits you as you walk in | People here hide round corners |
| 2. The ledge, 10 by 14 | A shaft 16 metres across with black water at the bottom. Across it, a lit store with the strongbox in it, behind a raised bridge | An archer in the store shoots as soon as you step out | You've seen the prize, and you have to get off this ledge |
| 3. The cut stair, 16 long, falling 8 | Steps shining with pitch. A dead man lies at the foot, face up | There is a cord across the third step from the bottom, black on black. A crate of rocks over the stair empties on anyone who runs from the archer | The dead man is looking straight at the crate |
| 4. The boiling hall, 16 by 12 | A vat, a hanging lamp, a floor that shines, three men singing | The shine is oil. Shoot the lamp and the hall burns. If you fight on foot, a fourth man gets up from behind the barrels | A key on the biggest man, for room 9 |
| 9. The bunk cave, 12 by 8 | A locked door off the hall | Nobody is in here. Four names are scratched on the wall over four beds, and three of them have been crossed out | The start of the story, and a purse |
| 5. The gas gallery, 22 by 3 | Burnt props, air that shivers, and five veins of bog iron in the walls. The richest is behind the props | When you're ten metres in, a man with a torch comes in at the far end. The gas catches | Go in, see the torch, and run back. He blows himself up. Afterwards the veins are safe to dig |
| 6. The breach, 4 by 12 | An iron gate, barred on your side. Behind it the timber stops and carved stone begins. Three workers lie against the bars, with their arms through them | Two skeletons stand up in the niches after you have passed | Somebody barred this gate on them. There were four names |
| 7. The tomb, 14 by 14, 8 high | A stone bed, a water channel, a hoist in the far corner, and a living man on a shelf four metres up | A six-metre centipede comes out from under the bed. It makes long straight runs at you and turns slowly | Stand across the channel and hit it as it turns |
| 8. The store, 10 by 12 | The strongbox, the bridge lever, and the foreman at his table with his back to you | He's the archer who shot at you. He turns round when the hoist creaks | The prize. Lower the bridge and the front door is ten seconds away |
| 10. The sump, 18 by 14, under the shaft | Only for those who jump off the ledge. Black water and a drowned man's satchel | Two crocodiles. A crack at the far end leads into the breach | A silver brooch, and a way round the hall and the gas |

**The turn.** The man on the shelf is the fourth name. He has been there eight days, because the beast is between him and the hoist. When the beast is dead he comes out and tells you that the foreman shut the gate on them. The hoist comes up in the foreman's store, behind his back. The box holds a good short sword and the rings of the three who died. Two of the families live in the nearest village.

**Cover.** The ledge has none, on purpose: the archer drives you onto the stair, and the stair is where the crate is. In the boiling hall there are barrels, and they're full of pitch, so they stop arrows and they burn. The gas gallery has
nothing to stand behind that won't be on fire. In the tomb it's the stone bed, which the centipede goes round, and the channel, which it doesn't like to turn beside. The foreman turns his table over and shoots from behind it, and the strongbox is the only thing on your side of the room that will stop an arrow.

**Why it's worth having, with no puzzle in it.** Nearly every room asks for something different. You see the end from the second room. There's a fire that you can start, an enemy who can be made to kill himself, a dangerous other way for people who jump, ore to come back for, and a foreman you've come to hate by the time you reach him.
The shaft's walls overhang, so nobody climbs from the water to the store.

## 2. A small puzzle dungeon: the House of Sliding Stones

![Plan](dungeon-plans/stone-lanes.svg)

**In a sentence.** The walls spit darts, and the only cover is a stone as big as a cart that runs on a track.
**Who made it.** The old Argonians, whose floor plates and darts are in the lore. The tracks and winches are our invention. **Where.** A Dangerous band. **Length.** Half an hour. **Deaths, very roughly.** Five to ten.
**The rules, which nobody tells you.** Some floors are one big plate, and darts fly along them for as long as anybody stands there. The darts come every half-second, from floor to ceiling, and nobody lives through more than a few steps of it. They can't go through a stone. A turn of a winch sends a stone to the next
place on its track at one metre a second, a little slower than you walk.

1. **The front hall, 6 by 20.** The prize is behind bars at the far end, and you can see it from the door. Eight metres in there's a plate across the whole width, under dead leaves.
   The darts come from **above the door you came in by**, so they hit you in the back. *This is most players' first death.* The leaves lie a finger higher over the plate, which you can see once you know to look. Jump it. The way on is a gap in the right-hand wall, just before the bars.
2. **The long lane, 30 by 4.** The whole floor is a plate, and the darts come from the far end. Turn the winch, and
   the stone starts to roll towards them. Walk behind it. The way out is on the left, just before the place where the stone stops, about 26 seconds along. Halfway there, a skeleton steps out of a niche **on your side of the stone**. *This is the second death.* You step sideways to get round him, and out of the stone's shadow. Kill him without leaving it.
3. **The guardroom, 8 by 16.** There are two more, one at each end, and no darts. This is a rest from thinking, though not from fighting.
4. **The crossing, 26 by 8. The hard one.** The floor is a plate again, apart from a safe corner where you come in. The gate is twenty metres down the left wall. It opens only while the first stop on the track, five metres out, has a great weight on it.
   There are two winches in the safe corner. One moves the great stone, which stops at that place and again just past the gate. The other moves a stone post on a sledge along the foot of the wall. It's narrow and shelters nobody, and it can only go as far as the gate, and only under it if the gate is open.
   Park the great stone on its first stop and the gate opens, with fifteen metres of darts between you and it. Send the stone on to shelter you, and the gate comes down as it leaves. **The answer:** great stone to the first stop; post along the wall and under the open gate, where it holds it up; then the great stone again, and walk behind it to the gate. Somebody in a niche beside
   the gate has been waiting all this time. Both stones can always be brought back, so a wrong try costs a minute, or your life if you try to run it.
5. **The mill, a ring 24 across.** One stone goes round and round by itself, once a minute. Four walls fire across the ring all the time, and the gaps between them are the only safe places. Two
   guards walk in the stone's shadow, and you have to join them. A lever in the middle stops it, but it rolls on for three metres first. The way out is under the fourth wall of darts. Stop the stone
   in front of it by pulling three seconds early.
6. **The stone-keeper's court, 14 by 14.** A big man in stone-scale works the winch himself. He sends the stone at you, walks behind it, and comes round either side. His blows are slow, and each ends with the hammer
   stuck in the floor. A lane of darts runs down one side of the room, and it hits him as well as you.
7. **The prize, 12 by 10.** A buckler of stone-scale that turns arrows and darts for as long as you walk and don't run. A winch here lifts the bars, and you step out into the hall where you started.

**Cover** is the whole dungeon. There's one kind, it moves, and everybody else wants it too. The guardroom is the only place where you don't need it.

**How it grows harder.** First there's a plate, then a stone to walk behind, then a stone with somebody to fight. Then there are two stones and an order, a stone that won't wait, and
a man who uses one against you. It's one idea all through, and every room changes one thing about it.

## 3. A small puzzle dungeon on a communion power: the Moulting House

![Plan](dungeon-plans/moulting-house.svg)

**In a sentence.** You can step out of your own skin and leave it standing there, and everything in this house was built to look for you.
**The power.** Shed Skin. Your skin stands where you leave it, with your shape and your weight, until you leave another or it's broken. **Who made it.** An
old tribe that tested its young here before they went out alone. **Where.** A Dangerous band. **Length.** Half an hour. **Deaths, very roughly.** Five to ten.
**Who's here.** The tribe's last three, an old woman and her two sons, Argonians with spears. They still keep the house and they want no strangers wearing its skins. **It's smaller than a real one.** The guide asks for seven rooms and six puzzles at least. This one has six rooms, to show how one idea grows.

1. **The pool, 12 by 10.** An old root lies in the water. Touch it, and you lie down and get up out of your own skin. Nobody explains any more than that. The gate is up only while something stands on the plate, which is at the other end of the room.
   Leave the skin there. Two darts break it three seconds later. The gate is ten metres away. Running takes two seconds. A crocodile in the pool comes up behind whoever stops to look.
2. **The hall of heads, 30 by 6.** Two stone heads at the far end spit darts every two seconds. They shoot at whatever is standing still, and at something moving only when nothing is. The skin takes three volleys, which is six seconds, and running the hall takes just under six.
   In a niche halfway along the first of the sons is waiting with a spear. Stop to fight and the heads have two of you to choose from. Leave one skin while you deal with the spear, and another for the run.
3. **The two pans, 8 by 10.** Two stone pans hang from one chain, nine metres apart, and a hatch in the floor hangs from it too. The hatch is
   open only while both pans are pressed, and it shuts in one second. It's beside the second pan. Put your skin there and stand on the first, and you have nine metres to run in a second, which can't be done. *The hatch kills anyone caught in it.*
   Put the skin on the far pan and stand on the near one, and you can step off into the hole.
4. **The cracked floor, 20 by 14.** A great stone hangs on a chain over the middle of the floor, which is cracked. The plate that holds the chain is right underneath it. The stone hangs low as you come in, and it goes up when you tread on the plate. It stays up while you're there, or while your skin is. One dart flies across the plate every ten seconds.
   Everybody tries to keep the skin whole. You have to want it broken. Leave it on the plate, stand well back and let the dart do its work. The stone comes down and goes through the floor, which leaves you a way down. The second son comes out of the corner while you wait. There isn't much floor to fight on. If you step off the plate yourself the stone falls just the same. It's four metres across and it lands in half a second, so you're under it.
5. **The long hall, 42 by 14.** You're down where the stone fell. It's lying on a stone track. The plate for the last gate is at one end of that track, thirty-six metres from the gate.
   Two heads watch the plate. Here they spit every second. A skin on it lasts four seconds. Even a sprint takes five. **The answer:** the stone weighs more than you do. Push it along onto the plate, with your skin left standing beside you so that the heads spit at that. The old woman comes down the hall with a long spear while you push.
6. **The prize, 14 by 10.** This is where the grown ones came out. The skins of everyone who passed are hanging here, and one is much too big. Behind it a hatch drops you outside, beside the door that you came in by. It opens only from this side. The power stays yours.

**Cover.** There isn't any to stand behind, in any room. The skin is your cover, because it's what gets hit in your place, and you have to decide where to leave it before you need it.

**The same house without a power.** Take the root away, and put clay figures as heavy as a person on stands by the door. Everything still works. It's
slower, because the player has to carry them.

## 4. A Dark Souls level: the Tolling Tower

![Plan](dungeon-plans/tolling-tower.svg)

**In a sentence.** Every forty seconds a bell tolls, and everybody you've killed stands up again.
**The one rule.** The dead of this tower rise at each toll. **The one change.** You reach the bell and cut it down. It falls through every floor you climbed, and they never rise again.
**Who.** The Kothringi buried their knights here. A band of hired necromancers has hung a bell of their own making to work the dead as guards; the lore says that
raising the dead is the worst crime an Argonian knows. The tolling is our invention. **Where.** A Deadly band. **Length.** An hour to an hour and a half. **Deaths, very roughly.** Fifteen, several
of them to the last fight. **Beds.** One in the camp outside and one hidden on the second level.
**Sound.** The bell is heard everywhere, from the road onwards. Inside, you find yourself counting.

| Area | What's there | What kills you | What the player who knows does |
|---|---|---|---|
| 1. The camp and causeway, 16 by 10 | A relic-hunter's camp with a bed. He won't go in. A door in the tower wall, barred from inside | At the first toll, two knights sit up out of the mud, one on each side and slightly behind | Crosses straight after a toll |
| 2. The gate hall, 14 by 14 | Three dead knights at a table | You beat all three and look round the room. The bell tolls. They are behind you | Kills one, runs for the stair, and lets the others be |
| 3. The round stair, 9 up | Two metres wide, no rail on the inside | At the second turn someone pushes a stone coffin down it | Steps into the niche. There's a knight in the niche, so he has to be killed first, on the turn before |
| 4. The urn gallery, 26 by 4 | Six curtained niches a side. The dead lie in some | They rise all together at the toll. **One is a living man with a knife**, and he comes out as you pass the third on the right, bell or no bell | Runs it in the forty seconds, and stops once, for him |
| 5. The outer ledge, 20 by 3, open sky | A knight's body with a good shield, at the far end | An archer opposite, a loose board in the middle (the only one with no moss on it), and the archer waits until you bend down | Goes for the archer first, by the climb under the ledge |
| 6. The raiser's chapel, 14 by 11 | A necromancer behind two fighters, with a hand bell | He rings it, and doesn't wait for the big one. You can't win while he lives | Goes through the middle and kills him. The fighters then stay down. The lever here lifts the bar on the camp's door: **the first short way back** |
| 7. The rope hall, 18 by 18 | The bell's rope comes down through it. Beams the width of a foot, over a drop. Three stone weights hang from the same rope | The weights swing across the beams for thirty seconds after each toll, and hang still for ten. Crossing takes sixteen at a walk, and running on them throws you off. A crossbow on the far side makes you hurry | Goes nine metres in one gap, stands behind the king post, and does the rest in the next |
| 8. The dry closet, 8 by 6 | Nothing points to it. Look over the edge of the last beam and there's a floor | | **The hidden bed** |
| 9. The ringers' quarters, 12 by 10 | Four living people, off duty: two asleep, one eating, one behind the cupboard | The one behind the cupboard | Creeps in and takes the sleepers, or shuts the door on them all. There is a list of who rings when, and one name on it is a child's |
| 10. The loft stair, 5 by 14 | Clean, straight, nobody. Every step is worn hollow except the top one | The top step gives way, and you land ten metres down **on the ringers' beds**. You live, and wake them | Jumps it |
| 11. The loft, a ring 20 across | The bell. The Ringer, a huge man with wax in his ears and the clapper for a hammer | Each toll staggers everybody but him, and that is when he swings | Rolls on the toll. When he's down, cuts the rope |
| Coming down | The bell goes through every floor, and through the gate hall into the vault. Its broken frame jams in the last hole. You climb down through the others | The dead lie still. The **living** are waiting instead: one stands in the niche opposite the one you remember | Trusts nothing that he learnt on the way up |
| 12 to 14. Under the tower | A stair down from the gate hall to a dark hall in knee-deep water, a long passage and a small bare room. There's no bell, and no sound at all | Nothing, for a whole minute. One man sits against the wall, and he only wants to know if it's over | |
| 15. The vault, a ring 26 across and 10 high | The bell lies cracked in the middle, where it fell. The knight-captain gets up from her chair | Below | |

**The outside of the tower.** It's 28 metres from the ground to the loft and 19 from the ledge, and an archer in a Deadly band can climb 42. So each floor sticks out a metre and a half beyond the one below, all the way round, and nobody gets up from the causeway or from the ledge to the loft. The climb under the ledge goes along the wall and not up it.

**Cover on the way up.** The causeway has none, so you run it. On the round stair it's one niche, with somebody in it. The urn gallery's curtains hide them and not you. On the outer ledge you can hang below the edge, out of the archer's sight. In the chapel the pews stop the necromancer's bolts and shut you in
with his two fighters. In the rope hall the king post is the only thing on the beams that stops a crossbow bolt, and it's also the only place to wait. The loft has nothing at all, because the bell is all round you.

**The knight-captain.** She is a person, a head taller than you, with a long spear and a silver shield. The bell was hung to hold her too, and nobody has rung it
for an hour. All times are first figures.

| What she does | How it looks | What to do | Then |
|---|---|---|---|
| Two thrusts and a wait | The spear drawn right back; the third comes late | Roll at the third and not the second | A second and a half to hit her |
| The sweep | Shield dropped to her side | Get in close, because the point is what hurts | Two hits |
| The shield charge | Two steps back, always from more than eight metres | Put the bell between you | She hits it, it rings, and she stands for three seconds with her head up |
| The thrown spear, below half health | She plants her feet | Sideways. It comes back to her hand | Nothing, if you were far away |
| The knights' chairs, once, at half | She strikes the bell herself. Two of her knights rise | They're weak. Kill them by her chairs, away from her | They don't come back |

**The way out.** Behind her chair a bolted door opens on a short stair, which comes up through a grave slab on the causeway beside the camp. It opens only from below.

**Using the room.** The bell is as high as your chest and never breaks. It stops the charge and the thrown spear, and her thrusts come over the top of it. Six stone chairs stand round the wall. A chair stops one charge or one spear and is gone, and two of them have knights in. So the wall is safe at the start and bare at the end,
and you finish at the bell.

She can be parried. The best place to fight her is near the bell and the worst is by the wall. **What it is worth:** her spear, which strikes the undead harder; her
silver collar for the relic-hunter, if you'd rather have his gold; and the last bell-ringer's name, which matters in the village.

## 5. A major dungeon: the Root Cistern

![Plan](dungeon-plans/root-cistern.svg)

**In a sentence.** A well 22 metres across, with water that you can set at three heights, and living roots that swell when they're wet.
**Who made it.** The old Argonians kept water here for a city that's gone. The roots came afterwards. **Where.** A Lethal band. **Length.** Two and a half to three hours. **Deaths, very roughly.** Twenty.
**The two mechanics.** *Water:* the inlet wheel fills the well to the top or lets it fall to the middle; the drain empties it. *Roots:* a wet root swells in five seconds, and you can watch it
do it. A root growing **in a doorway** shuts it when it's wet. A root growing **under a slab** lifts the slab when it's wet. That's all there is to know, and every room uses it.
**The found item.** The crank: the bronze handle that's missing from every wheel but one. You walk past four empty sockets before you get it.
**Keys.** Three small keys that fit any small door, and one great key. The small ones come one at a time with one door in reach, because the water already gives the player enough to choose.

**The well (2).** You come out on the upper ring with the water lapping at your feet. A stair winds round the wall and joins the three rings, and most of it is under water. Sixteen metres down through clear water there's a carved face as big as a house, and roots in
its mouth. That is where you're going. You can see six doors, and only one of them is open.

**First part: the well is full.**
- *3, the spillway, 14 by 8.* Water from the full well runs over the floor. Something big moves under it. A plate on the bottom drops a ram across the way, and the water runs a little smoother over it. There are two sockets in the wall and no handles.
- *4, the channel hall, 18 by 12.* Two spear-carrying Naga, one on each side of a dry stone channel. The **first small key** is on the one who runs away. A slab at the end won't move. The root under it is dry.
- *6, the keeper's walk, 16 by 8,* behind the small door on the other side. Two skeletons with mauls, in a passage too narrow to go round them.
- *7, the wheel room.* The one wheel that still has its handle. Someone is behind it. Shut the inlet, look through the slot in the wall, and watch the well fall eight metres. Doors come up out of the water, and the
  roots in the left-hand one shrink back while you watch.

**Second part: the well is half full.** The middle ring is out of the water now, and so is what lived in it.
- *8, the drowned chapel, 16 by 12.* Mud, pews and a crocodile between the pews. A stone spout high on the wall, with a socket under it.
- *9, the vestry, 12 by 12.* Leeches in the ceiling. The **second small key** is on a hook above a pool, and you see the ceiling in the pool if you look.
- *10, the pens, 12 by 10,* behind the other small door. The people who live here now keep two bog dogs. They let them out as the door opens.
- *11, the gallery of plates, 16 by 12.* Darts, two plates that are hard to see and a third that's harder, given away only by old dart scars on the wall opposite, and an archer who knows where all three are.
- *12, the basin, 20 by 18. The miniboss.* The gate drops behind you. The Keeper is a dead Naga three metres tall, and **he's using the crank as a club**. He swings it twice overhead and
  once along the ground. It sticks when he hits stone. Take it from him. The gate has a root under it and the root is dry. There's a socket in the wall. Fit
  the crank and turn it: the basin floods, the gate lifts, and the five things that were asleep in the mud wake up.

**Third part: the crank.**
- *The drain, on the middle ring.* You passed this socket on the way to the pens. Empty the well, and the face stands
  clear. Down on the floor a spider crab gets up from among the bones.
- *13, the silt hall, 12 by 16.* Mud to the knee and two mounds that breathe.
- *14, the root cellar, 14 by 12.* The **third small key**, held in a root. Hit the scarred one. It lets go of the key and of the ceiling net at the same time. The net is hung with silt and looks like more root, unless you follow the scarred one up.
- *Now the slab in room 4.* Its root is dry, and only a **full** well feeds the channel. Shut the drain, go up the stair to the spillway, and use the crank on both sockets: one opens the inlet from here, so there's no walk back to the wheel, and the other opens the channel. The well fills, the channel
  runs, the root drinks, the slab goes up, and the small door is behind it.
- *5, the great key's hall, 16 by 14.* A second Keeper, faster, with two mauls, on a floor that's half under water. Behind him hangs the **great key**. When you lift it off, the door starts to come down. The crank is a metre and a half of bronze, and it will hold a door up if you wedge it there. Crawl under, and pull it out after you.
- *The last lock.* The face has a root **in its mouth**, which has to be dry, and a slab in front of it with a root **underneath**, which has to be wet. Both are at the
  bottom of the well. Empty it, and the mouth opens and the slab stays down. Fill it, and the slab lifts under sixteen metres of water with the mouth shut. **The answer** is the spout in the
  drowned chapel, which pours down the wall onto the slab's root and nowhere else. It runs from a tank that fills only when the well is full, and it empties in twenty seconds. So fill the well, shut the inlet, drain it, turn the spout, and run. It's about seventy metres, thirteen seconds without a stop: round the ring, down the stair, past the crab if you left it alive, and under the slab before the root dries.
  A lever inside lifts the slab from behind, so nobody is shut in between it and the face.

**16, the court, 34 across and 12 high. The boss: the cistern's mother,** a crocodile eight metres long. There are three flat stones that come up to your chest, and a socket at each side, set back in a niche. It's a fight in three stages, and each has its own health, so what you did in the last one is done.

| Stage | What she does | What you do |
|---|---|---|
| **1. The wave.** Flooded to the waist | You see only the wave. She takes long straight runs, then rolls | Stand on a stone. She comes up to take you off it, with her throat showing for two seconds. When she's had enough she goes to the bottom and stays there, and the court is quiet. Nothing more happens until you drain it |
| **2. On the floor.** Drained, by the crank | Slow, with armour on her back. She sweeps with her tail, always to the side she isn't looking at, and snaps twice. Each time she's hurt badly she puts herself between you and the nest | Stay behind the shoulder. After the second snap she rests her jaw on the floor |
| **3. The broken wall.** She goes through the wall of the court and is gone for five seconds | She comes back with the water, through the hole, and it returns every forty seconds for good. She fights as in the first stage while it's high and as in the second while it's low, and two of her young come in with every wave | Choose which socket to be at when it does. Turning it takes two seconds, and she knows where you're going |

**Using the room.** The three stones do a different job in each stage. In the wave they're the only places to stand, and she takes you off them. On the drained floor they're walls: her tail stops at one, and her jaws come over it. When she breaks through, blocks from the wall lie across the court and stop the first rush
of each wave. She smashes a stone or a block every time she misses you against it, so it's worth choosing which. The niches never break. They're too narrow for her and just right for her young, and you have to stand in one to turn the crank.

A very good player can finish the first stage quickly. After that nobody gets further until they think of the crank.

**17, the way out.** The crank stays yours: it's a heavy club, and there are three other old waterworks in the province with sockets in the wall. The prize is on the
mother's nest. Behind it is the old workmen's hoist. Turn the crank in its socket and it lifts you straight up to a false wall in the first room, which opens only from this side.

**What the found item did.** It opened the room where you got it, then the drain, the inlet, the channel and the spout. It held up a door, and it changed the last fight. You had walked past four of its sockets before you owned it.
**What can't go wrong.** The program played 1805 states of this dungeon, and the end can be reached from every one. It found one fault that reading had missed: a player who was under the slab when the water ran out was shut in. That's why there is a lever inside.
**What would spoil it.** Walls that can be climbed between the rings. The rings stick out and the walls between them overhang the climber, so nobody can.

## 6. A stealth dungeon: the Cliff of Doors

![Plan](dungeon-plans/cliff-of-doors.svg)

**This is one stretch, not a whole dungeon.** It shows how to write each room and time each crossing. A real stealth dungeon has two or three times as many rooms, and more kinds of problem. Section 7 of the guide says how big, and how it builds.

**In a sentence.** Two crews of smugglers share four rows of old tombs in a sea cliff, and each watches the other more closely than it watches the water.
**Who's here.** Ten people. The sea crew has the cave and the lowest row. The upper crew has the top two rows, and has blocked the stair between them with grave slabs because it doesn't trust the others. Hackwings nest in the rows between.
**Where.** A Dangerous band. **Length.** About six minutes for somebody who makes no mistake, and forty minutes or so for everybody else. **Deaths, very roughly.** Five to ten: the lintel, the birds, and every time somebody sees you in the wrong place.
**The prize.** The upper boss's chest, in the last room.

Times assume a new character in light clothes with no spells, who creeps at 0.67 metres a second. Guards walk at 1.14. How far off a guard notices you is worked out from the game's formula, and hasn't been tried in the game yet.

| Area | Who watches, and how | How you get through | What's new |
|---|---|---|---|
| 1. The arch, 8 by 6 | Nobody. They watch for boats | Swim under the arch, ten metres in one breath, and come up behind a moored hull. Look at the hall for as long as you like | You found the way they don't watch |
| 2. The bale hall, 26 by 16 | A loader walks the far side, stops eight seconds at a stove, and walks back: 54 seconds in all | Three stacks of bales in a line, with two gaps. Creep from one to the next while his back is turned | The gaps are the puzzle. His strongbox is right beside the stove, if you're greedy |
| 3. Row one, a passage 28 by 2.5 | A watcher walks the whole length, listens for fourteen seconds, and comes back: 65 seconds | There are open graves off the passage. Follow him to the second, let him pass you, and next time follow him to the third | Standing in a doorway doesn't hide you. Standing beside it does |
| 4. The broken ledge, 12 long | A sleeping hackwing, and a loose lintel | Creep, then stand and climb six metres to row two. The lintel falls on anyone who walks under it, and a thin line of fresh stone dust on the ledge is all that says so. Go round its outer edge | The first death most players have here, and no guard was needed |
| 5. The bones, a passage 24 by 3 | Three hackwings asleep over a floor of old bones | Wind comes through the open doors for ten seconds and drops for twelve. The grave cloths lift as it starts. Cross one stretch of bones in each gust, and stand on the bare slab between | Nobody to watch. You're timing the building |
| 6. The stair man, 18 by 12 | One man under a lamp at the foot of the stair, facing you. He never leaves. Every 48 seconds he turns his back to trim the lamp, for fourteen | Creep along the coffins as far as the last one while he faces you, and cross seven metres of open floor while his back is turned. You have three seconds to spare | One man, nowhere to hide for the last stretch, and a count to learn |
| 7. The top row, 28 by 2.5 | A walker, 75 seconds round, and two more behind a shut door who will hear you hurry | Row one again, with smaller gaps. This time you go the opposite way to him | What you learnt in 3, done properly |
| 8. The boss's room, 18 by 10 | The boss, ten seconds at his table, fourteen at the window, and back | Three stone screens. The second is only safe while he's walking to the window, so you can't stop there. Then the chest, with fourteen seconds to open it and get to the stair | Everything together, and you can see the prize the whole time |
| 9. The way out | A lookout by a fire, facing the land | Lift the bar on the landward door. It stays open | Next time you can leave this way from anywhere on the top row |

**If you're seen.** They come for you. The one who saw you is first, and if you kill him quickly it may end there. Otherwise his own crew comes, and the other crew doesn't. In the bale hall that's three more and the sea is behind you. On the
top row it's three and the boss. After they've searched and found nothing, they go back to their rounds. The dead stay dead, so the next try is easier.

**Cover.** It gets thinner all the way: bales as high as your head, then open graves, then a row of coffins to creep along, then three screens with an armed man between them. The broken ledge has none, because the danger there isn't somebody looking.

**The face of the cliff.** The six metres from the broken ledge to row two are the only part that can be climbed. Above and below them the rock leans out over the sea, or somebody could go straight up to the boss's window and miss three areas.

**For somebody who would rather fight.** All ten at once would kill anybody of the right level. They come as four and then six, and in every room there's a place to stand. In the bale hall it's the gap between two stacks, where they reach you two at a time. On row one, catch the watcher before he gets
to the stair, or he fetches the rest. The stair man has a bow and the high ground, and the coffins cover you for eleven metres before you have to charge. The top row is the big fight, in a passage where two can't pass. The boss is last, among his own screens.

**The same place with other tools.** A thrown voice makes the stair man turn round when you choose. An arrow puts his lamp out, and he goes to light it. An invisible player can skip a room or two, though the bones still crack underfoot. Killing somebody from behind works too, and then his
round has nobody on it.
