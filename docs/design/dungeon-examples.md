# Five dungeons worked through

One finished design for each kind of dungeon in [dungeon-design](dungeon-design.md), and a second small puzzle dungeon to show a communion
power at work. **None of these is a place in the game.** They show how much a design has to say, and no agent copies one: a dungeon that
has a bell in a tower, or stones on tracks, is already taken.

The plans are drawn, and the play is proved, from one file, `newworld/proposals/issue-166/dungeon-examples.json`, by
`tools/newworld/dungeon_plan.py`. The program goes through every order in which a player could pull the levers and use the keys. In all of these the end
can always be reached, and no essential step can be left out. Distances are in metres. The speeds behind the timings are the game's own, from its files: a person walks
at 1.1 metres a second, runs at 5.3, sprints at 7.1, creeps at 0.7 and runs crouched at 3.2
([measured](../research/dungeon-design/v2/skyrim-measured.md), section 8). Every other time is a first figure, to be changed when it is tried.

## 1. A plain dungeon: the Pitch Cut

![Plan](dungeon-plans/pitch-cut.svg)

**In a sentence.** Pitch-boilers dug too far and broke into an old tomb, and their foreman barred the gate on his own men.
**Where.** A low danger band, in peat country. **Length.** About twenty minutes. **Deaths expected.** Two or three, most of them in rooms 3 and 5.
**Looks and sounds.** Black timber, dripping pitch, orange lamps; then grey stone, ankle water and no lamps at all. The boilers sing at their work, and
you can hear it from room 2. In room 6 you notice that you can't hear it any more.

| Room | What you see | What happens | What you learn or gain |
|---|---|---|---|
| 1. The shed, 8 by 7 | A cold hearth, four bunks, a door standing open | A lookout stands in the corner behind the door and hits you as you walk in | People here hide round corners |
| 2. The ledge, 10 by 14 | A shaft 16 metres across with black water at the bottom. Over it, a lit store behind a raised bridge, and the strongbox | An archer in the store's window shoots as soon as you step out | You've seen the prize, and you can't stay here |
| 3. The cut stair, 16 long, falling 8 | Steps shining with pitch, and a dead man at the foot | There is a cord across the third step from the bottom, black on black. Rocks come down on anyone who runs from the archer | Look at the dead man: he lies face up, looking at the crate |
| 4. The boiling hall, 16 by 12 | A vat, a hanging lamp, a floor that shines, three men singing | The shine is oil. Shoot the lamp and the hall burns. Fight on foot instead, and a fourth man gets up from behind the barrels | A key on the biggest man, for room 9 |
| 9. The bunk cave, 12 by 8 | A locked door off the hall | Nobody. The foreman's tally book has four names crossed out, on a day when nobody left | The story, a purse, and something to say to the foreman |
| 5. The gas gallery, 22 by 3 | The air shivers, and the props are burnt | When you're ten metres in, a man with a torch comes at you from the far end. He gets there and so does the gas | Wait at the mouth. He blows himself up |
| 6. The breach, 4 by 12 | Timber stops and carved stone begins. Three workers lie face down, all pointing back the way they came | Two skeletons stand up in the niches **after** you have passed | The tomb is awake. The workers were running from it to a barred gate |
| 7. The tomb, 14 by 14, 8 high | A stone bed, a water channel, a shelf four metres up with a frightened man on it | A six-metre centipede comes out from under the bed. It takes long, straight runs at you and turns slowly | Stand across the channel and hit it as it turns |
| 8. The store, 10 by 12 | The strongbox, the last archer with his back to you, the bridge lever | He turns round when the hoist creaks | The prize. Lower the bridge and the door is ten seconds away |
| 10. The sump, 18 by 14, under the shaft | Only for those who jump off the ledge. Black water with crocodiles in it, and a drowned man's satchel | Two crocodiles. A crack at the far end climbs into room 6 | A silver brooch, and a way round the hall and the gas |

**The turn.** The man on the shelf in room 7 is the foreman. They will let down the hoist to the store if you kill the beast. If you have read
the tally book, you can say so. He offers you half, or he fights you, or you can climb up and take the hoist without him. The strongbox holds a decent
short sword and the wages of four dead men, with their names on the packets. Two of their families live in the nearest village.

