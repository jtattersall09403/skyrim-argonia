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
- Done: .4's loft walks again (bed back on the maker's mesh); couples share doubles; .10 doll on the floor.
- Homes dressed by hand, 02:01-04:00, 12 rooms (~5 rooms/hour): .0, .2, .3, .5 (inspector: only the maker's
  shell), .6 (couple's double upstairs; Kassa-Weel's bed off the wing wall), .15 (couple's double SE; Imeel-Vah to
  the east wall, touching the maker's drying stand's foot: accepted; Bakheel-Ne to the south wall; rugs clear),
  Root Talk House (RP29045 onto the maker's mesh; RP29046 out), Causeway Watch (oven out of the walls, loose
  firewood out, weapon rack to the west wall), Strongroom (coffer settled), .8 (the two beds stand under the mud
  dome's slope: moved 30 outward they cut it, so they are at the wall: accepted).
- Accepted: facing boards cutting furniture in .4 and .17 run behind the backs of beds, cupboards, crates and
  shelves set against the wall (moves either way cut the boards on the other side of narrow bays); seen from the
  room a board meets the piece's back as a wall does.
- Full check 2026-12-16 05:38 (hel-dress-chk6): 25/25 green. R29 closed: Saxeena (Meshu-Ka's grown daughter) lodges
  with Xaleet-Ur's household (.16) in Ruzeel-Ai's freed bed LOOK645SWAP (her mat out of .3; people rows, source,
  people.md agree; reach door to bed 10.9 m). Overlaps: .3 Bexeeh-Tul's bed 16 N and the maker's ingots 58 E off it;
  .2 double 25 W off the shelf. ask:i128-38, -39 marked proven by place-dressing. Inspector on .3's sheet: the
  ingots read cold copper on the maker's ash by the wall (eye view 053850872); fires, lamps, fish board and the cut
  corner are the maker's (accepted, as the earlier read).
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
