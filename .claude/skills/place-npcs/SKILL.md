---
name: place-npcs
description: A person of a place, any person (a child, an elder at home, a guard, a beggar, a bandit, a trader, a quest person), made whole - the map of every part of one in order with the skill, tool and check that own it (who they are, the base, face and body, voice and the shared lines they speak, clothes and gear, what they carry and own, bed, day and spots, a service, talk, law, quest hooks), and the parts this skill owns itself: the actor base taken from the source with what is kept and dropped, one spot of their own on the source's furniture, beds and households, the day's packages and hours, each service-giver whole (a trader's vendor faction, hours, chest and list, a trainer, an innkeeper's rented bed, a travel operator), the shop's day, and the read-back of each. Open it first for any person made, judged or changed, and when a person reads wrong in the game.
---

# A person of a place

Step 7 of the place path ([place-system](../place-system/SKILL.md)), entered for every person of a place, whatever
their kind: a worker, a child, an elder at home, a guard, a beggar, a bandit, a quest person. A person is made in the
order below; each part is owned by one skill, and its check is the read-back that says it holds. This skill owns
parts 2 and 7 to 8 itself; the draft gives placeholder names until part 1 is done.

| # | Part | Skill and section | Tool | Check (read-back) |
|---|---|---|---|---|
| 1 | Who they are: household, trade, wealth band, name, backstory, sheet | `place-people`, steps 1 to 6 | the people source (`people.jsonl`) | `place-people` step 7; the build's `people` check (names) |
| 2 | The base: the source actor, what it keeps (looks, voice) and drops (factions, packages, AI, essential, protected, short name); hostile or calm | this skill, The base | `draft people`; the place build | the build's `people` check (`name_problems`: unkillable, another short name, a source faction) |
| 3 | Face and body | `place-people`, Face and body | `tools/places/looks.py`; the FaceGen bake | `faces` (`near_face`) |
| 4 | Voice and the shared lines they speak (barks) | `place-people`, Voice and the shared lines they speak | `tools/places/voices.py` | the draft check (voice shares); `check people` (no voice); questcheck's vanilla-talk (leaks) |
| 5 | Clothes and gear | `place-stock`, 4 (Materials) and 5 (People's possessions); a guard's issue | the stock source; the worn-mesh audit | `faces` (`same_dress`, `hidden_face`); `wornmesh` |
| 6 | What they carry and own | `place-stock`, 5 (People's possessions, Containers' contents) | the stock source | the build's `stock` check |
| 7 | Bed, day and spots | this skill, On the source's own furniture to A day of one's own | `draft people`; `tools.places.life` | `life check`; `draft check`; the build's `people` check |
| 8 | A service, if they give one; a shop's day | this skill, A service-giver whole, A shop that works | the place build's services | the build's `services` and `doors` checks; the walk opens each trade |
| 9 | Talk: greetings, their own lines, the Services answer | `talk-write`; `dialogue-write` | the talk plugin | `talk_check --place` |
| 10 | The law, for a guard or a person of the watch | `place-law` | `draft jail` | the build's `jail` check |
| 11 | A quest's use of them: speaking first, held, a scene, a death | `quest-write`; [blocks](../../../docs/design/blocks.md) | the quest form | the form check; the quest's walk |

A captive a quest holds at the place is the place's only as far as her cage: the cage door and its lock are rows of
the place's own files, never set only by a quest's override (docs/design/quests-on-a-world.md §4, A captive).

Every promise-list row shown by a `schedule` (a person at a stall, on a watch, asleep at an hour a quest sends
the player) is delivered here: the person's routine puts them there at that hour, and the row turns `built` naming
the person.

## The base: what comes from the source, what is dropped

Bases come from the source's own actors. Where the source's people are not the place's, name in
`draft.people_from` the sources whose actors are (`["bmv.helstrom"]` for Argonians). A source with no person to build
on takes Black Marsh's own. The build's `levelled` and `people` checks and `draft check` fail a person built on a
beast, a levelled character or a template that is no fitting base.

A place the record calls hostile (`place_danger` disposition `hostile`: a bandit camp, a raiders' or a cult's
ground) attacks the player as Skyrim's bandit camps do: every one of its people (its guards, its raiders, and the
camp's weaker members, each armed as who they are, the lowest tier) carries `"aggression": "aggressive"`, which the build writes as Skyrim's bandits are made
(EncBandit00Template): VeryAggressive and Foolhardy, no crime faction, no guard's factions, and in the place's town
faction, made Ally to itself as BanditFaction is; every other person of the place and every quest person the quest
form places there share it, so the band never turns on its own camp. Never a faction set against
the player: Skyrim's BanditFaction has no relation to the player at all, and a VeryAggressive actor attacks the
neutral; an Aggressive one attacks only enemies and leaves a stranger be, and a crime faction's member keeps the peace
with a player who owes it nothing. Only a captive, a quest person, stays calm; nobody of a hostile place is spoken to,
traded with or walked up to, and no walk checks talk there. The test `test_hostile_places` fails a hostile place whose
guards are not set, the `people` check fails a hostile person built otherwise, and `talk_check --place` fails a
person of the place who serves, greets or does not fight, and any talk check recorded there.

A person's base carries only its looks and voice from the source actor: the build gives every person our factions,
packages and scripts, their own AI data (no template's), and everyone not set `"aggressive"` is Unaggressive with no
aggro radius, as every resident and guard of Skyrim.esm is; a monster mod's soldier taken for a farmer stays calm.
The `people` check fails a person the record does not make hostile who is built otherwise, or who keeps a faction
of the mod their base came from. Nobody is essential or protected: the build drops the source base's flags and its
short name unless that ends the person's name, and the `people` check fails a person built unkillable or speaking
under another short name, so every death a quest reads can happen and every subtitle shows the person's own name.


### Spells people cast

A person whose trade the culture's `people_cast` names in `newworld/sources/magic/magic.json` (healers, guards,
grave-singers, wardens, pilots) carries those spells on their actor base, never levelled; a spell seller casts from
their own sheet. Hostile people get theirs by the SPID file, not here.

## On the source's own furniture

The carried place already holds its people's furniture: beds, the trader's counter, the fire and cook stand, racks,
idle and sit markers. Put each person there by hand, by trade and household: their `bed` on a carried bed, their
`work` stop on the source's own marker or furniture of that trade, a day spot where the source's people stood. A
marker or a piece of furniture seats one body (a bench two): two people kept at one room or one spot at the same hour
(at work, eating, visiting, a scene's pair) each have a spot of their own, never only the room (that sets them on its
door's arrival) and never two points within a body's width. Someone who visits a worker (a meal brought, a word at
the kneel) stands beside the worker's piece, a `pos` a metre or two off with a small radius or an idle marker of
their own, never on it; the life check's rule 41 fails each pair. A
person whose role the source has no furniture for gets it added beside the place's own (`place-adapt`). Look at
each spot (`look at <person>`): every stop, and the whole circle a wander stop's radius sweeps, stands on the walking
mesh over dry ground or a deck; only a trade worked in the water (a fisher at a weir) stands in it.

The place record's `arrival` note names the two people of the arrival moment, their spot in sight of a way in and
their hours. Give each of them a work or day stop there for those hours, a few metres apart, so the player who arrives
meets them and hears their quarrel on speaking to either (their lines are talk-write's).

## The ways between stops

The game walks a person between their stops by its own pathfinding on the walking mesh, preferring the place's paths
and walks. No found way may cross a house or tent: after every build `python -m tools.places houses_cut <place>`
names each the walking mesh runs through, and `--fix` closes it as the place's walking zones (cut whole when no one
walks into it, every opening but its door closed when someone does), applied by the next build; never fixed by moving
the stop. Where a person
must take one way to a stop (round the back of the tents, along the jetty), draw it: the stop's Draw the way here in
the People panel, taps along the way, Done (a stop's `route`); the build lays it as a marker chain the person walks
point by point before the stop, which `check people` reads back. A person has at most ten drawn ways. A round walked
all the while, a guard's, is a patrol (at least two points). A patrol stop walks its chain of outdoor points
whatever its own place names, so a post in a room (a door warden in a hall) is a `work` stop at its marker, never a
patrol; a patroller never stands still to speak a scene, and `scenes` names a scene whose speaker patrols as never
played. A stop is reached by walking at about 240 units a game minute, so a day whose stops lie far apart starts
each stop early enough to arrive before what it is for (a hearing, a stall's hours): the walk is measured, `python -m
tools.places reach <place> --from <home door> --to <work ref>`, its length over 240 the minutes it takes, and the hours
before the duty are spent on the way and waiting at it, taken from the meal or the home hour before. The draft check
walks every day (`life.day_walk_faults`): a service-giver's work, the assembly's sitting or a hearing reached more than
30 minutes late fails; any other late stop is a note. A day moved
for a long walk keeps the hours its town scenes need outdoors (`tools.questform.scenes check <place>`: none never).

## How complete people are

A place's people are as complete as King of the Murkmire's own places, by type of person and place, and no more:

- every named person with a role has a bed (their own, or a shared bunk of their faction), a sleep package and a
  work spot;
- ferrymen and hostiles have none;
- no crowds: the record's population, and no more than Skyrim's places of the kind hold
  ([town-life rule 28](../../../docs/research/skyrim/town-life.md): a camp or outpost 6 to 11, a farm or landing 1
  to 5, a village 4 to 9, a town 10 to 20, a city's residents 42 to 100). A larger record is cut to the kind's
  range, keeping every person a quest or story row names; a story reason to exceed it goes in
  `draft.plan.people.why`.

## Beds decide the people

1. Every promised service person works; residents fill the homes' remaining beds, then the open beds (a camp's tents
   and bedrolls), until the place holds its record's population, each with a routine. A place short of beds is given
   them (`place-adapt`, then `draft add` and `draft people`).
2. One household per house: a family headed by the working person who lives there, then a partner, then kin;
   never strangers together. A couple shares a double bed owned by their household's faction. A spare bed nobody
   sleeps in (a guest's mat a quest later gives the player) is owned by the person who keeps it: their people row's
   `owns_beds` names it, so it reads as owned until the quest hands it over.
3. An inn that rents a room keeps one bed unowned (`stations.rent_bed`); the innkeeper keeps the inn day and night
   and owns no bed.
4. Guards keep two 12-hour shifts on the streets and sleep in a barracks or their camp's beds, one to a bed, never in
   the inn. A guard whose camp bed the network does not reach sleeps in a home's free bed as its lodger.
   A guard's dress is its place's issue (place-stock, the scale's `guard_issue` row): every guard of a place wears
   and carries that place's kit, and the kit's pieces are those the worn-mesh audit passes.
5. A place with no watch sets `draft.guards` (0); a free bed the record promises is named in `draft.free_beds`.
6. Every person lives on one side of a gangway or boarding plank: a ship's people sleep, eat, work and wander
   aboard (its hold and decks), land people ashore; no routine stop and no wander radius reaches across the plank
   (the plank stays a way for the player). A person a story needs aboard at some hour is a ship's person; a quest
   that names them otherwise is brought into agreement (`docs/design/consistency.md`). Check every stop's space and
   point against the ship's deck and hold: `look <place> at <person>` per stop.
7. A house sleeps its people in beds, never bedrolls (rule 29); bedrolls belong to tents, camps, barracks, ships, a
   longhouse and a safe house. A bedroll outdoors lies in or against a tent, hut or lean-to, or near the camp's fire,
   never beside a Hist, shrine or altar (rule 30).
8. Meals are taken where a meal can be: at a table, a bench or the camp's fire, never at a bedroll inside a tent
   made only for sleeping; a camp's people eat at its fire.
9. People follow Skyrim's days (`docs/research/skyrim/town-life.md`); never bend a day to satisfy a check. The late
   day and the late evening go by the kind of place, and the `people` stage sets both (`people.days`):
   - By day a person with a trade (a work stop of their own: a room, a station, a weir, a stall; whatever their
     role says) is at their work stop (a trade with a room works in that room); a grown-up with no trade (no work
     stop, or only the town-wide wander spot) is in their own home's room or outdoors, split so the whole place's
     day lands on town-life section 7's "Day indoors" for its kind (a city 73%, a town 63%, a stronghold or camp 64%,
     a village or farm 40%): the work rooms count first, elders and children with a room of their own keep the
     homes (the people source's `age_band` old or child), and the other tradeless make up the rest. The stage
     prints the place's share indoors at 13:00 and 21:00 beside the measure.
     Nobody's day is spent at the inn.
   - A trade's hours are its building's: a `draft.add` row naming people in `work_for` (a net frame, a wheel, a
     vat, a counter, a council bench) takes `work_hours` [open, close] (a close of 24 is midnight), and each person
     it names works there for those hours, at that thing. A person named by several rows works each for its hours,
     in order, with their day stop between (an elder at the assembly's bench 9 to 12 and in her own hall 13 to 19).
     A home's thing to do (a loom, a mending bench, a child's toys) is a `work_for` row in the home with the hours
     its elder or child keeps there. A trade with no row of its own keeps 8 to 20 at its work stop.
   - The late evening (the last wander, from 20) goes first to the place's hearths for their guests, as Skyrim's
     inns take theirs (town-life section 10). The hearths are every room an innkeeper works in and the rooms
     place.json `draft.hearths` names (an eating house open late). The guests are the kind's share of the adults
     (`people.INN_GUESTS`: a city 15%, a town 26%, a village or anything smaller 50%), never more than each hearth
     takes: half of its seats and standing spots (idle markers), counted from its own pieces round its way in
     (`stages.venues`), less its own people. A Skyrim inn takes 2 to 9 residents at its busiest hour and is never
     half full. Guests are chosen by hash, people with a trade twice as likely, and each goes to the hearth nearest
     their home's door that has room, so a city with a hearth in the south and one in the north divides its evenings
     between them. Everyone else is at their own home, another household's home or outdoors by the kind's
     split (`people.EVENING_REST`; a city by Lilmoth's, where visiting is common). A place with no inn sends nobody
     to one, never gains one for this rule, and its people are at home (about two thirds) or outdoors
     (`people.EVENING_NO_VENUE`). The stage prints the guests beside the kind's share and the venue's room, and it
     and `draft check` fail a venue with more people at any hour than its seats and standing spots. A busier venue
     is made by giving it more seats (`place-dressing`), never by raising the share.
   - Home is the person's own room, or for a tent's or camp's sleeper their own bed. Outdoors is a spot of the place
     itself: the person's own outdoor work stop when it stands in the place's footprint (`radius_m` round the middle
     of its pieces), else one of its public outdoor spots (its stations standing outdoors and its map marker),
     spread over them by the person's hash; never a spot outside the footprint. The stage fails when a stop it
     writes stands outside the footprint or nearer a quest's hostile than the spacing rule, and prints how many
     people it set, kept as hand-set and left.
   - Each choice is a stable hash of the person's id, so a rerun gives the same people the same day. Guards keep
     their shifts and the innkeeper the inn. A routine set by hand stands: a studio or agent save that edits a person
     is kept over the stage, and a routine written straight into `people.jsonl` is marked `"routine_hand": true` on
     the person's row so the stage leaves it, all but its bedtime (below). Redo one place's days with
     `python -m tools.places draft people <place>`.
   The `people` stage sets every routine's work stop to the person's `work`; a role's spot is set with `draft.roles`
   `{<role>: {space, pos}}`.

## A day of one's own

Nobody lives the same day as everyone else ([town-life rules 31, 32 and 34](../../../docs/research/skyrim/town-life.md)).
The `people` stage, after the days above, runs `people.stagger` and `people.spread`; for committed places without a
stage run, `python -m tools.places.life apply <place>` does the same on `people.jsonl` alone.

- Each person rests from their own hour (21:00 to midnight, as Skyrim's towns sleep; children 20 or 21, elders 21
  or 22; a worker whose trade closes at midnight at midnight or 1) for their own length (6 to 9 hours), and eats
  breakfast (6 to 8) and dinner (18 to 20, before an early bed) at their own hours, all by a hash of their id.
  People sharing a bed share their hours. No more than a quarter of a place's sleepers lie down in any one hour
  (`people.rest_plan`): the sleepers with the fewest hours open to them (a hand-set day, a worker who must eat
  before opening) choose first, and each takes the hour nearest their own that has room. A hand-set day whose rest
  moves earlier sleeps longer, so its breakfast still falls from 6; a hand-held row the stage gives back whole is
  counted at the hour it keeps.
- Trade hours are the building's, never hashed (above): a worker sleeps at least six hours, eats the hour before
  opening and after closing, and lies down after closing; a keeper's day in a shop is A shop that works (below).
- A hand-set day (`routine_hand`, or a routine a studio or agent save holds) keeps its stops and places; only its
  rest moves, and only where every hour it spends away from home (a scene's spot, a bench, another room) stays
  where it was: the hours at home beside the rest give way. A keeper's outdoor work stop inside shop hours moves
  into the shop.
- A place's town and arrival scenes (`newworld/story/scenes/<place>.yaml`) play only in the hours both speakers'
  routines have them awake within reach of the scene's spot (1024 units and the stop's radius): each pair shares at
  least one such hour. Being outdoors at the same hour is not enough; a stop across the city is somewhere else. Give
  the stop an hour's slack for the walk there (about 240 units a game minute), and fit it into a long stop of the
  person nearest the spot. A scene meets a person with a post (a stall, a bench in a hall, a sitting) before or after
  their hours there, at a stop the walk between reaches in the hour (its length over 240 under 60 minutes); the stop
  just before a post stands by the post. `python3 -m tools.questform.scenes check` names a scene whose pair never meets at its spot;
  it is cured here, by the pair's stops, or by giving the scene another pair.
- No more than three people share one outdoor wander spot. The rest go to the place's other spots: its idle markers
  (each with the thing it plays at), seats, stations and fires, inside the footprint; with none free, to their own
  pitch. More spots are made by `place-dressing`, never by raising the cap.
- `python -m tools.places.life check <place>` reports every rule's faults; `draft check` fails on all but the floors of idle
  markers and seats, which `place-dressing` meets by hand before hand-over (`place-check` runs `life check`). A
  finding seen to be right as built (a guest mat the record promises in a house) is accepted by a `life` row of
  place.json `draft.accepted_checks`, naming the room or ids the finding names and saying what was seen.

## A service-giver whole

- A promise a townsman serves beside his own life (a rootworm stop's handler, a follower) makes no person: it goes to
  a resident (`place-people` chooses; until then the first resident with no service).
- A `boat-stop`, `coach-stop` or `rootworm-stop` is served by its operator, working at the landing: a boat's at the
  water's edge or on a deck over it, a coach's at the gate on the major road, a rootworm's where the story places
  its stop. The thing the handler works at carries `stop` (the give kind); the `people` stage sets the work and
  hours there. Destinations and fares are the travel network's (`docs/design/travel-network.md`): every route is a
  pair, so the operator here sends the player back for the same fare by which the player came. A ride is offered
  only once its far end's operator is drafted; until then the build lists it as waiting. Each operator has a
  fare-short line of their own in `newworld/sources/travel/fare_short.json` (what they say to a player short of the
  fare, `{fare}` in it), written in their voice by dialogue-write; no two operators say it alike.
- A stop has its arrival ref, where a ride from elsewhere comes up: an XMarkerHeading (`Skyrim.esm:000034`) in the
  exterior with the id `<place>.ARRIVAL<MODE>` (`helstrom.ARRIVALROOTWORM`), on the walking mesh a few steps from
  the operator's work spot, facing the way a rider walks on into the place. Every line to the place lands there, as
  Skyrim's carriages land beside the stables.
- Traders work where the source's own trader of that trade worked. A spell seller works indoors in a hall open to
  the public (a healer's hall, a mage's room), as Skyrim's court wizards do; a trainer of a school teaches where they
  work.
- A person's work stop is never in a private room unless that person is on the room's Lock List; check the room's owner and Lock List when placing the stop, or a player sent there trespasses.
- **A trader** is a vendor faction of ours, one per trader (`tools/places/people.py`, services): its place and
  hours as A shop that works (below) gives them, its list the vanilla vendor list of the trade (VEND), its merchant
  chest a chest of ours in the place's chest cell (VENC: the trader row's list and gold from `place-stock`), and the
  trade's vanilla Job faction beside it (none for general goods), with our barter faction. A trainer is a class of
  ours with Teaches (the skill's place in the game's list, One-handed 0 to Enchanting 17, never its actor value),
  our trainer faction and the skill's JobTrainer<Skill>Faction; an innkeeper is JobInnkeeperFaction with the rented bed owned by the inn's vendor faction until rented.
- **Read back each service from the built plugin** before hand-over: `python -m tools.places check <place> --only
  services` names a service-giver without the faction, the hours, the chest or the bed; in the game the walk speaks
  to each at their hours and opens the menu five times: the sale or service topic shows every time (`place-walk`).

## A shop that works

Every shop and stall is built as Skyrim.esm builds its own (145 vendor factions, 22 locked shops, measured record by
record with `dotnet <ArgoniaPlacesBuild> shopday <Data dir> Skyrim.esm Update.esm`; Belethor's and the Riverwood
Trader are the plainest). The build makes all of it from the people source for every service-giver; nothing is set by
hand.

- **The room.** Owned by the shop's household faction and not public. Its way-in load door holds the lock on its
  inner side, in the door's own record: Adept for a shop, with the shop's key, owned by the same faction; the outer
  side has no lock and no owner. The room's Lock List names its keepers. A market hall, where traders of two or more
  households keep their trades under one roof, is public and unlocked at every hour, and owned by the hall's own
  faction with every seller in it, as Skyrim's shared halls are (the Ragged Flagon, the Bee and Barb), never by one
  seller: each seller owns only the goods of their own stall.
- **The keeper's day.** One work package from the trade's opening hour for all its hours (8 to 20 for most), its
  place the counter, the station the trade works at (an enchanter, a lab, a forge) or a spot of the keeper's own,
  with a small radius (48 or 64) on the floor a buyer walks to from the door. Where the shop has a counter, a counter
  lean marker of their own behind it, facing the room a buyer comes in from (the draft check fails a keeper's marker
  with a solid within a body's length in front of it at chest height); where it has none, a plain spot on the floor,
  never a lean marker leaning on nothing. The spot the keeper stands on lies on the room's walking mesh, never in a
  bench, a table or a wall: the game stands a person whose mark is off the mesh on the nearest mesh instead, wherever
  that is, behind a partition as readily as beside the counter. No chair, bench or bed lies within the ring: the
  sandbox sits them in it instead of at the spot (flag the piece Ignored By Sandbox where it must stay). Read the
  spot with `python -m tools.places reach <place> --from <the door's arrival> --to <spot> --space <room>`: yes with
  no strip under a body (a carried cave's rock is read by reach, never by eye). The services check fails a keeper's
  stop more than a body's width off the mesh, one with furniture in its ring, and one no body-wide way reaches from
  a door's arrival. Unlock On Arrival set (and Unlock doors at package start, as the Markarth general store's). The
  keeper may sleep in the shop (Belethor) or come in from home (Arcadia, Angeline); breakfast before opening, dinner
  after closing. The door opens when the keeper arrives and locks again when the last one on the Lock List leaves or
  goes to bed.
- **The vendor faction.** The Vendor flag; its hours from opening to closing, never across midnight (0 to 24 for a
  trade open all day); where it trades: the shop's cell for a shop (77 of Skyrim's), the stall's work marker with a
  radius of 256 for a stall (as Alvor's forge), near the trader for anyone else; its merchant chest in the place's
  chest cell; the keeper in it at rank 0. Its vendor list (VEND) decides what shows on the trader's side of the trade
  window as well as what they buy: a trade's own list names what it trades (VendorItemsBlacksmith, Apothecary,
  Innkeeper ...), while VendorItemsMisc, the list of every general-goods vendor and fence of Skyrim's, names what it
  does not, and goes with the not-sell-buy flag set, as Belethor's; without the flag a general trader sells only keys
  and opens an empty window (`people.SELLS_ALL_BUT_LIST`).
- **A stall.** A stall in the open is a trader's, as each of Whiterun's and Riften's market stalls is: its keeper's
  work stop stands at it for all the trade's hours in one stretch (the vendor faction trades there; a town scene of
  theirs meets them after closing, never between shifts), her goods lie on
  its shelves and counter (`place-stock`, Goods on show), its trade's mark hangs by it (`place-signs`), and the
  design table gives it its row (`place-design`). A stall no one keeps is not placed.
- **The barter line.** Our traders' sale line and our trainers' training lines are our own (`ServiceTalk.cs`), as
  Bruma's and Solstheim's people have theirs: our quest's copies of Skyrim's services and training topics, in our
  words (`tools/places/service_talk.json`), never Random. The sale line is one line for our barter faction and
  GetOffersServicesNow (true only inside the vendor faction's hours and place), carrying the vanilla line's barter
  fragment; the training lines are one per skill, for our trainer faction and the skill's JobTrainer<Skill>Faction,
  each with its prompt in our words (Skyrim's localized prompts read "Empty" from a plugin of ours).
  Our people are never in JobMerchantFaction or JobTrainerFaction, so none of Skyrim's barter or training lines
  passes for them: those are Random, the engine picks one per conversation, and for our people it showed the topic
  in only some conversations. Each trader keeps the trade's own job faction for the trade's other lines. A vendor
  faction with no place, or hours that wrap, never trades; a keeper elsewhere at the hour does not either.
- **The check.** The place check reads each field back from the built plugin and fails a shop that differs in kind:
  a vendor faction with no place or with wrapping hours, a general-goods list without its not-sell-buy flag, a keeper whose package at opening stands outside the vendor
  faction's place, a person of ours in JobMerchantFaction or JobTrainerFaction, a trader outside our barter faction or
  a trainer outside our trainer faction, our sale line missing or not one line, a trainer's skill with no line of ours,
  a chest missing, a work package with no Unlock On Arrival, and a shop's way-in door with no lock or owner
  (`tools/places/check.py`: services, doors). `draft check` fails a stall with no service-giver's work stop at it
  and a kept stall with nothing on it (`tools/places/draft/stalls.py`), before anything is built.

## Indoors by kind of place

Buildings are worth entering because people work and live in them. Skyrim's measure is in
`docs/research/skyrim/town-life.md`, section 7; the plan's `indoors` row (`place-plan`) records the targets:

| Kind of place | Services indoors | A named person's day (8 to 20) indoors | Buildings |
|---|---|---|---|
| City | at least 70% of trade and training, each in its own building with an interior shop | 65 to 75% | half hold a service; every one a service or a person by day |
| Town | at least 70% | 60 to 65% | a third hold a service; every one a service or a person by day |
| Stronghold, hut camp | at least a quarter (stalls and the forge outdoors) | about 60% (the longhouse) | each a person by day |
| Village, outpost, camp with no building | no share | eat and sleep indoors where a building exists | |

- Always outdoors may be the forge, the tanning rack, the stall, the pool and the Hist; always indoors are the
  innkeeper, the apothecary, the spell seller, the healer and a trainer who needs books or tools.
- A trade with a building of its own works in it: a smith beside an empty smithy, an apothecary at a table outside
  her shop are faults. Put the work stop in the room (its counter, its station) and the stall outside only where the
  source had one.
- The `people` stage prints the place's share indoors at 13:00 beside its kind's measure. Where every trade works
  outdoors (a fishing village at its weirs) the stage cannot reach the measure; close the gap by hand: each trade
  that has a room of its own (a net loft, a plaiters' hut, the elder's hall) gets that room as its work stop, set
  with `draft.roles` or a studio edit, then run `people` again and read the share.
- Day hours are spent where Skyrim spends them: work at the station or counter, meals at the home or the inn's
  table, idle hours at home or in company; walking, patrols, the forge and the stall are the outdoor quarter or third.
- Every enterable building holds a service or someone by day (its household at home, a worker at its counter, guards
  at their table in the post), or a stated reason in the plan: a `draft.plan.indoors.buildings` row
  `{space, holds: store | shrine | quest, why}`. `python -m tools.places spacing <place_id>` (`place-check`) reports
  the place's shares against these numbers and names each empty building.

## Checked by

A bed for every sleeper, an unowned bed to rent, guards out of the inn, every resident in one household under one
roof, every service given and worked: `draft check`, and the build's `people` and `services` checks.
