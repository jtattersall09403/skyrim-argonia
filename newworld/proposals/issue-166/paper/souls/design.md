# The Vaults of Gemin

The full design behind the page ([pages/souls.js](../../pages/souls.js)). The page and its map say the same things; this adds the figures, the branches and how each part is built. Gemin is a ruin in Barsaebica, in the deadly band, D4. It's for a character of about level 35 and takes about an hour and a half. [plan.svg](plan.svg) and [section.svg](section.svg) are its plan and its section. [make_plan.py](make_plan.py) writes both, and then [tiles.py](tiles.py) writes the squares that the page's map is drawn from. [comparison.md](comparison.md) sets it beside the guide's own Dark Souls level. [rounds.md](rounds.md) is the history of earlier versions.

## What it is

The Orma dug it, a people born without eyes. They led a river through it, and they built the stone pipes, the gate and the four chains, because falling water and the hum kept the giant centipede below from hearing them. They were gone when the Conclave of Baal stored its tablets here. The Conclave tried to silence the waterfall with a spell, because they wanted quiet to read in. The spell flooded the lower floors and drowned them, and the dead still walk.

**The seven answers.**

1. **What you'd tell a friend.** You have to switch off the waterfall that was hiding you, and then walk back through everything you left alive.
2. **The best moment, and where.** The wheel turns, the roar stops, and something huge breaks into the hall next door. Number 21.
3. **How it looks from the door.** No lamps anywhere, because nobody who built it could see. Carved hands, faces without eyes, and pale weed that glows where water drips. The row of stone pipes is found only here.
4. **How it sounds, and where that stops.** Dripping, then a roar, then a hum. The roar and the hum stop at the wheel, and the dripping stops at the last stair.
5. **Who's in it, and what they want.** Three diggers want treasure, the fourth wants to get past the fish, a scholar wants to get off his ledge, and the Keeper wants the river to go on falling.
6. **The prize, and would you walk back for it.** Shoes that let you walk in silence. Yes, and you can get them before the hard half.
7. **What you do here that you don't do elsewhere.** You choose how much noise to make, by what the room is already covering.

## The one new thing: creatures that go by sound

The spiders, the small centipedes and the giant one are blind. Everything else uses what the game has. **The rule for the player:** standing still and creeping are silent, a walk is heard on a quiet floor, and a run, a fight, a landing, shells and a wet floor are heard further. Falling water and the hum cover a walk.

| Floor | Depth | Sound | Who's there | How they notice you |
|---|---|---|---|---|
| The dripping floor | 6 m | Silent | 6 spiders | Sound |
| The waterfall floor | 18 m | Roar | 8 drowned on their feet, 3 lying in water, 3 diggers, the Keeper | The drowned only when you come within a metre, or fall into their water. The people by sight and hearing, like anybody |
| The humming floor | 32 m | Hum | 3 centipedes, and a fourth that comes for the shoes | Sound. The hum covers a walk, but not a run or a fight |
| The flooded floor | 44 m | Water | 4 slaughterfish, the crocodile | Ordinary water creatures. The crocodile sleeps until you're within about 3 m |
| The shell road and the shelves | 50 m | Silent | Roots | They're traps. They strike whoever comes within reach |
| The vault | 62 m | Silent | The giant centipede | Sound |

**How it's done.** Each creature is blind (an ordinary value on its record, which removes sight only). Its own hearing is turned down so far that by itself it only notices somebody about two metres away. A small script on the player then makes the noise: twice a second, if you're moving and not sneaking, it calls `CreateDetectionEvent` at your feet with a loudness for that floor. The hum and the roar are one number that lowers it. Nobody has tried this yet, and it's the first trial.

**If that fails,** the creatures use the game's own hearing. By the sum we have, creeping is then only a little quieter than walking, and distance counts for more. The level still works, because its answers are mostly about where you go and when: the line along the north wall keeps 7 m from every patch, standing still is silent in the game's own sum, a thrown rattle draws them off, and a box on each quiet patch wakes its centipede whatever you do. What's lost is walking in the hum and creeping past in the silence as two clearly different things. The page would then say "keep away from them and stop when one turns".

**Things that are true everywhere.** A torch goes out when you swim or fall into deep water, and you light it again on dry ground. A rattle brings whatever hunts by sound, and does nothing in the water or to the drowned. The silent shoes work for walking on dry stone, and for nothing else.

