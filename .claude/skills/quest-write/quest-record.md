# The quest record

A quest of the new world is its YAML view, `newworld/story/quests/<line>/<code>.yaml`, the only source of truth for
that quest, read by every tool through `quest_record.load` (the view of that id, else the rows below). A quest of the
story database is rows in the story data (`story/data`): the `quest` row and its `quest_*` child tables, its facts as `fact` rows (`quest_id`, in `ord`
order), its conditions and actions as `condition*` and `action*` rows. This file describes its **YAML view**,
the form a writer edits: **the imported quest object plus the record's sections**. The object's fields are the
`quest` row's (the import's names), and the record adds the sections below them. There is no second quest
format and no second copy: `python3 -m tools.argonia_world.quest_record import QUEST.yaml` replaces the quest's
record rows with the view's (refusing the whole record on any unknown field, wrong type, dangling key, unknown
lookup value or failing named check), and `quest_record export <quest id>` rebuilds the view from the rows.
Every YAML path maps to one column or child table (`tools/argonia_world/quest_view.json`). Conditions and actions
are written only in the terms the compiler accepts: [quest-form](../../../docs/design/quest-form.md) "Compiling a
quest record" lists each with what it becomes, and every other term (`condition_term` holds more, explained in
`story/design/quests/85-condition-vocabulary.md`) is refused as outside the ceiling. A gate is never negated but in
two cases: a person dead, `{not: {npcAlive: <npc>}}`, and a counter below a number, `{not: {counterAtLeast: [<counter>,
<n>]}}`; a flag not set is `{flag: [<flag>, false]}` (a bare `{flag: <flag>}` is the flag set). A door's access is `locked` or `unlocked`, never `open` (a door seen standing open is a shut and an open door swapped by
`enableRef` and `disableRef`).

**Using or reading a thing** moves a stage through a hook: a row in `story/data/db/thing_hook.jsonl`
(`quest_id`, `thing_id`, `hook` `activate`, `read` or `open`, `sets_flag`; `open` for a locked door the quest waits on
to be opened, since `activate` fires when the player only tries the lock), and a successor whose `when` is that `flag`; the
compiler makes it a use trigger on the thing. `python3 -m tools.argonia_world.db check` validates the row. Worked records: `quest_record export quest.main.mq03` (main) and `quest_record export
quest.local.lq25` (local).

## 1. The imported quest object (field names as in the import)

