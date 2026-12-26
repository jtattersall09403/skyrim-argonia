# Road, street and lane edges: Skyrim's answer, measured, and ours

Owner #118 items 61, 62 (decision 0034). Skyrim.esm with Tropical Skyrim's LTEX overrides; numbers in
`newworld/sources/skyrim_road_edges.json` (`tools/newworld/world/edges/`); wild-road texture and roadside counts from
[nw-02 ground rules](../phases/research/nw-02-ground-water-rules.md) s2.3, s2.4. Distances are from the edge of the
walked surface (road mesh edge 3.45 m from the spine; a street's edge is its last vertex with trodden ground 0.5+).
Density is per 100 m² of ground in the band. Item 59 stands: nothing grows or stands on the surface.

## (a) The texture band and its edge

| | surface | 1-2.5 m out | 2.5-4.5 m | 4.5-6.5 m | 9-12 m |
|---|---|---|---|---|---|
| Skyrim village street, trodden weight (Riverwood, Rorikstead, Morthal, Dragon Bridge, Ivarstead) | 0.91-0.98 | **0.04-0.13** | 0.01-0.04 | 0.00-0.03 | 0.00-0.02 |
| Skyrim town lane (Whiterun, Riften) | 0.98 | 0.10 | 0.03 | 0.01-0.02 | 0.00 |
| Skyrim same, grass-bearing ground | 0.01-0.97 | 0.18-0.69, its background from here | = background | = background | 0.21-0.91 |
| Skyrim wild road, dirt under the mesh (from the spine: 3/5/8 m) | mesh | 0.46-0.98 / 0.24-0.92 / 0.07-0.67 | | | |
| Ours, world road and every place path (roadpaint ramp, grassless) | 0.97+ | 0.73 major, 0.69 minor | 0.54 / 0.45 | 0.33 / 0.18 | 0 at 8.55 m / 6.84 m |
| Ours, grass-bearing ground by a world road (built world, 6,000 samples) | 0.03 | 0.15 (0-2 m) | 0.37 (2-4) | 0.68 (4-8) | 0.77 |

Layers: one trodden LTEX per street, the hand-over one vertex (1.8 m) wide; vertex colour is not used at the edge
(luminance 220-250 on and off; only Riverwood and Riften streets darken, 7 to 25 below their verge).

## (b) What grows how near the edge (per 100 m²; 0-2 / 2-4 / 4-8 / 15-30 m)

| | trees | shrubs, ferns | flowers, herbs |
|---|---|---|---|
| Villages (5) | 0.2-5.1 / 0.4-0.9 / 0.1-0.5 / 0-0.3 | 0.6-1.9 / 0.4-1.2 / 0.2-0.6 / 0-0.1 | 0-0.6 / 0-0.4 / 0-0.1 / 0 |
| Towns (2) | 0.6 / 0.2-0.7 / 0.1-0.4 / 0.2-0.6 | 1.6-1.9 / 1.0 / 0.4-0.6 / 0.6-1.5 | 0.3-0.5 / 0.1-0.4 / 0-0.2 / 0-0.1 |
| Wild (Whiterun, Falkreath, Hjaalmarch) | 0.2-0.7 / 0.4-1.0 / 0.3-0.9 / 0.3-0.6 | **1.3-2.3** / 0.9-1.6 / 0.5-0.7 / 0.1-0.5 | 0.3-0.5 / 0.1-0.3 / 0.1 / 0.1 |
| Wild, nearest (s2.4) | p5 2.3-4.1 m (p1 1.1-2.5) | p5 0.3-0.7 m; 9-24% within 1 m | 11-26% within 1 m |
| **Ours, world roads** | 0 / 0 / 0.03 / 0.21 | 0.05 / 0.13 / 0.14 / 0.22 | 0.10 / 0.15 / 0.13 / 0.18 |
| Ours, the rules | canopy 0 to 8 m from spine, ramp to 12 m | understorey thinned with canopy | |
| Ours, places | always cleared: street half 1.8 m + 0.7 m, door front 2.7 m; then the source's p10 distance, up to 11 m | | |

Skyrim's verge is denser in shrubs than its open ground (2 to 15 times); ours is thinner (a quarter).

## (c) What lines the edge (within 4 m, per 100 m of street or road)

| | fences | boulders | rock piles | walls | wood piles | barrels, sacks | benches | lamps | other clutter | signposts |
|---|---|---|---|---|---|---|---|---|---|---|
| Villages | 0.7-14.6 (farms) | 2.5-8.2 | 0.9-4.3 | 1.1-3.3 | 0.5-3.9 | 0.9-2.4 | 0.6-1.5 | 0.4-1.0 | 0.7-10.5 | - |
| Towns | 0.5-1.0 | 1.3-5.4 | 0-3.9 | 0.9 | 0.2-1.3 | 0.9-1.9 | 0-2.2 | 0.7-2.2 | 3.7-9.7 | - |
| Wild (s2.4, per 100 m within 10 m) | 0-5.2 | 1.9-7.7 | 2.5-7.3 [median 2-3.5 m out] | 0-3.8 | logs 1-3.4 | 0.1-2 | - | 0.2-0.7 | carts 0.4-1.5 | 0-1 at 1 m |
| Ours, world roads (0-8 m) | road_fence | road_boulder | road_rock_pile, road_cairn | - | logs: background | - | - | - | - | signposts.py |

Bases: rock piles `RockPileS01-04`, `M01-02`, `L01-04`; boulders `RockS/M/L*`; fences `WRFarmFence*`, `FenceWoven01/02`;
walls `StoneWall01/02` and ends. Tropical Skyrim replaces none of these (only trees, shrubs, ferns, flowers).

## (d) A road meets a building

| | villages | towns |
|---|---|---|
| door to the street edge, p25/p50/p75 | 0.3-0.8 / 0.4-3.3 / 0.8-6.1 m (Morthal on boardwalks 12 m) | 1.3-10.5 / 10.7-19.4 / 21 m |
| trodden ground within 3.5 m of a door, median | 1.0 (the street runs to the step) | 0-1.0 |
| per door within 6 m, the mean (six doors in ten have nothing within 5 m: 96 of 163 in cities, 85 of 145 in villages) | barrels 0.2-1.7, clutter 0.8-2.0, wood piles 0.4-1.4, boardwalk 0.75-1.0, lamps 0.25-0.6, benches 0.2-0.5, a shrub 0.4-0.8 | clutter 1.0-2.8, shrubs 0.8-1.6, barrels 0.2-1.0, lamps 0.5-0.7 |
| ours | door front cleared 2.7 m; no apron rule, no wall dressing rule | |

## (e) Joins and bridges' ends (Tamriel, per piece)

| | signposts | rock piles | boulders | walls, fences | lamps | other |
|---|---|---|---|---|---|---|
| a road junction (`Road3way`, within 15 m; 28) | 2.1 | 1.9 | 1.4 | 2.0 | - | clutter 1.8 |
| a bridge piece (within 12 m; 335) | - | 0.9 | 1.5 | 2.5 | 0.9 | clutter 3.0, barrels 0.7, benches 0.6 |

## What differs, and the cure it asks for

| | Skyrim | ours | cure |
|---|---|---|---|
| hand-over of a street's texture | one vertex (1.8 m) | 6.8-8.6 m ramp | village and town paths: 1.8 m; world roads keep their ramp but grass-bearing ground reaches its background by 4 m past the edge |
| shrubs at the edge | densest at 0-2 m | a quarter of background | understorey not cleared beyond the surface; verge enriched |
| trees | from 0.5 m in villages, p5 2.3 m wild | none within 4 m, thin to 12 m from spine | canopy skirt to the surface edge + 2.3 m, ramp to + 4 m |
| door | stands on the street's trodden ground, 1-2 clutter, a barrel or wood pile within 6 m | cleared 2.7 m, bare | trodden paint to the step; four doors in ten have a thing by them (place-interiors, How Skyrim's streets and yards are dressed) |

## The cure as built

| | rule | where |
|---|---|---|
| world roads' verge | small plants x2 within 3 m of the surface edge; shrubs under the open ground's canopy to the edge; trees from 2.5 m, whole at 4 m (the landcover's 8 m skirt undone in the placer; the ground stays as it is) | `tools/newworld/place/place.py` (VERGE_M, VERGE_BOOST, TREE_VERGE) |
| world roads' paint and dressing | unchanged: the ramp is Skyrim's wild road's, the rock piles, boulders, cairns, fences and signposts already Skyrim's per km | `roadpaint.py`, `place.py` DRESS, `signposts.py` |
| a place's street, lane, path or track | the `lane` ramp, gone 2.6 m past the edge (a place's `road` keeps the world's); a quadrant it reaches by its whole weight never keeps a grassy base | `tools/places/lanes.py`, `build.py`, studio `path_paint.js` |
| a place's edges and aprons | by hand, to the table in `place-streets`; `draft check` 14c fails a 30 m bare side, and a place where fewer than four doors in ten have a piece within 6 m | `tools/places/draft/edges.py` |