**Nobody walks blind.** Where your own light has to be out, something else shows the way: the diggers' lamps, turned low, or the weed that grows where water drips.

## The places in order

The numbers are the page's. Sizes are in metres, and the last figure is the height.

| No. | Place | Size | What's there, and what it costs |
|---|---|---|---|
| 1 | The way in | Clearing 22 x 28 | A hand and an eyeless face on a slab, as beside every later stair. The patch of clay in the bank can't be broken, opened or climbed through from outside |
| 2 | The roof of web | 20 x 16 x 5 | Three spiders drop if you walk, run or break a thread. Striking or burning the web brings them down at half health. The bronze door is barred from the far side |
| 3 | The low hall, optional | 8 x 13 x 2.4 | One spider and a chest: a lantern, 200 gold, lamp oil |
| 4 | The rotten boards | 8 x 8 x 5 | They break. You land in the flooded room, three drowned get up, and you climb 4 m to the low door and come out at 8. Going back up, you meet the wires at 7 from below |
| 5 | The swinging stone | 2 x 19 x 8 | 142. The crash brings every spider still alive, 7 seconds later from the round room |
| 6 | The first bed | 10 x 10 x 4 | Four clay rattles |
| 7 | The wires | Stair 18 x 3 | 142 each, three steps apart. Running hits both, 284, which kills all but a character with 338 health. Creeping passes under both, up or down |
| 8 | The drowned | 3 x 17 x 3 | One walks the passage. A hit is 59. A dead one has the strip of lead |
| 9 | The six | 20 x 20 x 14 | They walk three walls and turn back at the waterfall, about a minute and a half a round. Only the one you come close to attacks, because the rest can't see or hear it. The hole has no rail, and nothing pushes you |
| 10 | Three diggers | Passage 12 x 3, four rooms 4 x 4 | They turn their lamps low for ten seconds when the six go past. One pull on the cord brings one digger. Three moonstone bars, a scroll and the leader's quiet mace |
| 11 | The hall of pipes | 30 x 16 x 11 | A walk is covered outside three quiet patches of 2.4 m. A light brings a rattle from the ledge |
| 12 | Aurel Vant, on the ledge | 6 x 5 x 2.6, 7 m up | Not an enemy. A bed and three rattles. His rope is pulled up. Once the centipedes are dead and you've left the hall, he's gone and the rope hangs down. If he's killed, nothing later needs him |
| 13 | The silent shoes | 6 x 7 x 6 | The price is a fight with one centipede, or something left on the stone within 12 seconds. If the hum stays off, the other three get up and hear a walk anywhere, as they do at 23. After the wheel there's no hum to lose, and the nearest one comes anyway |
| 14 | The lift, optional | 10 x 10 x 6 | A scream that brings the centipedes in 7 seconds, unless it's oiled. At the top, two spiders and the bar of the bronze door. It can be called from the top |
| 15 | Swimming | 10 x 3, water 3 m deep | No stretch under water is more than ten metres. Four fish in all, one or two blows each |
| 16 | The crocodile | Landing 10 x 10 | 59 a bite at the wide steps, and it sleeps if you take the narrow ones. It goes under once you're out |
| 17 | Ress, on a ledge | Tunnel 28 x 4 | Not an enemy. Gone when you come back |
| 18 | The gate | Quay 6 x 16 x 5 | One set of steps. Everywhere else the quay's edge leans out. Nothing attacks |
| 19 | The climb | 8 x 2, 30 m high | A rest at 14 m. The white half breaks at 12 m and drops you onto the dry ledge, 100 |
| 20 | The Keeper | 9 x 7 x 4 | See below |
| 21 | Turning the wheel | The same room | See "The change" |
| 22 | The silent hall | As 9 and 10 | A walk or a light brings all three diggers |
| 23 | The pipes without the hum | As 11 | The centipedes walk about and hear a walk anywhere |
| 24 | Back to the gate | As 15 to 18 | Waist-deep. The crocodile can't be got round, and can be shot from the tunnel's mouth, 7 m away |
| 25 | The shell road | 4 x 23 x 3 | Shells crunch and the kerb doesn't. The root hits for 59, half a second after you come within reach, and then needs 10 seconds |
| 26 | The hall of shelves | 22 x 21 x 7 | Roots, 59 a hit, pressed back for 4 seconds in every 12 |
| 27 | The ledge | 4 x 23, roof 3, 12 m up | See below |
| 28 | The stone seat | 3 x 3 | Out of reach and hearing. The last stair goes down between two stone heads, and no other stair has them. The dripping stops |
| 29 | The giant centipede | 48 x 36 x 18 | See below |
| 30 | The strongroom | 5 x 4 x 6 | Glass armour, four scrolls, silver, and tablets worth money in Stormhold, one of which teaches you to move more quietly |
| 31 | The way out | One tunnel, about 100 m long | From -62 up to +3. The clay breaks from inside, and you drop into the pond |

