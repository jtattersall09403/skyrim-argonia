---
name: place-design
description: Design a settlement as a place in a game before its rooms are made or dressed - what each building is for to the player, who works it and when it is open, where each function sits for a walker, its quarters, what a player sees first inside each way in, signs and locks, who runs it and how a player can tell - written as one table of every building, sized to the kind of place (all of it for a city, a page for a town, a paragraph for a camp). Use after the baseline is laid and before adaptation, rooms and dressing, and again whenever buildings, households or trades of a drafted place change.
---

# The design of a settlement

Step 3a of the place path ([place-system](../place-system/SKILL.md)). Before: the baseline laid on our ground
(`place-site`), so every building of the source can be looked at where it stands; for a kit-built place, its pieces in and the table
of its services made (`place-kit-intake`, The order). After: a carried place's adaptation carries the design out (`place-adapt`), then rooms, streets, people and dressing build to it.

A place of ours is a place in a game, not a model of a real town: a player needs a reason to go everywhere it lets
them go. The design says, for every building, what it is to the player. A city's design is made by the lead
itself; a town's or a village's by the place's agent, sent to the lead when written while the agent carries on. Agents gather the
numbers and build to it.

## How much design

The plan's grade of the source (`place-source`, Graded on look, site and buildings, apart) and the kind of place size the work (a kit-built place has no grade: its kind alone sizes it):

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

## What a minor place gives the player, for when it is found

Every place is planned on purpose to be of use and interest at the point a player finds it, never a pointless place.
For a minor place (a farm, a camp, a ruin, a waystation, a wreck) this is written first, as the design's section "Its
part in a playthrough", before its source is chosen or its rooms planned. The evidence is
[early-game-places](../../../docs/research/early-game-places.md), sections 4 and 5.

1. **When it is found.** Its danger band and derived bands (`place.jsonl` `danger_band_id`, `place_danger.jsonl`) and
   its distance from the early main quest places (the places main quests 1 to 6 send the player to, read from
   `newworld/story/quests/main/mn0[1-6].yaml`), measured from the records' world positions (70 units to the metre),
   and any main quest that routes past it (`sends` and `past` in the quests).
2. **Its role**, derived from the two in `place_role.jsonl` and shown on the Atlas: low band and near is **early help**; low band and far a **waypost**; high band and near
   an **early warning** (heard of or seen early, entered later, its danger plain from outside); high band and far a
   **later goal**. Write where the player is in the main quest on arrival, what they carry and lack.
