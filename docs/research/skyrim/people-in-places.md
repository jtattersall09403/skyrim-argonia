# People in places: how Skyrim does it, how ours departs, the design (owner #118, 2026-12-02)

Measured 2026-12-02 by script over the whole of Skyrim.esm with Update.esm, Dawnguard, HearthFires and Dragonborn
(12,862 placed actors, 80,708 placed doors, furniture, idle markers, markers and containers, 759 interiors, 7,611
packages). The reader is a throw-away Mutagen program (scratch, not kept; it needs recreating from this section if the
numbers are wanted again): per placed actor its base, factions, class, race, package list (template, hour, duration,
location type, radius) and cell; per placed object its base editor id, cell, owner, lock level and teleport. A
settlement is the topmost ancestor location keyed city, town, Orc stronghold or settlement (so farms, mills and mines
inside a village fold into it) else the nearest keyed farm, mill, mine, camp, fort or inn. Exterior actors and objects in
cells with no location are given the nearest load door's settlement within 10,000 units (city), 6,000 (town), 4,500
(other): counts at a settlement's edge are therefore a little soft, and a hold's guards are counted for both allegiances
(section 2, Guards, has the ones on duty). Guard counts do not enter "residents". Names cannot be read (no strings), so "named" means a
Unique NPC with a name.
Not measured: Morrowind (see its section: UESP returned 403 and no Morrowind data is on the machine); scenes and hellos
(2,141 SCEN records are in `out/scen.jsonl`, not analysed); package conditions; the engine's own start-time behaviour.
Earlier studies that still stand and are not repeated: `docs/research/skyrim/town-life.md` (sections 1 to 10, rules 1
to 27) and `routines-and-locks.md`. The rules below are `town-life.md` rules 28 to 38; `.claude/skills/place-routines/SKILL.md` points at them, and
`tools/places/life.py` checks them.

## 1. Findings first

1. **Ashgate Landing has more people than any Skyrim village.** 15 people (14 residents and a cook) on a camp of six
   tents, a hut and a barge, against Skyrim's military camps at 10 to 18 (median 11, all soldiers), farms 1 to 7 (median
   3), mills 1 to 5, mines 3 to 8, villages 2 to 13 (median 7), Orc strongholds 8 to 12. The record's number
   (`place.population` 15, from the place record "twelve cutters and their cook" plus the gang-master) is the cause,
   not the drafter. A camp of this size and kind by Skyrim's own numbers holds 6 to 11.
2. **Every person in our places lives the same day.** Helstrom: 95 of 110 sleep 0:00 for 7 h, 89 eat at 7 and 18, 89
   "wander" 8 for 10 h and 20 for 4 h. Ashgate: 15 of 15 sleep 0:00 for 7 h, 15 eat at 7, 14 eat at 18. That is the
   creepy synchronised bedtime. Skyrim is also not staggered in its records (60 to 70% of city sleepers start at 0:00)
   but varies duration (4 to 12 h, 6 and 8 h each a third to half), the bed's distance, and gives each sleeper their own
   package; in a Skyrim place the modal (start, duration) pair covers 14 to 93% of its sleepers (Whiterun 50%, Riften
   27%, Windhelm 44%, Morthal 14%), median about 50%. Ours is 86% to 100%.
3. **Our people do nothing because nothing is placed for them to do.** In Skyrim a "Sandbox" package is how a person
   acts: the template allows eating, sleeping, conversation, idle markers, sitting and special furniture and forbids
   wandering (Skyrim.esm PACK template Sandbox: inputs Allow Eating/Sleeping/Conversation/Idle Markers/Sitting/Special
   Furniture true, Allow Wandering false, Energy 50). Within its radius the person uses what is placed: sits on chairs,
   uses sweep, browse, warm-hands, farming markers, forges, grindstones. Skyrim places per resident about 2 idle
   markers (patrol markers left out), 3 to 5 seats and 1.3 beds (1.8 / 5.4 / 1.5 in cities, 2.1 / 4.2 / 1.25 in towns,
   1.6 / 3.1 / 1.3 in villages) and 0.7 (cities) to 2.3 (villages) pieces of work furniture. Ours: Helstrom 0 idle
   markers for 110 people, Ashgate 2 (warm hands) for 15, Teel-Fen Weir 0 for 5, the camp at m11-m63 1 for 5 (plus 2
   patrol), Jal-Veesa 8 for 22 (3 sweep, 5 look-far; 7 patrol markers left out). Our "wander" is the same copied Sandbox
   (SolitudeTempleMinister0x8) at a radius of 512 to 1024 round one point: in a bare radius it stands.
4. **The smith was locked at 10 am by our own routine.** Helstrom's smith Meshu-Ka works at `exterior` 8 to 11 and in
   MarketSmithy only from 11 to 20 (people.jsonl, routine "work 8 hours 3 exterior; work 11 hours 9 MarketSmithy"). The
   shop door is locked Adept by `lock_doors`, and the only thing that opens a locked owned door by day in Skyrim is the
   owner arriving at a package with "Unlock On Arrival" true (324 of 1,059 sandbox-type packages of settled people; 452
   of 496 eat packages; 315 of 434 sleep packages carry Lock Doors true). The apothecary has the same 8 to 11 outdoors
   stop. Of Helstrom's five traders only the merchant (8 to 12 in his shop) and the innkeeper (24 h) are in their rooms
   at 10. The "3 hour outdoors then indoors" shape comes from the days stage (section 5 of place-routines): it must not
   apply to a person with a shop.
5. **Skyrim keeps most buildings open, and the lock is on the inner door.** Reached by a load door from outside, a city's
   buildings by kind (this run; the earlier lockstudy had the same shape): inns 9 of 9 public, temples 14 of 14 public, halls
   18 of 20 public, jails 9 of 10 public; homes 60 of which 29 (48%) have a locked inner door (11 Novice, 10 Apprentice, 3
   Adept, 5 key-only), 8 public; shops/workplaces 35 of which 16 (46%) locked (14 Apprentice or Adept). Towns: homes
   24 with 5 locked (21%); farms 10 with 3 (30%, all Novice); village homes 3 with 0. Street-side (exterior) doors are
   locked in 3 of 60 city homes. Every building in the city table is owned. So a visitor at any hour finds inns, temples,
   halls, jails, guild halls open, and roughly half of homes and shops closed until their owner is in.
6. **The lock level follows wealth and the key is in the household's pockets**: already measured (routines-and-locks.md)
   and already built (`tools/places/stock/doors.py`). It is not the fault; the missing open hours are.