**There are no puzzles.** The shoes are a find with a price, the gate is a shut way, and the shelves are a crossing you have to time.

## The change

Turning the wheel drops a stone shutter across the river above the waterfall. The river backs up, fills the pond and runs away down its old bed. The falling water used to drag air down with it, and that air came out through the pipes, so the hum stops as well.

| When | What happens |
|---|---|
| At once | The roar and the hum stop |
| 40 seconds | The giant centipede breaks the pale clay in the north wall of the hall of the six, and eats the drowned there |
| 80 seconds | It goes down its tunnel, which falls in. The edge of the hole breaks, and the stones fill the pool, the foot of the climb and the tunnel to the quay |
| 2 to 3 minutes | The water on the fourth floor has sunk, and the gate is open |

**The water, by height.**

| | While the river runs | After the wheel |
|---|---|---|
| The surface | -45 | -47 |
| The floor of every tunnel, and beside the quay | -48, so 3 m deep | 1 m deep, to the waist |
| The roof of the tunnels | -45.5, under water | 1.5 m above the water |
| Ress's shelf | -46.2, chest deep | Dry |
| The quay and the landings | -44 | -44 |
| The ball, and the gate's foot | Afloat at -45, gate shut | Sunk to -47, gate open |

**While it's in the hall** it comes to any noise. The hall is 14 m high and it's 11.9 m, so it fits. At the corner by the Keeper's open side it bites anybody within 2 m of the edge, 118, and spits at anybody further in, 59. Creeping or standing still, you're not noticed. Somebody who unbars the door at once and is out in the hall when it breaks in can go back to the Keeper's stair or into the diggers' passage. Both are 3 m wide and 3 to 4 m high, and it's 3.2 m wide.

**There's one way on.** A fall onto the stones is 27 m from the second floor and 13 m from the third. The first kills anybody. The second costs about 150 and leaves you beside the pool's stair, which leads back up to the hall of pipes. So you go out by the Keeper's door and down through both floors again. Only somebody who's ridden the lift, and so lifted the bar and seen where it goes, can go round by the first floor, and then they miss the diggers and not the hall of pipes.

**No climber skips the fourth floor.** Rock leans out by a metre and a half on both sides of the waterfall, from the pool up to the roof. So nobody gets from the pool to the foot of the climb, or from the hall across to the Keeper's room. The slots that the river leaves by, in the foot of that wall, are a hand high. `make_plan.py` takes away each of 16, 17 and 18 in turn and stops if a climber still gets to the wheel.

## The Keeper

An old Argonian who came to guard Gemin, found out what the river was for, and stayed by the wheel. They live on fish from a net. 770 health, a strong enemy at D4. They attack on sight.

| What they do | Harm | What beats it, and the opening |
|---|---|---|
| A thrust with the spear | 59 | Get in past the point. One blow |
| A heavy thrust, drawn right back first | 118 | Step to the side. About two seconds, two blows |
| The bow, from more than about six metres | 59 | Close in, or go down the stair to the barred door and make them come. They need a second to change back to the spear, one blow |

That's 18 ordinary blows with a sword, 8 arrows or 9 spells, so about a minute. The room is small and has no cover, on purpose: the danger is the open side, 30 m above the ledge you climbed from. Stepping over it is death, before the wheel and after. The fight ends with their death.

## The giant centipede

The Pale Giant Centipede: 3.2 m wide, 6.3 m long and 11.9 m high when it rears, which is how it stands at rest. Blind, with 2,300 health in two stages of 1,150. The attacks are the ones its body has in our list (`skyrim-measured.md`). Its reach is set on its record, because the biggest bodies come with short ones.

