# Research records

Research is written here as JSON and built into the database by `tools/newworld/build_db.py`, so parallel
researchers never write the same table. Each file holds `{"records": [ ... ]}`; each record fills the row its `id`
names. Rebuild after writing: `/home/ubuntu/.argonia/venv/bin/python -m tools.newworld.build_db`.

## Grounding

- Read the repo's lore first: `story/lore/README.md` (the router and sourcing rules),
  `story/lore/black-marsh-province.md`, `story/lore/extrapolation/argonia-4e201-state.md` (what the province is like in
  4E 201), `story/lore/tribes.md`, `story/lore/topics/lost-peoples.md`, the city dossiers (`story/lore/<city>.md`), the
  region dossiers (`story/lore/regions/`), and `story/lore/extrapolation/settlement-register.md`.
- UESP: the MediaWiki API with the User-Agent `ElderSoulsArgonia-research/1.0` (plain page fetches are refused):
  `https://en.uesp.net/w/api.php?action=query&prop=extracts&explaintext=1&redirects=1&format=json&titles=Lore:<Name>`;
  to find a page, `action=query&list=search&srsearch=<name>&srnamespace=130&format=json`. Look up every place and
  region name; most Project Tamriel names have no page, and saying so is a finding.
- Era: 4E 201. Earlier facts are history; never present a 2E (ESO) political state as current.
- Tier every statement: `CANON_EXPLICIT` (stated by a source), `CANON_DERIVED` (follows directly), `EXTRAPOLATED`
  (reasoned from canon, the region, comparable places and the 4E 201 state), `AGENT_INVENTED` (made up to fill a gap,
  consistent with all of the above). Where canon is silent, extrapolate: what would this place logically be in 4E
  201, given its kind, its culture, its region, its neighbours on the map and what similar places are like.
- Cite: every note lists its sources (`kind` one of `uesp`, `dossier`, `extrapolation`, `map`, `reasoning`).
  `reasoning` names the facts it reasons from in `title`.
- No Nordic element reaches the player through what we add (decision 0006). Nothing is levelled to the player
  (decision 0035): danger is fixed by place.
- Prose: plain, concrete, present tense for 4E 201, for a reader who knows nothing of the setting. No filler.

## Place record (`places/<batch>.json`)

```json
{"id": "<place id from the database>",
 "name": "<the map's name; for an unlabelled or bracketed place, a name of ours: AGENT_INVENTED, for what is found there>",
 "place_kind_id": "<only if the research changes the kind, e.g. an unlabelled triangle that is a fort>",
 "status": "inhabited | garrisoned | abandoned | ruined | occupied | sunken | seasonal",
 "held_by": "<who holds or haunts it now>",
 "population": 0,
 "footprint_radius_m": 0,
 "siting": "riverbank | coast | island | lakeshore | inland | hilltop | swamp | seabed",
 "danger_band_id": "D0..D5 (the strength of what lives inside: docs/design/danger.md)",
 "importance": "5 shapes the province, 4 major, 3 regional, 2 local, 1 local colour",
 "summary": "<two or three sentences>",
 "lore_page": "Lore:<Name> or null",
 "statement_tier_id": "<the tier of the place's identity as a whole>",
 "aliases": [{"alias": "...", "source": {"kind": "uesp", "title": "Lore:X", "locator": "Lore:X"}}],
 "influences": [{"faction": "The Xeech-Leel", "role": "state | governs | guards | hall | presence",
                 "what": "<plain words: what its hand in the place is>", "spaces": ["<space id>", "..."],
                 "tier": "CANON | EXTRAPOLATED", "source": "<lore page and section, or the owner's ruling>"}],
 "the_state": {"xeech-leel": {"text": "<the party here: relation, views, politics, who serves it and how they are treated>",
                              "people": [{"name": "...", "job": "...", "trade": "<their people-source trade>",
                                          "household": "<household id>"}],
                              "hooks": "...", "tier": "EXTRAPOLATED", "source": "<lore section, story page>"},
               "toh-reel-ka": {"text": "<the order here: whether anyone, their cover, what a player meets by standing>",
                               "people": [], "hooks": "...", "tier": "EXTRAPOLATED", "source": "..."}},
 "notes": [{"aspect": "overview", "text": "...", "tier": "EXTRAPOLATED",
            "sources": [{"kind": "uesp", "title": "Lore:Helstrom", "locator": "Lore:Helstrom",
                         "url": "https://en.uesp.net/wiki/Lore:Helstrom", "section": "History"}]}],
 "terrain_needs": [{"id": "flat-pad", "radius_m": 200, "why": "the city's built area"}],
 "demographics": {"basis": "planned", "reasoning": "<how its people differ from its region's, and why>",
                  "counts": {"ArgonianRace": 26, "DarkElfRace": 3, "KhajiitRace": 2},
                  "why": {"DarkElfRace": "<who they are and why they live here>", "KhajiitRace": "<...>"}},
 "gives": [{"kind": "trainer", "detail": "Expert Alteration trainer", "count": 1},
           {"kind": "combat-boss", "detail": "the smugglers' captain", "count": 1, "reward": "boss-chest"},
           {"kind": "boss-chest", "detail": "the captain's chest in the stern cabin, with ...", "count": 1, "sharp": true}]}
```

