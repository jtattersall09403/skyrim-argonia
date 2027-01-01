# The Vaults of Gemin

The full design behind the page ([pages/souls.js](../../pages/souls.js)). The page and its map say the same things; this adds the figures, the branches and how each part is built. Gemin is a ruin in Barsaebica, in the deadly band, D4. It's for a character of about level 35 and takes about an hour and a half. [plan.svg](plan.svg) and [section.svg](section.svg) are its plan and its section. [make_plan.py](make_plan.py) writes both, and then [tiles.py](tiles.py) writes the squares that the page's map is drawn from. [rounds.md](rounds.md) is the history of earlier versions.

## What it is

The Orma dug it, a people born without eyes. They led a river through it, because falling water covered their voices and kept the giant centipede below from hearing them. They were gone when the Conclave of Baal stored its tablets here. The Conclave tried to silence the waterfall with a spell, because they wanted quiet to read in. The spell flooded the lower floors and drowned them, and the dead still walk.

**The rule.** Nothing down here has eyes, apart from the people. Each kind finds you by one sense, and each floor asks for a different answer.

| Floor | Depth | Sound | Who's there | How they find you |
|---|---|---|---|---|
| The dripping floor | 6 m | Silent | 6 spiders | Hearing. They hear a walk, and a thread that breaks. They don't hear creeping |
| The waterfall floor | 18 m | Roar | 8 drowned on their feet, 3 lying in water, 3 diggers, the Keeper | The drowned by touch, and those lying in water by a splash too. The people by sight, and by hearing once it's silent |
| The humming floor | 32 m | Hum | 3 centipedes of 5 m, and a fourth that comes for the shoes | Hearing. The hum covers a walk, but not a run or a fight |
| The flooded floor | 44 m | Water | 4 slaughterfish, the crocodile | Movement and splashes in the water. A noise in the air is nothing to them |
| The shell road and the shelves | 50 m | Silent | 2 roots | Moving air |
| The vault | 62 m | Silent | The giant centipede | Hearing |

**Three things that are true everywhere.**

- A torch goes out when you swim or fall into deep water, and you light it again on dry ground.
- A rattle thrown on a floor brings whatever hunts by sound. Anything thrown into the water makes a splash, and that brings the fish and the crocodile.
- The silent shoes work for walking on dry stone, and for nothing else. They don't help with running, jumping, landing, fighting or wading, or on shells. A floor wetted by spray or a flood counts as wet.

## The places in order

The numbers are the page's.

1. **The way in.** Two leaning slabs, a stair, a pond, and a river that comes in from the south and leaves through a grating. The old stream bed is dry. A bedroll and torches lie by the slabs. The pale patch of clay in the bank is the way out. It's shut: it can't be broken, opened or climbed through from outside.
2. **The roof of web.** Three spiders drop if you walk, run or break a thread. Creeping round the threads passes all three. Fire brings them down at half health. The bronze door is barred from the far side.
3. **The low hall** (optional). One spider and a chest: a lantern, 200 gold, lamp oil. A cord from the lid rattles a string of bones unless it's unhooked first.
4. **The rotten boards.** They break under you. You slide into the flooded room, three drowned rise, and you climb 4 m to the low door and come out at 8.
5. **The swinging stone.** 142. The crash brings every spider on the floor that's still alive, 7 seconds later from the round room. The sign is that the stones on each side are worn shiny and this one isn't.
6. **The first bed.** Four clay rattles.
7. **The wires.** 142 each, three steps apart. Somebody running hits both, 284, which kills all but a character with 338 health. Creeping passes under both, and either can be cut.
8. **The drowned.** One walks the passage. A dead one on the main way has the strip of lead.
9. **The six.** They walk three walls and turn back at the waterfall, and a round takes about a minute and a half. You leave them at the diggers' door. Touching one brings all seven, and a hit is 59. The hole has no rail. Anybody can step back into it, and nothing pushes them.
10. **Three diggers.** They dig only while the roar covers them. They shut their lamps for about ten seconds when the six go past. One pull on the cord brings one digger. The prizes are three moonstone bars, a scroll and the leader's quiet mace.
11. **The hall of pipes.** A walk is covered outside three quiet patches of about 2.4 m. A light brings a rattle from the ledge. The way is the north wall, in the dark.
12. **Aurel Vant,** a scholar with a hurt leg, not an enemy, 7 m up. He has a bed and three rattles. He tells the story, and that something below can't hear while the river falls. He doesn't give away the climb, the gate or the fight. Once the centipedes are dead he climbs down and goes home. If he's killed, nothing later needs him.
13. **The silent shoes** (the puzzle). The stone is a scale: the hum needs a weight on it. Putting anything back keeps the hum, and leaving it empty costs a fight with one centipede. That fight is the price, and it's fair. After the wheel has been turned there's no hum to lose, and taking the shoes brings the nearest centipede that's left.
14. **The lift** (optional). Weights move it, and a lever in the cage starts it. The wheel's scream brings the centipedes in about 7 seconds. Oil silences it. At the top are two spiders and the bar of the bronze door.
15. **Swimming.** Bronze pegs with glowing weed, closer together as air gets nearer. No stretch under water is more than about ten metres.
16. **The crocodile.** It lies by the wide steps of the first landing, where swimmers come out. It bites for 59. The narrow steps are too shallow for it. Shot from dry land, it sinks and heals.
17. **Ress,** the fourth digger, not an enemy, trapped on a ledge by the fish. They say how that happened and nothing about the way ahead. A splash further on frees them. Otherwise they walk out when the water drops.
18. **The gate.** A shut way, and not a puzzle. The chain, the ball and the white line show that the water holds it.
19. **The climb.** 27 m, with a rest at 14 m. The white half breaks at 6 m for 142, and you fall into deep water.
20. **The Keeper.** See below.
21. **Turning the wheel.** See "The change".
22. **Back through the silent hall.** See "The change".
23. **The hall of pipes without its hum.** See "The change".
24. **Back down to the gate.** The crocodile followed the fish to the deep water by the quay and lies across the wide steps. A splash at the north end moves it for 8 seconds. Here it can be killed.
25. **The shell road.** Shells crunch and the kerb doesn't. The root hits for 59 and staggers, then takes 10 seconds to draw back. Shooting or throwing something into its hole sets it off.
26. **The hall of shelves.** The root has 8 seconds in every 12. The gust covers the other 4, and it also covers the sound of running.
27. **The ledge.** 23 m long and 12 m up, open on the vault's side.
28. **The stone seat.** Out of reach and hearing. Heal here.
29. **The giant centipede.** See below.
30. **The treasure.** The iron chest with glass armour, four scrolls and silver. The old tablets, worth money in Stormhold, one of which teaches the player to move more quietly. Vant's pack, with money and potions.
31. **The way out.** One tunnel, about a hundred metres, climbing evenly from -62 to +3. Hitting the clay from inside breaks it, and the player drops into the pond.

