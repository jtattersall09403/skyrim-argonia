# Danger

How dangerous each part of Black Marsh is, and what each place holds for it, as four facts in the new world's
database. Danger is fixed geography. The player grows into a band, but no band grows with the player (decision
0035). Each fact is derived with its reason, and the owner overrules any place's facts in one file.

**This page and its one file of numbers, `newworld/sources/danger/bands.json`, are where a danger band is defined.** Everything
else that uses a band reads that file or points here, and says no figure of its own.

## The bands

The tables are written from `bands.json` by `python3 -m tools.newworld.bands write`. To change a number, change it there.
`python3 -m tools.newworld.bands check` fails when a copy, this page or the dungeon guide disagrees with it.

<!-- bands:start (python3 -m tools.newworld.bands write) -->

| Band | What it's like | Foes' level | The player's level |
|---|---|---|---|
| D0 Safe | Inside a city or town: guards keep it. | none | any |
| D1 Settled | Busy roads through the calm coast: wildlife and the odd thief. | 1 | about 5 (1 to 10) |
| D2 Wild | Countryside away from the roads: predators, bandits and tribal hunters. | 10 | about 15 (10 to 20) |
| D3 Dangerous | The deep swamp and the edges of the interior: large predators, outlaw strongholds. | 20 | about 25 (20 to 30) |
| D4 Deadly | The interior heartland and the haunted ruins: Hist-guarded land, undead, the worst of the swamp. | 35 | about 35 (30 to 40) |
| D5 Lethal | The province's heart and its worst ruins: what few travellers come back from. | 50 | about 50 (40 and up) |

The player each is for, by how they build their character.

| Danger band | Level | Health first, no magic | Stamina first, no magic | Mage |
|---|---|---|---|---|
| Settled (D1) | About 5 | 128 health, 112 stamina, climbs 14 m | 116 health, 124 stamina, climbs 16 m | 112 health, 104 stamina, climbs 13 m |
| Wild (D2) | About 15 | 198 health, 142 stamina, climbs 19 m | 156 health, 184 stamina, climbs 25 m | 142 health, 114 stamina, climbs 15 m |
| Dangerous (D3) | About 25 | 268 health, 172 stamina, climbs 23 m | 196 health, 244 stamina, climbs 33 m | 172 health, 124 stamina, climbs 16 m |
| Deadly (D4) | About 35 | 338 health, 202 stamina, climbs 27 m | 236 health, 304 stamina, climbs 42 m | 202 health, 134 stamina, climbs 17 m |
| Lethal (D5) | About 50 | 443 health, 247 stamina, climbs 34 m | 296 health, 394 stamina, climbs 55 m | 247 health, 149 stamina, climbs 20 m |

How hard a dungeon's own dangers hit. Each is set by the middle build for health (stamina first), in armour. `Damage` is before armour. The last figures are how many such hits kill a health-first player / a stamina-first player / a mage in robes.

| Band | An ordinary enemy's good hit | It kills in | A heavy hit: a big creature, a boss | It kills in | A trap that hits squarely |
|---|---|---|---|---|---|
| D1 Settled | damage 17, takes 14 | 9 / 8 / 7 | damage 34, takes 29 | 5 / 4 / 4 | takes 23 |
| D2 Wild | damage 35, takes 26 | 8 / 6 / 5 | damage 69, takes 52 | 4 / 3 / 3 | takes 47 |
| D3 Dangerous | damage 60, takes 39 | 7 / 5 / 3 | damage 101, takes 65 | 5 / 3 / 2 | takes 88 |
| D4 Deadly | damage 107, takes 59 | 6 / 4 / 2 | damage 215, takes 118 | 3 / 2 / 1 | takes 142 |
| D5 Lethal | damage 219, takes 99 | 5 / 3 / 2 | damage 329, takes 148 | 3 / 2 / 1 | takes 237 |

What one good blow of each player does, an ordinary one and then a heavy one:

| Danger band | Health first, no magic: a swing of the sword, then a power attack | Stamina first, no magic: a fully drawn arrow, then the first arrow, from hiding | Mage: a fire spell, then the same spell from both hands |
|---|---|---|---|
| Settled (D1) | 9, then 19 | 20, then 40 | 25, then 55 |
| Wild (D2) | 15, then 31 | 34, then 69 | 31, then 69 |
| Dangerous (D3) | 29, then 58 | 67, then 133 | 60, then 132 |
| Deadly (D4) | 45, then 91 | 98, then 197 | 90, then 198 |
| Lethal (D5) | 69, then 138 | 141, then 282 | 90, then 198 |