**Why it is worth having.** No puzzle anywhere. There are nine different things to do in ten rooms, a sight of the end from the second
room, a fire you can start, a fool who does your work for you, a way down for the reckless, and somebody to be angry with.

## 2. A small puzzle dungeon: the House of Sliding Stones

![Plan](dungeon-plans/stone-lanes.svg)

**In a sentence.** The walls spit darts, and the only cover is a stone as big as a cart that runs on a track.
**Who made it.** The old Argonians, whose floor plates and darts are in the lore. The tracks and winches are ours. **Length.** Half an hour. **Deaths expected.** Eight to twelve.
**The rules, which nobody tells you.** Darts fly down a lane for as long as anything stands on its plate. A stone stops them. A turn of a winch sends a stone to the next
place on its track at one metre a second, a little slower than you walk.

1. **The front hall, 6 by 20.** The prize is behind bars at the far end, and you can see it from the door. Eight metres in there's a plate across the whole width, under leaves.
   The darts come from **above the door you came in by**, so they hit you in the back. *First death.* The plate is the one slab with no moss
   on it. Jump it. The way on is a gap in the right-hand wall, before the bars.
2. **The long lane, 30 by 4.** The whole floor is one plate, and the darts come from the far end without stopping. Turn the winch, and
   the stone starts to roll towards them. Walk behind it. It takes thirty seconds. Halfway along, a skeleton steps out of a niche **on your side of the stone**. *Second
   death*: you step back to fight properly, and out of the shadow. Kill him without giving ground.
3. **The guardroom, 8 by 16.** Two more, one at each end, and no darts. A rest from thinking, though not from fighting.
4. **The crossing, 26 by 8. The hard one.** The gate is in the middle of the left wall. It opens only while there's weight on the plate opposite, and that plate also
   starts the darts. You have two winches in a safe corner and two stones on one track. The first stone can stand on the plate, or at the crossing in front of the gate,
   where it shelters you. The second can only run to the gate itself, and it can't get past a stone at the crossing. If you put the first stone on the
   plate, the gate opens and the darts kill you on the way to it. If you put it at the crossing, you're safe and the gate is shut. **The answer:** first stone to
   the plate; second stone through the open gate, where it stops under it and holds it up; first stone back to the crossing; then walk. A man
   in a niche by the gate has been waiting the whole time. Every stone can always be brought back, so a wrong order costs a minute.
5. **The mill, a ring 24 across.** One stone goes round and round by itself. Four dart walls fire across the ring whenever it passes. Two
   guards walk in its shadow, and you have to join them. A lever in the middle stops it, but it rolls on for three seconds first. The way out has darts across it. Stop the stone in
   front of the way out, by pulling three seconds early.
6. **The stone-keeper's court, 14 by 14.** A big man in stone-scale who works the winch himself. He sends the stone at you, walks behind it, and comes round either side of it. His blows are slow, and each ends with the hammer
   stuck in the floor. The dart lane runs down one side of the room, and it doesn't care who's in it.
7. **The prize, 12 by 10.** A buckler of stone-scale that turns arrows and darts for as long as you walk and don't run. A winch here lifts the bars, and you're beside the front door.

**What grows harder.** A plate; a stone to walk behind; a stone and somebody to fight; two stones and an order; a stone that won't wait;
a man who uses it against you. It is one idea all through, and every room changes one thing about it.

## 3. A small puzzle dungeon on a communion power: the Moulting House

![Plan](dungeon-plans/moulting-house.svg)

**In a sentence.** You can step out of your own skin and leave it standing there, and everything in this house was built to look for you.
**The power.** Shed Skin. Your skin stands where you leave it, with your shape and your weight, until you leave another or it is broken. **Who made it.** An
old tribe that tested its young here before they went out alone. **Length.** Twenty-five minutes. **Deaths expected.** Six to ten.

1. **The pool, 12 by 10.** An old root lies in the water. Touch it, and you lie down and get up out of your own skin. That is all the explaining there is. The gate beyond
   is up only while something stands on the plate. Leave the skin there. As it settles, a crocodile comes out of the pool, takes the skin for you and
   breaks it in three seconds. The gate is ten metres away.