| What it does | How it looks | Harm | What beats it | The opening |
|---|---|---|---|---|
| Bites where it last heard you | The head goes back | 59 | Having moved off quietly | One blow |
| Brings its head down | It rears up | 118 | The same | Two seconds, two blows |
| Charges at a sound and lunges | The feet speed up | 118 | One of the three pillars, or stepping aside | It stands for 4 seconds at the pillar, three blows |
| Swings its side at anybody next to its middle | The body curls | 59 | Standing by the head, or right out of reach | None |
| Spits at a sound more than 10 m away | It stands still | 59 | A pillar, or falling water | None |
| Bites at the spot a blow came from, while you're in the water | A second after your blow | 59 | Strike and step | One blow each time |
| **Chokes,** with the water on its back | It folds up | None | | **9 seconds, 7 to get there and use: seven blows with a sword, four arrows or five spells** |
| From half health: comes into the water after you | The whistle of its breath stops | 118 | Leave the water when the whistle stops | It's in the water, so it chokes |

**How many openings that makes.** A choke is worth about 315 to a swordsman, 390 to an archer and 450 to a mage, and a charge into a pillar is worth 135 or more. So it takes about five chokes and five charges, in about four minutes. Four chains, each with 20 seconds of water and then 40 to fill, give a choke every 15 seconds or so at best, and nobody will get them all. Somebody with no rattles left can stand in the water, strike and step, or wait for the second half, when it comes in by itself.

**What the room does.** The pillars stop a charge and the spit, and they last. The showers come from a tank in the roof that drips fill, so stopping the river makes no difference to them. Each one wets more of the floor, and a wet floor is loud, so the quiet ground you started with gets smaller. There's nowhere to shoot from in safety: it spits at 10 m, and from the ledge it goes underneath and heals.

**From the ledge.** The gallery is 4 m wide under a 3 m roof, so it can't come up there. It rears and bites over the edge, 118, if it hears a walk, or if the shells or the root at 25 gave you away. A fall or a jump costs about 100. Climbing down is free, but it reaches you before your weapon's out.

It can't be skipped. The bank of clay in front of the strongroom is broken only by its dying body.

**Where it goes, and that it fits.** Its tunnel from the vault to the hall is 4 m wide and at least 12 m high, and the shaft up is 7 x 12 m. Nobody sees it climb. It's taken away in one room and put in the next. The tunnel you leave by is the one it came down when it was small, and it's shut it with clay, as it has shut the one into the hall. Small centipedes are 1.4 m wide, 2.8 m long and 5.2 m high, and every passage they use is at least 5.4 m high.

**The same creature is in the major dungeon** (the stop called "The pale centipede"). There it's met in a round cave with no other way out, and lured into a wall. If the owner doesn't want to see it twice, that one should be a smaller kind, because this whole level is built round its size.

## Falls and branches

| If | Then |
|---|---|
| The boards at 4 break | The flooded room, three drowned, a 4 m climb, out at 8. You've missed 5 to 7 |
| You step into the hole at 9 or off the south side of 11, before the wheel | The deep pool, no harm, torch out. Up the stair to the door of 11 |
| You fall from the Keeper's room, or from the hall of the six after the wheel | Dead |
| You let the spiders, diggers or centipedes live | They're there when you come back |
| You kill everybody | Nothing later needs them. The silent rooms are emptier |
| You never find the shoes, the lift or Vant | Nothing is lost that the way on needs |
| You have no rattles left | Every room can be done without one |

## How the story is learnt

| The fact | Where |
|---|---|
| People without eyes dug this | The carvings at 1 and beside each stair, and Vant |
| The Conclave drowned itself | The strip of lead at 8, and Vant |
| The river keeps something below from hearing | The drawing and the line at 20, which nobody can miss, and Vant |
| It came down when it was small, and shut its tunnels with clay | The clay at 1 and 9, the skins at 31 |

## Can we build it

**How sure** uses the guide's words. "All" means that other dungeons need the same thing, so it's built once.

