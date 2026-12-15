# Helstrom: state (current truth)

- Helstrom is the capital of the Root-Folk, the Argonian tribes of Black Marsh's interior, built round their Hist:
  the Helstrom of the old Black Marsh & Valenwood mod carried whole, built as a city to design.md (issue #118).
## Done and landed
- Staffing: 20 trade buildings with working days, 10 traders, 3 trainers, the Pilgrims' Rest's mat to rent; shops
  lock when their people are out, workshops and inns stay open.
- Tower units at 1.02 (no return to 1.3, F056); the Council moved 360 east whole. Room names on the doors.
- Signs and banners (lane helstrom-signs): 15 Xeech-Leel banners on poles, 10 Xanmeer banners inside the Xanmeer (6 in the hall, 2 in the Runners' Room, 2 in the Name Room; refs.jsonl of HelstromXanmeer, F065), 2 Sisei-Xul at
  the Tree-Minders' Hall; trade discs on posts and walls; the general trader's disc where a trade has no mark.
- Seating: 22 sunk doors cut to the sill with a level yard; floating lean-tos and lamps seated; built check 23 of 23.
## Doors: the maker's doors where the maker put them (owner, 2026-12-08); doors_owed.jsonl rows 43 to 83 done; the
  Mat-Keepers' room door stays on the floor (F044); walls faced in every room, door surrounds included.
## Open, reported to the lead: hearings never start (chance-based starts); arrest uses the Orc line (guards-no-jarl).
## 2026-12-11: Market Cave wares and light (F135, F096); cook pots the Skyrim way; F137 beds and sabre.
## 2026-12-12 F122 arrivals: set from the rooms' triangles (lane helstrom-f122); door check 0 failing.
## 2026-12-15 #128 items 38, 39 (lane helstrom-128; report ~/.argonia/state/helstrom-128.md)
- Done, 7 of 13 rows, each with its proof (stills under out/places/look/5fcbcdf1/helstrom/ of that lane):
  Singing House (lumberworks hall, dressed); Tree-Minders' Hall (root halls cut, capped: `kit leaks` sealed;
  walks its source mesh cut to its box: one island over arrival and seats); .4 and .17 beds off the stair heads;
  re-housed to fit their huts and bedded: .10, .11 (overview 193554023-0002), .14, .13 (stablemaster's house);
  .4 Sakka-Zuul's bed (at 193056689-0001). Last place check (hel128check8): only takeable and bed reds, cured after.
- Barge lane's owed: cooks_owed emptied (the hold's pot out, Sleeps-Last at a browse marker behind her serving
  table, at 202115645-0003; give 16 now the Stew Pot's pot). takeable_owed emptied, but the swaps' rows were
  re-keyed after the last check: unproven; the next build's `takeable` check is their proof.
- Successor's list, in order: (1) build and check; if the Market Smithy's rags, chisels and hoe (or any other
  takeable) still fail, swap them for their item twins as ~/.argonia/state/barge-128.md words it; a spit pot hung
  over a fire stays. (2) Bed moves made by numbers, unlooked: .4 LOOK665/668 (668 now on the ground floor),
  .10 LOOK037, .17 LOOK690: look at each. (3) Near copies (`interiors helstrom alike`): Smokehouse/.0 (strip the
  Smokehouse's household things, ~/.argonia/scratch/helstrom-128/smoke_strip.py, add fish racks; .0 cannot be
  re-housed: Jeelixus's chest 1C1C95 is named by stock and scenes), .12/Wardens' Quarters, Feather Exchange/
  Weavers' Hall. (4) interiors-audit.md: shells re-measured (Offering House kept for Meeja-Tsoi's quest; Pottery,
  .16, Market Smithy fit). (5) .3 one sleeper short; free beds in .0 .2 .3 .5 .8 .15. (6) Dress by hand .0 .2 .3
  .5 .6 .15, Root Talk House, Causeway Watch, Strongroom. (7) A tanning rack if a tanner needs one.
- Room-alone tools: a room daemon starts in 4 min, then a swap 34 s, an `at` look 1 to 2 min; .11's overview 10 min
  with the start; the exterior daemon 10 min. No whole room dressed this way yet, so no rooms-per-hour figure.
- Traps: a row written for a source ref carries `src` = the ref's own id (the bundle's `src` is the plugin name);
  a re-house leaves stock rows on the old plan's containers (re-key in sources/stock/places/helstrom.json, then
  `stockdb load`) and needs the hut's second frame's leaf hung shut; a give promise keeps its key (`key(where, "")`);
  a load door carries no `name`; a look commit in .4 moved 11 facings off the door surround (diff moved rows).
## Owed at the next walk
- Each keeper at the new spot, talked to from the floor; the cook fires from standing height; XSGMEE, 11GR3E,
  8G52S8, the hearings, the Tally chests, the trainers' menus, the Hist's torchbugs at night; the cave's light.
## Decisions
- #126 item 1: the Xanmeer's door (TP78) with King of the Murkmire's wall pillars and its dressing moved whole
  (+87,+1497) into the temple's battered base wall east of the stair, leaf 16 proud at the foot as his; was 4.4 m
  out from the stair's foot (an agent's seat, src none, accepted). Item 2 (ship HUD): MN05's XTEL-less AutoLoadDoor01
  in ArgoniaQuests is the quests lane's; the ship's door pairs measured sound, unchanged.
- Sunk houses: the bank in front was the fault, so the ground is cut (the arch and the dome are separate units).
- Footing reads the built land, a few units over the files' ground: cut a yard 8 to 14 under the sill.
