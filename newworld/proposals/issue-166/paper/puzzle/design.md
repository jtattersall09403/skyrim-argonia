# Sunstone Spire: a small puzzle dungeon on paper

**In a sentence.** One burning stone lights the whole place, and a winch only ever pulls it towards you. Its light opens the doors, and it kills whoever stands in it.

This is a proposal. No place record, quest or lore has been changed. The plans are in squares of one metre. `puzzle.js` is the game to play on paper. `spire.py` holds every wall, door and eye (its figures are in `spire.json`), works out where the light falls, plays every gallery in every order, and writes `plan.json` for the plan checker, which finds no fault. `maps.txt` shows each gallery with the light in each of its places.

## 1. What it is

**Kind.** Small puzzle. **Danger band.** Dangerous (D3), for a player of about level 25. **Length.** 12 minutes for somebody who knows every answer, 60 to 90 for everybody else. **Areas.** Nine. **Deaths, very roughly.** Six to twelve, half of them in the light.

**What the record says, and what is kept.** A stepped pyramid stands on the sea bed off Yobesh, and its yellow glass windows are lit. The top step is waist-deep in the sea. Four posts stand there round an altar and a basin of Hist sap, which the divers of Bell Station refill. A door behind the altar opens on a dry stair, carved with the tribe raising a stone on its chains. Inside is one great hollow with terraces round it. The sun stone hangs in it on four bronze chains, over a floor of sand. The walls tick with heat. Wardens lie where they dried. Five giant lizards live there, the largest on the sand under the stone. A warden's bronze rod with a chip of the stone lies on the terrace level with it, and the temple's chest is on the sand. All of that stays. The only thing added is the machinery, which issue 166 had already asked for: "The chains that carry the sun stone can still be worked. Different doors open as its light falls in different places."

### The seven answers

1. **What will somebody tell a friend?** "I had to leave my only bit of shade hanging on a wall and run home without it."
2. **The best moment, and where.** The low gallery. You've brought the sun to the one place that opens the way out, and you're standing four metres from the open door, behind another door that the same light has just shut.
3. **What it looks like from the door, how it's lit, and the shape that's only here.** A square walk round a hole 27 metres across, with a white-gold star hanging in the hole on four chains. Every upright thing throws a shadow as hard as a wall, and all the shadows point away from the star like the petals of a flower. When the star moves, the whole flower turns.
4. **What it sounds like, and where the sound stops.** Stone ticking as it heats and cools, quicker on the lit side. Chains. The ticking stops under the terrace, where it's cold, and that's how you know you're somewhere a lizard doesn't want to be.
5. **Who's in it, and what they want.** Three dead wardens who wanted to go home. Lizards that want to be warm.
6. **The prize, and would you walk back for it?** A staff that throws the sun's fire, a bronze mirror shield, and a chest of vakka stones and gold. Yes, for the staff.
7. **What does the player do here that they don't do anywhere else?** They pull the most dangerous thing in the building towards themselves, and decide where to be standing when it comes.

### The story in the things

Nobody tells it, and nothing written explains it.

- **The Stair of the Haulers.** Relief after relief shows people pulling on chains. Nobody pushes. In each one the stone is on the side of the people who pull.
- **Three pegs** on a wall by the lower cell, each the size of a shield, each with a different claw mark cut over it. One shield still hangs there. The second is in the hands of a dead warden on the middle gallery. The third is on the sand, under the largest lizard's chin. So the three of them died in three places, and you find out in what order: the one on the gallery was on their way out, and the one on the sand had gone down to see to the lizards.
- **A lizard's egg tooth and a clay dish** in the upper cell. The dish has a small lizard drawn on it. They fed the first one. It came down the chain hole in the crown when it was as long as a hand, and it's been too big to leave for three hundred years.
- **Every dead warden** has an arm across their face.

## 2. The rules of the light

They're never told. Each one is met first where it costs least.

**The stone.** It's half a metre across and hangs level with whichever gallery it lights. It can be in three places in the upper two galleries and nine in the lowest, always seven metres apart. The place in the middle is called 0,0 here; the first figure counts east and the second south.

**The light burns.** It takes 12 health a second from the first moment, the same every second. At a little over one second your sleeve smokes, and after two seconds in one go you catch fire and die, whatever your level. Two seconds in shade put you right again. So a run of 5 metres costs about 11 health, a sprint of 5 metres about 8, and nobody runs further than 10. Fire resistance and frost spells don't help. Potions do, but not after the second second. Light through glass, and any other light, doesn't burn.

