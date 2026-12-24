# Helstrom: ways in, streets and squares (owner #108, rows C12 and C13)

The plan of the city, one line each: what runs where and why. Drawn by hand on the plan
(`python -m tools.places planview helstrom`) and in the scene; the checks test only whether a line can be walked.

## What was there (diagnosed 2026-11-29)

- World road 266 (Thtithil-Gah to Wamasu-Uxith) ran through the west districts with no street meeting it, its painted bed
  under the tower of house 32, houses 28, 60, 16, 27 and 44's dirt dome and five cave rocks (running the ways check did not
  find it, because the walking mesh went round them). Roads 264, 265 and 271 ended at Helstrom's road node 7,000 units north-east of
  the nearest house, across a marsh channel, with nothing leading in.
- No street: 26 door walks, each a private unpainted line to the city tree. The south-west mud quarter and the
  east and north-east domes had no walk; of 22 doorless porches only 3 lay near a walk; house 65's porch faced the
  channel bank, house 51's a Telvanni cap 2 m off it.
- Against Bethesda (Riverwood, measured): each road's arrival is marked on its line; the world road is the main
  street; houses front it 5 to 9 m from its line; doors face it or a short lane; no door faces a back.

## Ways in (each marked on the street's line by a carved totem and a banner of the Xeech-Leel either side, and a lamp post)

- **Xanmeer Way**: road 266 from Thtithil-Gah and the north, where it reaches the city under the old Xanmeer.
- **South Gate**: road 266 from Wamasu-Uxith, where the main street turns east for the Hist Square.
- **The road hub**: roads 264, 265 and 271 meet at Helstrom's node; the East Causeway starts there.
- **The Landing** (boats) and **the root landing** (rootworm) at the Hist Square, as built.

## Streets

- **The West Road** (main street) is the world road itself from the Xanmeer Way to the South Gate, as in Skyrim's
  towns; painted with the world, so not painted again. The houses that stood on its bed were moved off it to front it.
- **The Hist Road** (main street, painted street): from the South Gate east to the Hist Square, so the main street ends
  at the city's centre.
- **Market Street** (second street, narrower, painted as a lane): the walks' own trunk from the Xanmeer past the
  Market Cave Square to the Hist Road, following the source's course where it climbs the terraces over the rock,
  straightened where the ground had nothing to bend round. It ends at the Xanmeer's door, so it is the way from the Hist
  Square to the Xanmeer; the West Road's head passes 40 m below the door and meets Market Street's last stretch.
- **The East Causeway** (painted street, 256 wide): from the road hub, carried dry over the ford 50 m outside the
  city on a timber deck of the landing's pier pieces, coming down at the gate head between its two banner poles; in past
  the Causeway Watch's tower, the first roof that a walker reaches, its door on the road; west across the flat ground by
  the channel, where the raftwrights, the trappers and the Egg House's people work in the open along the street
  under a line of lamps, to the north-east domes, and on to Market Street by the Market Cave Square. It is the only dry
  way in from the hub that does not climb the east terraces. The world road's last 100 m to the South Gate and to
  the Xanmeer Way are the place's own path rows, so they are painted and cleared as road with the place's ground.

## Squares

- **The Hist Square**: the tree's plaza; the Hist and its pool on the north-east, the market's stalls on the south,
  council house, wardens and smithy east, the landing south-east; surfaced, four lamp posts, two benches facing the
  Hist; the Hist Road, Root Lane and the Landing Walk end in it.
- **The Market Cave Square**: the level ground on Market Street before the cave's mouth; surfaced with a sharp
  edge, stalls at its north and east edges facing in, a bench by the mouth, lamp posts at two corners.
- **The Xanmeer Way** and **the Landing**: arrival spaces, marked thresholds with room to stand.

## Lanes (each one leading to several houses; outlying houses have a short walk of their own)

- **Heights Lane**: the north-west heights' carried walk, past Weighs-Every-Coin's, Poles-Upriver's and Meshu-Ka's
  doors to the West Road.
- **Root Lane**: the east district's carried walk, from Jaxuul-Em's door past Kuxeesh's, 47's, 41's and
  Beelum-Sah's to the Hist Road.