7. **Helstrom's homes sleep on bedrolls.** 42 of its 55 sleep spots are `AshlanderBedrollL`, in houses of reed. Skyrim
   uses a bedroll for beggars, soldiers' camps, bandit camps, giant camps and Orc hide huts, and CommonBed or UpperBed
   in every house (Skyrim places 1.25 to 1.5 bed spots per resident in towns and cities, mostly CommonBed01/L/R and
   double beds, 2 spots).
8. **Guards are "Guard" in Skyrim.** Of settled people measured, guards are 39 named (hold captains, a few unique) and
   396 generic; soldiers 1 named, 440 generic; bandits 356 generic of 357. Everyone who works at a trade is named: 61
   of 72 merchants, all smiths, innkeepers, trainers, bards, jarls, stewards, housecarls, apothecaries, priests,
   fences, farmers, miners, lumberjacks, children; residents are 258 named and 198 generic (town and city crowds, miners'
   and camp hands). The people who are always generic: guards, soldiers, bandits, Forsworn, vigilants, caravan guards,
   hostile mages, and the crowd of a stronghold or mine. In ours every one of 110, 22, 15 people is named, including
   14 guards at Helstrom (Okeem-Zuul, Hulun-Kesh, ...), and Ashgate's 14 cutters.
9. **Most of Skyrim's settled places are small and have almost no indoor life**: farms 1 building and 3 people, mills 1
   to 2 buildings, mines 1 to 4, villages 1 to 5, towns 4 to 10 buildings, capitals 7 to 16, cities 12 to 44 (median 34)
   enterable doors (exterior load doors with a destination). A town's buildings carry a service in 39%, a city's 52%
   (town-life section 7), 86 to 88% a named person; services and signs are the player's reason to enter.

## 2. Skyrim by kind of place (measured 2026-12-04; people at game start)