**A winch pulls the stone one place towards itself.** You turn it for a second, the chain runs, and three seconds later the stone hangs seven metres nearer. It never lets out. Every winch stands behind a stone hood, so you're always safe while you turn it, and that's worth noticing: the wardens expected to be standing next to the sun. When the stone can't come nearer, the winch gives a quarter turn and stops dead.

**The doors have eyes.** Each door is a bronze slab as wide as a passage, and a line of bronze runs along the floor and up the wall from it to its eye, a glass as big as a fist under a small stone hood, 2.3 metres up. The hood is why an eye sees the stone in some places and not in others. The hood opens towards those places and no others, and anybody who stands under it can see which.

**The wardens could see how their eyes stood.** On the back of every winch's hood, facing whoever turns it, a square as wide as a hand is cut in the stone, with a glass bead where each eye of that gallery is. A bead glows while the light is on its eye. It doesn't show which slab an eye belongs to: only the bronze lines do. So you can see at once what a turn has done, and with the way a hood opens you can work out what the next one will do.

**The way down is marked.** The slab that leads to the next gallery has a frame of small carved figures, all walking downward, like the figures on the first stair. It can be seen across the hollow. From the upper walks the lower ones and the chest on the sand can be seen through the lattice.

- **A yellow eye's door is open while the light is on the eye.**
- **A black eye's door is open while it isn't.**
- The slab drops in half a second. If you're under it, that's 88 health, and you're thrown clear on the side you came from. *The sign:* the floor under every slab is scored by its edge, and at the first one there's a dried forearm on the far side, cut off square.

**The warden's shield.** Bronze, waxed black behind, a metre high. Held up towards the stone it makes shade as big as you are, but only at a walk, with nothing else in your hands. There's a hook over every eye, and the shield's grip fits it. Hung there, it keeps that eye dark. So the shield can shade you or it can shade an eye, and never both. Other shields don't have the grip, and heat through in a second. The shield can't be lost: if you leave the building without it, it's back on its peg.

**The lizards are cold-blooded.** In the light they're fast, and the hide of a small one is so hard and hot that a blow does half its work. After three seconds in shade a small one slows to a walk, after about four it turns back for the light to warm itself, and after seven it stops, wherever it is, stiff as wood, and any blow does three times the harm. Three seconds of light wake it. So you don't fight one where it lies, on a floor that burns you: you back five metres or more into a shadow and let it follow, or stand between it and the light, or turn a winch and take the light off it. The Sunfed is so big that it cools more slowly: six seconds, seven and ten.

**What isn't there.** No timer, no count of moves, nothing to reset. The machinery goes anywhere it could go before. In every gallery, from every state you can get into, you can still get out (section 9).

## 3. The plan

Every level is 37 metres square. The walk is five metres wide and goes right round. The hollow in the middle is 27 metres across from lattice to lattice. Letters: `#` stone, `:` bronze lattice from floor to roof, which you can see and be burnt through but not pass, `y` a door with a yellow eye, `b` a door with a black eye, `E` an eye, `W` a winch, `S` the shield, `@` the way in, `X` the way out. North is up.

**Heights.** The altar +26 metres. The high gallery +18, the middle +12, the low +6, each 5.5 metres floor to roof. The sand 0. `plan.svg` has all five levels to scale with the rooms, the lizards, the traps and the prizes.

**Between the galleries and the hollow** there are blank panels in the lattice, and standing stones on the walk. They're what makes the shade. The lattice leans out over the hollow by a third of a right angle and has no gap wider than a hand, so nobody climbs from one gallery to the next.

### The high gallery, +18

```
........X.E..........................
..................W....@.............
.....................................
.................###.................
................................##...
.....#:::::::::##::::######::::#.....
##yy##                         #.....
.....#                         :.....
E....#                         :#yy##
.....#                         :.....
.....:                         :.....
.....:                         :.....
.....:                         :.....
.....:                         #....E
.....#                         :.....
.....:                         :.....
.....:                         :.....
.....#                         :.....
.....#                         #.....
.....:                         :.....
.....:                         :.....
.....:                         :.....
.#...:                         :#....
.....:                         :.....
.....:                         :.....
.....:                         :.....
.#...:                         :.....
.....:                         :.....
.....#                         #.....
.....#                         #.....
.....#                         :.....
.....###:::###:::::####::::::::#..#..
.......#....................#........
....##.y.........###........y........
.......y....................y........
.......#..........W.........#........
.......#...E................#...E....
```

| Door | Between | Its eye is in | Kind | Open when the sun is |
|---|---|---|---|---|
| a | north and east | the east | yellow | north or middle |
| b | east and south | the east's south end | yellow | north |
| c | south and west | the south | yellow | south |
| d | west and north | the west | yellow | south |
| the way in | the stair | over itself | black | gone from this gallery |
| the way out | area 3 | right beside it | yellow | south |

