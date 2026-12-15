# Helstrom: the interiors audit (owner #128 items 38, 39; 2026-12-15)

Every room behind a Helstrom door, judged against the building outside it, its use and its household. Sizes are
measured in game units (70 to a metre): a room's shell is its floor's real triangles (width x depth, ceiling height, levels), re-measured 2026-12-15 where the first pass had read the cell's whole extent; the building is its
model's own bounds at its scale.

The bar is Skyrim's own, measured over 66 vanilla buildings with their rooms (Skyrim.esm read, 2026-12-15;
`docs/research/skyrim/interior-to-exterior-size.md`): a farmhouse, inn or longhouse holds a room 0.89 to 1.42 times its own width; a city house 1.0 to
1.6 times, the 90th percentile 2.06 and Riften's largest 2.26; only Markarth, whose rooms are cut into the rock behind
a facade, runs 2 to 10 times. So a room here is wrong for its building when it is more than 2.3 times the building's
width (no Skyrim house behind a freestanding building goes past it), or when its shape cannot be that building (two
storeys behind a one-storey hut, a cave behind a house door). The width ratio is in each row.

The buildings outside are of four kinds, all mud:
- **Tower**: the Velothi mud dome tower with its entrance porch, 1,360 x 1,700 (19 x 24 m), 15 m high.
- **Dome**: the low mud dome, 985 to 1,280 across (14 to 18 m), 6.5 to 8 m high.
- **Hut**: the small mud dwelling, 525 to 590 across (7.5 to 8.4 m), 4.5 to 5 m high, one storey.
- **Mound**: the source's own Telvanni-cap mud mounds, 1,415 to 2,012 across (20 to 29 m), 15 to 19 m high.

Hand dressed: the record of an agent's room-by-room pass (`STATE-interiors.md`, the lanes' commits) and the still.
Beds: from the geometry check `interiors check` (`blocking`: furniture at a stair head or foot, a doorway, an
arrival; a bed free of every wall), filled in as each room is done.

