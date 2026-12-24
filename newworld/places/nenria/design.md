# Nenria: the design

This page sets out what Nenria is to a player: how it is made and from which source, its part in a playthrough, what
it holds and gives, and what ties it to the rest of the world. It is built. The owner asked on 20
December 2026 (#131, item 43) that it be built whole, its minor local quests apart, once the new way of placing things
works well, and not before: "Nenria: using the source-place approach. Pick an Ayleid ruin for the source place that
has an underground/dungeon part of it and include that." It is also the slice's first Ayleid ruin (owner, #125,
2026-12-14): "let's deliver it well and get the skills for ayleid ruins working well before we then apply to others of
that place type". Room contents are planned by [room-programme](../../../docs/design/room-programme.md) when the
building starts.

## What it is in our world

A small hall of the Barsaebic Ayleids on a reed-ringed mound in the marsh south of Jal-Veesa: white stone arches and
fallen columns half under vine, and a flooded undercroft below (the record's `look` and `overview` notes). The
Barsaebics settled this country after 1E 198 and left halls round Silyanorn, under Stormhold, and Loriasel (quoted:
`story/lore/stormhold.md:8`; `story/lore/topics/lost-peoples.md`). The Veesa-Teeleel of Jal-Veesa call it sick
ground; their grandmothers ringed the mound with ward-stakes, and their warriors guard it against looters for
Stormhold's traders.

## How it is made: the source, chosen

By the owner's choice, from a source place (place-source, section 0). The test for the candidates: an Ayleid ruin with
an underground part, held and licensed to carry, and not another place's base.

The search (2026-12-20): the mined index of every plugin we hold (`newworld/sources/source_match/source_place.jsonl`,
seventeen rows name Ayleid in their kind or culture; seven are Ayleid ruins, four of them with interiors); Skyrim's own
places as Tropical Skyrim leaves them (none of the index's Skyrim.esm or DLC rows is an Ayleid ruin); Nexus by
`tooling/nexus_search.py "ayleid ruin dungeon"`. Each interior below is measured from its plugin with
`tools/argonia_world/esm.py`: its cell, its reference count and its commonest pieces.

| Rank | Candidate | Above ground | Below ground | Base of another place? | Verdict |
|---|---|---|---|---|---|
| 1 | **Ranmora** (Nyhus.esp, `nyhus.cluster.ranmora.55.-43`), 46 by 41 m | an Ayleid ruin with Imperial, ship and camp pieces | two interior cells, The Lower Sanctum (577 references, 244 of them Ayleid pieces: halls, end caps, raised floors, Welkynd holders, crystals) and The Crown Sanctum (483, 151 Ayleid: halls, narrow exits, banners, benches, columns) | no: ranked only for Nenria; no `place.json` or `JUDGED` pin uses it | **chosen** |
| 2 | Loreisian (King of the Murkmire.esp, `kingofthemurkmire.loreisianlocation`) | an entrance 6 by 6 m: mossy stairs, arches and walls | one interior, wet Ayleid halls with Welkynd planters, crystals and duckweed (846 Ayleid pieces of 1738) | not pinned, but it is Gandranen's best match by score; taking it leaves Gandranen, the Fenlord's library and a larger D4 ruin in the same region, without it; its arches and drowned hall are also the planned donors of `ayleid-ruin-m18-m71` (its record's `source` note) | the best look underground, but the better fit for Gandranen |
| 3 | Feren Tarn (King of the Murkmire.esp, `kingofthemurkmire.ferentarnlocation`) | Ayleid ring walls, arches and towers in a rainforest cliff | one interior, Ayleid brick in a mud cave with vine traps and spriggans | yes: Gemin's pinned base (`JUDGED`, `tools/places/sources_match.py:99`) | ruled out |

Also seen and set aside: Black Marsh 5,0 (Black Marsh.esm), an Ayleid and Nordic ruin with one interior, Loriasel's
base and of Black Marsh & Valenwood, whose places are poor sources; Balamath, a whole Ayleid dungeon on Nexus (mod
84000, by Sarthes Arai) that we do not hold and whose permissions are not read.

**Why Ranmora.** It is the only candidate with an underground part that no other place takes or needs most, and it has
two levels below ground, which is what the record already describes: a hall and its flooded undercroft. The Lower
Sanctum becomes the undercroft, given a water level for the drowned cellar where the giant snakes lie; the Crown Sanctum
becomes the hall where the ghost-knight stands. What it costs, measured from the pieces: The Lower Sanctum holds Dwemer
pipes (24), Dwemer-style beds (20), ship beams (28) and its placed actors are 26 `EncBlackSpitter`, 18 `SkeletonGuardian` and,
in the Crown Sanctum, 8 `NyhusMerceneries1`; the beds, pipes and beams that read as a lived-in camp are pruned or swapped like for like
by `place-adapt`, and the people are replaced by the record's dead. Its outdoor pieces (Ayleid with Imperial, ship and
camp pieces) are judged from stills when it is laid; anything that reads as another culture is swapped for white
Ayleid stone from the held Ayleid kits (`cc-ayleid-resources`, `ayleid-ruins-building-kit`). Its grades (look, site,
buildings) and the share kept are written in `source.md` from the stills and `look --source ... units` when the build
starts; the choice is pinned then (`JUDGED` and `sources-match --pin`).

### The approach, decided (24 December 2026)

Nenria is made by the source-place method, from Ranmora, and not custom from a kit. The owner left the choice open
(#131, 2026-12-23) and the lead decided it: the white Ayleid kit is planned and not built, while both of the levels
Nenria needs exist today in a source graded at 70 per cent kept. What was looked at and what is kept:

- **Outside**, Ranmora's round roofless hall, its spiral stair, broken arch and ring walls are carried whole, turned
  to face the road's end. The round hall is the record's tallest, hollow column. Ranmora's northern trees, dirt cliffs
  and bridge feet are left out; the green mound is already our own ground, so none of the source's ground is brought.
- **The spiral of columns** is eleven columns built up of Ranmora's own round white drums, the stone its hollow hall is made
  of, rising from 4.6 m to 20.0 m as they wind in to the hall. Skyrim's square Ayleid columns were tried first and read
  as slabs; King of the Murkmire's are green. Twelve drums of the fallen ramp lie between them. No new piece is made.
- **Inside**, one of the two cells is carried: the Lower Sanctum holds a hall, a chapel and, 660 units (9.4 m) under
  them, a crypt with a stair down to it, which is both of the record's levels in one room. The Crown Sanctum is left
  out: nothing the record promises needs a third level, and a small hall stays small.

## Its part in a playthrough

Measured 2026-12-20 from the records: danger band D3; strength D4 (its boss), reach D2 (from a minor road), reward D4.
276 m from Karsh-Naal Camp, 325 m from Hist-Deek Fen, 648 m from Jal-Veesa, 1.0 km from Helstrom. Main quest 4's way
back from Karsh-Naal Camp to Jal-Veesa runs past it (`mn04.yaml`, the route's `past: place:nenria`).

Role: **early warning** ([early-game-places](../../../docs/research/early-game-places.md), section 4): near the early
main quest places and in a deadly band. A player walks past it in the first hours on main quest 4 at about level 5 to
8, with steel or leather, and comes back later. Its foes are fixed at its band (D4, about level 35) and its reward is
the band's in full (tier T4); nothing is softened because it lies near the start, and nothing is levelled (0035).

It is entered for three things a player can get nowhere else on these roads: **Welkynd stones to carry away**, each of
which gives back magicka once when it is used; **a knight's gilded Ayleid armour and blade**; and **the altar's
reliquary** at the bottom. Each step in is harder than the last and pays at once for the fight just won, so a player
may turn back at any step with something.

| Step | Why go there | The fight, fixed | What the player gets, in proportion |
|---|---|---|---|
| The mound's edge, on the way in from the road | a pulled ward-stake with a pack beside it, in plain sight of the path and out of the dead's sight | none | the reach band's find (D2, worth 80 or more): the looter's pick, one Welkynd stone to use, and a note that says what stands at the arch, that the blue stones are worth a mage's money, and that the water below is where his partner went under: what to bring before coming back |
| The broken arch at the stair's foot | the only way up into the hall, seen from the open mound | four of the Ayleid dead: three skeletons and a ghost (level 24 to 28) | an Ayleid cask at the stair's foot: 120 to 300 gold and a fine piece (tier T3); the skeletons' own blades |
| **First level: the hall** (dry, lit by Welkynd light) | the light seen down the hollow column; an open way to the chapel, where Welkynd stones stand in their holders | the ghost-knight, before the chapel's table (level 35, the boss) | two Welkynd stones from the holders; his gilded Ayleid cuirass and gauntlets (tier T4), laid on the table and guarded by him; the chapel is by the head of the stair down |
| **Second level: the undercroft** (flooded to the thigh) | the Welkynd stone that lights by itself, seen from the stair's foot across the water; five stone coffins; the altar | two giant snakes in the water (level 30) | the boss chest at the altar, an Ayleid reliquary with an Expert lock: 520 gold, a gilded Ayleid sword, a jewelled necklace, a Varla stone and a greater soul gem; grave goods in the coffins; the picks for the lock are in the drowned looter's pack |

What a player learns there and can act on: the looter's note is the warning; the youth's own ward-stake, cut fresh and
laid by the pack, shows someone from Jal-Veesa has been setting them back, which is where the tie to the youth picks
up when its quest is written.

Not a second copy: Gemin, Gandranen and Loriasel are the region's other Ayleid ruins; Nenria is the small one by the
first roads, the one a player is warned of first.

## Its people

None live there (the record: no residents). Its dead are designed from the record's gives: Ayleid skeletons and a ghost
at the arch, two giant snakes in the drowned cellar, a ghost-knight of the hall. The record also allows a hermit
scavenger who sometimes lives there; he is left out, as the source's own mercenary band is, so the ruin's hostiles
stay its dead and its snakes.

## Ties

Existing ties only; none is invented here.
- `jal-veesa.lights-at-nenria`: Jeshun-Tal sees lights there and has told only Mizeera; the Welkynd stone lights by
  itself in the undercroft.
- `jal-veesa.ruin-wardens.nenria`: Jal-Veesa's warriors guard it; someone is pulling up the ward-stakes.
- `jal-veesa.youth-at-nenria`: a Jal-Veesa youth seen near the mound at dusk.
- `stormhold.paid-in-kind`: Stormhold's traders pay the wardens.
- Main quest 4 passes it.

Hooks, for minor local quests not written until the owner asks: who pulls the stakes, the youth, the lights.

## Calls for the owner

None: the source is the agent's call on a minor place, within his test.

## Designed and not yet built

Everything on this page.
