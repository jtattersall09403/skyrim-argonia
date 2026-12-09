---
name: place-routines
description: Where a place's people sleep, work and walk - beds, households under one roof, guards and their shifts, services and travel-stop operators, actor bases of the place's people, how complete people must be, and the place's law (a jail or the native Owing). Use when a draft's people, beds, guards, services or sentence are judged or changed; who each person is belongs to place-people.
---

# Beds, routines and law

Step 7 of the place path ([place-system](../place-system/SKILL.md)). Stages: `people`, `stations` (the worker's
stop), `jail`. Who each person is (name, household's story, trade, wealth) is `place-people`; the draft gives
placeholder names.

Every promise-list row shown by a `schedule` (a person at a stall, on a watch, asleep at an hour a quest sends
the player) is delivered here: the person's routine puts them there at that hour, and the row turns `built` naming
the person.

## On the source's own furniture

The carried place already holds its people's furniture: beds, the trader's counter, the fire and cook stand, racks,
idle and sit markers. Put each person there by hand, by trade and household: their `bed` on a carried bed, their
`work` stop on the source's own marker or furniture of that trade, a day spot where the source's people stood; two
people at work in one room at the same hours each have a spot of their own (a bench, a counter, a marker), never only
the room, or the game places both on the room's one spot and they stand inside each other. A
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
tools.places reach <place> --from <home door> --to <work ref>`, its length over 240 the minutes it takes. A day moved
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
  opening and after closing, and lies down after closing; a keeper with a shop room is in it for every hour of the
  trade, with no outdoor stop inside those hours; work and eat packages open the keeper's own door on arrival
  (Unlock On Arrival), and the room's Lock List locks it when the last keeper leaves or sleeps, so the shop is open
  whenever its keeper is in and awake.
- A hand-set day (`routine_hand`, or a routine a studio or agent save holds) keeps its stops and places; only its
  rest moves, and only where every hour it spends away from home (a scene's spot, a bench, another room) stays
  where it was: the hours at home beside the rest give way. A keeper's outdoor work stop inside shop hours moves
  into the shop.
- A place's town and arrival scenes (`newworld/story/scenes/<place>.yaml`) play only in the hours both speakers'
  routines have them awake within reach of the scene's spot (1024 units and the stop's radius): each pair shares at
  least one such hour. Being outdoors at the same hour is not enough; a stop across the city is somewhere else. Give
  the stop an hour's slack for the walk there (about 240 units a game minute), and fit it into a long stop of the
  person nearest the spot. `python3 -m tools.questform.scenes check` names a scene whose pair never meets at its spot;
  it is cured here, by the pair's stops, or by giving the scene another pair.
- No more than three people share one outdoor wander spot. The rest go to the place's other spots: its idle markers
  (each with the thing it plays at), seats, stations and fires, inside the footprint; with none free, to their own
  pitch. More spots are made by `place-dressing`, never by raising the cap.
- A furniture or marker seats one body: the one a person works at is theirs for their working hours. Someone who
  visits them there (a meal brought, a word at the kneel) has a stop centred beside it, a `pos` a metre or two off
  with a small radius or an idle marker of its own, never the worker's furniture itself, or the two are drawn inside
  each other; `draft check` names a wander, meal or visit stop on furniture another works at in the same hours.
- `python -m tools.places.life check <place>` reports every rule's faults; `draft check` fails on all but the floors of idle
  markers and seats, which `place-dressing` meets by hand before hand-over (`place-check` runs `life check`). A
  finding seen to be right as built (a guest mat the record promises in a house) is accepted by a `life` row of
  place.json `draft.accepted_checks`, naming the room or ids the finding names and saying what was seen.

## Services and travel stops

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

## Who runs it: officers, guards and members' doors

The design's call on who runs the place (`place-design`, Who runs it) sets which bodies have people here; this
section sets where they work and sleep.

- **The state and the order.** A person of the place's `the_state` entries works where their job or cover puts
  them: a warden at the toll or the fort's gate, a councillor at the seat, the order's handler at the cover's own
  work, never at a post that marks them.
- **Officers at their hall.** A body's members (place-people, Members of who runs it) work by day in the hall the
  design gives it, as a jarl's court sits in the longhouse, and sleep in its quarters where the hall has beds,
  else at home; its head is in the hall through its open hours.
- **Guards are the ruler's.** The place's guards belong to whoever rules it, by the design's call: the governing
  body's people, or the `guards` body where the records give a reason the watch is someone else's (hired guards
  at a camp) (`guard_body` in the people source); they share the one guard faction and the place's crime faction (The law, below), wear its issue
  (`place-stock`, the guards' issue) and say whom they answer to in the `_guard` pool (talk-write, rule 10). Where a
  hall has its own wardens (a council's house by night), they are of the place's guard faction and stand at the
  hall.
- **Members' doors and beds, small.** A body's own hall may give its members a perk, as Skyrim's guild halls do: a
  bed or a chest owned by the faction (its members may use them, anyone else is trespassing or stealing), an inner
  door locked with a key its members are given. Only the hall's inner rooms: the hall's front door, the city's
  streets, its shops, inns, temples and every ordinary door stay open to everyone, whatever the player's factions. A
  body the player cannot join owns its rooms and things for its own people, and gives the player no perk.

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

## Spells people cast

A person whose trade the culture's `people_cast` names in `newworld/sources/magic/magic.json` (healers, guards,
grave-singers, wardens, pilots) carries those spells on their actor base, never levelled; a spell seller casts from
their own sheet. Hostile people get theirs by the SPID file, not here.

## Actor bases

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

## The law

The sentence follows `place_law` (`docs/design/law.md`); the `jail` stage builds it (`draft jail <place_id>`) once the walks and doors stand.

- A guard's shown name is place-people's (step 5): "<Place> Guard" in a town or city, who they are at anything smaller.
- Guards hear only our arrest talk: in IsGuardFaction and, where the place has a sentence, our guard talk faction of
  its law (`GUARD_TALK` in `tools/places/people.py`), whose quest says our challenge, shouts, pay, the Owing or the
  cell, and resist in the place's law (`tools/places/arrest_talk.json`, written by dialogue-write); never Skyrim's
  GuardDialogueFaction (its lines name the Jarl and the hold) nor a GuardVoiceTypes voice (MaleGuard,
  MaleNordCommander, FemaleNord: Skyrim's guard chatter). The build's `jail` check fails a guard either way.
- Only pay, the Owing or the cell, persuade and bribe clear a bounty, each by its vanilla fragment. The never-mind
  answer clears nothing, as Skyrim's: its words let the player go and say the debt is still owed, never a pardon.
- No law: no sentence; guards speak no arrest lines.
- A foreign law jails, in the copied room holding the jail kit; the tools place the prisoner's bed, the jail marker,
  the release point and the two evidence chests. Look at the cell (`look at`).
- A native law has the Owing (labour served in place of a jail, `docs/design/law.md`): a work spot where the place's labour is done with a bedroll, a return spot at least
  384 units off on a street, the stolen goods chest, our Owing line and resist line for the
  place's guards, who must share one guard faction (`<place>.guard` in `people.jsonl`). Look at both spots.
- The stolen goods chest keeps what the law takes from a thief: the goods go back to their owners, and a player who
  dares may break in and take them back, as Skyrim keeps its stolen goods chest in each hold's jail room. Give it a
  spot before the `jail` stage runs: `place.json` `draft.owing_chest` `{space, pos, rz?}`, in the room of whoever
  keeps the law (the elder's house, the council hall, the guards' post), on its floor against a wall. The stage
  lays it there, locked and owned by the crime faction, and refuses without the spot.
- Only a chest nothing in play opens by hand (a merchant's stock) stands under the floor, out of sight, at Skyrim's
  depth (60 to 320 units); its row carries `unseen: true`, which the studio labels "hidden stock chest (not seen in
  game)" and the place map leaves out.

Enforced by the checks: a bed for every sleeper, an unowned bed to rent, guards out of the inn, every resident in
one household under one roof, every service given and worked (`draft check`; the build's `people`, `services` and
`jail` checks).
