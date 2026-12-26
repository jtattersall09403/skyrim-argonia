# The block test: the proving ground, its stations and the proven set

Every quest is built from the same blocks by the same builder. This page explains how each block is proved in the
engine and how that proof stays tied to the quests built from the block. Only a run in the engine shows how a
block behaves. The compile, the read-back and `questcheck` show only that a block is built as designed.

## Why the earlier test did not protect later quests

The owner walked the first block test on 7 and 8 November 2026 and it passed. That test was a quest with scripts of
its own. The quests that then failed at walk 6 (12 November) were not built from its blocks: each had code and
staged set pieces of its own, so a pass of one quest's code said nothing about another's. The generic builder and a
two-form block test followed on 13 November. Every seed built that test and read it back, but the owner never
walked it, so the eleven built quests rested on no proof from the engine. The test also had three weaknesses:

- it proved one example of each block in one arrangement;
- the pass lived in memory, not in a record;
- a save made before a script changed kept the old script.

So three things are now true together:

- every quest is built only from the builder's shapes;
- each shape carries recorded proof from a walk in the game: the walk of a quest that uses it, or of a station;
- a quest that uses a shape no walk has proven is reported, never refused; its own walk is the proof.

A station is made only to narrow down a fault a quest walk found and could not explain (owner, chat 2026-12-07).

## Shapes

A block's **shape** is its type, the kinds of its parameters and its context, never their values. Its context
covers:

- who or what it acts on: a person, a creature, a thing, a container, a door, a book, an activator or a marker;
- whether that is inside a room or outside;
- how the quest is started.

`trigger.take:thing@inside` is taking a named thing from a room. Two quests that take different things in rooms
share that shape. Taking a thing outside is a different shape, because the builder lays the alias and its marker in
another kind of cell. An **adjacency** is two shapes that meet in a real quest. `a > b` means the shape that moves a
quest into a stage, then the shape that moves it out. `a + b` means a stage's result opens the trigger that leaves
that stage, for example an unlock and then the use of that door.

`tools/questform/provingground/tally.py` counts every shape and adjacency that is used or planned. It writes
`tally.json`; the lane check remakes it whenever a lane changes a main-quest record, `planned.json` or the tally, and asks for it to be committed with them. It reads two sources:

- the nineteen main-quest records, mapped to the form's blocks as `compile.py` maps them;
- `planned.json`, written by `planned_rows.py`: the faction outlines, the seventeen communion deeds of the magic
  proposal, the opening's spell taught from the load order, and the Hist's living and dead states. Each row cites
  where it is planned.

Today the tally holds 98 shapes and 58 adjacencies. A record term that the form refuses is not a shape. The record
is rewritten instead (quest-write).

## The proving ground

