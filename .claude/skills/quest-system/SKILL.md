---
name: quest-system
description: The map of Argonia's quest skills. What a quest of ours is (the ceiling, the one quest form, who can die, markers, truth of the built world), the order of work from a story line to the built quest on the play machine with the skill for each step, who writes what, how review rounds converge, how lines are written once and how the skills learn. Read it first, before writing, reviewing, playtesting or building any story line or quest.
---

# The quest system

Every quest skill is one step of one path. This page is the path; each step's skill has the recipe for that step
and points to the step before and after it. An agent entering at any step reads this page first.

## What a quest of ours is

**Data in one fixed form.** A quest is one JSON file in the quest form
([quest-form](../../../docs/design/quest-form.md)): its stages and journal entries, objectives with targets, the
people and things it places, its lines with their conditions and results, its triggers and who must live. It is
compiled from the quest's record in the story database, built into the plugin by one generic builder, read back from
the built plugin into the same form, and played on paper from that form. No quest has code of its own: a handful of
generic scripts, written once and proven once, carry out every result.

**The ceiling** is Morrowind's level of scripting: a journal number moved by talk and a few plain happenings, and
talk that depends on that number ([morrowind-level-scripting](../../../docs/research/writing/morrowind-level-scripting.md)).
This table is the whole of it and the one place it is written. The other quest skills say how each row is used, never
what is on the list, and what they do not mention is still allowed when it stands here:

| Kind | A quest may use |
|---|---|
| What moves a stage | a line the player picks (a topic, or an answer to a question); a named thing taken, used or read (a door, a container, a lever, a book, a body, a potion the player made); a thing nobody owns taken in its guardian's sight; a named person or creature dying, or giving up a fight that ends in a yield; another quest reaching a stage; the player arriving at a place (an arrival zone); things struck in an order, and a wrong order; a spell of a school cast at a person as a test; the player's first theft; a visitor who wakes the player from rest; the end of the hour given to prepare a defence |
| What gates a line or a stage | a quest's stage; a stored number; faction and rank; a thing held, or gold; a skill; a person alive or dead; a person's regard for the player; the player's race or sex; who is speaking; whether they have spoken before |
| What a line or a stage does | the next stage, its journal entry and its objectives with markers; give or take things and gold; change a stored number, a faction or rank, a bounty, a regard, whether a faction's people attack; teach a spell, a perk, a recipe or an ingredient, raise a skill, give a room, mark a place on the map; switch a named person or thing, or a whole set of them, on or off, away from the player or behind a fade to black; lock or unlock a door; give the player a container's contents; show a message box, with a choice on its buttons; set the player's name; start a quest; kill one named person; start a fight to a yield; give a named ally whom one power calls and another sends away; darken a sick Hist's bark; (a line only) turn its speaker hostile |
| A person speaking first | one person per quest, with a marker on them |
| A scene | people who stand where they are and speak in turn: one overheard, a hearing after a fade, an ending with speakers. The main quest's three ending visions alone have one staged scene (a fade, the ending's music, the trees changing, then messages) |
| A person who moves about | (asked for by the owner in main quest 5; designed and not yet built: [blocks](../../../docs/design/blocks.md), "Designed, not built", has when each may be used) a line said at one spot only, so a line of the evening or of one tavern; any item of a kind handed over, such as any drink with alcohol in it; a person who walks to a spot in their own town and waits there, goes back to their day when the player has gone off, and does it again another day when asked; the player, a person and a boat moved together behind a fade to black; a thing worked again and again, such as a boat; an arrival that is only counted, so that what a player saw before they were sent counts |
| The world per quest | people placed standing where they are needed, at fixed levels; things on a measured surface or in a container (with a lock, a key and an owner where the play needs them); doors locked or unlocked; an objective with no marker until the player reaches its place |

Nothing else exists. No stage is moved by waiting or the hour, by the player being seen, or by how many of a thing were done. Nobody follows the
player, leads them through a place, or walks for a quest in any other way than the table's row, the called ally apart. Nothing appears, vanishes, moves or is built
where the player can see it. No quest changes the weather or has a script of its own. A step that seems to
need one is rewritten by the table of dramatic jobs
([principles/general.md](../quest-write/principles/general.md), "Each dramatic job at the ceiling"). In a record a line
moves a stage, and its `grants` and that stage do everything else; quest-write section 3 has the use of each row, and
[blocks](../../../docs/design/blocks.md) ("Blocks approved, all built") how each is built.