Every place carries every field above (aliases and terrain needs may be empty lists), and one note for each of
these aspects: `overview`, `history`, `present`, `people`, `economy`, `faith`, `look`, `dangers`, `hooks`
(1-3 sentences each; `look` and `source` only for a place without a design of its own: for the others both are written by
the build from the place's row in `newworld/sources/styles/place_designs.jsonl`; a ruin's `economy` says what it once was and what draws people now) and `source` (2-5
sentences: the main source place and its mod, what it holds that matters (its buildings, each interior by what it
is, doors, water, notable containers), how it serves this place and what must be added or changed for the record to
be true; where it does not fit, say so and name the better-fitting alternate source; read from
`python3 -m tools.newworld.place_card --mined <place>`). The atlas shows it as "Built from".

Influences (`place_influence`): who has a hand in the place, one row per body and role. `state` is the body whose
banner the place carries at its ways in, its seat and its civic buildings; `governs` decides day to day (`held_by`
says it in prose; `"faction": "none"` when nobody runs the place); `guards` is the body whose people man its watch;
`hall` is a body's own building or part, its `spaces` the place's space ids; `presence` is a body there that runs
nothing. `faction` is the body's plain name, as `newworld/sources/art/faction-banners.json` writes it for a faction
with a banner. A place with no influences has not had its runner recorded; the place-research skill says how they
are found.

The state (`place_state`, `place_state_person`): for a place whose people do not attack a visitor, what the
ruling party and its secret order are there, written by the drafter (place-design, The state here). Each entry's
`text` may be "None here, because ...". A person's `trade` and `household` are the ones the people source gives
them; for the secret order the trade is the cover.

Terrain needs (`id`): `flat-pad` (level built ground), `entrance-in-slope` (a bank or rise the entrance is cut into;
give `facing_deg`, 0 north, clockwise), `shore-access`, `island`, `rise` (stands on a mound above the land),
`seabed` (on the floor under the water). Settlements need a `flat-pad` of their footprint; caves, mines and dungeon
ruins with an entrance into the ground need `entrance-in-slope`; places on the water need `shore-access`.

Where the name comes from (`name_from`, every minor place; the rules are docs/design/places-of-wonder.md, "Names"): `{"from": "map"}` for
a name on Project Tamriel's map (with `tweak`, what was changed, where it is not letter for letter), `{"from": "lore", "source": "<page>"}`,
or `{"from": "built", "by": "<who gave it and when>", "language": "jel | ayleid | dunmer | imperial | english", "words": [{"word", "means",
"source"}], "means": "<the whole>", "like": "<a lore name of the same pattern, and its page>"}`. A word may have its own `language`, `person`
for somebody's name. `python3 -m tools.newworld.place_names check` reads it.