How much health to give each kind of enemy, how many good ordinary blows that is (health first / stamina first / mage), and how long it takes:

| Danger band | An ordinary enemy | A strong one, a miniboss | A lesser boss | Each stage of a major boss | A major boss of 3 stages, in all |
|---|---|---|---|---|---|
| Settled (D1) | 45 health, 5 / 3 / 2 blows, 5 to 15 seconds | 130 health, 15 / 7 / 6 blows, 30 to 60 seconds | 240 health, 27 / 12 / 10 blows, 1 to 2 minutes | 185 health, 21 / 10 / 8 blows, 1 to 2 minutes | 555 health, 3 to 5 minutes |
| Wild (D2) | 75 health, 5 / 3 / 3 blows, 10 to 15 seconds | 230 health, 16 / 7 / 8 blows, 40 to 65 seconds | 430 health, 29 / 13 / 14 blows, 1.5 to 2.5 minutes | 330 health, 22 / 10 / 11 blows, 1.5 to 2 minutes | 990 health, 4 to 5.5 minutes |
| Dangerous (D3) | 170 health, 6 / 3 / 3 blows, 10 to 20 seconds | 460 health, 16 / 7 / 8 blows, 40 to 65 seconds | 870 health, 30 / 13 / 15 blows, 1.5 to 2.5 minutes | 690 health, 24 / 11 / 12 blows, 1.5 to 2 minutes | 2070 health, 4 to 6 minutes |
| Deadly (D4) | 270 health, 6 / 3 / 3 blows, 10 to 20 seconds | 770 health, 18 / 8 / 9 blows, 45 to 70 seconds | 1450 health, 33 / 15 / 17 blows, 2 to 3 minutes | 1150 health, 26 / 12 / 13 blows, 1.5 to 2 minutes | 3450 health, 4.5 to 6.5 minutes |
| Lethal (D5) | 410 health, 6 / 3 / 5 blows, 10 to 20 seconds | 1200 health, 18 / 9 / 14 blows, 55 to 70 seconds | 2300 health, 34 / 17 / 26 blows, 2.5 to 3 minutes | 1900 health, 28 / 14 / 22 blows, 2 to 2.5 minutes | 5700 health, 5.5 to 7.5 minutes |

What stands in the country between places, and what a place there pays.

| Band | Creatures' blows, against Skyrim's own | Creatures' health | Hostile creatures, against Skyrim's | Most in one cell | Longest foe | Bands of people: chance in a cell, size, gear | Loot tier |
|---|---|---|---|---|---|---|---|
| D0 Safe | 7.5 for every kind | x 0.6 | x 0 | 4 | 5.0 m | none | T1 |
| D1 Settled | 7.5 for every kind | x 0.8 | x 0.5 | 6 | 5.0 m | none | T1 |
| D2 Wild | x 1 | x 1 | x 1 | 8 | 8.3 m | 1%, 2 to 3, low | T2 |
| D3 Dangerous | x 1.4 | x 1.4 | x 1.5 | 10 | any | 2%, 2 to 4, mid | T3 |
| D4 Deadly | x 2 | x 2 | x 2 | 14 | any | 3%, 3 to 5, high | T4 |
| D5 Lethal | x 2.8 | x 2.8 | x 2.5 | 18 | any | 4%, 4 to 6, high | T5 |

<!-- bands:end -->

More that goes by band, each kept where it is used: how far apart encounters stand
([ecology](ecology.md), "Encounter spacing"), what a landmark's reward must be worth
([landmark-rewards](landmark-rewards.md)), and what goods a tier holds (`newworld/sources/stock/scale.json`).

## The player each band is for

**Never judge a danger against 100 health and 100 stamina.** That is a level 1 character in the first minutes of the
game. A thing is judged against the player its band is for, in the tables above, and how that player has built their character matters as much as their level. The owner's words
(chat, 2026-12-30): "D5 should be instant death to a level 1 player, and a decent challenge to a player of equivalent
level to a Skyrim end-game player."

A playthrough is cut into fifths, and each fifth is given a band:

| Fifth of a playthrough | Level | Band |
|---|---|---|
| First | 1 to 10 | D1 |
| Second | 10 to 20 | D2 |
| Third | 20 to 30 | D3 |
| Fourth | 30 to 40 | D4 |
| Last, and after it | 40 to 50 and over | D5 |