**Every block is proven in the engine by a walk.** The quest walk in the game is the proof: a shape counts as proven
when a quest walk has passed using it (`python3 -m tools.questform proven --quest-walk`). A proving-ground station
([block-test](../../../docs/design/block-test.md)) is made only to narrow down a fault a quest walk found and could not
explain; a station that has passed proves its shapes too. Nothing refuses a quest for a shape no station has walked:
`python3 -m tools.questform proven` reports them.

**Anyone can die.** No person of our places, placed by us or carried from a source mod, is made unkillable (what the place build takes from a source base and drops: `place-npcs`, The base). A quest lists the people it
cannot go on without; if one dies the quest fails with a journal entry. Quest-write rule 5 gives the windows, the
message of a main or faction quest and the person needed only until a stage.

**Every objective has a marker**, save a riddle side quest's place before it is found (the block above: an objective with no marker until the player reaches its place).
Directions in words are given as well, and every stage that sends the player to another place carries `sends`
(quest-form.md, "Directions"; quest-write §4 step 8), which the reviewer follows on the world's data (quest-review).

**Everything said is true of the built world, by how it is made.** A quest never describes a world; it is written
onto one. Each step takes its facts from what exists at that step and passes on only what the next can use:

- *A story* refers to places by what the world's data says they are. Anything physical it needs that the data does not
  list (a locked house, a shrine, a wreck, a pen of beasts) is not written into the story as fact: it is listed as a
  **need of that place**, in words a place can be built to (story-line, "What each quest needs of its places").
- *A place's record* takes those needs as promises, and the place is built to them; the build checks each promise
  is there and reads as what it is called (`place-story`). A need the place cannot meet goes back to the story,
  which changes.
- *Reads as* is judged from the player's side and tested by sight, as story-line "What each quest needs of its places"
  words it (how the player will know it).
- *A quest record* is written only for places that are built, with every person and thing placed at a spot measured
  from the built place. A dungeon is the exception: its record is written with its page, before it's built, and the spots are measured once its rooms stand
  ("A quest that goes into a dungeon", below).
- *Dialogue* is written from the speaker's surroundings sheet (dialogue-write section 1).
- *The paper player's `look`* is the last check, not the method.

So a story may be written before its places are built; a quest's record and its words may not, a quest dungeon's apart. Journal entries follow
quest-write rule 10.

## The order of work

Before the first step, at whichever step an agent comes in, its ledger of the owner's rulings is written ([rulings-ledger](../rulings-ledger/SKILL.md)), with
the list's section on talk, dialogue, quests and story; it is read again after every compaction and settled before
every landing.

| # | Step | Skill | Leaves behind |
|---|---|---|---|
| 1 | The story of the main quest or a faction's line | [story-line](../story-line/SKILL.md) | a line story read on paper: each quest an outline with its sketch, passing `python3 -m tools.questform sketch` |
| 2 | Each quest as a record that compiles to the form, with what the player is given at each stage | [quest-write](../quest-write/SKILL.md) | the record (quest-write §1 says where it lives); its form passing `check` and `reach` |
| 3 | A fresh review of the record | [quest-review](../quest-review/SKILL.md) | findings; nothing blocking left |
| 4 | The designed quest played on paper, milestone by milestone, until a run passes | [quest-playtest](../quest-playtest/SKILL.md), moment 1 | a passing run per way through; its notes carried to the next quest |
| 5 | The quest's dialogue and journal text, written once from the briefs | [dialogue-write](../dialogue-write/SKILL.md), one `dialogue-writer` per person | lines in `story/data/quest_lines/`; the writer's own checks (section 6: a row per topic, intent delivered yes) and the code checks at zero |
| 6 | Records into the game | [quest-build](../quest-build/SKILL.md) | the plugin seeded, read back, compared to zero, checked |
| 7 | The built quest played on paper | quest-playtest, moment 2 | runs recorded |
| 8 | Onto the play machine with the next full update; the agent's walk of a new shape, in a walk session the owner has asked for; to the owner only what an agent cannot judge | quest-build sections 6 to 8; the walk's film, [walk-film](../walk-film/SKILL.md) | on the play machine at the next full update; a walk sheet; an owner check only where something is his to judge |

