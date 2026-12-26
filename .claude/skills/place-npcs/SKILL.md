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
| 7a | Something to do at each stop, and the sounds round it: idle markers, seats, work furniture, point sounds | `place-interiors`, [setting things](../place-interiors/references/setting-things.md): Where people spend the day; Point sounds | `tools.places idles` | `life check` |
| 8 | A service, if they give one; a shop's day | this skill, A service-giver, step by step | the place build's services | the build's `services` and `doors` checks; a new shape's walk card |
| 9 | Talk: greetings, their own lines, the Services answer | `talk-write`; `dialogue-write` | the talk plugin | `talk_check --place` |
| 10 | The law, for a guard or a person of the watch | `place-law` | `draft jail` | the build's `jail` check |
| 11 | A quest's use of them: speaking first, held, a scene, a death | `quest-write`; [blocks](../../../docs/design/blocks.md) | the quest form | the form check; the quest's walk |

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
(EncBandit00Template): VeryAggressive and Foolhardy, with Skyrim's aggro radius (warn at 2048, warn and attack at 1024, attack at 512) so they challenge a stranger at range, no crime faction, no guard's factions, and in the place's town
faction, made Ally to itself as BanditFaction is; every other person of the place and every quest person the quest
form places there share it, so the band never turns on its own camp. Never a faction set against
the player: Skyrim's BanditFaction has no relation to the player at all, and a VeryAggressive actor attacks the
neutral; an Aggressive one attacks only enemies and leaves a stranger be, and a crime faction's member keeps the peace
with a player who owes it nothing. Only a captive, a quest person, stays calm (Unaggressive and Cowardly, helps nobody, reports no crime); nobody of a hostile place is spoken to,
traded with or walked up to, and no walk checks talk there. The test `test_hostile_places` fails a hostile place whose
guards are not set, the `people` check fails a hostile person built otherwise, and `talk_check --place` fails a
person of the place who serves, greets or does not fight, and any talk check recorded there.

