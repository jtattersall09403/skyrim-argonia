# Tsonac: the city's design

This page sets out what Tsonac is to a player: its quarters, what each building is for and who works it, what a
walker sees first at each way in, the Xanmeer and its rooms, the square with the Hist, the stairs, the signs and the
locks, and which pieces each building is made from. Nothing on it is built yet. The owner ruled on 14 December 2026
that Tsonac is designed and placed by hand round a square with a Xanmeer and a Hist, in Mayan and Aztec stone, with
no thatch: "I approve Tsonac placed by hand round a Xanmeer-and-Hist square"; "I asked for Mesoamerican style stone
architecture". The building numbers are those of the plan drawing, [plan.png](plan.png). Positions are in metres
from the place's record point, east and north, with heights in metres above the sea. The city's stories and quests
are not on this page.

## What Tsonac is

Tsonac is the one city of the Stone-Sleepers, the Argonians of the Arnesian jungle who still build in stone. A
stepped pyramid, the Xanmeer, stands on the top of the hill. At its foot, on a paved square, stands the city's Hist,
which its people say is asleep. The council of elders sits in the Xanmeer, and the tree-minder watches over the
Hist from the hall beside it. Masons, quarrymen, a smith and hunters live on the terraces below. Stone goes down to
the quay on the inlet and by raft to Thorn. Thirty-one people live here.

The city is built on the ground as it is. The hilltop is a flat summit 10.5 to 11 m above the sea, about 57 m from
east to west. Sheer cuts about 10 m high drop from it to the water on the north (a pool that runs into the hill as a
V) and on the east and west (the inlet to Thorn and a western arm of it). To the south the hill falls gently to low
dry ground, 11 m to 3 m over 35 m. No water and no water's edge is changed.

## The quarters

| Quarter | Buildings | Character |
|---|---|---|
| The Xanmeer and the Hist Square | 1, 2, 3, 4, 5 | The heart: the pyramid of the elders, the sleeping Hist and the tree-minder's hall |
| Elders' Row | 6 | Two elders' houses on the summit's west edge, beside the Xanmeer |
| The Masons' Terrace | 8, 9, 10, 11, 12 | The working quarter on the west slope: the two mason families, the quarrymen, the forge and the hunters at the jungle's edge |
| The Water Quarter | 15, 16, 17, 18 | Stone going out and buyers coming in: the lodging house, the carver's yard, the caravan house and the raft quay |
| The Root Landing and the Lower Market | 13, 14, 19 | Where the rootworm sets a traveller down: the market colonnade and the sap-seller |

## The Xanmeer

The Xanmeer is King of the Murkmire's four-stair pyramid with a temple on its top (`XanmeerExtStructure03`,
`King of the Murkmire.esp:045C40`), at a scale of 0.78. It is 45.6 m square and 22.5 m tall, centred at (0, -18) on
the summit, with its south stair facing the Hist. It is the largest thing in the city and is seen from every way in.

Its size was chosen by measuring the mesh's own triangles. At its made size it is 58.5 m square and 28.9 m tall, and
the temple on top has two doorways on each face, 1.8 m wide and 2.93 m clear. The chamber inside is 12.6 by 12.5 m
and 3.47 m high. At 0.45, which first seemed to fit the north-west lobe, the doorways would be 1.32 m high and the
steps 10 cm: a model, not a building a player climbs into. At 0.78 the doorways are 1.40 m wide and 2.29 m clear, the
chamber is 9.8 by 9.7 m and 2.7 m high, and each step is 17 cm high and 16 cm deep. King of the Murkmire places all
its pyramids at their made size and never places this one. Helstrom's Xanmeer (`Black Marsh North.esp:07308C`)
stands at 0.78.

The stairs are steps in the collision too, not a ramp: the collision mesh has the same 2103 triangles as the drawn
one, with a riser of 15.3 units at the made size, 11.9 at 0.78. For comparison, these are the collision risers of
stairs players already climb: King of the Murkmire's `XanmeerExtStairs01` 11.3 units, Riften's temple plaza stairs
20, Riften's canal stairs 31 and High Hrothgar's 18.5.

