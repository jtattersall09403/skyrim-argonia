# Town character: how a place is given an identity and a life

A place of the new world is built custom from kits (decision 0043), or carried from a source place where the owner
allows it (0041). This is how it is also given a character: one idea, written first into the place's record, which every later layer answers to. The study
behind it is [living-towns](../research/skyrim/living-towns.md); it sits on the place skills (entered at
`place-system`), the quest skills (entered at `quest-system`) and `talk-write`, and adds no path of its own.
The people's numbers and days are [town-life](../research/skyrim/town-life.md) rules 28 to 38; the ways in, streets,
landmarks and signs along a street are the approaches design (`town-approaches.md`).

## The place's character is part of its record

Every fact has one home (`docs/design/consistency.md`). A place's character is held as notes of its research record
(`newworld/sources/research/places`), with the aspects in `newworld/sources/key.json`, so that the Atlas, the story
explorer, the talk briefs and the checks read it from the same place as every other note:

| Note | On | What it says | Written by |
|---|---|---|---|
| `idea` | place | the one idea, in a sentence the player could say after five minutes there | `place-plan`, step 1 |
| `conflict` | place | the quarrel inside the place and the named people on each side | `place-plan`, named once the people exist |
| `arrival` | place | the moment at a way in: two named people, the hours, the spot, what passes between them | `place-plan`, the same |
| `news` | person | what this person tells as local news, theirs alone there, one item a sentence | `place-people` |

Everything else a design of the place needs already has a home, and is read there, never written again:

| Part of a living place | Its home |
|---|---|
| who rules | `held_by`, the `present` note |
| the secret | the `present` note and the place's quests |
| the source's own character | `made.source_note` |
| the society, the trades, the odd ones | the people source: households, trades, `backstory` notes |
| ties across households | the people source's `relations` (friend, rival, owes, works for), each with a `relationships` note |
| a day and a night, opening hours | the people's routines (`people.jsonl`: stations, hours, beds) |
| services by size | `gives` |
| law and the edge | `place_law`, `place_danger`, the `dangers` note |
| the made place | the `look` note and the place files |
| sound and music | the region's soundscape and music (as built); point sounds are placed refs |
| what changes | the quest records and their states (`states.jsonl`) |
| who knows what | the talk holders (`tools/argonia_world/talk_place.py`), derived |
| scenes | a quest record of the one form (below) |

The ranked list of what would make a place more alive is work, not a fact of the world: it lives in the lane's
hand-work list until it is done.

## What each skill does with it

In the order of the place path; a layer that cannot say the idea says why in its own record.

1. **place-plan** writes `idea`, then `conflict` and `arrival`, and chooses the source with the idea in view: a source
   whose centre is the idea's centre (a Hist, a fire, a hall) is worth more.
2. **place-adapt** reads `made.source_note` and the idea, and swaps, keeps and adds by them.
3. **place-people** gives each person a place in the society: a household, a trade from the economy, ties across
   households in a town or city (friend, rival, owes, works for), each with a note saying why, and `news` to at least
   two people of a place of eight or more; then `place-plan` rewrites the conflict and the arrival to name them.
4. **place-npcs** builds the arrival moment: its two people stand at their spot at its hours, in sight of the way in.
5. **place-rooms** gives each household its own room, and **place-interiors** puts in it the one thing that is
   theirs (from their people row), and lays the point sounds and the lights.
6. **place-stock** sells what the place makes and keeps what each household's trade needs.
7. **place-story** builds each quest state.
8. **talk-write** quotes the idea and the conflict in every brief, gives each person's news to them alone (the
   `talk.news` topic), lets each person speak of their ties, and writes the arrival pair's lines so the quarrel is
   heard when the player speaks to either.
9. **place-check** runs `python -m tools.places character <id>`.

## What tools check, and what is judged by eye

`python -m tools.places character <id>` (code `tools/places/character.py`, tests
`tools/tests/test_places_character.py`), each floor first run over Skyrim's own settlements (`--skyrim`, 0 failures);
the consistency checker's draft family runs it on every drafted place ("the place's character falls short"):

- a drafted place's record holds its `idea`, `conflict` and `arrival` notes; in a city or town the conflict and the
  arrival each name at least one of its people;
- at least two people of a place of eight or more tell news;
- services by size: a city carries an inn, a general trader, a smith, an apothecary, a temple or Hist blessing and
  a trainer; a town of twenty or more an inn and a general trader;
- ties in a city or town: at least 0.2 a person, and at least 0.08 a person (and one) that are not kin.

Judged by eye, by the place agent, then by the owner: whether each layer says the idea, whether the arrival moment
reads, whether a house says who lives there, how the place sounds.

## Places not yet drafted

Of the 259 place records, 253 have no `idea`, `conflict` or `arrival` note, and no person outside the six drafted
places has a `news` note (there are no people outside them). None is filled now by rule: the idea is a judgement made
with the record and the source in view, and the conflict, the arrival and the news name people who exist only once
a place is drafted. Each is written at draft time, by `place-plan` and `place-people`; the check applies to a place
once it has a people source.

