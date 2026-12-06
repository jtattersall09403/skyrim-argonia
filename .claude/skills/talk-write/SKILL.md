---
name: talk-write
description: General dialogue for everyone in one drafted place of the new world - its talkers, one speaker brief each from the place's people source, the place record, its region and culture, the story database and the place's echo window, then their lines by dialogue-write. Use per place once place-people has given its people their identities.
---

# Talk for one place

**When.** A place's general lines are written as soon as its people (place-people) and their spots (place-routines)
are committed, so that no place stands silent while it waits on the owner; the finalise chain's `talk` step
(`tools/places/finalise.py`) makes the briefs (loop step 3) and starts one headless `dialogue-writer` per person
still without a lines file (loop step 4), at most eight at once; a writer that fails leaves its person without
lines and the others keep theirs; `python -m tools.places finalise <place> <save> --retalk` writes the rest. The
echoes and reader passes (steps 5 and 6) follow by hand over the written lines. Quest lines are the quest's
(`quest-write`, "The briefs").

`P` is a drafted place of the new world (`outpost-m6-m66`, Teel-Fen Weir). Its inputs are records alone: the
people source `newworld/sources/people/P.json` (place-people), the placement `newworld/places/P/people.jsonl`,
the exterior refs `newworld/places/P/spaces/exterior/refs.jsonl`, the quest spots `newworld/places/P/quests.jsonl`,
the quest records `newworld/story/quests/`, and the new world's database (`newworld/story/data`: place, place
notes, region, culture, gives, travel). `tools/argonia_world/talk_place.py` reads them; `talk_check` enforces the
rules it can.

**Who is covered.** Everyone the player can walk up to in the place: every living person of its people source, and
every quest person a quest places there. A quest person's lines come from the quest record (quest-write); a place
person who is also in a quest's cast says nothing in their own talk that the quest's lines contradict at any stage.

## The rules

1. **Directions are routes, told the Morrowind way.** `talk.directions` answers what a stranger would ask this
   person the way to: the place's head and those who serve (trade, beds, food), and the ways out. The brief gives each as a route from the place's way in (`approaches.json`): the fixed things passed
   in order, what the person is by or the room they keep to, the road or water a way out follows and where it leads
   (a far place no way leads to is left out). Its landmarks carry the names the place gives them: a building by the
   name its door shows, a station by the one who works it ("Okeeh's cooking fire"), a landmark of `approaches.json`
   by its name there. The writer tells each as a person would, in sentences of varied
   shape: a compass word only as a broad opening or for something close, never a sixteenth point, never paces,
   never "from here" (the speaker moves), never a list of everyone's bearing, and no landmark the brief lacks. Each
   leg is one way out followed to what it reaches; a street is pointed out by what the player sees where he stands
   (what stands at its mouth, whether it climbs, left or right at the junction), its name after, if at all; a sign or
   lane does nothing, the player takes or walks it (dialogue-write, "Directions"). A person
   gives directions only where they know a way of their own (the ferry from the ferryman); the place's shared answer
   gives the rest.