2. **The hall of heads, 30 by 6.** Two stone heads at the far end spit at whatever stands nearest to them, every two seconds. The skin takes two volleys. After that they look for you. Leave it well
   forward, then run: thirty metres takes just under six seconds. In the niche halfway along there's a man with a spear, and he isn't fooled.
3. **The two pans, 8 by 10.** Two stone pans hang from one chain, and the shutters over the way down hang from it too. They open
   only while both pans are pressed. You have one body and one skin. Stand on the pan beside the hatch and you can step off into the hole
   as the shutters close. Put your skin on that one and stand on the other, and you're six metres from a hole that shuts in a
   second. *It cuts people in half.*
4. **The hungry one, 20 by 14.** A haj mota that has been fed on skins for as long as it has lived. It goes to a skin before it goes to you. It eats it,
   then lies down where it stands and sleeps for twenty seconds. The floor in the middle is cracked. Leave the skin there, and don't be on it.
   A second spearman comes out of the corner while you watch.
5. **The long hall, 42 by 14.** You're down where it fell, and it's angry. The plate for the last gate is thirty-six metres from the gate.
   Two heads watch the plate. A skin on it lasts four seconds, and even a sprint takes five. **The answer:** let the beast come to the skin. It eats, lies down on the plate and
   sleeps, and it weighs more than you do. The heads spit at the beast. You have twenty seconds, less however long it puts up with that.
6. **The prize, 14 by 10.** The place where the grown ones came out. The skins of everyone who passed are hanging there, and one is much too big. You keep the power for good.

**The same house without a power.** Take the root away, and put three clay figures on stands by the door, heavy enough to press a plate. Everything still works. It
is slower, because the player carries them, and there's no moment like the first one.

## 4. A Dark Souls level: the Tolling Tower

![Plan](dungeon-plans/tolling-tower.svg)

**In a sentence.** Every forty seconds a bell tolls, and everybody you've killed stands up again.
**The one rule.** The dead of this tower rise at each toll. **The one change.** You reach the bell and cut it down. It falls through every floor you climbed, and they never rise again.
**Who.** The Kothringi buried their knights here. A band of hired necromancers has hung a bell of their own making to work the dead as guards; the lore says that
raising the dead is the worst crime an Argonian knows. The tolling is our invention. **Length.** An hour to an hour and a half. **Deaths expected.** Twenty or more, and five
of them to the last fight. **Beds.** One in the camp outside and one hidden on the second level.
**Sound.** The bell is the level. You hear it from the road. Inside, you count.