### The middle gallery, +12

```
...............E...E.....E...........
.....................@#..............
.....................................
...............#.....#...............
.....................................
.....#:::::###::::::::::#:###::#.....
.....:                         :.....
.....:                         :.....
##yy#:                         :.....
.....:                         :.....
.....:                         :#yy##
.....:                         :.....
.....:                         #.....
.....:                         :....E
.....#                         :.....
.....#                         :.....
.....#                         :.....
...#.#                         :.#...
.W.#.#                         :.#.W.
...#.#                         :.#...
.....:                         #.....
.#...:                         #.....
.#...:                         #.....
.....:                         #.....
.....:                         #.....
.....#                         :.....
.....:                         :.....
.....:                         :.....
.....:                         :....E
.....:                         :.....
.....:                         :.....
.....#:######::::##:::::::######.....
.......#.....................#.......
E......y...............#..##.b.......
.......y.....................b.......
.....#.#..............S......#.......
.......#....................X#.......
```

| Door | Between | Its eye is in | Kind | Open when the sun is |
|---|---|---|---|---|
| a | north and east | the north | yellow | west |
| b | east and south | the east | black | east |
| c | south and west | the east | yellow | east |
| d | west and north | the west | yellow | west or middle |
| the way in | area 3 | the north | yellow | anywhere on this gallery |
| the way out, in the south | area 5 | the **north**, 40 metres from it | black | never, unless something covers the eye |

### The low gallery, +6

```
......#...X...................#......
......#...........W...........#......
......b.......................y......
......b..........###..........y......
......#..............##.......#......
.....#::::::#####::#####:::::###.....
.....#                         #....E
.....#                         #.....
.....#                         :.....
E....#                         :....E
.....#                         :.....
.....:                         :.....
.....:                         #.....
.....:                         :.....
.....#                         :....E
.....:                         :...#.
.....:                         :.....
...#.:                         :.#...
.W.#.#                         :.#.W.
...#.:                         :.#...
.....:                         :.....
.....#                         :.....
.....:                         :.....
.....:                         :.....
.....#                         #.....
.....:                         #....E
.....:                         #.....
.....:                         #.....
.....:                         :#yy##
.....:                         :.....
.....#                         :.....
.....#::####::::::::##:::###:::#.....
.........#...........................
.........b.......###.................
.........b.#.........................
.........#@.......W..................
.........#..E........................
```

The nine places of the sun are named by the compass here: NW, N, NE, W, middle, E, SW, S, SE.

| Door | Between | Its eye is in | Kind | Open when the sun is |
|---|---|---|---|---|
| a | south and west | the east | black | anywhere but W and middle |
| b | west and north | the east | black | anywhere but E, S and SE |
| c | north and east | the east | yellow | NW, N, NE, middle, E |
| d | east and south | the east | yellow | NE or W |
| the rod's door | the west and area 7 | the west | yellow | E, and nowhere else |
| the way out, in the north | area 8 | the west | yellow | SE, and nowhere else |

### The sand, 0

```
.....................................
.....................................
........................W............
.....................................
.....................................
.....###########NNNNN###########.....
.....#..................PPE....#.....
.....#..................PPP....#.....
.....#..................PPP....#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#...CCC........BBB........#.....
.....#...CCC........BBB........#.....
.....#.........................#.....
.....#.........................#.....
.....#...................$.....#.....
.....#.........................#.....
.....#.........................#.....
.....#....DDD...........AAA....#.....
.....#....DDD...........AAA....#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#.........................#.....
.....#....E....................#.....
.....###########SSSSS###########.....
.....................................
.....................................
............W........................
.....................................
.....................................
```

`A` to `D` are standing stones 6 metres tall. `P` is the stone lift. `$` is the chest. `N` and `S` are the two arches, five metres wide, each with a slab of its own. `E` are their eyes, `W` the ends of the north and south chains. The court is open to the light. The ring round it, under the terrace, is dark, 5 metres wide and 4.5 high.

- The **north arch** is open while the sun is in the middle or south.
- The **south arch** is open while the sun is in the middle or north.
- So at least one is always open, and both are when the sun is in the middle.

### Walls that are meant to work one way

| Wall | How high, and its shape | Somebody gets up it anyway |
|---|---|---|
| The court, up the outside of the galleries to the lift's gate | 18 metres. That's inside what anybody in this band can climb with rests, so its height isn't what stops them. The lattice leans over them, and the lift's gate at the top is a blank slab with a ledge as wide as a hand | They're on the ledge. The gate opens when the lift is under it. They slide down the lift's chain to the sand, and nothing has changed |
| The lift itself | Nothing to climb. It's a counterweight | It goes up once each time the stone is let down |
| The slabs | Smooth bronze into a slot in the roof | |