The proving ground is the place `proving-ground` in the Valley of Storms. It is a clearing with one domed mud hut (Keeba Hollow's
Teiba's Hut, carried by the place skills) on flat dry ground about 585 m from Stormhold and 369 m from the nearest place
(game cell 1, -115, outside the margin band where the world builds no navmesh, which `stations check` holds; a research record of ours: `newworld/sources/research/places/added.json`). You reach it by the Argonia Travel power's root button **Proving ground**. A path runs past
posts 1 to 10 outside, posts 11 to 13 stand inside the hall, and the young Hist with its dead twin stands at post 9.
Each station's keeper stands at the station's post.

Every spot a station uses comes from the place's `posts.json`: a post's own entry (its keeper's `at`, its things'
`things`) or a named ground of its own (a trigger box takes `trigger_ground`, never a post's spot plus an offset). A
ground `posts.json` lacks is a need `stations check` names. `stations write` seats a first row in the place's
`quests.jsonl` for each outside thing that has none, and never changes a row once written: the row is the place
agent's. `stations check` fails on two rows with one id, on a drafted row still at its post's x and y whose height
differs from `posts.json` now (the place agent re-seats it), and on a hall spot that is not `posts.json`'s.

## Stations

A **station** is one tiny quest in the one quest form. It is built by the one generic builder like any quest, so no
station has code of its own. It starts at its keeper's "Begin" line, takes a minute or two and ends completed. A
station proves its own shapes and every shape of its joints. A shape that a joint covers needs no station of its
own, and two shapes with the same builder output and scripts are one station. Inside and outside stay separate
because the builder lays the refs, aliases and markers in an interior cell for one and in the worldspace for the
other. The table of stations is `tools/questform/provingground/stations.py`. `stations write` turns it into the
quest forms (`forms/`) and the recorder's station files (`expect/`), and `stations check` fails on
a station that is wrong as it is built. It also lists the shapes that no station holds and the stations whose shape no
quest uses, which are no fault: the quest walk proves a shape, and a station is made only to narrow down a fault that a
quest walk found and could not explain.

| Post | Station | Proves |
|---|---|---|
| 1 | Talk and what it gives | a line outside and every result a stage runs (items, gold, numbers, faction, skill, regard, map, enemies, bounty); every gate |
| 2 | Speaks first, and answers | the force-greet after a line in the hall; a question's answers |
| 3 | Take a thing outside and hand it in | the take alias in the open; a line gated on holding the thing |
| 4 | Open a chest outside, take from it, tell the hall | a use and a take on a container outside, then a line inside |
| 11 | The hall | a chest, a thing and a book inside; ownership given; a room of your own; a recipe opened |
| 5 | Unlock a trapdoor, then the hall | an unlock that opens the door the next trigger waits on (a trapdoor of its own, so no other station waits on its key); in and out by the hall door |
| 12 | A creature let loose in the hall | a creature switched on across the door, killed, its body searched |
| 6 | A bandit who speaks first and draws | a spell taught from the load order; people switched on outside from the hall; a speaker turned hostile; deaths outside |
| 13 | A lever, and a person in the hall | an activator inside; a person switched on inside and killed |
| 7 | Things outside: a note, a shrine and a switch | a book read outside; things switched on, then used; an activator outside |
| 8 | One quest moving another | a stage starting a quest; another quest's stage as a trigger and as a start; a quest completed |
| 9 | The Hist's two states | one enable parent switched off shows the dead twin |
| 14 (inside the hall) | A chest by the hall door | a chest opened in a room, then the room's door used to leave it |
| 15 (hall) | A choice on a message box, then a hearing after a fade | a take inside opening a box whose buttons show by condition; a fade to black and back |
| 16 (hall) | A fade to black after which a person is gone | the hall door used; a person switched off behind the black |
| 17 (hall) | A stage that kills one named person | a stage's kill, and the death moving the quest as any death |
| 21 | The character menu at a stage | the character menu (looks and name) opened by a stage |
| 22 | The ending vision | the fade, switches behind it, messages in turn, the fade back (an ending with no speakers) |
| 23 | An arrival moves the quest | the quest's own trigger box at a place, then a line in the hall |
| 24 | A fight that ends in a yield | a fight a line starts; the beaten person yields alive, stops fighting, then talks |
| 25 | A spell cast in front of a person as a test | a school's spell cast at a person opening a line; one named spell cast at another setting a stage; a take after it |
| 26 | A power learnt with the word wall's look | the word-giving effect and sound, then the power taught |
| 27 | A quest found by a take or a death | two quests with no giver, started by a take and by a death at their site |
| 28 | A place that changes after a line ends | two sets of things on two markers (enable parents), each switched behind a fade as days pass |
| 29 | An ending scene with speakers | a stage plays a scene: two people's lines in turn, each by their own alias; the last line ends it |
| 30 | An ally called by one power and sent home by another | two powers taught; the call brings the ally to follow, the other sends them home |
| 31 | Your first theft starts a quest; a visitor wakes you | a quest started by the tracked stat Items Stolen; sleep brings a visitor beside the player, who speaks first |
| 32 | A defence with an hour to prepare | a message and an hour's game-time clock; the raiders switched on at its end; their leader's death |
| 33 | A potion you made, handed in | a created potion with the named effect taken for the stage; a bought one of the same effect is not |
| 34 | A raider who stands with his camp | a hostile raider and a camp's keeper in one group: he fights the player, never the keeper |
| 35 | The spell tomes | three spell tomes (two of Magic Expanded, one of the magic patch in Argonia.esp) in a chest outside (with three Potions of Extra Magicka), taken one after the other, read, the spells then known (a stand-in for sellers not yet built) |
| 36 | Two townsfolk talk when they meet | a town scene started by the Actor Dialogue event: the two people at the post talk of their own accord when they stand together awake, near their spot and in their hours; walk away and the scene ends at once |
| 10 | Who must live (walk it last: it kills) | the failed ending with its message once; a person needed only until a stage |

That is 33 stations; the 32 before station 36 took about 70 minutes to walk. Posts 21 to 33 are a second row, 960 units south of
the first (posts 28 to 34 stand between and east of posts 21 to 27). The order puts the most-used shapes first, so the owner can stop anywhere: whatever he has walked is
recorded as proven. A station is walked again alone on a new game of its own, because none depends on another.

## Evidence: the recorder

`skse/ArgoniaRecorder` is our own SKSE plugin, written fresh after DevBench's idea of a state bridge with none of
its code. It is loaded only for a walk. It reads the station files, and on a new game it walks each running
station's steps:

- Four times a second, on the main thread, it reads the state that each step names: a stage, a stage done, an
  objective shown or completed, an alias filled, item counts, an actor's package, a spell known, a reference
  enabled, the quest's state.
- A step begins when its `when` holds, at the player's own pace. Then every `expect` must hold within the step's
  settle time, which is 5 seconds unless the file says otherwise. The recorder waits for each condition to hold and
  never guesses a time.
- A step the recorder cannot read (what is offered in a menu, who stands where) is an `eye` line: the walker judges
  it from his stills. A step whose `expect` only restates its `when` proves nothing, and the file is refused.
- The owner sees the step and then PASS or FAIL as a notification and a message box. A FAIL names the first
  mismatch in plain words. A station with eye steps never shows a bare PASS: it shows RECORDED with the eye steps
  still to judge, its log says RECORDED, and only the walker's `proven --hand` proves it.
- Every check's wanted and actual state is written to `Saves/ArgoniaProof-<station>-<utc>.log`. The play machine's
  five-minute saves push (`infra/gpu-box/saves-sync.ps1`) carries that log to the pool in S3. An agent reads the
  walk from there, and nobody has to relay it.
- After a save is loaded the plugin records nothing, because a loaded save can hold old script instances.

The logic (`core/expect.h`, `core/recorder.h`) is plain C++ and is tested on Linux by `skse/check.sh`. The game side
(`src/main.cpp`) is built on Windows at the deploy.

## The proven set

`tools/questform/provingground/proven.json` lists every proven shape with its station, the walk that proved it, the
walked plugin's name and sha, and the key of what the game ran: the hash of the station's built records in that
plugin (every record whose editor id names the station, a topic's lines by their topic) and of each generic script
those records attach.

- `python3 -m tools.questform proven --record <ArgoniaProof-*.log>` records each passed station's shapes, keyed from
  the plugin the play machine holds (`~/.argonia/state/proof/staged.json`).
- `python3 -m tools.questform proven <forms>` checks each quest's shapes against the set and names the station to
  walk for each shape that is missing. `plugin.sh questcheck`, the seed and `plugin.sh pg-test` all run it.
- `plugin.sh pg-test` keys every station it builds on today's builder (`proven --note-build`, kept in
  `~/.argonia/state/pg-keys.json`). A shape is proven while its proof's key equals its station's key as built today.
  A builder or script change that leaves a station's records and scripts as they were stales nothing; one that
  changes them returns exactly that station's shapes to it. A station not yet built on this builder is not proven
  until `plugin.sh pg-test <station>` builds it (minutes, never a walk).
- `python3 -m tools.questform proven --rekey` re-keys proofs from the very plugin file each was walked on, while that
  file is kept in `~/.argonia/state/proof/`.
- `python3 -m tools.questform proven --hand <station> <evidence>` records a station the walker passed by hand: the
  film, the stills and the console reads it was judged from are kept with its shapes.
- `python3 -m tools.questform proven` (or `--records MN01 ...`) lists each main-quest record's shapes and joints,
  proven or not, with the station to walk for each.
- While `"strict": false` the check reports and never refuses. Recording a station never turns it on, because the
  set is walked in parts: with only some stations walked, a strict set would refuse every quest that uses a shape
  still waiting for its walk. `proven --strict` turns it on once the stations of the built quests are all proven.
  From that commit on, a quest with an unproven shape is refused.

## The loop with the owner

1. An agent hand-drives the proving ground on a new game, or only the stations a change touched, and reads each
   station's log and screen for its result. Each station shows PASS or FAIL on screen, and its log reaches the pool.
   The proving ground is a temporary place: its looks are not walked or fixed, only the blocks and connections.
   Every step is what a player does, or its stand-in: E at arm's length, `additem` for a take, `kill` for a death,
   the hour set, a move into the trigger box. A person who walks about while the player speaks to him is opened by
   `<his ref>.activate player`, which starts his dialogue as E does. `setstage` only where no stand-in exists.
2. An agent reads the logs from the pool and records the passes (`proven --record`).
3. For each FAIL the agent changes the block at its source (the builder, a generic script or the form's rules)
   and rebuilds only the plugins: `plugin.sh pg-test` for the stations, and the quest plugin if quests use the
   block. Nothing of the world is touched. The agent then walks that one station again.
4. The agent repeats on a new game until every station passes.

## Building it

- **Off game:** `bash tools/ArgoniaPlugin/plugin.sh pg-test`. The forms-only seed (`seed-forms`) builds the stations
  over the new world's load order (`tools/questform/provingground/loadorder.py`) into
  `out/ArgoniaProvingGround.esp`. Then pg-test reads them back, compares them with their forms to zero, runs the
  form check and questcheck, and holds the stations' shapes to the proven set. The gate (`make check`) checks every
  station form and the set, holds the stations to the tally and runs the recorder's tests.
- **For a walk:** `tools/ingame/walk_ready.sh --new-game --proof` stages the stations plugin, `ArgoniaRecorder.dll`
  and the station files (`infra/gpu-box/proof_plugin.sh`). It then starts the game with them laid
  (`stack.ps1 -Hand -Proof`): `ArgoniaProvingGround.esp` comes after the world's plugins, and the station files go in
  `Data/SKSE/Plugins/ArgoniaRecorder/` (`tools/questform/provingground/expect/*.txt`). The owner's cards never pass
  `-Proof`, and the next `on` without it takes both off again, so the stations never reach a player's game. A fix
  is re-proved the same way from the tree, with no deploy between.
- Things in the hall have no cell until the place's draft lays the hall (its `formids.json` keys `space:hall`,
  `door:hall` and `door:hall-in`). Until then, the gate accepts only the form check's `not-placed` on them.