The seat was found by testing every centre on a 2 m grid for a 45.6 m square over land at least 1 m above the sea.
At (0, -18) the ground under it runs from 8.2 to 11.1 m. Its base is set at 8.6 m on the south corners, and on the
north and west its lowest tier goes up to 2.2 m into the summit. Its north stair ends at y +4.8, on the cliff top
over the tip of the pool, 10.5 m above the water: the pyramid's north face stands over the sacred pool. A stone flight,
seated on the bank, goes down the pool's west side from the north stair's foot to the water's edge (S3).

The world's two roads end at the record point, which lies inside the Xanmeer. They come up to the city's two ways
in (W1 and W2), and the city's own streets take over from there. The road's bed is painted out under the city with
the city's own ground.

**Its door.** The pyramid's tiers slope and have no upright wall face, and every face of the temple is taken up by
its two doorways, so no wall of the pyramid can take the Xanmeer door. The way in is a stone entrance block (2)
against the south face, west of the south stair, at (-11, -43). It is built from the Xanmeer outer set, two
modules wide and two courses high, with its back hidden in the pyramid's slope. On it stands King of the Murkmire's
Xanmeer door group at its made size (`XanmeerLDoor01` 4.6 m wide and 4.2 m tall, with his two wall pillars, the two
Argonian busts and his stair down to the square, at his offsets from Ixtaxh-Thtithil-Meht). The door leads to the
Xanmeer's rooms. The temple on the top is an open shrine with no door: the elders' oath stone, and from its doorways
the whole city and the inlet below.

### The Xanmeer's rooms

Every Xanmeer interior in our mods already serves another place or is the first source for one:

| Interior | Which place uses it |
|---|---|
| TeethofSithisInt01, Int02 | the first source of two ruins: kothringi-ruin-m12-m93 and sunken-ruin-23-m112 |
| TeethofSithisInt03 | Helstrom's Xanmeer |
| IxtaxhXanmeerInterior | lilmothiit-ruin-10-m103 |
| XoceiTluthekInterior | lilmothiit-ruin-1-m107 |
| LilmothRoots | Lilmoth |

So the rooms are made by `place-kit-rooms` from the Xanmeer interior kit, in an empty copy of a source cell, with
its light and sound kept:

1. **The elders' hall**, behind the door: a long hall with the council's stone benches round a sunken floor, where
   the elders sit by day. Open from 8 in the morning to 8 at night; no lock.
2. **The hall of the old foundations**, down a stair from the elders' hall: the lower courses of the hill are older
   Ayleid and Velothi stone, and the Argonian walls stand on them. Open by day.
3. **The mason's cut**, behind a locked stone door (Expert; the key is Akeeta-Sul's) at the far end of the hall of
   the foundations: the cut that went too deep, and past it the rooms where something woke. This is the communion
   deed: the player goes down, puts down what woke and sets the cut stone back. The rooms past the cut are made from
   the Ayleid kit. The cut stone set back is a state of the place, built by `place-story`.

## The Hist Square

The square (3) is a raised stone plaza at the Xanmeer's south foot, from y -41 to y -63 and from x -25 to x +25:
about 50 m by 22 m, level with the pyramid's base at 8.6 m. Its south wall is one course of the Xanmeer outer set
(3.66 m) at the middle and about 4.5 m at the corners, where the slope falls away. Its edges above the slope carry a
low parapet.

The Hist (4) stands in the middle of the square at (0, -52), a young Hist with no sap pool, asleep: no glow, no
torchbugs. It stands inside a ring of carved stone steps, 12 m across, which climb up to its roots in three rings.
The shrine blessing is worked at the ring. By day the tree-minder sits on the ring's top step.

From the square the axis runs from the root landing below, up the Grand Stair, past the Hist, up the Xanmeer's south
stair to the temple on its top.

## The table of buildings

