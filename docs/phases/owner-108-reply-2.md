# Owner issue 108, second set of answers (2026-11-30): talk, evenings and faces

Three questions you asked on sentences of our report. Each answer below is text ready to post, answered from the files
and from measurement, never from what was intended. The lead fills in the last line of each. The notes after the three
answers are for the lead and the place agents, not for posting.

## 1. When do the people of a place get their general dialogue?

You asked whether a place's people get general dialogue once, when the place is finalised and put into the world, and
then get more when the quests they are in are built. Your reading is right as the plan, and not yet what happens. The
plan is that every person of a built place gets general lines (greetings, and answers about themselves, their work,
the place and the way to other spots), and that each quest adds its own lines for the same people later, when that
quest is written and built. The general lines come from a step called talk-write, which our tool starts by making one
brief for each person from the place record and their notes, and by one writing agent per person, using Morrowind's own
lines as the model. Nothing starts that step by itself: the finalise step you press does the record, the build, the
learning from your edits and the report, and does not begin talk. Today none of the six drafted places has any general
dialogue written or in the game's files, though the plugin is ready to turn written lines into game dialogue.

What is still missing, and what I am doing about it: (the lead fills this in)

## 2. Do everyone's evenings really go to the inn?

You were right: no. We took that rule from two small towns, Riverwood and Ivarstead, where about half the people
spend the evening in the inn, and it does not hold elsewhere. This time we measured every settlement in Skyrim that
has named adults (434 people in 43 places, from the base game and its official update) and also King of the Murkmire
(119 people in 5 places). For each person we read where their daily schedule puts them at 6:30, 7:30, 8:30, 9:30 and
10:30 in the evening on an ordinary day. In cities a fifth of people's evening time is at an inn, and a quarter of
the people are there at 9:30. In towns that have an inn it is two fifths, and four in ten people are there at 9:30.
In villages with an inn it is about a fifth of the people. Where a place has no inn, nobody is at one: about half are
at home, a quarter to a half are outdoors or on the road, and the rest are at work. On farms and in Orc strongholds
two thirds to nine tenths are at home. The new rule follows these numbers by kind of place, and a place with no inn
does not get one added for the evening. The measure cannot tell a fire from a bench or a market outdoors, it does not
read the conditions some schedules carry, and it skips the few schedules that name a day of the week.

What is still missing, and what I am doing about it: (the lead fills in)

## 3. When are the faces made, and is it when a place is finalised?

"The appearance bake" is the Creation Kit's face export. Skyrim needs it to draw each person's face: for every person
it writes two files, a head shape and a skin-tone picture, and the game draws the face from them. The Creation Kit is
on the play machine, the Windows machine we play on, so the bake runs there.

Until today it never ran. Nothing in our tools started it, and the people of the six drafted places were copies of a
few people from the source mods, under new record numbers, with no face files of their own. I measured what that
means: 138 of the 165 would have shown the dark or grey face, because the Black Marsh people they were copied from
have no face files either, and the rest wore a borrowed face. Helstrom's 110 people stood on four source people, so
thirty of them would have shared one face.

Now each face is made when the places are put into the game, with no hand step. When a place is built, every person
gets their own look from the tribe and region settings: the shape and horns of the head, the face shape, the scale
colour and markings, and the build. Every choice is one that Skyrim's own Argonians use, and no two people of a place
share a look. The places deploy then runs the Creation Kit's face export on the play machine for everyone whose face
is new or whose look changed, brings the faces back, and lays them into the game with the place. It refuses to put a
place into the game if anyone in it would have no face, or if two people of one place would share one, and it names
the person.

Finalising a place in the studio does not make faces; the next places deploy does, for the places it puts into the
game. The first bake of the 165 people runs at today's deploy.

## 3. When are the faces made, and is it when a place is finalised?

"The appearance bake" is the Creation Kit's face export, which Skyrim needs to make each person's face: for every
person it writes two files, a head shape and a skin-tone picture, and the game draws the face from them. It runs on
the play machine, the Windows machine that has the Creation Kit, from the finished plugin, and our plan says it takes
about an hour for all the faces we will need. No, it does not happen when a place is finalised and put into the
world: nothing in the place build, the finalise step or the deploy starts it, there is no command in our tools that
runs it, and it has never been run for the people of the six drafted places. What is built is only the first half,
the settings by tribe and region and the tool that works out each person's look, tested on the six places. The part
that makes a look into an actual person's record, and the part that runs the export, are planned and not built. Until
then those people are copies of the source places' people under new record numbers with no face files of their own,
and our own design notes say that is exactly what produces the dark or grey face against the body. How many of them
borrow a face from a templated source person and so look right was not measured.

What is still missing, and what I am doing about it: (the lead fills in)

---

# Notes for the lead and the place agents (not for posting)

## Answer 1: evidence and the gap

- The plan: `docs/phases/nw-06-build-slice-places.md` ("general (non-quest, non-faction) dialogue for all NPCs in all
  places built so far") and `nw-09-build-quest-places.md` ("backstories and general dialogue implemented (but quests
  not implemented yet)"); the quest lines come at nw-10 and nw-12 through `quest-write` step 3 (briefs, then
  `dialogue-write`). The step is row 13a of `place-system`, run by `talk-write`; `place-system`'s hand-over bar and
  the `place-drafter` agent file do not name it, and `tools/places/finalise.py` has the steps record, build, learn and
  report with no talk step (`grep talk` finds nothing in it).