3. **What it holds and gives**, chosen for that role: one sharp give the player needs then (a bed that is theirs, food,
   a sale for handwork, a one-step upgrade, a teaching fight at the band's foes, a reward waiting behind a danger), a
   person who points on, a hook, a reason to come back. Each give is a thing the player gets, a service used, or
   knowledge the player acts on; scenery is never listed as a give. A high point counts only as a job done: from it
   someone or something shows the player, so they can pick it out, the place a quest sends them to next, and it is
   built so that place is in plain sight from that spot. Its worth is its reward band's tier on the fixed
   scale (`newworld/sources/stock/scale.json`; floors in `docs/design/landmark-rewards.md`); nothing is levelled
   against the player ([0035](../../../docs/decisions/0035-nothing-is-levelled-against-the-player.md)), so a hard place
   near the start keeps its full band and its full reward.
4. **The form that is the wonder**: the design is built on the record's one thing and on the give marked sharp, by the rules of
   [places of wonder](../../../docs/design/places-of-wonder.md). The mass, the way in and the thing a player does there with his body
   are designed first; every room, custom and hook follows from them, and nothing in the design contradicts that page's hard facts
   or needs a second marvel. Where the design finds a better idea, the record is changed first ([place-research](../place-research/SKILL.md),
   "A minor place is a discovery") and `python3 -m tools.newworld.discovery check` run on it.
5. **Hooks only** for its minor local quests, until the owner asks for them to be written.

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
  trainer, a merchant, a locked chest, a way on. Almost nothing holds nothing (What each door gives, below).
- **Locks follow wealth and temper.** Homes Novice in a kind city to Expert in a hard one; shops Adept; inns, temples,
  halls and barracks none (`place-rooms`, the rule by wealth band).
- **Almost no plan is used twice** in a city; small houses share a few shells and differ by household (`place-rooms`).

## The design, in order

The designer's ledger ([rulings-ledger](../rulings-ledger/SKILL.md)) has the list's sections on people, on furnishing and on taking a kit city into the world
or minor places. The finished design is read against it row by row before any room is built.

1. **Read what is there.** From the baseline: every building with a door, whether a room stands behind it, its size,
   its material, where it stands on the streets (`look <place> planview`, `units <place>`, `look survey <place>
   --all`). From the record and the people source: every trade of the place's people, every household, every
   service and every quest's building.
2. **Quarters.** Divide the place into a few quarters with one character each (the working quarter, the heart, the
   old families, the waterside), so a player learns it as a few places and not as a list of doors.
3. **Functions where a walker needs them.** An inn and a guard inside the main way in; shops round the market or the
   heart; the poor and the secret at the edges; the seat of power at the far end of the main street.
4. **The cast.** Design who lives and works here, person by person, before any is placed. The record's number of
   people is an early estimate, never a figure to reach, and a plan written beside it is suspect: design from what is
   built, once every room has its use, its gives and its beds (What each door gives). The place is filled, always in
   this order, each class whole before the next is begun:
   1. **Who runs it and the state here first.** Make the call of who runs the place and write its two `the_state`
      entries (the two sections below, Who runs it and The state here), case by case from the records. The cast is
      not final until `python -m tools.places runner <place>` and `python -m tools.places state --check <place>` pass
      and every person they name is in it.
   2. **Who the story and the factions put here.** The people the quests and story lines stand here (each
      `placements` person row anchored at the place in `newworld/story/quests/`, and what the story database says
      of them), and the planned presence of every faction at the place (a company's headquarters, a guild's hall, a
      temple's priests), found by the thorough search (`tooling/plan_find.py` with the place's and the factions'
      names, the story database, the lore, the rulings), each in the building made for it. A kit-built place's list
      starts from the people its kit was briefed with (`place-kit-session`, The kit's row and its brief), each with the bed and spot built for
      them.
   3. **The services.** A kit-built place's services are what its kit built (`place-kit-intake`, What the kit built
      for its services): every service building, stall, pitch, moored boat and travel stop of that table is staffed.
      A carried place gives the services a place of its standing gives a player (`place-npcs`, A service-giver, step
      by step, and the kind's yardsticks above). Those spots staffed, go through every other building a player can
      enter and give it a use of its own (a trader, a trainer, a bed, a chest, a taught skill, a hook), fitted inside
      the room as it stands, from the city's table of what each building gives. A kit-built place takes no sign for
      it: people's talk and the services topic tell the player.
   4. **Guards and the other people play needs** (the watch by `place-law`; a ferryman, a gate keeper). Their
      number is Skyrim's measured one for a city of that size, counted again when the people below are written
      (`place-law`, How many guards).
   5. **Local and cultural colour**: people who give the place its own identity (a tribe's elder, a pilgrim, a
      street singer), each from the lore and culture of 4E 201, cited (`story/lore/`, the record's `people` note).
   6. **Plain householders** last: a city is filled, so they take the built beds nobody above needed, the beds a room gives the
      player (a let room, a guest's mat) apart. Never write the householders first and add the needed people after. Minor quests make them less plain later.
   Each person carries their class as `cast` on their people row (`quest`, `faction`, `service`, `guard`,
   `gameplay`, `colour`, `householder`), and each is given a built bed, spot and room by Built things first (below).
   Every person has a reason to be here, a home and a day's work or keep. Show the
   result as a table per quarter: rooms, built bed places, built work spots, people living and working there, beds
   added and for whom. The record's race shares are an approximate target: cast near them, never recast a person to
   hit one, and record why where the cast differs (`demographics.strays`). In a place smaller than a city, Skyrim's people for the
   kind (`python -m tools.places populations <place>`) is the most it holds. The cast is written as the people rows
   (`place-people`); then `python -m tools.places demographics recount <place>` sets the record's count and race
   split to it, and every sentence of the record, design and story lines that counts the people says the same
   ([consistency](../../../docs/design/consistency.md)).
5. **A building for every trade.** Every trade of the place's people gets a building to work in, staffed by day by
   people of the cast (step 4) (`place-npcs`, Indoors by kind of place); nobody is renamed.
   A city or town has armour, light and heavy, for sale at one building at least, beside its weapons, food, potions
   and spells (`place-stock`, Traders' lists). A name promises what a player finds: a place called a market has
   several sellers at its stalls, each stall dressed for what it sells; a hall, a smithy or an exchange holds the
   people and the goods its name says. Who sells, and what, is chosen by `place-stock`'s rule, among people the place
   already has, in the stalls and counters the building already shows. Every stall in the open is a row of the
   design (its keeper, her hours, what is on it), as Skyrim's market stalls are each a trader's; a stall no one
   keeps is not placed, never laid as a prop (`draft check`: `stalls.faults`).
6. **A room behind every door.** Every building has a door into a room of its own. A shell the streets do not need is
   removed; or it becomes what honestly needs no room (an open shed, a lean-to with its work in view); or it becomes
   a store, a workshop or a guest house of a named household.
7. **Households moved with care.** Before a household moves or splits, read the people's ties (`place-people`): no
   couple split, no head of a house or youngest child moved out alone, no tie invented to justify a move; and read
   every story and quest row that names where the person is found. A move that changes what a quest says follows
   the consistency ladder ([consistency](../../../docs/design/consistency.md)).
8. **The first view inside each way in.** Two or three steps past each threshold a player sees roofs, light, work and
   something to walk to: a lodge's banner, people at a trade, a lamp line leading on. Write it beside the way's
   storyboard (`place-streets`, A town's plan).
9. **Signs and locks.** Every shop and hall carries its sign and its trade's working thing at its door, whole and seated
   as the trade uses it (a log on its sawhorse, a drum before a singing house), in view from the street's approach
   (`place-signs`, Banners and signs, chooses the piece by looking at it whole), and a banner
   only where the table and the place's influences make the building its faction's: the faction that runs the place
   at its ways in, seat and civic buildings, another faction on its own hall (`place-signs`, Banners and signs,
   whose check reads this design); every lock follows the household's wealth and the place's temper. The
   design says whether the place names its streets on posts, from what it should feel like (an ordered city may; an
   organic one does not), and checks that every door a player is sent to shows its name on the local map.
10. **The table.** One row per room, the design's deliverable, is the programme's `rooms` (What each door gives);
   a room a faction, an office or a faith runs says so in its row (`whose`, `side`:
   [whose room it is](../../../docs/design/whose-room-it-is.md)), and what it gives the player fits that owner.
   `python -m tools.places serves <place> --table` prints it with each room's name, its people and when it is open.
   The design document says only what the rows cannot: the quarters, the spread, and each building's openings.

   Openings are the building's doors and windows, wall by wall, as the outside shows them; the room is built to
   agree. A dwelling with no window is judged: a kind that honestly has none (a mud dome, a root cave) is lit by
   fixtures; any other gets its windows.

   Count it against the yardsticks. A difference from Skyrim is a choice the design names, with its reason.

## What each door gives

A building is there for what a player can do in it. Before a room is built, furnished or cast, every room behind a
door from outside has its row in the `rooms` of the place's programme (`newworld/sources/programmes/<place>.json`,
[place-programme](../../../docs/design/place-programme.md)); every other step reads that row and none keeps a second
list. The row says two things: the room's `use`, and its `gives`.

1. **A give** is a thing the player gets, a service the player uses or knowledge the player acts on, of a kind in
   `newworld/sources/research/give_kinds.json`. A pleasant view, a trade to watch and a family at supper are none. It
   is written in plain words from the player's side ("Hixal teaches Lockpicking up to Journeyman"), with the record's
   give it is (`seq`), the person who gives it or the quest it belongs to.
2. **Start from few homes.** Of the rooms, a fifth in a city or a third in a town are homes and nothing more. A home
   too many takes another use, of a person or household the place already has and fitting the spots built in it: a
   maker's shop, a workshop, a merchant's locked store, an office with its ledger, beds let to strangers, a watch post,
   a reading room, a hideout. The use goes to someone already in the cast, and no two rooms in one street give the same thing.
3. **A home that stays a home** gets the thing its household would have: the chest its wealth locks, a book of its trade
   on the shelf where someone there has the skill, a teacher at home in the evening, a spare key, a thing somebody
   there knows and tells. One home in five may give nothing.
4. **Nothing new at a kit's door.** The kit's services come first, each in the spot made for it; a use added after
   that is fitted inside the room as it is, with no sign (`place-signs`), so the people's talk tells a player of it.
5. **Count it.** `python -m tools.places serves <place>` prints the shares, each fault and, with `--owed`, each give
   designed and not yet in the place: a chest or a book for `place-stock`, a service for `place-npcs`. The draft check
   fails a room with no row, a building that gives nothing and is no home, and in a city or town homes over a quarter
   (a town's two fifths), doors open by day under half, or empty homes over a fifth. Doors that open by day come from
   people who work where they live: a day moved indoors opens the house.

## Built things first

Everything a quest, a story line, a faction or a service needs of the place is given a thing the place already has
(the source carried, or the kit built) before anything new is placed: beds; service spots (stalls, pitches, counters,
stations, travel stops, moored boats); rooms; seats and idle spots; containers and chests; doors and markers. The
built things are given out in the cast's order, first class first (The cast, step 4): quest, story and faction
people; then services; then guards and the people play needs; then colour; plain householders last. Nothing new is
placed while a built thing of the kind is free or held by a later class; something new is placed only when no built
thing can serve, and the fact that needs it is written beside it. A built thing the kit or the source left as an empty envelope (a pitch, a market stall's frame, a cart
stand) that the cast needs is made up by hand from that kit's or source's own pieces, in `place-kit-structures`'
way, before any piece of another mod, and only once every finished thing of its kind is staffed (a spice stall is
built on a pitch from the kit's own awnings, trestles and baskets). The draft check
(`python -m tools.places built_first <place>`) fails a person with no class or one their row contradicts, a person in
an added bed while a built one is free or held by a later class, a building with more people asleep at once than beds,
and a cast not made from the rooms as they stand.

## Landmarks seen from afar

A place's landmarks are what a traveller sees of it before arriving: its namesake and its heart, read from the record
(`newworld/story/data/db/place.jsonl` `summary`, and the place's promises). Every living Hist of the place is one,
with each of its quest-state variants (sick, dead). So are a Xanmeer or council house, a gate or tower the record
names, the largest structure of a place that has no Hist, and a ship or barge moored at a landing. Mark each such row
in the place's exterior `refs.jsonl` by adding `visible_when_distant` to its `flags` (a thing we added: in its
`draft.add` row's own `flags`, so the add stage keeps it). It is the reference flag
Skyrim sets on its own landmarks. The build writes it to the reference, the parity check holds the plugin to it, the
studio's unit list shows it, and the LOD plan (skill `world-lod`) gives the reference its far levels. Mark only what
the approaches show, a handful a place, never clutter. A landmark inside a room fails the parity check.

## Who runs it, and how a player can tell

A place may belong to someone, and then a player can tell whose it is without being told: by its banners, its
guards and what they say, who its people are, what they say of their rulers, how a member greets a player of their
own faction or a rival's, and where the hooks of its work come from. Many places belong to no faction: a Naga camp
is its own, a village is its tribe's, and its feel is its people's culture, not a faction's marks. This section owns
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
how many, a hall and its rooms, a banner, hooks). The design's own text says nothing of it twice. Skyrim is the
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

1. **Banners**: the banner of the body that carries the place (`state`) and of each hall, where the banner rule
   hangs them; no body's banner on what it does not run (`place-signs`, Banners and signs; the `owners` check).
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
7. **Hooks**: a few of the place's hooks from its runners' people, for when its minor quests are written
   (`place-research`, Hooks of who runs it).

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
- hooks, for when its minor quests are written (place-research, Hooks of who runs it).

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
through their row (`place-plan`); the hooks go into the record's `present` note (`place-story`).
`python -m tools.places state --check <place>` fails a drafted place that is not hostile without both entries, or
with a person the people source does not give the trade and household it names.

## Carrying it out

The table is the brief for every later step: `place-adapt` removes or changes the shells, `place-rooms` gives each
building its room and name, `place-npcs` sets who works where and the hours, `place-stock` fills what rewards
going in, `place-signs` hangs the signs. Record the design in `draft.plan.indoors` (`place-plan`) and every
place record, person row or quest line it changes, in the same pass.