A person's base carries only its looks and voice from the source actor: the build gives every person our factions
(each person of a place is in its town faction, `{"faction": "<place>.town"}` in `faction_ranks`, the faction the
place's shared talk answers are said by; talk_check's store check fails a place without it), packages and scripts, their own AI data (no template's), and everyone not set `"aggressive"` is Unaggressive with no
aggro radius, as every resident and guard of Skyrim.esm is; a monster mod's soldier taken for a farmer stays calm.
The `people` check fails a person the record does not make hostile who is built otherwise, or who keeps a faction
of the mod their base came from. Nobody is essential or protected: the build drops the source base's flags and its
short name unless that ends the person's name, and the `people` check fails a person built unkillable or speaking
under another short name, so every death a quest reads can happen and every subtitle shows the person's own name.

A guard's dress is its place's issue (`place-stock`, the scale's `guard_issue` row): every guard of a place wears and
carries that place's kit, and the kit's pieces are those the worn-mesh audit passes.

### Spells people cast

A person whose trade the culture's `people_cast` names in `newworld/sources/magic/magic.json` (healers, guards,
grave-singers, wardens, pilots) carries those spells on their actor base, never levelled; a spell seller casts from
their own sheet. Hostile people get theirs by the SPID file, not here.

## On the source's own furniture

The place already holds its people's furniture (a kit-built one its built beds and reserved spots: `place-kit-interiors`): beds, the trader's counter, the fire and cook stand, racks,
idle and sit markers. Put each person there by hand, by trade and household: their `bed` on a carried bed, their
`work` stop on the source's own marker or furniture of that trade, a day spot where the source's people stood. A
marker or a piece of furniture seats one body (a bench two): two people kept at one room or one spot at the same hour
(at work, eating, visiting, a scene's pair) each have a spot of their own, never only the room (that sets them on its
door's arrival) and never two points within a body's width. Someone who visits a worker (a meal brought, a word at
the kneel) stands beside the worker's piece, a `pos` a metre or two off with a small radius or an idle marker of
their own, never on it; the life check (town-life rule 41) fails each pair. A
person whose role the source has no furniture for gets it added beside the place's own (`place-adapt`). Look at
each spot (`look at <person>`): every stop, and the whole circle a wander stop's radius sweeps, stands on the walking
mesh over dry ground or a deck; only a trade worked in the water (a fisher at a weir) stands in it. Then prove them all
on the built place: `python -m tools.places people_mesh <place>` names every spot that is not on the mesh the place's
arrival reaches, by a body's width, and `--fix` moves those written as points. Last, each stop is given
something to do there and a sound where one belongs: the idle markers and point sounds of
[setting things](../place-interiors/references/setting-things.md) (Where people spend the day; Point sounds).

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
- ferrymen and hostiles need none of the three; a guard on a standing post has the post and no bed or sleep package (Beds decide
  the people, 4);
- no crowds: the designed cast (`place-design`, The cast), within the number its kind holds (`place-people`, How many people the place holds).

## Beds decide the people

1. Who gets a built bed first, and when a bed is added, is [place-design](../place-design/SKILL.md)'s (Built things first;
   each person's class is their `cast`). Every person of the designed cast is housed, each with a routine (a guard on a
   standing post apart: 4). A building with more people asleep at once than it has beds gives its latest class a free
   built bed elsewhere, or loses a plain householder; an added bed goes in by `place-adapt`, then `draft add` and
   `draft people`.
2. One household per house: a family headed by the working person who lives there, then a partner, then kin;
   never strangers together. A couple shares a double bed owned by their household's faction. A spare bed nobody
   sleeps in (a guest's mat a quest later gives the player) is owned by the person who keeps it: their people row's
   `owns_beds` names it, so it reads as owned until the quest hands it over.
3. An inn that rents a room keeps one bed unowned (`stations.rent_bed`); the innkeeper keeps the inn day and night
   and owns no bed.
4. Guards keep two 12-hour shifts at the posts and patrols the law gives them (`place-law`, Where they stand), and sleep in the guard house, a
   barracks or their camp's beds, owned by the guard faction, a day guard and a night guard sharing one as their sleeps never
   overlap (Skyrim's measure: a hold capital's guards sleep in their guard house or barracks, shared across the two shifts,
   fewer beds than guards; Whiterun's guard house has 4 beds, owner GuardFactionWhiterun, Riften's barracks 10, 8 owned:
   docs/research/skyrim/town-life.md section 2, places-feel-owned.md), never in the inn. Where those are short:
   - they take free built beds ahead of colour and householders; a guard whose camp bed the network does not reach sleeps in a home's
     free bed as its lodger;
   - then the rest have a standing post and no bed, their day one 24-hour `work` or `patrol` row, as half of Skyrim's city guards have. No bed is
     added for them; the shortfall is told to the place's builder as a fact.
   The officers of a ruling body sleep in its hall's quarters where the hall has beds, else at home.
5. A place with no watch sets `draft.guards` (0).
6. A house sleeps its people in beds, never bedrolls (town-life rule 29); bedrolls belong to tents, camps, barracks, ships, a
   longhouse and a safe house. A bedroll outdoors lies in or against a tent, hut or lean-to, or near the camp's fire,
   never beside a Hist, shrine or altar (town-life rule 30).
7. Meals are taken where a meal can be: at a table, a bench or the camp's fire, never at a bedroll inside a tent
   made only for sleeping; a camp's people eat at its fire.

## The day and the evening

People follow Skyrim's days (`docs/research/skyrim/town-life.md`); never bend a day to satisfy a check. The late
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
  split (`people.EVENING_REST`; a city takes Lilmoth's split, where visiting is common). A place with no inn sends nobody
  to one, never gains one for this rule, and its people are at home (about two thirds) or outdoors
  (`people.EVENING_NO_VENUE`). The stage prints the guests beside the kind's share and the venue's room, and it
  and `draft check` fail a venue with more people at any hour than its seats and standing spots. A busier venue
  is made by giving it more seats (`place-interiors`), never by raising the share.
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
- Every person lives on one side of a gangway or boarding plank: a ship's people sleep, eat, work and wander
  aboard (its hold and decks), land people ashore; no routine stop and no wander radius reaches across the plank
  (the plank stays a way for the player). A person a story needs aboard at some hour is a ship's person; a quest
  that names them otherwise is brought into agreement (`docs/design/consistency.md`). Check every stop's space and
  point against the ship's deck and hold: `look <place> at <person>` per stop.
- A ship's cook has no fire to work at (`place-light`: nothing burns aboard). She works as Skyrim's cooks work at a kitchen table: behind
  her table with its food, ladle and pot as dressing, at a `BrowseIdleMarker` facing the table, her work stop on that marker (its idles
  are IdleExamine and IdleStudy; Bethesda's choice at the kitchen tables of the Blue Palace, Understone Keep and the Thalmor Embassy,
  where it stands among the food).

The `people` stage sets every routine's work stop to the person's `work`; a role's spot is set with `draft.roles`
`{<role>: {space, pos}}`.

## A day of one's own

Nobody lives the same day as everyone else ([town-life rules 31, 32 and 34](../../../docs/research/skyrim/town-life.md)).
The `people` stage, after the days above, runs `people.stagger` and `people.spread`; for committed places without a
stage run, `python -m tools.places.life apply <place>` does the same on `people.jsonl` alone.

- Each person rests from their own hour (21:00 to midnight, as Skyrim's towns sleep; children 20 or 21, elders 21
  or 22; a worker whose trade closes at midnight at midnight or 1) for their own length (6 to 9 hours), and eats
  breakfast (6 to 8) and dinner (18 to 20, before an early bed) at their own hours, all by a hash of their id.
  A household sharing a bed shares its hours; guards
  sharing one keep their shifts' own, which never overlap. No more than a quarter of a place's sleepers lie down in any one hour
  (`people.rest_plan`): the sleepers with the fewest hours open to them (a hand-set day, a worker who must eat
  before opening) choose first, and each takes the hour nearest their own that has room. A hand-set day whose rest
  moves earlier sleeps longer, so its breakfast still falls from 6; a hand-held row the stage gives back whole is
  counted at the hour it keeps.
- Trade hours are the building's, never hashed (above): a worker sleeps at least six hours, eats the hour before
  opening and after closing, and lies down after closing; a keeper's day in a shop is A service-giver, step by step (below).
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
  pitch. More spots are made by `place-interiors`, never by raising the cap.
- `python -m tools.places.life check <place>` reports every rule's faults; `draft check` fails on all but the floors of idle
  markers and seats, which `place-interiors` meets before hand-over (`place-check` runs `life check`). A
  finding seen to be right as built (a guest mat the record promises in a house) is accepted by a `life` row of
  place.json `draft.accepted_checks`, naming the room or ids the finding names and saying what was seen.

## A service-giver, step by step

Every service-giver (a trader, a trainer, an innkeeper, a stall's keeper, a travel operator) is made by these steps in
order, each read back before the next. Every shop and stall is built as Skyrim.esm builds its own (145 vendor factions,
22 locked shops, measured record by record with `dotnet <ArgoniaPlacesBuild> shopday <Data dir> Skyrim.esm
Update.esm`; Belethor's and the Riverwood Trader are the plainest); the build makes it all from the people source.

1. **Who serves.** A promised service that a resident can give beside their own work (a rootworm stop's handler, a follower) adds no
   person: it goes to a resident (`place-people` chooses; until then the first resident with no service).
2. **Where they serve: the post.** The design table's room, stall, station or landing (`place-design`). Traders work
   where the source's own trader of that trade worked; a spell seller in a hall open to the public, as Skyrim's court
   wizards do; a trainer where they work. A post is never in a private room unless the person is on its Lock List.
   An operator works at the landing (a boat's at the water's edge or on a deck over it, a coach's at the gate on the
   major road, a rootworm's where the story places its stop), the thing worked at carrying `stop`.
3. **When: the day.** One work package at the post from the trade's opening hour for all its hours in one stretch
   (8 to 20 for most), the walk there inside the stop before it (`life.day_walk_faults`: about 240 units a game
   minute; a service-giver's work reached more than 30 minutes late fails), breakfast before opening and dinner
   after closing, Unlock On Arrival set (and Unlock doors at package start, as the Markarth general store's). A
   trader who sells at two posts of one day (a morning stand, an afternoon shop) says so in the people source (their
   service's `sells: "near_self"`), and both posts are their work stops; one who works longer elsewhere than they sell
   (a councillor who deals at home in the afternoon) names the room they sell in (`sells: "<space>"`). A scene meets them before or after their
   hours, never between shifts. The keeper may sleep in the shop (Belethor) or come in from home (Arcadia, Angeline).
4. **The spot they stand on.** On the post's floor where a buyer walks up to them:
   - on the walking mesh the arrival reaches, in a room or outdoors, a body clear of any wall, never in a bench, a table
     or a stall and never at the piece's own origin (`people_mesh`, above, judges it): the game stands a person whose mark
     is off the mesh on the nearest mesh instead, wherever that is, a shut shell's inside among them;
   - behind the counter, on the side its shape gives the seller (our market stall's open back), `facing` across it, so the
     counter is between them and whoever comes, and the ground before it is open for 2 m. Outdoors this is not worked out
     by hand: `python -m tools.places.placing streets <place> <space> --people` turns a stall whose front looks into a
     wall and stands its holder behind it from the stall's real triangles (`place-interiors`, streets and spaces), whatever pitch it
     has; run it again whenever a stall is laid, moved or changes hands. Only a stall the kit built with its back shut
     (no body can walk in) is sold from in front, at its end, the seller's back to it;
   - reached a body wide from the door's arrival: `python -m tools.places reach <place> --from <the arrival> --to
     <spot> --space <room>` says yes with no strip under a body (a carried cave's rock is read by reach, never by eye);
   - with a ring of 48 (64 at the most) on every stop at the post, its meals too, holding no chair, bench or bed: inside
     its ring the game stands a person anywhere, so 256 puts a seller in the street before the stall, and a seat in it
     is sat on (flag a piece Ignored By Sandbox where it must stay). Skyrim's stall sellers sit at their stall's marker
     or keep within 100 of it;
   - where the shop has a counter, a counter lean marker of their own behind it, with nothing in their face: the draft
     check fails a keeper's marker with a solid within a body's length in front of it at chest height; which way
     they otherwise face is no fault, since people turn to whoever speaks to them. The counter stands within a body's
     length in front of the lean marker at waist height, so a buyer talks from across it (Skyrim's lean spots stand
     21 to 24 from a counter 63 deep: about 105 to the buyer); the draft check fails a lean marker with no counter
     there, which leans the keeper over nothing into a buyer's face. Where there is no counter, a plain spot (it may
     carry a hand-set `facing`, degrees, 0 north);
   - an operator's ride lands at the place's arrival ref, an XMarkerHeading `<place>.ARRIVAL<MODE>` a few steps from
     the operator's spot, facing the way a rider walks on into the place.
5. **The record.**
   - A trader is a vendor faction of ours, one per trader (`tools/places/people.py`): the Vendor flag; its hours from
     the first work stop at the post to the last, never across midnight (0 to 24 for a trade open all day); where it
     trades: the shop's cell for a shop (77 of Skyrim's), the stall's work marker with a radius of 256 for a stall (as
     Alvor's forge), near the trader for one with two posts or none; its list the trade's vanilla list (VEND:
     VendorItemsMisc, the general trader's and fence's list, names what it does not trade and goes with the
     not-sell-buy flag, as Belethor's); the Only Buys Stolen Items flag on every trader, so any trader buys stolen
     goods (in Skyrim only the fences carry it); its merchant chest a chest of ours in the place's chest cell (VENC: list and
     gold from `place-stock`); the keeper in it at rank 0, with the trade's vanilla Job faction beside it (none for
     general goods) and our barter faction, unless a quest number opens the trade (below).
   - A trainer is a class of ours with Teaches (the skill's place in the game's list, One-handed 0 to Enchanting 17,
     never its actor value), our trainer faction (unless a quest number opens the training) and the skill's
     JobTrainer<Skill>Faction. The class teaches to the level the record's words give (Journeyman or Adept 50,
     Expert 75, Master 90, Skyrim's only three), the same for every player; their Services line says that level.
   - A trade or training a story holds back until the player has done something (a person who trades only with those
     straight with her) is a row of `newworld/story/data/service_gates.json` (place, give seq, person, the quest
     number's id), never a line in the person's talk: the build then leaves that person out of our barter or trainer
     faction, and the quest seed adds the one line that passes once the number is 1 (`docs/design/blocks.md`, A service
     opened by a quest number). The number is one a quest form sets (`numbers`); the talk tells the player how to open it.
   - An innkeeper is JobInnkeeperFaction with the rented bed owned by the inn's vendor faction until rented.
   - An operator's destinations and fares are the travel network's (`docs/design/travel-network.md`): every route is
     a pair; a ride is offered once its far end's operator is drafted; each operator has a fare-short line of their
     own in `newworld/sources/travel/fare_short.json`, written in the same commit that first gives them the
     service, before their place is built or its talk begun, in their voice by dialogue-write to the rules at the
     file's head (two clauses are two sentences, never a comma and "and"); `python -m tools.places.services_match
     <place>` fails an operator with no line or a line that breaks them. The operator of a
     place's stop lists back every place whose stop lists this one (the promise list's `route` rows, place-plan, Make
     the promise list): drafting it is what builds each waiting route at both ends, the first end's build going stale
     by itself and built again in the same update.
     A rootworm ride is told as a journey: `TRAVEL["lines"]["rootworm"]` in `tools/places/build.py` holds its text
     (`journey`) and the camera shake's strength (`shake`); the rootworm's INFO then carries `Journey` (a message box),
     the three fade imods and `ShakeStrength`, and the one script shakes the camera, fades to black, shows the text and
     fades back in after the move. A boat or a coach line has none and moves at once.
   - The shop's room is owned by the shop's household faction and not public; its way-in door holds the lock on its
     inner side (Adept, the shop's key, owned by the same faction) and its Lock List names its keepers. A market hall
     (traders of two or more households under one roof) is public and unlocked, owned by the hall's own faction with
     every seller in it (the Ragged Flagon, the Bee and Barb); each seller owns only their own stall's goods.
   - A stall in the open is a trader's, as each of Whiterun's and Riften's is: its goods on its shelves and counter
     (`place-stock`), its trade's mark by it (`place-signs`), its row in the design table. A stall no one keeps is not
     placed, never laid as a prop (`draft check`: `stalls.faults`).
6. **What they say.** Our sale and training lines are our own (`ServiceTalk.cs`, words in
   `tools/places/service_talk.json`), never Random: the sale line one line for our barter faction and
   GetOffersServicesNow (true only inside the vendor faction's hours and place), the training lines one per skill; a
   gated person's line is the quest seed's copy of it for that person alone.
   Our people are never in JobMerchantFaction or JobTrainerFaction. Their own Services lines (talk.services) name the
   post and the hours their vendor faction trades: the work stops in the room they sell from, never the work after
   it elsewhere (a smith selling 8 to 20 and at the yard forge 20 to 21 says "until eight at night"). When the day,
   the post or the line changes, the line and the day agree in the same change, or the day gives way
   (`docs/design/consistency.md`); `python -m tools.places.services_match <place>` reads both from the files in
   seconds, and the lane check runs it on every change to a people file or a talk file.
7. **The checks, last.** `python -m tools.places check <place> --only services` reads each field back from the built
   plugin and fails: a service-giver without the faction, hours, chest or bed; a vendor faction with no place or with
   wrapping hours; a general list without its not-sell-buy flag; a keeper whose package at opening stands outside the
   vendor faction's place; a person in JobMerchantFaction or JobTrainerFaction; a trader outside our barter faction or
   a trainer outside our trainer faction; our sale line missing or not one line; a trainer's skill with no line of
   ours; a work package with no Unlock On Arrival; a shop's way-in door with no lock or owner; a keeper's stop off the
   mesh by more than a body's width, not reached a body wide from the door's arrival, or with furniture in its ring; a trader whose own Services line states other hours or another room
   than their record. `python -m tools.places.life check <place>` fails a late or broken day; `draft check` fails a
   stall with no service-giver's work stop at it, a kept stall with nothing on it, a seller who is not behind their
   stall or whose ring is over 100, and a stall that looks into a wall (`tools/places/draft/stalls.py`).
   A new shape of service gets its card for the walk (`place-walk`, The loop), passed when the sale or service
   topic shows to a player who comes from the door at its hours.

**A house for sale** is a service of its seller's: a row of the place's `homes.jsonl` with the empty room, the seller, the price, the key's name
and three lines (`tools/places/homes.py` lists the fields). The build locks its street doors to the key and gives the
seller the talk that takes the gold and hands the key over. Nobody of the place lives in the room.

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

A bed for every sleeper (a standing post apart), an unowned bed to rent, guards out of the inn, every resident in one household under one
roof, every service given and worked: `draft check`, and the build's `people` and `services` checks.
