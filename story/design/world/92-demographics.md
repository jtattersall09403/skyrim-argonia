# Demographics: who lives where, by race (§81–84)

Who lives in each place of the new world is designed bottom-up. Each region's people are reasoned from the lore and
its places; each place's people are reasoned from its region and its own facts when the place is researched; its
people are cast to that reasoning when the place is drafted, and each person's source actor is found for the race and
sex cast. The province's mix is what the places add up to, counted for reporting; no share is pushed down from a
province target, and no race is put into a place to fill a count.

The data: the region plan, `newworld/sources/demographics/regions.json`; the priors it starts from,
`story/data/sources/demographics/population-priors.json`; each place's entry, `demographics` in its research record
(`newworld/sources/research/places/*.json`); all three loaded into the database (`region_race`, `place_demographics`,
`place_race`). The tool: `python -m tools.places demographics` (the report, `suggest`, `recount`, `actors`). The
recipes: the skill `place-research` writes a region's and a place's demographics, `place-plan` chooses a source that
can serve them, `place-people` casts to them.

## 81. What decides who lives in a place

- era: 4E 201, after the secession, the An-Xileel's fall and Umbriel (story/lore/extrapolation/argonia-4e201-state.md);
- region and tribe territory;
- ports, borders and dependable roads, and the trade that runs on them (the state file's §10.3 gives each outsider
  people's route and reason);
- the place's kind and purpose (a city, a work camp, a tribe's own camp);
- who rules it, and whom they admit (Helstrom licenses a handful of outsiders; the Mine-Burners turn them away);
- migration, bondage and prison history (Thorn's coffles, Blackrose's convicts and their heirs);
- the Hist: a deep Hist settlement and a port city of the same size have different people.

How many people a place has is its designed cast, under the ceiling of its kind (`tools/places/populations.py`, measured
from Skyrim's places); the record's number is an early estimate until `demographics recount` rewrites it to the cast.
Demographics only say who they are.

## 82. The community priors

The r/ElderScrolls demographic maps of Black Marsh, one per race for eight races, are a community estimate, not canon
census data. Their value is spatial: where outsiders gather. They are the first prior; the lore and each place's own
facts decide.

| Population group | Chart headline share |
|---|---:|
| Argonian | 72% |
| Dunmer | 10% |
| Imperial | 8% |
| Khajiit | 5% |
| Nord | 2% |
| Bosmer | 2% |
| Altmer | 1% |
| Redguard | 1% |

The charts divide Black Marsh into seven zones named by their anchor cities (percent, rounded by race, so a row does
not sum to 100):

| Zone | Argonian | Dunmer | Imperial | Khajiit | Nord | Bosmer | Altmer | Redguard |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stormhold, the northern and western border | 75 | 22 | 2 | 2 | 7 | 2 | 2 | 2 |
| Thorn, the north-east | 75 | 20 | 2 | 1 | 3 | 1 | 1 | 1 |
| Helstrom, the deep interior | 97 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| Gideon, the western frontier | 70 | 3 | 22 | 6 | 1 | 1 | 1 | 3 |
| Soulrest, the south-west coast | 60 | 1 | 13 | 19 | 1 | 5 | 1 | 1 |
| Archon, the south-east coast | 79 | 15 | 5 | <1 | <1 | <1 | <1 | <1 |
| Blackrose and Lilmoth, the south | 80 | 3 | 7 | 6 | <1 | 10 | 3 | 1 |

Breton and Orc are absent from the charts; each zone carries a derived 0.5 for both. Bretons farmed rice at
Hereguard Plantation near Lilmoth, one of the few Breton settlements in Argonia (story/lore/lilmoth.md); the lore
gives Orcs no home here, only work (an Orc smith learned slug shaping in Lilmoth), so theirs is a trace of smiths and
sellswords.

The pattern agrees with the lore: the deep interior is overwhelmingly Argonian; Stormhold and Thorn have large Dunmer
minorities, the north the strongest Nord presence; Gideon is the most Imperial; Soulrest is the most mixed and the
most Khajiit; Blackrose and Lilmoth mix Bosmer, Imperial, Khajiit and Altmer into an Argonian majority; Archon has a
Dunmer minority from Tear.

The eight supplied images, by SHA-256: Argonian `0b7b57ffa2034c05aa9733c75ee5a171645adaa017bf91b4b34aff3fc1b2cccb`,
Dunmer `73fd7908ba0f403624c7441f4d91c2ddee6a105246931bff104c200cb60c697d`, Imperial
`fabd0a31bbfcf295932f190f582331202efce6018b055ad66996715e528f427c`, Khajiit
`6f5cb1cfea7b8d5f131b28f4432980204382ffba93df75a3fcc4aef5a2c1c696`, Nord
`abc8974ede41c118a582ab2d8dbf8aae8b6bec1c4c3a2309c490587b4d2e1f95`, Bosmer
`4a35b259553f8f10ec62471f698437cd547f96bc7475368c2d0b45bbbc942679`, Altmer
`8812bf7375fbbecbf7f9af3a4db2656346735dfcb74b0000600d40603368470b`, Redguard
`c239a8ad42e812b99c11bfe211a36bd6ae016969d417ab5aaf60f045a4b340e8`. If the original post is found, its author, link,
date and method are added here; the data changes only if the source corrects it.

### 82.1 The region plan

Each of the 24 regions gives its zone and its own shares of the ten races, every share with why and the lore it
rests on (`regions.json`). The shares describe the region's people as a whole, its city and its camps together, so
they sit below its zone's city figure wherever the region's villages and camps look inward. Where the lore has moved on
from the charts, the lore wins: after the An-Xileel and the Red Year the province is more Argonian than the charts
(Lilmoth rebuilt "wholly Argonian" with a foreign dock; Helstrom licensing only a handful), so the plan's province
total comes to about 88% Argonian against the charts' 72%. Regions with no road, port or trade to bring outsiders
(Aunike Ridge, the Ultherus Swamp) are wholly Argonian; Blackrose's country, where an Imperial prison drew convicts
from every province, is the one region with all ten.

### 82.2 Kinds of place

A place's starting counts (`demographics suggest <place>`) take its region's outsider share, scaled by its kind's
weight against the region's people-weighted mean, so that the region's places together come to the region's shares;
the other races split it as the region splits it, and Argonians take the rest; whole people by the largest remainder.
The weights (`population-priors.json` `kinds`) are measured from Skyrim where Skyrim has the kind: outsiders (all
but Nords) are 0.53 of a Skyrim city's people (all ten races), 0.24 of a town's, 0.41 of a village's or work place's
and 0.09 of a garrison's, so a town weighs 0.45 and a fort 0.17 against a city's 1.0. Black Marsh's villages and
tribal camps look inward, so they take the earlier plan's 0.4 and 0.1; works that hire from anywhere (mines,
quarries, timber camps, a sea station) 0.8; a prison and a pirate crew 1.0.

