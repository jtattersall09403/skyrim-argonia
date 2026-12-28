# Designing a dungeon

How any place that a player goes into and has to get through is designed: a delve, ruin, cave, mine, tomb, wreck, fort cellar or lair, and
every dungeon of the main quest. It is read whole before one is designed, and its sheet (section 8) is written before a room is made.

> "I also want most of our dungeon and delve type places, including in the main quest, to have puzzles and physics traps and similar in them.
> Like Zelda BOTW or TOTK kind of thing but appropriate for our game and world." "The main quest treasure hunt quests that go to dungeon type
> places must all have interesting puzzles in them, and all the dungeons must be long and complex, multiroom, multilevel, drawing on dark souls 1
> level design principles" (owner, chat, 2026-12-28)

What is said elsewhere and not here:

| For | Read |
|---|---|
| what is under each place of the province, the five kinds of delve and the joined systems | [underground](underground.md) |
| what a place record may promise, and what makes a place a discovery | [places of wonder](places-of-wonder.md) |
| what the game can move, and each kind's limits | [moving things](../research/skyrim/moving-things.md) |
| what each people's lore gives for machines | [things that move, by people](../../story/lore/topics/moving-things.md) |
| laying, lighting and meshing rooms from a kit | skill `place-kit-rooms` |
| what a lethal place owes the player | [late-game dangerous places](../research/world/late-game-dangerous-places.md), section 9 |
| rewards by danger | [what a place gives](../research/world/new-world-place-gives.md) |

