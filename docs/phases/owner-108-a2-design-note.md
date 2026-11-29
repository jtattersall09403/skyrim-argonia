# A2 design note: the block test as shapes, stations and recorded proof

Row A2 of [owner-108](owner-108.md). A working note for the lead; it is replaced by the rewritten
[block-test](../design/block-test.md) when the row is done.

## 1. Why the old test did not protect later quests (checked against the history)

The lead's diagnosis holds, with one correction that makes it sharper.

- The block test the owner walked and passed (walks of 2026-11-07 and 2026-11-08: commits d8d6e1276, 48a71a305,
  dd01b45c9) was a hand-scripted quest with fragments of its own (zone boxes, a detection line, its own stage 100
  script). The quests that failed at walk 6 (2026-11-12, owner-rulings "a complete mess") were not built from those
  blocks at all: each had scripts and staged set pieces of its own. A pass of one quest's code said nothing about
  another quest's code. Nothing tied a later quest to what had been walked.
- The generic builder and the two-form block test came the day after (425019cc8, 2026-11-13). That test has been
  built and read back by every seed since, but never walked in game by the owner (block-test.md: "the owner's walk is
  real quests only"), so no shape the eleven built quests use carries an in-game proof today.
- The rest of the diagnosis stands: one instance per block in one arrangement; the pass lived in memory; a save made
  before a script changed keeps the old script's instance.

So the fix needs both halves: every quest built only from the one builder's shapes (already true since 2026-11-13),
and a recorded proof per shape that a quest's build is checked against (new).

## 2. Shapes and the tally

A shape is the block type with the kinds of its parameters and its context, never their values:
`trigger.take:thing@outside`, `trigger.death:creature@inside`, `result.switch_on:person@inside`,
`trigger.line:speaks_first:person@outside`, `start.quest_stage`, `owed.choice_box`. The tally is a tool, not a
hand count: `tools/questform/provingground/tally.py` reads the nineteen main-quest records in the record's own terms,
maps them to the form's blocks as `compile.py` does, and merges `planned.json` (the opening, the Hist state swap, the
seventeen communion deeds, the faction outlines, each row cited). Today from the records alone: 61 shapes, 25
adjacencies (an adjacency is `a > b`, the shape into a stage then the shape out of it, or `a + b`, a stage's result that
opens the trigger that leaves it: unlock then use the door, switch on then kill). `--check` makes it a gate.

Found on the way (records the form will refuse, not stations): MN04 stage 15 moves on `placeEntered` (out of the
ceiling); two `setDoorAccess` values that are neither locked nor unlocked. Sent to the lead, not fixed here.

## 3. Stations

One station per shape, one joint station per adjacency, each a tiny quest form generated from one table
(`stations.json`: shape, the station's keeper, its thing, its expected state per step) by
`tools/questform/provingground/stations.py` into ordinary quest forms built by the one generic builder. Each station
starts at its own keeper's line ("Begin the station"), finishes in under a minute, and is reset by its keeper's
"Again" line (every result in the form is safe to repeat; a reset sets the station's stage back by `start_quest` of
itself and switches its things back on). Owed blocks (learn_power, a yield, a spell test, a potion handed in, a
choice box, the player's name, a kill, a fade, the ending scene, a quest found at its site) get their station row and
expected state now, marked `owed`, and are built the day their block is.

Worked example, `trigger.take:thing@inside`: keeper Station-Keeper Ten at post 10 outside the hall; stage 10 shown
"Take the bowl from the hall's table"; the bowl in the hall (inside); taking it sets 20; stage 20 completes.
Expected: step 1 (after the begin line) stage 10, objective 10 shown, alias `thing.pg10.bowl` filled with its placed
ref, bowl count 0; step 2 (after the take) stage 20 done, objective 10 completed, bowl count 1, quest completed.

## 4. Open calls (my leaning on each)

1. **No new-world quest build exists yet.** The seed (`Generate.cs`) is Black Marsh & Valenwood throughout (its
   worldspace, its dock, its talk). The stations need the builder to seed forms alone over the new world's load order
   (the game's masters, `ArgoniaNewWorld.esm`, `ArgoniaNWPlaces.esp`). Leaning: I add `plugin.sh pg-test` (forms only,
   no BM&V content, read back and compared), the first user of a new-world quest seed that nw-07's opening act will
   use next; the stations ship in a plugin of their own, `ArgoniaProvingGround.esp`, deployed only for a walk, never
   in a player's game.
2. **The proving ground's room needs a built place.** A place of ours is a source carried whole by a place-drafter
   (`place-system`), which my lane may not spawn. Leaning: I write the place's record, its promises and every
   station's spot in words and as `quests.jsonl` rows outside; the lead briefs one place-drafter to carry a small hut
   source (one room) at the spot; room stations read back to zero once its `formids.json` holds the room.
   Exterior stations read back now.
3. **Where the proven-set rule lives.** `questcheck` is C# over the built plugin; the shape of a quest is easiest
   read from its read-back form. Leaning: the rule in Python (`python3 -m tools.questform proven`), run by
   `plugin.sh questcheck` and the seed beside the C# check, with tests in `tools/tests/`.
4. **The recorder's log** goes into the Saves folder as `ArgoniaProof-<station>-<time>.log` (not `ArgoniaWalk`, which the sync skips), which the existing
   five-minute push (`infra/gpu-box/saves-sync.ps1`) already carries to `s3://.../pool/`. Leaning yes.