The checker plays the first as a climb. It finds no way for a climber to be stuck.

## 4. The rooms, in order

### Area 1. The top step and the Stair of the Haulers. "Look at the pictures. Nobody else will tell you."

**Size.** The step is 14 metres by 10 and open to the sky, under waist-deep water. The stair is 4 wide, 24 long, 3.5 high, and goes down 8 metres.

**From the door.** Black treads going down out of the green light of the sea. The walls are carved from floor to roof. Warm air comes up, and a tick, tick, tick, like a cooling oven.

**What's there.** The altar, the basin (sap: it isn't yours, and drinking it does nothing but anger Bell Station), four posts. Three pearls in the sand round the step. On the stair, nine reliefs, and you need a torch to see them. The ones that matter: haulers on one side of the stone and nobody on the other; a warden with a shield held between their face and the stone; a door standing open with a shield hung on the wall above it. The rest are a harvest, a flood, a birth, a boat, two fights and a feast.

**Why it's a rest.** Nothing can hurt you. It's the only place that shows what the machine is for, and somebody who runs past will have to work it out from the doors.

### Area 2. The high gallery. "The way out is next to you, and it opens when the sun is as far away as it goes."

**Size.** The walk is 5 metres wide and 5.5 high. Each side is 37 long.

**From the door.** Dark. A warm draught comes up through the lattice, and far below there's a white-gold point with four chains running up from it. In your torchlight there's a slab behind you, open, and another one round the north-east corner, shut. A stone hood with a bronze winch under it stands five metres to the west.

**What happens.** Turn the winch and it doesn't stop at a quarter. It runs for six seconds. The sun comes up out of the floor of the world, the shadows drop down the walls and settle, and the slab behind you falls. (Its eye is black.) The slab to the east opens. You're shut in with it, and you've seen both kinds of eye work in one breath.

**The puzzle.** Four turns in all. The way out is in the same stretch of walk that you came in by, 15 metres from where you're standing, and its eye is beside it, yellow, in plain sight. It wants the sun in the south. The only winch here pulls it north. So the way to the door beside you is to leave it, and go all the way round.

**Who's there.** One lizard, four metres long, lying in full light on the east side with its eyes shut. It hears you at a run, and it's up in a second. It's quick on the lit floor and stops dead if you make it wait in the shade of the long panel.

**The trap.** The light. *What there is to notice:* the paint on the walls is bright where the panels shade it, whatever the sun does, and bleached white everywhere else. The dead warden at the north-east door lies half in and half out of a shadow. The half in the light is black.

**Cover.** Shade is the cover here, and the whole room is made of it. Nine panels and three stones throw about twenty bars of shade, and each time the sun moves they swing. The longest run in the light that you have to make is about 6 metres, a little over a second.

**How a first-timer dies.** They follow the shortest line round the corner. Or they fight the lizard where it's lying.

**What somebody who knows does.** Haul. One more turn. East door, down the east side by the wall, south winch twice, up the west side, out. 122 metres, about 50 seconds.

**What you find.** 60 gold and a ring on the warden at the door. The two rules of the eyes.

### Area 3. The upper cell. "Sleep here. The sun goes down when you say so."

**Size.** 9 metres by 5, 2.6 high, then a stair of 6 metres down.

**From the door.** A stone bed, a clay dish, a shelf. A slot in the wall shows a hand's breadth of the hollow. A brake handle stands in the floor.

**What happens.** Pull the brake and the sun sinks one storey and swings to the middle. The door you came by shuts behind you, because its eye goes dark. The stair ends at a slab with a yellow eye, which opens now, because the sun is level with it. It can't be opened first, so nobody can walk the next gallery in the dark and learn it.

**A rest.** The bed works. There's a health potion in the dish.

### Area 4. The middle gallery. "The way out is behind you, and its eye is looking at the sun."

**Size.** As the high gallery.

**From the door.** You're in the north walk. The slab to the west is open and the one to the east is shut. The sun hangs in the middle. There are three eyes on the wall round you, and one has a line running from it along the floor, west, round the corner and out of sight. Its glass is black.

**The puzzle.** The sun moves only west and east here. With the sun west, the north, the west and the east are joined, and the south is shut off. With the sun east, the west, the south and the east are joined, and the north is shut off. The way out is in the south. Its eye is in the north, black, and lit from everywhere. So it never opens by moving the sun. Something has to be hung on it, the thing is in the south, and once it's hung you have to go all the way back without it.

