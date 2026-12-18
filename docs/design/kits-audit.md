# Kits audit: every place by building style, the kits we need, and how kits are steered and tracked

Owner #128, item 78 (2026-12-18). His words: "audit our proposed full set of places. How many different architectural
styles do we have, and therefore what is the list of kits we think we will eventually need? What other places could
be built from the Gideon kit(s) ...? How will we keep track of and appropriately steer agents towards these kits? How
will we keep track of which are built, which are being built, and which are still to be built ...? Which places are
actually just very well served by an existing source place and therefore don't need a new kit - and how much could
that cut down the number of kits we need to create?"

A **kit** here is a set of building pieces made to fit together (walls, roofs, gates, stilts, quays, paving, rooms),
with the rules for joining them, from which many different places are laid out. His repo
[codex-city-kit-builder](https://github.com/jtattersall09403/codex-city-kit-builder) (read at commit `8906367`) is the
first: it holds Gideon, Castle Giovesse and Gideon South Watch as data and the pieces they are made of. A **source
place** is a whole place from Skyrim or a mod that we carry over and adapt (decision 0041).

## How this was measured

- The places: all 260 rows of `newworld/story/data/db/place.jsonl`.
- Each place's building style: the one style row it resolves to in `newworld/sources/styles/building_styles.jsonl`
  (its own row, else its kind's, else its culture's, else its region's; `python -m tools.places style <place>`).
- Each place's source candidates: `newworld/story/data/db/place_source.jsonl` (up to four ranked candidates per place,
  each scored for kind, size, water, interiors and culture). A candidate "matches the culture" when its culture
  score is at least 0.8 and its whole score at least 0.75.
- The repo: README.md, AGENTS.md, docs/argonia.md, docs/survey.md, docs/south-watch.md, docs/register.md,
  docs/site-kit.md, docs/new-settlement.md, docs/porting.md, cities/gideon (plan.json, district.py, streets.json,
  spaces.json, castle.py, interiors.json, work.json, index/summary.json), kits/core, kits/blackwood, kits/materials,
  skills/build-with-gideon, skills/derive-architecture-kit. Read only; none of its code was run.

## 1. How many styles, and which places are in each

The records hold 18 cultures and 10 kinds of ruin or wild place, each with a style row. Read for what is actually
built (materials and form), they fold into **nine architectural styles** and one group with no architecture:

| Style | What is built | Places | Of them, cities and other major places |
|---|---|---|---|
| Imperial frontier | Imperial brick, ashlar and plaster towns, curtain walls, forts, keeps, towers and their ruins | 41 | Gideon, Thorn, Blackrose Prison |
| Imperial and Argonian together | a stone core or quarter (company halls, merchants' houses, a government quarter) with stilt villages round it | 39 | Archon, Blackrose, Lilmoth, Soulrest, Truowa |
| Argonian stilt and reed | stilt houses, reed huts, platforms, walks over water, rafts, palisades, tiered stilt halls | 71 | Helstrom, Jarecai, Seafalls, Uluo |
| Chime-Keepers (stilts on Kothringi stone footings, chimes on every eave) | as above on stone footings, round quays | 8 | none |
| Red-clay mound | clay-walled thatched houses on raised red mounds, kilns, terraces | 14 | Aroxhu, Alten Corimont, Arorha, Inoja |
| Xanmeer stone | stepped pyramids, raised plazas and terraces | 9 | Tsonac |
| Kothringi ruin | low stone footings and fallen round houses | 9 | Orestheia |
| Lilmothiit den | low domed dens of turf and leaf | 9 | none |
| Dunmer and Argonian (the Shadowfen border) | ornate Dunmer stone beside mud huts, stone causeways | 15 | Stormhold |
| Ruins with a held kit or source | Velothi ruins (12), Ayleid ruins (7) | 19 | none |
| No architecture | caves, peaks, sea spires, shipwrecks | 26 | none |

The cultures behind each style (the colour is the culture's id in the records): Imperial frontier is the Gideon
Frontier (pale-green, 8), the Warden Marches (crimson-red, 19), the Imperial ruins (12), Fort Swiftmoth and
Rainbreaker Keep. Imperial and Argonian together is Soulrest and the Topal Coast (umber, 16), Lilmoth and the Murkmire
Coast (rose, 16), Blackrose (olive, 6) and Archon (gold, 1). Argonian stilt and reed is the Root-Folk of Helstrom (21),
the Mine-Burners (8), the Spray-Folk of Seafalls (5), the Three Waters Tribe (6), the Sedge-Wardens (7), the
Agaceph (4), the Hutan-Tzel (3), the Naka-Desh (7), the abandoned stilt villages (8) and two outlaw camps of Skeith
Isle. Every place is listed by name in the appendix.

**The kits we will eventually need** (the count is how many places each serves; a place of two styles counts under
both):

| Kit | Must contain | Serves |
|---|---|---|
| 1. Imperial frontier (the Gideon kit, in his repo) | curtain walls, wall towers, gatehouses and water gates; Imperial houses in brick, ashlar and plaster; civic halls, temple, courthouse, jail, bathhouse, arena; forts, keeps, signal towers and their ruins; stone quays, cranes, slips, boats; paving, roads, stairs, bridges, causeways; matched interiors for every building with a door | 80 (41 wholly, 39 for their stone parts) |
| 2. Argonian stilt and reed | stilt huts and houses of several sizes, reed lodges, platforms and walks over water, rope walks, rafts and house-rafts, landing stages, palisades and carved totems, tiered stilt halls, fish racks and weirs; stone footings and chimes as a variant for the Chime-Keepers; one-room and two-room interiors of each | 118 (71 wholly, 39 for their villages, 8 Chime-Keeper towns) |
| 3. Red-clay mound | raised mounds with retaining edges, clay-walled thatched houses, kilns, terraces and stairs cut in clay, stilted edges where mounds meet water; their interiors | 14 |
| 4. Xanmeer stone | stepped pyramid tiers, raised plazas, terrace walls and stairs, small stone houses with doorways and windows, flat roofs and parapets, stone quays; the chambers inside | 9 |
| 5. Kothringi stone | round stone houses whole and fallen, stone footings, a greathouse, vaults; also the stone footings under the Chime-Keepers' stilts | 17 (9 ruins, 8 Chime-Keeper towns) |
| 6. Lilmothiit den | domed turf-and-leaf dens, burrow mouths, the low warren inside | 9 |

That is **six kits**. The repo's kit 1 already holds the first part of kit 2 (the Argonian reed lodges on piles of
Gideon's water district and Giovesse's huts), so kit 2 starts from it rather than from nothing.

## 2. What else the Gideon kit could build

The Gideon kit is the repo's `kits/blackwood` on `kits/core` and `kits/materials`. Read from the repo, it holds: a
curtain wall with towers and gate arches (`curtain`, `Throat`, `Belvedere`, `Bastion`), Imperial houses in ashlar,
brick, ochre render and plaster with tiled roofs (`homestead`, `housing`, `terrace_row`, `roofing`), civic buildings
(the Governor's Mansion, courthouse, records hall, jail and gaol, temple, bathhouse, smithy, market), an arena, an
Imperial ruined castle and wall remains (`breach`, `keep_parts`), a leaning signal tower and its cellar
(`southwatch`, `southcellar`), stone quays, cranes, slips and seventeen kinds of boat (`quaywork`, `port`, `boats`),
Argonian reed lodges on piles with rope walks (`estuary`, `reed_set`, `reedrooms`), paving, roads, stairs, the East
Bridge and the south causeway, Ayleid white-stone ruin pieces (`twyllbek`), signs with 21 emblems and lights.

So, by name and why:

- **The Gideon Frontier's villages** (Gul-Tej, Slough Point, Umpholo, Armanias, Hixinoag, Olvani): Argonian huts on
  raised plank platforms with a few Imperial gables and old stone; the reed lodges, platforms and a few Imperial house
  pieces cover them. Hixinoag's house-rafts and Gul-Tej's plank market use the boats and rope walks.
- **The Legion forts and keeps** (Forts Chalkmoth, Reedmoth, Rustmoth, Shellmoth, Silvermoth, Swiftmoth, Thornmoth,
  Willowmoth and Gysilla, Southwatch Keep, Rainbreaker Keep, Marshgate Watch, Thornway Watch, Zeeraxun Roost,
  Bell Station, Mistfall Light, Coldbrine Mine, Echo Deep, Cutbank Camp): square stone forts with towers and curtain
  walls are what the wall, tower, gate, keep and jail pieces make.
- **The Imperial ruins** (Calvian Waystation, Aldanus Watchtower, Agia Nero, Brackwater Waystation, Nine Reeds
  Waystation, Aphon Signal Tower, Mistwatch, Mudmoth, Wrackmoth, Forts Lowmoth and Sallowmoth): the ruined castle,
  wall remains and leaning tower pieces, weathered.
- **Blackrose and Blackrose Prison**: a walled stone core on an island and a prison; the wall, gaol and quay pieces,
  with stilt villages round it.
- **Archon**: stone company halls on the quays with landing stages; the quay, crane, customs and Topal Bay Company
  house pieces.
- **Soulrest**: an Imperial government quarter of stone on a harbour; the civic, house, quay and boat pieces.
- **Lilmoth and Truowa**: rose-washed plaster on the merchants' houses and drowned Imperial villas below; the
  plaster houses and ruin pieces, with stilt houses above.
- **Thorn's Imperial quarter**, "a walled keep town" in its style row: the walls and keep pieces beside its Dunmer
  and Imperial source (Baan Malur and Cormaris, as he ruled on #125).
- **The stone parts of the coast's farms, estates, quarries and mines** (Dunhallow Plantation, Mereweather Estate,
  Silt-Orrel Estate, Redbank and Stonecut Quarries, Old Goldseam, Ninth Shaft and the rest of the 39 in the appendix).

## 3. How agents are steered to the kits

Today a place's way of being built is chosen by the skill `place-source`, which ends in a pinned source
(`tools/places/sources_match.py`, the `JUDGED` table) or a place placed by hand from components; there is no row that
says "this place is built from a kit". The design:

1. **One ledger of kits**, `newworld/places/kits.jsonl` (added with this audit; section 4 gives its fields). Each kit
   row lists the places it serves, from section 1.
2. **One column for the choice.** A place's way of being built is one of three: a source place, placed by hand from
   components, or a kit. The `JUDGED` table gets a third kind, `kit:<kit id>`, so the place's record, the match and the
   checks all read the same answer. The test that no two cities share a base source
   (`test_major_cities_never_share_a_source`) then ignores kit-built places. Until that is made, Gideon's and South
   Watch's pins keep their old source ids with a reason that says they are kit-built (`sources_match.py`), so the
   match does not choose another base.
3. **`place-source` routes first to a kit.** Its first step reads the place's style and the kit ledger. Where a kit
   serves the place and is at least "drafted" (section 4), the answer is "built from kit X" and no source search is
   run; where the kit is still to build, the place is held for it or given a source for now, and the choice is put to
   the owner in the skill's one fixed form beside the kit option.
4. **One new skill, `place-kit-build`**, owns "lay a place out from a kit": read the kit's own recipe in its repo
   (for the Gideon kit, the repo's `skills/build-with-gideon` and `docs/argonia.md`), bring its staged output
   (`ProjectDraft`: placed pieces by cell, door slots, furniture and container reservations, a height suggestion) into
   the place files, pair every door with its room, and hand on to the same skills a carried place uses: people,
   stock, signs, light, dressing, streets and the walk. `place-system`'s map gets one row pointing to it.
   `place-kit-structures` and `place-kit-rooms` stay as they are, for single structures and rooms from the stone and
   dungeon pieces we already hold.
5. **Making a new kit is the repo's own work**, by its skill `skills/derive-architecture-kit`; our side writes the
   brief from the style row and the place records, and reads the result back.

## 4. How kit work is tracked

**The ledger** `newworld/places/kits.jsonl`, one row per kit:

| Field | What it holds |
|---|---|
| `id`, `name` | the kit's id and plain name |
| `styles` | the style rows it builds (`culture.*`, `kind.*`, `place.*`) |
| `repo`, `path`, `commit` | where it lives and the commit last read |
| `status` | `to-build`, `building`, `drafted` (pieces and a first place laid out, not yet in the game), `in-game` (a place built from it has passed its walk), `retired` |
| `must_contain` | the list from section 1 |
| `places` | the place ids it serves |
| `first_place` | the place that proves it |
| `repo_progress` | counts read from the repo's own tracker (below) |
| `updated`, `by`, `evidence` | when, who, and the file or commit that shows it |

**Who updates it**: the agent that reads a kit's repo writes the row; `place-kit-build` moves a kit to `in-game`
when its first place's walk passes. The lead reads the rows at the two-hourly check.

**Where he sees it**: each kit is a card on the work board, `kit:<id>`, with the steps designed, built, first place
in the game. A kit row's `status` and the card's steps move in the same commit.

**His repo's own tracker** is `cities/gideon/work.json`: 56 items at three levels (materials and pieces, modular
kits, Gideon itself), each `queued`, `active`, `retest`, `paused`, `blocked` or `verified`. At commit `8906367`:
level 1 has 17 items (12 active, 5 retest), level 2 has 15 (all active), level 3 has 24 (14 paused, 6 retest, 3
queued, 1 blocked); none is verified. The ledger copies these counts into `repo_progress` when it is read, and never
duplicates the items themselves.

## 5. Places an existing source place serves well

A source serves a place well when it matches the place's culture and kind, and is not used so widely that the places
built from it would look the same (his words: "I just don't want two cities to be clones of each other"). Measured
from `place_source.jsonl`:

- **The places with no architecture (26)**: the sea spires, caves, peaks and shipwrecks. They need no kit.
- **Ruins with a held modular kit or source (19)**: the Ayleid ruins (Gandranen, Loriasel, Gemin, Anutasil, Mirasel,
  Nenria, Orimel) have two Ayleid building-kit mods in their style row (`cc-ayleid-resources`,
  `ayleid-ruins-building-kit`); the Velothi ruins (Anvadas, Bala Karag, Kaochalit, Kornakim, Mazurath, the Shrine of
  Nyrath-Ven, Sethiral, Virtluush, Vorannuhl, Balormaak, Kharraluhl, Ovezza) have the Dunmer sets of Solstheim and the
  restored Bloodmoon dungeons. Their insides are rooms that `place-kit-rooms` already makes from held dungeon pieces.
- **The Shadowfen border (15)**: Stormhold and its farms and posts rest on held Dunmer town mods
  (`dunmer-settlements-solstheim`, `project-aho`, `morrowind-hlaalu-architecture`); Karsh-Naal Camp and Ashgate
  Landing are already drafted from sources.
- **Places already drafted from a source (7)**: Helstrom, Jal-Veesa, Tsonac and four camps and outposts (Karsh-Naal
  Camp, Ashgate Landing, Reed-Sill Weir, Teel-Fen Weir). They stay as drafted; a kit may later give them donors.
- **A few single places with a good source used only once or twice**: Fort Swiftmoth (Mistwatch), Brackwater
  Waystation and Mudmoth (Old Laboratory), Khariton and Lujei (Keeba Hollow), Redtimber and Redgum Camps, Tailhollow,
  Hollow Tide Camp and Marque Landing.

**What the sources do not cover**: for the Argonian stilt and reed places, 56 of 71 have a source that matches the
culture, but 34 of those 56 have the same best one (Ree-An-Wo, King of the Murkmire), and only 7 different sources
serve all 56. Of the Imperial and Argonian places, 18 of 39 have a matching source and 12 of those 18 share one
(Seek-Hatyol). The red-clay mound, Xanmeer, Kothringi and Lilmothiit places likewise share two to four sources between
them. Built from sources, these places would be near copies; this is where kits make places truly different.

**How far this cuts the kits**: without sources, the nine styles would each want a kit, and the ruins and wild places
their own (eleven in all). The sources cover the Shadowfen border, the Ayleid and Velothi ruins and the wild places,
so **six kits** remain, and two of them (the Gideon kit and the stilt-and-reed kit) serve 159 of the 260 places
between them. The six kits serve 200 places and sources serve the other 60.

## What the repo cannot yet do (read from the repo)

- Nothing from it is in the game yet: "The exterior and matched interior prototypes are drafts awaiting review.
  Skyrim integration and runtime testing remain open" (README). Its staging guide: "No ESP is emitted"; records,
  form ids, furniture, containers, people, locks, lighting, the walking mesh and the far view are left to us
  (docs/argonia.md).
- None of its 1,519 review subjects is approved, its 61 interiors are all "pending", and its runtime item is blocked
  because no Skyrim install is present where it is built (`work.json`, L3-19).
- Its full survey command still targets Gideon; a new site needs its own district assembly (docs/porting.md), and its
  street solver works on one level only (docs/new-settlement.md). Madderbank and Saffron Hook are its two small test
  settlements; no other Black Marsh place is planned in it.
- It names its style Blackwood and its wood "warm oak"; it has no Argonian piece beyond the reed lodges and huts.

## Recommended order

1. **The Gideon kit into the game for Gideon, Giovesse and South Watch**: the new skill `place-kit-build` and the
   `kit:` choice, proven once on these three (they are in the second slice of places he chose on #125).
2. **The Argonian stilt-and-reed kit**, grown from the repo's reed lodges: the most places (118), and the ones most
   at risk of looking alike from shared sources.
3. **The Gideon kit for the forts, keeps and Imperial ruins**: Calvian Waystation and Fort Thornmoth are in the
   second slice.
4. **The Imperial and Argonian ports** (Archon, Soulrest, Blackrose, Lilmoth) from kits 1 and 2 together.
5. **The red-clay mound kit** (14 places, four of them major towns).
6. **The Xanmeer stone kit**, taking in the stone pieces we already hold and measured (`place-kit-structures`).
7. **The Kothringi stone kit**, with the Chime-Keepers' footings; Orestheia is planned by hand meanwhile.
8. **The Lilmothiit den kit**, last: nine small ruins.

## Appendix: every place by kit

Kit 1, Imperial frontier (41): Gideon, Thorn, Blackrose Prison, Rainbreaker Keep, Bell Station, Echo Deep, Fort
Chalkmoth, Fort Reedmoth, Fort Rustmoth, Fort Shellmoth, Fort Silvermoth, Fort Swiftmoth, Fort Thornmoth, Fort
Willowmoth, Gul-Tej, Slough Point, Southwatch Keep, Umpholo, Aphon Signal Tower, Armanias, Brackwater Waystation,
Coldbrine Mine, Fort Gysilla, Fort Lowmoth, Fort Sallowmoth, Gideon South Watch, Giovesse, Hixinoag, Marshgate Watch,
Mistfall Light, Mudmoth, Nine Reeds Waystation, Olvani, Zeeraxun Roost, Agia Nero, Aldanus Watchtower, Calvian
Waystation, Cutbank Camp, Mistwatch, Thornway Watch, Wrackmoth.

Kits 1 and 2, Imperial and Argonian together (39): Archon, Blackrose, Lilmoth, Soulrest, Truowa, Bramman's Watch,
Mir-Xal, Percar Scar, Acra-Tiin, Amalaja, Chasepoint, Delta Ferry, Ka-Asei, Karketa, Lujei, Lujei Ferry, Natai,
Naxan, Nundi, Oju, Old Goldseam, Sal-Axan, Salaxul, Tei-Kur, Ashfall Cut, Blackdrift, Dunhallow Plantation, Ixa-Ruu
Farm, Mereweather Estate, Ninth Shaft, Redbank Quarry, Redgum Camp, Redtimber Camp, Reedfall Farm, Seeku Farm,
Silt-Orrel Estate, Stonecut Quarry, Tal-Neesh Farm, Wattle-Pool Farm.

Kit 2, Argonian stilt and reed (71): Helstrom (drafted), Jarecai, Seafalls, Uluo, Ixu-Maan, Jal-Veesa (drafted),
Kharaxos, Marque Landing, Tarak Shan, Bucalos, Dry-Fang Camp, Gaxu-Reet, Hirecan, Hollow Tide Camp, Hutan-Aru,
Hutan-Veel, Icalca, Inoio, Khariton, Meris-Keth, Mud-Croak Camp, Reek-Anu, Salt-Tooth Camp, Seafalls Lighthouse,
Shalaia, Siluo, Tapauo, Tazhul, Tseli-Oon, Tzel-Haar, Ushaan Camp, Xal-Tarek, Xi-Inou, Xibcan, Yina, Yuva-Goli,
Banu-Veeth Post, Brineflat Farm, Deshaa Post, Guxal, Hiss-Bank Camp, Ixha-Neeth Camp, Jal-Resh Post, Nahk-Zeel
Station, Neexa-Lul, Nul-Sakeesh Camp, Nuxhal, Olaxa Station, Orji-Hael, Oru-Neel, Reed-Sill Weir (drafted),
Reeka-Veesa, Sakeepa Station, Saltmeadow Farm, Sarth-Hul Station, Sedge-Kal Camp, Sedgeweir, Sheh-Ara, Teel-Fen Weir
(drafted), Teth-Kasa Station, Tidewatch Homestead, Ukeel Station, Uzu-Tegh, Vel-Sapha Stand, Veshu-Taal Camp,
Xul-Banu Post, Xuvagol, Yuvexa, Zeh-Orun, Zul-Etha, Zul-Meeka Station.

Kits 2 and 5, the Chime-Keepers (8): Korydon, Toklea, Oeneas, Myroleon, Nacydes, Nemeon, Tumnatu Cattail Camp,
Tydeos.

Kit 3, red-clay mound (14): Aroxhu, Alten Corimont, Arorha, Inoja, Gaweja, Joxhi, Khiar, Noota Nara, Renhu,
Vicrium, Badal, Marzai, Redclay Watch, Seth-Alaxh Roost.

Kit 4, Xanmeer stone (9): Tsonac (drafted), Ayiin, Chalkmoth Pit, Hanaxi Roost, Kalaxo Cut, Oxayo, Tselan, Xanuc
Diggings, Ysan.

Kit 5, Kothringi stone (9): Orestheia, Aithros, Calyphe, Dorianth, Eurydike, Kyrenos, Meliton, Mnemosa, Pelaxis.

Kit 6, Lilmothiit den (9): Ashiit Den, Kitsa Burrow, Reknaa-iit Mound, Rushiit Den, Tailfall Mound, Brushmound, Kit
Mounds, Ra'tal Den, Tailhollow.

From sources, no new kit (60): the Shadowfen border (15: Stormhold, Karsh-Naal Camp (drafted), Surkina, Tenmal, Tenmal
Pits, Ashgate Landing (drafted), Causeway-Head Post, Julo, Luntoc, Ranvos Landing, Tumnatu Reed Camp, Urvyn Farm,
Vandrel Farm, Yalugo, Proving Ground); the Velothi ruins (12) and Ayleid ruins (7) named in section 5; the wild places
(26: Haxtil-Meht, Naxiil-Ru, Okhu-Thteel, Teku-Sul, Thul-Kesh, Va-Seeth and Zeshul-Tha Spires, Hokal-Ush, Hutan-Ketu,
Kelp-Mouth Cave, Sahlpesh Cave, The Kelp Lantern, Vesh-Aneel, Aunike Crown, Nacydes Watch, The Grey Heron, The Grey
Tooth, The Sallow Anne, and the wrecks of the Brindle Gull, Brine Gull, Pale Harvest, Resolute Crest, Salt Heron, Silt
Bride, Stormwidow and Tidewarden).