| Area | What's there | What kills you | What the player who knows does |
|---|---|---|---|
| 1. The camp and causeway, 16 by 10 | A relic-hunter's camp with a bed. He won't go in. A door in the tower wall, barred from inside | At the first toll, two knights sit up out of the mud, one on each side and slightly behind | Crosses straight after a toll |
| 2. The gate hall, 14 by 14 | Three dead knights at a table | You beat all three and look round the room. The bell tolls. They are behind you | Kills one, runs for the stair, and lets the others be |
| 3. The round stair, 9 up | Two metres wide, no rail on the inside | At the second turn someone pushes a stone coffin down it | Steps into the niche. There's a knight in the niche, so he has to be killed first, on the turn before |
| 4. The urn gallery, 26 by 4 | Six curtained niches a side. The dead lie in some | They rise all together at the toll. **One is a living man with a knife**, and he comes out when he likes, from the third on the right | Runs it in the forty seconds, and stops once, for him |
| 5. The outer ledge, 20 by 3, open sky | A knight's body with a good shield, at the far end | An archer opposite, a loose board in the middle, and the archer waits until you bend down | Goes for the archer first, by the climb under the ledge |
| 6. The raiser's chapel, 14 by 11 | A necromancer behind two fighters, with a hand bell | He rings it, and doesn't wait for the big one. You can't win while he lives | Goes through the middle and kills him. The fighters then stay down. The lever here lifts the bar on the camp's door: **the first short way back** |
| 7. The rope hall, 18 by 18 | The bell's rope comes down through it. Beams the width of a foot, over a drop. Three stone weights hang from the same rope | At each toll the weights swing across the beams. A crossbow on the far side makes you stop | Crosses in two runs, and stands behind the king post for the toll between them |
| 8. The dry closet, 8 by 6 | Nothing points to it. Look over the edge of the last beam and there's a floor | | **The hidden bed** |
| 9. The ringers' quarters, 12 by 10 | Four living people, off duty: two asleep, one eating, one behind the cupboard | The one behind the cupboard | Creeps in and takes the sleepers, or shuts the door on them all. There is a list of who rings when, and one name on it is a child's |
| 10. The loft stair, 5 by 14 | Clean, straight, nobody | The ninth step gives way, and you land ten metres down **on the ringers' beds**. It doesn't kill you | Jumps it |
| 11. The loft, a ring 20 across | The bell. The Ringer, a huge man with wax in his ears and the clapper for a hammer | Each toll staggers everybody but him, and that is when he swings | Rolls on the toll. When he's down, cuts the rope |
| Coming down | The bell goes through every floor. You climb down through the holes | The dead lie still. The **living** are waiting instead: one stands where the third niche was, on the left this time | Trusts nothing that he learnt on the way up |
| 12 to 14. Under the tower | A dark hall in knee water, a long passage, a small bare room. No bell. No sound at all | Nothing, for two whole minutes. One man sits against the wall, and he only wants to know if it's over | |
| 15. The vault, a ring 26 across and 10 high | The bell lies cracked in the middle. The knight-captain gets up from her chair | Below | |

**The knight-captain.** She is a person, a head taller than you, with a long spear and a silver shield. The bell was hung to hold her too, and nobody has rung it
for an hour. All times are first figures.

| What she does | How it looks | What to do | Then |
|---|---|---|---|
| Two thrusts and a wait | The spear drawn right back; the third comes late | Roll at the third and not the second | A second and a half to hit her |
| The sweep | Shield dropped to her side | Get in close, because the point is what hurts | Two hits |
| The shield charge | Two steps back, always from more than eight metres | Put the bell between you | She hits it, it rings, and she stands for three seconds with her head up |
| The thrown spear, below half health | She plants her feet | Sideways. It comes back to her hand | Nothing, if you were far away |
| The knights' chairs, once, at half | She strikes the bell herself. Two of her knights rise | They're weak. Kill them by her chairs, away from her | They don't come back |

She can be parried. The best place to fight her is near the bell and the worst is by the wall. **What it is worth:** her spear, which strikes the undead harder; her
silver collar for the relic-hunter, if you'd rather have his gold; and the last bell-ringer's name, which matters in the village.

## 5. A major dungeon: the Root Cistern

![Plan](dungeon-plans/root-cistern.svg)

**In a sentence.** A well 22 metres across, with water that you can set at three heights, and living roots that swell when they're wet.
**Who made it.** The old Argonians kept water here for a city that's gone. The roots came afterwards. **Length.** Two and a half to three hours. **Deaths expected.** Twenty-five or more.
**The two mechanics.** *Water:* the inlet wheel fills the well to the top or lets it fall to the middle; the drain empties it. *Roots:* a wet root swells in five seconds, and you can watch it
do it. A root growing **in a doorway** shuts it when it's wet. A root growing **under a slab** lifts the slab when it's wet. That's all there is to know, and every room uses it.
**The found thing.** The crank: the bronze handle that's missing from every wheel but one. You walk past four empty sockets before you get it.
**Keys.** Three small keys that fit any small door, and one great key.

**The well (2).** You come out on the upper ring with the water lapping at your feet. Sixteen metres down through clear water there's a carved face as big as a house, and roots in
its mouth. That is where you're going. You can see six doors, and only one of them is open.

