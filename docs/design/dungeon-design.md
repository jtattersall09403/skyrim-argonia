# Designing a dungeon

How any place that a player goes into and has to get through is designed: a delve, ruin, cave, mine, tomb, wreck, fort cellar or lair, and
every dungeon of the main quest. It is read whole before one is designed, and its sheet (section 8) is written before a room is made.

**State: a draft for the owner to sign off.** No place is designed or changed by it until he has.

> "a proper, instructive, detailed guide on how to design dungeons, including puzzles as part of the holistic overall design" ... "much harder than the
> Zelda ones, because this isn't a kid's game" (owner, chat, 2026-12-29)

> "Skyrim's puzzles are famously rubbish, so don't base any of ours on those particularly closely. I'm thinking especially of the rotating pillar
> puzzles" (owner, chat, 2026-12-29)

## In short

**A dungeon is one hard problem that the player walks about inside.** Its rooms, foes, traps, locks and supplies are all parts of that problem. The player gets to
the end because they have understood the place, and not because their numbers went up.

"Puzzle" is meant widely here. A door with levers is one kind. So is a gallery with two archers, a flooded stair, a guard who never leaves his post,
and the question of how to get back out with four potions left.

1. **One idea.** The whole place can be said in one sentence about how it works, and every room uses it, bends it or breaks it.
2. **The building is the puzzle.** It can stand in two to four states. Each thing the player does opens one way and shuts another, so old rooms ask new questions.
3. **Shown, refused, reached.** The player sees the prize early and can't get to it. They come back to the same spot knowing more.
4. **Everything asks a question.** Each fight, trap, gap and lock has at least two good answers, and one of them is already in the room.
5. **Safe, worse, turned round, proved.** A rule is learnt where a mistake is cheap, made harder one thing at a time, turned against the player once, and tested at the end.
6. **Hard to work out, easy to do.** It is hard because two rules meet or a habit fails. It is never hard because the clue is hidden, the controls are fiddly or there are more steps.
7. **Failing teaches.** The player can see what beat them, and can try something different within a minute or two.
8. **A build changes the problem and never deletes it.** The lockpicker, the mage, the fighter and the climber each get a way of their own, and it puts them somewhere with a different trouble.
9. **Supplies are part of it.** Health doesn't come back by itself in our game. What the place costs, and what it offers against that cost, is designed.
10. **Never stuck and never levelled.** There is a way on from every spot in every state. Danger is fixed by where the place is.
11. **It explains itself without words.** Things look like what they do, answer at once and sound right.
12. **It could stand nowhere else.** Who built it, what has happened to it and who is in it now decide what the problem is made of. No two dungeons in the province ask the same thing of the player.

### Three tests that throw out a weak design

- **The five locks test.** If the tasks can be done in any order and none of them changes another, it is a corridor with chores on it. Tears of the Kingdom's temples were faulted
  for this. Make the tasks change each other, or cut them to one.
- **The pillar test.** If the answer can be read off a wall, or found by trying every setting in under a minute, it is a lock with extra steps. Skyrim's turning pillars and claw doors fail
  both ways. So does any stone, ring or dial of ours that is turned until it matches a picture.
- **The one room test.** If a room could be lifted out and put into another dungeon without anyone noticing, it isn't finished.

### Where else to look

| For | Read |
|---|---|
| what is under each place of the province, the five kinds of delve and the joined systems | [underground](underground.md) |
| what a place record may promise, and what makes a place a discovery | [places of wonder](places-of-wonder.md) |
| what the game can move, and each kind's limits | [moving things](../research/skyrim/moving-things.md) |
| what each people's lore gives for machines | [things that move, by people](../../story/lore/topics/moving-things.md) |
| laying, lighting and meshing rooms from a kit | skill `place-kit-rooms` |
| what a lethal place owes the player | [late-game dangerous places](../research/world/late-game-dangerous-places.md), section 9 |
| rewards by danger | [what a place gives](../research/world/new-world-place-gives.md) |