## The change

Turning the wheel drops a stone shutter across the river above the waterfall. The river backs up, fills the pond and runs away down its old bed.

| When | What happens |
|---|---|
| At once | The waterfall stops. No air goes down with it, so the pipes stop and the hum with them |
| 2 to 3 minutes | The water on the fourth floor sinks from -45 to -47. The ball sinks, and its weight lifts the gate |
| 40 seconds | The giant centipede breaks the pale clay in the north wall of the hall of the six. It eats the drowned there |
| 80 seconds | It goes down its tunnel, which falls in. The edge of the hole breaks, and the stones fill the pool and the foot of the climb |

**While it's in the hall** it comes to any noise. At the Keeper's open side it bites within 2 m of the edge, 118, and spits at anybody further in, 59. Creeping or standing still, you're not noticed.

**There's one way on.** A fall onto the stones from either floor is 27 m or 13 m. The first kills anybody. The second costs about 150 and leaves you on the heap, from which the pool's stair still leads up to the hall of pipes. The tunnel from the pool to the quay is blocked for good. So you go out by the Keeper's door and down through both floors again.

| Place | The first time | After the wheel |
|---|---|---|
| The hall of the six | Roar. You can run, and the danger is touch | Nobody left. The floor's wet, so the shoes don't help |
| The diggers | They see by their lamps and can't hear. You go in the ten dark seconds | They sit in the dark and listen. Put your light out and creep. A walk or a light brings all three |
| The hall of pipes | You can walk, but must miss the three patches | The patches mean nothing. The centipedes walk about and hear a walk anywhere. Creep, wear the shoes, or throw a rattle south |
| The stair and the tunnels | A swim in the dark | A walk and a swim with air above, and the torch stays lit |
| The quay | Nothing attacks | The crocodile is on the only steps |

The other way round is up the wire stair and down by the lift. It misses the diggers and comes out at the west end of the same hall of pipes. Nobody misses both changes.

## The Keeper

An old Argonian who came to guard Gemin, found out what the river was for, and chained themselves to the wheel so that nobody would stop it. They eat fish from a net in the shaft. They have about 900 health and a bronze bar. They attack anybody who comes near the wheel or hurts them, and they never leave it.

- **A sweep** of the bar, 59. Stay out of reach or come in close.
- **A heavy blow from overhead,** 118, slow. Step to the side.
- **A charge,** 59. Stand outside the worn half circle, 3.5 m from the post, and the chain stops them on their knees for 6 seconds.

Shot from out of reach, they stand behind the post. Stepping off the open side drops you into deep water at the foot of the climb, and they stay as hurt as you left them. The fight ends with their death. There's nothing to choose.

## The giant centipede

12 m long, blind, about 2,300 health. The attacks are the ones its body has in our list (`skyrim-measured.md`, the Pale Giant Centipede): bites, head bashes, blows with its sides, a lunge and a spit.

| What it does | Harm | What beats it |
|---|---|---|
| Bites, or brings its head down, where it last heard you | 59, or 118 for the head | Having moved off quietly |
| Charges at a sound and lunges | 118 | Stepping aside, or one of the three pillars |
| Swings its side at anybody next to its middle | 59 | Standing by the head, or right out of reach |
| Spits at a sound more than 10 m away | 59 | A pillar, or falling water |