- **The levels are an estimate,** from guides and what players say of their own games, read as search summaries on 2026-12-30. The main
  quest is usually finished at about level 30 to 40, and players who do most of the game end at 50 to 65. One player was
  level 23 after 30 hours, and an average PC player had put in 75 (Todd Howard, 2012). Early levels go by faster than later ones, so the first
  fifth is the shortest in hours.
- **Health and stamina** start at 100 each, magicka too, and each level adds 10 to one of them
  ([UESP: Attributes](https://en.uesp.net/wiki/Skyrim:Attributes), read as a search summary). Where those points go depends on the build:

| Build | Of every ten points | What it's taken from |
|---|---|---|
| Health first, no magic (a warrior) | 7 health, 3 stamina | A [suggested build](https://gamerguides.com/skyrim/guide/character-creation/suggested-builds/legendary-breton-build) with no magicka has about 500 health and 300 stamina at about level 61, which is two to one |
| Stamina first, no magic (an archer, a thief, a two-handed fighter who lives by power attacks) | 4 health, 6 stamina | Our estimate. Some players put [3 to 2 or more into stamina](https://steamcommunity.com/app/489830/discussions/0/4676423350587062338) until it reaches about 200, and then turn to health, so late in the game this build may have more health and less stamina than the table says |
| Mage | 6 magicka, 3 health, 1 stamina | Players' advice of [3 magicka to 2 health](https://steamcommunity.com/app/489830/discussions/0/4676423350587062338), with a little for carrying and running |

- **Plenty of players mix them,** and fall between the three.
- **Which one to design for.** The dungeon figures are set by the build in the middle for health, stamina first. Then look at the
  other two. A warrior can take one or two more hits. A mage in robes dies in nearly as many at the start, in about half as many from D3, and from D4 a boss's heavy blow kills them outright. That's
  allowed: they fight from a distance, and have protective spells, healing and helpers. A trap must not be the end of every mage each time, so its figure stays under
  a mage's full health in every band.
- **Climbs** go by stamina, so the archer gets far higher than the warrior, and the mage barely higher than at the start. A climb
  that everybody has to make may be as high as the health-first player gets unaided, which the mage reaches with one potion or spell. The guide
  has the figures by band ([dungeon-design](dungeon-design.md), section 1). A wall that's meant to work one way is a little higher than the stamina-first player of the band climbs with
  nothing drunk. Somebody with potions still gets up it, and that's allowed.
- **Armour.** Skyrim takes 0.12% off a blow for each point of armour, and 3% more for each piece worn, up to 80%
  ([UESP: Armor Rating](https://en.uesp.net/wiki/Skyrim:Armor_Rating), read as a search summary). How much a band's gear really gives
  has not been measured. The working figures are 15% in D1, 25, 35, 45, and 55% in D5. They're used for both builds without magic, though light armour
  probably gives less. A mage is counted in robes with no protective spell up, so with none.
- **None of this is levelled to the player.** The figures are for the designer. A D5 place is the same at level 1 and at level 60
  (decision 0035).

## How long a fight lasts

The tables above give the damage of the player's blows in each band and the health to put on a dungeon's enemies. They are counted in this order: first the damage of one good blow, then how many of those a fight should take, and then the health.

**The damage of a blow.** Skyrim multiplies a weapon's damage by its skill and its perks: (base + what the grindstone adds) x (1 + skill / 200) x (1 + perks)
([UESP: Base Damage](https://en.uesp.net/wiki/Skyrim:Base_Damage)). The UESP pages in this section were read as search summaries on 2026-12-30, because the site refused the pages themselves.

| Figure | Where it's from |
|---|---|
| The sword and the bow of each band | Measured from Skyrim's own records: the weapon of the band's loot tier, iron, steel, elven, glass and ebony (`newworld/sources/stock/power.json`) |
| Arrows: 8, 10, 16, 18 and 20 | UESP. [Iron, steel and elven](https://content1.uesp.net/wiki/Skyrim_talk:Archery), [glass](https://en.uesp.net/wiki/Skyrim:Bolt) and ebony. That an arrow is added to the bow before the multiplying is one editor's sum on a talk page |
| Perks: 20% for each of five ranks | [UESP: Armsman](https://en.uesp.net/wiki/Skyrim:Armsman) |
| A power attack does twice the damage | [UESP: Damage](https://en.uesp.net/wiki/Skyrim:Damage). The summary showed the row of the table without its heading |
| An arrow from hiding does twice the damage | [UESP: Sneak](https://en.m.uesp.net/wiki/Skyrim:Sneak). A perk makes it three times, and that isn't counted |
| Fire spells: 25 (Firebolt), 40 (Fireball), 60 (Incinerate) | [UESP: Destruction Spells](https://en.uesp.net/wiki/Skyrim:Destruction_Spells). Two perks add 25% and then 50% |
| A spell from both hands does 2.2 times as much, for 2.8 times the magicka | [UESP: Magic Overview](https://en.uesp.net/wiki/Skyrim:Magic_Overview) |
| The skill, perks and tempering of each band's player | Our estimate. Skill 25, 45, 60, 80 and 100. One perk rank to five. Tempering of 0, 1, 3, 6 and 10 points, between a mod author's "+1 for Fine up to +10 for Legendary" |

**How many blows, and how long.** These are ours. They're set by the sword of the health-first player, whose blows are the smallest, and the other two need fewer but land them more slowly. A blow every 3 seconds or so lands on an ordinary enemy, and one every 5 on a boss. For the archer against a boss it's 8 seconds and for the mage 7, because they have to get away first. No fight has been timed.

**What there is to compare it with.**

- The hydra at the end of our main quest has 2,750, 2,000, 1,250 and 500 health in its four stages, 6,500 in all, before its severed heads. A major boss of a Lethal place has a little less by the table.
- Creatures in the mods we hold, [measured](../research/dungeon-design/v2/skyrim-measured.md): a River Troll of level 26 has 500 health, a griffin of level 35 has 1,196 and the Alpha Dreugh, level 40, has 1,590.
- Skyrim's own dragon priests of level 50 have 1,490 ([UESP](https://en.uesp.net/wiki/Skyrim:Dragon_Priest)).

**What isn't in it.** Difficulty is counted as Adept, where [the player's damage isn't changed](https://www.nexusmods.com/skyrim/mods/13198?tab=docs). Whether the combat mods we play with change the damage of a blow hasn't been measured. Neither has how often a blow lands. Both are in [the plan for the next big session](../phases/next-big-session.md). Enchantments, poisons, bleeding and helpers shorten a fight, and missing lengthens it.

**None of it follows the player's level.** Somebody who comes back at level 50 to a Settled place finds it easy, and that's what the levels are for.

## What stands between places

**Is what stands between places right by this?** Yes, and nothing has to change. A D5 predator's blow is 147, which kills a
level 1 character at once, armour and all. Of the level 50 players that D5 is for, it kills the stamina-first one in five blows, the
health-first one in seven and a mage in robes in two. A giant's does it in three, four and two. In D2, D3 and D4 a predator takes four or five for the stamina-first player. So one creature's blow keeps pace with the player and does not outrun them. What makes the
higher bands deadlier is that there are more creatures, bigger ones, and each lives longer. A dungeon's own enemies and
traps are set harder than that, by the second table. `tools/newworld/ecology/toughness.py` checks the creatures against these players.

## Sources and tables

- `tools/newworld/danger.py` sets each cell's bands (`cell.natural_band_id`, `cell.danger_band_id`, `danger_why`).
- `tools/newworld/place_danger.py` sets each place's facts (`place_danger`: disposition, strength, reach, reward,
  each with its reason) and each encounter near a settlement (`place_encounter`: its cell, strength and reward,
  each with its reason). `build_db` runs both after the roads and the travel network are in.
- `newworld/sources/danger/owner.json` holds the owner's overrules, `{place_id: {disposition?, strength?, reach?,
  reward?, why}}`. `build_db` keeps them and marks the row `by: owner`.
- The place record's `danger_band_id` is the researched strength inside; a combat give at a settlement names its
  `setting` (`newworld/sources/research/FORMAT.md`).
- The bands' names and foes' levels are copied into the table `danger_band` from `bands.json`; the dispositions are `disposition`.

## Ground: what roams a cell

1. The natural band is the country before anyone tames it: the depth into the province from its outer edge (under
   4 cells D2, under 10 D3, under 16 D4, deeper D5), moved one band toward the region's researched baseline when
   two or more from it. Sea cells take their region's baseline near a coast and one band more (at most D3) beyond.
2. Only a city or town makes ground Safe (D0): its cell, and a metropolis's or large city's eight neighbours.
3. Elsewhere one thing lowers a cell, the strongest of: a major road through it, two bands; a minor road, one band;
   a village, or a garrisoned fort or keep, one band. Never below D1, and the lowerings do not add up.
4. Hamlets, outposts, farms, mines, stations, ferries and camps change nothing: their people live with the
   country round them.

## The four facts of a place

1. **Ground**: its cell's band.
2. **Disposition**: friendly, wary, hostile or abandoned. Occupied places, outlaw camps and ruins held by people
   are hostile; a ruin, wreck or empty village whose fight is beasts or the dead is abandoned (or empty, with no
   fight). A lived place whose people fight only when provoked (a give with `setting: provoked`, or notes that turn
   strangers away) is wary; a tribal camp is wary unless its own people attack. Everyone else is friendly.
3. **Strength inside**: a city or town is safe inside, whatever surrounds it. A friendly or wary place takes its
   cell's natural band: people who live in lethal land are formidable. A hostile or abandoned place with a fight is
   at least its natural band, and one worse when the fight ends at a boss or its foes hold a dungeon, cave or
   wreck (at most D5). An empty place is its natural band. Any of these is raised to the researched band when that is higher, and never lowered to it.
4. **Reward**: the higher of the way in and the strength inside. The way in is the worst ground on the calmest way
   from the network: a travel stop or a road, the place's own cell included (a bottleneck path over the cells).

A place is stocked from its reward band: the band's tier (`scale.json` `danger_tier`, D0 and D1 T1 up to D5 T5) is the best tier
that a place's ground and fight can give. Whose goods they are sets a lived place's ceiling (`scale.json` `ceiling_why`): a
friendly or wary place holds its people's own goods, so its ceiling is its wealth's, as a city's is, whatever the
land round it is like. A lone tree-minder's post in lethal country holds the goods that a tree-minder owns, but its
people stay as strong as the country. A hostile lived place's ceiling is the higher of its reward tier and its wealth's
(`tools/newworld/wealth.py`; `place_wealth.json` is re-derived whenever a band changes).

## A settlement holds no hostile occupants

A settlement holds no hostile occupants. Its own fight lives in a dungeon-like interior of it (a cellar, a sewer,
a vault, as Riften keeps its thieves in the Ratway) or is a fight of its own people, who fight only when provoked;
either names its `setting`. Wildlife in its waters (Riften's canal) is a creature fight and needs none. An outpost
whose people attack on sight is a hostile place, not a settlement with foes.

## Encounters near a settlement

A fight the player meets on the way in, just outside a settlement (smugglers at its landing, robbers on its road,
raiders at the cairn on the near bank), is an encounter near it, as Skyrim puts bandits on the road below a
village. It is a give of the settlement with `setting: nearby`, its `spot` in the record's words, and a bearing and
distance from the place's centre that put it beyond the footprint (the footprint and about 80 m, toward the water,
road, pass or neighbour that the spot names). Its reward give is marked `nearby` and sits with the fight, owned by no
one. The settlement's own facts are derived without it: no hostile occupants live inside the place, and its disposition and strength
are its people's.

1. **Where it stands**: the cell its bearing and distance fall in.
2. **Strength**: at least that cell's ground, one worse when the fight is a boss (at most D5).
3. **Reward**: the higher of the settlement's way in and the fight. Its chest is stocked at the highest reward band
   of the nearby fights that name it, never at the settlement's ceiling.

An encounter is a give, not a place of its own: the spot belongs to the settlement's approach, the builder places
it from the bearing and distance, and the place list does not include it.

## Checks

`python3 -m tools.newworld.place_danger check` tests that every cell's ground is its natural band, lowered only by
the rules under Ground; every hostile or abandoned place with a fight is at least its natural band; a settlement's own fight has its
setting, and a provoked fight belongs to a wary place; an encounter stands near a settlement, beyond its footprint,
is at least the ground it stands on, and has its reward with it; the reward is never below the strength or the way in; and
every value has its reason. `make check` runs it (tools/tests/test_newworld_danger.py) and also tests that
`place_wealth.json` matches a fresh derive. `counts` prints places by each fact, `show <place>` one place's facts
and reasons, and `reconcile` the places whose researched band is two or more from the rules (each is decided from its record and the lore, and the
record or the rule fixed).

## The Atlas

`python3 -m tools.newworld.map_page` colours each cell by its ground on the Danger layer, rings each place by its
disposition (hostile a solid red ring with spikes, wary amber dashes, abandoned grey dots) and lists the four facts
with their reasons in its card, with each encounter near it (its spot, strength and reward) and its law
(`docs/design/law.md`).