## Overheard talk, arrival events and town scenes

Skyrim's town life is heard as much as seen: hellos, two-person scenes and the arrival moment (living-towns,
sections 4 and 5). Our people are unvoiced, as Morrowind's were, so all of it is read. What makes that work in this
engine, all of it in hand:

- **Unvoiced lines are timed by Fuz Ro D-oh**, a required mod of the stack (`mods/dependencies.json`): a line with no
  voice file plays for a time that follows its length, so a scene's beats do not flash past.
- **Overheard lines are shown as subtitles** when the game's general subtitles are on; the play machine's
  `SkyrimPrefs.ini` turns them on with the dialogue subtitles (`infra/gpu-box/stack.ps1`), so a hello or a scene
  between two townsfolk is read at walking distance.
- **The quest form has the pieces**: the town scene's start (`start: {by: actor_dialogue}`, blocks.md "A town
  scene", station 36) and the `scene` lines with `play_scene` (station 29: one Scene of the quest, one phase a line,
  each line said by its speaker's alias). Both are built by the one builder and stand in the proving ground; both are
  proven in the engine when the owner walks those stations (`tools/questform/provingground/proven.json`).

**The form.** A place's scenes are data, `newworld/story/scenes/<place id>.yaml`, and each scene is one small quest
of the one form, made by `python3 -m tools.questform.scenes build` and built by `bash tools/ArgoniaPlugin/plugin.sh scenes` into a
plugin of their own, `ArgoniaScenes.esp`, which also holds the places' talk (talk-write's lines, in `ARG_PlaceTalk`) (their speakers are `ArgoniaNWPlaces.esp`'s people, so it loads after that
plugin), read back and compared with the forms to zero, started as Skyrim starts its town scenes: when the engine's Actor Dialogue event offers two of
the place's people who stand together idle, awake and in no scene, and they are the scene's two speakers, both within
1,024 units of the scene's spot (a marker of the quest at `near`, a placed ref of the place), in the hours both
their routines (`people.jsonl`) have them outdoors and awake, and the scene has not played in the last 24 hours. Its
start stage plays the scene, which stops the quest as it ends (its last line sets stage 20); each line is one
phase that ends when the line is said, so the scene lasts its lines' time and never holds anyone. Every stage is hidden: a scene is overheard, never a
journal entry. Its speakers are the place's own placed people, so nothing is added to the world but the marker. A
scene whose speakers' routines never have them both outdoors and awake at one hour could never play: `scenes check`
names it and the build leaves it out until its pair or a routine changes. A scene is four to six lines between two
people taking turns, and
cites what it says: the place's `arrival`, `conflict` or `idea` note, or a person's `news` or `relationships` note.
`python3 -m tools.questform.scenes check` and the questform gate hold the rules; each built form passes the form's
rules.

**How many.** Every drafted place has an arrival scene at the way in a new player uses first, and one at each other
way in that a city's record names (Helstrom: the landing and the South Gate). A city has about as many town scenes as
Skyrim's smallest city (47) and a town of twenty or more as Skyrim's smallest town (14) (living-towns, section 4).
Town scenes are between people who are outdoors near each other at the same hours, the spot at the first speaker's
work spot; the arrival pair is given a stop at the spot for the hours the `arrival` note names (`place-npcs`),
placed by eye.
The lines are written by dialogue-writers from a brief of the pair, their notes and the cited row, for a listener who
knows only the place, and each scene passes the listener test before it is built (dialogue-write, section 6;
`scenes check` fails a scene whose lines changed since they were heard).

A seat of power is seen deciding, so a hall where elders sit has **hearings** (kind `hearing`, its room as `space`):
two people of the city put a quarrel over a thing, a debt, a stall or a right to an elder, who decides it, four to six
lines; it is never a quest. Each is heard once in a game, one at a time and days apart, its parties brought to the
hall for it alone; its outcome is something the player can touch (a valuable in the winner's locked chest, a grudge
the loser speaks of), told after by the hall's guard, by each party in their own way and by the town as rumour
(blocks.md "A hearing in a hall"). It cites the record row it says: a person's news or relationships.

## Planned, with costs (not started: each needs a new block)

1. **Work for coin** at a place's trade: a generic favour block (a station, an hour, a pay), as Skyrim's
   `FavorJobs...` quests; one to two lane-days once.
2. **Notes and books** that tell local stories: book records built from text files and placed by place-interiors;
   one lane-day once, an hour a place.
3. **Going indoors in rain**: a package kind with a weather condition in `People.cs`; half a lane-day.
4. **Greetings by the player's race**: a `GetIsRace` condition on the talk builder's greetings; half a lane-day, then
   talk-write writes the second greeting where the `idea` says the place treats outsiders differently.
