---
name: dialogue-write
description: Write topic dialogue in Morrowind's voice, built as Skyrim topics, for one Argonia NPC of any race from a generated speaker brief, using matched Morrowind lines as the model. Use when authoring greetings, topic answers, quest lines or journal text for a person.
---

# Writing dialogue for one person

In the quest path ([quest-system](../quest-system/SKILL.md)) this comes after quest-write's briefs and the designed quest's paper playtest, and before text-review, the intent check (section 6) and quest-build. The written quest is not played on paper again.

The goal: lines that read as if they were Morrowind's, about our people
and places in the new world; the lines become records made by the generic builder. Bans are in `bans.yaml`, voice evidence in
`voices.md`, deliberate echoes in `echoes.yaml`.

## 1. The brief

The writer works only from a brief built from a record, never from a hand-written summary:

- **Quest topics and journal text:** `../quest-write/brief.py <quest id> OUT_DIR` builds one brief per person,
  one per quest person with no topic of their own (their "Who are you?" reply in `quest_people.json`) and one
  journal brief, from the quest record's rows.
- **A place's talk:** `python3 -m tools.argonia_world.talk_place brief --place <place id> --person <person id>
  --out BRIEF.md` (the talk-write skill), for a person of a drafted place of the new world.
- **Place topics** (the person's topics in the place record: the place, its work, people, danger,
  directions, rumours, their role): `python3 .claude/skills/dialogue-write/place_brief.py --person <npc id>
  --out BRIEF.md`. It reads only the story data (`story/data`, through `tools/argonia_world/db.py`): the person's `npc` row, the `stance` rows
  and the culture sheets they chain, the place's `fact` rows and people (`place_person`) and
  the `topic` rows, and says when the talk can happen (a hostile place's flips).

A brief holds: what the player can see (race, sex, look, outfit); what they cannot (role, services,
factions, wants, fears); the person's sheet (situation, attitude, cares, register; section 2); the voice card and the stance voice (chatter, contraction rate, address term, quirk,
never-mentions); the culture chain; the others the player may be sent to; the things lines may name, by id;
and per topic the intent or opinion, the facts it may state and hide, the speaker's knowledge, the links it
grants, and what the player already knows.

**Where the speaker stands.** Once the quest's people are placed in the built plugin, each quest brief carries the
speaker's **Surroundings** (`python3 -m tools.argonia_world.surroundings <ref or id>`, from the forms read back into
`out/questform-read`): the place, the ground underfoot, the water, the built things near by what they read as with
a direction and a word for how far, the doors, who stands near and whether they move, and what the game does not
do there (no tides, no seasons, no called weather, no fire without a fire object). Each fact is marked fixed or
moving. A line describes only what the sheet holds, says someone works at only what the sheet shows them doing, and
places a thing only by fixed things ("by the stone tower's door"), never by the speaker or anything marked moving
("next to us", "here beside me"): the speaker wanders with their routine.

The imported written lines (`dialogue_line` rows) are reference only and never models; the
facts (`fact`), topics (`topic`), glossary (`glossary_term`) and culture sheets are the source. Read them only
through the database (`python3 -m tools.argonia_world.db query "SELECT ..."`).

**One teller per fact in one place and stretch of play.** The player hears everyone in a window one after another:
a quest stage at its place (every quest topic live at that stage, every quest person whose stage window covers it,
the talkers of that place) or a place (all its talkers). `tools/argonia_world/echoes.py` builds the quest
windows from the data and `tools/argonia_world/talk_place.py` a place's, and every brief generator gives each fact of a window to one owner: the speaker of the first
topic that states it, in the order the player meets them (the quest record's topic order; quest people; talkers).
The brief's **Already said near you** lists who else speaks in the person's windows, what they answer and which
facts they own; a fact this person shares with an owner is listed under **Facts you leave to their owner** (in a
quest brief, under the topic as "Said by its owner near you"; in a talk brief, under **Facts you leave to their
holder**). The writer says what only this person would say (their work, their stake, what they saw), never tells
an owner's fact and never reuses a neighbour's wording. A person names the owner ("Wuleen-Sei keeps the count")
only where a player would otherwise be stuck, and never as the same closing other people use.

**A person answers only what they have something to say on.** Greetings and `self` are everyone's; any other topic
is answered by a person only when their work, stake or sight gives them something of their own on it. Everyone
else gives the place's shared answer: one short entry per topic in the place's `_place.tsv`, said by anyone of the
place who has none of their own. A quarrel is told from each side by the people in it, each from where they stand,
never three times the same way.

**Lines set up the action.** A quest brief lists what the player does at each topic's stages (the skill
uses); the lines give what the player needs to do it: who, where, when, what danger, what they will need
(a light for the dive, the guard's hours, the lock's owner), never how the designer expects it solved.

**The writer adds no facts.** A line that needs one not in the brief is not written: the writer asks for the
fact, the quest writer adds it to the record, and the brief is rebuilt.

## 2. Speaker and listener

**Who a person is.** Morrowind's people differ the way people do, not by devices. Every person of a place has a
sheet in the place's people source (`personality`, read through `tools/argonia_world/personality.py`); a person only a
quest places has it as their cast `persona`'s `personality`, the same keys (`personality check --quest <code>`). The brief
prints it:

- **situation:** what is going on with them here and now, true of the place, their trade, household and the quests'
  state. It colours their greeting and their own topics, as a greeting in Morrowind changes with what is happening
  to the person.
- **attitude:** to a stranger and, through the friend greeting, to someone they know: warm, civil, curt, hostile
  or grand. Most are civil and plain; some warm, some curt; a few hostile or grand.
- **cares:** what they know and care about through their trade, their people or their trouble; their own topics
  say it.
- **ties:** named others of the place (kin, a rival, a creditor, a friend, someone they would send you to or warn
  you off), true to the people source and households and known from both ends, so the place reads as people who know
  one another: where one speaks of another, the other's lines can answer it.
- **plan:** a plan or a complaint, where the place record gives one.
- **register:** plain, careful, brisk, arch, salesman or official. Most are plain. It sets where their replies sit
  inside each kind's length (brisk toward the short end, careful, official and arch toward the long).

No trait scales, no habits of speech, no pet subjects and no catchphrases: a person who steers talk back to one
subject or repeats a phrase reads as a gimmick, and Morrowind's people do neither (what recurs in their lines is
their trade's or their faction's own words). An idiom of a race is the race card's (`voices.md`), never one person's.
People of one place may give the place's own answer to a place topic in much the same terms where the one-teller
rule allows; the person shows in their greeting, their own topics and their attitude.

**Length by kind.** A reply's length follows its kind (`voices.md`, "Length by kind"), never a race average and
never squashed: a greeting is a short hello coloured by the person's situation and attitude, and their name and trade wait for `self`; a topic answer commonly 20 to 70 words; directions and rumours longer still.
A line says one thing clearly in full, readable sentences, with no two facts packed into one clause and no clipped
fragments. A long reply is several clear sentences, each under 150 characters (B30): the builder cuts a reply into
responses at sentence ends, packing whole sentences while a response stays within 120 characters, so each shows a
line or two on screen as Skyrim's do (docs/research/skyrim/dialogue-measures.md). Write the reply as plain
sentences; never break it into responses by hand. A term an outsider would not know ("the Owing", "root-herald",
"the city's runners") is explained in a clause the first time a speaker tells it to the player. Say a thing once; no tag by negation after it ("and no other way", B29).

**An answer is shown a response at a time.** The lengths above are an answer's total. The game shows it as
Skyrim does, one response at a time: write each response as its own row of the lines file (`<topic>\t<text>`,
rows of one topic in order), cut where a sentence ends so each reads whole. Skyrim's responses run 12 words at the
median (a player-chosen topic's 19, with three sentences; a greeting's 11) and rarely over 50 (2% reach 60): a
response is one to three sentences, about 12 to 20 words, and a Morrowind-size answer is two to four of them.

**A quest greeting that leads.** Where a quest's person takes the initiative, their greeting at that stage is
their opening: they know who the player is and say what they want, ending where the player's next prompt (already in
the record) answers them; it never introduces what that answer will say.

**Greetings.** Each person has two or three greetings for each standing, each its own row of `talk.greet-stranger`
or `talk.greet-friend`; the game picks one of a person's greetings at random each time, as Skyrim's are. A greeting
carries the person's situation, attitude or a tie, never their name and trade. The builder makes the rows of one topic one INFO with a response per row, and cuts a row
further at sentence ends to at most 150 characters (`QuestForm.Pieces`); a single sentence longer than that cannot
be cut, and `personality lengths` fails it.

Checks: `python3 -m tools.argonia_world.personality lengths --place P` flags a kind whose answers sit wholly under
Morrowind's and fails a sentence too long for one response; `python3 -m tools.argonia_world.personality gimmicks --place P` fails a two-word opening or closing in
two of a speaker's replies beyond the greetings, or a three-word phrase (not a name) in three. Two replies that open alike are varied by what the person
would lead with in each, never by a synonym. No check scores a
speaker on how recognisable they are from a few lines. The reader pass reads all of a place's talk in the order a
player meets it (and later several places together) and answers, with examples: does everyone sound the same, in
length, rhythm or way of answering? Does anyone read as a gimmick or a caricature?


The speaker and the player can each be any of the ten races. Use the speaker's voice card in `voices.md`
(contraction rate, sentence length, self-reference, address). Write listener variants where the line
changes:

- **Player race:** address terms and attitude follow the speaker's race and culture sheets (`voices.md`).
- **Player faction and rank:** same faction, greet by the rank's name written out and share members' knowledge; rival
  faction, colder and less on faction topics; otherwise the default.
- **Player crime here:** the person's crime greeting replaces the normal one.

## 3. Find agents

Every run finds its models first, a rewrite of one line included. The corpus
(`$ARGONIA_PRIVATE/dialogue/morrowind/morrowind-full.json`, never committed; `ARGONIA_PRIVATE` is
`/home/ubuntu/argonia-private`) is split by topic kind into `groups/` by `corpus_split.py` (run it once if the
folder is missing). The writer is started directly by the lane that orchestrates, never through a driver agent between them: only then can it
start agents. Spawn one `corpus-find` agent per group the brief's topics touch, in parallel, each given its
group file, the speaker (race, sex, role, chattiness, friendliness), its topics with their bands, and its report
path `$ARGONIA_PRIVATE/dialogue/morrowind/finds/<speaker ref6 or brief name>/<group>.txt`. The groups: greetings
(the speaker's race file) and refusals; trade and service; place and directions (with each route's shape from the
brief); rumours and advice; creatures and danger; quest arcs (offer, detail, directions, reminder, success,
failure); topics in general. Each returns up to four lines per topic and wording. Check every id and quote against
the corpus before using it, and name the ids each topic is modelled on in the return. A person's lines are not
taken without their finds. Never paste Morrowind lines into the repo. Skyrim's lines are a second corpus in the same group layout (`$ARGONIA_PRIVATE/dialogue/skyrim/groups/`, plus a
`scenes` group; each row one INFO with its responses as `[1] [2]`, the subtitle unit), made by `ArgoniaPlacesBuild
dialogue $ARGONIA_PRIVATE/dialogue/skyrim <Data>/Skyrim.esm <Data>/Update.esm <Data>/Dawnguard.esm
<Data>/HearthFires.esm <Data>/Dragonborn.esm` then `skyrim_split.py`; a find agent is given the Skyrim group file
beside the Morrowind one when a topic wants Skyrim's cut of a long answer or its barks. Never paste Skyrim lines into the repo.

## 4. Voice rules

- **A line tells; a question is a choice.** A speaker asks the player something ("What name?", "Did you see?", "Give
  me a reason", "Are you crossing?") only when the brief lists the reply topics. With none, the speaker says what
  they know or what they need, as a statement.
- **A line promises only what the brief's `sets` delivers.** "Here is", "take", "I will meet you there", "come back when I know you" are written only where the brief names the item given, the package, the place
  or the way to earn it.
- **A line that advances a stage never refuses.** When its fragment sets a stage or a flag the journal then relies
  on, every wording of the line agrees to what the fragment does.
- **A line is true wherever its window lets it be said.** The brief gives each line's place, first and last stage and
  conditions. Write nothing that is false at the window's far end, in the fallback's other cases (a "not now" line
  covers every reason the pass line failed), or once the clock moves ("four hours ago"). Once a quest has ended, no
  line offers or describes its task; only the greeting for that ending speaks of it.
- **The prompt is the player's sentence.** A full sentence the player would say with what the brief lists under "the
  player already knows", never a bare label ("the boat"; "Did you see who came to the tree?" is a prompt). The compiler
  adds a check's label; never write a threshold. A prompt that commits the player names the deal.
- **Every skill or gold check has its own refusal** in the speaker's voice, which names the kind of thing that would
  move them (a better tongue, a surer hand, coin, the thing itself in hand), never a number. No failing check stands
  alone on the honest way through: the low-skill player gets a lesser outcome that still moves on.
- **A talked route is an argument that settles the matter itself**, never a promise the player must then keep.
- **People by the name the game shows.** A person the player can meet is named as their base is named, with the role
  beside it once; pronouns follow the brief's sex for that person.
- **One speaker, one fact, per place.** The brief lists what the others in the same place and stage window say. Do
  not restate it; give this speaker's own fact or their view of it in one clause.
- **Wordings by regard.** The default wording is written for every line. A warm (regard 1 or more) and a cool (below
  0) wording are written only where the brief marks the line "after a regard change". All three wordings state the
  same facts and make the same commitment as the line's `sets`; only manner and length differ. Length follows
  warmth: cool is short, only warm is chatty.
- **Directions as Morrowind gives them.** Bethesda's givers place a thing by landmark and leg, not by length. A way
  is told by what the player will see as they walk it: where to leave, the road, path, shore or river and where it
  goes, each fork and which arm of its signpost to take, bridges and fords, streams and which way they run, buildings
  and ruins in sight and which side of the road or water they stand on, and the landmark that says you are there.
  A road, gate, path or way out is never a name alone: say how the player knows it where he stands, the side of
  the place it leaves from or the landmark beside it, and the signpost that marks it; inside a place, which side of
  the square a street or building stands and what it stands beside. A leg is one way: leave by one way out and follow
  it to what you reach, never a second road named by its compass point as a waypoint. A street's name is never the
  instruction: say what the player sees where he stands (what stands at its mouth, whether it climbs, what it runs
  toward, left or right at the junction he walks through), and give the name after, if at all; "up", "head" or
  "top" only where the slope is plain and uphill or downhill is said, with the side he turns to. A sign, road or
  street does nothing: the player takes the arm marked Teel-Fen Weir and walks the lane (B01). A thing the player
  cannot yet know (the rootworm) is a topic he can ask about, answered by the speaker. Never paces, steps or metres (B13). A compass word is a broad brushstroke: the whole of the directions only for
  something close ("the hide is west of the weir"); for a far place an opening ("it lies far to the north-west of
  here") followed by the proper way. Distance words are rare. A quest giver tells the brief's way leg by leg, and for
  a far place the boat, coach or rootworm and where to take it, beside the way on foot unless the brief gives the
  reason it is the travel way alone; the journal writes down what the line told. A minor place may be told as the
  town near it and "ask there". Never add a landmark the brief's walk lacks, change a heading, or skip a turn.
  Vary the shape across speakers and across a quest line: no two people and no two quests of a line built on one
  frame, and a phrase taken out is not replaced by one other phrase used everywhere. The shapes Morrowind and
  Skyrim use, measured over their direction lines (the corpus's `place-and-directions` groups, read there for the
  real lines; the examples here are our own wording of each shape):
  - A place set beside a known one by compass, no distance (the commonest): "Ald Velothi is north of Gnisis along the
    coast", "the camp lies southwest of Balmora, across the Odai".
  - Leg by leg, each ending at its landmark: "go out the north gate, follow the road until it forks, then take the
    path west over the bridge".
  - By what you pass, cross or turn at: "past the old tower, cross the stream, and you'll see it on the far bank".
  - By the means: "take the silt strider to Vivec, then walk east along the shore"; "a guild guide can send you".
  - By effort or ground: "there's no track; high ridges lie in the way", "go by day".
  - The landmark alone: "look for the great tree; you can't miss it", "you'll see the smoke first".
  - Near and far in plain words, rarely: "not far from the dock", "a long way south".
  - Halfway between two places, or "as the cliff racer flies".
  - A warning in place of a distance: "if you reach the sea, you've gone too far".
  - The hand-off: "ask in Seyda Neen; someone there will know", sometimes for a price.
  A speaker may hedge ("I think", "they say") as their personality would.
- **A refusal says what would change it** (B09): the skill, the thing to bring or the price.
- **Plain and explicit:** who did what and why, in plain clauses (B05); every quest line can be acted on.
- **British English** spelling and punctuation, no serial comma (B08); the style guide
  (`../../../story/design/text/style-guide.md`) and its culture registers bind every line.
- No text macros: Skyrim prints `[player]`, `[player race]` and the like as written. Address the player by a word the
  speaker would use; where the address changes with the player's race, write a variant line for that race (it is built
  as its own line, gated on the player's race).
- **A person's first line says who they are** in a clause and glosses each of our words (nushmeeko, the Hist, an
  Owing) the first time this player can meet it; the first person a new player meets also says where they are.
- **Only the names the player already has**: lines, prompts and journal call a person, group or place by the name
  the player has been given ("the cutters" until someone names them).
- **A line that points to a topic uses that topic's words** ("ask me who cut the tree" points to "Who cut the tree?").
- **A line places its speaker only as the player sees them**: no room, wall or building the placement lacks.
- **A line shared by several routes or endings** says only what is true of all of them; after an ending each person
  greets with their own view of it and its cost, never "I have nothing to add".
- **A choice is named before it is made.** The quest-giver says what each way would do and cost; a choice offered
  by a later person is named by the giver first, or players never find it. Each option is argued by the person it
  concerns, with a reason of their own, and each side says what the other side winning would cost.
- **An ending names who lost what.** Its last words and the greetings after it speak of the job as settled, say what
  it cost whom, and send the player back to whoever gave it.
- **Evidence the player must read** is pointed to by the journal and the objective, is short, and is handed on to
  the person it concerns; the turn of a quest never rests on an optional line.
- **A giver who only waits** has a greeting before the quest starts that states the hook unasked.
- **A thing that was there from the start may already be taken**: "it was left there", never "it still lies there".
- **The briefing is four short paragraphs at most**; the rest is told by the people on the spot.
- **One topic per speaker**: a line several people share is one topic each.

**A village's sick Hist.** A line that names a village's sick Hist (a hearing, rumour, talk or journal line) is a row in `story/data/sick-hist-lines.jsonl` with the stage it speaks from; that village's tree is in `story/data/sick-hist-schedule.jsonl` and built sick from that stage or earlier, and `python3 -m tools.places.sick_hist` passes.

## 5. Process

1. Read the brief, `voices.md` and the whole of `bans.yaml`.
2. Run the Find agents (section 3) and read their picks.
3. Before wording a topic, list its intent's Tells as items and lay them out over its responses (at most four, each
   under 150 characters): an item that does not fit goes to the topic the record gives it, or comes back as a fact
   request, never silently dropped. Then write each topic's wordings and the listener variants it needs, modelling
   shape and cadence on the picks. Parallel replies (a pick list, a trade's answers) are each worded on their own from
   the start, each a full sentence with its verb and the same items its intent gives, so that no later pass has to
   vary them. Give
   every act to a person: a roll, a hold, a town, a ship or a law never hears, wants, adds, knows or decides (B01);
   name who does it, or state the plain fact. A thing never means, shows, says, tells, suggests or proves something
   either (B24: "jars by a hide mean someone is keeping sap"): say who saw what and what they made of it, in full
   sentences ("I saw a stack of jars at the entrance of a concealed hide. It looked like someone might be keeping
   stolen sap in them."), never compressed into one clipped clause. Never butt a noun against a noun with the joining word left out, with any verb (B25: "the temple people pray at", "a wreck the fishers call cursed", "a Hist its people say is asleep"): choose the form the line needs and change it from line to line: the doer leads ("Cats climb that tree"); the fact on the noun ("a sleeping Hist", "sacred ground"); who says it leads ("According to the people who live there, the Hist around which the town is built is asleep"); a passive where the doer does not matter ("ground that is left untouched"); two sentences for two facts; who says it as the verb ("Each crew swears by its ship's figurehead"); a full relative with "that", "which", "where" or "through which", sparingly. "That" every time is one way, not the way. A speaker whose voice card is blunt or brisk (Nord, Orc, Redguard, Breton, Bosmer) may keep one short plain clause of at most six words in a reply, never the who-says kind.
4. Run `python3 .claude/skills/dialogue-write/lint.py LINES.txt --race <speaker race>` (required; exit 1 on
   any hit, 0 when clean; a `warn` hit such as B10 never fails the run); fix every hit or note why it stands, and
   justify each B10 warning against `story/design/province-vibe.md` §9 or reword it; then check each `review`
   ban by id.
5. Once the lines are in their file (quest_lines JSON, quest_people.json with each reply's `facts`, or loaded talk
   lines), run `python3 -m tools.argonia_world.echoes check` (exit 1 on any cluster): two different speakers of one
   window stating one fact id or sharing a run of seven words (four of them more than glue, numbers and compass
   points); one speaker saying such a run in two topics; two greetings opening with the same words. Reword the later
   line; a person's greeting opens in their own way, never a formula the settlement shares. A deliberate echo (a quest rumour two talkers tell so the
   player meets the hook) is named in `echoes.yaml` with its speakers and why.
6. Run `python3 -m tools.argonia_world.personality lengths --quest <quest id>` and `gimmicks --quest <quest id>`
   (or `--place P` for a place's talk) to zero; a reworded line goes through steps 4 and 5 again, and its Tells items
   are counted again.
7. Return the lines with the fact ids each states, and any fact requests.

## 6. The intent check

The paper playtest was played on the record with each topic's intent standing for its words, so the written lines
must deliver what the intent said. A reader who is not the writer (a `reader` agent, given the brief and the lines)
writes one row per topic: the topic, its intent, the facts the stage's information plan (`information.carriers`
with `line:<topic>`) needs the player to learn from it, delivered yes or no, and what is missing. Every "no" goes back
to the writer, who rewrites the line and runs steps 4 and 5 again; the check is done when every row says yes.
