# Round 4 brief: glyphs drawn from our places (owner, 2026-12-11)

Measured first (assign.md, trawl-*.md). Only five Skyrim types are given to places today, all by `mapdata.py`:
City 11, Town 10, Settlement 53 (villages and hamlets), Camp 41 (outposts), Landmark 1 (Bramman's Watch). The
other 143 places have no marker; for them the table's proposed type is used, checked against their records.

## Types in use

- **City (11).** Two on stilts (Lilmoth, Blackrose in part), six not. Most are Imperial-stone ports and border
  towns (Archon, Gideon, Soulrest, Thorn, Stormhold) or tribal capitals on mounds and terraces (Aroxhu, Tsonac,
  Helstrom among roots). What they share from afar: walls and many roofs climbing raised ground. Glyph: a city
  on a terraced hill, three tiers of wall stepping up, low roofs on each tier, a gate at the foot. No stilts, no
  spires. Split note for the owner: stilt cities, stone cities and mound capitals are three sorts.
- **Town (10).** Market towns at crossings and on ridges (Inoja, Mir-Xal, Gul-Tej), stilt and raft towns
  (Jarecai, Uluo, Alten Corimont), chime-hung towns on stone footings (Korydon, Toklea). Shared: a cluster of
  houses with no wall. Glyph: four houses of mixed height with steep roofs, packed close on a low mound.
- **Settlement (53: 29 villages, 24 hamlets).** Mostly dry ground: clay-mound villages of the Rust country,
  stone-and-timber hamlets; few on stilts (3 and 3). Glyph: two huts, one steep-thatched and one smaller, on a
  low clay mound. Fewer and smaller than the town.
- **Camp (41 outposts).** Root-Folk hunting, egg and watch stations (16), river and trading stations, watch and
  toll posts, three weirs, two landings. What they share: a small manned post that keeps watch. Glyph: a tall
  lookout platform on four poles with a ladder and a small roof, alone. Split note: weirs and landings could take
  the Docks type.
- **Landmark (1, Bramman's Watch) and the landmark kind (3, no marker).** Percar Scar's black snags, Echo Deep.
  Glyph: the round-3 dead snag stays.

## Types proposed for places with none, checked against the records

- **Nordic ruin.** No place on land is a xanmeer. The seven drowned spires of Benthic Yobesh are the only
  xanmeers; they take this type, drawn as the stepped tower rising from the water (the round-2 drowned
  xanmeer glyph). Miraak's temple type is then left as Skyrim's.
- **Cave (2) against Lilmothiit den (9)**: too alike in round 3 (0.747). Cave becomes a jagged rock with a black
  mouth; the den becomes two turf domes, one large, one small.
- **Sign stone (Doomstone, no places)** against the keep: too alike (0.804). The sign stone becomes a round
  stone disc on edge on a low base, a sun cut through it.
- Everything else keeps its round-3 glyph; each was checked against its places (trawl files) and fits the
  commonest member.

## Making

Fal's Nano Banana 3 edit model, with the round-1 xanmeer stencil as the style reference image, then the same
cleaning script. Distinctness is measured by `dist.py` at 24 px on the in-game map (the compass strip is off and no paper map is planned: owner, 2026-12-11). The bar is
Skyrim's own closest pair of place markers, 0.773 (Dwemer ruin and fort): no pair of ours may score above it.