| No. | Name on the door | What it is | Who works it | Open | Openings | What rewards going in |
|---|---|---|---|---|---|---|
| 1 | The Xanmeer | The pyramid, the city's seat; the temple on top is an open shrine | The elders | Always (the shrine) | Four stairs; the temple's eight doorways | The view; the elders' oath stone |
| 2 | Xanmeer | The entrance block and its door, into the elders' hall, the hall of the old foundations and the mason's cut | The council of elders | 8 to 20 | One door, south | The elders; the communion deed; old foundations |
| 3 | The Hist Square | The raised plaza | Everyone | Always | Open | The shrine blessing |
| 4 | The Sleeping Hist | The Hist in its ring of steps | Akeeta-Sul, the tree-minder | Always | Open | The shrine blessing: cures disease, Fortify Heavy Armor for eight hours |
| 5 | Tree-Minders' Hall | The Sisei-Xul's branch: the tree-minder's hall and home, on the square's west side | Akeeta-Sul (trains Alteration to Expert; gives the communion) and the pupil (sells spells at a stall by the door) | 8 to 20; the pupil's stall 8 to 18 | Door east onto the square; two windows | Training, spells, the communion |
| 6 | (two houses) | Elders' Row: the two elders' homes | Two elders' households | Locked by day; the elders are in the Xanmeer | Door east; one window each | Each elder's own things; the council's papers |
| 8 | (two houses) | The two mason families, facing each other across a lane: they quarrel over a seam of good stone | Two mason households | Locked by day | Doors facing; one window each | Tools, the seam's survey, the chisel quest's mason |
| 9 | Quarrymen's House | The quarry crew who take stone from Kaochalit | The quarry crew | Locked by day | Door south | Picks, cut stone, a crew's chest |
| 10 | Gam-Meesh's Forge | An open stone pavilion with forge, anvil, grindstone and armour workbench | Gam-Meesh, the mason-smith (sells tools, arms and hide armour; trains Smithing to Journeyman) | 8 to 20 | Open on all sides | Smithing, his goods; grave-iron (Sisei-Xul) |
| 11 | Gam-Meesh's House | His home beside the forge | His household | Locked when he is out | Door east | His own things |
| 12 | Hunters' House | The hunters' home with the tanning rack outside, at the jungle's edge | The hunters | Locked by day | Door north | Hides, the tanning rack |
| 13 | The Sap-Seller | Shop and home with the alchemy lab | The sap-seller | 8 to 20 | Door east, facing the Grand Stair; one window | Potions, jungle ingredients, the lab |
| 14 | The Lower Market | An open stone colonnade by the root landing, with stalls | Its stall keepers: the carver's family (stone goods), the quarrymen's wives (cloth and tools for Tselan's buyers), a fruit seller | 8 to 18 | Open on both long sides | Each stall's goods |
| 15 | The Quay House | The lodging house: food, a room, the hearth's cooking pot | The innkeeper; Thorn buyers lodge here | Always | Door north onto the quay walk; windows | A bed, food, the Thorn buyer who wants a welkynd stone |
| 16 | The Carver's Yard | An open stone pavilion with stacked hewn stone for Thorn, and the carvers' shop | The stone-carver's family (carved amulets and rings, hides, picks and chisels) | 8 to 20 | Open | Carved goods; the lost cart's story |
| 17 | Caravan House | The stone caravan's owners and the families of its dead guards | The caravan owners | 8 to 20 | Door west | The caravan's ledger and its quarrel |
| 18 | The Quay | The raft quay and the stone landing on the inlet, with the raft to Thorn | The raft-master; Romi-Tei's son at his father's cart | Always | Open | The raft to Thorn (15 gold); rope and travel goods at the cart |
| 19 | The Root Landing | A stone ring round a patch of mud where bubbles rise; the rootworm stop | The tree-minder's pupil, who calls the worm | Always | Open | The rootworm to Helstrom (25 gold) |

Counted against the yardsticks: 19 numbered things, of which 8 are homes (6, 8, 9, 11, 12, and the homes inside 5, 13
and 17), and 12 can be walked into by day. The share of homes is higher than a Skyrim city's fifth because Tsonac is
small: 31 people. Every home has something a player can use; no building is empty of reward.

## Ways in, and the first view inside each

- **The Thorn Causeway (W1),** the road from Thorn and the north-east. It comes down the north-east lobe at 10 m
  above the water, with the inlet on one side and the pool on the other. The first view: the Xanmeer's north face
  over the sacred pool, close and huge, its temple at the top. The way runs south along the strip between the
  pyramid's east side and the cliff over the inlet, and comes down a short flight into the square's north-east corner,
  where the Hist is the first thing seen. The elders' watch on the road to Thorn stands at the causeway's head: a pair
  of carved posts with a lintel, a brazier, and a watchman.
- **The West Way (W2),** the track from Tselan and the west. It comes up onto the north-west lobe at the same height.
  The first view: the Xanmeer's west face, Elders' Row below its corner, and the roofs of the Masons' Terrace below on
  the slope. A pair of carved posts with a lintel marks the threshold; the watchman there tells of the Sarpa raids on
  the road. The way runs south past Elders' Row into the square's north-west corner.
- **The Water Stair (S2),** from the quay. A raft passenger lands at the quay below the Quay House. The first view:
  the stone landing piled with hewn blocks and the Quay House's lodge sign. Over the slope, the top half of the
  Xanmeer and its temple. The Water Stair climbs past the Carver's Yard to the square's east end.
- **The root landing (19),** where the rootworm sets a traveller down. The first view: the Grand Stair (S1) climbing
  straight ahead up the square's south wall, the Hist's crown above it, and over that the Xanmeer's temple. The Lower
  Market's colonnade stands to the right, the sap-seller's door to the left. The landing is at (0, -80), 2.1 m above
  the sea. From a standing eye there, the square's south wall hides the Xanmeer's lower tiers; its upper third and
  the temple, whose top is 31 m above the sea, show over the wall behind the Hist.

None of the ways is a gate: Tsonac has no wall.

## Terraces and stairs

Every stair is a solid flight: closed stone sides and underside down to the ground, seated on the ground or on the
course below it, never a slab in the air (the owner: "the 'stairs', they're just hovering slabs").

| Stair | From | To | Rise |
|---|---|---|---|
| S1, the Grand Stair | the root landing, 2.1 m | the square, 8.6 m | 6.5 m: two flights with a landing |
| S2, the Water Stair | the quay, about 1 m | the square's east end, 8.6 m | 7.6 m: three flights along the slope |
| S3, the Pool Stair | the north stair's foot, 10.5 m | the pool's edge | 10.5 m: a flight down the pool's west side, set into the bank |
| The terrace flights | the square's west wall | the Masons' Terrace, about 6 m | one course, 3.66 m |
| The Xanmeer's stairs | the square | the temple | its own four stairs |

The Masons' Terrace stands about one course (3.66 m) below the square, on ground 4.7 to 7.5 m above the sea, behind a retaining wall of the outer set where the
slope is steep. The Water Quarter stands on the slope's own ground, its buildings on low platforms.

## Who runs it, and how a player can tell

The call is in [runner.json](runner.json): several, lightly. The council of elders governs; it is a people's
council, not a faction, so it shows through its people, its watch and what they say, and hangs no banner. The
Sisei-Xul have their branch in the Tree-Minders' Hall (5), and their banner hangs at its door and nowhere else.
Akeeta-Sul and Gam-Meesh are the order's teachers here. The Xeech-Leel and the Toh-Reel-Ka have no one here: the
record's `the_state` says why.

## Signs, banners and locks

Every sign is chosen from the palette (`python -m tools.places search palette`) for what it was made for:

| Building | Sign or banner |
|---|---|
| 2, the Xanmeer's door | two Xanmeer banners (`XanmeerBanner01`, made for a xanmeer's walls and door), either side of the door group |
| 5, Tree-Minders' Hall | the Sisei-Xul's banner (`ArgoniaBannerSiseiXul`) at the door; the spell seller's woven disc (`ArgoniaSignDiscSpells`) at the pupil's stall |
| 10, Gam-Meesh's Forge | the smith's woven disc (`ArgoniaSignDiscSmith`) on a post at the pavilion's front |
| 12, Hunters' House | the hunters' hide banner (`00GV_Banner01`) |
| 13, The Sap-Seller | the sap seller's woven disc (`ArgoniaSignDiscSap`) and a reed-mat trade banner of the same mark |
| 14, The Lower Market | a line of bunting (`ALPAClutterFlagLine01`) along the colonnade; the general trader's disc at the carvers' stall |
| 15, The Quay House | the lodge's woven disc (`ArgoniaSignDiscLodge`) at the door, seen from the quay |
| 16, The Carver's Yard | the general trader's woven disc (`ArgoniaSignDiscTrader`) |
| The ways in | a carved totem (`00GV_ArgonianTotem01`) beside each pair of posts |