| Room | Outside | Room's source | Room size | Fits? | Hand dressed | Beds (sleepers) | People | Verdict, worst for a player first |
|---|---|---|---|---|---|---|---|---|
| The Singing House | Tower | KotM Lilmoth lumberworks hall (re-housed from Keeba Hollow's root caverns) | the hall, one storey | yes | yes | none | Huzeel-Tan, one shift | done: re-housed into a hall of the tower's size and dressed as the house of the dead |
| The Tree-Minders' Hall | Cave mouth in mud rocks | KotM Keeba Hollow's Hist root halls (KeebaRoots), cut to its first halls, ends capped | the first halls | yes | yes | healing beds | Taleeka-Ma | done: the living-root hall the record promises (p046), dressed with its enchanter, beds and lights |
| The Offering House (2) | Hut | KotM Lilmoth bakery | shell 1,032 x 576, ceiling 695, two storeys | no (two storeys behind one) | yes (153 rows) | none | Meeja-Tsoi (quest) | kept: a room a quest stands in keeps its plan (Meeja-Tsoi's quest) |
| The Pottery (12) | Hut | KotM Lilmoth glass foundry | shell 1,056 x 912, ceiling 255, one storey | yes | yes (73 rows) | none | 2 | look |
| Gaxeel-Oru's House (.10) | Hut | KotM Seekhat egg-tenders' quarters, one storey (re-housed) | 768 x 1,008, ceiling 264 | yes | yes | beds (4) | 4 | done: re-housed and bedded; one bed stands free as its maker set it |
| Hameel-Jo's House (.14) | Hut | KotM Seekhat guest hut (SeekhatAccommodationHut), one storey (re-housed) | 768 x 1,008, ceiling 264 | yes | yes | beds (4) | 4 | done: re-housed and bedded |
| Xaleet-Ur's House (.16) | Hut | KotM Lilmoth lumberworks barracks | shell 1,056 x 912, ceiling 255, one storey | yes | yes (154 rows) | 6 (3) | 3 | look |
| Beelum-Sah's House (.11) | Hut | KotM Seekhat elders' hut, one storey (re-housed) | 840 x 552, ceiling 279 | yes | yes | beds, a double for the couple (4) | 4 | done: re-housed and bedded |
| The Hide House (6) | Hut | KotM Lilmoth carpenters | 1,049 x 1,264 | yes: width 2.3 times, Skyrim's top | yes (Gate) | none | 3 | look |
| The Net Loft (8) | Hut | KotM Lilmoth fishery | 1,049 x 914 | yes: width 1.9 times | yes | none | 3 | look |
| The Smokehouse (17) | Hut | KotM Seekhat fisher's hut | 1,129 x 563 | yes: width 2.1 times | yes | none | 2 | look |
| Ajum-Teel's House (38) | Hut | KotM Seekhat tree-minder's hut | 1,148 x 615 | yes: width 1.9 times | yes | 1 (1) | 1 | look; bed |
| The Market Smithy | Dome | KotM Lilmoth ironworks | shell 768 x 624, ceiling 402, one storey | yes | no (11 rows) | none | Bexeeh-Tul | look; its loose rags, chisels and hoe are items a player takes |
| Wujeel's House (.4) | Mound | KotM Lilmoth healer's hut | 914 x 1,049 | yes | partly | 4 on the ground floor, one a double for Wujeel and Heeshu (5) | 5 | beds done by hand (the loft is reached only by a ladder, so no bed there); dress for an apothecary's household |
| Poles-Upriver's House (.0) | Mound | KotM Seekhat fisher's hut | 1,129 x 563 | yes | no (6 rows) | 6 (6) | 6 | dress by hand; beds |
| Weighs-Every-Coin's House (.2) | Mound | KotM Alten general store | 1,494 x 559 | yes | no (4 rows) | 4 beds, 6 places (5) | 5 | dress; beds |
| Meshu-Ka's House (.3) | Mound | KotM Seekhat smithy hut | 1,171 x 1,488 | yes | partly (F137 beds) | 4 beds, 5 places (6) | 6 | one sleeper short of a bed; dress; beds |
| Taleeka-Ma's House (.5) | Mound | KotM Keeba tree-minder's house | 1,806 x 1,558 | yes | no (5 rows) | 5 (5) | 5 | dress; beds |
| Cheeval-Xu's House (.6) | Mound | KotM Alten bunkhouse | 1,049 x 1,424 | yes | no (5 rows) | 5 (5) | 5 | dress; beds |
| Nolu-Jeel's House (.7) | Mound | KotM Lilmoth cogworks bunkhouse | 1,901 x 1,329 | yes | yes (146 rows) | 6 (6) | 6 | beds |
| Nesh-Deeka's House (.8) | Mound | Black Marsh's own Argonian house | 4,299 x 3,899 | the source's own room for this mound | yes (Mud Lane .8) | 3 (2) | 2 | beds |
| Kuxeesh's House (.9) | Mound | KotM Lilmoth Pusbottom bunkhouse 3 | 1,415 x 1,981 | yes | yes (263 rows) | 9 (6) | 6 | beds |
| Jaxuul-Em's House (.12) | Tower | KotM Lilmoth merchant manor 2 barracks | 1,901 x 1,329 | yes | yes (Mud Lane .12) | 6 (6) | 6 | beds |
| Kehluk-Aa's House (.13) | Tower | KotM Lilmoth stablemaster's house (re-housed: .13 and .14 had one plan) | 1,080 x 960, three levels | yes (the tower is 15 m high) | no | beds (3) | 3 | dress |
| Zhasa-Lok's House (.15) | Dome | KotM Seekhat carpenter's hut | 853 x 683 | yes | no (5 rows) | 6 places (6) | 6 | dress; beds |
| Dasheel-Ko's House (.17) | Dome | KotM Lilmoth Pusbottom bunkhouse 1 | 1,901 x 1,329 | yes (taller than the dome) | yes (Mud Lane .17) | 6 (6) | 6 | beds |
| The Root Talk House | Tower | KotM Keeba elder's house | 2,341 x 2,172 | yes | no (6 rows) | 4 (0) | elders' sittings | dress as the tribes' hall |
| The Causeway Watch | Tower | KotM Alten dockmaster's house | 798 x 677 | yes (small) | partly (14 rows) | 1 | watch | dress |
| The Feather Exchange (10) | Tower | KotM Lilmoth plantation storehouse | 1,901 x 1,329 | yes | yes (Gate) | none | 2 | look |
| The Sap House (14) | Tower | KotM Lilmoth distillery | 1,049 x 1,596 | yes | yes | none | 4 | look |
| The Raftwrights' Tower (36) | Tower | KotM Lilmoth shipwright | 1,049 x 914 | yes | yes | none | 4 | look |
| The Stew Pot | Tower | KotM Lilmoth taverna | 2,578 x 1,442 | yes | yes (118 rows) | inn | 3 | look |
| The Council House | Tower | KotM Lilmoth merchant manor 1 | 1,629 x 1,543 | yes | yes (385 rows) | 1 (1) | 2 | look |
| Council Wardens' Quarters | Dome | KotM merchant manor 1 barracks | 1,901 x 1,329 | yes | yes | 6 (6) | 6 | beds |
| Council Strongroom | inside the Council House | Baan Malur wine cellar | 1,450 x 930 | yes | no (2 rows) | none | none | look |
| The Pilgrims' Rest (1) | Dome | KotM Lilmoth lodging house | 1,165 x 1,155 | yes | yes (Gate) | 6 (inn) | 2 | beds |
| The Carvers' Hall | Dome | KotM Yusik and Yei's workshop | 1,571 x 893 | yes | yes (206 rows) | none | 2 | look |
| The Weavers' Hall (37) | Dome | KotM Lilmoth windmill house | 1,901 x 1,329 | yes | yes | 1 | 2 | look |
| The Egg House (40) | Dome | KotM Hidden Nest home | 1,746 x 1,680 | yes | yes | 3 nursery beds | 1 | look |
| The Levy's Post | Dome | KotM Lilmoth guardhouse | 1,078 x 914 | yes | yes (69 rows) | 4 (3) | 3 | beds |
| The Balm House | Hut | KotM Lilmoth apothecary house | 778 x 642 | yes | yes (81 rows) | none | 1 | look |
| The Raftwrights' House | Hut | KotM Alten dockmaster's house | 688 x 595 | yes | yes | 1 double (2) | 2 | beds |
| The Trappers' House | Hut | Cipactli hut 8 | 839 x 882 | yes | yes | 1 double (2) | 2 | beds |
| The Mat-Keepers' House | Hut | Cipactli hut 5 | 839 x 882 | yes | yes | 1 double (2) | 2 | beds |
| Gojeel-Mur's House | Hut | Cipactli hut 4 | 839 x 882 | yes | yes | 1 double (2) | 2 | beds |
| Mulaxi-Re's House | Hut | Cipactli hut 3 | 839 x 882 | yes | yes | 1 (1) | 1 | beds |
| The Scale-Groomer's Hut (3) | Cipactli hut | Cipactli hut 1 | 699 x 699 | yes | yes (Gate) | 1 | 1 | look |
| Zeexa-Num's Hut (20) | Cipactli hut | Cipactli hut 4 | 699 x 699 | yes | yes | 1 (1) | 1 | look |
| The Trappers' Hut (39) | Cipactli great hut | Cipactli great house | 909 x 909 | yes | yes | none | 1 | look |
| Sithis Hut | Cipactli hut | Cipactli hut 7 | 699 x 699 | yes | yes | none | none | look |
| The Market Cave | cave mouth | Black Marsh's own cave | 1,266 x 2,048 | yes | yes (#126) | none | 3 sellers | look |
| The Boatmen's Lodge | the ship | Black Marsh's ship hold | the hold | yes | yes | 4 (1) | 2 | look |
| Ruusa-Wan's House (safe house) | below a hatch | Black Marsh's own Argonian house | 4,299 x 3,899 | the owner's ruling (a room below a hatch) | yes | 6 bedrolls (1) | 1 | look |
| The Xanmeer | the temple | KotM Teeth of Sithis throne wing | 4,519 x 6,949 | yes | yes | 2 mats (Name Room) | 10 | look |

"look" means the room fits and was dressed by hand; it is still looked at from inside and given the changes it
truly wants. "beds" means its beds are judged by the geometry check and by eye.