**Who's there.** One lizard asleep in the light on the west side, which you have to pass. A second one lies stiff against the far side of the south-west slab. When the slab goes up for the first time, half a ton of lizard falls through the doorway onto the floor in front of you and lies there with its eyes open. It's in shade, and it stays in shade wherever the sun is. It can't move. It's only frightening. Kill it or leave it.

**The shield.** The second warden sits against the south wall with the shield across their knees. Their legs are in the light, and so is the shield, whichever way the sun is. You have to step in for it, about two metres.

**Cover.** The first half is shade, as before. Then you have the shield, and for one long, slow, pleasant walk of 72 metres you can go anywhere. A lizard still can. Then you give it up.

**How a first-timer dies.** They've walked the whole way back north in comfort, hang the shield, and set off at the same easy walk. Or the lizard comes while they have both hands on the shield.

**What somebody who knows does.** West winch once, back through the north, east winch twice, south for the shield, west winch twice, north, hang it, east winch twice, south and out. Nine acts, 239 metres, about two and a half minutes with the walking.

**What you find.** The shield, for as long as you're in the building. On the warden, a string of vakka beads worth 180 gold.

### Area 5. The lower cell. "Three pegs, and the way home."

**Size.** 9 metres by 5, with a stair of 6 metres down.

**From the door.** Three pegs on the wall with a claw mark over each, and one shield. A brake. A slab with a yellow eye. A second, narrow stair going up, with a bar across it on your side.

**What happens.** The brake lets the sun down to the low gallery. The bar lifts, and the narrow stair goes up 14 metres and comes out through the back of the altar. Anybody who's beaten can leave now, and come back in this way for ever.

**A rest.** The bed is a mat. It works.

### Area 6. The low gallery. "Everything you want to open shuts something you need."

**Size.** As the others. All four winches, and the sun goes anywhere.

**From the door.** You're in the south-west corner of the south walk. The sun's in the middle. Across the hollow, through the lattice, the whole east wall has eyes on it: four of them, each with a hook, and four lines of bronze that run out along the floor both ways.

**The puzzle.** Every door of this gallery looks at the sun from the east wall, and you're nowhere near the east wall. The way out needs the sun as far south and as far east as it goes. The two winches that bring it there are in the east and the south. So the last thing you do is pull from the south, and then you have to get from the south to the north, by the west. The south-west slab is open then. The north-west one isn't: its eye is black, and the light's on it.

So the shield has to be on that one eye, among four, before the last two pulls. And from there to the way out is ninety metres of light and shade with nothing in your hands.

**What makes it hard.** Nothing is hidden. You can see all of it from the first step. The two natural plans both fail, and they fail late: they both end four metres from the open door. What the player has to give up is the thought that the shield is for them.

**The trap in the middle of it.** One lizard lies along the top of the east winch's hood, flat, the colour of the stone, in the light. It waits for somebody to stop there with their back to it. *What there is to notice:* under the hood the stone's worn smooth at the edge, there's a pile of dry droppings on the floor, and with the sun in the east the hood's shadow has a lump on it.

**Cover.** Shade and the shield again. This is where the player finds out that the shield was never the cover. The stones and panels were, and they learnt to use those on the high gallery.

**How a first-timer dies.** The hood. Or the run home: seven stretches of light, the longest 5.5 metres.

**What somebody who knows does.** Section 5. Nine acts, 201 metres, two and a half minutes.

**What you find.** Area 7, if they saw it open.

### Area 7. The warden's closet. "It opens on the way to something else."

**Size.** 4 metres by 6, 3 high, off the west walk.

**What happens.** Its slab opens only when the sun is in the east place. That's where the sun is just before the last pull of the whole gallery. So it opens for somebody who's about to win, and shuts as they win. If they saw it, and can stand to turn round, it's 20 metres from the south winch.

**From the door.** A slanting bar of sun falls through the doorway onto the back wall. The rod stands upright there in a bronze socket, in the light: a staff as tall as a person, with a bead at the end that's brighter than the light on it. The north side of the closet is in shade.

**The trap.** The rod's weight keeps a bronze shutter up in the wall. Lift it and the shutter drops, and behind it is a polished slab that throws the bar of sun at the north side, where anybody careful is standing. It takes 53 health at once, and then it burns like the rest of the light until you're out of it.
*What there is to notice:* the shutter has a clean line round it. And on the north wall is the grey shape of a person with one arm out. All round it the plaster's bleached.
*What beats it:* take it from the south side, across the bar. Or hold the shield towards the wall and not towards the sun. Or put the rod back.

**What you find.** The rod: a staff that throws fire, which lights as well.

### Area 8. Under the terrace, and the sand. "It's only quick while it's warm. Shut the door."