| What the player sees and does | How it's done | How sure | New things to make | The plainer version |
|---|---|---|---|---|
| Blind creatures that hear a walk and not a creep | As above: blind on the record, `CreateDetectionEvent` from a small script (`v2/stealth.md`, section 3). The stealth dungeon needs it too | Made of known parts. First trial | One script | The game's own hearing, and what's lost is said above |
| A rattle you throw, that shakes where it lands | A scroll or lesser power cast with the spell button, whose thrown thing makes the same noise where it lands. Any dungeon with guards can use it | Made of known parts. Second trial | The pot, the sound, a scroll that isn't drawn as paper | A noise-making spell scroll as the game has it |
| Hum and roar that hide a walk | One number in the noise script, and ordinary sounds on each floor | Made of known parts | The hum | Lower the creatures' hearing on that floor |
| The drowned wake when you're close | Blind and deaf, with a box round each that starts the fight for that one | Made of known parts | None | They stand still at fixed spots, with fixed boxes |
| Six in a line | One patrol, started a few steps apart. They're allowed to bunch up | Skyrim does it | None | Four, further apart |
| Spiders that drop from a web | Spiders asleep above, woken by a box that asks whether you're sneaking, and by the threads. A web breaks at any blow. Skyrim's webs don't burn | Skyrim does it, apart from the fire | A roof of web, and fire as an effect on it | Any blow or spell on the web brings them down, with no fire |
| Threads, the wires and the cord on the chest | `TrapTripwire01`. The wires ask whether you're sneaking, because creeping doesn't make anybody shorter. Cutting one is an ordinary activate | Skyrim does it. Not in our records yet | The thread | A plate on the step |
| The stone and the swinging block | A plate and `TrapBatteringRam01`, with the crash as a noise | Skyrim does it. Not in our records yet | A stone ram | The game's own ram |
| Rotten boards that break | A plain fall: a box takes the boards away and plays the break | Skyrim does it | Broken boards | An open hole with a plank across |
| A torch that goes out in water | A script puts it out when you start swimming. A light spell stays lit, which is allowed: it costs the mage magicka and shows nothing that matters | Made of known parts | None | The torch stays lit, and the dark comes from the water |
| Lamps turned low, and seeing your light | Two lights at each lamp, swapped when the six pass. The diggers use ordinary sight, in which your own light counts | Skyrim does it | The low lamp | The lamps never change, and you pass behind their backs |
| The cord that brings one digger | A pull that gives one of them a walk to you | Made of known parts | None | A rattle brings one |
| Vant throws at a light | When you carry a torch in the hall he throws one at you from the ledge, as he'd throw a spell | Made of known parts | None | A noise at your feet, and a pot breaks |
| Vant and Ress gone | Taken away while you're on another floor | Skyrim does it | A rope hanging | They stay |
| The shoes and their stone | Taking them raises the stone and stops the hum. Putting anything there is one prompt, "Put your boots on the stone". The shoes set the player's own loudness to none for a walk | Made of known parts | Shoes, stone | The hum stops for good and you fight |
| The lift | A loading door dressed as a cage, with a lever and a scream | Skyrim does it. All | The cage | The same |
| A lever or wheel that works something in its own room | As in Skyrim, everywhere | Skyrim does it. Our tools can't write it yet. All | None | None. It has to be built |
| The fish, the crocodile | Ordinary water creatures. The crocodile (Journey to Baan Malur's) sleeps until a box wakes it, goes when you're out, and is a second one at the quay | Skyrim does it | None | Two crocodiles and no explanation |
| The water sinks, the ball with it, and the gate opens | Water moved between two fixed heights, as in Nchardak (`moving-things.md`), with the ball and gate timed beside it. It happens while you're on another floor, so it can be a swap. The major dungeon does it too | Skyrim does it | The ball | The swap |
| The white crust breaks | A box at 12 m takes the climbing wall away, and the fall does the harm | Made of known parts | The crust | The white side stops under an overhang at 12 m |
| Dust that jumps in the hum | A drifting dust effect, left out of the patches | Skyrim does it | None | The patches are bare stone |
| The Keeper's spear and bow | Ordinary weapons. The game changes between them by distance | Skyrim does it | A spear, if the combat mods we use don't give one | A two-handed staff |
| It breaks into the hall | The clay is swapped for a broken piece under dust, and the creature is put behind it | Skyrim does it | The clay, whole and broken | It's already in the hall when you look |
| It eats the drowned | It bites, and the drowned are taken away under a splash | Made of known parts | None | You hear it, and the hall's empty when you come out |
| The floor breaks and stones fill the shaft | Two states of the same room, swapped under dust | Skyrim does it | The heap of stone | The stones fall from the roof, and the floor stays |
| Roots that strike | `HistRootTrap01`, from King of the Murkmire: it strikes when somebody comes near (`skyrim-measured.md`) | A mod we have does it | None | A spear trap with a root's shape |
| Shells that give you away | A box on them that puts the centipede by the ledge | Made of known parts | The shells | It's always there when you come out |
| The gulp and the gust | One timer: a sound, moving rags, and the roots switched off for 4 seconds | Made of known parts | Rags that lift | The roots keep their own ten seconds, and you run between them |
| Chains that bring water | A chain worked by hand or by an arrow, a sheet of falling water, and a box for 20 seconds | Made of known parts | The shower | The chain by hand only |
| It can't hear you in the water | The box sets your noise to none. It's made to lose you and waits at the edge | Made of known parts. Third trial | None | It backs away from the water and spits |
| It bites at the spot your blow came from | Each hit makes one noise where you stood | Made of known parts | None | Ordinary fighting: it turns on you when you hit it. You lose the trick of stepping aside, and have to step right out of the water |
| It chokes | A stagger, played again until nine seconds are up, while it's under the water | Made of known parts. Fourth trial | None | One stagger, three seconds, and 1,500 health |
| A pillar stops a charge | The pillar is solid, and it has the end of its lunge to get over | Skyrim does it | None | The same |
| It breaks the bank as it dies | When it dies the clay is swapped under dust, wherever it lies | Skyrim does it | None | The same |
| The clay that breaks from inside | One wall with 1 health, which can't be reached from outside | Skyrim does it | None | A door that opens from inside |
| The river back in its old bed | Swapped while you're underground. The water in the bed is a still sheet with a flow drawn on it | Skyrim does it | The bed's water | The pond is fuller, and the bed is wet |

**What's ours to model:** the slabs, the eyeless heads, the shoes and their stone, the wheel, the ball, the white crust, the clay, the shells, the pipes and a shed skin. The rest is an Orma kit of rounded passages.

**After a save or a long absence.** The place never puts itself back. The wheel, the gate, the clay and who's dead are all remembered. Loading a save in the middle of the break-in starts it again from the wall.

**To change in the place record after sign-off.** "None live here" becomes three diggers, a scholar on a ledge and the Keeper, and the creatures above. The missing scholar's pack on the vault's floor goes. Nothing in the records has been touched.

## Review, 1 January 2027

**First round.** The tunnel out was in two pieces, the silence after the wheel was never played through, several answers weren't actions in our game, and the map left out most of what the words describe. After the wheel the way on is now back through the three floors above, the tunnel out is one tunnel, and the map draws what the page says.

**Second round: faults found.** Most of what hunted by touch, splashes or moving air was new to the game. The water was still too deep to wade. The giant centipede didn't fit its own tunnels. A climber could miss the fourth floor. Two stretches had to be walked in the dark. The Keeper's chain couldn't be done simply. Vant climbed, which nobody but the player can. This design had no build table, no openings and no comparison.

**What changed.**

- One new thing is left: creatures that go by sound. Splashes as a lure, roots that feel the air, a blind crocodile and the quiet way out at the quay are gone.
- The fourth floor is 3 m deep, and afterwards 1 m. The crust drops you 12 m onto dry stone, for 100.
- The Keeper has a spear and a bow and no chain. The fall from the open side is 30 m, so the page now says it kills.
- The tunnels fit the centipede. The ledge doesn't.
- The treasure is the Conclave's strongroom. Vant's pack and his bad leg are gone, and he has a rope.
- Low lamps and glowing weed show the way wherever your own light has to be out.
- The last stair goes down between two heads without eyes.
- The shoes are a find. Only the drowned one you come close to attacks.
- The map shows the block at 5, both ways past the crocodile, the hum in the passage to the shoes, the centipede's way to the Keeper's open side, and the vault from the ledge.

**What was left, and why.**

- After the wheel, the map leaves out the six drowned, the fish and Ress when you pick a place where they've gone (`left` on a stop).
- The page says that the web burns. Skyrim's don't, so that's a row in the table with its plainer version.
- The lead's list of lines to change wasn't among the files, so the whole page was read through again for plain wording.
- The quiet patches stay, because they're what makes you look before you put your light out. They're a box on the floor each.
- There are more than the "one or two" things made of known parts that the guide allows. Nearly all are one small script, each has its plainer version, and four need a trial first: the noise, the rattle, losing you in the water, and the choking.
