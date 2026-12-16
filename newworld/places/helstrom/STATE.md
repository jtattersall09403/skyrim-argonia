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
## 2026-12-16 #128 items 9, 25, 38, 39 (report ~/.argonia/state/helstrom-128.md)
- Done, proved by build+check hsucc6 (25/25 green) and reach: .4's loft walks again: Lieshu's bed LOOK669 stood off
  the maker's mesh, so the build meshed the room afresh and lost the stair; the bed is now at (4765,-7440) on it, the
  lodger's bed 4161C3 45 north, table 4161C4 (with its rags) into the NE corner, rug 4161DA off the bed (straddles 0).
  reach bench 4161B7 to loft bed: yes 20.6 m. .3: Meshu-Ka and Neeshal on double LOOK510, Ekaneesh on LOOK511.
  .10 doll 19DFDC on the floor at its shelf's foot (floaters 0). Neeshal tans at the smithy rack WY5Z0 12-13 (every
  hide trade has a rack within 4 m of its stop: no new rack). The build now names pieces off a room's source mesh.
- 2026-12-16 02:01-02:55 (4 houses in ~54 min, ~4.4 rooms/hour): DONE .0 (couple's double, lodger+porter share a
  bed by sleep hours, 2 beds out, net basket, trodh, cane bundle), .2 (3 beds to walls, feathers), .3 (beds to walls,
  Saxeena on a cloth mat in the forge corner: accepted free, no wall left), .5 (Taleeka-Ma+Jeenaxi share a double
  upstairs; off-mesh LOOK673 deleted; Heetaxi's bed under the upper floor on the maker's mesh: accepted free, that
  side has no wall). Sources' own pieces outside a room or crossing (.2's hidden chest 0F26DF) left as the maker set.
- 2026-12-16 02:57-03:39 (3 rooms in ~42 min, ~4.3 rooms/hour): .5 read by an inspector: only the maker's shell (tree,
  roots, floor joins, lights): accepted. .6 (couple's double upstairs, 629 out; Kassa-Weel's bed off the wing wall),
.15 (couple's double SE corner, 575 out; Imeel-Vah to the east wall by the chest, touching the maker's drying
  stand's foot: accepted; Bakheel-Ne to the south wall; rugs clear; sweep marker out from under a bed), Root Talk
  House (RP29045 onto the maker's mesh by the west partition; RP29046 out: no free wall on the mesh).
- Next, in order: (a) Causeway Watch, Strongroom, .8 (2 free beds), each by place-dressing; (b) wall-facing bleeders (.4 52, .17 ~250) judged by looking; (d) item 25 bare ground: `draft bare
  --only <36 row ids>` gives the marsh twins but puts a 7th land texture in 6 quadrants (build fails; quadrants
  (-17, 18)q1;(-18, 11)q3;(-18, 18)q1;(-19, 13)q1;(-19, 16)q0;(-21, 14)q0): tool fix owed
  (choose a twin the quadrant already keeps, else the street texture), then rerun.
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
