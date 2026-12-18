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
## 2026-12-16 #128 items 9, 25, 38, 39 (report ~/.argonia/state/helstrom-128.md): homes dressed by hand (12 rooms),
  couples share doubles, Saxeena lodges in .16; full check 25/25 green at 24a132198. Accepted: facing boards behind
  furniture backs in .4 and .17; .8's beds at the dome wall; .3 and .2 overlaps by the maker's pieces.
## 2026-12-18 #128 item 72 (lane helstrom-128b, report ~/.argonia/state/helstrom-128b-128.md): signposts and lights
  by wayfinding.md: 12 direction posts (palette kind direction-post, at most 4 arms, each named by ref `shown`), a
  Xanmeer fire at each fork, 30 torchbug jars on Root-Folk walkway poles (scale 2, jar seated on the top) along the
  lanes; no dark run over 30 m. Place check 25/25 green; landed. Owed: the night look and the arms' crosshair names
  in the game (walker cards, NEW-SHAPE).
- Traps: warm the index with `git status` before the first look. Source rows unchanged by us live in the source
  bundle, not refs.jsonl: list a room with tools.places.look.scene.Scene.
- Speed: work by numbers, not stills: `look in <room> probe <id>` gives each box; `interiors check --session` after
  each batch. A rug moved without `--piece` carries the beds on it; a clothes chest moved carries a chair touching
  it. Off-mesh test without a build: build.source_interior_navmesh(I) with I from out/places/shards/helstrom/
  plan.json, then build.uncovered on the bed's centre. Couples share a double (swap keeps the id and owner);
  people.jsonl bed refs re-pointed by hand for any bed deleted. Run look tools from the worktree root.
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
