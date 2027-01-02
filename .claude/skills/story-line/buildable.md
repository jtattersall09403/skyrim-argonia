# Designing a quest that can be built

Read this whole before writing any outline. A quest of ours is a handful of stages moved by a few plain happenings,
and talk that depends on them. A story that is designed in those terms from the first line is built as written; a
story designed in scenes and then fitted to them is rebuilt. This page is the craft of the first kind: what the game
can know, what it can do, the shape that always works, the patterns that recur, and the sketch, the quest's stage
table in a form a tool checks, written with each full outline and passing `sketch` before any reader sees it.

Words of the quest form, glossed once:

- a **stage** is a numbered step of the quest with its journal entry; the quest only ever moves to a higher stage;
  an **ending** is a stage that completes or fails the quest;
- a **line** is something the player says to a person (a topic, an answer to a question, a greeting, or the one line
  a person speaks first) and what they say back;
- a **gate** is what must be true for a line to be offered; a **result** is what a stage does as it begins;
- a **trigger** moves a stage when something other than a line happens: a named thing taken, used or read, a named person
  dead, another quest's stage;
- an **objective** is the journal's instruction for a stage, with a **marker** on each person or thing it names;
- **who must live** names a person the quest cannot go on without: their death fails it, with a journal entry;
- **switching** a person or thing **on or off** makes it appear or vanish; it is only done **away** from the player:
  in another indoor place, across the line between indoors and outdoors, or far off outdoors; or behind a fade to black.

## 1. What the game can know

What moves a stage and what gates a line are the first two rows of the ceiling's table in
[quest-system](../quest-system/SKILL.md). Most quests need the plainest of them: a line picked, a thing taken, used or
read, a death, another quest's stage. An outline may use any other row, and the sketch states it by its nearest word (section 4, "What the
sketch has no word for").

**What it cannot know, and what stands in.**

