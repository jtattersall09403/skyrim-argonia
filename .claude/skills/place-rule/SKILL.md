---
name: place-rule
description: Who runs a place and how a player can tell, and what the Xeech-Leel and the Toh-Reel-Ka are there - the call made case by case from the records (nobody, a people's own culture, one body or several by area, how strongly it shows), what each call means for banners, people, guards, talk, perks and hooks with the skill that delivers it, and the place's two the_state entries. Use while a place is designed, before its cast is written, and again when its runners, its watch or its part in the state changes.
---

# Who runs a place, and the state in it

Part of step 3a of the place path ([place-system](../place-system/SKILL.md)). Before: the place's record and its buildings' uses
([place-design](../place-design/SKILL.md)). After: the cast, whose first people are the ones these two calls give (`place-design`, step 4).

## Who runs it, and how a player can tell

A place may belong to someone, and then a player can tell whose it is without being told: by its banners, its
guards and what they say, who its people are, what they say of their rulers, how a member greets a player of their
own faction or a rival's, and where the hooks of its work come from. Many places belong to no faction: a Naga camp
is its own, a village is its tribe's, and its feel is its people's culture, not a faction's marks. This skill owns
the call; each skill below delivers what the call says follows.

**Read the records.** The runners are the record's influences (`place_influence`, written by `place-research`):
`governs` (who decides day to day, or `none`), `state` (whose banner the place carries), `guards` (whose people man
its watch), `hall` (a body's own building or quarter), `presence` (a body there that runs nothing). Read with them
the province plan's seats and branches (`story/design/quests/lines/province-plan.md`), each body's page in
`story/design/quests/lines/` and its lore (`story/lore/extrapolation/argonia-4e201-state.md` §1 for the
Xeech-Leel, §2.5 for the Toh-Reel-Ka, §10.2 for who has what). A body the lore or the province plan puts here that
the influences lack goes back to `place-research` first.

**Make the call, case by case.** Decide from those records whether anyone runs the place, who, and how strongly it
should show, and write it with its reason in `newworld/places/<place>/runner.json` (the format is in
`tools/places/runner.py`): `call` nobody, culture (a tribe or a people whose feel is their own way of life), one
body, or several by area; `how_strongly` none, light or full; `why`, from the records; and `shows`, each thing the
call means a player will meet (members and how many, guards who say whom they answer to, people who speak of it and
how many, a hall and its rooms, a banner, hooks). The place's design does not repeat it. Skyrim is the
measure of how much ([places-feel-owned](../../../docs/research/skyrim/places-feel-owned.md)): its cities and
towns show their ruler in all these ways, and below them it shows little or nothing:

| Kind | What Skyrim's of the kind show (measured over its nine holds) |
|---|---|
| City, a ruler's seat | the court in its hall (ruler, steward, housecarl, court wizard; their beds and chests owned by their roles); the ruler's banners, three in four inside the keep; guards in the ruling body's cuirass, shield and helmet whose lines turn on the guard's own side and where he stands; 6 to 11% of the town's lines speak of the ruler; the ruler's people give its errands and bounties; each faction hall with its own members, banners and small perks |
| Town | a headman or a ruler's small court; a few banners at the keep; guards only where a ruler sends them; 7 to 21% of lines speak of the ruler |
| Village, farm, mill, mine | no ruler's banner, almost no guard, 0 to 6% of lines about a ruler; ownership is the households' and the shop's |
| Camp, outpost, fort | whoever is there: a garrison's banners and gear at a fort, a camp's own people and whether they attack |

Where several bodies have a hand, the call says which shows where: a quarter or a hall each (a faction's seat in a
city's quarter, the ruler's at the seat of power). A body's people follow from its strength there, as Skyrim's
capitals and guild halls have them (the research page, "Members"): at a seat of a ruling body its heads and a few
senior and middle-ranking people who do its work; at a faction's seat its leader, senior members and trainers; at a
branch a head and a member or two; a presence, one or two or an agent under cover.

**What the call can mean**, each delivered by the skill that owns it:

1. **Banners** (`place-signs`, Banners and signs; the `owners` check).
2. **Its people**: the body's members and officers, in Black Marsh's own words for what they do (an elder of the
   council, an envoy to the tribes, a warden-captain), never an office of rolls and counts (`place-people`, Members
   of who runs it); where they work and sleep: the body's hall (`place-law`, Who runs it).
3. **Its guards**: whose they are, their faction and crime faction, their gear, and what they say: a guard says whom
   the watch answers to and speaks the place's own law (`place-law`; `place-stock`, the guards' issue;
   `talk-write`, the `_guard` pool).
4. **What people say of who runs it**: a spread of stances, each from the speaker's own faction, backstory, trade,
   wealth and lot, as in Morrowind and Skyrim; never one line dealt to all (`talk-write`, rule 10).
5. **How members treat the player**: a member greets a player of their own faction, a friend's or a rival's in a
   line conditioned on the player's membership, as Skyrim's guild members do at their own hall; guards and shops
   never turn on the player's faction (Skyrim: 0 of 437 guard lines) (`dialogue-write`, section 2).
6. **Members' perks**: small perks at the body's own hall (a bed, a chest, a trainer, a members' door), as Skyrim's
   guilds give; a city's services, streets and ordinary doors are never barred by faction, and a body nobody can join
   (the Xeech-Leel) gives none (`place-law`, Who runs it).
7. **Hooks** (Hooks of who runs it, below).

`python -m tools.places runner <place>` checks the call is recorded and that each thing it shows is there, and
nothing more; the `owners` check judges the banners. Both run in the draft check.

## The state here, and the Toh-Reel-Ka here

The Xeech-Leel rule the whole province and the Toh-Reel-Ka are their secret order, so every place whose people do
not attack a visitor (disposition friendly or wary) says what the two are there: two short entries of its research
record, `the_state` (FORMAT.md, The state), written by the place's drafter after the call above and before its
people are cast, with tiers and sources. "None here, because ..." is an entry, written down.

**First read how the province has it.** `python -m tools.places state --all` prints every place's two entries with
the people they name, and the tally of the party's jobs and the order's covers by place. Read it whole before
writing, so no job, cover or hook is repeated and the province adds up as the lore has it: the party thick at its
seat, at the forts and tolls the Archwardens man for it and at the ports where its customs are paid; thin in the
interior villages, where the tribes and their tree-minders govern; at arm's length in Gideon and Lilmoth, which pay its customs and refuse its wardens.

**The Xeech-Leel here.** From the lore's account of the party (`story/lore/extrapolation/argonia-4e201-state.md`
§1: its programme, its offices, what people call it and where it stands; §10.2: who has what) and this place's
own record (its people and tribe, its trade, how far it lies from Helstrom, its history with the An-Xileel, the
Empire and the Dunmer):

- its relation to the party: the seat, a working office, a fort or toll the Archwardens man, a port where its
  customs are paid, a city or tribe that deals with it, or nothing at all;
- what its people think of the party, a spread person by person (place-people gives each talker their stance);
- the local politics: who here wants more of the party, who less, and why;
- who if anyone is here for the party, and in what job, using only the offices the lore gives (a sitting elder of
  the council and its envoys at the seat, the Archwardens at forts, crossings and tolls, the customs at the ports,
  the licensed foreigner's papers at a port) or an office extrapolated from them, its tier marked; never an office
  of rolls and counts;
- how the place's people and its other factions treat them;
- its hooks (below).

**The Toh-Reel-Ka here.** From the lore (§2.5: handlers in quiet houses in the cities, local people who pass things
on without asking, members who wear no mark, the dreamers in the forts' cellars), the main quest's line
(`story/design/quests/lines/main-plot.md`, read whole) and the cast roster (`story/design/quests/36-cast-roster.md`):

- whether the order has anyone here, and each one's cover: a trade and a household that stand up as any other
  person's do in `place-people` and `place-npcs`;
- what a player who is not of the order meets: the cover only, nothing that gives the order away;
- what changes with the player's standing in the main quest (its stage and the player's rank): which lines open,
  which door or cache, which service; built by conditions on the lines as the game does it, `in_faction` and
  `rank_at_least` on the player and the stage conditions, and a gated place topic (dialogue-write, section 2); a
  standing that needs a block not yet proven is listed as owed;
- nothing here contradicts or comes before the main quest's own placements and reveals: check the quest records
  and `docs/design/consistency.md`; the order's people the main quest already places are named here as they are.

**Delivered from the entries.** Each person an entry names is cast in the people source with the trade and the
household the entry gives (`place-people`, Members of who runs it), works and sleeps where the entry says
(`place-npcs`), carries their stance into their lines (`talk-write`, rule 10) and enters the promise list
through their row (`place-plan`).
`python -m tools.places state --check <place>` fails a drafted place that is not hostile without both entries, or
with a person the people source does not give the trade and household it names.

## Hooks of who runs it

Where the call shows hooks, the `hooks` field of an entry says where a minor quest could later begin with the people who run the
place: one or two sentences of standing fact, naming the body, the office and its hall, what that office decides, gives out or takes, and
who comes before it. No trouble, scheme, quarrel, grievance or errand is made up for it, and no quest, stage or new tie to the main quest:
local stories are authored later, as quests, and `quest-write` (A new premise) starts some of them here. A hook promises nothing and
nothing is built for it.