## 83. A place's own demographics

The suggestion is where a place's reasoning starts, never its answer. The researcher sets the counts by the place's
own facts (a port's foreign dock, a border post's Dunmer quartermaster, a tribe's closed camp, a Dunmer house that
works Argonians bound by Owings), and writes:

```json
"demographics": {"basis": "planned",
                 "reasoning": "<how this place's people differ from its region's, and why>",
                 "counts": {"ArgonianRace": 26, "DarkElfRace": 3, "KhajiitRace": 2},
                 "why": {"DarkElfRace": "<why they live here: their trade, their family's history, who let them in>",
                         "KhajiitRace": "<...>"},
                 "strays": {}}
```

The counts sum to the record's population; every race but the Argonians has its why. A race may appear in a place
outside its region's usual mix whenever the place gives the reason; a Hist-bound village inside a mixed region may be
wholly Argonian. `strays` gives the reason, race by race, where the people as cast later differ from the counts (a
quest's sailor, a house shut this year).

The places drafted before this plan carry `basis: "as-built"`: their people counted as they stand (`demographics
recount <place>`), with a line on how they compare with their region's reasoning; the owner ruled them fine as they
stand (chat, 2026-12-07).

## 84. Casting a place's people to its demographics

The place's demographics decide how many of each race, and its households decide who they are: a Dunmer trading
house is a family under one roof, not three lone Dunmer; a Khajiit sailor who came on a bay-boat and stayed lives with
the Argonian household he married into. Each person who is not Argonian has a backstory that says why they live here,
from the place's reasoning. The person's race and sex are the cast's; their source actor follows: a townsperson of the
held sources of that race and sex (`demographics actors <race> <sex>` lists them across the source bundles, the least
used first), named in the place's `draft.people_from` when the place's own source has none. A Nord actor serves only a
person cast as a Nord. Looks are drawn from the race's own range and voices from its own vanilla set, as for every
person (`place-people`, Looks and voices).

The draft check judges a place's people as cast against its entry: a planned entry within a whole person of each
race's count scaled to the number cast (the rounding of a share to whole people), or a recorded stray; an as-built
entry exactly; a place whose people are cast and whose record has no entry fails until place-research writes it.

The province tally (`python -m tools.places demographics`, the end of its report) adds up what the places say,
planned and as cast, and shows which races are still absent from either. It is a count for reporting; no check fails
on it.

Demographics reach further than the people: architecture, language, services, factions, clothing, boats, food and
quests follow who lives in a place, and a small outsider presence needs its visible reason (a trading house, a
licence, a ship in port).