| Field | Rule (the `quest` row and its child tables) |
|---|---|
| `id`, `code`, `title` | `quest.<line-slug>.<code-lower>`, never reused; two capitals two digits; working title |
| `line`, `group`, `tier` | a `quest_line` id; its group (`main`, `faction`, `line`, `local`, `daedric`, `proposed`); 0–3, a quest may not write what a lower tier owns |
| `status` | the import's `live`, `concept`, `skeleton`, `proposed`. The record's own progress is `recordStatus` (§2) |
| `shapes` | primary first, up to two secondary, from the 16 (story/design/quests/index/README.md §47b) |
| `region`, `settlement`, `anchorPlaces` | catalogue region; a live settlement `place.` id, also in `anchorPlaces` |
| `premise` | one clause the player could say back afterwards |
| `costTier`, `milestone` | `S`/`M`/`L` (cost tiers); 1 or 2 |
| `touches`, `sockets`, `essentialTopics`, `sources` | shared ids read or written; placed sockets; topics never gated on regard (the column's name); the docs the row came from |
| `startWhen`, `start` | optional: a condition that enters the quest at `start` (85 §D) |
| `stages` | the stage graph below |

**A stage** keeps the import's fields and adds the record's (marked +):

| Field | What it holds |
|---|---|
| `id` | 10, 20…; 90+ for endings and fail-forward |
| `place` | the `place.` id the stage happens at |
| `journal` | the text key `text.journal.<code>.<id>`; + `journalText`: the entry's draft, in the style guide's `journal` register (§4 below) |
| `onEnter` | actions (85 §B) applied as the stage begins, e.g. `{giveItem: [thing.x, 1]}`, `{setFlag: [flag.x, true]}` |
| `objectives` | `{id, text: text.objective.<code>.<id>, target, completeWhen: <condition>}`; + `objectiveText`: an imperative with a full stop; `target`: the placement ref the compass marker points at, or several separated by commas where the step can be done at several people or things |
| + `hidden` | `1` for a stage the build needs and the player never reads (the stage 0 a quest waits at for its opening line); it has no journal or objective |
| `successors`, `failForward` | `{to, when: <condition>, until}`. A death, take or use that stands for one step (the broker's death in place of talking to him) applies only while that step is open: the compiler closes it at the lowest other stage its stage moves to; `until` (a stage) is written only where that is not the right stage. A fail-forward on a person's death to a failed ending names someone the quest cannot go on without (who must live): it holds over the stages that carry it, never before the quest's first shown stage, and a person dead before then leaves the quest unable to start. A main-quest record names at least one |
| `ending` | `complete` or `failed` on an end stage; + `endingId`: the `endings` row it plays |
| `outside` | `{packet}` when the stage is built in a later packet (import field) |
| + `actions` / `approaches` | `{skill, use, target, setting, note}` from `skill-uses.yaml`; approaches are `{id, actions}` (principles/actions.md). Supporting acts as `{system, use}` |
| + `learns` | fact ids the player learns here (player knowledge is computed from these) |
| + `directions` | how the player finds the place in words (landmarks, the way, compass points and a word for how far, never a count; against the real route network), written into the journal entry beside the objective's target |
| + `information` | the stage's information plan: what the player must have from this point on, written before any paper run and graded against by it (quest-playtest §1). `going`: what is going on, as the player should be able to say it now; `next`: what they are expected to do next, and where; `ways`: each way through or choice open to them; `carriers`: `{know, by}` for each point of those three, `by` listing every channel that gives it: `journal`, `objective`, `marker:<ref>`, `line:<topic id>` (a line on the path), `name:<ref>` (what the game shows on a door, container, person or thing), `read:<ref>`, `look:<ref>`, `message:<stage>`, and `ask:<topic id>` for a topic the player may pick. Every point has a channel other than `ask:` |

## 2. The record's sections (added to the object, written in this order)

| # | Section | What it holds | Built from |
|---|---|---|---|
| 1 | `recordStatus`, `foundation` | `design`, `reviewed`, `briefed`, `written`; which imported design it rebuilds (its line's plot under story/design/quests/lines/, or its 50-side-quests entry) and what changed | the import |
| 2 | `recordSources` | the place facts file, culture sheets, stance file, roster section read, by path or id; `lore`: each lore file and section checked (quest-write §5) | world data |
| 3 | `actionPlan`, `centrepiece` | the skill uses the quest is built round (`skill`, `use`, reason), from `action_plan.py`; `centrepiece`: one verb tag (`skill-uses.yaml` verbTags) | profile, place, shapes |
| 4 | `truth` | numbered physical events: `id`, `when`, `who`, `where`, `what` (and why) | premise + cast motives |
| 5 | `playerStart`, `facts` | facts any player has on arrival; the quest's new facts `{id, claim, from}`, `from` a truth event, a place fact or `culture.*#field` | truth |
| 6 | `cast` | each person by `npc` id with `wants`, `fears`, `knowledge` per fact (`knows`, `believes: <false version>`, `suspects`, `hides: <reason>`; absent = ignorant), `changes` per stage; `persona` only for what the registry and stance file lack, marked `invented`; a person no place's people source holds carries their sheet as `persona.personality` (situation, attitude, cares, register, ties, why: dialogue-write "Who a person is"), a place person's sheet stays in the people source | `npc`, `stance`, culture sheets, 36-cast-roster |
| 7 | `things` | every physical thing: `{id, kind, name, source: existing <id> | new, where, states, text}`; `name` is what the player sees for a thing of ours (a new item, a container, a page), `text` a readable thing's words | truth + clues |
| 7b | `placements` | where every person, thing, door and marker of the quest stands; every row is in the quest's form. See "Placements" below | things + cast |
| 8 | `conclusions`, `clues` | each conclusion with three clues or more; each clue's `form` (line, thing, place, behaviour), `carrier`, `gives`, `supports` | cast knowledge + things |
| 9 | `shapeData` | the sections each shape requires (`shapes.yaml`) | truth + clues |
| 10 | `stages` | as §1, with actions, learns and directions | conclusions + clues |
| 11 | `endings` | `{id, when, world (actions, may be left out), seen, rewards (actions)}`: two or more with real costs | stages |
| 11b | `terms` | every word, name, person and piece of lore the player meets for the first time in this quest: `{term, meets, told, ask}`: the stage and channel where they first meet it; the line or entry on the path that says plainly what it is at that point; the topic id the player can pick to hear more (a Jel word and its meaning, a faction's history, a person's backstory). A term the quest relies on is never met before it is told | stages + topics |
| 12 | `topics` | `{id: topic.<slug>, label, person, kind, stages, essential, when, intent, fallback, uses, hides, grants}`; the id is an existing `topic` row or `new`; `kind` is left out for a topic the player picks, `greeting`, or `speaks-first` (the quest's one force-greet: placed a step from the door the player arrives through, the person greets them there; it stays open as a topic too). `when` gates every line of the topic (a hand-in that moves no stage: `hasItem`); `fallback` is what the person says when the line's check fails, its gist until the lines are written. See "Checks and their fallbacks" below | cast + stages |
| 13 | `review` | the `quest-review` findings and how each was answered; first the writer's lore-check entries (`id: L<n>`, `severity: lore`, quest-write §5), then the reviewer's (`severity: blocking` for a quest-review §1 blocking item, otherwise `high`, `medium`, `low`) | quest-write §5, quest-review |

A topic's `intent` says in plain words every fact its line will give, as the speaker would tell it ("The Toh-Reel-Ka
are the Xeech-Leel's secret warriors, made after Umbriel so that no tree can be turned on the marsh again"), never
what the line does ("explains the order"): it is what the paper player reads until the lines are written, and the
brief the dialogue writer keeps to.

A **line record** (faction, main, Daedric) comes before its quests: `principles/questlines.md` lists its sections.

### Placements

One row per person, thing, door and marker, keyed by `ref` (the id the record uses everywhere):

| Field | What it holds |
|---|---|
| `ref`, `kind` | the id; `person` (a creature too), `thing`, `door` or `marker` |
| `formKey` | an existing reference; or else `base` and one of `anchor`, `container`, `carriedBy` for a new one |
| `base` | `{kind, id}`: `template_person` (a person or creature of ours on a template), `template_item` (a new item of ours on a template item whose model reads as what the thing is called, a lidded jar for a jar of sap, a bucket, a necklace, never a Nordic-specific model: it needs a `name`; `model: argonia/<path>.nif` only for a made model nw-art has built, on a misc-item template), `item` (a stock item such as gold or lockpicks, or a key or note whose id is the thing's own), `existing_base` (a container, a static; a static or an activator given a `name` is made a thing the player can use under that name, with the activator's own scripts left out, and `sound`, a sound descriptor's form key beside the `id`, is what it sounds when used) |
| `anchor` | `{near: <form key>, rule}` or `{place: <census place>, rule}`, `rule` `surface` or `navmesh` |
| `container`, `carriedBy` | a thing's ref it lies in; a person's ref whose pocket it is in (the key on its owner) |
| `name`, `level` | what the player sees for a new person, creature or item when the cast or the thing has no name; a new person's or creature's fixed level (decision 0035) |
| `count` | how many of a stock item lie in one placed reference (five lockpicks) |
| `lock`, `owner` | `{level: novice to master or key, key: <a thing's ref or an item id>}` on a container or door; the container's owner, a person's ref or a faction |
| `enabled`, `hostile`, `killChoice` | on at the start; the player is to fight them; killing them is the player's choice |
| `text` | a readable thing's words (a placed note) |
| `at`, `placeName` | `{cell, interior, x, y, z}` (read from the census for an existing actor or door); the name the player knows the cell by where the census gives none (on a door: the place it leads to) |

What the built place already gives (its own strongbox's lock, the key in a pocket) is not placed again. It goes in
`placeHas`, a list of its own with the same fields, so that the paper game locks the box and puts the key on its bearer;
`carriedBy: player` is what an earlier quest left in the pack. A theft or a lock with no such row cannot be played on paper.

**One id for one thing.** A condition or action names a unique quest thing by its `ref` (`hasItem: [thing.mq03.sap-jar, 1]`),
and a stock item by its item id (`item.lockpick`); never a unique thing's template, which would count every item of that
base. A thing two quests place (MQ01 puts out the lockbox MQ03 uses) is stated alike in both.

### The lines file

The written words of a quest's topics live in `story/data/quest_lines/<code>.json` (the code in lower case), one
entry per topic id: `{"speaker": <npc id>, "infos": [{"variant": "main" | "fail", "prompt": ..., "lines": [...],
"facts": [<fact ids stated>], "replies": [<topic ids>]}]}`. A question lists its answers under `replies`: each is a topic of the record (with its own prompt and results) that the compiler makes an answer in the question's branch. `main` is said when the line's conditions hold; `fail` is its fallback, said when its
check fails. Words said under another condition are a topic of their own with that condition. Until a topic has an
entry, the compiler shows its intent as a gist. The lane that runs the dialogue writers writes this file from their
returns; `python3 -m tools.argonia_world.echoes check` then reads it.

### Checks and their fallbacks

A line that moves a stage carries its successor's gates. A check the player can fail in front of the speaker (a skill,
an amount of gold) has a fallback: the written line's `fail` info, or until then the topic's `fallback` gist. Without
one the quest does not compile. A line whose failure another line already catches (the haggle when the persuasion fails)
needs none. A gated line never gets an ungated copy: a start topic gated on another quest's stage is simply not offered
before it. The prompt shows the check as Skyrim's do, and the compiler adds it: `(Persuade)` for Speech, the skill's
name for another, `(<n> gold)`; a label written in the prompt must be that one, and never a threshold.

A key opens a lock, but what an owned container holds stays its owner's: taking it is theft. Where the owner lets the
player have it (she gives or sells the key and means the jar to go), the stage that gives the key also carries
`giveOwnership: <the container's ref>`.

### A quest that goes into a dungeon

The record has `dungeons`: what the quest needs of each one. Its fields, and the command that checks them against the dungeon's page,
are in [paper-playtest](../../../docs/design/paper-playtest.md), "A dungeon in the quest". What each need is for is decided by the guide
([dungeon-design](../../../docs/design/dungeon-design.md), section 1, "When a quest sends the player there"). Every person and thing of the quest that
is in the dungeon is anchored to the dungeon's place and gets its `at` once the rooms stand.

### A record whose places are not in the story database yet

The new world's places are drafted in `newworld/`, not in the story database's `place` table, so its quests' records
cannot be imported yet. Such a record is kept as its YAML view at `newworld/story/quests/<line>/<code lower>.yaml`
(the main quest's line is `main`), in this same form: its `settlement`, `anchorPlaces` and each stage's `place` are
the new world's place ids (`yulca`, `jal-veesa`); each new placement is anchored `{place: <new-world place id>, rule,
need: <what the place must have here, as the player would call it on sight>}` (a placement inside a building's room adds `room: <the room's name as its door shows it>` beside `place`) with no `at` until the place is built,
and the place's build takes each `need` as a promise. Its people are `npc.<line>.<slug>` ids with their `persona`
marked `invented` until the place's people source holds them. A person placed at a place in a role its drafted people
have (its cook, its gang-master) is that place's person, one person: the place's people source gives the row of that
role `cast: <the placement's ref>` and the record's name (the skill `place-people`). Its use and read triggers are listed under `hooks`
(`{thing, hook: activate | read | open, setsFlag}`), the rows `thing_hook` gets when it is imported. Its conditions and
actions are the compiler's terms like any record's. A stage that moves when the player reaches a place (what they
plainly see there is then recorded, and the marker moves to it) has the successor `placeEntered: <new-world place id>`
(quest-write, rule 7a), its objective without a marker until then. `python3 -m tools.questform compile
<view.yaml>` compiles it as far as it can be before its places are built and prints every term it refuses; what only
the built places give (a placement's form row, a place's name) waits for them, and a term of a block owed
(blocks.md) is listed as owed. The paper player plays it directly (quest-playtest §2). It is imported and checked as a
whole set when its places are in the story database.

## 3. How the record becomes the game

`python3 -m tools.questform compile <quest id>` turns the record into its quest form; the
[quest-form](../../../docs/design/quest-form.md) table "Compiling a quest record" maps each record term to the form and
lists the terms it refuses (each outside the ceiling). The generic builder then makes the same shape of records for
every form ("How a form becomes records" there).

| Record field | In the form |
|---|---|
| `id`, `code`, `stages[].id`, `group` | the quest, its editor id `ARG_<code>`, its stage numbers, its kind (`main`, `faction`, `minor`) |
| `journalText`, `hidden`, `ending` | each stage's journal text, whether it shows, its ending |
| `objectives`, `objectiveText`, `target` | objectives with their words and targets, shown and completed at stages |
| `successors`, `failForward` | lines that set stages (a `topicHeardFrom` with its gates), and take, use, death and quest-stage triggers |
| `onEnter`, `endings[].world`, `endings[].rewards` | the stage's results |
| a `failForward` on a person's death to a failed ending | a who-must-live row with its window (`to` is the last stage that carries it); a death `failForward` to a live or completed stage only from a stage above that window, never on the same stage |
| `placements` | refs: existing, or placed by anchor, in a container or carried, with lock, owner, level and `at` |
| `topics` and the written lines (`story/data/quest_lines/<code>.json`) | lines in the record's order, with conditions, results, windows; a gist until written |
| `things[].name`, `text` for items that are not refs | `names`, `texts` |
| `actionPlan`, `actions`, `approaches`, `truth`, `facts`, `cast`, `conclusions`, `clues`, `shapeData`, `playerStart`, `learns`, `information`, `terms`, `centrepiece`, `review` | design only: read by `brief.py` and `quest-review`; not built |

## 4. Journal rules

Journal text follows `story/design/text/style-guide.md` § `journal`: first person, past tense for what happened,
the one step now owed worded as quest-write §3 rule 10 and §3a say; full names and place names as the game shows them (a person by the name their
base carries, with the role beside it at first mention). One entry per stage (`journal`), written as `journalText`
in the record, this step only, two to four sentences. An ending's entry may sum up the quest. A failure has its own
flat entry with its consequence. Directions are landmark prose in the entry beside the objective's target.

## Rules that make it consistent by construction

- **Truth before trail.** Every clue is a trace a truth event left; no truth event the player needs is left without clues.
- **Nobody knows what they could not know.** Knowledge comes from truth events the person took part in or was told of.
- **People come from the registry.** Race, sex, role and home are the `npc` row's; voice is the `stance` row's. A record
  that needs a different value marks it `invented` and adds it to the `npc` or `stance` row; it never silently differs.
- **Motives cite the sheets.** Each `wants`, `fears` and hidden reason cites a culture-sheet or registry entry, or is flagged `invented`.
- **The world is built from the record.** Every placed person and thing is a `placements` row; dialogue names a thing only by its id here.
- **Player knowledge is computed** from `playerStart` and each earlier stage's `learns`.
- **New facts flow up, not sideways.** A writer who needs a fact asks; it is added here and the briefs are rebuilt.