**The water.** Four chains each bring 20 seconds of water, and then need 40. It comes from a tank in the roof that drips have filled for centuries, so stopping the river makes no difference to it.

- **With you in the water,** it can't hear you. It stands at the edge. Each blow you land brings its jaws to that spot a second later, 59. So strike and step.
- **With it in the water,** it chokes for 9 seconds and can be hit freely. A rattle thrown on the patch brings it there.
- **At half health** it whistles as it breathes. When the whistle stops it strikes, and for four seconds it'll come into the water after you.
- Every shower wets more of the floor, and a wet floor is loud.

It can't be skipped. The bank of clay in front of the treasure and the way out is broken only by its dying body.

**From the ledge.** It hears a walk, or the shells and the root at 25, and bites over the edge for 118. Shot from above, it goes out of reach, heals, and comes up at you. A chain can be shot from the ledge to see what water does, but it can't be killed from there. A fall or a jump costs about 100. Climbing down is free, but it reaches you before your weapon's out.

## Falls and branches

| If | Then |
|---|---|
| The boards at 4 break | The flooded room, three drowned, a 4 m climb, out at 8. You've missed 5 to 7 |
| You step into the hole at 9 or 10, before the wheel | The deep pool, no harm, torch out. Up the stair to the door of 11. You've missed the diggers |
| You step off the south side of 11, before the wheel | The same pool and stair |
| You step off the Keeper's open side, before the wheel | The foot of the climb. Climb again |
| You fall from the hall of the six or the Keeper's room, after the wheel | Dead |
| You let the spiders, diggers or centipedes live | They're there when you come back |
| You kill everybody | Nothing later needs them. The silent rooms are emptier |
| You never find the shoes, the lift or Vant | Nothing is lost that the way on needs |

## How the story is learnt

Carved hands and eyeless faces at every stair say who dug the house. The strip of lead at 8 says what the Conclave did. The Keeper's drawing and the line under it say what the river is for, and nobody can miss it. Vant tells all three again.

## Can we build it

Nearly everything is the game's own or a shape already in our records: sleeping spiders, a tripwire, a battering ram, patrols, a creature that goes to a noise, a load door for the lift, sheets of water that move between two heights. These want a trial first, in this order.

1. Creatures that hear by our own rule: a walk, a run, wet floor, shells, the shoes. One script on each room.
2. A thrown rattle that says where it broke.
3. The giant centipede held at the edge of the water and staggered while it's being hit, and how tall it is when it moves. The ledge depends on its height.
4. The Keeper stopped at the end of the chain. The chain on the floor is scenery.
5. The crust that breaks under a climber.
6. A wire that misses somebody who's creeping. Creeping makes nobody shorter for the game, so the box across the stair asks whether you're creeping.

New models: the two slabs, the shoes and their stone, the wheel, the ball, the white crust, the clay patch, the shells and a shed skin. The rest is an Orma kit of rounded passages.

## Review, 1 January 2027

**Faults found.** The reviewer and a fresh reader found that the tunnel out was in two pieces and could be climbed into from the start, that the silence after the wheel was never played through, that the shoes switched it off, that several answers weren't actions in our game (leaning on the ball, toe-holds, grabbing, shoving), that Ress gave away two answers, that the crocodile could be shot in safety, that the ending had a rescue nobody could explain, that the page and this design disagreed about hitting the boss from the water, and that the map left out most of what the words describe.

**What changed.**

- After the wheel the shaft is filled with stone, so the way on is back through the hall of the six, the diggers and the hall of pipes. 22 and 23 are new places. The two places for the lift are now one.
- The tunnel out is one tunnel, closed from outside, and ends at the pond. The warden, the rescue and the Keeper's three endings are gone.
- The shoes work only for walking on dry stone, and that's said once, at the shoes.
- The gate and the wheel aren't called puzzles. Toe-holds, leaning, grabbing and shoving are gone.
- The stone at 5 and the wire at 7 now lead to something. The crocodile sinks when it's shot, and has a reason to move.
- Shells and the root now matter on the ledge. Falling, jumping, climbing and shooting from the ledge are all answered.
- The boss is told in fewer words. Its water has a source.
- Taken out: Vant's chimney, the dead smaller centipede, and the way from the pool to the giant centipede's tunnel, which let a climber miss the wheel.
- The map draws the slabs, grating, pond, clay, threads, boards, wires, waterfall, pipes, ball and chain, both sides of the climb, shells, kerb, holes, pillars, chains, the open ledge and the whole tunnel.

**What was left, and why.**

- The shoes can still be taken without solving the stone. The lead kept this: the fight is a fair price.
- The sound of pegs is gone, but the gulp at 26 is still a sound. The rags lift at the same moment, so it isn't a sound alone.
- The five floors, the six, the climb, the Keeper, the shell road, the shelves and the boss are as they were at heart.
- The heights of the climb aren't drawn, because the map is seen from above. The page's words and the two coloured sides carry it.