**Size.** The ring under the terrace is 5 metres wide, 4.5 high, and 128 metres round. The court is 25 metres square and open 18 metres up. It's five times the boss's length each way round with the ring, and under three times inside the court, on purpose: it fills the court.

**From the door.** You come down in the north of the ring, in the dark, eight metres from the open north arch. Through it there's white sand, four standing stones, and the stone burning seven metres up under a bronze cup. There's a chest in the shade on the east side. To the west of it, in the full light, something the length of a barge is lying with its chin on a shield.

**What happens.** Section 6.

**Who else.** One small lizard asleep by the south-west stone.

**Cover.** Four stones, six metres tall, two metres by three. They stop the light, a charge, the tail and the spit, and they don't break. The two arches with their slabs are the real cover, and they do.

**What you find.** The chest: vakka stones and gold, and the temple's treasure. The third warden's shield, a bronze mirror shield that turns back one spell in three. It isn't one of the hooks' shields any more: its grip has been bitten off.

### Area 9. The lift. "Go home past everything you did."

Section 7.

## 5. The puzzles' answers

### The high gallery

1. Turn the north winch. The sun comes up to the middle.
2. Turn it again. The sun goes north, and the south-east slab opens as well.
3. Go east and south to the south winch, and turn it twice. The sun goes to the middle and then to the south. Behind you both east slabs shut, and in front both west ones open.
4. Go up the west side and out.

**The likeliest wrong tries.** *One:* turning the south winch once, seeing the slab on either side of them shut, and thinking they've broken it. They're shut in with the winch, and the next turn opens the west. *Two:* going east without the second turn. The south-east slab's shut, its eye is beside it, and the sun is seven metres short. They have to walk back.

### The middle gallery

1. West winch once. The sun's in the west, and the north-east slab opens.
2. Back through the north to the east winch, twice. The sun's in the east, and the south's open.
3. Take the shield. Walk west under it.
4. West winch twice. The sun's in the west again.
5. Walk to the north. Hang the shield on the black eye, the one whose line runs away to the west. The way out opens, 40 metres off, and you hear it.
6. Without it, go east. East winch twice. South, and out.

**The likeliest wrong tries.** *One:* hanging the shield on the black eye on the east wall, which they walked past on the way to it. The south-east slab then stays open wherever the sun is, which feels like the answer. The way out is still shut. Take it down again. *Two:* carrying the shield to the way out and looking there for its eye. There's only the end of a line, and it goes north.

### The low gallery

1. South winch. The sun goes to S, and the south-west slab opens.
2. West side, west winch. The sun goes to SW.
3. North side, north winch, twice. W, then NW.
4. East side, east winch, twice. N, then NE. Now all four slabs are open.
5. Hang the shield on the north-west slab's black eye, the second from the north on the east wall.
6. South by the south-east slab. South winch, twice. E, then SE. The way out opens.
7. West side, north side, out.

**The likeliest wrong tries.** *One:* keeping the shield. The sun reaches SE and the way out opens, and the north-west slab, four metres from it, is shut. *Two:* hanging the shield on the south-west slab's black eye, because that one stopped them at the start. It isn't needed, since the light's never on that eye at the end, and the north-west one stops them just the same. Both can be undone, but it takes 60 to 120 metres of walking, which is long enough to think.

**How hard it is, measured.** A program that turns and hangs whatever it can reach, without thinking, gets out of the high gallery every time, the middle one within 40 acts one time in three, and the low one within 40 acts one time in seventeen. The low gallery can be in 224 states. None of them is a dead end.

## 6. The Sunfed

**What it is, and why it's here.** The wardens' pet. It came down the chain hole as long as a hand, they drew it on a dish, and it has lived under a sun of its own for three hundred years. It isn't guarding the chest. It goes where the light is, and the light's always near the chest.

**What you have to work out.** "Get it into the dark and shut the door behind it."

**How it comes in.** It's been there since you first looked down the hollow, and from each gallery you've seen a little more of it. It doesn't get up until you run on the sand, come within about three metres of it, hurt it, or make a loud noise, or until the light leaves it. So a player who creeps can take the chest and leave on the platform without waking it.

**Its figures.** Nine metres long, two high at the shoulder, level 20. 870 health, a lesser boss: about 30 good blows from a sword, 13 arrows or 15 spells. It runs at 5 metres a second, and it can't turn round quickly under the terrace. At each corner it needs three seconds. It turns for the light after about seven seconds in shade, and stops after ten.

**The doors are the fight.** Stand under the terrace by the north chain. The arch beside you is open, because the sun is south. Let it come in after you. Pull the chain twice. The sun goes north, and the slab drops behind it. (One pull leaves both arches open, and it walks out.) The nearest light is now the south arch, 68 metres round. It sets off, and it stops on the way. Then it's worth three times your blows.

