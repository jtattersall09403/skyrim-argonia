# Helstrom: its ways in, designed

The design of every way into Helstrom, for its place agent to build by hand in the studio's scene. It follows the
method of [town-approaches](../town-approaches.md); the evidence for the rules is in
[approaches-and-ways-in](../../research/skyrim/approaches-and-ways-in.md). Every finding below that says "today" was
read on 2 December 2026 from the place files on main by `python -m tools.places approach helstrom` (with this
design's ways given to it) and the place map; the owner's own words from his walk the same day are quoted where
they meet.

## The idea

Helstrom is "the immortal capital of the Argonians", never taken, at the heart of the Hist forest on a river fork,
whose "guard is reportedly dangerous" and whose alleys are "both wonderful and dangerous" (story/lore/helstrom.md,
from UESP). The lore's own reading is the design's idea: **a fortress-capital that has never needed walls facing
outward, because the marsh is the wall.** A visitor should feel, on every way in, that the forest closes round them,
that the city was always watching, and that they are let in, not that they broke in. So Helstrom has no ring wall:
its edge is water, mud and the trees themselves, and each way in is a crossing (a causeway, a bridge, a landing, a
root pool's lip) watched by the levy, marked with the Sisei-Xul's banners, and opening onto a street that leads, with
the Hist in sight, to the Hist Square.

## The image (Lynch's five elements)

```
                         N
     Xanmeer Way  [X]--------------------------.                 roads 271, 272 (north)
   (the old Xanmeer, |  West Road (world road 266)  \
    25 m, NW edge)   |                               East Causeway ===[H]  the road hub: roads 264, 265, 271
                     |   Market Street               (over the channel)     (where the map marker stands today)
                     |      \
       heights,      |       \ Market Cave Square
       old city      |        \
                     |    Root Lane   \
                     |                 \
     South Gate  [S]-'---- Hist Road -----> ( HIST SQUARE )--- council house (east, door onto the square's street)
   (road 266 from        (north, then east)    the Hist, 46 m      \
    Wamasu-Uxith, SW)                             root pool: rootworm   \ Landing Walk
                                                                        [L] the Landing: piers, the raft-masters
```

- **Paths**: the West Road (the world's road 266, north to south through the west districts), the Hist Road (South
  Gate to the Hist Square), Market Street (Xanmeer to the Hist Road), the East Causeway (the road hub to Market
  Street), the Landing Walk (the piers to the square).
- **Edges**: the river channels on the east and south (water is the wall), the heights and the old Xanmeer on the
  north-west.
- **Districts**: the old city round the Xanmeer (north-west heights), the west districts along the West Road, the
  market quarter round the Market Cave, the Hist Square with the council house and the wardens, the landing.
- **Nodes**: the Hist Square (the heart), the Market Cave Square, each gate's threshold, the junction of the Hist
  Road and Market Street.
- **Landmarks**: the Hist (`helstrom.LOOK001PLACE`, 46 m high, at the heart) for every way but one; the Xanmeer
  (`helstrom.5DVRC31ENVHAKAGY6PHXWYD2ZM`, 25 m, at the north-west edge) for the Xanmeer Way.

The plan as it stands: `python -m tools.places planview helstrom` (and `--working` while building).

## What is wrong today, and why the owner felt it

| What the owner met | Why, from the files | Rule |
|---|---|---|
| He arrived "at a map point on the east edge", not at a gate | Helstrom has no `arrival.json`: the travel power lands at the place record's point, and the world's map marker stands at the same point (-64896, 74112): the road hub, 330 m north-east of the Hist across a channel, at the East Causeway's start | A2 |
| "Banners and totems frame a path that looks initially like it should go into the city, but it stops after a few yards" | The hub's way in is a pair of totems and Xanmeer banners at the East Causeway's start; the causeway is 160 units wide, unlit for 270 m, its paint overgrown, and it reaches Market Street, not the heart: its streets end 133 m short of the Hist Square | A3, A5 |
| "Blue with red diagonal slash with a sun": banners he did not recognise | The hub's way in carries two Curse of Cipactli Xanmeer long banners (`helstrom.LOOK090PLACE`, `LOOK092PLACE`, CIPHTBMXanLongBannerB2), 11 to 20 m from the arrival, not the Sisei-Xul's (`ArgoniaOwn.esp:00D015`, ArgoniaBannerSiseiXul): swap them | 1 |
| "No streets or paths visible", "paths/roads covered by grass" | The West Road is `trodden` over the world road's paint, the Landing Walk is `trodden` over nothing; the painted streets are grown over (the roads lane mends the paint and the grass; this design asks only that every street of a way be painted) | A3 |
| Services and signs hard to find | The boatmen's lodge has no sign within 10 m of its door; signs are hung but no street is lit to them (the Hist Road has two dark stretches of 144 m) | A5, A6 |
| "Where is the Xanmeer anyway???" | It stands at the north-west edge, 600 m from the Hist Square, and is hidden from 150 m and 60 m out on its own road | A4 |
| It "didn't feel like a city" | No way has a made threshold, a guard at it (the South Gate and the Landing have none within 20 m), a lit street or a landmark in sight: the Hist is hidden from every station of the South Gate and the East Causeway and from the South Gate's first view inside | A4, A7 |

### The South Gate's grass, before and after the road rule

Main's road rule (the build puts a quadrant a road reaches on a grassless base and keeps the grassy ground as a layer
of its own weight) is now drawn by the studio's grass as well. Eye-height strips of the South Gate, standing on the
road 150, 60 and 20 m out, at the threshold and 15 m in:

| Station | Before the rule | With the rule |
|---|---|---|
| 150 m out | road under reeds to the knee | road bare, reeds on both verges |
| 60 m out | road under reeds | road bare, reeds on the verges and under the trees |
| 20 m out | road under reeds | road bare up to the threshold, reeds to the verges |
| Threshold | reeds over the whole frame | road bare, reeds at the verges by the banners |
| First view inside | reeds over the whole frame | bare ground with reeds at the left: the Hist Road does not yet reach the threshold (it starts 35 m north), so this stretch is not a road; extending the street, as the storyboard asks, paints it |

Sheets (build machine): before `/home/ubuntu/wt-approaches/out/places/look/6246aa31/helstrom/013258114-0001-strip--86571-51972.png`,
after `/home/ubuntu/wt-approaches/out/places/look/6246aa31/helstrom/024548979-0001-strip--86571-51972.png`. The
station numbers of the storyboard are unchanged.

## The ways in

Six ways, each a row of `approaches.json` and each built and checked the same way. Distances are along the way.

### 1. The South Gate (the main way, and the arrival)

World road 266 from Wamasu-Uxith comes up from the south-west (road 267, then 266 north). The arrival
(`arrival.json`) stands here: **fast travel and the travel power land 25 m outside the South Gate, facing north-east
at it**, as Skyrim's cities land a traveller at the stables in sight of the gate.

| Station | What is seen, hidden, revealed, heard, met (the storyboard) | Build |
|---|---|---|
| 300 m (on road 267, about -87100, 52200) | Deep canopy. Through a gap cut in the line of sight to the north-east, the Hist's crown stands over the trees, pale against the sky: the walker knows where the city is before anything of it is seen. The city's sound reaches here (the soundscape lane) | Open the sightline: the A4 finding names where it is first stopped; clear that tree or rock (`clear.jsonl`), and the next, and no more |
| 150 m (about -83000, 51300) | The road turns north onto 266. The outskirts begin: a fisher's drying rack and a smoking fire beside the road, an egg-tender's baskets, a carved totem at the turn. The Hist drops behind the trees | A totem (`ArgonianLakeHouse.esl:000013`, 00GV_ArgonianTotem01) at the bend; racks, baskets and a fire from the palette, 5 to 9 m off the road's line, facing it |
| 60 m (about -77100, 51100) | The road rises onto the city's dry ground. Ahead: the gate, two Sisei-Xul banners on poles and two braziers, the levy's post beside it. The walker stands today inside something at eye height here (the finding is stopped 125 units over the ground at the station itself): clear it | Banners: `ArgoniaOwn.esp:00D015` on poles either side; braziers `XanmeerResources.esp:00002C` (XanmeerBrazier) |
| 20 m | The gate is a root of the Hist itself, raised over the road (`King of the Murkmire.esp:035B3B`, HistRoot05, scale 1.3): the city is entered under its tree. Its legs stand off the road's bed, with the road's whole width under it. A run of cypress palisade stands either side (`King of the Murkmire.esp:055575`, CypressStockadePalisadeStraight), each run meeting the root's flank. The west run ends in the great rock beside the road; the east run ends against another root of the Hist, breaking from the ground. So the root is the only way through. A Sisei-Xul banner and a brazier stand at each side, and a levy guard stands at the gate | A guard's work post within 20 m of the threshold (`people.jsonl`, a levy guard's `work.pos`), by day and by night (`place-routines`) |
| Threshold (about -76098, 54600) | Under the root the way narrows to the street's width; a lamp stands at each side just inside | A light at the arch (a lantern from the palette hung by `signhang`, or a brazier) |
| First view inside (15 m in) | The Hist Road runs north, lit, and turns east; the Hist's crown stands at the end over the roofs; the first service (the market's stalls or a sign) is in sight within 60 m | Extend the Hist Road south to the threshold (today it starts 35 m north of it); a lamp at the turn |

### 2. The Xanmeer Way (the old city)

World road 266 from Thtithil-Gah comes from the north-east (roads 272, 273, then 266). The landmark is the Xanmeer
itself, the oldest thing in the city: this way is about age.

| Station | Storyboard | Build |
|---|---|---|
| 300 m | Forest road. Nothing of the city | Nothing |
| 150 m (about -73250, 89400) | The Xanmeer's stepped top shows through a gap in the trees, ahead and to the right: stone, older than the forest. Hidden today (stopped at -75120, 89665) | Clear the named blockers for this sightline only |
| 60 m (about -78900, 88800) | The road runs between the Xanmeer's fallen pieces: a ruined arch beside the road (`King of the Murkmire.esp:04B5E6`, XanmeerRuinArch02) and the pillars already there. Hidden today (stopped at the station itself) | Clear what stands over the road at eye height |
| Threshold (-82983, 88768) | Two Sisei-Xul banners on poles and a brazier at each; a levy guard by night (the record has Uxal-Dee on the night watch here) | Banners, braziers as at the South Gate |
| First view inside | The West Road runs south, lit; Market Street leaves it toward the Xanmeer's stairs (`King of the Murkmire.esp:05BF22`, XanmeerExtStairs01 where the stairs need a foot) | Lamps every 30 m along the West Road's 700 m; today it has stretches of 112 m, 378 m and 136 m with none |

### 3. The East Causeway (from the road hub)

Roads 264, 265 and 271 meet at the hub, 330 m north-east of the heart across a channel. Today this is where
everyone arrives; after this design it is a way in like the others, and the arrival moves to the South Gate.

| Station | Storyboard | Build |
|---|---|---|
| 150 m (on road 264) | The Hist's crown across the channel, to the south-west, over the water: water is the wall, the tree is the city. Hidden today (stopped at -64246, 59028, 20 m up: a crown) | Clear the crown that stops the line, or move the station's view along the road |
| 60 m | The hub: a signpost of the place's culture naming the roads; the causeway's head with two Sisei-Xul banners and braziers | A signpost from the palette naming Helstrom, Thtithil-Gah and Wamasu-Uxith |
| Threshold (-65640, 73988) | The gate head where the timber causeway lands on the city's bank: two Sisei-Xul banners on cypress poles, two carved totems and a lamp post either side of the road; the Causeway Watch's tower stands just inside, its door on the road | The causeway a timber deck of the landing's pier pieces over the ford (a rope bridge was planned here first; the ford is 1.7 m deep and 80 m wide, so the deck carries the road dry); the street 256 wide from the deck's end through the head |
| First view inside | The causeway lands by the Market Cave Square, and its street goes on to the Hist Square (it stops 133 m short today) | Carry the street on to the heart: Market Street and the Hist Road, or a new lane, unbroken |

### 4. The Landing (by water)

The raft-masters' boats and the boat stop at the piers (-63268, 47657). Water is the road.

| Station | Storyboard | Build |
|---|---|---|
| From the water | The Hist over the roofs; the piers with their boats; the lodge's sign at the pier head | The lodge's sign within 10 m of its door (today none: A6) |
| Threshold (the pier head) | A Sisei-Xul banner on the pier, a lantern, a levy guard (none within 20 m today) | A guard's post at the pier head by day |
| First view inside | The Landing Walk to the square, painted (it is `trodden` today: grass grows over it), lit every 30 m (dark for 128 m today) | Paint the Landing Walk as a street; lamps |

### 5. The root landing (the rootworm's drop-off)

The rootworm surfaces at the root pool's west lip under the Hist (-68918, 52936), the map marker "Rootworm Landing
(Helstrom)" beside it. A traveller by root comes up into the heart itself: this way is the reveal all at once.

| Station | Storyboard | Build |
|---|---|---|
| Arrival | Up out of the roots, facing east across the pool: the Hist fills the view, its sap pool, its lanterns; the square opens behind | `facing_deg` for the way (east, 90); the stop's arrival marker turned to face the Hist |
| First view inside | Turning round: the square, the market's stalls on its south side, the council house's door to the east, lamps at its corners | Lamps along the Hist Road's first 52 m (dark today) |

### 6. Fast travel and the travel power

Both land at `arrival.json`, outside the South Gate (way 1). The world's map marker follows it
(`tools/newworld/world/mapdata.py` places it at the arrival), so the map's fast travel and the power arrive at the
same gate.

## The approaches file to write

`approaches.json` in Helstrom's place folder, written by the place agent (routes are the world roads' last 300 m,
read from the place map; the threshold is the route's last point):

```json
{
 "idea": "a fortress-capital that never needed walls: the marsh is the wall; you are let in, watched, and led to the Hist",
 "heart": [-68768, 51636],
 "landmarks": [
  {"id": "hist", "name": "the Hist", "refs": ["helstrom.LOOK001PLACE"]},
  {"id": "xanmeer", "name": "the Xanmeer", "refs": ["helstrom.5DVRC31ENVHAKAGY6PHXWYD2ZM"]}
 ],
 "ways": [
  {"id": "south-gate", "name": "the South Gate", "kind": "road", "road": "266", "threshold": [-76098, 54600],
   "route": "road 267 then 266 from 300 m out (the place map's roads), ending at the threshold",
   "streets": ["<the Hist Road, extended south to the threshold>"], "landmark": "hist", "seen_from": [300, 150, 60]},
  {"id": "xanmeer-gate", "name": "the Xanmeer Way", "kind": "road", "road": "266", "threshold": [-82983, 88768],
   "route": "roads 272, 273, 266 from 300 m out", "streets": ["helstrom.GWKYWS55M5C0W8N49SJGMZ2747",
   "helstrom.HFYJ889FRJQXBTDZ4NV45K4ZCZ"], "landmark": "xanmeer", "seen_from": [150]},
  {"id": "east-causeway", "name": "the East Causeway", "kind": "road", "road": "264", "threshold": [-65640, 73988],
   "route": "road 264 from 300 m out", "streets": ["helstrom.XRWZ1P8ET40TC4NQH6DAF7XYPB", "<on to the square>"],
   "landmark": "hist", "seen_from": [150]},
  {"id": "landing", "name": "the Landing", "kind": "water", "threshold": [-63268, 47657],
   "route": "the channel the boats come up, 300 m", "streets": ["helstrom.BA53CGAKP816MX43T0E8PNG0V4"],
   "landmark": "hist", "seen_from": [60]},
  {"id": "root-landing", "name": "the root landing", "kind": "rootworm", "threshold": [-68918, 52936],
   "facing_deg": 90, "streets": ["helstrom.HFYJ889FRJQXBTDZ4NV45K4ZCZ"], "landmark": "hist", "seen_from": []}
 ]
}
```

and `arrival.json` beside it:
`{"x": <25 m south-west of the South Gate on road 266>, "y": ..., "face": [-76098, 54600], "why": "outside the South Gate, facing it"}`.

## The order to build, and the check each step passes

1. Write `approaches.json` and `arrival.json` as above. `approach helstrom` then lists every finding of this design.
2. **The South Gate**: the arch, the stockade runs, banners, braziers, the lantern, the levy's post; extend the Hist
   Road to the threshold. Passes: A3 for way 1, A7 for way 1. Look: `look helstrom strip south-gate`.
3. **The Hist in sight from the South Gate's stations**: clear, one at a time, what each A4 finding names. Passes: A4
   for way 1. Look: the strip again; the Hist's crown must read in the 300 m still and at the threshold.
4. **Lights along every way's streets** (lamp posts every 30 m at most; braziers at thresholds and junctions). Passes:
   A5. Look: `look helstrom strip <way>` by night (`--night` where the scene offers it) or the along view.
5. **The outskirts of the South Gate** (racks, baskets, fire, totem at the bend), placed by eye 5 to 9 m off the
   road. Look: the 150 m still.
6. **The Xanmeer Way**: banners, braziers, the ruined arch, the Xanmeer's sightline from 150 m. Passes: A4, A5 for
   way 2.
7. **The East Causeway**: widen to 256, the bridge over the channel's arm, lamps, the street carried on to the
   heart, the signpost at the hub. Passes: A3, A5 for way 3.
8. **The Landing**: paint the Landing Walk, lamps, the lodge's sign, a guard at the pier head. Passes: A3, A5, A6,
   A7 for way 4.
9. **The root landing**: face the arrival east at the Hist; lamps on the Hist Road's first 52 m. Passes: A2, A5 for
   way 5.
10. `python -m tools.places approach helstrom` reports nothing; each way's strip read against its storyboard above;
    the owner's check on #118 names the South Gate arrival and the four other ways to walk.

Every piece named here is held; nothing is new art; none is Nordic except the city lamp post already in use
(`Black Marsh.esm:1DEE16`, Solitude's light post, kept as nearly fine under the owner's case-by-case ruling; a held
Argonian lantern hung from a cypress post is the swap where one reads wrong).