Measured by `python -m tools.places.skyrim_populations` from Skyrim.esm, Update, Dawnguard, HearthFires and Dragonborn
(a later file's record wins). A place is a location record and everything under it; a person is a placed actor of a
person race that is not deleted, not disabled at the start and not dead. Each Civil War garrison is counted once, for
the side that holds the hold at the start. Quest-gated people are dropped, and hostile people (bandits, Forsworn,
vampires and the like) are counted only as a camp's occupants. Outdoors means placed in an exterior cell.

| Kind of place | Places | People min / median / max | Middle half (the usual range) | Outdoors min / median / max | People per interior (median) |
|---|---|---|---|---|---|
| City (Whiterun, Solitude, Windhelm, Markarth, Riften, Raven Rock) | 6 | 37 / 103 / 112 | 89 to 108 | 14 / 36.5 / 41 | 3.4 |
| Hold capital (Dawnstar, Falkreath, Morthal, Winterhold) | 4 | 15 / 27 / 37 | 22 to 31 | 3 / 10 / 13 | 2.6 |
| Small town (Riverwood, Ivarstead, Rorikstead, Dragon Bridge, Shor's Stone, Karthwasten, Skaal Village) | 7 | 7 / 11 / 17 | 10 to 13 | 0 / 2 / 6 | 2.2 |
| Village (Stonehills, Darkwater Crossing, Kynesgrove, Tel Mithryn, Thirsk) | 5 | 5 / 8 / 10 | 7 to 8 | 0 / 2 / 6 | 3.8 |
| Orc stronghold | 4 | 7 / 8.5 / 12 | 8 to 10 | 0 / 0 / 0 | 3.2 |
| Military camp (one side) | 16 | 10 / 10 / 11 | 10 to 11 | all outdoors | no interior |
| Fort (soldiers) | 17 | 0 / 12 / 19 | 0 to 17 | 0 / 12 / 19 | |
| Farm | 12 | 1 / 3 / 5 | 2 to 4 | 0 / 1 / 3 | 3.0 |
| Mill or sawmill | 5 | 1 / 3 / 4 | 1 to 3 | 0 / 0 / 2 | 1.5 |
| Mine | 4 | 3 / 4 / 8 | 3 to 6 | 1 / 1 / 1 | 1.8 |
| Standalone inn | 2 | 3 / 3 / 3 | 3 | 0 | 2.2 |
| Hunter's or fisher's camp | 4 | 1 / 2 / 2 | 1 to 2 | 0 / 1 / 2 | |
| Bandit camp (all occupants) | 37 | 2 / 7 / 27 | 5 to 15 | 0 / 3 / 9 | 7.0 |
| Forsworn camp (all occupants) | 9 | 2 / 11 / 21 | 7 to 15 | 2 / 6 / 19 | |

Most people are indoors: the median share outdoors is 37% in a city, 36% in a hold capital, 18% in a small town, 29% in
a village and 42% on a farm. Skyrim keeps 2 to 4 people per enterable interior. No settled place outside a city has a
resident who attacks on sight; a camp of people who do is a bandit camp. The most people any small working place holds
(a farm, a mill, an inn, a hunter's or fisher's camp) is 5, and the most of them outdoors is 3; Left Hand Mine's 8, over
four interiors, is the most any place without a hall holds. Docks, lighthouses and caravans carry no people of their own.

### Guards

Measured 2026-12-24 from the same five files (`guards_at_start.json`, written by `python -m tools.places.skyrim_populations`):
each placed guard whose enabling marker is on at a new game's start, so the garrison of the side that does not hold the
place is left out. People of the city's guard faction who are no guards (the Companions, a visiting commander) are left out too.

| Place | guards | other residents | guards for each | doors to interiors |
|---|---|---|---|---|
| Solitude | 30 | 72 | 0.42 | 49 |
| Whiterun | 32 | 60 | 0.53 | 41 |
| Windhelm | 27 | 54 | 0.50 | 28 |
| Riften | 33 | 77 | 0.43 | 45 |
| Markarth | 38 | 58 | 0.66 | 23 |
| Raven Rock | 12 | 25 | 0.48 | 14 |
| Falkreath | 11 | 18 | 0.61 | 12 |
| Dawnstar | 10 | 27 | 0.37 | 16 |
| Morthal | 9 | 16 | 0.56 | 10 |
| Winterhold | 3 | 12 | 0.25 | 7 |
| Riverwood, Rorikstead, Ivarstead, Shor's Stone, Dragon Bridge, Kynesgrove, Darkwater Crossing | 2 to 4 | 4 to 14 | 0.21 to 0.75 | 2 to 7 |
| Karthwasten, Stonehills | 0, 1 | 7, 7 | | 6, 2 |

By their packages, each of Riften's three gates has a guard outside at all hours, and one inside by day and another by
night; its keep has four at the jarl's side and on patrol in each shift, its jail four. Morthal, a hold capital, has two at
posts and two on patrol in each shift, and a jailer. Of the cities' 160 guards 70 have a sleep package of their own, by day or
by night; 82 have none and stand or walk their post at all hours; 8 take their packages from a template and are not counted. Riverwood's three and Rorikstead's two all walk a patrol.

### The rule each of our kinds takes

The table lives in code, `tools/places/populations.py` (RULES), and both checks read it: the record check fails a
place record over its ceiling, and the place check fails a drafted place over its ceiling, over 4 people per interior,
or with more people outdoors by day than its kind allows. A place's number is the top of its usual range unless a
quest, a story or a service needs more, and it is never above the ceiling.

| Our kind (by kind, drawn tier and disposition) | Skyrim type | Usual | Ceiling | Outdoors by day | Why this type |
|---|---|---|---|---|---|
| City, metropolis tier | City | 90 to 108 | 112 | at most 45% | a seat of power the size of Solitude or Windhelm |
| City, large-city tier | City, its low end | 37 to 85 | 112 | at most 45% | Raven Rock to Windhelm |
| City, small-city tier (and seat) | Hold capital | 22 to 31 | 37 | at most 45% | a regional city is what a hold capital is |
| Town (and seat) | Small town | 10 to 13 | 17 | at most 45% | a market town of 4 to 8 interiors |
| Village (and seat) | Village | 7 to 8 | 10 | at most 50% | a few households round one trade |
| Hamlet | Village, its low end | 5 to 7 | 8 | at most 50% | a handful of houses |
| Outpost, ferry, lighthouse, station, peak | Small working place | 3 to 4 (2 to 3 with no house) | 5 | at most 3 | a waystation, weir or landing is the size of a farm or a mill |
| Farm, homestead, estate | Farm | 2 to 4 | 5 | at most 3 | one household and a hand or two; Skyrim has no bonded estate, so the farm is used |
| Logging camp, quarry | Mill | 1 to 3 | 4 | at most 3 | worked like a mill |
| Mine | Mine | 3 to 6 | 8 | at most 3 | most of its people underground |
| Fort, keep, prison | Fort or military camp | 10 to 17 | 19 | not limited | soldiers only |
| Camp, outpost, lookout or cave held by people who attack on sight | Bandit camp | 5 to 7 | 15 | at most 3 | the rest in the camp's building |
| Tribal camp that is friendly or wary | Orc stronghold | 8 to 10 | 12 | at most 50% | a walled camp of one people, calm to a stranger |

People per interior: at most 4, except in a hostile camp and a garrison. A quest person placed at the place when the
game starts counts in its number, but a hostile quest person counts only at a hostile place.

### Ours against it (2026-12-04, before the cuts)

102 of our place records were over their kind's usual range, and 28 of them over the ceiling: all 10 towns (20 to 34),
12 villages (11 to 14), the 3 small cities (38 to 40), 3 estates, Bell Station, Marque Landing and the outposts of 6.
Of the drafted places, Helstrom held 113 with its quest people, over the ceiling by one; it has 54 interiors, so at 2.1
people a room its density is in range (an earlier count of 13 interiors was wrong). Jal-Veesa held 22 against a ceiling
of 17; Ashgate Landing 8 against 5; Reed-Sill Weir and Teel-Fen Weir 5 each, all of them outdoors, against at most 3;
Karsh-Naal 12 with its quest people, 7 of them outdoors by day, against at most 3. The cut list, place by place, is in
[populations-cuts](populations-cuts.md).

## 3. A person's package stack (Skyrim, measured)

Packages per person: city 3.1, capital 2.8, town 3.6, village 3.9, farm 2.9, mill 5.1, mine 3.6, Orc stronghold 3.1,
military camp 1.3 (one template package), bandit camp 1.9 (patrol 1.0 plus sandbox 0.45). Mix per person (templates):

- City: Sandbox 0.89, Sleep 0.57, Eat 0.48, Travel 0.19, Patrol 0.18, SitTarget 0.17, SandboxMultiLocation 0.06, Sit 0.05,
  SandboxWorking 0.03, UseIdleMarker 0.03.
- Town: Sandbox 0.93, Sleep 0.65, Eat 0.63, SandboxWorking 0.26, Travel 0.15, Sit 0.13, Patrol 0.13.
- Village: Sandbox 1.03, Eat 0.87, Sleep 0.64, SandboxWorking 0.41, SandboxMultiLocation 0.21, CarryAndDropItem 0.13.
- Mill: Eat 1.64, Sandbox 0.91, Sleep 0.73, SandboxWorking 0.45, plus Activate, ActivateSpecialFurniture,
  CarryAndKeepItem, CarryAndDropItem (the sawmill's lever, log and board).
- Farm: Eat 0.87, Sandbox 0.68, Sleep 0.55, SandboxMultiLocation 0.16 (the farm's idle-farming markers).
- Mine: Sandbox 1.0, Eat 0.85, Sleep 0.6, Travel 0.3, SandboxWorkingMultiLocation 0.2 (pickaxe markers).
- Guards: Patrol on a chain of linked PatrolIdleMarkers (1,625 patrol markers placed), a fixed post by an XMarkerHeading or
  SoldierWallIdle, two 12 h shifts; soldiers of a camp: one template (CWFortSoldierMasterTemplate) and SitTarget at the
  fire.

Locations: Sandbox packages name a placed marker (`LocationTarget`, 334 of 544 distinct packages, radius median 512, max
2,048), a cell (128, radius 0: the person's own room), or the editor location (79, median 512). Sleep: a target ref (the
owned bed, radius median 100, 107 packages), the cell (44), editor location (79, median 500). Eat: a marker or a table
(median 256), the home cell (97), editor location (41, median 500). SandboxWorking radius median 512. SandboxMultiLocation
carries 3 to 4 locations, radius median 225 (the multi-spot day of farmers, beggars, miners). Whole-package schedule
anatomy: sleep start hours of settled sleepers (city / capital / town / village / farm): 0:00 for 62 / 54 / 56 / 30 /
71%; 20:00 to 23:00 for 20 / 31 / 38 / 52 / 24%; the rest 1:00 to 6:00 and daytime shifts; durations 8 h (62% of city
sleepers), 6 h (22%), 7, 4 and 12 h (5% each). The package minute is nearly always unset (587 of 631): starts are whole
hours. So Skyrim's synchronisation is broken by (a) each person having their own package records with their own
durations, (b) different distances from the bed, (c) the NPC's own walk time, (d) the engine, not measured here, and
(e) most of the day not being on the clock at all: a Sandbox with no hours is the fallback (DefaultSandboxHomeowner,
DefaultSandboxEditorLocation512) that fills every gap.

Door behaviour is in the packages, not the door: Sleep (Whiterun Braith's, the template ours copies) carries Lock Doors
true and Warn Before Locking true; Sandbox, SandboxWorking and Eat carry Unlock On Arrival (true on 31% of sandbox-type
packages, 91% of eat packages, 100% of the shop-service packages sampled that carry the 0x1 "offers services" flag).
Door-lock flags in PKDT are rare (8 of 725).

Sandbox furniture use: the person uses the nearest unclaimed matching furniture or idle marker in the radius: chairs and
benches (Eat and Sit templates seat them; SitTarget names the one), bar leans, wall-lean markers (213 placed), counter
leans (75), sweep markers (421 sweep markers, 36 sweep-patrol), browse (310), farming (117), warm-hands (101 plus 65 stand and
crouch), look-far (90), reading (54), prayer (31), study (28), child play (46), play flute, lute, drum, drinking at the
inn (8), drunk (17). Outside the inn the most placed work furniture is the cooking pot (142), grindstone/sharpening wheel
(88), tanning rack (69), chopping block (69), armor workbench (61), alchemy workbench (52), mining markers (617),
woodpile (42).

## 4. Shops, locks, enterable buildings and signs (Skyrim)

- A vendor is open the hours its faction's VENV says (7 or 8 to 20 for most; 0 to 24 for smiths at an outdoor forge and
  innkeepers), and the shopkeeper's package puts the person at the counter for the same hours. Hours and the person agree.
- Shops in cities: 46% have a locked inner door; the lock is opened by the keeper's arrival (see section 3) and closed
  by sleep. No shop locks by day with its keeper at his counter.
- Services indoors: 75% in cities, 73% in towns (town-life section 7); outdoors only the forge, stall, tanning rack and
  carriage driver.
- Signs: not re-measured; the recipe already has trader signs (Ashgate's disc, `place-interiors`).
- Trespass: the hold's CrimeFaction trespass fine 5; homes and shops are owned, so entering while locked needs a key,
  lockpick or the owner's arrival.

## 5. Naming (Skyrim)

Named (Unique with a name): every merchant of a shop, smith, innkeeper, trainer, bard, jarl, steward, housecarl, healer,
priest, fence, farmer, lumberjack, miner of a mine, child, and a resident of a household. Generic ("Guard", "Soldier",
"Bandit", "Forsworn"): guards (396 generic, 39 unique captains), soldiers (440 of 441), bandits, Forsworn, vigilants and
caravan guards, giant camp hands, hostile mages, and about 40% of residents (198 of 456), who are the crowd of a city's
marketplace, docks and mines. Counts: 2,077 people with a role in settled units: 638 named, 1,439 generic; without guards, soldiers, bandits, Forsworn and hostiles, 854 civilians of whom 216 (25%) are generic.

## 6. Ours, measured the same way (as built)

| Place | People | Roles | Sleep (start, h) | Eats | Day (wander/work) | Beds / bedrolls | Seats | Work furniture | Idle markers (patrol left out) |
|---|---|---|---|---|---|---|---|---|---|
| Helstrom | 110 | 90 residents, 14 guards, 6 service | 95 at 0 for 7; 10 at 10 for 11 (night guards); 4 at 22 for 11 | 7 (95), 18 (89), 9, 20, 21 | wander 8 for 10 (89); wander 20 for 4 (89); work 8 for 12 (4) | 55 spots: 42 bedrolls, 13 beds | 33 | 7 | 0 |
| Jal-Veesa | 22 | 15 residents, 3 guards, 4 service | 19 at 0 for 7; 2 at 22; 1 at 10 | 7 (19), 12 (7), 18 (15) | wander 20 for 4 (15); 8 for 4 / 8 for 10 | 17 spots, 2 bedrolls | 10 | 9 | 8 (3 sweep, 5 look-far) |
| Ashgate Landing | 15 | 14 residents, 1 cook | 15 at 0 for 7 | 7 (15), 18 (14) | wander 8 for 10 (14); wander 20 for 4 (14); 1 work | 15 bedrolls (13 L, 2 R) | 1 | 3 (spit, pot, chopping block) | 2 (warm hands) |
| Teel-Fen Weir | 5 | 2 residents, 2 guards, 1 apothecary | 3 at 0; 1 at 10; 1 at 22 | 7 (3), 18 (2) | wander 8 for 10 (2); 20 for 4 (2) | 6 (3 beds, 3 bedrolls) | 1 | 2 | 0 |
| Weir camp m11-m63 | 5 | 3 residents, 2 guards | 3 at 0; 1 at 10; 1 at 22 | 7 (3), 18 (3) | wander 8 for 10 (3); 20 for 4 (3) | 6 bedrolls | 1 | 1 | 1 (warm hands) |
| Tribal camp m2-m68 | 8 | 6 residents, 2 guards | 6 at 0; 1 at 22; 1 at 10 | 7 (6), 18 (6) | work 8 for 4, 12 for 4; wander 12 for 6, 8 for 4, 16 for 2 | 12 spots, 9 L + 3 R bedrolls | 13 | 3 | 2 warm hands, 2 search-body |

Side by side:
- Ashgate Landing (15) against camps and mills and farms: 1.4 to 2.5 times a military camp (median 11, all of whom are
  the camp's soldiers) and 2 to 5 times a farm or mill; the same as the largest Skyrim village (13). It has the one
  stall and the fire; Skyrim's camps put 6 to 9 idle markers and 4 to 8 bedrolls for 10 people, ours puts 2 and 15.
- Helstrom (110; 96 residents, 14 guards) against cities: its residents are at the top of the range (Skyrim cities 29 to 93,
  median 71; Riften 93) but this is the place's record, a capital of 110; its buildings (19 homes and 3 public rooms by `doors.kinds`, plus the smithy and shops) against cities' 12 to 44 enterable doors; its idle markers 0 against a city's 21 to 52 outdoors and 0 to 128
  inside (median 106); seats 33 against 133 to 659 (median 372): 0.3 seats per resident against Skyrim's 5.4.
- Weirs and the guard camp (5 to 8 people) against small camps, farms and villages: people in range (farm 1 to 7, village 2
  to 13); idle markers 0 to 2 against a farm's 3 to 18.
- Names: 100% named; Skyrim names 75% of its civilians and 9% of its guards (39 of 435).
- Doors: only Helstrom, Jal-Veesa, Ashgate's barge and the m13-m65 hut have locks, all by `lock_doors`; hours are
  not tied to package unlock flags.

## 7. Morrowind (sourced where a source is named; what stays unsourced is listed last)

UESP (en.uesp.net, app.uesp.net, content*.uesp.net, cs.uesp.net), Fandom and the Imperial Library refused every fetch
(403 or 402), and a browser-disguised request was refused by the permission system, so none of those pages was read:
only their search-result summaries were. No Morrowind.esm or corpus is on this machine, so nothing below is measured.

Sourced:
- **No daily schedules by design; packages are Wander, Travel, Follow, Escort, Activate.** Wander has a distance (the
  area), a duration in hours, a time-of-day byte and eight idle slots of per-idle chances; UESP "Morrowind Mod:Mod File
  Format/AI Package Fields" (https://app.uesp.net/wiki/Morrowind_Mod:Mod_File_Format/AI_Package_Fields) and "Morrowind
  Mod:AIWander" (https://en.uesp.net/wiki/Morrowind_Mod:AIWander), via search summaries; MWSE docs, tes3aiPackage: wander
  `distance`, travel `targetPosition`, follow `targetActor`, `duration` in game hours
  (https://mwse.github.io/MWSE/types/tes3aiPackage/, read in full).
- **Wander needs a radius above zero (UESP recommends over 100), and an NPC given Wander with no path grid stands
  still** (Nexus forum thread 5775002 and the UESP Wander Package page, cs.uesp.net/wiki/Wander_Package, via search
  summaries): the same fault as ours, an NPC with a radius and nothing to walk to or use.
- **Vanilla cities were thought lifeless enough that modders added schedules**: Living Cities of Vvardenfell puts many
  NPCs on four-time-of-day schedules (home at night, bars, shopping, walking by day) (UESP Morrowind Mod:Living Cities,
  https://en.uesp.net/wiki/Morrowind_Mod:Living_Cities, via search summary); Morrowind NPCs Go Home (Celediel) and
  NPC Schedules (Grumpy) do the same on a smaller scale (Nexus morrowind/mods 45525, 54662, 48584, via search).
  The vanilla game's own NPCs therefore did not do this.
- **Trespass and locks:** unlocking or trying to unlock an owned door or container is a crime; entering, or opening a door
  that began locked, is not; unowned locks carry no bounty; many locked homes in Vvardenfell are empty (UESP
  Morrowind:Crime, https://app.uesp.net/wiki/Morrowind:Crime, via search summary).
- **Guards:** Imperial Legion guards and the Great Houses' guards (Hlaalu, Redoran, Telvanni) are factions of guards by
  type (UESP Morrowind:Guards, https://en.uesp.net/wiki/Morrowind:Guards, via search summary: its stat table). Whether
  each guard is "Guard" or a named person was not stated in what I could read.
- **Balmora**, read in full from a walkthrough (https://www.ataniel.org/morrow2a.htm): 36 trainers (the author's count),
  "several" merchants, 2 transport (silt strider and a Mages Guild teleporter), 2 enchanters, 5 guild or gang halls
  (Thieves Guild, Fighters Guild, Mages Guild, Morag Tong, Camonna Tong), the Tribunal Temple, House Hlaalu, named homes
  (Hlaalo Manor, Caius Cosades's), 3 ancestral tombs. UESP's guide names four districts: High Town, Commercial District,
  Labor Town and Fort Moonmoth (https://en.uesp.net/wiki/Morrowind:Guide_to_Balmora, via search summary). So a
  Morrowind town of this size offers dozens of services, with the services spread across homes, guild halls and a temple.
- **Vivec** is eight or nine cantons, each four levels except the Foreign Quarter; Delyn and St. Olms are commoners'
  residence cantons; Redoran Canton "hosts many services" (UESP Lore:Guide to Vivec and Morrowind:Vivec Temple, via
  search summary).

Not sourced, and not to be relied on: counts of people, enterable buildings and locked doors per Balmora, Vivec,
Ald'ruhn, Sadrith Mora or any village; services by kind beyond Balmora's list; whether guards carry personal names. These
need the game's data (Morrowind.esm, which we do not hold) or the UESP city pages, which this tool cannot fetch: a lane
with a browser, or the owner, can paste "Morrowind:Balmora", "Morrowind:Vivec (city)" and "Morrowind:Guards" if wanted.

What it teaches, drawn from the sourced facts only: Morrowind's towns were not lively by schedule (modders had to add
it); they were worth walking for the density of services and named people (Balmora's 36 trainers, five halls and a temple
for a town of that size) and for what people said. Ours already follows the service density (R34). Where Morrowind had a
fault, Wander with nothing to use, ours has the same one.

## 8. The design: rules a recipe can follow and a check can test

Each rule carries its Skyrim number. The rules go into `town-life.md` as rules 28 to 38 and `place-routines` links to
them; the code is in `tools/places/draft/people.py` and the `people` stage unless noted.

**R28 People per place.** The place record's population is an upper bound, cut to Skyrim's range for the kind unless the
story needs the people: a camp or outpost 6 to 11 (military camps 10 to 11), a farm, mill, mine or landing 1 to 5, a
village 4 to 9 (median 7), a town 10 to 20, a hold capital 21 to 44, a city 42 to 100 residents plus guards. Ashgate's 15
exceeds every Skyrim village (13): make it 8 (gang-master, cook, six cutters). Check: `draft check` warns above the kind's
maximum and fails above 1.25 times it unless `draft.plan.people.why` gives a story reason.

**R29 Beds.** 1.0 to 1.3 bed spots per resident, one spare in the inn. A house gets CommonBed or UpperBed (double = 2);
bedrolls only in tents, camps, guards' barracks, the Chainbreakers' safe house and for beggars. Helstrom's 42 bedrolls in
its homes become beds. A camp's people eat at the fire, never at a tent bedroll.

**R30 Bedroll placement (Skyrim's practice).** In a military camp 4 to 5 bedrolls for 10 soldiers stand in or against
tents, none at the fire; bandit camps put bedrolls within a few metres of the fire, one per bed-user; a beggar's sits by
a wall or bench (Narfi at Ivarstead). Skyrim places no lone bedroll beside a shrine or altar. Teel-Fen Weir's bedroll
by the Hist tree moves to the side of a hut or lean-to, with the Hist's ring left to the minder. The check reads each
bedroll's nearest of tent, hut, fire, wall and sacred thing and fails one whose nearest is sacred. (The distances are
Skyrim practice from reading its camps, not measured here.)

**R31 A day, staggered.** Each person has their own start and length from a hash of their id: night rest starts 22:00 to
2:00 (0:00 for about 60%, 22 or 23 for 25%, 1 or 2 for 15%) and lasts 6 to 9 hours (8 most); breakfast 6 to 8, dinner 18 to
20, an inn visit 19 to 23 for 2 to 4 hours for the inn's share (15, 26, 50%). At most 40% of a place's people (six or more)
share one (start, duration), except a household sharing a bed (Skyrim: Whiterun 50%, Riften 27%, Windhelm 44%, Morthal
14%). Package minutes stay unset (Skyrim 93%). `draft check` fails above 40%.

**R32 Package stack per role** (each a copy of a vanilla package of the template, a record):
- Resident: Sleep at the bed, two Eats, a Sandbox (radius 512) with or without hours, and a SandboxMultiLocation (3 to 4
  markers, radius 225 to 800) for a day that moves.
- Worker (smith, tanner, carpenter, net-mender, sap-worker, boatman): Sleep, Eat, SandboxWorking at the station for 11 to 13
  hours from 7 or 8, radius 256 to 800, Unlock On Arrival true; a worker with a room works in it all shift.
- Shopkeeper: Sandbox or SandboxAndKeepEyeOn at the counter for the shop's hours, Unlock On Arrival true; breakfast at home
  at 6; dinner at the inn at 20 for 4 hours (Lucan, Belethor). Never an outdoor stop within the shop's hours.
- Innkeeper: one 24 hour SandboxWorking at the bar and no Sleep; the barmaid sits or leans.
- Guard: Patrol over a chain of 6 to 21 markers for a 12 hour shift, Sleep in the barracks for the other 12; a post guard
  stands at one XMarkerHeading.
- Child: play 7 for 12 hours at a play marker, eat 6, rest 0 for 8. Beggar: SandboxMultiLocation over 3 to 4 markers,
  radius 128 to 256, bedroll from 4 for 5.
- Eat copies a package with Unlock On Arrival true (91% of Skyrim's); ours copies one set false.

**R33 Idle markers and furniture per person.** Per resident at least 1.5 idle markers (patrol markers apart; Skyrim 1.6 to
2.2), 3 seats (3.1 to 5.4), 1 bed spot (1.25 to 1.5) and 0.7 to 2 pieces of work furniture; a third of a village's or camp's
markers outdoors; every fire has a warm-hands marker and a seat, every stall a browse marker, the jetty a look-far marker.
Markers lie inside the radius of the sandbox meant to use them and on the walking mesh. `check people` fails below half
the floor. Kit in our profile that suits marsh people: SweepIdleMarker, BrowseIdleMarker, IdleFarmingMarker,
WarmHandsIdleMarker (and Stand, Crouch), LookFarMarker, PrayerIdleMarker and King of the Murkmire's PrayCrouchedSandboxMarker
(the Hist), SitLedgeMarker, SitCrossLeggedMarker, PickaxeMining markers, WoodChoppingBlock and the Cypress block,
CraftingTanningRackScaleMarker, CraftingCookingPotSmArgonian, CraftingCookingFireSpit, CraftingSmelterArgonianMarker,
the blacksmith's wheel, anvil and workbench, NPCCarpentersWorkbench, HammerTableMarker and HammerWallMarker, the alchemy
workbench, WoodPileCypress, King of the Murkmire's ALPARustic chair, bench and bed set, and ArgonianLakeHouse's
`00GV_FishRack`. Gap: no held mod has an NPC fishing, net-weaving or rope-making idle (`ALPAClutterSpinningWheel` is
clutter, not furniture; a Nexus search is owed and was not done). Until one is found use SitCrossLegged or SitLedge with a
net beside it for mending, the chopping block for reed-cutting, the tanning rack for drying fish, the carpenter's bench for
boat work, and LookFar for watching the water.

**R34 Enterable buildings and locks.** A city has 12 to 44 enterable doors (median 34), a hold capital 7 to 16, a town 4 to
10, a village 1 to 5; every one holds a named person by day or a service (86 to 88%, none empty in a town or city). Inns,
temples, halls, jails and guild halls are public and unlocked. Homes: about 48% locked in a city, 21% in a town, 0 to 30%
in a village or farm, level by wealth (built). A shop's inner door is locked Adept, and the keeper's package begins
inside the shop with Unlock On Arrival true so it is open for its hours. New: `doors.py` leaves the kind's unlocked share
of homes unlocked (Helstrom locks all 19 homes (2 Novice, 14 Apprentice, 3 Adept, routines-and-locks.md), against a city's 48%: unlock about 9, keeping the elder's, the
council's and the rich ones locked). Check: no trader outdoors within their shop's hours; locked share within 15 points of
the kind's.

**R35 Signs.** Every shop and service building shows a sign on its street side naming the trade by shape (Ashgate's trader
disc is the model); a place with more than four buildings has a sign for each service building. Services are half of a
city's buildings and 39% of a town's.

**R36 Naming (Skyrim's practice).** Named: everyone with a trade or service, a household's people, children, leaders.
Generic: every guard, soldier, bandit and hostile, and the crowd with no trade of a mine, dock or camp, at most 25% of a
place's civilians. Change for guards: all called "Guard" (a captain or a story guard is named). Change for others:
Ashgate's cutters without a quest and the weirs' watchers are generic "Reed-Cutter" and "Weir-Watcher"; the cook, the
gang-master and anyone a quest names keep names.

**R37 Scenes and hellos (measured, section 11; rule).** Skyrim's town life is two things, both records: (a) a Sandbox
package allows conversation (Allow Conversation is true on every Sandbox, SandboxWorking, Eat and Sleep template
measured), so two people standing or sitting near each other play conversational gestures with no words; (b) per
town a set of two-person text scenes (section 11). For ours: place idle markers and seats in pairs, 1.5 to 3 m apart, at
a third of a place's stops, so the Allow Conversation behaviour has someone to talk to (check: at least one pair per 6
residents), which costs nothing beyond R33. Overheard scenes are not taken until the owner rules (call 4).

**R38 Way through locked doors for testing.** Recommend: a chest in the proving ground (`ArgoniaProvingGround.esp`, test-only,
never shipped) holding every room's key, which `lock_doors` already makes ("<room> Key"), laid by one form list; no script,
and nothing in the player's game changes. The console's `tcl` and `player.additem <key id from formids.json>` also work.
Modders use the Skeleton Key and "open all locks" spells; the chest is the cheaper record.

## 9. New work in the generic builder and scripts (record before script)

1. `draft/people.py` `days()`: staggered starts and lengths from the id hash (R31), shop people kept in their cell in shop
   hours, no outdoor 8 to 11 stop for a trader, the stacks of R32 (data in the draft stage, no script).
   `People.cs` kinds to add: `sandbox_multi`, `sit`, `use_idle_marker`, `work_station`, each a copy of a vanilla
   package, a record. Pick an Eat package with Unlock True.
2. People count by kind (R28) and `named: false` with a `generic_name` per role in `lookups.json` (R36); `identities`
   accepts it.
3. A `place-interiors` step laying idle markers and seats at each person's stops to the floors of R33 (placed refs, no
   script).
4. `stock/doors.py`: unlocked share by kind; bed for bedroll swap by building; bedroll position check (R29, R30, R34).
5. The key chest in the proving ground (R38): a form list and a chest, records.
6. Checks: people count, staggering share, shop hours against location, idle and seat floors, locked share, generic share.
Estimate by place, in lane-hours of work plus a build (an assumption, not a measurement): Ashgate 1, Teel-Fen Weir 1, the
weir camp 1, tribal camp 1.5, Jal-Veesa 2, Helstrom 6 to 8; tool and recipe work (items 1, 2, 4, 6) 8 to 10 once, item 3
about 3.

## 10. The calls that are truly the owner's

1. How many people Ashgate and the other camps hold. The record's 15 is the story's; Skyrim's number for the kind is 6 to
   11. Recommendation: Ashgate 8 (gang-master, cook, six cutters), the others by R28; Helstrom's 110 stays, since its
   96 residents sit inside Skyrim's city range of 29 to 93 plus guards.
2. Who is unnamed. Recommendation: guards, levy and the crowd hands as R36 says.
3. Teel-Fen Weir's bedroll by the Hist. Recommendation: move it to a hut's side and keep the Hist's ring for the minder;
   if the owner meant a pilgrim, name the pilgrim.

## Recommendations

- Edit one doc: `docs/research/skyrim/town-life.md` (rules 28 to 38); `place-routines` links to it. No new file.
- Keep the reader: it ran in 14 s over all five masters. It could be added as a `Build` command `people-study`.
- Biggest effect for least cost, first: stagger days, put the smith and apothecary in their rooms 8 to 20, and place idle
  markers and seats at fires and work spots; then cut the camp populations.

Covered: Skyrim.esm, Update.esm, Dawnguard.esm, HearthFires.esm, Dragonborn.esm (every settled place by script), our six
places' people.jsonl and refs, tools/places/people.py, the skills place-routines and place-people, town-life.md,
routines-and-locks.md, npc-ai.md · Skipped: Morrowind (UESP 403, no data held), scenes and hellos (counted only), package
conditions, Tropical Skyrim overrides (it does not change NPCs), Khajiit caravans and hunter camps (not keyed locations),
signs by service (not measured), per-furniture marker counts (not decoded).

## 11. Scenes and hellos in Skyrim (measured 2026-12-02 from the five masters)

Method: every SCEN and DIAL record of Skyrim, Update, Dawnguard, HearthFires and Dragonborn read by script (2,141 scenes,
19,844 topics); a scene's quest and actor, phase and action counts. Not measured: what starts a scene (its quest's stage,
alias and package conditions are Papyrus and quest data; only 0.02 start conditions per scene sit on the scene itself), so
"triggers and times" are not stated, and a scene's length in seconds is not stated (voice files are not read).

- **A town's conversations are two-person scenes**: of the 777 scenes in `Dialogue<Place>` quests, 726 have 2 actors, 35 have
  3, 6 have 5; on average 4.4 phases and 5 actions (about 5 spoken or timed beats); 469 carry flag set 7, 154 set 3. Scenes
  that play their lines carry no timer and no package action here (a scene takes its actors by quest alias).
- **Scenes per place** (Dialogue and quest scenes belonging to the place; actors average; phases average): Whiterun 70
  (2.0; 5.0), Solitude 91 (2.6; 4.4), Windhelm 47, Markarth 74, Riften 140, Dawnstar 28, Falkreath 24, Morthal 24, Winterhold
  47, Riverwood 26 (2.1; 4.5; the named ones are RiverwoodSceneGerdurHod and RiverwoodSceneSigridAlvorCabbage), Ivarstead 14,
  Rorikstead 21, Dragon Bridge 9, Shor's Stone 6, Karthwasten 15, Kynesgrove 26, Darkwater Crossing 8, Stonehills 4, Tel
  Mithryn 19, Narzulbur 21, Mor Khazgur 4, Dushnikh Yal 10, Old Hroldan 2. These include quest scenes; the share that are
  quest-started rather than ambient is not separated. Of all 2,141 scenes 213 sit in start-game-enabled quests.
- **World-interaction scenes**: 31 `WI*` scenes (a room rented, a craft item made, a tavern scene, WITavernSceneAScene,
  WITavernPlayerSits), 3.8 actors on average. The dog hello scene is DialogueGenericDogHellosScene.
- **Hellos**: 439 `HELO` topics with 6,687 responses across 406 quests: nearly every speaking person has their own; the
  shared one, DialogueGenericHello, is 3 topics and 61 lines. **Idle chatter**: 220 `IDAT` topics with 2,196 responses and
  47 `IDLE` topics with 713 responses; DialogueGenericSharedInfo carries 49 shared lines. Goodbyes: 203 topics, 1,303
  responses; rumours 23 topics, 51 responses. Scene dialogue is 8,801 `SCEN` topics with 10,807 responses, 3,354 topics (3,630
  responses) in the `Dialogue*` quests.
- So each town has about 5 to 20 person-to-person scenes (a place's own scenes in Riverwood 26 across 14 people, Whiterun 70
  across 47), a hello per named person, and idle chatter lines from the shared topics.

**For ours.** Text scenes need the quest form's `play_scene` and `scene` lines (quest-form.md lines 26 and 78), a block the
owner approved for the main quest's spoken scenes only (blocks.md line 80); town chatter would be a new use of it, so it is
the owner's to rule (call 4). Cost if taken: authoring 3 to 5 two-person scenes per city or town (about 5 beats each, by
`talk-write`), 1 to 2 per village, none for camps; build: the scene lines are in the form already, so the new work is an
ambient trigger (a start by proximity, the two persons at their stops: a record via a quest alias and a start condition) and
a once-per-day limit, about one lane-day of tool work and one lane-day per city of writing; our unvoiced scene lines show as
subtitle text only if the player's subtitle setting is on (not verified here). Hellos: our people already greet by the
`greeting` line kind. The cheap equivalent, taken now in R37, is the Allow Conversation behaviour with paired markers.

## 12. The Nexus search owed in R33 (NPC idles and furniture for Skyrim SE)

Searched (WebSearch, summaries only; Nexus pages were not opened, so version and requirements are to be read before use):
- **Fishing.** No mod gives NPCs a general fishing activity. Closest: AI Overhaul (nexusmods.com/skyrimspecialedition/mods/21654)
  whose changelog adds a fishing marker, a rod and a fishing package for a named NPC and puts 300+ idle markers round
  vanilla cities; Fishing gear for NPCs by SPID (mods/63934: fishing pole, trap and slaughterfish on a curated list);
  fishing-rod animations so NPC rod poses look right (mods/70117); player fishing mods (Art of the Catch, skyrim/mods/65613,
  reported broken in SE; CS' Fishing Nets, mods/96720). Recommendation: do it ourselves by a package (a SitLedge or
  LookFar marker at the jetty plus the CC Fishing rod, ccBGSSSE001-Fish.esm, which the profile already carries) rather than
  adopt a mod; or take mods/63934's SPID gear for the rod. Risk: placed markers alone are often ignored by NPCs; a
  package must name the marker (Nexus forum thread 7710758, via search).
- **Weaving, spinning, loom.** No NPC-use mod found. Spinning wheels and looms in mods are crafting stations or static
  clutter (mods/24750 and 6369, Weaving Loom station; Cloaks of Skyrim places static spinning wheels; "Sewing Basket and
  Spinning Wheel" station mods). Recommendation: use King of the Murkmire's `ALPAClutterSpinningWheel` as a dressing piece
  with a stool and a SitCrossLegged marker beside it (the person sits and the wheel is the scene); no new animation.
- **Net-mending, rope-making.** None found (the searches returned player fishing and net items only). Recommendation: as in
  R33, SitCrossLegged or SitLedge beside a net heap.
- **Washing, cooking, chores.** Immersive Laundry (skyrim/mods/58084: clotheslines and laundry tubs; assets reusable) and a
  needs and cooking mod for the player (skyrim/mods/36898). Skyrim itself has the cooking pot, spit and the stir animation
  (CraftingCookingPotSm, CraftingCookingFireSpit) which our profile uses. Recommendation: the vanilla pot and spit for
  cooking; laundry only if the owner wants the tub; no chore mod needed.
- **General NPC life.** NPC Animation Remix (OAR) (mods/63471: idles by time of day and place, e.g. looking into the
  distance, swatting insects), Dialogue Animation Remix (mods/64420: dialogue gestures by personality and role), Inn idle
  markers (mods/122746: 6 to 12 markers an inn), Spouse schedule expansion (mods/8742), Immersive Citizens - AI Overhaul SE
  (referenced by mods/35910's patch listing; its own page not seen). Player-side marker use: mods/27833 and mods/53902
  (spell placing invisible sit, lay, read and pray markers). Recommendation: NPC Animation Remix is the one worth reading
  for ambient idles (it adds idles to the NPC's own animation graph and needs no records of ours); Immersive Citizens and AI
  Overhaul rewrite vanilla NPCs' packages, which our new people do not use, so they add nothing for us.
- **Frameworks and whether we hold them.** Open Animation Replacer, Pandora (the behaviour engine, replacing Nemesis and
  FNIS) and animation-queue-fix are in the MO2 profile (`~/.argonia/stack/MO2/mods/open-animation-replacer`, `pandora`,
  `pandora-output`, `pandora-xpmse-patch`); DAR and FNIS are not. So any OAR animation pack would run; no new idle
  animation is needed to build R33 from vanilla markers.

## 13. Signs by service in Skyrim (measured 2026-12-02)

Method: every placed static, movable static and activator whose base editor id says "sign", "banner", "plaque" or
"shingle" in the exterior cells of the five masters, deduplicated (3,482 hits, most of them banners and road signs), then
the 63 named shop and inn signs matched to the nearest exterior load door of the same worldspace within 43 m, with the
height of the sign over the door's origin. Limits: the nearest door is the sign's building only when no other door is
nearer; doors' origins sit at the sill; 87 named sign refs exist, 63 of them are shop, inn or service signs the rest being
way-posts (SignWRPost01 and kin), the East Empire sign and dock street signs; and signs without "sign" in their name
(banners that mark a hall) are not service signs and are left out.

| Service | Signs | Distance from the nearest street door (m): min / median / max | Height over the door sill (m, median) |
|---|---|---|---|
| Inn or tavern (Candlehearth, Bee and Barb, Winking Skeever, Silver-Blood, Four Shields, Frostfruit, Dead Man's Drink, Vilemyr, Braidwood, Moorside, Old Hroldan, Frozen Hearth, Windpeak, Nightgate, Honningbrew and Black-Briar Meaderies, Ragged Flagon, Bannered Mare, Drunken Huntsman) | 27 | 1.0 / 5.2 / 17.1 | 1.7 |
| Blacksmith (Riverwood, Whiterun, Windhelm, Riften, Raven Rock) | 10 | 2.8 / 9.0 / 24.9 | 2.3 |
| Alchemist and aromatics | 9 | 1.2 / 3.2 / 22.6 | 2.0 |
| General goods and trader | 5 | 2.5 / 3.7 / 3.8 | 0.7 |
| Stables | 2 | 1.6 / 3.4 / 5.2 | 1.6 |
| Fishery | 2 | 1.6 / 1.7 / 1.8 | 2.8 |
| Fletcher, pawn shop, bits and pieces, raiments, orphanage | 5 | 0.6 / 3.7 / 6.9 | 1.5 to 3.1 |

- A sign hangs 1 to 5 m from the door of the building it names (50 of 60 within 10 m; median 5.1 m), 0.7 to 3 m over the
  sill (a hanging sign about head height to over the lintel: 1.5 to 2.3 m for most), on the building's street face so
  it reads head-on along the street. There is about one sign per inn, smithy, apothecary and general shop, one per
  trade, not one per building of the town; the outdoor forge, trainers, temples, jails, guild halls and homes have no
  sign (a hall has a banner; city and hold banners are another 2,500 refs of banner models, not signs).
- Against the trade count: 63 service signs against 88 interior trade services in cities and towns (town-life section 7),
  about 0.7 a service (the outdoor forges, stalls and the Guilds' halls carry none). The rule below rounds to one a
  trade building.

R35 stands, with the numbers: one sign for each inn, smithy, apothecary, general or other shop, each hanging 1 to 5 m
(median 3.5 for a shop, 5 for an inn) from its street door at 1.5 to 2.5 m over its sill, facing the street; none for a
home, trainer's room or hall (a banner for a hall); a place of 5 or more shops has all of them signed. Ashgate's trader disc
at 2.9 m to the beam top, 3.3 m from the piling, is consistent. Check: `check signs` counts signed trade buildings against
trade buildings and measures the distance and height per sign.

## 14. Owner call added

4. Overheard town scenes (section 11): Skyrim has 5 to 20 two-person scenes a town; ours has none, and the quest form allows
   scenes for the main quest only. Recommendation: do not take them now (a camp or village has little to say; the cost is
   one lane-day of tool work plus a day of writing per city); take the cheap part (paired markers so people stand and talk
   in gesture) in R37; revisit when Helstrom's walk-through says it is still lifeless.

Covered (added): Skyrim.esm family scenes, topics, signs and doors by script; web search summaries for Morrowind (Balmora
walkthrough read in full, MWSE package docs read in full) and for the Nexus idle and fishing mods · Skipped (added): every
UESP, Fandom and Imperial Library page (fetch refused), Nexus mod pages (summaries only), Morrowind measurements.