| Part | What starts it | What's changed |
|---|---|---|
| First | You | Two arches, two slabs |
| Second | A third of its health is gone. It thrashes itself awake | If it's shut in under the terrace, it goes straight through the slab that shut it in, and out. That arch is open for good. There's one slab left, on the other side of the court, and the chain that shuts it is the south one |
| Third | Two thirds gone | If the other arch has been shut on it, it breaks that one as well, and then nothing shuts. It's afraid of the dark ring, and won't follow you into it at all. You finish it on the sand, by the stones, in what shade there is |

| Attack | What it looks like | What beats it | What doesn't | What in the room stops it | Blows you get in |
|---|---|---|---|---|---|
| **The lunge,** 65 | Its chest drops to the sand and its tail goes straight and stiff. 0.9 seconds | Step or roll to either side as it leaves the ground | Going back. It covers six metres | A stone. It bites it | 2, by the front leg |
| **The side snap,** 39, and poison, 5 a second for 6 seconds | One eye fixes on you and the head turns *away*. 0.5 seconds | Move in against its shoulder | Going to the side the head turned to | A stone | 1 |
| **The tail,** 65, all round it to 5 metres | Its hips swing and its weight goes onto its front feet. 0.8 seconds | Get in close to the hind leg, or be further than 5 metres | Rolling away late | A stone stops it dead, and you get an extra blow | 2 |
| **The charge,** 88 | It rakes the sand twice with one claw and the head goes low. 1.2 seconds, from 6 metres or more | Have a stone between you, or step aside at the last moment | Running from it | A stone. It hits it with its skull and stands there for three seconds | 4 off a stone, 1 otherwise |
| **The spit,** 39, to 14 metres | The throat swells and the head goes back. 1 second | Get behind anything, or run in under its chin | Standing off with a bow | Any stone, an arch's edge | 2 if you're close |
| **The fall,** 88, last part only | It rears up on its tail, five metres, and its shadow comes over you. 1.5 seconds | Run under it and out behind, or right away | Stopping. It's the only shade there is, and people stand in it | Nothing. It goes over the stones | 3 |

**When you can hit it.** On the sand, one or two blows after most attacks, so a straight fight is about 14 openings for a swordsman, in the light, which is burning them too. In the dark it takes one cold spell for each third: ten blows at three times the harm. That's the difference the doors make.

**For each sort of player.** A swordsman wants the doors. An archer can shoot it from under the arch, but it spits, and goes behind a stone when it's been hit three times without seeing who. A mage in robes dies at the second heavy blow, and has the best of the stones. Frost spells cool it: each one counts as two seconds of shade.

**Won another way.** Don't fight it. It's 14 metres from the north arch to the chest and 10 from there to the lift, and while the sun is in the south, as you found it, all but two metres of that is in shade. The beast is asleep nine metres from the chest. If you creep, open the chest and go, it wakes when the lift's pin comes out, and watches you leave. Somebody who turns the sun first has thrown that away.

**What it leaves.** Its skin, which makes one good thing. If it dies, the four small ones stop attacking and just bask.

## 7. The short way out

The lift is the stone's counterweight, three metres square, in the court's north-east. Pull the pin on it and the sun starts to sink, slowly, all the way to the sand, and you go up. It takes 12 seconds. You pass the low gallery and see your own shield hanging on an eye across the hollow. You pass the middle one. The shadows of everything climb the walls after you. The platform's back plate keeps the light off you all the way.

At the top it stops at a blank slab in the high gallery's lattice, which drops when the lift touches it. You're in the north walk where you began. It's dark, so the way in is open. Up the stair, past the haulers, and out into the sea. The windows are still lit, from lower down.

Nothing has to be fought on the way, and the lift takes you whether or not you have the chest. It comes down again when the stone is hauled up, and the way in through the lower cell stays open. So nobody's shut out of anything they left behind.

## 8. Cover, over the whole dungeon

It's one idea, taken away three times. In the high gallery there's plenty of shade, and you learn to use it. In the middle you're handed shade of your own and stop looking at the walls, and then you have to hang it up. In the low gallery you know that, and keep it anyway. On the sand the cover is a door, and it gets broken, twice.

Against the lizards it's the opposite. Shade is where they stop, so every bar of shade is a place to turn round and wait. The shield is no use against teeth: you hold it by one edge.

## 9. What the checks say