No Dunmer cloth and no board signs: they are not Stone-Sleeper things. The streets carry no name posts: Tsonac is
small and its people steer by the Xanmeer.

Tsonac is prosperous (wealth band P4) and friendly. Homes are locked on the inside by the household's richest
member, Novice for the masons, hunters and quarrymen, Apprentice for the elders. The sap-seller, the carvers and the
caravan house lock at night (Adept). The Quay House, the Tree-Minders' Hall and the Xanmeer's door have no lock. The
door to the mason's cut is Expert, its key Akeeta-Sul's.

## The pieces of each building

The pieces named are from our mods. "Needs made piece" is a shape none of our kits has, for the Tripo kit lane; the
numbers are those of the list in `~/.argonia/state/tsonac-design.md`.

| No. | Made from | Needs made piece |
|---|---|---|
| 1 | `XanmeerExtStructure03` at 0.78, whole | none |
| 2 | Outer set: `XanmeerExtWall01`, `XanmeerExtWallCor`, `XanmeerExteriorFloor`; the door group: `XanmeerLDoor01`, `XanmeerExtWallPillar01`/`02`, `XanmeerBustArgonian03Closed`, `XanmeerExtStairs01` | none |
| 3 | Outer set walls and floor for the plaza; `XanmeerExtStairs01` flights | 6 (solid flight), 7 (parapet) |
| 4 | A young Hist; `XanmeerPedestal01` steps for the ring | 11 (ring of steps with an open centre for the roots) |
| 5 | Kit house: `XanmeerExtWallSmall01` walls, `XanmeerExtWallPillar04` piers, the door group `XanmeerLDoor03` | 1 (flat roof with cornice), 2 (window wall), 5 (house platform) |
| 6, 8, 9, 11, 12, 13, 17 | Kit houses as 5 | 1, 2, 3 (a house-sized door frame), 4, 5 |
| 10 | `XanmeerExtStructure07`, whole (an open pavilion on square piers, 15.9 by 8.5 m) | none |
| 14 | `XanmeerExtStructure10`, whole (a colonnade open on both long sides, 25.7 by 9.7 m) | none |
| 15 | Kit house, two blocks joined | 1, 2, 5 |
| 16 | `XanmeerExtStructure07`, whole | none |
| 18 | Outer set walls and floor along the bank | 8 (quay edge with a mooring post) |
| 19 | `XanmeerPedestal01` steps round a mud patch, the bubbles as a placed effect | 11 |
| S1 to S3 and terrace flights | `XanmeerExtStairs01` with outer set walls closing their sides | 6 |

All the houses have flat stone roofs behind a carved edge, not the thatch the kit house recipe gives elsewhere: the
owner ruled out thatch for Tsonac.

## Designed and not yet built

Everything on this page. In order of work, by `place-system`: the plaza and terrace walls, the Xanmeer and its
entrance block, the houses and pavilions (`place-kit-structures`); the Xanmeer's rooms and the houses' rooms
(`place-kit-rooms`, `place-rooms`); the people (`place-people`, 31 by the record's demographics); the streets and
stairs (`place-streets`); the dressing, signs, light and stock. The boat to Thorn is built when Thorn's end of the
route has its operator.