- *That the player is somewhere*, anywhere he may happen to walk. A thing used there (a door, a stone, a body's satchel) or a person
  spoken to there; where neither fits, an arrival zone across the one way in.
- *That a thing was looked at.* A thing used or read there; or a person there who speaks.
- *That a theft, a killing or a trespass was seen.* Skyrim's own crime system answers it under the place's law; the
  quest knows only that the thing is held or the person dead. A thing nobody owns may have one guardian who sees it taken.
- *How many.* It cannot count. One named thing or one named death per stage; or a hand-in gated on holding several
  of a stock thing (three ash eggs); or a line gated on each named person dead.
- *That time passed, or the hour.* "Night" and "dusk" are words people say; no step waits, but for the hour given to prepare a defence.
- *That a spell was cast* anywhere, at anything. A spell of one school cast at one person as a test; or a line gated on that school's
  skill (Restoration 25 to ease a burnt hand).
- *That a fight was fled, or someone spared.* Who is still alive, and a line said to them, stands in.
- *That the player has met someone before.* A stage done at which they spoke stands in.
- *What happened in an order*, save things struck in the order that opens a door. Only what is held, who is dead and which stages are done.

## 2. What the game can do

A line does one thing: it moves the quest to a stage. **Everything else is done by a stage as it begins**, from the third row of the
ceiling's table in [quest-system](../quest-system/SKILL.md). The sketch's words for each are its results (section 4). Some have limits worth
knowing as the outline is written: a skill rises by 1 to 10; a regard runs from -4 to 4; a room given is an indoor place the game holds; ownership
of a container is what makes taking its contents no theft; a stage can move on at once to a higher one if the player already holds a named thing.

A person can be **placed** standing where they are needed, at a fixed level, hostile (they attack on sight) or not;
a thing on a surface, in a container or carried by a person; a container with a lock, a key and an owner; a door
locked or not; a body that the player finds and searches, which the sketch states as a container and the place's needs ask
for (`place-story`, Who sees what, says how it is made).

**What it cannot do, and the nearest it can.**

- *Move anyone, or the player.* A person who has gone ahead is a second placement of them, switched on away from
  the player; the first is switched off later, away from where the player then stands.
- *A walk, someone following, a timetable.* It has already happened and is found; a witness tells it; or
  it happens where the player is not. A scene is people standing and speaking in turn, and no more. The exceptions, for a
  person, a boat and a fade, are the row "A person who moves about" of the ceiling's table.
- *Fight someone who has been talked to, unless a line says so.* A person is placed hostile, or speaks. If they are to be fought
  after talking, the line that ends the talk turns them hostile, or the player starts the fight; either way the sketch marks the death
  `choice`.
- *Make a hostile person talk, sell, stand aside, or let anyone pass.* The band stays hostile; the one who speaks is
  someone else, placed apart and not of the band.
- *Change a price, build or burn anything in sight.* A gold check on a line is a
  price, and it is fixed; a burnt camp is a second set of things switched on far away, or behind a fade; a broken machine
  mended is the same (quest-write, rule 7c).
- *Do something only sometimes.* A stage's results always happen. Two outcomes are two stages.
- *Switch a group as one.* Eleven stakes, a ring of torches, a crowd: each is a reference of its own, each switched;
  or one thing that reads as the whole group (a row of stakes the place holds as one piece), named as a need of the
  place with the existing model it is built from.
- *Make a crime where nothing is owned.* Picking a lock or taking a thing is a crime only where it is owned: a
  container's owner is in the sketch; a door's crime comes from its place being owned, which is a need of the place
  (the mine's rooms owned by the mine's people). Write no warning of a crime the place does not make one, and
  remember that in an owned room everything without an owner of its own takes the room's owner: a thing meant to be
  nobody's stands in a room nobody owns.
- *Give what a person carries, or what lies in a chest.* A thing placed in the world is got by taking it; a stage
  can only give a thing nobody has placed (a letter written for the player, a second copy of its own).

## 3. The shape that always works

1. **The job is a line.** A quest waits at a hidden stage 0; the giver's line moves it to the first stage the player
   reads. A main quest started by the last one starts at its first stage.
2. **One working stage.** After the briefing the quest sits at one stage at which every way through is open at once.
   Each way ends in something the world holds: a thing in the player's pack, a person dead, a door open, or a stage
   of its own when it is the way that finishes the step. Two ways that must both be done are two things held or two
   deaths, never two stages.
3. **Number the stages in the order a player can meet them.** Stages only climb, so every in-between stage of the
   working step (the keeper let me in; the keeper sold it) sits below the stage its thing's take moves to; a take
   that could fire after the quest has passed it closes there and is lost.
4. **Every stage has a way out**, and every way through can be done by an able character and by a new one with a
   little gold.
5. **Every check has its own refusal**, said when it fails, and another way left open (a talked way, a bought way, a
   stolen way, a fight).
6. **Ending lines are tried in a stated order** where two could be true at once; the first that holds is said.
7. **Nobody the quest cannot go on without, unless named.** For every person: if they die at each stage, what moves
   the quest on? If nothing, they must live: name them, with a failed ending and its journal entry.
8. **A person stands in one place for the whole quest**, and speaks or is placed hostile, never both.
9. **One name for one thing.** Two people, two bodies, two jars of one name are one thing to the player. A thing
   given in place of a placed one is a stock thing, counted, and every gate checks the stock thing.
10. **Taken early, dead early.** For every named thing: if the player holds it before the stage that asks for it, the
    stage notices (a take moves on at once when held). For every named person: if they are dead before the stage
    that needs their death, a line at or before that stage gated on them dead moves it.
11. **Switched only by a line, a take or a use, and far away.** Never by a death or another quest's stage, and never
    in the cell where the player stands, except behind a fade to black.
12. **The journal says only what the player has just done.** A stage reached several ways has an entry true of
    each, or one stage for each way; the same for a player's own words: a prompt that states what someone told the
    player is gated on the stage at which they were told.
13. **Everything the outline says happens is in the sketch**: every line that is gated or moves the quest, the lines
    said after an ending (gated on the stage or the number the ending set), every gift and switch, and each fought
    creature as the place's own or as a person of ours (ours stand where the ground is walkable, so a water creature
    of ours is a need of the place: a shelf of ground or a navmesh over the water). Every choice and ending carries
    its outcome table (`.claude/skills/quest-write/principles/choices.md`): the outcome, what the player gains and
    loses in play, who pays and where, and the result that builds each row.
14. **A line's later quest is gated on the earlier quest's stage**, not on the rank it gave, and the line's file
    holds every earlier quest's sketch, so the walk plays them first. The offer is a line at hidden stage 0 gated
    `done <earlier quest> <ending>`, one per ending that changes what is said; a `when` trigger fires only as that
    stage is set while this quest runs, never for one done before.
15. **What `far` promises is a need of the place, in a number.** A place marked `far` is at least 18,000 units
    (about 260 metres) in a straight line from every place whose line or thing switches something in it. Say so in
    the needs of places in those words; a track's length or "out of sight" is not enough. Where the places are
    closer, make the switch from indoors instead.
16. **Every line is true for every player who can hear it.** A line said after an ending, or at a later stage, that
    speaks of a person is gated on them alive, with its twin for them dead; one that speaks of a way is gated on the
    stage or number that way set.