- **A main quest brings its riddle with it.** Main-plot section 6 has a row for each riddle errand, with the main quest that it is
  built with. At step 2, look for the main quest's code in that table. If a row has it, write the riddle's start as its own
  record (group `local`, `startsAfter` the main quest, quest-write rule 1c), take it through steps 3 to 7 beside the main quest, and put its code in the row.
  `python3 -m tools.questform.designed_built` fails a built main quest without it.
  The start goes into the game files with its main quest: `questform compile --world` leaves it out, and says so, while that quest
  isn't in them, and until then its code is in `story/data/designed_built_owed.json`.
- **A faction's start** is its joining alone, taken from the "Joining" section of its line and built once its home and the places the
  joining uses are built: the table and what each start gives are in [faction-starts](../../../newworld/story/faction-starts.md).
- **A minor quest** (one place's people, no line) starts at step 2 from a premise; steps 3 to 8 are the same.
- **A whole line** runs step 1 once, then steps 2 to 7 per quest in the line's order, so each later quest is played
  with what the player knew at the end of the one before (`--know` its passing run's notes) and its state
  (`--after`).
- **Going back.** A finding goes to the step whose output contains the fault (quest-playtest says whose each finding
  is), and every step after it is run again only where what the player meets changed.
- **A place's talk** (general dialogue for everyone a player can walk up to in a drafted place, not only a quest's
  people) is [talk-write](../talk-write/SKILL.md), per place; a quest's people get their lines in step 5, and
  talk-write makes a place person's own talk agree with them.

## A quest that goes into a dungeon

The quest and the dungeon are made together and pass together. The guide has the rules
([dungeon-design](../../../docs/design/dungeon-design.md), section 1, "When a quest sends the player there", and section 15, "When a quest goes into it"). From nothing:

1. **The outline and the needs.** The story outline is written (step 1). Then the record is started with its `dungeons`: what the quest needs
   there and what mustn't be given away yet (fields and command: [paper-playtest](../../../docs/design/paper-playtest.md), "A dungeon in the quest").
2. **The dungeon's idea and plan,** by the skill [dungeon-design](../dungeon-design/SKILL.md), steps 1 to 4. The designer may ask for the needs to change.
3. **The record and the page together** (step 2, and dungeon-design steps 5 and 6), until `python3 -m tools.playtest needs <record.yaml>` finds no fault.
4. **The joint round,** on one version of both, committed first. Fresh agents at the same time: the dungeon's reader for the design, its reader for
   whether it can be built and its walk ([dungeon-walkthrough](../dungeon-walkthrough/SKILL.md)), its 3D rooms, [quest-review](../quest-review/SKILL.md) (step 3)
   and the paper player ([quest-playtest](../quest-playtest/SKILL.md), step 4). When all are in, one set of changes answers them. Each fault goes to the side that is
   cheaper to change without harming the main quest. Then a new round, by "How rounds converge", until one passes both.
5. **The words** (step 5). They deliver what the `intent` of each topic says and no more. If a line has to say something else, the record changes and the paper player goes again.
6. The dungeon is built, its things get their measured spots, and the quest goes on with step 6.

## Who writes what

- **The lead writes the overall story** of the main quest and of each major faction (step 1), knowing the ceiling, so
  nothing undeliverable is written.
- **Lanes build quests from it** (steps 2 to 7), one quest or one line per lane, each in its own worktree. A quest
  writer turns an outline into a record without inventing; a gap in the outline goes back to the story's author.
- **Readers and players are fresh agents** who see only what their step allows (quest-review: the record and the
  world; paper players: the game; story readers: the story as a player meets it), without the author's reasoning.
- **Lines are written once.** A person's lines, journal text and quest lines are written by one `dialogue-writer`
  from the brief and checked by that writer and by code only; no reader reviews them and no rewriter rewrites them,
  unless the owner asks for a review of named lines (text-review).
- **The owner judges look and fun in game**; an agent's hand walk (quest-build section 7) checks that the built quest works.

## How rounds converge

Every review step (story readers, quest reviewers) runs in rounds, and rounds never chase each other:

1. In one round every reader reads **the same version**.
2. The author gathers **all** their findings before changing anything.
3. The author makes **one coherent set of changes** that answers them together, inside the ceiling; no change is made
   for one reader's taste alone.
4. The next round's **fresh readers judge the set whole**.

Readers are evidence, not votes: agreement across readers is a finding, one reader's preference is not, and a
reader's call on look goes to the owner instead. A round ends the loop when it raises nothing blocking and nothing
new the author agrees with.

Paper players are not readers and give no opinions. Each run is one fresh player who says at every milestone what is
going on, what they will do next and what options they have; the writer grades the answers against the record's
information plan, answers every miss, and plays it again with a fresh player until a run passes
([quest-playtest](../quest-playtest/SKILL.md)).

## Where the bar and the research live

- Read `docs/design/consistency.md` before any work: one world, told the same everywhere, and which side changes when two disagree.
- [owner-bar](../../../story/design/owner-bar.md): what the owner wants quests, story and writing to be. Every
  writer and reader reads it first.
- [province-vibe](../../../story/design/province-vibe.md): the province's mood, cited to the lore; `story/lore/`:
  the lore and the agreed extrapolation that every world call cites.
- **The quest design research** (`docs/research/writing/`: open-world RPGs, the Elder Scrolls, quest lines, actions
  and skills, five quest shapes) is distilled into [quest-write/principles/](../quest-write/principles/general.md),
  routed by quest shape ([shapes.yaml](../quest-write/shapes.yaml)). Each principle ends with its source tag, so it
  can be checked against its note; story-line, quest-write and quest-review all read the same files.

## How the skills learn

A finding from a paper player, a reader, a walk or the owner changes the work at once, and changes a skill once a fix
has cleared it. Then the class of the fault is written into the step where it could first have been prevented (a
principle file for a design fault, quest-write for the record, quest-review for what a reader must ask,
dialogue-write for a wording fault, place-story for a spot, quest-build for a build fault), by rewriting the section
it belongs in, so each rule is stated once, in the skill that owns the step, as plain recipe. A walk's fault closes
as quest-build "The agent's walk" says. A quest fault the walker opens trials on is worked from both sides at once, as
place-walk "Trials of a fault's cause" says. Before a cure is thought out, look for a quest of ours that already has the thing right and do
the same (place-change, How a fault of a place is cured). What only the owner can judge goes on his list
([owner-checklist](../owner-checklist/SKILL.md)). A skill grown past one job is split (the [skills
README](../README.md)).

## Working as lanes

- One lane per quest, line or tool change, in its own worktree, which lands itself when its lane check is green
  ([the gates](../../../docs/design/gate.md), Landing).
- Each lane is set its bar in its brief and goes on until it is met (`tooling/lead-guidance.md`, The bar).
- Every 30 minutes while it works, whether it moved or not, a lane states its score from the work as it stands: the
  measured share done of its own count (quests, stages or lines done of those briefed), and marks each finished step at
  once in the work pile the charts read (Recording progress).
- A lane puts its scratch in a folder of its own (under the worktree's `out/`) and deletes only that folder, since
  lanes share the session's scratch space.
- Long jobs (a seed, a set of paper runs) run under `tooling/job_guard.sh`.

## Recording progress

Each step of a main quest is marked in the work pile that the charts read, `start` as it begins and `done`
as it finishes: `python3 tooling/work_status.py done <item> --evidence "<commit, job or walk sheet>"`, committed with the step's own
change. The items are `quest:<MN0N>:<step>`, the steps in order `fit` (the record fitted to the built places),
`dialogue` (written by dialogue-write, its writers' own checks passed), `built` (quest-build's
read-back at zero), `deployed` and `walked`; and `quest:plumbing`, the builder's own run on the
new world. `walked` is an agent's hand walk in the deployed game, judged by eye with captures on a walk sheet; a quest
or change made only of blocks already seen working is not walked, and `walked` is marked done with those blocks as its
evidence (quest-build, The agent's walk). The owner's confirmation is no step of the quest: it is the one closing
comment on the issue the work came from, which the lead posts. A station of the block proof is done when `python3 -m
tools.questform proven --hand` records it. A step found broken again is marked `open` the same way. `python3
tooling/work_status.py list quest` shows where each stands.

## Tested on

Every quest, form or station change faces the tests in docs/design/what-your-change-is-tested-on.md. Read the section for the change before starting it, and run its command before the change joins main.