Population (people living there in 4E 201, at Skyrim's scale: Solitude has about 70 named residents): an
early estimate, as `footprint_radius_m` is; 0 for a ruin or wild place. Neither binds anybody and no check holds either
to a range: the place as designed and built sets both, and the record is then rewritten to it (`python -m tools.places
demographics recount <place>` for the people, `place-check` step 3 for the radius).

Demographics (who the population are, by the ten playable races: `ArgonianRace`, `DarkElfRace`, `ImperialRace`,
`KhajiitRace`, `WoodElfRace`, `HighElfRace`, `BretonRace`, `RedguardRace`, `NordRace`, `OrcRace`): counts that sum to the
population, started from `python -m tools.places demographics suggest <place>` (the region's shares in
`newworld/sources/demographics/regions.json`, scaled by the place's kind) and set by the place's own facts; a
`reasoning` and a `why` for every race but the Argonians; `strays` (race: reason) only where the people as cast later
differ. A place with no people gives none. The method: `story/design/world/92-demographics.md`.

`symbol_id` (optional): the Atlas symbol, only where lore or the story sets a tier or kind other than the map
glyph's, with the reason in the overview's sources (Helstrom, the capital, is a metropolis; Ashgate Landing, a work
camp of the Owing, is a camp).

Discovery (`place_discovery`, `tools/newworld/discovery.py`): every place but a city, a town and the proving ground is
a marvel of its own. What it is stands in its row of `newworld/sources/styles/place_designs.jsonl`, and the record only
marks one of its gives `sharp`, the one to go there for. Beside the fields of every design
(docs/design/province-silhouettes.md), a minor place's row has:

| Field | What it says |
|---|---|
| `what` | the headline under its name, in two to seven plain words |
| `landmark` | the one odd thing found only there, in one sentence |
| `overworld` | how large it is above the ground, and of what: the kind is a rough guide only |
| `under` | `{"scale": "none, small, large or sprawling", "text": "what is under it"}`, whatever the size above |
| `approach` | what a player sees, hears or smells on the way in |
| `water`, `plants`, `ground` | how it stands with each |
| `custom` | something its people do that a stranger gets wrong |
| `now` | what is going on there |
| `surprise` | what waits that the outside does not tell |
| `sense` | its sound, light or smell |
| `offers` | what a player carries away or learns |
| `apart` | how it differs from its nearest neighbours, by name |
| `trick` | `{"mass", "odd", "under", "does", "takes"}`, a few words each: no two places of the province share one |
| `quest_needs` | `[{"quest", "needs"}]`: the people, things, rooms and ways that a quest uses there, which the place has to have |
| `new_pieces` | what a kit has to make for it |

`trick`, `quest_needs`, `story_needs` and `blocks_owed` stand in `newworld/sources/styles/place_checks.jsonl`, a row a place; the
tools read the two files joined (`place_designs.rows`).

No field speaks of tolls, tallies, records, clerks, weighing or dues, and none promises that a thing of the place moves.
The build derives its role (early help, waypost, early warning or later goal) with the reason, and the Atlas shows it all.
What each has to be is docs/design/places-of-wonder.md, with worked examples that pass and fail.

## Gives

`gives` lists what the place gives the player as gameplay. Leave out local colour, quests and factions. A place can
list several kinds, and several of one kind.

- `kind` is an id from `give_kinds.json`. Its groups are travel, trade, craft, train, rest, blessing, resource, loot
  and combat.
- `detail` is specific: name the skill and tier of a trainer, the schools a spell vendor sells, the ore of a vein,
  the plant of a harvest and the foes of a fight, and a seller's (`trader-*`) goods the player can use (place-research,
  step 8; `python3 -m tools.newworld.seller_lint`).
- `count` is how many, 1 or more.
- A travel give (`boat-stop`, `coach-stop`, `rootworm-stop`) is a stop of the travel network: its detail says who
  serves it and where; the stop and its routes are in `newworld/sources/travel/network.json`, and the build rejects
  a stop give the network does not hold, or a stop with no give (docs/design/travel-network.md). No place promises
  map fast travel.
- A combat give (`combat-foes`, `combat-boss`, `combat-creature`) needs a `reward`. The reward is the id of a loot
  give that the same place also lists: `boss-chest`, `treasure`, `gold-hoard` or `unique-item`. A boss needs a
  boss-chest, a gold-hoard or a unique-item.
- A friendly lived place gives no `combat-foes` or `combat-boss` where its people live: a fight in what is under it has
  `"setting": "interior"`, and its dangers note says who fights there. A hostile or
  abandoned place gives no service. A second loot store is the reward of its own fight. A trade needs people; an
  `ore-vein` needs a mine, quarry, pit or seam the record names (`tools/newworld/record_check.py`).
- A combat give at a settlement (city, town, village, hamlet, outpost) names its `setting`: `interior` (it lives in
  a dungeon-like interior of the place), `provoked` (the place's own people, who fight only when provoked) or
  `nearby` (an encounter just outside it, on the way in). A creature fight in its waters needs none.
- A `nearby` fight names where it stands: `spot` (in the record's words: "the opened cairn on the near bank"),
  `bearing_deg` (0 north, clockwise) and `distance_m` from the place's centre, beyond `footprint_radius_m`. Its
  reward give carries `setting: nearby` too and lies with it. Example:
  `{"kind": "combat-foes", "detail": "smugglers landing on the south bank at night", "count": 3, "reward":
  "treasure", "setting": "nearby", "spot": "the south bank where the smugglers land", "bearing_deg": 180,
  "distance_m": 120}, {"kind": "treasure", "detail": "the smugglers' cache", "count": 1, "setting": "nearby"}`.
- A loot give's detail says where and what kind of store it is ("the captain's chest in the stern cabin"), never
  its tier.
- The build rejects an unknown kind, an empty detail, a combat give without its reward, a setting on any other
  give (but a nearby fight's reward), a nearby fight without its spot, and a spot on any other give.

The reward's tier is the place's reward band (the higher of the way in and what lives inside; docs/design/danger.md),
never the player's level; the scale (`newworld/sources/stock/scale.json`, `danger_tier`) turns a band into a tier:

| Band | Combat | Reward tier |
|---|---|---|
| D0 | none, or in an interior | T1 Common |
| D1 | foes, creatures | T1 Common (iron, steel, hide) |
| D2 | + a boss | T2 Sound (steel, imperial, orcish weapons) |
| D3 | as D2 | T3 Fine (dwarven, elven, scaled) |
| D4 | as D2; a gold-hoard fits | T4 Rare (glass weapons, ebony armour) |
| D5 | as D2; a unique-item fits | T5 Precious (ebony weapons, glass armour) |

## Deliverable in Skyrim

A note promises only what Skyrim's own systems deliver: records, AI packages, scripts on activators and triggers,
and weather, light and sound records. The engine does not have these, so no note promises them:

- Water: no currents or flow that push the player or boats, no tides, no waves that rise or fall, no rising water
  or floods, no swimming hazard beyond drowning when the breath runs out.
- Terrain: no collapsing ground, sinking mud, quicksand or terrain that changes during play.
- Weather: no storm that comes when the story calls for it, only weather records chosen by region and chance. No
  seasons.
- Fire and plants: no fire that spreads and no plants that grow or die during play.
- People: no routine beyond AI packages (rest, eat, work, sandbox, patrol at set hours). No crowds that trade with
  each other and no prices that move with supply.
- Creatures: no herds that migrate and no breeding. Foes respawn only when a cell resets.
- Building: nothing is built or destroyed during play except by enabling and disabling placed references. No
  machine works: no winch, crane, diving bell, lift or moving ship.
- Structure: every building, interior, cellar, tunnel or flooded hall a note names is in the place's design
  (`place_designs.jsonl`) and can be made from its kits, or is in its source place; nothing contradicts the record's `siting`.

## Region record (`regions/<batch>.json`)

```json
{"id": "<region id>", "summary": "...", "landform": "...",
 "elevation_floor_m": 1.0, "elevation_summit_m": 20.0, "roughness_m": 1.0, "cliff_share": 0.05, "wetness": 0.8,
 "biome": "...", "climate": "...", "culture_id": "<the culture most of its places share, or null>",
 "danger_band_id": "D1..D5 (its baseline away from roads and towns)", "statement_tier_id": "...",
 "notes": [ ... one note for each aspect: overview, history, present, people, economy, faith, look, dangers,
            landscape, ecology, climate ... ]}
```

The relief numbers drive the terrain (heights above the one water level, metres): `elevation_floor_m` the typical
lowest dry ground, `elevation_summit_m` the typical highest, `roughness_m` the local relief of hummocks and banks,
`cliff_share` the share of slopes steep enough to be cliffs, `wetness` 0 dry upland to 1 standing swamp. Black Marsh
is mostly low and wet, but not flat everywhere: the north rises toward Morrowind and Cyrodiil, a mesa is flat-topped
with cliff sides, a ridge is a long high spine. Calibration from the earlier terrain work: swamp and lagoon floor
5 m, summit 13-24 m, roughness 0.75-1.2 m; rolling upland floor 7 m, summit 96 m, roughness 4.5 m; the northern
transition floor 10 m, summit 144 m, roughness 7.5 m, cliff share 0.25. Sea regions: give the sea floor depth as a
negative `elevation_floor_m` and the island or coast height as `elevation_summit_m`.

## Culture record (`cultures.json`)

```json
{"id": "<culture id>", "name": "...", "people": "<race, tribe, faction>", "about": "<way of life, building, belief,
 politics in 4E 201: 3-6 sentences>", "why": "<the reasoning that names them: where their places lie, which canon
 places are among them, what the lore says, with sources>", "statement_tier_id": "..."}
```