17. **Talk before the job carries the job's gates.** A line open at the hidden stage 0 is heard by every player:
    what it says must be true before the offer, or it carries the offer's gates (an earlier quest done).

## 4. The sketch

Each full outline carries its **sketch**: its stage table as the quest form will hold it, in a fenced block in the
story document, directly under the outline's own stage table. It is a small fixed text, not JSON, because a writer
can keep it beside the outline and change it with the outline, a reader can read it, and the tool reads it exactly
and names the story line of each fault. It holds the stages, objectives and their targets, the people and things by
name, the lines as gists with their gates and the stage each moves to, the triggers and who must live. It holds no
spots: the places are not built. Each reference stands in a named place, indoors or outdoors, and an outdoor place
marked `far` is out of sight of every other place, so that "away" can be judged.

Check it, and keep checking until it passes:

    python3 -m tools.questform sketch story/design/quests/lines/<line>.md --quest <id>   # while writing one quest
    python3 -m tools.questform sketch story/design/quests/lines/<line>.md                # the whole file, before readers

It reads every block of the file, builds each quest form as the quest writer's record will compile it, and runs the
form's rules, the design rules below, and the reach walk: every stage and ending reached by an able character and by
a new one with 1,000 gold, after each completed ending of the quests before it in the same file. Each fault is
printed as `<file>:<line>: <quest> <rule>: <what>` with a line saying what it means; the last line says `passes` or
how many faults. `--paths` prints the way found to each ending. What only the built place can show (exact spots,
the speaker's spot by the door, the names the game shows, the words) is listed as checked when built.

While writing a quest, check it alone with `--quest <id>`: the rules run over the whole file, and the walk covers that
quest only, from each state the quests before it can leave. Before the file goes to its readers, check the whole file.
Each quest's walk is kept (in `out/sketch-cache`) until its sketch, the sketch of a quest it waits on, or the checker
changes, so a quest unchanged since the last check is not walked again; `--no-cache` walks everything again. A quest's
walk has a time limit (180 seconds; `--time-limit <seconds>`): a walk that runs past it stops with a `reach-time`
fault naming the stages and endings it had not reached and how many states it searched. That is not a pass: make the
quest smaller, or give the walk longer.

**The statements**, one a line; words, "quoted text", commas between list items, `#` starts a comment:

| Statement | Says |
|---|---|
| `quest <id> main\|faction\|minor "<name>"` | the quest |
| `start game <stage>` / `start when <quest> <stage> at <stage>` / `start from <quest> at <stage>` | running from a new game (a hidden 0 for a job offered by a line); started when another quest reaches a stage; started by another quest's `start` result |
| `place <id> indoors\|outdoors [far] "<name>"` | a place; outdoor places are near one another unless `far` |
| `person <id> at <place> [level <n>] [hostile] [existing] [off] "<name>"` | a person or creature; `existing` for one the world already holds; `off` until a stage switches them on |
| `thing <id> at <place>\|in <container>\|on <person> [container] [locked <level> [key <thing>]] [owner <person or faction>] [holds <item> <n>, ...] [readable] [stock <item> [count <n>]] [off] "<name>"` | a thing; `stock` for a counted stock item (gold, lockpick, or one of ours given in several places) |
| `door <id> at <place> [locked <level> [key <thing>]] "<name>"` | a door |
| `marker <id> at <place> "<name>"` | a marker, which `map` shows on the map |
| `item <id> [readable] "<name>"` | a thing nobody places, which a stage gives |
| `stage <n> hidden` / `stage <n> [completed\|failed] "<journal>" [do <result>, ...]` | a stage, its entry and its results |
| `objective <n> at <stage>, ... "<words>" -> <target>, ...` | an objective shown at those stages, its markers; it is done when the quest moves on |
| `line <id> <speaker> [first\|greeting\|answer] at <stage>[-<stage>] [ask "<words>"] [if <gate>, ...] [-> <stage>] [else "<refusal>"] [asks <line>, ...] says "<gist>"` | a line: offered at those stages, gated, moving to a stage; `else` is said when its check fails; `asks` makes it a question whose answers are `answer` lines; `first` is the one person who speaks first |
| `take\|use\|death <id> from <stage> -> <stage> [until <stage>] [choice]` | a trigger, open from a stage; `choice` marks a killing as the player's |
| `when <quest> <stage> from <stage> -> <stage>` | another quest's stage moves this one |
| `must-live <person> fails <stage> [from <stage>] [to <stage>]` | who must live, and the failed ending their death sets |

Gates: `stage <quest> is <n>`, `stage <quest> >= <n>`, `done <quest> <n>`, `number <id> = <v>`, `number <id> >= <v>`,
`rank <faction> <n>`, `holds <thing or item> [<n>]`, `gold <n>`, `skill <skill> <n>`, `alive <person>`, `dead
<person>`, `regard <person> <n>`, `race <race>`, `sex <sex>`. Results: `give <thing> [<n>]`, `take <thing> [<n>]`,
`give-gold <n>`, `take-gold <n>`, `set <number> <v>`, `add <number> <v>`, `join <faction>`, `leave <faction>`,
`rank <faction> <n>`, `teach <spell form key> "<name>"`, `forget <spell form key>`, `enemy <faction form key>`,
`peace <faction form key>`, `perk <perk form key> "<name>"`, `unperk <perk form key>`, `map <marker>`,
`bounty <faction form key> <n>`, `home <interior cell form key>`, `skill-up <skill> <n>`,
`recipe <item> at <forge|cookpot|tanning|smelter> needs <item> <n> <item> <n> ...` (each need is an item and its
count, side by side, with no comma between them), `ingredient <ingredient form key>`,
`regard <person> <n>`, `on <ref>`, `off <ref>`, `lock <door>`, `unlock <door>`, `own <container>`, `message "<words>"`,
`start <quest> <stage>`, `stage <n>`. A form key whose plugin's name holds a space is quoted
(`home "0AA665:Black Marsh.esm"`).

**What the sketch has no word for.** An arrival, things struck in an order, a yield, a taking in a guardian's sight, a spell cast as a
test, a speaker turned hostile, a fade, a scene, a choice on a message box and the other rarer rows of the ceiling's table have no statement. The outline's table of step, skill
and ceiling block says the true one. The sketch puts the nearest statement in its place, so that the walk still runs, with a `#` comment that says
which block it stands for: a `use` of a thing at the spot for an arrival or an order, a `death ... choice` for a yield or a speaker turned
hostile, a `line` for a scene, a message's choice or a spell test, a stage with its switches in a `far` place for a fade. The quest writer's record carries the real one.

As the quest writer's record will, `sketch` adds three things for you: a take's stage moves on at once when the thing
is already held; a take, use or death that could fire after the step it stands for closes there; a job offered at a
hidden stage 0 is offered only while who must live are alive. It names everything else.

**The worked example** is main quest 14, "Breaking Into Blackrose", cut down to its vault
(`newworld/story/quests/main/mn14.yaml`): a thing in an owned chest behind a locked door, a talked way to walk in as a guest, a
bought way, the stolen way, a fight (kill the raj-kaal, loot his key), a player who already holds the thing when the job is offered,
and a patron who must live.

```sketch
quest EX01 main "Breaking Into Blackrose"
start game 0                  # the record itself starts as the quest before it ends

place room indoors "the Runners' Room"
place marsh outdoors far "the way from Blackrose"
place yard outdoors far "the prison yard"
place hall indoors "the raj-kaal's hall"

person never at room "Never-Writes-Twice"
person captain at marsh level 30 "Corvus Ulvius"
person wall at yard hostile level 26 "Blackguard Heir"
person rajkaal at hall level 36 "Okaz-Teel"
thing vaultkey on rajkaal "Warden's Vault Key"
door vault at hall locked expert key vaultkey "Door to the warden's vault"
thing chest at hall container owner rajkaal "Warden's Chest"
thing stone in chest "Seal-Stone of Blackrose"

stage 0 hidden
stage 10 "The thief's seal-stone is in the warden's vault at Blackrose Prison. The people who live there attack strangers, but their gate-captain stands outside."
stage 20 "I'm a guest in Blackrose Prison now. Corvus Ulvius told his people to leave me alone." do off wall
stage 22 "I paid Okaz-Teel 1,000 gold for the key to the warden's vault, and he says that the stone in there is mine." do take-gold 1000, unlock vault, own chest
stage 90 completed "I have the Seal-Stone of Blackrose, out of the warden's vault."
stage 95 failed "Never-Writes-Twice is dead. She was the only one who could read the old kings' signs."

objective 10 at 10 "Get into Blackrose Prison" -> captain, rajkaal, stone
objective 20 at 20, 22 "Take the seal-stone from the warden's vault" -> rajkaal, stone

line job never at 0 ask "Where is the first stone?" -> 10 says "in the warden's vault, and who lives there now"
line early never at 0 ask "I already have the stone from Blackrose." if holds stone -> 90 says "she turns it over, and laughs"
line what never at 10-22 ask "What is a seal-stone?" says "the gate it opens"
line talk captain at 10 ask "Let me in." if skill Speech 75 -> 20 else "Nobody walks in on a few nice words." says "he shouts up to the walls"
line buy rajkaal at 10-20 ask "Sell me what is in the vault." if gold 1000 -> 22 else "A thousand, or nothing." says "he takes the gold"

take stone from 10 -> 90
must-live never fails 95
```

## 5. The patterns

Each is a whole quest that passes `sketch`; copy its shape.

**A break-in for a thing** is the worked example: the thing placed in an owned, locked container; the key carried by
its owner; the talked way and the bought way are stages below the take's stage, and the bought one unlocks the door and gives
ownership of the container, so that the thing is still taken and is no theft; stolen, looted or bought, it is one take.

**A hunt**: learn, find, kill, report. The death moves the quest from the stage that gives the job; a kill made before
the job is answered at the offer, by a line gated on the beast dead.

```sketch
quest P02 minor "The Pen-Breaker"
start game 0

place village outdoors "Hatchwater"
place den outdoors far "the drowned pen"

person elder at village "Old Saxhleel"
person beast at den hostile level 6 "the pen-breaker"
thing tooth on beast "the pen-breaker's tooth"

stage 0 hidden
stage 10 "Old Saxhleel asked me to kill the beast that breaks the eel pens, at the drowned pen."
stage 30 "I killed the pen-breaker."
stage 90 completed "I told Old Saxhleel the pen-breaker is dead." do give-gold 80, skill-up Archery 1
stage 91 completed "I told Old Saxhleel I had already killed the pen-breaker." do give-gold 80
stage 95 failed "Old Saxhleel is dead. Nobody will pay for the pen-breaker now."

objective 10 at 10 "Kill the pen-breaker at the drowned pen" -> beast
objective 30 at 30 "Tell Old Saxhleel" -> elder

line job elder at 0 ask "Any work?" if alive beast -> 10 says "the beast at the pens"
line before elder at 0 ask "I killed a beast at the drowned pen." if dead beast -> 91 says "then it was the one"
line report elder at 30 ask "It is dead." -> 90 says "he pays"

death beast from 10 -> 30
must-live elder fails 95
```

**A choice between people**: each side is a line of its own, gated on that person alive, each moving to its own
stage; the giver hears the choice; a stored number keeps it for later quests.

```sketch
quest P03 minor "Two Claims on a Boat"
start game 0

place yard outdoors "the boat yard"
place hut indoors "the elder's hut"

person elder at hut "Elder Tsleeixth"
person sister at yard "Ei-Ja"
person brother at yard "Meer-Ra"

stage 0 hidden
stage 10 "Elder Tsleeixth asked me to hear the two who claim the boat and give it to one of them."
stage 41 "The boat is Ei-Ja's now."
stage 42 "The boat is Meer-Ra's now."
stage 91 completed "I told the elder Ei-Ja has the boat." do set p03.boat 1, give-gold 30, skill-up Speech 1
stage 92 completed "I told the elder Meer-Ra has the boat." do set p03.boat 2, give-gold 30, skill-up Sneak 1
stage 95 failed "Elder Tsleeixth is dead, and nobody else can settle the boat."

objective 10 at 10 "Give the boat to Ei-Ja or Meer-Ra" -> sister, brother
objective 40 at 41, 42 "Tell Elder Tsleeixth" -> elder

line job elder at 0 ask "Is there anything I can do?" -> 10 says "two claim one boat"
line hers sister at 10 ask "Why should it be yours?" says "her case"
line his brother at 10 ask "Why should it be yours?" says "his case"
line toher sister at 10 ask "The boat is yours." if alive sister -> 41 says "she takes it"
line tohim brother at 10 ask "The boat is yours." if alive brother -> 42 says "he takes it"
line lost1 brother at 10 ask "Ei-Ja is dead." if dead sister -> 42 says "then the boat is mine"
line lost2 sister at 10 ask "Meer-Ra is dead." if dead brother -> 41 says "then the boat is mine"
line tell1 elder at 41 ask "Ei-Ja has the boat." -> 91 says "so be it"
line tell2 elder at 42 ask "Meer-Ra has the boat." -> 92 says "so be it"
must-live elder fails 95
```

**A hand-in gated on what is held**: the thing is a stock thing, so several can be held and counted; the hand-in is
gated on holding enough and takes them.

```sketch
quest P04 minor "Three Eggs of Ash"
start game 0

place pool outdoors "the hatching pool"
place nest outdoors far "the ash nests"

person tender at pool "Hatch-Mother Wuja"
thing egg1 at nest stock ashegg "ash egg"
thing egg2 at nest stock ashegg "ash egg"
thing egg3 at nest stock ashegg "ash egg"
item ashegg "ash egg"

stage 0 hidden
stage 10 "Hatch-Mother Wuja wants three ash eggs from the ash nests."
stage 90 completed "I gave Hatch-Mother Wuja three ash eggs." do take ashegg 3, give-gold 60
stage 95 failed "Hatch-Mother Wuja is dead."

objective 10 at 10 "Bring three ash eggs to Hatch-Mother Wuja" -> tender, egg1, egg2, egg3

line job tender at 0 ask "Can I help?" -> 10 says "three eggs"
line hand tender at 10 ask "Here are three eggs." if holds ashegg 3 -> 90 says "she takes them"
must-live tender fails 95
```

**An aftermath found**: the earlier quest's ending, set by a line indoors, switches the aftermath on far away; the
later quest is started by that ending and finds what it left.

```sketch
quest P05A minor "The Raid Told"
start game 0

place inn indoors "the Salt Inn"
place camp outdoors far "the burnt camp"

person teller at inn "Ruuk"
thing wreckage at camp off "the camp's wreckage"
thing survivor at camp off "a burnt strongbox"

stage 0 hidden
stage 10 "Ruuk says a raid is coming to the river camp."
stage 90 completed "I told Ruuk I could not stop it. The camp burned." do on wreckage, on survivor, start P05B 10
stage 95 failed "Ruuk is dead."

objective 10 at 10 "Hear Ruuk out" -> teller

line job teller at 0 ask "News?" -> 10 says "a raid is coming"
line nothing teller at 10 ask "I cannot stop it." -> 90 says "then it burns tonight"
must-live teller fails 95
```

```sketch
quest P05B minor "What the Raid Left"
start from P05A at 10

place inn indoors "the Salt Inn"
place camp outdoors far "the burnt camp"

person teller at inn "Ruuk"
thing letter at camp readable "a raider's letter"

stage 10 "Ruuk asked me to look at what is left of the river camp."
stage 30 "I read a letter in the ashes of the river camp."
stage 90 completed "I told Ruuk what the letter said." do give-gold 40
stage 95 failed "Ruuk is dead."

objective 10 at 10 "Search the burnt camp" -> letter
objective 30 at 30 "Tell Ruuk" -> teller

line tell teller at 30 ask "The raiders wrote this." -> 90 says "he reads it"

use letter from 10 -> 30
must-live teller fails 95
```

**A person who has gone ahead**: a second placement of them, switched on far away by the line that sends the player;
the first placement is switched off when the player meets the second, far from the first.

```sketch
quest P06 minor "The Guide Who Went Ahead"
start game 0

place lodge indoors "the guides' lodge"
place ruin outdoors far "the white ruin"

person guide at lodge "Keema"
person guideahead at ruin off "Keema"

stage 0 hidden
stage 10 "Keema went ahead to wait for me at the white ruin." do on guideahead
stage 90 completed "I found Keema at the white ruin." do off guide, give-gold 20
stage 95 failed "Keema is dead."

objective 10 at 10 "Meet Keema at the white ruin" -> guideahead

line job guide at 0 ask "Will you guide me?" -> 10 says "meet me at the ruin"
line met guideahead at 10 ask "Here I am." -> 90 says "the way in"
must-live guideahead fails 95
```

**Evidence found and an answer given**: what the player finds is a thing taken from where somebody hid it, and its take moves the
stage; what they say of it is a question whose answers are lines, each moving to its own ending. This is the second half of main
quest 3, "A Cup of Sap" (`newworld/story/quests/main/mn03.yaml`).

```sketch
quest P07 main "A Cup of Sap"
start game 0

place fen outdoors "Hist-Deek Fen"
place hide indoors "the hollow crocodile"

person minder at fen "Heem-Jasa"
person taker at hide hostile level 4 "Unbound Sap-Taker"
thing note at hide readable "the sap-takers' note"
item cure "Potion of Cure Poison"

stage 0 hidden
stage 50 "Heem-Jasa showed me the scar on her young tree. Strangers drained it and sealed the scar with a grey paste. They sleep inside the hollow wooden crocodile."
stage 60 "I took a note from the wooden crocodile. Its crew seals every scar behind them."
stage 90 completed "I told Heem-Jasa the truth, that her tree may die. She thanked me for not lying, and will teach me alchemy." do regard minder 1, skill-up Alchemy 1
stage 91 completed "I told Heem-Jasa her tree will live. She gave me three potions, and will not teach me." do give cure 3
stage 95 failed "Heem-Jasa is dead. Nobody minds her young tree now."

objective 50 at 50 "Search the hollow crocodile" -> note
objective 60 at 60 "Tell Heem-Jasa what you found" -> minder

line job minder at 0 ask "What happened to your tree?" -> 50 says "the scar, the paste and the strangers"
line found minder at 60 ask "I have been inside the crocodile." asks truth, comfort says "will my tree live?"
line truth minder answer at 60 ask "It may die. I won't lie to you." -> 90 says "she thanks you for it"
line comfort minder answer at 60 ask "It will live." -> 91 says "she wants to believe it"

take note from 50 -> 60
must-live minder fails 95
```

**A fight that can be avoided**: the person speaks and is not hostile; a check or a price lets the player past; the
player may attack instead, and the death, marked the player's choice, moves the quest; a killing before the job is
answered at the offer.

```sketch
quest P08 minor "The Man on the Reed Bridge"
start game 0

place bridge outdoors "the reed bridge"
place town outdoors far "Lilyhall"

person giver at town "Sarel"
person bully at bridge level 8 "Cut-Tail"

stage 0 hidden
stage 10 "Sarel wants word taken across the reed bridge, and the man on it lets nobody over."
stage 30 "Cut-Tail let me over the bridge."
stage 40 "I killed Cut-Tail on the reed bridge."
stage 90 completed "I took Sarel's word across the bridge." do give-gold 50
stage 95 failed "Sarel is dead."

objective 10 at 10 "Get over the reed bridge" -> bully
objective 30 at 30, 40 "Tell Sarel the way is open" -> giver

line pass bully at 10 ask "Let me over." if skill Speech 30 -> 30 else "Pay or swim." says "he steps aside"
line pay bully at 10 ask "Let me over." if gold 50 -> 30 says "he takes the coin"
line done giver at 30-40 ask "The way is open." -> 90 says "she pays"
line job2 giver at 0 ask "Any work?" if alive bully -> 10 says "the bridge"
line already giver at 0 ask "The man on the reed bridge is dead." if dead bully -> 90 says "then the bridge is free, and she pays"

death bully from 10 -> 40 choice
must-live giver fails 95
```

**A place the record makes hostile, that the story must speak in**: the band stays hostile and moves nothing; the one
who speaks is placed apart, not of the band, at fixed low level; their death before they speak fails the quest
(who must live, until the stage their line sets).

```sketch
quest P09 minor "Word from the Raiders' Ford"
start game 0

place ford outdoors far "the raiders' ford"
place town outdoors "Stormhold's west gate"

person giver at town "Captain Neel"
person raider1 at ford hostile level 6 "a raider of the ford"
person raider2 at ford hostile level 6 "a raider of the ford"
person outcast at ford level 4 "Fen-Tooth, cast out of the band"
item map "Fen-Tooth's map of the ford"

stage 0 hidden
stage 10 "Captain Neel wants to know how many hold the ford. A man the band cast out camps at its edge."
stage 30 "Fen-Tooth gave me his map of the ford." do give map
stage 90 completed "I gave Captain Neel the map of the ford." do take map, give-gold 60
stage 95 failed "Fen-Tooth is dead, and the ford's numbers with him."
stage 96 failed "Captain Neel is dead."

objective 10 at 10 "Speak to Fen-Tooth at the raiders' ford" -> outcast
objective 30 at 30 "Bring the map to Captain Neel" -> giver

line job giver at 0 ask "Any work?" -> 10 says "the ford"
line maptalk outcast at 10 ask "Tell me about the band." -> 30 says "here is my map"
line hand giver at 30 ask "Here is the map." if holds map -> 90 says "good"
must-live outcast fails 95 to 10
must-live giver fails 96
```

## 6. If your outline says this, write that

**What the game can know.**

- "When the player enters the barn / reaches the ruin / finds the camp": a thing used there or a person spoken to
  there moves it; an arrival zone, where there is neither.
- "Counting three deaths", "once all the guards are dead": one stage per named death, or a line gated on each dead.
- "Seen or unseen", "if the theft is noticed": nothing, for an owned thing: Skyrim's crime system answers it, and the
  quest knows the thing is held. A thing that nobody owns, taken while its guardian sees it: `takenInSight`, which
  moves to its own stage.
- "Once the stone has left its stand", "the door was forced": the stone held, the door used.
- "If the player has met Teemal": a stage done at which Teemal spoke.
- "A journal note when the player takes the jar" that is not a stage: every journal entry is a stage; if the note
  must not close the working step, it is not written.
- "The kill is open from stage 0": open it from the stage that gives the job; answer an earlier kill with a line at
  the offer.
- A gate on a skill the game does not have (Mysticism, Mercantile, Marksman): a skill it has.

**What the game can do.**

- "He gives the player the charm when asked" (a line that gives, takes, sets a number, unlocks or switches): the line
  moves to a stage, and the stage does it. One stage per outcome.
- "He sells it for 150 gold or Speech 35" on the thing he carries: the stage gives ownership of where it lies, or
  the thing is taken from him; a person cannot hand over what is placed.
- "Told this, he draws": the line turns him hostile; the sketch has the death, marked `choice`.
- "The roost lets the bearer pass", "the warband stands aside": hostile people do not; the way past is round them,
  through them, or another speaker's line elsewhere.
- "A hostile camp's leader who also sells": two people, or one who is not hostile.
- "His price changes if the player is kind": two lines with two fixed prices, each gated.
- "Two corpses", "a body with the leaves on it": each body is a container that holds them (section 2), never a `person`.
- "A ward-stone used as the door's key": the key is a thing the player holds; the stone may be that thing.
- "Teemal is found hauling at the jetty afterwards": a second placement, switched on by a line away from the jetty.
- "If named, he is gone": a stage for named and a stage for not named, each with its own switches.
- "A lesson from the trainer as the reward": the stage raises the skill.
- "Eleven grave-stakes raised": eleven references, or one piece that reads as the row, a need of the place.
- "Picking that door is a crime": only if the place's rooms are owned; ask for it in the needs of places. "The
  bones are nobody's" in that owned room: they are the room's owner's; put them where nobody owns.
- "Afterwards she says he paid for the wood" when he may be dead: gate it on him alive, and give her a line for him
  dead.
- "The place's own crab, at level 12": a creature the world holds keeps its level; a fixed level is a creature of
  ours.

**The shape.**

- "Stages 30 and 50 in any order": one working stage; each way's result held, a death, or one stage for the way that
  finishes the step.
- "A failure if both Joxhi speakers die": one person per who-must-live row; or a third speaker whose line is open
  when both are dead.
- "Asheem-Lei speaks for Neeva-Tul if she is dead" (a stand-in): either name who must live, or give the stand-in
  their own line and their own journal entry naming them.
- "A thing on a ledge outside the room": everything the quest uses stands in the place it is used from.
- "A gate the place does not have": the outline's needs of places name it, and the place is built with it.
- "The away rule at the seat": a switch made by a line inside the seat may switch only what is outside it.
- "Forced markers on things the player was meant to discover": a marker is on what the objective names; name the
  place's speaker or a thing to use instead of the secret.
- "Journal entries that claim what the player may not have done": one stage per way, or an entry true of every way.
- "Things taken or people killed before the stage that expects them": a take moves on at once when held; a line
  gated on dead answers a death made early.
- "A dead end once she is dead": she must live, or another way is left open.
- "Go and see Sarel, she has work" when Sarel's offer needs others alive: the line that points to a job carries the
  offer's `alive` gates, so nobody sends the player to a job that can no longer be offered (`pointer-alive`).
- "A marker on the boatman" who may be killed: a person an objective points at must live, or their death moves the
  quest (a death, or a line gated on `dead`), or the objective also points at a thing to take (`marker-dead`).
- "Two hundred, you said", "Their bowman is coming" in the player's mouth: gate the prompt on the stage at which the
  player heard it, or word it so it needs nothing heard.
- "The two endings differ in what she says and how much she pays": two completed endings whose results differ only in
  words, a standing or gold are one ending; give each something the player can use, a thing, a spell, a recipe, a
  skill, a door opened (`outcome-words`).
- "She keeps the bracer at her hearth" when a stage only took it from the player: nobody holds it unless a placement
  of it is switched on there; say only what the game shows.

## 7. What `sketch` cannot see

Check these yourself once `sketch` passes; they stay the deliverability reader's to check, on the outline and its
sketch together:

- that each step of the outline is in the sketch, and each line of the sketch says what the outline says;
- that a journal entry is true of every way that reaches its stage, and names the person who truly spoke;
- that every place need is in the outline's table of needs, and that what it asks a place to hold can be built
  there (a ledge, a gate, a landing);
- that a hostile band cannot reach the person who speaks at its edge, and that a level is right for its place;
- that a stand-in person's lines, a choice's two sides and an ending's switches tell one story;
- that the player's own words state nothing they may not yet have been told;
- that every locked door between places has its ways past (key, pick, a line that unlocks it, another way round, or the puzzle that opens it, which may be the only one):
  the walk goes from place to place without doors;
- that a thing placed in a container is one the container could hold, and a thing the player is told to take is
  where they are told it is.