The evidence, with links and quotations: [Dark Souls 1](../research/dungeon-design/dark-souls.md),
[Bethesda's and modders' guides](../research/dungeon-design/skyrim-guides.md),
[Zelda and physics puzzles](../research/dungeon-design/zelda-and-physics-puzzles.md),
[Skyrim's dungeons measured](../research/dungeon-design/skyrim-dungeons-measured.md).

## 1. How big, how high, how many

The sizes are those of a record's `under`. The floor, height, foes and lever figures are the medians of Skyrim's own dungeons (31 measured, by
class of floor area). The loops and puzzles are set above Skyrim's on purpose, because the owner asks for more than Skyrim has: of its 167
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
| Puzzles | none or 1 | 1 | 2 or 3, one rule | 3 or 4, one rule and what it is combined with |
| Kinds of trap | 1 or 2 | 4 | 5 | 5 to 7 |
| Levers, wheels and chains | 1 or 2 | 3 | 5 to 7 | 7 and more |
| Foes | to 12 | up to 35 | 35 to 55 | 35 to 55 |
| Boss | none or 1 | 1 | 1 | 1 |

**Minutes of play.** Plan ten minutes for each puzzle, which is what Nintendo planned for a whole shrine, and add the fights. So a large place is
about a quarter of an hour, a sprawling one about half an hour and a main quest's dungeon an hour or near it. These are plans. No source gives a
length for Skyrim's or Dark Souls' areas, so the first one walked is timed and this line is set to it.

A wreck, a hut's cellar or a beast's hole may be one room and still be good. It is never padded to reach a size.

## 2. The order of work

1. **One sentence.** What the player finds here for the first time, why it was dug, by whom, and what has happened to it since.
   Bethesda starts from one to three paragraphs, on "one unique thing about this particular level that will make it stand out".
2. **The people's works.** Take the row of whoever built it from section 5. That gives what moves, what it is made of and how it has failed. A place with
   two builders has two rows, one below the other.
3. **The one rule.** Choose one mechanism from that row and write what the player will know by the end that he did not know at the door.
4. **The map as a net.** Draw the rooms as boxes and the ways as lines, on paper, by level. Mark the way in, the prize, every loop, every one-way
   door and drop, and what each lever opens. Section 3 is the check.
5. **The four steps of the rule** (section 4), each given a room on the net.
6. **Foes and traps** by section 6, each fight with its reward.
7. **What is seen from where.** For each room write what the player sees on entering, what draws him on, and which place ahead or behind he can see.
8. **Rooms bare, then walked.** Every room laid coarse in its own kit and walked end to end before one is furnished (`place-kit-rooms`). Then foes, traps and
   puzzle; then light and things; then the faults.

## 3. The shape

- **Come back to where he has been.** After the player has fought to the far end of a branch, he opens a way from that end to somewhere that he has already
  been, and it stays open. A barred door, a kicked-down ladder, a gate with its lever on the far side, a drop into the first hall. Bethesda: "We often
  like to create loops in our levels so that a player doesn't have to backtrack the whole way out".
- **No walk back through empty rooms.** From the boss to the open air is shorter than the way in.
- **Show it, then make him go round.** From the first hall he sees the prize, the great door or the light at the bottom, and cannot reach it yet. From deep down
  he sees back up to where he stood. Dark Souls lets a player look down on Blighttown from the shrine where the game begins.
- **One main direction.** Down into dread or up toward a goal, and then one quick way that folds it back to the start.
- **One big thing to steer by** on each level, seen from most of its rooms: a shaft, a statue, a bell, a waterfall. He should be able to find his way without opening the map.
- **A choice is a real one.** Two ways that look alike are no choice. He sees, hears or smells the difference before he picks.
- **Wings change each other.** What is done in one wing opens, floods, lights or empties a room in another. Rooms that only hang off one hall, each with its own
  lock, play like separate small places joined by a corridor, which is what a critic faulted in Tears of the Kingdom's temples.
- **A drop is chosen or seen.** A fall of over 8.6 m hurts ([minor place promises](../research/skyrim/minor-place-promises.md)). Whoever drops can always get out again from where he lands.
- **A quiet room** after each hard stretch, warm or lit or beautiful, with nothing in it that attacks.
- **The first room is safe.** Nothing attacks as the player loads in.
- **The last third is as good as the first.** Critics find Dark Souls' last areas "noticeably less accomplished than the opening half". Lay the bottom before polishing the top.
- **Never stuck.** Every one-way door, drop, flooded room and moved bridge has a way on from its far side, and a gate has a lever on both sides.
- **Long sights are broken** by a bend or a stair, so that no line of sight passes through more than three to five room openings.

## 4. The puzzles

**A puzzle is a rule about the place, found out by trying it.** It is never a code read off a wall and typed into the wall beside it. A picture of the
answer carved behind the lock is the fault to avoid.

1. **He sees the goal first**, and what stands in the way.
2. **He learns the rule where a mistake costs nothing.** Valve's testers learned more slowly under any threat at all. No foe is in this room, and what a mistake sets off happens where he can see it and is not standing.
3. **He uses it where it is harder**: a second lever, a longer way round, a foe on the far side.
4. **It turns round once.** The water that let him across now lets something else across. The lamp that he needed is what draws them.
5. **He proves it** at the end, combined with one thing that he learnt before, on the way to the prize.

And in every puzzle:

- **Two answers at least, three if they come easily.** Nintendo threw out any shrine idea for which three did not come quickly. One is the puzzle. One belongs to a
  build: a climber, a swimmer, a lockpicker, somebody with a spell. A strong player may also break through and fight.
- **Things look like what they do**, and the same way in every place of that people. What can be moved looks loose. What is fixed is tied down, mortared or sunk.
- **It answers at once**, with a sound and something seen to move. If the thing that opens is out of sight, the player hears where it is.
- **A mistake costs seconds**: a jar of darts, a short fall, a walk of one room. It can always be tried again. A piece that can be lost comes back.
- **The state is plain from the middle.** Where a whole building changes (its water, its light, its fire), he can see which state it is in from the main hall, and every
  lever that changes it can be reached from there quickly. Ocarina's Water Temple went wrong at exactly this.
- **It belongs to who built it**, and to what the place is for. A door in a tomb asks about the dead. A mine asks about rock, water and carts.
- **It stays solved.**

### What our game can do

A puzzle is made of these parts. "In the game" means that Skyrim's own content does it with records and scripts that we hold. "Once first" means that it is new
to us and is made and walked once before a second is designed on it. The measurements are in [moving things](../research/skyrim/moving-things.md), and this table never
says more than that page.

| Part | What the player does | State |
|---|---|---|
| Lever, chain, wheel, plate or button to a gate, bridge, stair or stone block | pulls, pushes or stands on it; the thing opens, shuts, slides out or turns | in the game; our own lever-to-gate block once first |
| Two-way lever | pushing does one thing and pulling another | two activators on one lever, once first |
| Two gates on one chain | one opens as the other shuts | the gates and lever are in the game; the pair once first |
| Turning pillar, stone or ring | turns it to one of several faces; a lever tests them all | in the game (King of the Murkmire has a set in Argonian stone) |
| Things worked in the right order | strikes, lights or pulls them in order; a wrong one resets and costs | our `sequence` block, built; its first walk is owed |
| Water at two to four heights in one closed room | a wheel or lever sets the height; he swims up, walks across the bottom or crosses on what floats up | in the game (Nchardak); once first for us |
| A pan, bowl or basket weighed down | puts a thing in, pours water in or takes it out by the activate key; the partner moves | made as a lever with a look of weight; once first. Nothing is weighed |
| A light, stone or key thing carried to its stand | takes it up and sets it down; a door answers | in the game (King of the Murkmire's barriers that open to a carried stone) |
| Light moved from place to place | opens a shutter or turns a mirror; one light goes out and another comes on, with its beam | made of lights switched on and off; once first |
| Fire and gas | lights a brazier, burns through a web or a vine, sets off gas, turns a vent | in the game (oil, gas, flame jets) |
| Something that falls or slides once | knocks out a prop or cuts a rope; rock, cargo or a roof comes down and stays down | in the game for held pieces; a new piece of ours once first |
| Bait and noise | rings, drops or lays something; the beasts go there | needs their day changed from outside, once first |
| Traps: darts, spikes, blades, rams, falling rock, fire, gas, lashing vines | sees the tell, goes round, sets it off from a distance or leads a foe into it | in the game |
| Trap doors, floors that fall | steps on it, or drops through on purpose | in the game |
| Lift, sledge, raft or turning floor that carries the player | rides it | needs our own plugin. A thing that moves while he stands clear, and is crossed when it has stopped, does not |

Not to be designed: anything that depends on where a loose object rolls, floats or comes to rest; true weights and balances; a current that pushes; mirrors that bounce a real beam; sea, lake
or river water that changes height; a person walking on a moving thing; a wall that turns out not to be there. Where a scene seems to need one, the player does it with the activate key and the
thing moves in one planned way.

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
| The Althii Archipelago | the fox-folk and shipwrights, with smugglers in both | narrow dry runs, tides at the door, traps set by the people living there |
| Lake Ulaish, Banujha, the Valley of Storms | clay, glass and a scatter of all kinds | smoke, heat and gas |

### No two neighbours alike

The nearest dungeon to any dungeon never has the same thing to work. It may have the same builder: the thing worked is then another one from the row. The proposed line of
each place, its builder and its thing worked are in [`puzzles.json`](../../newworld/proposals/issue-166/puzzles.json) until he has approved them, and in each record after. Before one is
changed or added, read the two or three nearest.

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

Bands are fixed and nothing is levelled against the player ([0035](../decisions/0035-nothing-is-levelled-against-the-player.md)).

| Band | The puzzle | A mistake | Who is about |
|---|---|---|---|
| D1 | one rule, one step, the answer in the same room | a fright, a scratch | nobody while he thinks |
| D2 | one rule used twice | hurts | a foe on the far side, not in the room |
| D3 | one rule, turned round once | hurts badly, and wakes something | foes in the next room, who come to noise |
| D4 | a rule from an earlier place combined with this one's | may kill a careless player | foes in the room, who can be caught in the works |
| D5 | the works are broken, reversed or under water, and he has to see how they were meant to go | kills | whatever lives here uses them too |

The hint changes with the band as well: carved and plain at D1, half lost at D3, only to be worked out from what the machine does at D5.

## 6. Foes, traps and light

- **A trick is shown plainly, repeated with a twist, then combined.** Three rooftop ambushes in the Undead Burg have one foe, then two, then four.
- **About half the foes are easy and at most one is very hard.** Every fight has a reward worth it.
- **Foes stand where the place gives them something to do**, and some walk. Foes who don't know the works can be hurt by them.
- **Every trap can be seen, heard or read before it fires**, by its plate, its scorch marks, its worn steps, the bones under it. Dark Souls' makers tried to "create things that screamed 'trap'".
- **A trap is met first where it can be watched**, then where it matters.
- **At least one can be turned on the people who guard it**, or on whatever is chasing the player.
- **It has room to move**, a way past, and a way to be stopped if it fires again. A trigger box is at least 128 units (1.8 m) thick.
- **Bait**: the prize is seen before the danger. The most dangerous branch is optional.
- **Light leads.** It is strongest on the way on, on the lever and on the prize, and it always has a source. No lever is hidden in a dark corner. Darkness is used only where darkness is the puzzle, and then the footing is
  fair. The caps on lights are `place-light`'s.
- **A room is somebody's.** What it was for is settled before it is dressed (`place-interiors`), and one or two things in it tell what happened there.

## 7. The main quest's dungeons

Everything above, and:

- **Long, many rooms, many levels.** Section 1's last column is the least.
- **Three or four puzzles, all from that people's works, and tied to what the quest finds there.** The player should understand the story better for having solved them. What each one has is in
  [`hunt.json`](../../newworld/proposals/issue-166/hunt.json).
- **A way round every one of them.** A player who can't or won't solve it can still finish: by a climb, a swim, a longer way, a key, a lock or a fight.
- **Nothing on the only way through waits for our plugin or for a trial.** A moving part that does not carry the player may stand on the main way once it has been walked and has its way round. A floor that
  carries him never does.
- **The quest's own fixed things stay where the story has them**: its keys, locks, people and the thing sought. The rooms grow round them.
- **Morrowind's level of scripting and no more**: levers, gates, orders, switched things, and the quest form's [blocks](blocks.md).
- **What was learnt comes back.** Each uses one rule from an earlier quest (the table in section 5).
- **A finished place is edited, never made again**: an addition is a new door and what lies beyond it.

## 8. The sheet

Written before any room is made and kept with the place's design (`place-design`). It passes when every line can be answered.

```
PLACE, size, band, builder(s), who is in it now
ONE THING of its own:
THE RULE and where it is: learnt / harder / turned round / proved:
A RULE FROM ELSEWHERE used here, and what learnt here serves later:
NET: rooms by level, the loops, the one-way doors, what each lever changes
FIGURES against section 1: rooms, floor, levels, height, furthest room, loops, ways out, puzzles, traps, foes
SEEN FROM THE FIRST HALL:            SEEN LOOKING BACK FROM THE BOTTOM:
EACH PUZZLE: goal seen / parts (section 4's table, with its state) / answers (two at least) / a mistake costs / how it shows it is solved
TRAPS: kind, tell, how it is turned on a foe
QUIET ROOMS:                         THE SHORT WAY OUT:
NEAREST TWO DUNGEONS and how their works differ:
MAIN QUEST: what it finds here, how each puzzle bears on it, the way round each
TRIALS OWED before it is built:
```

Walk it on paper as three players: one who solves everything, one who climbs, swims or picks locks past it all, and one who falls down every hole. None of the three may end up shut in.

## 9. What a record says

A place that is only a record gets **one plain sentence**: that it has puzzles, traps or works of this kind, in its builder's manner. How they work is designed here when the place is. Most
dungeon places have one. Those that do not are the small ones, the ones whose rooms are somebody's home, and those whose danger is already of another kind.
