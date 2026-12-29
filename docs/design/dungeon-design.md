# Designing a dungeon

How any place that a player goes into and has to get through is designed: a delve, ruin, mine, tomb, wreck, fort cellar or lair, and
every dungeon of the main quest. It is read whole before one is designed, and its sheet (section 8) is written before a room is made.

**State: a draft for the owner to sign off.** No place is designed or changed by it until he has.

> "1) the puzzle is essential and there's no way round (default, preferred, solving the puzzle is the task)." ... "the main point of these puzzles is
> that solving them is necessary to complete the dungeon/level/quest." (owner, chat, 2026-12-29)

> "much harder than the Zelda ones, because this isn't a kid's game" (owner, chat, 2026-12-29)

> "Skyrim's puzzles are famously rubbish, so don't base any of ours on those particularly closely. I'm thinking especially of the rotating pillar
> puzzles" (owner, chat, 2026-12-29)

## In short

**A dungeon is one hard problem that the player walks about inside, and solving it is how they get to the end.** Rooms, foes, traps, locks and
supplies are all parts of it. The player finishes because they have understood the place, and not because their numbers went up.

"Puzzle" is meant widely here. A hall of water gates is one kind. So is a flooded stair, a guard who never leaves his post, and the question of how to
get back out with four potions left.

1. **The puzzle is the way.** Solving it is the only way to go on, as in a shrine in Breath of the Wild. Nothing goes round it.
2. **One idea.** The whole place can be said in one sentence about how it works, and every room uses it, bends it or breaks it.
3. **The building is the puzzle.** It can stand in two to four states. Each thing the player does opens one way and shuts another, so old rooms ask
   new questions.
4. **Somebody made it, for a reason.** The people who built the place, or the people in it now. Where nobody would have, there is no puzzle.
5. **Shown, refused, reached.** The player sees the prize early and can't get to it. They come back to the same spot knowing more.
6. **Safe, worse, turned round, proved.** A rule is learnt where a mistake is cheap, made harder one thing at a time, turned against the player once,
   and tested at the end.
7. **Hard to work out, easy to do.** It is hard because two rules meet or a habit fails. It is never hard because the clue is hidden, the controls are
   fiddly or there are more steps.
8. **Every fight asks a question too.** Foes are hard because of where they stand and what they do, and the answers are lying in the room.
9. **Failing teaches.** The player can see what beat them, and can try something different within a minute or two.
10. **Every build solves the same puzzle.** What differs is how each one gets what it needs: the mage knows the spell, the fighter wins the scroll,
    the thief steals it.
11. **Stuck is fair, trapped is not.** A player may be stopped until they work it out. They are never shut in with no way to reach the answer. Danger
    is fixed by where the place is, and never by the player's level.
12. **It could stand nowhere else.** No two dungeons in the province ask the same thing of the player.

### Four tests that throw out a weak design

- **The walk-round test.** Take the puzzle away. If the player can still finish, the puzzle was decoration. Close the way round, or cut the puzzle.
- **The five locks test.** If the tasks can be done in any order and none of them changes another, it is a corridor with chores on it. Tears of the
  Kingdom's temples were faulted for this. Make the tasks change each other, or cut them to one.
- **The pillar test.** If the answer can be read off a wall, or found by trying every setting in under a minute, it is a lock with extra steps.
  Skyrim's turning pillars and claw doors fail both ways. So does any stone, ring or dial of ours that is turned until it matches a picture.