**First part: the well is full.**
- *3, the spillway, 14 by 8.* Water from the full well runs over the floor. Something big moves under it: a plate on the bottom drops a ram across the way. A socket with no handle.
- *4, the channel hall, 18 by 12.* Two spear-carrying Naga, one on each side of a dry stone channel. The **first small key** is on the one who runs away. A slab at the end won't move. The root under it is dry.
- *6, the keeper's walk, 16 by 8,* behind the small door on the other side. Two skeletons with mauls, in a passage too narrow to go round them.
- *7, the wheel room.* The one wheel that still has its handle. Someone is behind it. Shut the inlet, look through the slot in the wall, and watch the well fall eight metres. Doors come up out of the water, and the
  roots in the left-hand one shrink back while you watch.

**Second part: the well is half full.** The middle ring is out of the water now, and so is what lived in it.
- *8, the drowned chapel, 16 by 12.* Mud, pews and a crocodile between the pews. A stone spout high on the wall, with a socket under it.
- *9, the vestry, 12 by 12.* Leeches in the ceiling. The **second small key** is on a hook above a pool, and you see the ceiling in the pool if you look.
- *10, the pens, 12 by 10,* behind the other small door. The people who live here now keep two bog dogs. They let them out as the door opens.
- *11, the gallery of plates, 16 by 12.* Darts, two plates you can see and one you can't, and an archer who knows where all three are.
- *12, the basin, 20 by 18. The miniboss.* The gate drops behind you. The Keeper is a dead Naga three metres tall, and **he's using the crank as a club**. He swings it twice overhead and
  once along the ground. It sticks when he hits stone. Take it from him. The gate has a root under it and the root is dry. There's a socket in the wall. Fit
  the crank and turn it: the basin floods, the gate lifts, and the five things that were asleep in the mud wake up.

**Third part: the crank.**
- *The drain, on the middle ring.* The first socket you passed. Empty the well. The gate to the spillway drops shut above you, because its root has dried. The face stands
  clear. Down on the floor a spider crab gets up from among the bones.
- *13, the silt hall, 12 by 16.* Mud to the knee and two mounds that breathe.
- *14, the root cellar, 14 by 12.* The **third small key**, held in a root. Hit the scarred one. It lets go of the key and of the ceiling net at the same time.
- *Now the slab in room 4.* Its root is dry, and only a **full** well feeds the channel. Shut the drain, go up and open the inlet, go back to the spillway, and use the crank there. The channel
  runs, the root drinks, the slab goes up, and the small door is behind it.
- *5, the great key's hall, 16 by 14.* A second Keeper, faster, with two mauls, on a floor that's half under water. Behind him hangs the **great key**.
- *The last lock.* The face has a root **in its mouth**, which has to be dry, and a slab in front of it with a root **underneath**, which has to be wet. Both are at the
  bottom of the well. Empty it, and the mouth opens and the slab stays down. Fill it, and the slab lifts under sixteen metres of water with the mouth shut. **The answer** is the spout in the
  drowned chapel. Empty the well first, then use the crank on the spout, and one stream runs down the wall to one root.

**16, the court, 30 across and 12 high. The boss: the cistern's mother,** a crocodile eight metres long. There are three flat stones to stand on, and a socket at each side.

| Part of the fight | What she does | What you do |
|---|---|---|
| Flooded to the waist | You see only the wave. She takes long straight runs, then rolls | Stand on a stone. She comes up to take you off it, with her throat showing for two seconds |
| Drained, by the crank | Slow, with armour on her back. She sweeps with her tail, always to the side she isn't looking at, and snaps twice | Stay behind the shoulder. After the second snap she rests her jaw on the floor |
| Below half | She breaks the wall and the water comes back every forty seconds, for good | Choose which socket to be at when it does. Turning it takes two seconds, and she knows where you're going |

Anyone can beat her in the water if they're good enough. The crank is what makes it fair.

**17, the way out.** The crank stays yours: it's a heavy club, and there are three other old waterworks in the province with sockets in the wall. The prize is on the
mother's nest. A stair goes up to the door you came in by.

**What the found thing did.** It opened the gate of the room where you got it, then the drain, the channel, the spout, and the fight. Five uses, in four different ways, and four of the sockets had been in plain sight.
**What can't go wrong.** The program played 849 states of this dungeon. From every one the end can be reached. No key can be spent on the wrong door in a way that shuts you out.
**What would spoil it.** Walls that can be climbed between the rings. They lean inwards and the rings stick out, so nobody can.