- **The plan checker:** no fault, in 17,791 states. Each of these can't be left out: hauling the sun up, both brakes, both shields, hanging the middle one on the way out's eye, and hanging the low one on the north-west slab's eye.
- **The light and the walking,** which the plan checker can't see, are proved by `spire.py`. It plays each gallery square by square with the shadows where they'd be. No gallery needs a run of much more than 6 metres in the light, and none can be done with less than 5. Nobody gets round a step by being braver: with a sprint of 14 metres, which is the most anybody can live through, the high gallery still takes three pulls, and the other two still take nine acts.
- **Nobody is ever stuck.** For every longest run from 6 metres to 14, by half metres, every state still leads out. (The first plan that was drawn for the low gallery failed this: a player who dared a 7-metre dash could find themselves somewhere that only an 8-metre one led out of.)

| Gallery | Acts | States | Metres, for somebody who knows | Longest run in the light |
|---|---|---|---|---|
| High | the haul and 3 | 4 | 122 | 6.2 |
| Middle | 9 | 56 | 239 | 5.5 |
| Low | 9 | 224 | 201 | 5.5 |

## 10. What to build it from

**Kits.** The stone Xanmeer kit and the drowned Xanmeer kit that the record names, for walls, stairs, lattice piers and reliefs. The bronze slabs, eyes, hoods, winches and the cup are new pieces, six in all. The two shields' models are to be looked for among the held pieces first.

**Creatures.** The giant lizard is a small one of its kind for the four, at half its size, and the same one at a little over its size for the Sunfed.

**Sounds.** The tick of cooling stone, tied to whether the wall beside you is lit. The chains. A slab's drop. No music until the haul.

**Mechanics, and whether each has been seen working in our game.** None of these has, and each has to be tried first:

1. A light that casts hard shadows and moves, with the walls round it lit properly.
2. Hurting somebody by whether the stone can see them. It needs our own small plugin, or a box for each bar of shade in each of the 15 places, which can be written from `spire.py`.
3. Being shaded by a shield that's held up. The same test can read which way the player faces and whether they're blocking.
4. Slabs tied to the sun's place. That's one number and a list for each door, and needs nothing new.
5. A creature that slows and stops by how long it's been in shade.
6. A boss that breaks a door in its own time and walks through the hole.
7. A lift that carries the player 18 metres.
8. Hanging a thing on a hook and taking it off again.

If the second can't be done well, this dungeon shouldn't be built.

## If the guide got in the way

**The most serious things first.**

1. **The plan checker proves the wrong half of a puzzle like this.** It believes the links it's given, and my links came out of the geometry: where the shadow of a pillar falls, whether a run is five metres or seven. So I had to write a second program that knows about squares, light and running. All the real faults were found by that one, and the plan checker would have passed every one of them. The guide should say: if a puzzle depends on distance, sight or time, prove it on the squares first, and then write the links from that.
2. **The guide has no way to say how hard a puzzle is, and what it does say points the wrong way.** It counts settings and steps. The high gallery and the low one have the same rules, and one has 4 states and the other 224, but the number isn't what makes the low one hard. What does is that both natural plans fail at the very end. Two tests helped, and I'd put both in: let a program play at random and see how often it gets out (if that's one in three, the puzzle solves itself), and write down the plan a sensible person would try first, and make sure that it fails, late, and for a reason they can see.
3. **It doesn't say which danger band to use when a place's record has two.** This one is Dangerous by the place and Deadly by how strong its enemies are. I used Dangerous, because the brief did.
4. **Section 4 pushes you towards a row of separate rooms, each a little harder.** My first draft was that, and it was dull. The best thing in this design is that the same hollow is crossed three times and seen from every side, with the prize in view from the start. Say that a small puzzle dungeon can be one room used again.
5. **Everything about death is written for blows.** "How many hits kill" is no use for something that burns, drowns or freezes. I had to make up a rule for it: how long before it hurts, how much a second, when it kills outright, and how long to recover. The guide should ask for those four figures, and say what a player can do by opening the menu and drinking with time stopped. I made the light kill at two seconds for that reason only.

**Smaller things.**

6. "A small dungeon may have a boss" and the list in section 14 read as though it must. A boss after three hard puzzles isn't obviously right. I kept this one because the record has it and because the fight is the same puzzle again.
7. The heights for one-way walls start at 35 metres in this band. No small dungeon has room for that, so all my one-way things are slabs and slanting lattice. The table made me look for a tall wall before I read that shape works at any height. Put the shape first.
8. The guide never says what a creature that's part of a puzzle does when somebody comes back a week later. I've assumed they come back too.
9. "What somebody who knows does" is the most useful line in the room script, and "how a first-timer could die" the second. "What there is to notice about each trap" had to be written three times for the same trap here. Let a dungeon with one danger say it once.
10. The seven answers were good. I threw away two ideas because I couldn't answer the first one.