2. **Address follows standing.** Topic replies are said to a stranger: neutral or cool by temperament. Two
   greetings a person, `talk.greet-stranger` and `talk.greet-friend` (gated on GetRelationshipRank with the player,
   < 1 and >= 1, Skyrim's Hello way). At most two warm address terms in all of a person's lines, none to a stranger.
3. **Facts are the place's.** A line states only what the brief holds: the place record and notes, the person's
   own notes and ties, the named things near their spot, the gives, the quests. The writer adds no fact; a line that
   needs one goes back to the record (place-people, the place record or the quest record), and the brief is rebuilt.
4. **Names** (`story/design/quests/35-cast.md` §54, `86-never-reuse-names.md`) are place-people's; talk_check
   holds them: at most a third of a place Verb-the-Noun, an image (water, reed, root, stone...) once a place, no
   canon or never-reuse name for a nobody, nothing Nordic.
5. **One holder per fact; a topic only where there is something to say.** The place is one echo window: the player
   hears its people one after another. Each told note of the place has one holder, the person whose work, stake or
   sheet makes it theirs (`talk_place` assigns them, spread over the people); the others never tell it, and name the
   holder only where a player would otherwise be stuck. Greetings and `talk.self` are everyone's; `talk.place`,
   `talk.work` and `talk.directions` are written for a person only where they have something of their own to say.
   The rest of the place gives the **shared answer**: `newworld/story/talk/<place id>/_place.tsv`, one entry per
   topic (no greetings), plain and short, said by anyone of the place's town faction who has no entry of their own.
   A city's many people share **pools** as Skyrim's townsfolk do: `_<faction>.tsv` (`_guard`, `_household.<id>`, a
   faction of the place's `formids.json`), one entry per topic said by that faction's people who have none of their
   own; a pool member keeps their own greetings and `talk.self` and needs no sheet. A city gives its own lines to the
   people a player deals with or hears of (traders, services, quest people, holders of news, the heads), about a
   third, and pools the rest by quarter (household) and trade (the levy).
6. **Rumours are retold, never copied.** A quest anchored at the place that none of its people is cast in is carried
   as a rumour by at most two people, each from where they stand, in their own words, and never tells how the quest
   ends. A rumour line is the quest's: the writer puts it in its own file beside the lines (`<person>.rumours.tsv`), and
   it goes into the quest record's `rumours` rows (`place`, `person`, `text`; quest-write), never into the place's
   talk store. The build gates each to the quest's start window.
   A quest's ask-around topic (blocks.md "Ask around") is the quest's too: a newly drafted place within reach of a
   place a quest sends the player to gets the topic for the people the rule picks (`python3 -m
   tools.questform.askaround pick <record> <stage>`), written as that quest's lines, never into the place's talk store.
7. **Magic as the people know it.** The brief carries the culture's row of `newworld/sources/magic/magic.json`
   (what its people cast, sell and teach, its hostiles' magic) and the place's `communion` row. People speak of it
   as folk practice, never as a college: a tree is heard, a healer mends, the Naga spit sludge. Only foreigners say
   "school" or "Mysticism" (`story/lore/topics/magic-practice.md`). The minder alone tells the deed.
8. **The place's idea is the frame.** Every person's lines sit inside the record's `idea` and `conflict` notes
   (the brief quotes them). Each person's `news` notes are theirs alone, told under `talk.news` (menu "Local news")
   in their own voice, from what they saw or were told; news never starts a quest (that is a rumour, rule 6). A person
   speaks of their ties (friend, rival, debt) as their own notes say. A quarrel is told from each side by the people in
   it, each from where they stand, never three times the same way; the two people of the record's `arrival` note carry
   it in their greetings, so the player hears it from either.
9. **No shared formula.** No opening or closing phrase is used by more than two people of a place (the friend
   greeting most of all), and no "ask X" closing recurs across the place (`personality gimmicks` flags both).

**A village's sick Hist.** A line that names a village's sick Hist (a hearing, rumour, talk or journal line) is a row in `story/data/sick-hist-lines.jsonl` with the stage it speaks from; that village's tree is in `story/data/sick-hist-schedule.jsonl` and built sick from that stage or earlier, and `python3 -m tools.places.sick_hist` passes.

## The loop

1. **Talkers.** `python3 -m tools.argonia_world.talk_place talkers --place P`: every person with the facts they
   hold, and the quest people placed there.
2. **Names.** `python3 -m tools.argonia_world.talk_check --place P`: 0 problems; a name fault goes back to
   place-people.
3. **Briefs.** `python3 -m tools.argonia_world.personality check --place P` reads 0 faults first: every person
   has a sheet (place-people gives it). `python3 -m tools.argonia_world.talk_place briefs --place P
   --out out/talk/P` (one per person; `brief --person ID` for one). Each brief holds who the person is, their
   sheet (situation, attitude, cares, register) and their voice card, the place, the facts they
   hold and those they leave to a holder, where they stand, the directions they can give, the story here and their
   part in it, the place's idea and quarrel from its record, the news they tell (`talk.news`), the topics they answer
   (both greetings and `talk.self`; the place, their work and directions where they have their own to say; the news
   where they hold some; a rumour where they carry one, for the quest record), and **Already said near you**. The
   shared answer, `_place.tsv`, is written once by the lead writer of the place from the record, after the people.
4. **Lines.** `export ARGONIA_PRIVATE=/home/ubuntu/argonia-private` (the Morrowind corpus, for corpus-find). One
   `dialogue-writer` agent per person, in parallel (at most 20 at once), each given its brief and an output path
   (TSV `<topic>\t<text>`); each runs its own find step (dialogue-write section 3) and lint with `--race`.
5. **Echoes.** Within the place no two people share a fact, a seven-word run or a greeting's opening, and no one
   says a seven-word run in two topics: `python3 -m tools.argonia_world.echoes place --place P` reads 0 clusters;
   reword the later person's line.
6. **Lengths, gimmicks and reader.** `python3 -m tools.argonia_world.personality gimmicks --place P` reads 0
   faults, and `lengths --place P` flags no kind. Then one
   `reader` pass over all the place's lines in the order a player meets them (style guide, bans, personification B01
   and B24 and B25 (a noun butting against a noun, any verb) by name), asked: does everyone sound the same, in
   length, rhythm or way of answering? Does anyone read as a gimmick or a caricature? Does any line squash too much
   into too few words? Fix, and rerun steps 5 and 6.
7. **Build.** The lines are kept at `newworld/story/talk/<place id>/<person id>.tsv` (`<topic>\t<text>`, several lines
   of one topic are its responses in order; the topics and their menu prompts are `newworld/story/talk/topics.json`).
   `bash tools/ArgoniaPlugin/plugin.sh scenes` (`tools/ArgoniaPlugin/Talk.cs`, `Talk.Place`) turns them into one INFO
   per person and topic (a response per row, shown one at a time; a greeting's rows are alternatives, one Random
   INFO each) in the running quest `ARG_PlaceTalk` of `ArgoniaScenes.esp`, the plugin laid after
   `ArgoniaNWPlaces.esp` (the speakers are its people), gated GetIsReference to the person's placed ref
   (`actor:<person id>` of the place's `formids.json`); the shared answers of `_place.tsv` are gated GetInFaction to the
   place's town faction (`fact:town`) and laid after every person's own entry of the topic, so a person's own answer
   is said first; a pool (`_<faction>.tsv`) is gated GetInFaction to its faction and laid between the two; greetings go in one Hello topic by `GetRelationshipRank` (below
   1 stranger, 1 or more friend). A person with no placed ref, or a topic outside `topics.json`, stops the build, and
   the written plugin is read back against the store to zero differences. `ARG_PlaceTalk` is Start Game Enabled, so the
   build writes the plugin's SEQ file (`out/SEQ/ArgoniaScenes.seq`; without it a new game never loads the quest's
   dialogue, though the quest reads as running) and `ArgoniaPlugin talkreach` refuses talk the engine would not offer:
   a start-enabled quest with dialogue missing from the SEQ, a greeting outside a Misc-category Hello topic, a player
   topic no answer links to that starts no top-level branch, a speaker of no master. `ArgoniaPlugin talk --selftest`
   and `talkreach --selftest` prove both on fixtures. The places deploy builds and sends the plugin and its SEQ
   (`infra/gpu-box/places_deploy.sh`).
8. **Progress.** Each stage of a place's talk is marked `start` as it begins and `done` as it finishes, for the
   time-left dashboard, committed with it: `python3 tooling/work_status.py done talk:<place id>:<stage> --evidence "<commit or job>"`, the stages
   `sheets` (lines kept, done by itself once the place's folder is committed), `rewrite`, `built` (the scenes build
   read back at zero) and `seen` (an agent saw the lines spoken in the deployed game).