- **Mud Lane**: off the West Road across the gully floor (the south-west quarter's natural yard) up to house 19's
  porch; house 32's tower, moved off the road, fronts the yard from the north; 07 and 17 are outliers on walks.
- **Mound Lane**: off the West Road's bend past house 09's porch to 04's, with a branch down to 01, each porch
  facing it.
- **Dome Lane**: off Root Lane at Jaxuul-Em's, over the col between the domes, past 58's porch to 61's; 51, turned
  to face north, takes a short walk up to it.
- Door walks are cut back to spurs ending on their street or lane.

## Buildings moved or turned

- Moved off the world road's bed: house 32's tower (with its porch and lanterns), houses 28, 60, 16, 27, 44's dirt
  dome (six). Turned: 65 (porch from the bank to the ground east), 51 (to face Dome Lane). Five cave rocks on the road
  and a few palms, a cypress and two small rocks standing in streets taken out; no other building moved.

## Each household its own home (chosen by hand; `rehouse` only carries the choice out)

All seventeen houses were one copied BMV room. Each household now has its own carried home, chosen for who lives
there and for a domed one-door house outside; no plan is used twice. Nesh-Deeka's house still has the source's room
(its quest spots stand in it), and so does Ruusa-Wan's safe house, with a hideout's goods (`interiors alike`: no copies).

| House | Household | Home (King of the Murkmire) | Why |
|---|---|---|---|
| Poles-Upriver's | raft-master, W3 | Seekhat Yol fisher's hut | nets, oars and a smoking rack, for a boat household |
| Weighs-Every-Coin's | market trader, W4 | Alten Meerhleel general store | counter and shelves with the sleeping room behind; four sleep in the back room (a double and two mats), with a way from the door, and the trader and her mate sleep in a double in the front room by the shop, as a shopkeeper sleeps in the shop |
| Meshu-Ka's | the smith, W4 | Seekhat Yol smithy hut | hearth and tool racks; five sleep at home (a double under the north wall, a bed and two mats) with a way to each, and Uxal-Dee, who stands the night watch at the Xanmeer Way, sleeps by day in the Levy Post's free bed, as a guard sleeps at his post |
| Wujeel's | sap and herb seller, W4 | Lilmoth healer's hut | jars and a mixing bench, the record's pick |
| Taleeka-Ma's | tree-minder, W3 | Keeba Hollow tree-minder's house | roots and sap pots |
| Cheeval-Xu's | rootworm caller, W3 | Alten Meerhleel bunkhouse | a household of six: two slept in the tree-minder's hut; rows of plain beds for the Hist's servants, who take turns on watch |
| Nolu-Jeel's | by the tree, W3 | Lilmoth lodging house | a broad room of sleeping places |
| Kuxeesh's | east district, W3 | Lilmoth Pusbottom bunkhouse 3 | sleeping places along both walls |
| Gaxeel-Oru's | handwork, W3 | Seekhat Yol egg-tenders' hut | bench and baskets |
| Beelum-Sah's | W3 | Seekhat Yol elders' hut | hearth in the middle, the double bed and bedrolls round it |
| Jaxuul-Em's | head of the east lane, W3 | Lilmoth merchant manor's second hall | a household of six: the elder's hut had one bed; a broad hall of six sleeping places with a table for the lane's head |
| Kehluk-Aa's | east terraces, W3 | Lilmoth stablemaster's house | kitchen by the door, sleeping behind |
| Hameel-Jo's | fishes the channel, W3 | Seekhat Yol guest hut | sleeping places round a hearth; nets and traps |
| Zhasa-Lok's | woodworkers, W3 | Seekhat Yol carpenter's hut | bench, timber and tools |
| Xaleet-Ur's | snails and eggs, W3 | Lilmoth lumberworks house | a household of six: three slept in the snail-minder's house; a timber house of seven beds |
| Dasheel-Ko's | a trade on the West Road, W3 | Lilmoth Pusbottom bunkhouse 1 | a household of six: two slept in the workshop; five beds and a floor for a mat |

## Beds (the swap pass)

- No fur: each house's own bed frames are the graded fur-free beds of their sleepers' wealth (ArgoniaOwn 000Axx):
  W4 plank or rustic in burgundy, blue or green; W3 green, blue or natural per house; W2 the bare frame; the rest of
  a household of six on CampNewZainab's cloth mat. In the council house the bed is the Xanmeer stone double in
  burgundy; in the lodge, the levy post and the wardens' quarters, the plank beds.
- A better bed when one exists (a quick swap): Weighs-Every-Coin's, Taleeka-Ma's, Nesh-Deeka's, the Boatmen's Lodge's
  inn room.