- **The one room test.** If a room could be lifted out and put into another dungeon without anyone noticing, it isn't finished. Nor is it if nobody
  can say who made the thing in it, and why.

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
[Skyrim's dungeons measured](../research/dungeon-design/skyrim-dungeons-measured.md). The last two are for how rooms are built and what they cost to
run. The design is taken from the
others ([0034](../decisions/0034-ask-how-bethesda-did-it-and-do-the-same.md), point 6).

## 1. What a dungeon is, what has to be solved, and how big it is

### Is it a dungeon at all?

Ask this before anything else. **A place has puzzles or traps only if somebody had a reason to make them**, or if what has happened to it makes one by
itself:

- **the people who built it**: to keep something safe, to test whoever came, or to do a job, such as moving water or sending heat;
- **the people in it now**: to keep strangers out. Robbers string wires, a hostile village digs pits, smugglers rig a gate;
- **what has gone wrong**: a flooded mine, a ship on her side, a burning seam.

If none of these is true the place is not a dungeon, and it gets no puzzle, whoever is sent there. The cave under Risen Lotus is no dungeon: main quest 2
goes there for moss, nobody there would have made a trap, and a quest's going there is no reason to add one.

**A friendly place can have something puzzle-shaped** without anyone calling it a puzzle. The village hoist is broken. A neighbour asks for help, the
player works out what is missing and mends it, and the hoist takes them somewhere new. There has to be something up there that is worth going for.
That is a local quest's work, and it uses section 4 in small.

### The two shapes that are allowed

**1. The puzzle is essential, and there is no way round.** This is the default, and it is what is wanted nearly always. Solving the puzzle is the
task. The dungeon, the level or the quest can't be finished without it.

- No spare key, ladder, cracked wall, longer path, bribe or lock to pick is put beside it "in case". Nobody proposes one.
- The ways that a player might find for themselves are shut: a bar and not a lock, an overhang and not a wall, a grille where a hand could reach
  through.
- It takes thought. If it also needs a thing, that thing can be got by every build (section 10).
- Several *answers* are fine if each one comes from understanding the place's rule. Nintendo asks for that in its shrines. A path that needs no
  understanding is a way round, and it goes.

**2. The puzzle is a secret other way**, beside a main way that is something else, such as a very hard fight. It gives whoever finds it the choice of
fight or puzzle.

- It is rare: a handful in the whole province.
- It is hidden, like an Easter egg. Nothing points to it: no marker, no journal line, no person who mentions it, no light left on it.
- Its puzzle is hard, at least as hard as the fight is.
- The dungeon's own essential puzzles are still there. The secret way goes round the fight and never round them.

Any other shape goes back. A side room or a small extra prize may sit behind a puzzle of its own, and there too the puzzle is the only way to it.

### An essential puzzle has to work every time

If it breaks, the game stops there. So:

- it is made of parts marked "now" in section 4, or of parts whose trial has passed;
- every loose piece that it needs comes back if it is lost, burnt or dropped down a hole;
- it can be put back to how it was found, by the player, from inside;
- what has been solved is saved in the quest's or place's own steps, and stays solved;
- it is walked in the game in every state, with a save and a load in the middle, before the place is called finished.

### Stuck is fair, trapped is not

**Stuck** means that the player hasn't worked it out yet. They can walk about, look again, leave and come back. That is the game. The help they get is
fairness: the parts can be reached, a wrong try shows why, there are three clues (section 4), and they are never offered a way past.

**Trapped** means that no play could get them out: shut in a room whose only door needs a key that is on the other side. That is a fault, and the
audit in section 3 is there to find it.

### The sizes

The sizes are those of a record's `under`. The floor, height, foes and lever figures are the medians of Skyrim's own dungeons (31 measured, by
class of floor area). The loops and puzzles are set above Skyrim's on purpose: of its 167
dungeons 74% have a trap, 59% a lever and only 22% a puzzle piece.

| | small | large | sprawling | a main quest's dungeon |
|---|---|---|---|---|
| Rooms | 1 to 3 | 4 to 8 | 9 to 30 | 12 at least, most 20 to 35; Orestheia about 60 |
| Floor to walk on | to 2,000 m² | 2,000 to 5,000 m² | 5,000 to 12,500 m² | 7,500 m² and more (Bleak Falls Barrow has 10,082, the Teeth of Sithis 14,127) |
| Levels | 1 or 2 | 2 or 3 | 3 to 5 | 3 at least, most 5 or 6 |
| Lowest floor to highest | to 24 m | 24 to 33 m | 33 to 42 m | 42 m and more |
| From the door to the furthest room | 210 m | 380 m | 500 to 900 m | 900 m and more |
| That distance at a run, with no stop | under 1 minute | 1¼ minutes | 1½ to 3 minutes | 3 minutes and more |
| Loops in the net | none needed | 1 | 2 | 2 at least, most 3; one of them comes back to the door |
| Ways out | 1 | 1, and a short way to it from the boss | 2 | 2 |
| Puzzles that have to be solved to finish | 1, done well | 1 or 2, out of one rule | 2 or 3, out of one rule | 3 or 4, out of one rule and what it is combined with |
| States the building can be in | 1 or 2 | 2 | 2 or 3 | 3 or 4, never more |
| Fights that ask a question (section 6) | 1 to 3 | 4 to 7 | 7 to 12 | 10 to 15 |
| Kinds of trap | 1 or 2 | 4 | 5 | 5 to 7 |
| Levers, wheels and chains | 1 or 2 | 3 | 5 to 7 | 7 and more |
| Foes | to 12 | up to 35 | 35 to 55 | 35 to 55 |
| Boss | none or 1 | 1 | 1 | 1 |

**Minutes of play.** The hardest puzzle is planned at ten to twenty minutes the first time, and a fight that asks a question at two to five, with its
failures. Nintendo planned ten minutes for a
whole shrine meant for children. These are plans, so the first one walked is timed and this line is set to it.

### How long each one is

The owner's rule (2026-12-29): long dungeons run right through the game. The hardest band is always long and D3 and D4 are usually long. D1 and D2 are
a mix of short and long, because the dungeons that everybody does first would be boring if they were all short. Some minor places can be short.

"Long" is 9 rooms or more. "Short" is 1 to 8. The band is where the place stands on the map and never the player's level.

| Band | How many are long | A long one here | A short one here |
|---|---|---|---|
| D1 | about half | 9 to 20 rooms | 1 to 6 |
| D2 | about half | 9 to 25 | 1 to 8 |
| D3 | most, about three in four | 12 to 30 | 1 to 8, a minor place |
| D4 | most, about four in five | 15 to 40 | 3 to 8, a minor place |
| D5 | all | 20 to 60 | none |

- **Danger decides how hard it is, and doesn't decide that an easy one is short.** A long dungeon in safe country still has one rule and fair, cheap mistakes
  (section 5, "How danger changes it"). It is long because that rule is used in more ways, with more to see and more ways back to places they know.
- **The first dungeons that a new player is likely to meet include a long one**, good enough to be remembered.
- **What the place is comes first within its band.** A wreck has the rooms of a ship. A king's burial city is long because it was a city. A place is never padded:
  if there isn't enough in the idea for a long one, find a better idea, or make it one of the short ones.
- **A short place is a minor one**, and it is still good: it asks one hard question and stops.
- **Neighbours differ.** In D1 and D2, a dungeon and its three nearest have both short and long among them. Higher up, where most are long, they differ in how long and
  in shape.
- **Count them by band whenever a batch is designed**, against the table. Of the 103 places with a puzzle line today, only 11 are down as "sprawling", the size word that
  means 9 rooms or more, so many will grow when they are designed.

The record's size word (`under`) is made to agree when the place is designed. **The main quest's dungeons** are all long, whatever their band: the last column of the
sizes above is their floor. Finished places that are only being added to are the exception.

## 2. The order of work

1. **What happened here.** Who built it, what for, what has gone wrong since and who is in it now. Two or three plain sentences. **Then: is it a
   dungeon?** (section 1) Say who made its puzzles and why. If nobody would have, stop here.
2. **The idea.** One sentence about how the place works that the player will know at the end and doesn't know at the door. "Whatever smoke you clear
   from one hall fills another." It comes from the builder's row in section 5 and from what went wrong.
3. **The kind of problem**, from the list in section 5, chosen against the nearest dungeons.
4. **What has to be solved.** Each essential puzzle in one sentence, and what can't be reached until it is done. The last one stands between the
   player and the prize.
5. **The states.** A table with a line for each state of the building, and for each part of it what is open, what is shut and who is awake. If two
   lines differ in only one place, one of them goes.
6. **The net.** Rooms as boxes and ways as lines, by level: every lock and key, one-way door, drop and climb, and the state that each needs. Section 3
   is the check.
7. **The steps.** Safe, worse, turned round, proved, each given a room on the net (section 4).
8. **The fights and traps**, each written as a question with its answers and its cue (section 6).
9. **What each build does** to get what the puzzles need (section 10), and **what it costs** (section 11).
10. **The audits** in section 8, on paper. A design that fails one goes back to the step where the fault began. It isn't patched.
11. **Rooms bare, then walked** end to end before one is furnished (`place-kit-rooms`). Then foes, traps and moving parts; then light and things; then
    the faults.

Expect to throw drafts away. The maker of Patrick's Parabox kept 364 puzzles and dropped over 600. Two or three ideas are tried on paper for every one
that is used.

## 3. The shape, and the building as a puzzle box

### The building has a state

- **One thing in the middle changes the whole.** Water, smoke, light, a bridge, a great weight, a fallen floor, who holds the levers. In Zelda's best
  dungeons the building itself is the lock: a tower drops a floor
  onto the one below, a temple turns over, one room's water level is another room's key.
- **Two to four states and no more.** Few enough to hold in the head, so that the player can plan. Hard puzzles grow very fast with each rule added.
- **Every change gives and takes.** The lever that lowers the bridge lets the archers cross it. If a change only gives, it is a door with a long
  handle.
- **The state is plain from the middle.** From the main hall the player can see or hear which state it is in, and every lever that changes it can be
  reached from there quickly. Ocarina's
  Water Temple went wrong at exactly this.
- **About half way, the old rooms ask something new.** A find, a break or a change of hands makes the rooms that the player knows into different ones.
  That doubles the dungeon without a new room.

### The net

- **Start from a loop with a lock in it.** The player goes out one way, wins or works something, and comes back to a place they know by another. Then
  put a smaller loop with its own lock and key inside the first. Two or three loops are enough. A loop takes the player back to where they were. It
  never takes them round a puzzle.
- **Come back to where they have been.** From the far end of a branch the player opens a way to somewhere they know, and it stays open: a barred door,
  a kicked-down ladder, a gate with
  its lever on the far side, a drop into the first hall.
- **Every way onward crosses a puzzle.** Draw the net with the essential puzzles taken out. If the prize can still be reached, the net is wrong.
- **Shown, refused, reached.** From the first hall they see the prize, the great door or the light at the bottom. From deep down they see back up to
  where they stood.
- **A shut way is remembered.** A lock is met before its key, so that finding the key is a thought ("that door!") and not a prompt. Each shut way
  looks different from the others.
- **Hub, spokes or neither.** A hall in the middle works when the wings change each other. It fails when each spoke is a separate errand. Other shapes
  are in section 5.
- **Join the levels in odd places.** A shaft that skips a level, a level that can't be crossed without going above or below it, a flooded way, a way
  in half way down.
- **One main direction**, down into dread or up toward a goal, and then one quick way that folds it back to the start.
- **One big thing to steer by** on each level, seen from most of its rooms. The player should find their way without opening the map.
- **A choice is a real one.** They see, hear or smell the difference before they pick.
- **A quiet room** after each hard stretch, warm or lit or beautiful, with nothing in it that attacks. The first room is safe too.
- **No walk back through empty rooms.** From the boss to the open air is shorter than the way in.
- **The last third is as good as the first.** Critics fault Dark Souls' last areas here. Lay the bottom before polishing the top.
- **Long sights are broken** by a bend or a stair, so that no line of sight passes through more than three to five room openings.

### Locks and keys

A **lock** is anything that stops the player, and a **key** is anything that gets them past it: a lever, a thing carried, a fact learnt, a state of
the building, a key.

- **Knowledge is the best key.** The player could have opened it in the first minute if they had known. It can't be lost, sold or picked.
- **A small key is a ticket**: it buys one door, and choosing which door is a decision when there are two.
- **The great key** is deep in the hardest wing, and winning it shows that the player has understood the rule.
- **A thing that opens the way is used at least three times**, each time differently, or it is only a key.
- **A lock that can be picked holds nobody.** Anyone with patience and enough picks can open any lock in our game. A door that must hold has a bar, a
  chain, a weight or its own key.

**The audit**, done on the net before any room is laid. It has two halves, and both must pass.

*Nothing goes round.*

1. List every lock with every key that opens it, and the state each needs.
2. Rub out each essential puzzle in turn and start again from the door. If the prize can still be reached, by walking, climbing, swimming, picking,
   dropping, squeezing past a guard or talking, the design goes back.

*Nobody is trapped.*

3. Start at the door with nothing. Mark every room that can be reached, in every state that can be made from there. Add what is found there. Repeat
   until nothing new opens. Everything that is needed must be marked.
4. Do it again from the far side of every one-way door, drop, flooded room and moved bridge, in the worst state. The player can always reach what
   opens the next thing, or get out and come back. A gate that can shut behind them has a lever on both sides.
5. Anything that the player can use up, drop, sell or break is never the only key, or it comes back.
6. A drop is chosen or seen. A fall of over 8.6 m hurts ([minor place promises](../research/skyrim/minor-place-promises.md)).

### Climbing

The player can climb any fixed wall steeper than about 45 degrees ([how the climbing mod decides](../research/mods/climb-anything.md)). So **every
dungeon is designed knowing it**, and **some use it on purpose**. In about one in five a climb is part of the puzzle. In the rest, the walls are only
checked. It is one tool among many.

- **Stamina decides how far.** The owner has ordered it to work as in Breath of the Wild (2026-12-29; [the change](../phases/climbing-stamina.md)):
  moving on a wall costs stamina, none comes back until the climber stands on something, and at nothing they fall. Every design assumes it. The change
  is still to be made, so nothing that needs it is built first.

  | From one resting place to the next | Who can do it |
  |---|---|
  | to 8 m | anyone, with some to spare. The most that a climb everybody must make ever asks |
  | 8 to 12 m | anyone with 100 stamina who starts fresh and doesn't dither. A fall from here hurts |
  | 12 to 27 m | someone who has raised their stamina (27 m is about 200), or drinks on the wall |
  | more | nobody in one go. It needs ledges, and finding the line between them is the puzzle |

  The figures are worked out from the mod's own costs (10 a second at 100 units a second, 12 to pull over the top). No climb has been timed in our
  game.
- **Heights are fixed** and never follow the player's level. A wall that is out of reach today is a reason to come back.
- **What stops a climb is what the wall is**: a deep overhang, broken or narrow rock, bars, a thing that moves, or a start from deep water. Nobody can
  climb with a weapon drawn, sneaking or riding. A wall that must not be climbed is built as one of these, and it looks it. There is never an
  invisible wall.
- **Good uses.** A climb that is open only in one state of the building. A great wall whose line of ledges has to be found from below. A way up that
  archers can see. A climb over a sleeping thing, where a fall wakes it. A look down from a height, which shows how the floors fit together.
- **The climb audit.** From each room, look at every wall, shaft, window and ledge. Whatever can be reached by the best climber with a potion is
  either meant, or shut off by its shape. A climb may save a walk. It never skips a puzzle.

## 4. The puzzles of the place

**A puzzle is a rule about the place, found out by trying it, that has to be understood to go on.** It is never a code read off a wall and typed into
the wall beside it.

### The steps

1. **They see the goal first**, and what stands in the way.
2. **Safe.** They learn the rule where a mistake costs nothing. No foe is in this room, and what a mistake sets off happens where they can see it and
   are not standing.
3. **Worse, by one thing at a time.** A longer way, a foe on the far side, less light, less air. If two things change at once the player can't tell
   what beat them.
4. **Turned round, once.** Something they had come to trust works against them. The smoke that kept the nest asleep is on the way home. Dark Souls
   lets a player open chests safely for hours before the first one bites, and that chest can still be told from the others by its chain.
5. **Proved** at the end, together with one other thing they know, under some pressure. This one stands between them and the prize.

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
| a hidden switch, a dark corner, a tiny clue | it tests eyesight or patience |
| fine control: rolling a ball, tilting a maze, a jump measured in inches | the player knew the answer and was refused it |
| a way past for whoever is stuck | it makes the puzzle pointless. Better clues are the cure |
| guessing what the designer meant | a sign nobody could read is not a sign |
| symbols to match, rings and pillars to turn, a code in a note next door | the pillar test |
| waiting | a lift ride or a slow gate on each try punishes thinking |
| riddles in verse and jokes | they belong to no place in the province ([places of wonder](places-of-wonder.md), rule 7) |

### In every puzzle

- **One sentence says the thought.** "They have to see that the way out is through the room they just flooded." If it takes three sentences, it is
  three puzzles.
- **No more than three rules are live in a room.**
- **At least three clues to anything that is needed**, of different kinds and in different rooms: something seen, something heard, something done by a
  foe or a body. The clue for a step is in sight before the step is. The harder the puzzle, the fairer its clues have to be, because nobody can go
  round it.
- **A wrong try says why.** The gate lifts a hand's width and drops. The lamp flares and dies. The player learns more from it than from standing
  still.
- **Trying everything is a bad plan.** Either there are too many ways, or a wrong one costs something, or the place says only that a whole set is
  right and not which part of it (Return of the Obra Dinn confirms three answers at a time).
- **Hunt down the dull answer.** Much of the testing of Baba Is You went into removing answers that weren't interesting. A clever answer that nobody
  planned is kept if it uses the place's rule. One that skips the thought is closed by the building's shape.
- **It answers at once**, with a sound and something seen to move. If the thing that opened is out of sight, the player hears where it is, and it can
  be seen from where they stand or on the way back. The view is taken from them for a moment only if that has been tried.
- **Things look like what they do**, the same way in every work of that people. What can be moved looks loose. What is fixed is tied down, mortared or
  sunk.
- **It stays solved.** So does everything that the player has opened, freed, broken or drained.
- **The journal gives the goal and what has been learnt, and never the answer.**
- **It is worth solving for itself.** If it also tells the player something about what they came for, good. It doesn't have to. Its job is to stand in
  the way.

### What our game can do

A problem is made of these parts. **Now** means that Skyrim's own content does it with records and scripts that we hold. **Trial** means that it is
new to us, and is made and walked once before a second
is designed on it. **Plugin** means that it needs code of our own first. The measurements are in [moving things](../research/skyrim/moving-things.md)
and
[what our game gives a puzzle](../research/dungeon-design/puzzle-mechanics.md), and this table never says more than they do. What the engine can't do
is called impossible only after looking at what a mod, our records and scripts, or our own plugin could add.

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

Skyrim's modders have added things that the game couldn't do. These are the ones worth most to a dungeon for the least work, best first ([the
evidence](../research/dungeon-design/engine-extensions.md)). **None has been tried in our game.** Each needs one
trial, and nothing that the player has to do rests on one until it has passed.

| Addition | What it gives a dungeon | How |
|---|---|---|
| 1. A noise that foes go to look at | bells, falling pots, a stone thrown down a well | our own records and scripts |
| 2. Throwing things, with their noise, weight and breakage | distraction, a far target, a thing knocked down | an open mod we could depend on (Grab And Throw) |
| 3. The game knowing what the player has picked up or put down | a lamp or a stone that changes the room while it is carried | a mod that we already have |
| 4. Our own walls, floors and vines that break | a way opened by force or fire | our own records |
| 5. Rising air, slow falling, a current that pushes | shafts that lift, long drops, a flooded passage that carries you | a mod that we already have; smoothness is the question |
| 6. Water that freezes where frost hits it | ice to cross or to stand on, for whoever has brought frost: a spell, a staff or a scroll | our own records, at set places |
| 7. A plate that truly weighs what lies on it | finding something heavy enough, and doing without it | a small plugin of ours |
| 8. Foes hurt by being knocked into walls and off ledges | where a foe stands becomes the answer | a mod to be read first |
| 9. The view turning for a moment to what has just opened | the player sees what they did | a mod to be read first |
| 10. Floors that carry the player | lifts, rafts, turning rooms | a large plugin of ours, the dearest of them |

With them come new ways to skip things, so each is read against every carried stone and every gap. The maker of one well-liked set of puzzle mods puts
a grille wherever a free hand would spoil the problem, and gives every loose thing a way to be put back.

Nothing was found, in any mod, for light that truly bounces off mirrors, sea or river water that rises, fire that spreads by itself through grass, a
recorded copy of the player, or swinging on ropes. A chain of placed things can look like the third.

What isn't in our game, whatever a guide to Skyrim says: shouts, so nothing asks for one; followers, so nobody can be left standing on a plate; slowed
time, teleporting and passing through walls. Floating (Levitate) is one prize in one place, so no dungeon needs it and each
one is read once for what it would skip.

Not to be designed: anything that depends on where a loose object rolls, floats or comes to rest; balances that truly tip; sea, lake or river water
that changes height; a wall that turns out not to be there. Where a scene seems to need one, the player does it with the activate
key and the thing moves in one planned way.

## 5. The province's works

Whoever built a place decides what its puzzles are made of. The lore of each row is in [things that move, by
people](../../story/lore/topics/moving-things.md), with its pages. What is ours is marked.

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
| **Whoever lives there now** | what they need to keep strangers out and beasts off: strings, pits, dropped gates, a dog on a chain, a floor they know not to tread on. Friendly people have works too, and those are for use: a hoist, a pump, a water gate | what the place has to hand | their traps work. Their hoist may not | ours, from who they are |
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

There are 92 places in the province with a planned puzzle line, and the main quest's dungeons besides. What makes them one family is the twelve rules
at the top of this page. What makes them different is **eight choices**, made in this order and written at the top of each sheet:

1. **Who built it**, and who has changed it since. The table above.
2. **What is worked**: water, smoke, weight, light, sound, rope, stone, air, beasts, the dead, cargo, cold.
3. **The kind of problem** (below).
4. **The shape** (below).
5. **What is taken away**, if anything: light, air, quiet, height, the way back, a safe floor, time.
6. **Who is in it now**, and what they want: living there, robbing it, guarding it, trapped in it, or nobody.
7. **What has to be got before the puzzle can be worked**, and how each build gets it (section 10): a spell, a key, a missing part, or nothing but
   thought.
8. **How it ends**: a fight, a choice, an escape, a thing mended, a truth, or a quiet room.

**The rule of difference.** Set beside each of its three nearest dungeons, and beside the main quest's dungeon before it and the one after, a place
shares at most two of the eight. And no pair of *what is worked* and *kind of problem* is used twice in the province. Eight places work with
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

**Shapes.** A shaft with rooms round it; a ring round something shut; two halves that mirror each other; a spiral; a hall with wings that change each
other; a long line folded back on itself; a place inside another builder's place; a tower on its side; a drowned
level under a dry one; a city street with houses that open into each other; a net of burrows with no middle.

**A small place is one of these done once.** One room, one hard question, one real prize. It leaves out steps of section 4 and never the thought, and
the prize can't be had without solving it.

**What stays the same everywhere, so that skill carries over.** A people's works behave alike in all their ruins: the old Argonians' two-way lever is
always the same lever. The signs for "loose", "fixed", "trapped" and "warm" don't change. Rules learnt in one place come back in another.

The planned line of each place, its builder and what is worked are in [`puzzles.json`](../../newworld/proposals/issue-166/puzzles.json) until the
owner has approved them, and in each record after. Before one is changed or added, its three nearest are read.

### A rule learnt in one place serves in the next

These are planned, so that a player who explores is quicker at the hunt. A main quest's dungeon still teaches each rule that it asks for, because the
player may have been nowhere else:

| Learnt at | Used again at |
|---|---|
| The two-way lever: Stone Claws, the Tumbled Xanmeer | the levers of Teku-Sul (quest 13), whose first hall teaches it to whoever hasn't been to either |
| Weights, by filling a bowl: The Open Hands | Turtle Gate, Bucalos |
| The old Argonians' water gates: Eurydike (quest 9), where the cistern teaches it | Teku-Sul's tower water (quest 13) and again from the other end (quests 17 to 19); Ayiin, by the plan in Sunken Grove's floor |
| Two gates on one chain: the South Watch cellar (quest 6) | Fort Chalkmoth (quest 12), Blackrose Prison (quest 14), Fort Blackdoor |
| A door struck in order: the plates at Eurydike (quest 9), the Knocking Gate | the great door and all the lower doors of Orestheia (quest 15) |
| Light stones on their stands: Aransel, Joxhi, Daystone Cut | the elven halls under Orestheia, White-Tooth Mound |
| The order of a household's dead: Maren Tomb | Vorannuhl (quest 16), Kaochalit |
| Lightning in shallow water: Wamasu-Uxith or Vorannuhl (quest 16), whichever is reached first | the other |

A thing found in one place may also mend another. The metal rope made at Ropewalk mends the basket and streets of Korydon and the cage at Ninth Shaft.
The bronze pin from the Tumbled Xanmeer mends the gate at Ayiin. The
wheel that lies at Vicrium drains the end of the road at Eurydike. Each is optional.

### How danger changes it

Bands are fixed by where a place stands, and nothing is levelled against the player
([0035](../decisions/0035-nothing-is-levelled-against-the-player.md)). A player who goes in too early meets the whole of it, and can leave. The
thought is grown up in every band. What rises is how much has to be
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

This is what Dark Souls does best, and most of our dungeons' minutes are spent in it. **A fight is a question that a room asks, and the answers are
already lying in the room.** Foes are hard because of where they stand and what they do. Giving one more health is not design.

### Writing one

A fight is not a puzzle in the sense of section 1, so it can have several answers. Each fight on the sheet is one line: **the question / at least two
answers, one of them made of the room / where the player first sees it coming / the reward.**

> *Two archers on the far ledge cover a bare stair.* Answers: the broken pillar half way up shields you from one at a time; a noise in the side
> passage brings them down; the ledge can be reached by a 7 m climb behind them. Seen from the door below, where one of their arrows is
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
- **What does this one never do?** Leave its post, turn quickly, look up, go into the light, go into water. The giant who guards a door can be passed
  by someone who watches.
- **What wakes it?** Noise, light, blood, the thing you came to take.
- **Who else is hurt by this?** The dart plate, the falling rock, the bad air and the beast in the pit don't take sides.
- **What if you don't fight?** A foe can be passed, bribed with bait, shut in, or let out onto somebody else.
- **What did they know?** Foes who live there use the works against you, and they stand clear of the floors that fall.

What our own fighting gives the designer: a dodge costs stamina, so a long stair or climb before a fight matters. A parry works on people and draugr
only and not on beasts. The foe can be locked on to, so a second one out of sight is a real threat. Foes follow into
water, and heavy armour sinks. Crocodiles stay in the water.

### Traps

- **Every trap can be seen, heard or read before it fires**: its plate, its scorch marks, the bones under it. Dark Souls' makers wanted things that
  "screamed" trap.
- **Met first where it can be watched**, then where it matters, then where it can be used.
- **At least one can be turned on the people who guard it.** The way through Sen's Fortress is learnt by leading its snake men onto their own dart
  plates.
- **It has room to move**, a way to get by it unhurt, and a way to be stopped if it fires again. A trigger box is at least 128 units (1.8 m) thick.

### Trust, and breaking it

- **Teach a habit, then break it once**, with a sign that a careful player can catch. Once in a dungeon is a shock. Twice is spite.
- **An ambush needs the room's help.** There is somewhere to go and something that gave it away. Foes simply let out behind the player are what
  critics fault in Dark Souls 2.
- **Warn with sound.** Something walks about under the floor for half the dungeon before it is met.
- **The only way on is never hidden.** Hidden things are prizes.

### The boss

- **The boss is the exam.** The room holds the thing that the way there taught: a ledge to drop from, a gate to shut, bad air to let in.
- **It may have to be used.** A boss that can't be beaten until the player has understood something is a puzzle like any other, and it may be
  essential. Then the thought is the hard part, and once they have had it the fight is still a fight.
- **Never the same trick three times**, and never a trick that is hard to carry out once it is known. Dark Souls' Bed of Chaos is that, and its
  director has said that it is the thing they regret most.
- **What was broken in the fight stays broken** when the player comes back to it.

### One other party

Somebody else in the place is after something: a robber band, a prisoner, a beast that hunts the others. The player can free them, follow them, use
them or be hunted by them. What becomes of them changes at least one later room. They are not a companion and don't
follow the player about.

### Light

It is strongest on the way on, on the lever and on the prize, and it always has a source. Darkness is used only where darkness is the problem, and
then the footing is fair. The caps on lights are `place-light`'s. **A room is somebody's**: what it was for is settled before it is dressed
(`place-interiors`), and one or two things in it tell what happened there.

## 7. The main quest's dungeons

Everything above, and:

- **Its puzzles are essential.** The quest can't be finished without solving them. That is what the player was sent there to do.
- **Only where the quest goes to a dungeon.** A quest that goes to a village's cave, a camp or a town gets no puzzle for the sake of it (section 1).
- **Long, with many rooms on several levels, and not all of one length.** Section 1's last column is the least.
- **Two to four puzzles out of one rule.** It is good if solving them shows the player something about what they came for, and nobody should strain to
  make it so.
- **Any build can finish it.** A puzzle that takes thought is open to everyone. Where one needs a spell or a thing, every build can get it (section
  10). Where a step is not a puzzle but asks for a skill, such as a lock or a watched room, it can also be done with a different skill.
- **Nothing that has to be done waits for a plugin or for a trial.** That includes the new climbing. A moving part that doesn't carry the player may
  stand on the way once it has been walked in the game.
- **The quest's own fixed things stay where the story has them**: its keys, locks, people and the thing sought. The rooms grow round them.
- **Morrowind's level of scripting and no more**: levers, gates, orders, switched things, and the quest form's [blocks](blocks.md).
- **What was learnt comes back.** Each uses one rule from an earlier quest where there is one (the table in section 5), and teaches it again in its
  first rooms. The last ones use several.
- **A finished place is edited, never made again**: an addition is a new door and what lies beyond it.

The proposals in [`hunt.json`](../../newworld/proposals/issue-166/hunt.json) were written before this guide, each with ways past its puzzles. They are
designed again by it once the owner has signed it off.

## 8. The sheet and the audits

Written before any room is made and kept with the place's design (`place-design`).

```
PLACE, band, rooms, and why that length:            ITS THREE NEAREST, and their lengths:
WHO MADE ITS PUZZLES, AND WHY:
THE EIGHT CHOICES: built by / worked / kind of problem / shape / taken away / who is in it / what has to be got first / how it ends
THE IDEA, in one sentence about how the place works:
WHAT HAS TO BE SOLVED: each essential puzzle in one sentence, and what can't be reached until it is
STATES: a line each: what is open, what is shut, who is awake, what it sounds and looks like from the middle, which saved step of the quest or place holds it
STEPS: safe / worse / turned round / proved, and the room of each
NET: rooms by level, loops, locks and their keys, one-way doors, drops, climbs with their heights between rests
FIGURES against section 1
SEEN FROM THE FIRST HALL:            SEEN LOOKING BACK FROM THE BOTTOM:
EACH PUZZLE: the thought in one sentence / goal seen / parts and their state / three clues and where / a wrong try shows / a wrong try costs / how it is put back
WHAT WOULD GO ROUND IT, and what shuts each: climb / swim / lock / drop / another path / a person
EACH FIGHT: question / answers, one from the room / first seen from / reward
TRAPS: who set it / kind, tell, fixed damage / how it is turned on a foe
THE HABIT that is broken, and its sign:          THE OTHER PARTY, and what becomes of them:
BOSS: what it tests, and whether it has to be used:
WHAT HAS TO BE GOT, and how each build gets it: mage / fighter / thief / whoever explores
SECRET WAY (rare; most have none): the fight it avoids / where it is hidden / its puzzle
THE BILL: a clean run / a bad run / what the place offers against it, and where
QUIET ROOMS:                         THE SHORT WAY OUT:
THREE NEAREST DUNGEONS, and the main quest's before and after: what is shared (two at most)
TRIALS OWED before it is built:
```

**The audits.** All are done on paper by an agent that didn't design it, and the answers are written under the sheet. One "no" sends the design back.

1. **The four tests** at the top of this page: walk-round, five locks, pillar, one room.
2. **Who and why.** Would the people named have made this, here? Say it aloud. "The robbers strung it to hear who comes" passes. "It is an old ruin"
   does not.
3. **Nothing goes round** (section 3): each puzzle rubbed out in turn. Then tried by the best climber with a potion, a swimmer, a master lockpicker,
   someone who can float (Levitate), and someone who talks to everybody.
4. **Nobody is trapped** (section 3), in every state.
5. **The thought.** Can the idea be said in one sentence, and does every essential puzzle use it?
6. **The walks.** A fighter with no picks and no spells, a mage in robes, a thief who fights nobody, someone who falls down every hole, and someone
   who comes back a week later. Each gets everything that the puzzles need, solves the same puzzles, and finishes. Did each meet at least two hard
   moments?
7. **The dullard's walk.** Someone who tries every lever in every position. How long does it take, and what does it cost? If that is the quickest way,
   the design is wrong.
8. **The clues.** Someone who is given only what each room shows says what they think the rule is, room by room. The first room where a careful reader
   is wrong and can't find out why is redesigned. Its clues are made better. No way past is added.
9. **The bill** (section 11): can someone who plays it cleanly finish on what they bring and what they find?
10. **The difference** (section 5): two of eight at most. The length differs from the neighbours' too (section 1).
11. **The parts.** Is each marked now, or is its trial passed? Does an essential puzzle survive a lost piece, a save and a week away?

## 9. What a record says

A place that is only a record gets **one plain sentence**: that it has puzzles, traps or works of this kind, in the manner of whoever made them. How
they work is designed here when the place is. It gets none if nobody would have made any (section 1): a village's cave, somebody's home, a camp. It
gets none either if it is a small place whose danger is already of another kind.

## 10. What each build brings to the same puzzle

**Everybody solves the same puzzle.** A build doesn't get a way round it. What changes with the build is the way to what the puzzle needs, how the
fights go, and which side rooms are worth the trouble.

### When a puzzle needs something

Some puzzles want a spell cast, a door opened or a part put back. Then every build can get it, and each gets it by what it is good at:

| Who | How they get it | A worked case: the pin is set fast in old glaze, and only fire will free it |
|---|---|---|
| **A mage** | already knows it. If a quest leads here, an earlier step taught or sold it | any fire spell |
| **A fighter** | wins it from somebody hard to beat | the robbers' wizard has a scroll of fire, and reads it at you if you are slow |
| **A thief** | takes it from a guarded, locked place | another scroll is in the chest beside the captain's bed, where two men are playing dice |
| **Whoever explores** | finds it somewhere hard to reach | a dead scout has the third, on a ledge under the bridge |

- **Ask for a school or an element, never one named spell.** A scroll or staff of it counts.
- **At least two of them are in the dungeon**, before the puzzle that wants them, in spots where a mage would struggle.
- **It comes back or lasts.** A scroll works once. If the player can waste it, there is another to be had.
- **Then they all do the same thinking.** Having the fire doesn't say what to burn.

### A door that isn't a puzzle

A locked store, a watched gate or a side room can have two or three answers, as in the rest of the game: pick it, or beat the man who has the key.
Rules for these:

1. **It isn't an essential puzzle, and it never leads round one.**
2. **Each way puts the player somewhere a little different, with different trouble.** The picked door opens behind the archers. The key's owner has
   friends.
3. **Two or three builds get something like this in each dungeon**, and every build gets its share across the province. A dungeon that serves all of
   them at each door serves none.
4. **Nobody has to have a skill to finish.** If the door is on the way, there is more than one way to open it.

### What each skill costs, and what to watch for

| Skill | Paid for in | Made hard by | Watch for |
|---|---|---|---|
| **Fighting** | health, which doesn't come back by itself | section 6 | a hard foe who can be left alone guards something worth it |
| **Shooting and throwing** | arrows, and being seen | cover, distance, a rope that is only in sight from one place | plates and cables can be set off from far away, so decide whether that is a good answer or a way round |
| **Sneaking** | time, and what is lost when it fails | light, noise, a watcher who doesn't move | it is never the only way past people |
| **Picking a lock** | picks, noise, and standing still in a bad place | who walks past, what is behind the door | any lock can be opened by anybody in the end, so an essential puzzle never rests on one |
| **Magic** | magicka, and having learnt it beforehand | what the spell also does: light shows you, fire lights the oil | carrying things by magic, and floating, can go round a puzzle |
| **Climbing** | stamina, and a fall | height between ledges, archers, what is asleep below (section 3) | open to every build, so it is the commonest way round |
| **Swimming and diving** | air, and arriving wet with weapons away | distance between breaths, what lives in the water | Argonians breathe water and any people can be played. Nobody has to swim more than 10 m between breaths |
| **Heavy armour** | weight | it sinks, and it can walk along the bottom | a use for it now and then is a gift to a build that seldom gets one |
| **Talking** | what is given up | a robber who wants out as much as you do | a person can give a clue or a thing. They never open the puzzle for the player |

## 11. Failing, saving and supplies

- **Defeat is information.** Before the design is passed, each deadly thing has an answer to "what did it show them that they can use next time?"
- **They are back at the problem within a minute or two**, with something they can do differently. A lever, a ladder or a barred door that they have
  opened brings them back quickly. A long walk back is right only if it is worth playing again.
- **People save when they like.** We don't fight it. Whatever can be beaten by loading a save until it works is badly made: a guess, a one in four
  chance, a blow that can't be seen coming. A problem that is understood is easy on every try, and one that isn't is hard on every try.
- **What they have done stays done.** Opened, drained, freed and broken things are held in the quest's or place's own saved steps, because the game
  puts doors, locks and traps back when a place resets. Whether traps reset on loading a save hasn't been measured for our game.

**The bill.** Health doesn't come back by itself, so every hit is paid for. For each dungeon write:

- what someone who plays it cleanly uses up, and what someone who doesn't uses up, counted in ordinary healing potions;
- **what the place itself does to them**, such as poison, bad air, cold or wet, and the cheapest thing that answers it. That thing lies in the place,
  before it is first needed, where it can be recognised. In Dark Souls the moss that cures poison grows on the way to the
  poisoned town;
- what they can win back, and whether winning it is a risk: the healing spring is in the next room but one from the thing that hunts;
- the point at which a sensible person would turn round, and the way out from there.

**Air** is part of the bill. A dive that everybody must make is 10 m at most from breath to breath, in a passage at least 1.8 m high. Longer ones are
for those who can breathe water, who have the potion, or who found the pocket of air.

**A place that can be left and come back to** is a mercy that Dark Souls uses well. Something in there that can't be beaten yet is good design if it
can be seen, avoided and remembered.

### The enemy that can't be beaten the first time

Allowed by the owner (2026-12-29), in two forms:

- **Once in the main quest, the meeting is forced and lost**, as with Seath in Dark Souls. The player wakes somewhere worse, with what they carried or
  within reach of it, and the way out shows them why it couldn't be hurt. The game must look and sound as if it meant this, so that nobody reloads a
  save or drinks every potion they have:
  the enemy shrugs off the first blows in plain sight, and it is over quickly. Losing without the player's death is a new block, so it is tried in the
  game before the quest leans on it. Which quest has it is the owner's to approve.
- **Anywhere else it can be seen first and avoided.** It guards something or wanders, the player can run or hide, and what would beat it can be found
  in that dungeon or in another. A player who comes back stronger may also simply win. It is strong, by its fixed band, and never made proof against a
  good fighter without a reason that can be seen.

It is a rare thing: no more than one in ten dungeons, and never in two neighbours.

## 12. A dungeon worked through

This is an example to show how the rules join up. It isn't one of our places, and nobody is to build it.

**What happened here.** The clay people cut a kiln-warren into a hill, with dampers and a great wheel to send heat where they wanted it. The peat
under it caught fire long ago and can't be put out. Marsh wasps have nested in the warm galleries. Robbers came for the glazed ware a month ago. They
have strung wires across the west galleries, and they can't get back out past the smoke.

**Who made its puzzles, and why.** The potters made the wheel, the dampers and the hoist, to do their work. The robbers set the wires, to hear who
comes. The fire has made the rest.

**The idea.** *Smoke has to go somewhere. Whatever you clear, you fill somewhere else, and the smoke that chokes you is what keeps the nest asleep.*

**What has to be solved.** The deep hall's door is a slab of fired clay on the same chains as the two dampers. It lifts only when both dampers are
down. There is no other way in: the chimney is barred at every floor, and the slab has no lock.

| State | West galleries | East galleries | The deep hall | The chimney |
|---|---|---|---|---|
| **1, as found** | clear. The robbers camp here | full of smoke. The nest sleeps | shut | clear: you can see down it |
| **2, the great wheel turned** | full. The robbers run out into the front hall | clear. The nest is awake | shut | clear |
| **3, both dampers down** | clear | clear. The nest is awake | open, and full of smoke. The queen sleeps, and you can't breathe | full |

- **Seen first.** From the front hall a barred window looks down the chimney to the deep hall and the light on the prize. Dead wasps lie round a
  smouldering brazier.
- **Safe.** In the potters' store one shutter moves smoke between two small bays behind a grille. In the smoky bay the wasps lie still. When it clears
  they get up. A small slab at the back lifts when both shutters drop.
- **Worse.** The east can't be crossed while it is full of smoke. The great wheel that clears it is at the far end of the west galleries, and turning
  it fills the hall that the player is standing in. There is a drop back to the front hall, and the robbers have got there first. Now the east is
  open, and awake.
- **Turned round.** The two dampers are pinned to one chain, so that shutting one has always opened the other. The slab wants both down, which the
  player has never seen happen. The pin is at the top of the east galleries. Take it out and each damper works alone, and everything they have learnt
  about the wheel is now half wrong.
- **Proved.** Both dampers down, the slab lifts. The queen sleeps, in air that nobody can breathe for long. Let one damper up and the air clears, and
  she wakes. How much of the fight to have in smoke is the player's to choose.
- **What has to be got.** The pin is set fast in old glaze, and only fire frees it. The four ways to come by fire are in section 10.
- **What would go round it.** The chimney is barred. The galleries' outer walls are inside the hill. The robbers would talk, but they don't know how
  the door works. They think that it is a wall.
- **The secret way.** Most dungeons have none. Here, one kiln in the potters' store was never fired. Nothing says so but its clean brick. An old flue
  behind it leads, by a hard puzzle of its own with three shutters, to a loft over the queen, where a stack of glazed jars hangs from a hoist. It goes
  round the fight, and the way back into the hall is still through the slab.
- **The other party.** The robbers want out. Clear the way for them and they are gone, and so are the smoke pots that they made for getting out. Fight
  them and the pots are yours.
- **The bill.** Smoke costs health for each breath. Wet cloth from the potters' cistern halves it, and the cistern is in the second room.
- **The short way out.** Open both dampers again: the chimney clears, and a chain in the deep hall drops the bars and lets down the potters' ladder.

Set against the tests. Take away the dampers and nobody gets in. No task can be done without changing the others. Trying every lever wakes the nest.
None of its rooms could stand in a wreck.
