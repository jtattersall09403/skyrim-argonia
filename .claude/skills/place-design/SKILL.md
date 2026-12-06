---
name: place-design
description: Design a settlement as a place in a game before its rooms are made or dressed - what each building is for to the player, who works it and when it is open, where each function sits for a walker, its quarters, what a player sees first inside each way in, signs and locks - written as one table of every building, sized to the kind of place (all of it for a city, a page for a town, a paragraph for a camp). Use after the baseline is laid and before adaptation, rooms and dressing, and again whenever buildings, households or trades of a drafted place change.
---

# The design of a settlement

Step 3a of the place path ([place-system](../place-system/SKILL.md)). Before: the baseline laid on our ground
(`place-site`), so every building of the source can be looked at where it stands. After: the adaptation carries the
design out (`place-adapt`), then rooms, streets, people and dressing build to it.

A place of ours is a place in a game, not a model of a real town: a player needs a reason to go everywhere it lets
them go. The design says, for every building, what it is to the player. A city's design is made by the lead
itself; a town's or a village's by the place's agent, read by the lead before rooms are made. Agents gather the
numbers and build to it.

## How much design

The plan's grade of the source (`place-plan`, Choose the source) and the kind of place size the work:

| Kind | Design |
|---|---|
| City | All of this page |
| Town | The table of buildings, the functions' spread, the first view inside each way in |
| Village, hut camp | A paragraph in the place's notes: what each building holds, which one draws the player in |
| Camp, ruin, wreck | A line: what rewards going in, and where |

Whatever its size, the design is written in the place's own folder as `newworld/places/<place>/design.md`, in the
owner's writing rules, and the Atlas shows it on the place's page (`tools/newworld/map_page.py`). It says what the
place is to a player and is kept current as built: where the build and the design differ, the section concerned
says so, and a last section, "Designed and not yet built", lists what is owed. A place's stories and quests are not
part of it.

A source graded good needs the design only to check that its buildings already earn their doors; a poor one is
re-planned building by building here.

## The yardsticks

Measured from Skyrim (183 buildings in 11 settlements) and six Morrowind towns; the worked example is
[Helstrom's design](../../../newworld/places/helstrom/design.md).

- **A settlement is mostly not homes.** Homes are about a fifth of a city's buildings and a third of a town's.
- **Most doors open by day.** About 60% of a Skyrim settlement can be walked into at any hour without a lock
  picked: inns, temples, halls, barracks, guild halls and shops. Homes are mostly shut by day; their people are out
  at work.
- **The spread in a city:** one inn per 18 buildings, one specialist shop per 6, one hall per 13, one barracks or
  jail per 14, a temple, some craft workplaces, a public oddity or two, a hideout or two. Morrowind shares a hall
  among five to eight people who each sell or train something.
- **Every building earns its door.** Four homes in five hold something for the player: a quest, a skill book, a
  trainer, a merchant, a locked chest, a way on. Almost nothing holds nothing.
- **Locks follow wealth and temper.** Homes Novice in a kind city to Expert in a hard one; shops Adept; inns, temples,
  halls and barracks none (`place-rooms`, the rule by wealth band).
- **Almost no plan is used twice** in a city; small houses share a few shells and differ by household (`place-rooms`).

## The design, in order

1. **Read what is there.** From the baseline: every building with a door, whether a room stands behind it, its size,
   its material, where it stands on the streets (`look <place> planview`, `units <place>`, `look survey <place>
   --all`). From the record and the people source: every trade of the place's people, every household, every
   service and every quest's building.
2. **Quarters.** Divide the place into a few quarters with one character each (the working quarter, the heart, the
   old families, the waterside), so a player learns it as a few places and not as a list of doors.
3. **Functions where a walker needs them.** An inn and a guard inside the main way in; shops round the market or the
   heart; the poor and the secret at the edges; the seat of power at the far end of the main street.
4. **A building for every trade.** Every trade of the place's people gets a building to work in, staffed by day by
   people who already live here (`place-routines`, Indoors by kind of place). No person is added for a building;
   nobody is renamed.
5. **A room behind every door.** Every building has a door into a room of its own. A shell the streets do not need is
   removed; or it becomes what honestly needs no room (an open shed, a lean-to with its work in view); or it becomes
   a home, a store or a workshop of a named household.
6. **Households moved with care.** Before a household moves or splits, read the people's ties (`place-people`): no
   couple split, no head of a house or youngest child moved out alone, no tie invented to justify a move; and read
   every story and quest row that names where the person is found. A move that changes what a quest says follows
   the consistency ladder ([consistency](../../../docs/design/consistency.md)).
7. **The first view inside each way in.** Two or three steps past each threshold a player sees roofs, light, work and
   something to walk to: a lodge's banner, people at a trade, a lamp line leading on. Write it beside the way's
   storyboard (`place-streets`, A town's plan).
8. **Signs and locks.** Every shop and hall carries its sign and one thing of its trade at its door
   (`place-dressing`, Banners and signs); every lock follows the household's wealth and the place's temper. The
   design says whether the place names its streets on posts, from what it should feel like (an ordered city may; an
   organic one does not), and checks that every door a player is sent to shows its name on the local map.
9. **The table.** One row per building, the design's deliverable:

   | No. | Name on the door | What it is | Who works it | Open | Openings | What rewards going in |
   |---|---|---|---|---|---|---|

   Openings are the building's doors and windows, wall by wall, as the outside shows them; the room is built to
   agree. A dwelling with no window is judged: a kind that honestly has none (a mud dome, a root cave) is lit by
   fixtures; any other gets its windows.

   Count it against the yardsticks: the share of homes, of doors open by day, of buildings holding nothing. A
   difference from Skyrim is a choice the design names, with its reason.

## Carrying it out

The table is the brief for every later step: `place-adapt` removes or changes the shells, `place-rooms` gives each
building its room and name, `place-routines` sets who works where and the hours, `place-stock` fills what rewards
going in, `place-dressing` hangs the signs. Record the design in `draft.plan.indoors` (`place-plan`) and every
place record, person row or quest line it changes, in the same pass.
