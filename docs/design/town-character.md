# Town character: how a place is given an identity and a life

A place of the new world is its source carried whole and adapted by hand (decision 0041). This is how it is also
given a character: one idea, written first as the place's bible, which every later layer answers to. The study
behind it is [living-towns](../research/skyrim/living-towns.md); it sits on the place skills (entered at
`place-system`), the quest skills (entered at `quest-system`) and `talk-write`, and adds no path of its own.
The people's numbers and days are [town-life](../research/skyrim/town-life.md) rules 28 to 38; the ways in, streets,
landmarks and signs along a street are the approaches design (`town-approaches.md`).

## The place bible

`newworld/places/<id>/bible.md`, written by the place agent in `place-plan` straight after the record is read, before
the promise list and before the source is chosen; rewritten narrowly when the record, a quest or the owner changes
what the place is. It is the brief for every later layer. One page for a camp, two or three for a city.

**The bible holds only what the record lacks.** The place record (its notes, gives, people and quests) is the truth
for every fact (`docs/design/consistency.md`: every fact has one home). The bible is not a seventh copy of it: it holds
the design the record has no column for (the one idea, the conflict's sides, the arrival moment, the news and its
tellers, the memorable people, each layer's answer, the ranked list) and cites the record for every fact it leans on.
A run of seven words taken from the place's notes is a restated fact and fails both `tools.places bible` and the
consistency checker's draft family ("the place's bible restates its record"); the news items are exempt, being each
teller's brief. Each section cites the record (`place_note:<id>/<aspect>`, `place_give:<id>/<seq>`), the lore (`story/lore/...`), a person's note
(`person_note:<person id>`) or a quest record (`newworld/story/quests/...`), or says that it is our extrapolation
(decision 0032).

```markdown
# <Name>: the place bible

## The one idea
One sentence the player could say after five minutes. Everything below says it or plays against it.

## Who rules, and how it shows
The holder (`place.held_by`), where they sit, who serves them, what the player sees of their rule.

## The conflict
The quarrel inside the place, its two sides, and the named people on each.

## The secret
What is under the place that the player can find: a quest, a hidden thing, a person's lie.

## The first five minutes
Where the player arrives (every way in: road, water, the rootworm, the travel power), what he sees first, and the
moment that greets him: two named people at a set hour and spot, and what passes between them.

## The people as a society
Households, the rich end and the poor end, the trades the economy note gives, the outsiders, the odd ones, the one or
two people who stick in the mind, and the ties across households (friend, rival, owes, works for).

## A day and a night
What is visibly done where, by hour: work at the stations, the market's hours, meals, the evening gathering, the night
watch, what is quiet at night.

## What people talk about
The news of the place, each item with its one teller: about each other, the ruler, the conflict, outsiders and the
player's race, and what each points the player to.

## Things to do
Services by size, quests that start here and how each is found, jobs at the place's own trade.

## The made place
Architecture by class, wear and repair, gardens, animals, washing, food, tools of each trade, shrines and graves,
the one thing in each household's rooms that is theirs alone.

## Sound, music and light
The region's bed (as built), the place's music (as built), the point sounds by spot (Skyrim's kinds: water at
docks, weirs and falls, the inn's bed outside and in, embers; a forge or a market is heard from its people at work), the lights by hour and spot.

## Law and the edge
Which law it keeps (as built), what its guards say, the unsafe corner, what lurks outside, where the wild meets it.

## What changes
For each quest state of the place: who leaves, dies or arrives, what opens or closes, what people say after.

## The source's own character
What the source's maker built it round, what we keep because it says our idea, what we re-voice as ours (names,
banners, shrines), what we prune, what we add.

## To make it alive
The ranked list for this place: each item done now as data (with the commit), or hand work for the place agent (in
the order to do it), or planned with its cost and what it waits for.
```

## What each skill does with it

In the order of the place path; a layer that cannot say the idea says why in its own record.

1. **place-plan** writes the bible after reading the record, and chooses the source with the idea in view: a source
   whose centre is the idea's centre (a Hist, a fire, a hall) is worth more.
2. **place-adapt** reads "The source's own character" and swaps, keeps and adds by it.
3. **place-people** gives each person a place in the society: a household, a trade from the economy, and at least
   one tie across households for a person in three in a town or city (friend, rival, owes, works for), each with a
   note saying why; the one or two memorable people get the most.
4. **place-routines** builds "A day and a night" and the arrival moment: the two people of the first five minutes
   stand at their spot at the hours the bible gives, in sight of the way in.
5. **place-rooms** gives each household its own room, and **place-dressing** puts in it the one thing that is
   theirs (from their people row), the point sounds and the lights the bible's sense section names.
6. **place-stock** sells what the place makes and keeps what each household's trade needs.
7. **place-story** builds "What changes" with each quest state.
8. **talk-write** gives each news item to its one teller (the `talk.news` topic), lets each person speak of their
   ties, and writes the arrival pair's lines so the quarrel is heard when the player speaks to either.
9. **place-check** runs `python -m tools.places bible <id>`.

## What tools check, and what is judged by eye

`python -m tools.places bible <id>` (code `tools/places/bible.py`, tests `tools/tests/test_places_bible.py`), each
floor first run over Skyrim's own settlements (`--skyrim`, 0 failures):

- the bible exists, holds every section, and cites the record or lore at least three times;
- a city's or town's first five minutes name its own people; the talk section of a place of eight or more names at
  least two;
- services by size: a city carries an inn, a general trader, a smith, an apothecary, a temple or Hist blessing and
  a trainer; a town of twenty or more an inn and a general trader;
- ties in a city or town: at least 0.2 a person, and at least 0.08 a person (and one) that are not kin.

Judged by eye, by the place agent, then by the owner: whether each layer says the idea, whether the arrival moment
reads, whether a house says who lives there, how the place sounds.

## Overheard talk, arrival events and town scenes

Skyrim's town life is heard as much as seen: hellos, two-person scenes and the arrival moment (living-towns,
sections 4 and 5). Our people are unvoiced, as Morrowind's were, so all of it is read. What makes that work in this
engine, all of it in hand:

- **Unvoiced lines are timed by Fuz Ro D-oh**, a required mod of the stack (`mods/dependencies.json`): a line with no
  voice file plays for a time that follows its length, so a scene's beats do not flash past.
- **Overheard lines are shown as subtitles** when the game's general subtitles are on; the play machine's
  `SkyrimPrefs.ini` turns them on with the dialogue subtitles (`infra/gpu-box/stack.ps1`), so a hello or a scene
  between two townsfolk is read at walking distance.
- **The quest form already has every piece**: the `arrive` trigger box (a stage set when the player walks into the
  place), the `scene` lines and `play_scene` (one Scene of the quest, one phase a line, each line said by its
  speaker's alias), and a place's people as cast by reference (`docs/design/blocks.md`). No new block and no tool
  work: an arrival event or a town scene is a small quest record of the one form, its people cast from the place.

So the form is: for each city and town, one place quest whose `arrive` box at the busiest way in starts the bible's
arrival moment as a two-person scene of four to six lines (Skyrim's scenes average five beats), and two or three more
scenes between people the bible ties together, started by the same quest's stages at their meeting spots; villages
and camps get the arrival scene alone where the bible names one. The two people also stand where the bible says
(`place-routines`), so a player who comes another way still finds them and hears the quarrel in their talk.
Written by the quest skills (`quest-write` from the bible's arrival and ties; its review and paper playtest as for any
quest), at the place's finalise beside its talk. Cost: about half a lane-day of writing and review a scene set for a
town, a lane-day for a city; nothing for the builder.

## Planned, with costs (not started: each needs a new block)

1. **Work for coin** at a place's trade: a generic favour block (a station, an hour, a pay), as Skyrim's
   `FavorJobs...` quests; one to two lane-days once.
2. **Notes and books** that tell local stories: book records built from text files and placed by place-dressing;
   one lane-day once, an hour a place.
3. **Going indoors in rain**: a package kind with a weather condition in `People.cs`; half a lane-day.
4. **Greetings by the player's race**: a `GetIsRace` condition on the talk builder's greetings; half a lane-day, then
   talk-write writes the second greeting where the bible says the place treats outsiders differently.