- Who writes and from what: `python3 -m tools.argonia_world.talk_place briefs --place P` makes one brief a person
  from `newworld/sources/people/P.json`, the place record, region, culture, the story database and the place's echo
  window; one `dialogue-writer` agent a person writes `newworld/story/talk/<place>/<person>.tsv`.
- When it reaches the game: `Generate.cs` calls `Talk.Place` at the plugin seed (`plugin.sh seed`, with quest-build),
  which builds one INFO per person and topic into the running quest `ARG_Talk` of `Argonia.esp`, gated to the person's
  placed reference in `ArgoniaNWPlaces.esp`. A finalise's build deploys the place layer only; the lines reach the game
  at the next seed and deploy.
- The six places today (measured): `newworld/story/talk/` holds only `topics.json`, so no lines are written for any
  of them. `plugin/Argonia` holds the `ARG_Talk` quest and its silent voice and no dialogue topics, so none are in the
  plugin. Talkers (`talk_place talkers`): Helstrom 110 people and 4 quest people; Jal-Veesa 22 and 0; Reed-Sill Weir
  (outpost-m11-m63) 5 and 4; Ashgate Landing (outpost-m13-m65) 15 and 3; Teel-Fen Weir (outpost-m6-m66) 5 and 3;
  Karsh-Naal Camp (tribal-camp-m2-m68) 8 and 4. That is 165 people for talk-write and 18 quest people whose lines come
  from their quest records. Neither written nor built for all six.
- The gap: nothing makes talk happen at a place's finalise. Smallest change: a fifth step `talk` in
  `tools/places/finalise.py` after `learn`, which runs `talk_place briefs` for the people with no lines file and starts
  one `dialogue-writer` for each, as `learn` already starts its headless agent under a budget; and one line in
  `place-system`'s hand-over bar saying every person of the place has a lines file before the owner's first check. The
  game picks the lines up at the next seed with no change.

## Answer 2: what changed, and what each of the six places does in the evening today

- Changed: `docs/research/skyrim/town-life.md` section 10 (method, limits, table) and rule 27; the skill
  `place-routines` rule 8; `docs/research/skyrim/routines-and-locks.md` (the evenings row and the day text);
  `docs/owner-rulings.md` (the old line marked replaced, the new ruling added); the reader
  `tools/ArgoniaPlaces/Build/Evenings.cs` (verb `evenings`); `tools/places/draft/people.py` `evenings_at_inn(folk,
  kind)` with the shares by kind, called with the place's kind in `tools/places/draft/run.py`, and its test. The code
  moves only the inn share; the at-home share for a place with no inn is for the place agent to set by hand
  (`place-change`).
- Where people are at 21:00 today, from `people.jsonl` (guards left out), against the new rule:
  - Helstrom (a city, the Boatmen's Lodge inn): 96 adults; 45 are at the inn (47 per cent), 48 outdoors, 3 at home.
    The rule gives about 24 at the inn and about half at home: move about 21 from the inn to their homes.
  - Jal-Veesa (a town with no inn: its record has no inn or innkeeper; the public room is the levy's bunkhouse): 19
    adults, all outdoors. About 9 or 10 go home.
  - Reed-Sill Weir (a small outpost with no inn): 3 adults, all outdoors. Two go home.
  - Ashgate Landing (a landing with no inn): 15 adults, 13 outdoors and 2 at home. About 10 go home.
  - Teel-Fen Weir (a small outpost with no inn): 3 adults, all outdoors. Two go home.
  - Karsh-Naal Camp (a camp with no inn): 6 adults, all six in the cellar room at 21:00. A camp's people eat at its
    fire (`place-routines` rule 7), so about two of the six go to the fire outdoors.
- The measure's numbers are in `town-life.md` section 10, with the settlement-by-settlement shares; the program's
  output is not kept (nothing from the game is committed).

## Answer 3: evidence and how it is closed

- Measured over the seven built places (`python -m tools.places.faces plan` on the build before the look step): of
  165 people, 134 were copies of four Black Marsh.esm people (00FF4D, 02A1EE, 160E6A, 069B09) that have no baked
  face in the player's files, 2 of Skyrim.esm with none found, 2 drew from our own template ArgoniaNWPlaces.esp:00134D
  with none; 13 groups of people shared one source face (Helstrom 31, 31 and 30). Dee-kai
  (outpost-m11-m63.A18ZNRSB82MNW5N5XNFHP8324T): record female, people row male.
- Built: each person's own look (`tools/places/looks.py` `person_look`, measured race limits in
  `newworld/sources/looks/race_parts.json`), written into the record by `People.cs`; `tools/places/faces.py`
  (plan, copies of an unchanged source face, bake list, take, check); the `facegen` stage in
  `infra/gpu-box/records_jobs.ps1` and `.sh`; the check and bake wired into `infra/gpu-box/places_deploy.sh`.
  Design: `docs/design/appearances.md` sections 3 and 5; note `docs/phases/owner-108-faces-note.md`.
- Unproven until the deploy: the Creation Kit's `-ExportFaceGenData:<plugin>` argument form (in our research lists,
  never run by us). `records_jobs.sh facegen --one` is the one-person proof.