The evidence, with links and quotations: [Dark Souls 1's levels](../research/dungeon-design/dark-souls.md),
[Dark Souls 1 as a set of puzzles](../research/dungeon-design/souls-as-puzzle.md),
[Zelda and physics puzzles](../research/dungeon-design/zelda-and-physics-puzzles.md),
[puzzle boxes, hard puzzles and several answers](../research/dungeon-design/puzzle-box-and-difficulty.md),
[what our game gives a puzzle](../research/dungeon-design/puzzle-mechanics.md),
[what mods have added to the engine](../research/dungeon-design/engine-extensions.md),
[Bethesda's and modders' guides](../research/dungeon-design/skyrim-guides.md),
[Skyrim's dungeons measured](../research/dungeon-design/skyrim-dungeons-measured.md). The last two are for how rooms are built and what they cost to run. The design is taken from the
others ([0034](../decisions/0034-ask-how-bethesda-did-it-and-do-the-same.md), point 6).

## 1. How big, how high, how many

The sizes are those of a record's `under`. The floor, height, foes and lever figures are the medians of Skyrim's own dungeons (31 measured, by
class of floor area). The loops and problems are set above Skyrim's on purpose: of its 167
dungeons 74% have a trap, 59% a lever and only 22% a puzzle piece.

| | small | large | sprawling | a main quest's dungeon |
|---|---|---|---|---|
| Rooms | 1 to 3 | 4 to 8 | 9 to 30 | 12 at least, most 20 to 35; Orestheia about 60 |
| Floor to walk on | to 2,000 m² | 2,000 to 5,000 m² | 5,000 to 12,500 m² | 7,500 m² and more (Bleak Falls Barrow has 10,082, the Teeth of Sithis 14,127) |
| Levels | 1 or 2 | 2 or 3 | 3 to 5 | 3 at least, most 5 or 6 |
| Lowest floor to highest | to 24 m | 24 to 33 m | 33 to 42 m | 42 m and more |
| From the door to the furthest room | 210 m | 380 m | 500 to 900 m | 900 m and more |
| That distance at a run, with no stop | under 1 minute | 1¼ minutes | 1½ to 3 minutes | 3 minutes and more |
| Ways round (loops) | none needed | 1 | 2 | 2 at least, most 3; one of them comes back to the door |
| Ways out | 1 | 1, and a short way to it from the boss | 2 | 2 |
| Problems of the place (section 4) | 1, done well | 1, in three steps | 2 or 3, out of one rule | 3 or 4, out of one rule and what it is combined with |
| States the building can be in | 1 or 2 | 2 | 2 or 3 | 3 or 4, never more |
| Fights that ask a question (section 6) | 1 to 3 | 4 to 7 | 7 to 12 | 10 to 15 |
| Kinds of trap | 1 or 2 | 4 | 5 | 5 to 7 |
| Levers, wheels and chains | 1 or 2 | 3 | 5 to 7 | 7 and more |
| Foes | to 12 | up to 35 | 35 to 55 | 35 to 55 |
| Boss | none or 1 | 1 | 1 | 1 |

**Minutes of play.** The rule's hardest use is planned at ten to twenty minutes the first time, and a fight that asks a question at two to five, with its failures. Nintendo planned ten minutes for a
whole shrine meant for children. These are plans, so the first one walked is timed and this line is set to it.

### How long each one is

The owner's rule (2026-12-29): lengths vary, decided case by case by what suits the place and by its danger. Harder places are longer, and the province as a whole has a good spread. The band is where the place stands on the map and never the player's level.

| Band | Rooms, usually | May be as short as | May be as long as |
|---|---|---|---|
| D1 | 1 to 6 | 1 | 10 |
| D2 | 3 to 12 | 1 | 18 |
| D3 | 6 to 18 | 1 | 30 |
| D4 | 12 to 28 | 3 | 40 |
| D5 | 20 to 40 | 6 | 60 |

Choose in this order:

1. **What the place is.** A wreck has the rooms of a ship. A beast's hole may be one room at any band up to D3. A king's burial city is long because it was a city. A place is never padded or cut to reach a figure.
2. **Its band**, by the table. A place outside "usually" has a line on its sheet that says why.
3. **Its neighbours.** Of a dungeon and its three nearest, no more than two are of one size (small, large or sprawling), and a player who goes from one to the next should not be able to guess the length.
4. **The province.** The sizes are counted for each band whenever a batch is designed. Longer on average at each band than at the one below, with some short, savage places high up and one or two long, gentler ones low down. Of the 103 places with a puzzle line today, 41 are "large" ones at
   D3, so that is where the lengths have to be spread the most.

The record's size word (`under`) is made to agree when the place is designed. **The main quest's dungeons** follow the same rule among themselves, but each has many rooms on several levels, so the last column above is their floor, and their length above it comes from their band and from what the quest needs. Finished places
that are only being added to are the exception.

A short one is still good: it asks one hard question and stops.

## 2. The order of work

1. **What happened here.** Who built it, what for, what has gone wrong since and who is in it now. Two or three plain sentences.
2. **The idea.** One sentence about how the place works that the player will know at the end and doesn't know at the door. "Whatever smoke you clear from one hall fills another." It comes from the
   builder's row in section 5 and from what went wrong.
3. **The kind of problem**, from the list in section 5, chosen against the nearest dungeons.
4. **The states.** A table with a line for each state of the building, and for each part of it what is open, what is shut and who is awake. If two lines differ in only one place, one of them goes.
5. **The net.** Rooms as boxes and ways as lines, by level: every lock and key, one-way door, drop and climb, and the state that each needs. Section 3 is the check.
6. **The steps.** Safe, worse, turned round, proved, each given a room on the net (section 4).
7. **The questions.** Each fight and trap written as a question, its answers and its cue (section 6).
8. **The ways through** for each build (section 10), and **what it costs** (section 11).
9. **The audits** in section 8, on paper. A design that fails one goes back to step 2, 3 or 4. It isn't patched.
10. **Rooms bare, then walked** end to end before one is furnished (`place-kit-rooms`). Then foes, traps and moving parts; then light and things; then the faults.

Expect to throw drafts away. The maker of Patrick's Parabox kept 364 puzzles and dropped over 600. Two or three ideas are tried on paper for every one that is used.

## 3. The shape, and the building as a puzzle box

### The building has a state

- **One thing in the middle changes the whole.** Water, smoke, light, a bridge, a great weight, a fallen floor, who holds the levers. In Zelda's best dungeons the building itself is the lock: a tower drops a floor
  onto the one below, a temple turns over, one room's water level is another room's key.
- **Two to four states and no more.** Few enough to hold in the head, so that the player can plan. Hard puzzles grow very fast with each rule added.
- **Every change gives and takes.** The lever that lowers the bridge lets the archers cross it. If a change only gives, it is a door with a long handle.
- **The state is plain from the middle.** From the main hall the player can see or hear which state it is in, and every lever that changes it can be reached from there quickly. Ocarina's
  Water Temple went wrong at exactly this.
- **About half way, the old rooms ask something new.** A find, a break or a change of hands makes the rooms that the player knows into different ones. That doubles the dungeon without a new room.

### The net

- **Start from a loop.** Two ways between the door and the goal, with different trouble on each. Then put a smaller loop with a lock and its key inside one of them. Two or three loops are enough.
- **Come back to where they have been.** From the far end of a branch the player opens a way to somewhere they know, and it stays open: a barred door, a kicked-down ladder, a gate with
  its lever on the far side, a drop into the first hall.
- **Shown, refused, reached.** From the first hall they see the prize, the great door or the light at the bottom. From deep down they see back up to where they stood.
- **A shut way is remembered.** A lock is met before its key, so that finding the key is a thought ("that door!") and not a prompt. Each shut way looks different from the others.
- **Hub, spokes or neither.** A hall in the middle works when the wings change each other. It fails when each spoke is a separate errand. Other shapes are in section 5.
- **Join the levels in odd places.** A shaft that skips a level, a level that can't be crossed without going above or below it, a flooded way, a way in half way down.
- **One main direction**, down into dread or up toward a goal, and then one quick way that folds it back to the start.
- **One big thing to steer by** on each level, seen from most of its rooms. The player should find their way without opening the map.
- **A choice is a real one.** They see, hear or smell the difference before they pick.
- **A quiet room** after each hard stretch, warm or lit or beautiful, with nothing in it that attacks. The first room is safe too.
- **No walk back through empty rooms.** From the boss to the open air is shorter than the way in.
- **The last third is as good as the first.** Critics fault Dark Souls' last areas here. Lay the bottom before polishing the top.
- **Long sights are broken** by a bend or a stair, so that no line of sight passes through more than three to five room openings.

### Locks, keys and never being stuck

A **lock** is anything that stops the player, and a **key** is anything that gets them past it: a lever, a thing carried, a fact learnt, a state of the building, a key.

- **Knowledge is the best key.** The player could have opened it on the first minute if they had known. It can't be lost, sold or picked.
- **A small key is a ticket**: it buys one door, and choosing which door is a decision when there are two.
- **The great key** is deep in the hardest wing, and winning it shows that the player has understood the rule.
- **A thing that opens the way is used at least three times**, each time differently, or it is only a key.

The audit, done on the net before any room is laid:

1. List every lock with every key that opens it, and the state each needs.
2. Start at the door with nothing. Mark every room that can be reached, in every state that can be made from there. Add what is found there. Repeat until nothing new opens. Everything on the main way must be marked.
3. Do it again from the far side of every one-way door, drop, flooded room and moved bridge, in the worst state. There must be a way on or a way out. A gate that can shut behind the player has a lever on both sides.
4. Anything that the player can use up, drop, sell or break is never the only key.
5. A lock whose key isn't certain (a rare spell, a high wall, a master's skill) stands off the main way.
6. A drop is chosen or seen. A fall of over 8.6 m hurts ([minor place promises](../research/skyrim/minor-place-promises.md)).

### Climbing

The player can climb any fixed wall steeper than about 45 degrees ([how the climbing mod decides](../research/mods/climb-anything.md)). So **every dungeon is designed knowing it**, and **some use it on purpose**. About one in five has a climb as part of
its problem. The rest only make sure that it does no harm. It is one tool among many.

- **Stamina decides how far.** The owner has ordered it to work as in Breath of the Wild (2026-12-29; [the change](../phases/climbing-stamina.md)): moving on a wall costs stamina, none comes back until the climber stands on something, and at nothing they
  fall. Every design assumes it. The change is still to be made, so nothing that needs it is built first.

  | From one resting place to the next | Who can do it |
  |---|---|
  | to 8 m | anyone, with some to spare. The most that the main way ever asks, and there is another way too |
  | 8 to 12 m | anyone with 100 stamina who starts fresh and doesn't dither. A fall from here hurts |
  | 12 to 27 m | someone who has raised their stamina (27 m is about 200), or drinks on the wall |
  | more | nobody in one go. It needs ledges, and finding the line between them is the problem |

  The figures are worked out from the mod's own costs (10 a second at 100 units a second, 12 to pull over the top). No climb has been timed in our game.
- **Heights are fixed** and never follow the player's level. A wall that is out of reach today is a reason to come back.
- **What stops a climb is what the wall is**: a deep overhang, broken or narrow rock, bars, a thing that moves, or a start from deep water. Nobody can climb with a weapon drawn, sneaking or riding. A wall that must not be climbed is built as one of these, and it looks
  it. There is never an invisible wall.
- **Good uses.** A climb that is open only in one state of the building. A way up that archers can see. A climb over a sleeping thing, where a fall wakes it. A long wall with one ledge to rest on, and something living on the ledge. A choice between a short
  bare wall and a long one with ledges. A look down from a height, which shows how the floor fits together.
- **The climb audit.** From each room, look at every wall, shaft, window and ledge. Whatever can be reached by climbing is either meant, or out of reach
  of the best climber with a potion, or shut off by its shape. A climb may skip a room. It must not skip the idea.

## 4. The problems of the place

**A problem is a rule about the place, found out by trying it.** It is never a code read off a wall and typed into the wall beside it.

### The steps

1. **They see the goal first**, and what stands in the way.
2. **Safe.** They learn the rule where a mistake costs nothing. No foe is in this room, and what a mistake sets off happens where they can see it and are not standing.
3. **Worse, by one thing at a time.** A longer way, a foe on the far side, less light, less air. If two things change at once the player can't tell what beat them.
4. **Turned round, once.** Something they had come to trust works against them. The smoke that kept the nest asleep is on the way home. Dark Souls lets a player open chests safely for hours before the first one bites, and that chest
   can still be told from the others by its chain.
5. **Proved** at the end, together with one other thing they know, under some pressure, on the way to the prize.

### What makes it hard, and what doesn't

| Use | How it is hard | An example of the kind |
|---|---|---|
| **Two rules meet** | each is known, and nobody has said what they do together | the light that opens the door also wakes what is behind it |
| **The answer is made somewhere else** | what is done in one room is needed in another, or in another place altogether | two of Breath of the Wild's shrines hold each other's answer |
| **Something is taken away** | light, air, quiet, a weapon, the way back | a hall that has to be learnt lit and crossed dark |
| **A habit fails** | what has worked three times is wrong the fourth, and there was a sign | a floor that has always been safe where it was worn |
| **Working backwards** | the end is seen, and the state that allows it has to be worked out | the bridge is up when the gate is open, so how was the cart got through? |
| **The machine is broken** | the player works out what it was for, then what part is missing | a sluice with one chain too few |
| **One thing does two jobs** | using it for one gives up the other | the block that holds the gate is also the only cover |
| **Too little of something** | there are three lamps and four rooms | the stones at the bottom of Orestheia |

| Don't use | Because |
|---|---|
| more steps of the same kind | it is longer and no harder. Pulling a fourth lever teaches nothing |
| a hidden switch, a dark corner, a tiny clue on the only way | it tests eyesight or patience |
| fine control: rolling a ball, tilting a maze, a jump measured in inches | the player knew the answer and was refused it |
| guessing what the designer meant | a sign nobody could read is not a sign |
| symbols to match, rings and pillars to turn, a code in a note next door | the pillar test |
| waiting | a lift ride or a slow gate on each try punishes thinking |
| riddles in verse and jokes | they belong to no place in the province ([places of wonder](places-of-wonder.md), rule 7) |

### In every problem

- **One sentence says the thought.** "They have to see that the way out is through the room they just flooded." If it takes three sentences, it is three puzzles.
- **No more than three rules are live in a room.**
- **At least three clues to anything that is needed**, of different kinds and in different rooms: something seen, something heard, something done by a foe or a body. The clue for a step is in sight before the step is.
- **A wrong try says why.** The gate lifts a hand's width and drops. The lamp flares and dies. The player learns more from it than from standing still.
- **Trying everything is a bad plan.** Either there are too many ways, or a wrong one costs something, or the place says only that a whole set is right and not which part of it (Return of the Obra Dinn confirms three answers at a time).
- **Hunt down the dull way past.** Much of the testing of Baba Is You went into removing answers that weren't interesting. A clever way that nobody planned is kept. One that skips the thought is closed by the building's shape.
- **It answers at once**, with a sound and something seen to move. If the thing that opened is out of sight, the player hears where it is, and it can be seen from where they stand or on the way back. The view is taken from them for a moment
  only if that has been tried.
- **Things look like what they do**, the same way in every work of that people. What can be moved looks loose. What is fixed is tied down, mortared or sunk.
- **It stays solved.** So does everything that the player has opened, freed, broken or drained.
- **The journal gives the goal and what has been learnt, and never the answer.** A side room that is worth finding is behind a smaller problem of the same kind, and its reward is real.

### What our game can do

A problem is made of these parts. **Now** means that Skyrim's own content does it with records and scripts that we hold. **Trial** means that it is new to us, and is made and walked once before a second
is designed on it. **Plugin** means that it needs code of our own first. The measurements are in [moving things](../research/skyrim/moving-things.md) and
[what our game gives a puzzle](../research/dungeon-design/puzzle-mechanics.md), and this table never says more than they do. What the engine can't do is called impossible only after looking at what a mod, our records and scripts, or our own plugin could add.

| Part | What the player does | State |
|---|---|---|
| Lever, chain, wheel, plate or button to a gate, bridge, stair or stone block | pulls, pushes or stands on it; the thing opens, shuts, slides out or turns | now; our own lever-to-gate block needs its trial |
| Two gates on one chain, or a lever that does one thing pushed and another pulled | one opens as the other shuts | parts are there now; the pair is a trial |
| Things worked in an order | strikes, lights or pulls them; a wrong one costs something | our `sequence` block is made; its first walk is owed |
| Water at two to four heights in one closed room | works a wheel; swims up, walks across the bottom, or crosses on what floats up | now in the game's own content; trial for us |
| Weights in a pan, bowl or basket | puts a thing in or pours water; the partner moves | trial. It is a lever that looks like a weight. Nothing is really weighed |
| A plate that something lies on | drags a body onto it, sets down something heavy, or has a summoned creature stand on it | now |
| A plate, cable or rune set off from far away | shoots it, or throws a spell at it | now. So every plate has an answer for an archer, meant or not |
| A thing carried that changes what happens round it | carries a stone and a barrier lifts; carries a lamp or a smoke pot and beasts keep off | the stone, now; the others, trial |
| Something struck by an arrow, a spell or a weapon | shoots a rope, a bell or a lamp; burns a web | trial. The scripts are in our mod list and haven't been tried on our version of the game |
| A door or thing that answers a kind of magic | casts any spell of that school or that element, reads a scroll or uses a staff | now in the game's own content; trial for us. Never one named spell |
| Light and dark | puts lamps out or lights them; foes see or don't; a thing lives only in the dark | now for who sees whom; trial for a door that asks how light it is |
| Light moved from place to place | opens a shutter or turns a mirror; one light goes out and another comes on | trial. The beam is drawn, not bounced |
| Fire, oil and gas | lights oil by spell, torch, fire arrow or a lamp shot down; burns gas off from a distance | now |
| Smoke, bad air, cold or heat in a whole wing | sends it somewhere else | trial. It is a hurt that is switched on and off |
| Something that falls or slides once | cuts a rope or knocks out a prop; it comes down and stays down | now for pieces the game has; trial for a new one |
| A beast asleep in one state of the building and awake in another | changes the state, or makes a noise | trial |
| Bait and noise | rings, throws or lays something; the beasts go there | trial. One of our spells already throws a noise |
| Foes who fight each other, run, or are calmed | uses an illusion, or lets something in with them | now, with limits by the foe's level that are the foe's own and fixed |
| Traps: darts, spikes, blades, rams, falling rock, fire, gas, lashing vines | sees the tell, goes round, sets it off from a distance or leads a foe into it | now. Skyrim's own trap damage goes up with the player's level, so ours have their own fixed damage |
| Trap doors, floors that fall | steps on it, or drops through on purpose | now |
| A wall to climb, a ledge to rest on | section 3 | now; falling when stamina runs out is on order |
| Water to dive in | section 11 | now |
| Lift, sledge, raft or turning floor that carries the player | rides it | plugin. A thing that moves while they stand clear, and is crossed when it has stopped, does not need it |

### What could be added to the engine

Skyrim's modders have added things that the game couldn't do. These are the ones worth most to a dungeon for the least work, best first ([the evidence](../research/dungeon-design/engine-extensions.md)). **None has been tried in our game.** Each needs one
trial, and until it passes a design may only offer it as an extra way through, never as the main one.

| Addition | What it gives a dungeon | How |
|---|---|---|
| 1. A noise that foes go to look at | bells, falling pots, a stone thrown down a well | our own records and scripts |
| 2. Throwing things, with their noise, weight and breakage | distraction, a far target, a thing knocked down | an open mod we could depend on (Grab And Throw) |
| 3. The game knowing what the player has picked up or put down | a lamp or a stone that changes the room while it is carried | a mod that we already have |
| 4. Our own walls, floors and vines that break | a way opened by force or fire | our own records |
| 5. Rising air, slow falling, a current that pushes | shafts that lift, long drops, a flooded passage that carries you | a mod that we already have; smoothness is the question |
| 6. Water that freezes where frost hits it | another way across for whoever has a frost spell, staff or scroll | our own records, at set places |
| 7. A plate that truly weighs what lies on it | anything heavy will do, so there are many answers | a small plugin of ours |
| 8. Foes hurt by being knocked into walls and off ledges | where a foe stands becomes the answer | a mod to be read first |
| 9. The view turning for a moment to what has just opened | the player sees what they did | a mod to be read first |
| 10. Floors that carry the player | lifts, rafts, turning rooms | a large plugin of ours, the dearest of them |

With them come new ways to skip things, so each is read against every carried stone and every gap. The maker of one well-liked set of puzzle mods puts a grille wherever a free hand would spoil the problem, and gives every loose thing a way to be put back.

Nothing was found, in any mod, for light that truly bounces off mirrors, sea or river water that rises, fire that spreads by itself through grass, a recorded copy of the player, or swinging on ropes. A chain of placed things can look like the third.

What isn't in our game, whatever a guide to Skyrim says: shouts, so nothing asks for one; followers, so nobody can be left standing on a plate; slowed time, teleporting and passing through walls. Floating (Levitate) is one prize in one place, so no dungeon needs it and each
one is read once for what it would skip.

Not to be designed: anything that depends on where a loose object rolls, floats or comes to rest; balances that truly tip; sea, lake or river water that changes height; a wall that turns out not to be there. Where a scene seems to need one, the player does it with the activate
key and the thing moves in one planned way.

## 5. The province's works

Whoever built a place decides what its puzzles are made of. The lore of each row is in [things that move, by people](../../story/lore/topics/moving-things.md), with its pages. What is ours is marked.

| Builder | What their works do | Made of | How they fail now | From the lore, and ours |
|---|---|---|---|---|
| **The old Argonians**, in xanmeers | weights on pulleys set level against carved signs (*tutan-wei*); a lever that opens when it is pushed and does harm when it is pulled (*bijum*: in the lore it drops the floor); water gates and halls set to a height; darts, closing spikes, blades, fire, a beast let loose; ropes of flint vine | black or green stone, bronze, vine | silted channels, lost weights, gates that no longer shut, floors gone. Nobody can make new ones since the Duskfall | lore: all but the water gates, which are known from Solstice alone; carrying them here is ours. Vakka stones, which still power some temples in Murkmire, are used in no other region |
| **The Barsaebic Ayleids** | light stones that work a door from the right stand; keystones that harm whoever holds them; basins, wells, canals and sluices | white stone, blue and green light | stones stolen, wedged or gone dark; channels silted | lore: keystones, welkynd gates, wells. Setting stones out as a puzzle is ours |
| **The Kothringi** | sound: tuned bronze doors, bells, a beat struck on a drum; light on beads, glass and silver; hoists and bridges on metal rope | silver, tin, bronze, twisted metal rope, round stone rooms | snapped ropes, lost notes, doors out of line | lore: chimes, drums, metal rope, beads, judging a thing by its sound. Doors that answer a tune are ours |
| **The Lilmothiit** | no machines. False ends, runs too narrow for a sword, thin floors over pits, a draught that stirs a kite, mould that glows only when the torch is out, a blade's own print in clay | dug earth, shell, clay | little to fail; others have moved in | lore: nomads, orange kites. All their hiding is ours |
| **The Velothi and Dunmer households** | the order of a family's dead; Mephala's threads, some to pull and some to leave; lamps and strider shells drawn along on chains; a windlass for the river chain | brown stone, bronze lamps, chitin, silk | towers lean, halls fill with sand or ash, furniture has slid to the low end | lore: house burial, Mephala's cults, shells. The puzzles are ours |
| **The Orma** | touch and echo, with no light at all | smooth-worn stone | nothing | lore: born without eyes. The rest is ours |
| **The Empire** | portcullis and bar, sluice, drain, winch, drawbridge, flue. Each does one plain thing, and two of them on one chain make the trouble | square stone, iron, oak | rust, drowned footings, the garrison's own repairs | lore: Cyrodiil's forts have levers, gates and drawbridges. Those in ours are ours |
| **Mines and quarries** | carts, props, pumps, air doors, gas, loose roofs. All of them hurt what follows you as easily as you | timber, iron, rope | flooded, burned in 3E 427, propped badly | lore: Soulrest's mines and their burning, peat fires. The gear is ours |
| **The clay peoples** | dampers, flues, dams and channels: heat, smoke or water sent somewhere else | red or brown clay, glazed | cracked, cold, blocked | ours, from their craft |
| **The living tribes** | snares, swinging weights, flint vine, bait, and the stakes that pin the dead | wood, vine, bone, reed. New, and mended last week | nothing has failed; somebody is looking after it | lore: flint vine, grave-stakes, totems that call beasts, plants that a haj mota follows |
| **Nobody: the wild caves** | burning gas, steam, lightning through shallow water, falling rock; beasts that come to bait, noise or blood | rock, water, root | | lore: gas, peat fire, vents, wamasu eggs. Their use is ours |
| **Shipwrights** | a deck on its side, cargo that slides, tackle, air trapped under a deck, the crew's own habits | timber, rope, canvas | she sank | ours, from how a ship is rigged |
| **Outlaws** in someone else's ruin | warning strings, tripwires, stacked furniture, a mended portcullis. They can be turned on whoever set them | whatever was lying about | they were made in a hurry | ours |
| **Dwemer, Nords** | none in the province. Nothing of theirs is used | | | |

### How it varies by region

The region changes what the works meet: its water, its ground, its beasts and who came after.

| Region | What is most met there | What the region does to it |
|---|---|---|
| Benthic Yobesh | old Argonian spires | the works are under the sea: air has to be found first, and light comes from oil, sap or the sun stone |
| Murkwood, and the lethal heart | drowned and overturned temples, living snares, stakes | root and silt have grown through everything, and nothing lies the right way up |
| Barsaebica | wild elves, Imperial drains above them | white water works, robbed for their stones |
| Kotherra, Nha-Enasa, Aunike Ridge, Blackwood's hills | the Kothringi | dry stone, ropes and light on the ridges; water and drums lower down |
| Hatandros Bight, the Arnesian Jungle, Okuwun-Rahei | Dunmer tombs and manors | leaning, sanded up, full of spiders |
| The Chixathe Mesa | every builder in turn | fire below, drops everywhere, carts and props |
| Cape Percar, the Tulmek Washes | burned and flooded mines, mixed ruins | gas and coloured salts; pumps |
| The Althii Archipelago | the fox-folk and shipwrights, with smugglers in both | narrow dry runs, a door under water, traps set by the people living there |
| Lake Ulaish, Banujha, the Valley of Storms | clay, glass and a scatter of all kinds | smoke, heat and gas |

### No two alike: the eight choices

There are 92 places in the province that would have a problem of their own, and the main quest's dungeons besides. What makes them one family is the twelve rules at the top of this page. What makes them different is **eight choices**, made in this order and written at the top of each sheet:

1. **Who built it**, and who has changed it since. The table above.
2. **What is worked**: water, smoke, weight, light, sound, rope, stone, air, beasts, the dead, cargo, cold.
3. **The kind of problem** (below).
4. **The shape** (below).
5. **What is taken away**, if anything: light, air, quiet, height, the way back, a safe floor, time.
6. **Who is in it now**, and what they want: living there, robbing it, guarding it, trapped in it, or nobody.
7. **What the builds get**: which two or three have a way of their own here (section 10).
8. **How it ends**: a fight, a choice, an escape, a thing mended, a truth, or a quiet room.

**The rule of difference.** Set beside each of its three nearest dungeons, and beside the main quest's dungeon before it and the one after, a place shares at most two of the eight. And no pair of *what is worked* and *kind of problem* is used twice in the province. Eight places work with
water, and they are fine if they are eight different kinds of problem.

**Kinds of problem.** One is chief in each dungeon.

| Kind | What the player is working out | Suits |
|---|---|---|
| **The building that changes** | which state to leave it in, and in what order | xanmeers, Imperial works, kilns |
| **The broken machine** | what it was for, and what is missing | Ayleid water works, mines, the old Argonians |
| **What happened here** | the truth, from bodies, rooms and things out of place. The truth is the key | tombs, wrecks, burned mines |
| **Something to carry** | how to get a thing through that hates light, water, noise or being put down | elven stones, a lamp, a living root |
| **Not enough** | what to go without | few lamps, few stones, little air |
| **The hunter** | how to get about with something in there that can't be beaten yet | root caves, drowned temples |
| **The siege** | how to take a place from people who know it, room by room | forts, outlaw ruins, prisons |
| **Turned on its keepers** | how to make the place fight for you | xanmeers, tribal snares |
| **One way in** | how to get out, once the door has gone | pits, sinkholes, a ship on her side |
| **Two places, one answer** | what was learnt over there that opens this | towers in sight of each other, twin tombs |
| **The false place** | which part of what you are shown is a lie | the fox-folk's burrows, cults |
| **The ascent, or the descent** | the line up or down a great wall, shaft or drowned well | shafts, leaning towers, cliffs |

**Shapes.** A shaft with rooms round it; a ring round something shut; two halves that mirror each other; a spiral; a hall with wings that change each other; a long line folded back on itself; a place inside another builder's place; a tower on its side; a drowned
level under a dry one; a city street with houses that open into each other; a net of burrows with no middle.

**A small place is one of these done once.** One room, one hard question, one real prize. It leaves out steps of section 4 and never the thought.

**What stays the same everywhere, so that skill carries over.** A people's works behave alike in all their ruins: the old Argonians' two-way lever is always the same lever. The signs for "loose", "fixed", "trapped" and "warm" don't change. Rules learnt in one place come back in another.

The planned line of each place, its builder and what is worked are in [`puzzles.json`](../../newworld/proposals/issue-166/puzzles.json) until the owner has approved them, and in each record after. Before one is changed or added, its three nearest are read.

### A rule learnt in one place serves in the next

These are planned, so that a player who explores is better at the hunt:

| Learnt at | Used again at |
|---|---|
| The two-way lever: the cave under Risen Lotus (main quest 2), in safe country | Stone Claws, the Tumbled Xanmeer, and the levers of Teku-Sul (quest 13) |
| Weights, by filling a bowl: The Open Hands | Turtle Gate, Bucalos |
| The old Argonians' water gates: Eurydike (quest 9), where the cistern teaches it | Teku-Sul's tower water (quest 13) and again from the other end (quests 17 to 19); Ayiin, by the plan in Sunken Grove's floor |
| Two gates on one chain: the South Watch cellar (quest 6) | Fort Chalkmoth (quest 12), Blackrose Prison (quest 14), Fort Blackdoor |
| A door struck in order: the plates at Eurydike (quest 9), the Knocking Gate | the great door and all the lower doors of Orestheia (quest 15) |
| Light stones on their stands: Aransel, Joxhi, Daystone Cut | the elven halls under Orestheia, White-Tooth Mound |
| The order of a household's dead: Maren Tomb | Vorannuhl (quest 16), Kaochalit |
| Lightning in shallow water: Wamasu-Uxith or Vorannuhl (quest 16), whichever is reached first | the other |

A thing found in one place may also mend another. The metal rope made at Ropewalk mends the basket and streets of Korydon and the cage at Ninth Shaft. The bronze pin from the Tumbled Xanmeer mends the gate at Ayiin. The
wheel that lies at Vicrium drains the end of the road at Eurydike. Each is optional.

### How danger changes it

Bands are fixed by where a place stands, and nothing is levelled against the player ([0035](../decisions/0035-nothing-is-levelled-against-the-player.md)). A player who goes in too early meets the whole of it, and can leave. The thought is grown up in every band. What rises is how much has to be
held in the head, how far the clue is from its use, and what being wrong costs.

| Band | The problem | Where the clue is | Being wrong | Foes |
|---|---|---|---|---|
| D1 | one rule, two states, one real thought | in sight of the problem | hurts, and shows why | few, and each asks something |
| D2 | one rule, turned round once | a room or two away | hurts, and wakes somebody | where the answer has to be carried out |
| D3 | two rules that meet | another wing, or half lost | may kill someone who is careless | they use the works too |
| D4 | two rules and something taken away; one learnt in an earlier place | several, and none enough alone | kills, and the player can see how | they are part of the machine |
| D5 | the works are broken, reversed or drowned, and the player has to see how they were meant to go | only in what the machine does | kills | whatever lives here knows it better than the player |

A quest that sends a new character somewhere never sends them to a hard ruin.

## 6. Foes and traps as problems

This is what Dark Souls does best, and most of our dungeons' minutes are spent in it. **A fight is a question that a room asks, and the answers are already lying in the room.** Foes are hard because of where they stand and what they do. Giving one more health is not design.

### Writing one

Each fight on the sheet is one line: **the question / at least two answers, one of them made of the room / where the player first sees it coming / the reward.**

> *Two archers on the far ledge cover a bare stair.* Answers: the broken pillar half way up shields you from one at a time; a noise in the side passage brings them down; the ledge can be reached by a 7 m climb behind them. Seen from the door below, where one of their arrows is
> stuck in a dead man. Reward: their ledge looks down on the lever.

### Changing one thing at a time

The Undead Burg, Dark Souls' first real level, does nothing else for twenty minutes. In our words:

| Step | What is there | The one new thing |
|---|---|---|
| 1 | two weak swordsmen in a small space | a foe |
| 2 | one of them throws fire from the edge of a drop, one stands inside a doorway | two threats of different kinds. Chasing one shows the other your back |
| 3 | an open square, two swordsmen, a crossbow above | open ground against cover |
| 4 | a narrow bridge under the fire throwers, a knight who comes from the side a few seconds later | time |
| 5 | a thrower behind, two in front, a stair and a ladder to a roof | the same parts in a new order |
| 6 | two knights under a stair, a slow spearman, an archer on a turret | somebody who punishes standing still. Looking round first, and climbing the turret, is the answer |

Everything on the bridge can be seen before it is crossed. A player who dies there knows why.

### Questions a foe can ask

Take a different one for each fight. No more than three foes come at once unless the room gives a way to split them.

- **Turn your back on which?** Two foes placed so that facing one shows your back to the other.
- **Why won't they stay down?** Something in the room raises, heals or shields them. It is in sight.
- **How do you reach the one doing the harm?** The archer, the bell ringer, the one who works the gate.
- **Where do you want to fight?** This room is bad for you and the one before is good. Will they follow?
- **What does this one never do?** Leave its post, turn quickly, look up, go into the light, go into water. The giant who guards a door can be passed by someone who watches.
- **What wakes it?** Noise, light, blood, the thing you came to take.
- **Who else is hurt by this?** The dart plate, the falling rock, the bad air and the beast in the pit don't take sides.
- **What if you don't fight?** A foe can be passed, bribed with bait, shut in, or let out onto somebody else.
- **What did they know?** Foes who live there use the works against you, and they stand clear of the floors that fall.

What our own fighting gives the designer: a dodge costs stamina, so a long stair or climb before a fight matters. A parry works on people and draugr only and not on beasts. The foe can be locked on to, so a second one out of sight is a real threat. Foes follow into
water, and heavy armour sinks. Crocodiles stay in the water.

### Traps

- **Every trap can be seen, heard or read before it fires**: its plate, its scorch marks, the bones under it. Dark Souls' makers wanted things that "screamed" trap.
- **Met first where it can be watched**, then where it matters, then where it can be used.
- **At least one can be turned on the people who guard it.** The way through Sen's Fortress is learnt by leading its snake men onto their own dart plates.
- **It has room to move**, a way past, and a way to be stopped if it fires again. A trigger box is at least 128 units (1.8 m) thick.

### Trust, and breaking it

- **Teach a habit, then break it once**, with a sign that a careful player can catch. Once in a dungeon is a shock. Twice is spite.
- **An ambush needs the room's help.** There is somewhere to go and something that gave it away. Foes simply let out behind the player are what critics fault in Dark Souls 2.
- **Warn with sound.** Something walks about under the floor for half the dungeon before it is met.
- **The only way on is never hidden.** Hidden things are prizes.

### The boss

- **The boss is the exam.** The room holds the thing that the way there taught: a ledge to drop from, a gate to shut, bad air to let in.
- **Using it is quicker or safer, and never the only way.** A player who fights well and thinks badly can still win, slowly.
- **Never a boss that can only be hurt when a trick is done.** Dark Souls' Bed of Chaos is that, and its director has said that it is the thing they regret most.
- **What was broken in the fight stays broken** when the player comes back to it.

### One other party

Somebody else in the place is after something: a robber band, a prisoner, a beast that hunts the others. The player can free them, follow them, use them or be hunted by them. What becomes of them changes at least one later room. They are not a companion and don't
follow the player about.

### Light

It is strongest on the way on, on the lever and on the prize, and it always has a source. Darkness is used only where darkness is the problem, and then the footing is fair. The caps on lights are `place-light`'s. **A room is somebody's**: what it was for is settled before it is dressed
(`place-interiors`), and one or two things in it tell what happened there.

## 7. The main quest's dungeons

Everything above, and:

- **Many rooms on several levels, and not all of one length.** Section 1's last column is the least, and the harder ones are longer (section 1, "How long each one is").
- **Two to four problems out of one rule, tied to what the quest finds there.** The player understands the story better for having solved them. What each one has now is in
  [`hunt.json`](../../newworld/proposals/issue-166/hunt.json). Those proposals were written before this guide and are read against it once it is signed off.
- **Nobody is ever stopped for good.** Each problem on the main way has a second way through with a different skill, one of which needs no stealth. The second way is a different challenge of its own weight. It is not a stair past the problem.
- **Nothing on the only way through waits for a plugin or for a trial.** That includes the new climbing. A moving part that doesn't carry the player may stand on the main way once it has been walked.
- **The quest's own fixed things stay where the story has them**: its keys, locks, people and the thing sought. The rooms grow round them.
- **Morrowind's level of scripting and no more**: levers, gates, orders, switched things, and the quest form's [blocks](blocks.md).
- **What was learnt comes back.** Each uses one rule from an earlier quest (the table in section 5), and the last ones use several.
- **A finished place is edited, never made again**: an addition is a new door and what lies beyond it.

## 8. The sheet and the audits

Written before any room is made and kept with the place's design (`place-design`).

```
PLACE, band, rooms, and why that length:            ITS THREE NEAREST, and their lengths:
THE EIGHT CHOICES: built by / worked / kind of problem / shape / taken away / who is in it / builds with a way / how it ends
THE IDEA, in one sentence about how the place works:
STATES: a line each: what is open, what is shut, who is awake, what it sounds and looks like from the middle, which saved step of the quest or place holds it
STEPS: safe / worse / turned round / proved, and the room of each
NET: rooms by level, loops, locks and their keys, one-way doors, drops, climbs with their heights between rests
FIGURES against section 1
SEEN FROM THE FIRST HALL:            SEEN LOOKING BACK FROM THE BOTTOM:
EACH PROBLEM: the thought in one sentence / goal seen / parts and their state / three clues and where / a wrong try shows / a wrong try costs
EACH FIGHT: question / answers, one from the room / first seen from / reward
TRAPS: kind, tell, fixed damage, how it is turned on a foe
THE HABIT that is broken, and its sign:          THE OTHER PARTY, and what becomes of them:
BOSS: what it tests, the room's answer, the plain fight:
WAYS THROUGH: build / how / what it costs / where it puts them / what they miss
THE BILL: a clean run / a bad run / what the place offers against it, and where
QUIET ROOMS:                         THE SHORT WAY OUT:
THREE NEAREST DUNGEONS, and the main quest's before and after: what is shared (two at most)
MAIN QUEST: what it finds here, how each problem bears on it, the second way through each
TRIALS OWED before it is built:
```

**The audits.** All are done on paper by an agent that didn't design it, and the answers are written under the sheet. One "no" sends the design back.

1. **The three tests** at the top of this page: five locks, pillar, one room.
2. **The thought.** Can the idea be said in one sentence, and does every problem on the main way use it?
3. **The lock audit** (section 3), in every state.
4. **The climb audit** (section 3) and the same for a swimmer, for Levitate and for a master lockpicker. Each may skip a room. Does any of them skip the idea?
5. **The walks.** A fighter with no picks and no spells, a mage in robes, a thief who fights nobody, a climber, someone who falls down every hole, and someone who comes back a week later. Can each finish or leave? Did each meet at least two hard moments?
6. **The dullard's walk.** Someone who tries every lever in every position. How long does it take, and what does it cost? If that is the quickest way, the design is wrong.
7. **The bill** (section 11): can someone who plays it cleanly finish on what they bring and what they find?
8. **The clues.** Someone who is given only what each room shows says what they think the rule is, room by room. The first room where a careful reader is wrong and can't find out why is redesigned.
9. **The difference** (section 5): two of eight at most. The length differs from the neighbours' too (section 1).
10. **The parts.** Is each marked now, or is its trial listed? Nothing says "now" that the table in section 4 doesn't.

## 9. What a record says

A place that is only a record gets **one plain sentence**: that it has puzzles, traps or works of this kind, in its builder's manner. How they work is designed here when the place is. Most
dungeon places have one. Those that do not are the small ones, the ones whose rooms are somebody's home, and those whose danger is already of another kind.

## 10. Ways through for different builds

**A build changes the problem and never deletes it.** The makers of Deus Ex hoped that many answers would fall out of their systems by themselves. It didn't happen often, and they planned each way by hand. So do we.

### The rules

1. **A way of your own puts you somewhere else, with a different trouble.** The picked door opens on the archers' gallery, behind them and above the lever. It doesn't open on the lever.
2. **Not every door has six answers.** In each dungeon two or three builds get a way that is really theirs. Across the province every build gets its share. A dungeon that serves all of them at each door serves none.
3. **Each way is paid for in its own coin** (the table). A free way past isn't a way through.
4. **The rarer the skill, the shorter the way, and never the only way.** Nobody has to have a skill to finish.
5. **What a way needs can be had in the place, by a route that some other build is better at.** A mage may know the spell. Everybody else can find it on a scroll, and the scroll is where a mage would struggle.
6. **Each way misses something.** The thief who passes the fight never meets the man with the letter. Players who compare notes should have different stories.
7. **What the player knows works for every build.** Someone who has understood the place always has a way that costs less.

### What each way costs, and what it is good for

| Way | Paid for in | Made hard by | Watch for |
|---|---|---|---|
| **Working it out** | thought, and the risk of trying | section 4 | it must never be the slowest or poorest way |
| **Fighting** | health, which doesn't come back by itself | section 6 | a hard optional fight guards something worth it, and it can be left |
| **Shooting and throwing** | arrows, and being seen | cover, distance, a rope that is only in sight from one place | plates and cables can be set off from far away, so decide what that does |
| **Sneaking** | time, and what is lost when it fails | light, noise, a watcher who doesn't move | sneaking is always beside another skill, never the one way |
| **Picking a lock** | picks, noise, and standing still in a bad place | who walks past, what is behind the door | any lock can be opened by anybody with patience and enough picks. A door that must hold has a bar, a chain or a key, and no lock |
| **Magic** | magicka, and having learnt it beforehand | what the spell also does: light shows you, fire lights the oil | ask for a school or an element, never one named spell. If a quest leads here, its earlier steps teach or sell one |
| **A scroll or staff** | finding it. It works once | a fight, a locked box or a dead man in a bad place | at least two ways to get one inside the dungeon, before the door that wants it |
| **Climbing** | stamina, and a fall | height between ledges, archers, what is asleep below (section 3) | open to every build, so it is as strong as the wall allows |
| **Swimming and diving** | air, and arriving wet with weapons away | distance between breaths, what lives in the water | Argonians breathe water and any people can be played. Nobody has to swim more than 10 m between breaths on the main way |
| **Heavy armour** | weight | it sinks, and it can walk along the bottom | a use for it now and then is a gift to a build that seldom gets one |
| **Talking** | what is given up | a robber who wants out as much as you do | a way for anybody, never a build of its own |

### One door, worked through

*A strongroom in a ruined fort, with a bar across it on the inside. Robbers hold the hall in front.*

- **The way anybody can find.** The bar is on the drawbridge's chain. Letting the bridge down lifts the bar, and the men across the ditch come over. The player has seen the chain run through the wall.
- **The fighter.** The robbers' captain has the key to the sally port behind the strongroom. He is much harder than the rest and stands in a yard that he never leaves. His men come to his horn unless it has been taken.
- **The thief.** The captain's spare key is in a locked box beside his bed, in a room where two men are playing dice. The lock is easy. The room is not. Whoever comes in by the sally port meets the captain's dogs, which the fighter has already met.
- **The mage.** The strongroom's shutters are swollen oak. Any fire burns them through, and there is oil on the floor inside. A mage who thinks opens the drain first.
- **The scroll.** The robbers' own hedge wizard has a scroll of fire. Kill him quickly or he reads it at you. Another is in the dead scout's satchel under the bridge, for whoever goes down there.

Each of the five arrives in a different part of the same trouble. Nobody walks in and takes the gold.

## 11. Failing, saving and supplies

- **Defeat is information.** Before the design is passed, each deadly thing has an answer to "what did it show them that they can use next time?"
- **They are back at the problem within a minute or two**, with something they can do differently. A lever, a ladder or a barred door that they have opened brings them back quickly. A long walk back is right only if it is worth playing again.
- **People save when they like.** We don't fight it. Whatever can be beaten by loading a save until it works is badly made: a guess, a one in four chance, a blow that can't be seen coming. A problem that is understood is easy on every try, and one that isn't is hard on every try.
- **What they have done stays done.** Opened, drained, freed and broken things are held in the quest's or place's own saved steps, because the game puts doors, locks and traps back when a place resets. Whether traps reset on loading a save hasn't been measured for our game.

**The bill.** Health doesn't come back by itself, so every hit is paid for. For each dungeon write:

- what someone who plays it cleanly uses up, and what someone who doesn't uses up, counted in ordinary healing potions;
- **what the place itself does to them**, such as poison, bad air, cold or wet, and the cheapest thing that answers it. That thing lies in the place, before it is first needed, where it can be recognised. In Dark Souls the moss that cures poison grows on the way to the
  poisoned town;
- what they can win back, and whether winning it is a risk: the healing spring is in the next room but one from the thing that hunts;
- the point at which a sensible person would turn round, and the way out from there.

**Air** is part of the bill. A dive that everybody must make is 10 m at most from breath to breath, in a passage at least 1.8 m high. Longer ones are for those who can breathe water, who have the potion, or who found the pocket of air.

**A place that can be left and come back to** is a mercy that Dark Souls uses well. Something in there that can't be beaten yet is good design if it can be seen, avoided and remembered.

### The enemy that can't be beaten the first time

Allowed by the owner (2026-12-29), in two forms:

- **Once in the main quest, the meeting is forced and lost**, as with Seath in Dark Souls. The player wakes somewhere worse, with what they carried or within reach of it, and the way out shows them why it couldn't be hurt. The game must look and sound as if it meant this, so that nobody reloads a save or drinks every potion they have:
  the enemy shrugs off the first blows in plain sight, and it is over quickly. Losing without the player's death is a new block, so it is tried in the game before the quest leans on it. Which quest has it is the owner's to approve.
- **Anywhere else it can be seen first and avoided.** It guards something or wanders, the player can run or hide, and what would beat it can be found in that dungeon or in another. A player who comes back stronger may also simply win. It is strong, by its fixed band, and never made proof against a good fighter without a reason that can be seen.

It is a rare thing: no more than one in ten dungeons, and never in two neighbours.

## 12. A dungeon worked through

This is an example to show how the rules join up. It isn't one of our places, and nobody is to build it.

**What happened here.** The clay people cut a kiln-warren into a hill. The peat under it caught fire long ago and can't be put out. Marsh wasps have nested in the warm galleries. Robbers came for the glazed ware a month ago, and they can't get back out past the smoke.

**The idea.** *Smoke has to go somewhere. Whatever you clear, you fill somewhere else, and the smoke that chokes you is what keeps the nest asleep.*

| State | West galleries | East galleries | The deep hall | The chimney |
|---|---|---|---|---|
| **1, as found** | clear. The robbers camp here | full of smoke. The nest sleeps | clear. The queen is awake | clear: it can be climbed |
| **2, the great wheel turned** | full. The robbers run out into the front hall | clear. The nest is awake | clear. The queen is awake | clear: it can be climbed |
| **3, both dampers shut** | clear | clear. The nest is awake | full. The queen sleeps, and you can't breathe | full: the short way is shut |

- **Seen first.** From the front hall a window looks down the chimney to the deep hall and its light. Dead wasps lie round a smouldering brazier.
- **Safe.** In the potters' store one shutter moves smoke between two small bays behind a grille. In the smoky bay the wasps lie still. When it clears they get up.
- **Worse.** The great wheel is at the far end of the west galleries. Turning it fills the hall that the player is standing in. There is a drop back to the front hall, and the robbers have got there first. Now the east is open and awake. The robbers' smoke pots, made for getting out, burn
  for a minute each.
- **Turned round.** The two dampers hang on one chain, so opening one has always shut the other. At the top of the east galleries the pin comes out and each works alone. Everything the player has learnt about the wheel is now half wrong.
- **Proved.** Both dampers shut, the queen sleeps in air that nobody can breathe for long. The player chooses how much of that fight to have in smoke and how much awake, and has shut the short way home by doing it.
- **Ways through.** *The climber*: the chimney goes 24 m up to the east galleries' far end, with ledges at 7 and 15 m, and passes the nest's open side. It is shut in the state that makes the queen easy. *The lockpicker*: the foreman's door leads to the same place by a stair, on the smoky side, with a minute's breath
  to find the pin. *The mage*: any fire lights the cold second kiln, which draws half the smoke out of the east and leaves a narrow way between bad air and waking wasps. *Everyone else*: the robbers' wizard has a scroll that does it, and another lies in a locked chest in their camp.
- **The other party.** The robbers want out. Clear the way for them and they are gone, and so are their smoke pots. Fight them and the pots are yours.
- **The bill.** Smoke costs health for each breath. Wet cloth from the potters' cistern halves it, and the cistern is in the second room.
- **The short way out.** Open both dampers again: the chimney clears, and a lift chain at the bottom lets down the ladder.

Set against the tests: no task here can be done without changing the others. Trying every lever wakes the nest. None of its rooms could stand in a wreck.
