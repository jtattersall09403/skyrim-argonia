# Our built new world: roads, wilderness swathes and Karsh-Naal Camp, measured (#128 items 24-25)

Built data read: `out/newworld/plugin/tex/` (base paint, build 20261111T100156Z) with `patch/tex/` rows laid over it (road-paint patch, 109 rows, 5,075 quadrants), `patch/flora/` (the flora as the game file places it), `landcover/` (road distance, region, shore), and for Karsh-Naal the place layer `out/places/plugin/ArgoniaNWPlaces.esp` (LAND records). Land texture weights are read as the engine does: a quadrant's alpha layers added, base = 1 - their sum, first six textures only (`texcheck.decode_row`), interpolated linearly over each triangle (quad split along its SE-NW diagonal). Scripts: `scripts/` beside this file; raw numbers `data/*.json`; pictures `pictures/`.

Terms. "road weight" = summed weight of road materials (`road: true` in materials.json); "grass-bearing weight" = summed weight of materials whose LTEX lists at least one GRAS; "grass grows" = the repo's measured rule (roadpatch.py docstring, "proven in game: 0.02 grows dense reeds"): a grassy material grows its grass at full density wherever its opacity is above 0 at any of the 3 vertices of a land triangle; "density index" = sum over grassy materials of weight x the GRAS record's density (grass_census.json, 0 to 100 per grass, summed over the material's grass list), a relative index and not a blade count; shown also as a share of the same index at 14-20 m ("far"). Samples are taken every 2 m along the road centre line (road_vertex polyline, which the landcover road distance confirms: median 0.4 m, 90th percentile 0.8 m, sampled on the 1.83 m lattice) at 40 offsets (0.5 to 19.5 m each side, bin centres), 1 m bins, both sides folded in the tables, sides split where noted.

## Findings, first

1. **The road is a ramp of about 8 m each side, with no mesh over it.** Road weight is 0.99 at the centre, 0.5 at 5.5 to 7.5 m (minor to major), under 0.1 by 9 to 11 m. There is no road mesh: the only `road_*` placed classes in the whole built flora are rock_pile (2,849), boulder (2,130), cairn (234) and fence (713); no model name contains road, path, cobble or plank (data/global.json). Roads are land paint alone (roadpaint.py docstring says so too).
2. **Grass starts hard, inside the ramp.** Grass-bearing weight is exactly 0 to 3 m (minor) / 5 m (major) from the centre, the grassless corridor (road half width + GRASS_REACH_M 1.06 m, then the vertices of every triangle it touches), then jumps to 0.1 to 0.25 weight within 1 to 2 m and reaches the plain-ground level (0.58 to 0.91) by 9 to 12 m. Density index falls to under 1 % of far inside the corridor and reaches far-level by 10 to 13 m (tables below). The bare strip is 6 m wide (minor) and 10 m wide (major) of near-zero grass inside a ramp about 18 m wide (road weight over 0.1).
3. **Beside the road the ground is one texture for hundreds of metres.** At 3.5 m from the centre the dominant texture holds the same value for a mean run of 152 / 304 (S1), 332 / 266 (S6) and 519 m (S5) of road, because the verge material (`verge` = DirtSnowPath01, `clay_verge` = FieldGrass01) is the whole 3 to 6 m band by construction. On the centre line runs are 17 to 104 m (two track materials, noise at 60 to 240 m). At 10.5 m out the dominant texture changes every 23 to 28 m on average.
4. **Width and edge are smooth.** Half width at road weight 0.5 is 5.4 m (minor) and 7.5 m (major): width median 10.75 to 11.0 m minor, 15.0 m major; step-to-step change per 2 m is 0.19 to 0.41 m, high-pass (30 m) std 0.24 to 1.14 m (S4 is the highest: it runs to a water fade). Junction stations (half width over 10 m) are excluded from these numbers (0 to 12 stations per sample).
5. **Roadside scatter starts at the corridor edge.** No placed reference at all within 2 m of any sampled road; natural flora refs appear from 2.8 to 5.8 m (5th percentile of distance), and the road dressing (rock piles, boulders, cairns, and fences near farms) stands at 2 to 12 m, 4.7 to 8.6 rocks per 100 m (both sides), plus 10.9 fence pieces per 100 m on the Jal-Veesa stretch (place.py puts fences where a farm, estate or homestead place lies within 150 m).
6. **No wilderness swathe is wide.** Away from roads (40 m), places (100 m) and shores (30 m), 14.4 km2 of the 33.7 km2 land: the largest connected area of one dominant texture (weight 0.5 or more) is 4.7 ha (70 m wide at most); 7.3 % of the valid ground lies in such areas over 1 ha; none over 5 ha. The largest connected area with no grass-bearing texture on any triangle vertex is 2.4 ha (53 m wide); grassless vertices are 4.0 % of the valid ground, 0.29 % of it in areas over 1 ha. texcheck's own rows agree: texture run p90 11.0 m, p99 22.2 m, grass-list run p90 17.3 m, p99 34.2 m, largest 1 km window share of one material 0.29 (marsh_grass at cell 67,72).
7. **Karsh-Naal Camp's flat patch is the place layer's doing, nothing else.** Base paint: grass grows on 100 % of the vertices out to 90 m (grass-bearing weight 0.47 to 0.81). Road-paint patch: identical (no road in the window). Game (place layer over it): grass grows on 8 to 9 % of vertices to 10 m, 25 % at 15 to 20 m, 44 % at 25 to 30 m, 74 % at 30 to 35 m, 100 % from 65 m; grass-bearing weight 0.01 to 10 m, 0.16 at 20 to 25 m, 0.5 at 35 m. The ground to about 25 m radius is mud_track (0.52 to 0.67) with wet_sand under; no natural flora stands within 45 m (91 plants cleared; 4 refs disabled at 45 to 60 m); 253 placed references stand inside 45 m (165 from the place file, 86 Skyrim.esm, 2 world file; table below). Which stage: the place build's own paint (46 `bare` strokes of mud_track under decks, 4 dirt paths and their walked corridor zero set), see Karsh-Naal.
8. **Vertex colour is neutral everywhere.** All 51,892 LAND records of the world file carry a VCLR with every byte 255 (0 non-white, 0 without); there is no colour variation in the land beyond the textures.

## Which live docs cover this, and which to edit

- `tools/newworld/world/roadpaint.py` docstring and `docs/research/world/nw-02-walk5-ground.md` section 2: the measured Skyrim road ramp and our rule. I confirm the ramp numbers (0.97 core to 0 by 8.55 m past the edge; road weight on the centre line, 10th percentile 0.988 to 0.999, and grass-on share 0.0 on the centre line, in roads 348, 293 and 27).
- `tools/newworld/world/roadpatch.py` docstring: grassless corridor to half width + 1.06 m. Confirmed: grass-on is 0 for offsets under 3 m (minor) and 5 m (major) in every sample except S4 and S6, which show a density index of 0.2 to 0.9 under 4 m from the centre (grass-on share 0.02 to 0.03 in S4 at 0 to 4 m, 0.12 in S6 at 3 to 4 m): a few stretches where grass grows closer than the rule gives; I did not isolate their cause.
- `tools/newworld/world/texcheck.py` rows (swathes, runs): confirmed (numbers above), texcheck passes (pass true, no fails) and its swathe rows are run lengths and 1 km window shares; none of them is a row for the 3 to 6 m verge band beside a road, which the runs table shows is one texture for hundreds of metres.
- `tools/places/build.py` plan_paths docstring: place paint, paths and the zero set. Confirmed for Karsh-Naal.
- The one doc to edit for any finding that becomes a change: `docs/research/world/nw-02-walk5-ground.md` (the ground rules and their measures) with the code docstring of the rule changed.

## Road samples

| id | built road ids (roads.json) | class | region | length m | centre-line start (world units) | width m, road>=0.5 (median, 5th-95th) | stations used |
|---|---|---|---|---|---|---|---|
| S1 S1-jal-veesa-to-teel-fen | 348+342+313 | minor | banujha-basin | 606 | -85627, 175985 | 10.75 (10.25-12.25) | 292/304 |
| S2 S2-major-murkwood-191 | 191 | major | murkwood | 518 | -211593, 1264 | 15.00 (14.00-16.25) | 252/260 |
| S3 S3-major-blackwood-27 | 27 | major | blackwood | 722 | -240722, -200335 | 15.00 (14.75-15.75) | 360/362 |
| S4 S4-major-topal-bay-57 | 57 | major | topal-bay | 644 | 784, -165239 | 15.00 (12.65-15.25) | 319/323 |
| S5 S5-minor-lake-ulaish-292 | 292 | minor | lake-ulaish | 1036 | 18739, 106394 | 11.00 (10.50-13.00) | 519/519 |
| S6 S6-minor-aunike-ridge-107 | 107 | minor | aunike-ridge | 1328 | -219580, -77040 | 10.75 (10.25-12.28) | 659/665 |

S1 is the road from Jal-Veesa towards Teel-Fen Weir: three minor edges (348, 342, 313), 606 m, ending at the weir; the shortest path in the built road graph from node 12 (Jal-Veesa) to node 40 (Teel-Fen Weir).

### Width and edge noise (junction stations excluded)

| sample | width median | p5-p95 | std | change per 2 m (mean abs) | std after removing the 30 m mean | left half median | right half median |
|---|---|---|---|---|---|---|---|
| S1 | 10.75 | 10.25-12.25 | 0.63 | 0.28 | 0.42 | 5.38 | 5.38 |
| S2 | 15.00 | 14.00-16.25 | 0.76 | 0.32 | 0.41 | 7.62 | 7.62 |
| S3 | 15.00 | 14.75-15.75 | 0.36 | 0.19 | 0.24 | 7.38 | 7.38 |
| S4 | 15.00 | 12.65-15.25 | 2.15 | 0.28 | 1.14 | 7.38 | 7.38 |
| S5 | 11.00 | 10.50-13.00 | 1.24 | 0.41 | 0.50 | 5.62 | 5.62 |
| S6 | 10.75 | 10.25-12.28 | 0.94 | 0.32 | 0.64 | 5.38 | 5.38 |

### Cross-sections by distance from the centre (1 m bins, both sides)

#### S1-jal-veesa-to-teel-fen (minor, banujha-basin); far density index 30.0

| m | road wt | grass-bearing wt | grass grows (share of points) | density / far | left grass wt | right grass wt | top textures (weight) |
|---|---|---|---|---|---|---|---|
| 0-1 | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | fieldgrass01 0.414, sand06 0.343, dirtroad01 0.181 |
| 1-2 | 0.96 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | fieldgrass01 0.48, sand06 0.282, dirtroad01 0.141 |
| 2-3 | 0.87 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | fieldgrass01 0.529, sand06 0.209, dirtroad01 0.082 |
| 3-4 | 0.76 | 0.00 | 0.14 | 0.01 | 0.00 | 0.00 | fieldgrass01 0.551, sand06 0.129, mountainslab01 0.097 |
| 4-5 | 0.63 | 0.09 | 0.66 | 0.16 | 0.09 | 0.09 | fieldgrass01 0.535, mountainslab01 0.122, frozenmarshlichen01 0.105 |
| 5-6 | 0.49 | 0.25 | 0.80 | 0.46 | 0.25 | 0.25 | fieldgrass01 0.442, mountainslab01 0.126, frozenmarshlichen01 0.093 |
| 6-7 | 0.34 | 0.38 | 0.83 | 0.69 | 0.38 | 0.38 | fieldgrass01 0.308, mountainslab01 0.141, rivermud 0.118 |
| 7-8 | 0.21 | 0.47 | 0.85 | 0.85 | 0.47 | 0.47 | fieldgrass01 0.181, mountainslab01 0.165, rivermud 0.15 |
| 8-9 | 0.09 | 0.54 | 0.85 | 0.97 | 0.53 | 0.54 | mountainslab01 0.19, rivermud 0.178, frozenmarshice01 0.134 |
| 9-10 | 0.04 | 0.57 | 0.86 | 1.03 | 0.56 | 0.58 | mountainslab01 0.202, rivermud 0.195, frozenmarshice01 0.14 |
| 10-11 | 0.03 | 0.58 | 0.88 | 1.04 | 0.57 | 0.60 | mountainslab01 0.206, rivermud 0.204, frozenmarshice01 0.142 |
| 11-12 | 0.02 | 0.58 | 0.88 | 1.04 | 0.56 | 0.61 | rivermud 0.211, mountainslab01 0.207, frozenmarshice01 0.14 |
| 12-13 | 0.02 | 0.58 | 0.89 | 1.03 | 0.56 | 0.61 | rivermud 0.217, mountainslab01 0.208, frozenmarshice01 0.139 |
| 13-14 | 0.02 | 0.58 | 0.90 | 1.03 | 0.55 | 0.62 | rivermud 0.224, mountainslab01 0.208, frozenmarshice01 0.137 |
| 14-15 | 0.02 | 0.58 | 0.90 | 1.02 | 0.55 | 0.62 | rivermud 0.229, mountainslab01 0.208, frozenmarshice01 0.135 |
| 15-16 | 0.02 | 0.58 | 0.90 | 1.01 | 0.55 | 0.62 | rivermud 0.234, mountainslab01 0.207, frozenmarshice01 0.133 |
| 16-17 | 0.02 | 0.58 | 0.89 | 1.01 | 0.54 | 0.62 | rivermud 0.238, mountainslab01 0.205, frozenmarshice01 0.132 |
| 17-18 | 0.02 | 0.58 | 0.90 | 1.00 | 0.54 | 0.61 | rivermud 0.242, mountainslab01 0.204, frozenmarshice01 0.13 |
| 18-19 | 0.02 | 0.57 | 0.90 | 0.99 | 0.54 | 0.60 | rivermud 0.244, mountainslab01 0.203, frozenmarshice01 0.128 |
| 19-20 | 0.02 | 0.56 | 0.90 | 0.98 | 0.53 | 0.60 | rivermud 0.245, mountainslab01 0.203, frozenmarshice01 0.127 |

![](pictures/ours-128/road_S1-jal-veesa-to-teel-fen.png)

#### S2-major-murkwood-191 (major, murkwood); far density index 53.2

| m | road wt | grass-bearing wt | grass grows (share of points) | density / far | left grass wt | right grass wt | top textures (weight) |
|---|---|---|---|---|---|---|---|
| 0-1 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | rivermud 0.55, dirtroad01 0.299, dirtsnowpath01 0.151 |
| 1-2 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | rivermud 0.474, dirtsnowpath01 0.267, dirtroad01 0.256 |
| 2-3 | 0.98 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.399, rivermud 0.384, dirtroad01 0.201 |
| 3-4 | 0.95 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.51, rivermud 0.299, dirtroad01 0.143 |
| 4-5 | 0.90 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.603, rivermud 0.208, dirtroad01 0.09 |
| 5-6 | 0.83 | 0.03 | 0.41 | 0.04 | 0.03 | 0.02 | dirtsnowpath01 0.668, rivermud 0.114, riverbededge 0.082 |
| 6-7 | 0.68 | 0.17 | 0.88 | 0.23 | 0.18 | 0.16 | dirtsnowpath01 0.627, riverbededge 0.08, snowrocks01 0.06 |
| 7-8 | 0.51 | 0.35 | 0.93 | 0.47 | 0.38 | 0.33 | dirtsnowpath01 0.501, reachgrass01 0.092, frozenmarshice01 0.079 |
| 8-9 | 0.38 | 0.48 | 0.94 | 0.63 | 0.51 | 0.45 | dirtsnowpath01 0.376, reachgrass01 0.119, frozenmarshice01 0.107 |
| 9-10 | 0.28 | 0.56 | 0.93 | 0.74 | 0.60 | 0.53 | dirtsnowpath01 0.27, reachgrass01 0.138, frozenmarshice01 0.124 |
| 10-11 | 0.17 | 0.64 | 0.93 | 0.85 | 0.68 | 0.61 | dirtsnowpath01 0.167, reachgrass01 0.153, frozenmarshice01 0.137 |
| 11-12 | 0.08 | 0.71 | 0.93 | 0.94 | 0.75 | 0.67 | reachgrass01 0.164, frozenmarshice01 0.147, rocksgrasswater01 0.137 |
| 12-13 | 0.03 | 0.75 | 0.93 | 0.99 | 0.80 | 0.71 | reachgrass01 0.167, frozenmarshice01 0.151, rocksgrasswater01 0.144 |
| 13-14 | 0.02 | 0.76 | 0.93 | 1.01 | 0.80 | 0.72 | reachgrass01 0.16, frozenmarshice01 0.148, rocksgrasswater01 0.146 |
| 14-15 | 0.02 | 0.76 | 0.92 | 1.00 | 0.80 | 0.72 | reachgrass01 0.151, pineforest03 0.149, rocksgrasswater01 0.147 |
| 15-16 | 0.01 | 0.76 | 0.92 | 1.00 | 0.80 | 0.73 | pineforest03 0.162, rocksgrasswater01 0.147, reachgrass01 0.142 |
| 16-17 | 0.01 | 0.76 | 0.93 | 1.00 | 0.80 | 0.73 | pineforest03 0.175, rocksgrasswater01 0.149, reachgrass01 0.132 |
| 17-18 | 0.01 | 0.76 | 0.93 | 1.00 | 0.80 | 0.73 | pineforest03 0.186, rocksgrasswater01 0.152, frozenmarshice01 0.124 |
| 18-19 | 0.01 | 0.76 | 0.94 | 1.00 | 0.80 | 0.73 | pineforest03 0.197, rocksgrasswater01 0.156, frozenmarshice01 0.117 |
| 19-20 | 0.01 | 0.77 | 0.95 | 0.99 | 0.80 | 0.73 | pineforest03 0.206, rocksgrasswater01 0.161, riverbededge 0.109 |

![](pictures/ours-128/road_S2-major-murkwood-191.png)

#### S3-major-blackwood-27 (major, blackwood); far density index 98.5

| m | road wt | grass-bearing wt | grass grows (share of points) | density / far | left grass wt | right grass wt | top textures (weight) |
|---|---|---|---|---|---|---|---|
| 0-1 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtroad01 0.561, rivermud 0.308, fieldgrass01 0.111 |
| 1-2 | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtroad01 0.474, rivermud 0.261, fieldgrass01 0.208 |
| 2-3 | 0.98 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtroad01 0.381, fieldgrass01 0.307, rivermud 0.208 |
| 3-4 | 0.93 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | fieldgrass01 0.381, dirtroad01 0.294, rivermud 0.151 |
| 4-5 | 0.85 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | fieldgrass01 0.442, dirtroad01 0.205, dirtsnowpath01 0.117 |
| 5-6 | 0.76 | 0.04 | 0.56 | 0.05 | 0.04 | 0.04 | fieldgrass01 0.491, dirtsnowpath01 0.129, dirtroad01 0.106 |
| 6-7 | 0.63 | 0.23 | 0.97 | 0.28 | 0.23 | 0.24 | fieldgrass01 0.466, dirtsnowpath01 0.129, fieldgrass02 0.088 |
| 7-8 | 0.50 | 0.40 | 0.99 | 0.51 | 0.39 | 0.42 | fieldgrass01 0.381, fieldgrass02 0.161, dirtsnowpath01 0.107 |
| 8-9 | 0.38 | 0.50 | 0.99 | 0.65 | 0.48 | 0.52 | fieldgrass01 0.293, fieldgrass02 0.209, fielddirtgrass01 0.097 |
| 9-10 | 0.27 | 0.58 | 1.00 | 0.76 | 0.56 | 0.61 | fieldgrass02 0.241, fieldgrass01 0.211, fielddirtgrass01 0.108 |
| 10-11 | 0.17 | 0.66 | 1.00 | 0.86 | 0.63 | 0.69 | fieldgrass02 0.268, fieldgrass01 0.128, fielddirtgrass01 0.117 |
| 11-12 | 0.07 | 0.73 | 1.00 | 0.95 | 0.69 | 0.76 | fieldgrass02 0.291, fielddirtgrass01 0.123, sandwet01_d 0.111 |
| 12-13 | 0.01 | 0.76 | 1.00 | 1.00 | 0.72 | 0.80 | fieldgrass02 0.303, fielddirtgrass01 0.122, sandwet01_d 0.12 |
| 13-14 | 0.00 | 0.76 | 1.00 | 1.00 | 0.72 | 0.80 | fieldgrass02 0.303, sandwet01_d 0.123, fielddirtgrass01 0.116 |
| 14-15 | 0.00 | 0.75 | 1.00 | 1.00 | 0.71 | 0.80 | fieldgrass02 0.301, sandwet01_d 0.125, fielddirtgrass01 0.11 |
| 15-16 | 0.00 | 0.75 | 1.00 | 1.00 | 0.70 | 0.79 | fieldgrass02 0.302, sandwet01_d 0.127, pineforest01 0.109 |
| 16-17 | 0.00 | 0.74 | 1.00 | 1.00 | 0.70 | 0.78 | fieldgrass02 0.305, sandwet01_d 0.128, pineforest01 0.111 |
| 17-18 | 0.00 | 0.74 | 1.00 | 1.00 | 0.70 | 0.78 | fieldgrass02 0.309, sandwet01_d 0.129, pineforest01 0.113 |
| 18-19 | 0.00 | 0.73 | 1.00 | 1.00 | 0.69 | 0.77 | fieldgrass02 0.313, sandwet01_d 0.131, pineforest01 0.115 |
| 19-20 | 0.00 | 0.73 | 0.99 | 1.00 | 0.69 | 0.77 | fieldgrass02 0.317, sandwet01_d 0.132, pineforest01 0.118 |

![](pictures/ours-128/road_S3-major-blackwood-27.png)

#### S4-major-topal-bay-57 (major, topal-bay); far density index 77.1

| m | road wt | grass-bearing wt | grass grows (share of points) | density / far | left grass wt | right grass wt | top textures (weight) |
|---|---|---|---|---|---|---|---|
| 0-1 | 0.99 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | rivermud 0.456, dirtroad01 0.441, dirtsnowpath01 0.089 |
| 1-2 | 0.98 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | rivermud 0.386, dirtroad01 0.372, dirtsnowpath01 0.223 |
| 2-3 | 0.97 | 0.00 | 0.02 | 0.01 | 0.00 | 0.01 | dirtsnowpath01 0.364, rivermud 0.304, dirtroad01 0.297 |
| 3-4 | 0.92 | 0.01 | 0.03 | 0.01 | 0.00 | 0.01 | dirtsnowpath01 0.467, rivermud 0.227, dirtroad01 0.224 |
| 4-5 | 0.86 | 0.01 | 0.03 | 0.01 | 0.00 | 0.02 | dirtsnowpath01 0.55, dirtroad01 0.157, rivermud 0.151 |
| 5-6 | 0.78 | 0.06 | 0.63 | 0.07 | 0.06 | 0.07 | dirtsnowpath01 0.614, dirtroad01 0.087, riverbededge 0.08 |
| 6-7 | 0.62 | 0.26 | 0.97 | 0.32 | 0.26 | 0.27 | dirtsnowpath01 0.582, ctq_grass_lush01 0.132, frozenmarshice01 0.082 |
| 7-8 | 0.48 | 0.44 | 0.98 | 0.53 | 0.43 | 0.44 | dirtsnowpath01 0.473, ctq_grass_lush01 0.209, frozenmarshice01 0.139 |
| 8-9 | 0.37 | 0.53 | 0.98 | 0.66 | 0.53 | 0.53 | dirtsnowpath01 0.368, ctq_grass_lush01 0.253, frozenmarshice01 0.172 |
| 9-10 | 0.27 | 0.62 | 0.98 | 0.76 | 0.63 | 0.61 | ctq_grass_lush01 0.295, dirtsnowpath01 0.265, frozenmarshice01 0.197 |
| 10-11 | 0.16 | 0.70 | 0.99 | 0.86 | 0.72 | 0.68 | ctq_grass_lush01 0.336, frozenmarshice01 0.222, dirtsnowpath01 0.163 |
| 11-12 | 0.07 | 0.78 | 0.99 | 0.95 | 0.80 | 0.75 | ctq_grass_lush01 0.374, frozenmarshice01 0.244, rivermud 0.075 |
| 12-13 | 0.02 | 0.82 | 1.00 | 1.00 | 0.85 | 0.78 | ctq_grass_lush01 0.395, frozenmarshice01 0.253, rivermud 0.079 |
| 13-14 | 0.01 | 0.82 | 1.00 | 1.00 | 0.86 | 0.78 | ctq_grass_lush01 0.398, frozenmarshice01 0.253, rivermud 0.08 |
| 14-15 | 0.01 | 0.82 | 1.00 | 1.00 | 0.87 | 0.78 | ctq_grass_lush01 0.398, frozenmarshice01 0.25, rivermud 0.079 |
| 15-16 | 0.00 | 0.82 | 1.00 | 1.00 | 0.87 | 0.77 | ctq_grass_lush01 0.399, frozenmarshice01 0.248, riverbededge 0.08 |
| 16-17 | 0.00 | 0.82 | 1.00 | 1.00 | 0.88 | 0.77 | ctq_grass_lush01 0.399, frozenmarshice01 0.246, riverbededge 0.082 |
| 17-18 | 0.00 | 0.82 | 1.00 | 1.00 | 0.88 | 0.76 | ctq_grass_lush01 0.399, frozenmarshice01 0.244, riverbededge 0.084 |
| 18-19 | 0.00 | 0.82 | 1.00 | 1.00 | 0.89 | 0.76 | ctq_grass_lush01 0.398, frozenmarshice01 0.241, riverbededge 0.085 |
| 19-20 | 0.00 | 0.82 | 1.00 | 1.00 | 0.89 | 0.76 | ctq_grass_lush01 0.398, frozenmarshice01 0.238, riverbededge 0.086 |

![](pictures/ours-128/road_S4-major-topal-bay-57.png)

#### S5-minor-lake-ulaish-292 (minor, lake-ulaish); far density index 53.0

| m | road wt | grass-bearing wt | grass grows (share of points) | density / far | left grass wt | right grass wt | top textures (weight) |
|---|---|---|---|---|---|---|---|
| 0-1 | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.368, dirtroad01 0.345, rivermud 0.278 |
| 1-2 | 0.98 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.469, dirtroad01 0.283, rivermud 0.225 |
| 2-3 | 0.95 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.594, dirtroad01 0.196, rivermud 0.156 |
| 3-4 | 0.90 | 0.01 | 0.13 | 0.01 | 0.01 | 0.01 | dirtsnowpath01 0.707, dirtroad01 0.109, rivermud 0.088 |
| 4-5 | 0.77 | 0.11 | 0.69 | 0.12 | 0.11 | 0.11 | dirtsnowpath01 0.706, marshmud02_d 0.073, rocksgrasswater01 0.052 |
| 5-6 | 0.55 | 0.35 | 0.96 | 0.37 | 0.34 | 0.35 | dirtsnowpath01 0.536, rocksgrasswater01 0.137, tundramoss01 0.082 |
| 6-7 | 0.34 | 0.56 | 0.97 | 0.61 | 0.56 | 0.57 | dirtsnowpath01 0.341, rocksgrasswater01 0.202, tundramoss01 0.132 |
| 7-8 | 0.18 | 0.72 | 0.98 | 0.79 | 0.71 | 0.73 | rocksgrasswater01 0.248, dirtsnowpath01 0.185, tundramoss01 0.166 |
| 8-9 | 0.07 | 0.83 | 0.99 | 0.91 | 0.82 | 0.84 | rocksgrasswater01 0.279, tundramoss01 0.19, pineforest03 0.165 |
| 9-10 | 0.01 | 0.88 | 0.99 | 0.97 | 0.87 | 0.90 | rocksgrasswater01 0.29, tundramoss01 0.201, pineforest03 0.181 |
| 10-11 | 0.00 | 0.90 | 0.99 | 0.99 | 0.88 | 0.91 | rocksgrasswater01 0.288, tundramoss01 0.204, pineforest03 0.188 |
| 11-12 | 0.00 | 0.90 | 1.00 | 1.00 | 0.88 | 0.92 | rocksgrasswater01 0.283, tundramoss01 0.205, pineforest03 0.19 |
| 12-13 | 0.00 | 0.91 | 1.00 | 1.00 | 0.88 | 0.93 | rocksgrasswater01 0.28, tundramoss01 0.205, pineforest03 0.192 |
| 13-14 | 0.00 | 0.91 | 0.99 | 1.00 | 0.89 | 0.93 | rocksgrasswater01 0.279, tundramoss01 0.206, pineforest03 0.191 |
| 14-15 | 0.00 | 0.91 | 0.99 | 1.00 | 0.88 | 0.93 | rocksgrasswater01 0.278, tundramoss01 0.207, pineforest03 0.191 |
| 15-16 | 0.00 | 0.91 | 0.99 | 1.00 | 0.88 | 0.94 | rocksgrasswater01 0.278, tundramoss01 0.207, pineforest03 0.189 |
| 16-17 | 0.00 | 0.91 | 0.99 | 1.00 | 0.88 | 0.94 | rocksgrasswater01 0.279, tundramoss01 0.207, pineforest03 0.187 |
| 17-18 | 0.00 | 0.91 | 0.99 | 1.00 | 0.88 | 0.94 | rocksgrasswater01 0.282, tundramoss01 0.205, pineforest03 0.185 |
| 18-19 | 0.00 | 0.91 | 0.99 | 1.00 | 0.88 | 0.94 | rocksgrasswater01 0.284, tundramoss01 0.204, pineforest03 0.183 |
| 19-20 | 0.00 | 0.91 | 0.99 | 0.99 | 0.88 | 0.93 | rocksgrasswater01 0.285, tundramoss01 0.201, pineforest03 0.18 |

![](pictures/ours-128/road_S5-minor-lake-ulaish-292.png)

#### S6-minor-aunike-ridge-107 (minor, aunike-ridge); far density index 75.9

| m | road wt | grass-bearing wt | grass grows (share of points) | density / far | left grass wt | right grass wt | top textures (weight) |
|---|---|---|---|---|---|---|---|
| 0-1 | 0.99 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtroad01 0.434, dirtsnowpath01 0.349, rivermud 0.205 |
| 1-2 | 0.96 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | dirtsnowpath01 0.434, dirtroad01 0.359, rivermud 0.165 |
| 2-3 | 0.89 | 0.00 | 0.01 | 0.01 | 0.00 | 0.00 | dirtsnowpath01 0.518, dirtroad01 0.259, rivermud 0.111 |
| 3-4 | 0.79 | 0.01 | 0.12 | 0.01 | 0.01 | 0.01 | dirtsnowpath01 0.586, dirtroad01 0.151, frozenmarshlichen01 0.138 |
| 4-5 | 0.67 | 0.10 | 0.71 | 0.13 | 0.09 | 0.10 | dirtsnowpath01 0.599, frozenmarshlichen01 0.164, dirtroad01 0.052 |
| 5-6 | 0.50 | 0.30 | 0.96 | 0.41 | 0.29 | 0.31 | dirtsnowpath01 0.487, frozenmarshlichen01 0.14, frozenmarshice01 0.083 |
| 6-7 | 0.33 | 0.49 | 0.97 | 0.66 | 0.48 | 0.51 | dirtsnowpath01 0.33, frozenmarshice01 0.133, frozenmarshlichen01 0.126 |
| 7-8 | 0.19 | 0.62 | 0.97 | 0.82 | 0.60 | 0.64 | dirtsnowpath01 0.189, frozenmarshice01 0.163, frozenmarshlichen01 0.136 |
| 8-9 | 0.08 | 0.72 | 0.98 | 0.93 | 0.69 | 0.74 | frozenmarshice01 0.183, frozenmarshlichen01 0.15, rivermud 0.106 |
| 9-10 | 0.02 | 0.76 | 0.98 | 0.99 | 0.74 | 0.79 | frozenmarshice01 0.191, frozenmarshlichen01 0.155, rivermud 0.113 |
| 10-11 | 0.01 | 0.78 | 0.98 | 1.00 | 0.75 | 0.81 | frozenmarshice01 0.19, frozenmarshlichen01 0.153, rivermud 0.114 |
| 11-12 | 0.01 | 0.78 | 0.98 | 1.00 | 0.75 | 0.82 | frozenmarshice01 0.186, frozenmarshlichen01 0.149, rivermud 0.113 |
| 12-13 | 0.01 | 0.79 | 0.98 | 1.00 | 0.76 | 0.82 | frozenmarshice01 0.183, frozenmarshlichen01 0.146, tundramoss01 0.112 |
| 13-14 | 0.01 | 0.79 | 0.98 | 1.00 | 0.76 | 0.82 | frozenmarshice01 0.179, frozenmarshlichen01 0.143, tundramoss01 0.116 |
| 14-15 | 0.01 | 0.79 | 0.98 | 1.00 | 0.76 | 0.83 | frozenmarshice01 0.176, frozenmarshlichen01 0.141, tundramoss01 0.119 |
| 15-16 | 0.01 | 0.80 | 0.98 | 1.00 | 0.76 | 0.83 | frozenmarshice01 0.172, frozenmarshlichen01 0.14, tundramoss01 0.122 |
| 16-17 | 0.01 | 0.80 | 0.98 | 1.00 | 0.76 | 0.83 | frozenmarshice01 0.169, frozenmarshlichen01 0.14, tundramoss01 0.123 |
| 17-18 | 0.01 | 0.80 | 0.98 | 1.00 | 0.76 | 0.83 | frozenmarshice01 0.165, frozenmarshlichen01 0.141, tundramoss01 0.124 |
| 18-19 | 0.00 | 0.79 | 0.99 | 1.00 | 0.76 | 0.83 | frozenmarshice01 0.161, frozenmarshlichen01 0.142, tundramoss01 0.125 |
| 19-20 | 0.00 | 0.79 | 0.99 | 1.00 | 0.76 | 0.83 | frozenmarshice01 0.156, frozenmarshlichen01 0.143, tundramoss01 0.125 |

![](pictures/ours-128/road_S6-minor-aunike-ridge-107.png)

Top-down pictures are texture-only renders (120 m square, 4 px per metre, the profile's diffuses, 6 repeats per cell edge, no grass, no objects, no light); plots: weights by distance, density, scatter, edge along the road, dominant texture and grass-bearing weight along (x) by offset (y).

### Texture and grass run lengths along the road (metres of road, stations 2 m apart)

| sample | track (centre) | 3.5 m out | 6.5 m out | 10.5 m out | grass-grows run at 6.5 m | at 10.5 m |
|---|---|---|---|---|---|---|
| S1 | 51 / 97 / 148 | 304 / 515 / 568 (L 152) | 11 / 30 / 46 (L 18) | 28 / 55 / 62 | 51 / 188 / 230 | 68 / 232 / 238 |
| S2 | 104 / 141 / 148 | 43 / 124 / 230 (L 40) | 130 / 349 / 490 (L 520) | 27 / 52 / 80 | 20 / 66 / 134 | 87 / 241 / 444 |
| S3 | 48 / 105 / 310 | 181 / 407 / 516 (L 90) | 181 / 437 / 556 (L 362) | 23 / 44 / 86 | 60 / 243 / 298 | 362 / 650 / 722 |
| S4 | 92 / 188 / 188 | 43 / 75 / 322 (L 36) | 215 / 390 / 440 (L 129) | 28 / 46 / 62 | 129 / 333 / 394 | 215 / 366 / 396 |
| S5 | 22 / 23 / 430 | 519 / 926 / 1028 (L 519) | 11 / 33 / 74 (L 10) | 26 / 48 / 96 | 115 / 264 / 832 | 208 / 580 / 842 |
| S6 | 22 / 44 / 234 | 266 / 750 / 1120 (L 332) | 12 / 34 / 60 (L 11) | 24 / 50 / 102 | 121 / 326 / 592 | 222 / 624 / 880 |

Cells read: mean / 90th percentile / max, right side (left in brackets where different side shown); the dominant texture is by diffuse file, so a material and its grassless twin count as one.

### Placed scatter per 100 m of road by distance (both sides summed; natural = patched flora rows, `road_*` = road dressing)

| sample | class | 0-2m | 2-4m | 4-8m | 8-12m | 12-20m | total / 100 m |
|---|---|---|---|---|---|---|---|
| S1 | road_boulder | 0.00 | 0.00 | 1.00 | 0.33 | 0.17 | 1.49 |
| S1 | road_fence | 0.00 | 0.00 | 10.93 | 0.00 | 0.00 | 10.93 |
| S1 | road_rock_pile | 0.00 | 0.17 | 2.15 | 0.00 | 0.00 | 2.32 |
| S1 | boulder | 0.00 | 0.00 | 0.17 | 0.33 | 0.66 | 1.16 |
| S1 | canopy_tree | 0.00 | 0.00 | 0.17 | 0.17 | 0.17 | 0.5 |
| S1 | fern | 0.00 | 0.50 | 1.00 | 0.50 | 1.16 | 3.15 |
| S1 | herb | 0.00 | 3.31 | 2.81 | 1.33 | 5.79 | 13.25 |
| S1 | log | 0.00 | 0.00 | 0.00 | 0.17 | 0.00 | 0.17 |
| S1 | reed | 0.00 | 0.67 | 0.99 | 1.33 | 3.65 | 6.62 |
| S1 | understorey | 0.00 | 0.17 | 0.34 | 0.50 | 1.65 | 2.65 |
| S1 | **all** | **0.00** | **4.82** | **19.56** | **4.66** | **13.25** | **42.2** |
| S2 | road_boulder | 0.00 | 0.00 | 0.38 | 1.16 | 0.00 | 1.55 |
| S2 | road_cairn | 0.00 | 0.00 | 0.39 | 0.00 | 0.00 | 0.39 |
| S2 | road_rock_pile | 0.00 | 0.00 | 4.25 | 0.00 | 0.00 | 4.26 |
| S2 | boulder | 0.00 | 0.00 | 0.00 | 0.00 | 0.78 | 0.77 |
| S2 | canopy_tree | 0.00 | 0.00 | 0.19 | 3.09 | 6.97 | 10.25 |
| S2 | fern | 0.00 | 0.00 | 1.35 | 1.36 | 9.48 | 12.19 |
| S2 | herb | 0.00 | 0.00 | 2.71 | 1.55 | 1.35 | 5.61 |
| S2 | log | 0.00 | 0.00 | 0.39 | 0.58 | 0.96 | 1.93 |
| S2 | mushroom | 0.00 | 0.00 | 0.58 | 1.35 | 1.54 | 3.48 |
| S2 | reed | 0.00 | 0.00 | 2.13 | 0.39 | 0.58 | 3.09 |
| S2 | understorey | 0.00 | 0.00 | 4.64 | 3.86 | 11.41 | 19.92 |
| S2 | **all** | **0.00** | **0.00** | **17.01** | **13.34** | **33.07** | **63.4** |
| S3 | road_boulder | 0.00 | 0.00 | 1.10 | 0.42 | 0.00 | 1.53 |
| S3 | road_cairn | 0.00 | 0.00 | 0.97 | 0.00 | 0.00 | 0.97 |
| S3 | road_rock_pile | 0.00 | 0.00 | 2.22 | 0.00 | 0.00 | 2.22 |
| S3 | boulder | 0.00 | 0.00 | 0.14 | 0.56 | 1.66 | 2.36 |
| S3 | canopy_tree | 0.00 | 0.00 | 0.14 | 0.69 | 3.60 | 4.44 |
| S3 | herb | 0.00 | 0.00 | 0.69 | 0.97 | 1.38 | 3.05 |
| S3 | palm | 0.00 | 0.00 | 0.14 | 0.42 | 1.24 | 1.8 |
| S3 | understorey | 0.00 | 0.00 | 2.08 | 0.83 | 3.88 | 6.8 |
| S3 | **all** | **0.00** | **0.00** | **7.48** | **3.89** | **11.76** | **23.2** |
| S4 | road_boulder | 0.00 | 0.00 | 0.94 | 1.87 | 0.00 | 2.8 |
| S4 | road_cairn | 0.00 | 0.00 | 0.31 | 0.00 | 0.00 | 0.31 |
| S4 | road_rock_pile | 0.00 | 0.00 | 5.44 | 0.00 | 0.00 | 5.44 |
| S4 | boulder | 0.00 | 0.00 | 0.62 | 0.63 | 0.62 | 1.87 |
| S4 | canopy_tree | 0.00 | 0.00 | 0.00 | 0.16 | 0.93 | 1.09 |
| S4 | fern | 0.00 | 0.00 | 0.47 | 0.78 | 0.93 | 2.18 |
| S4 | herb | 0.00 | 0.00 | 2.95 | 4.20 | 4.35 | 11.51 |
| S4 | log | 0.00 | 0.00 | 0.62 | 0.00 | 1.09 | 1.71 |
| S4 | reed | 0.00 | 0.00 | 6.22 | 5.60 | 3.42 | 15.24 |
| S4 | understorey | 0.00 | 0.00 | 1.87 | 0.93 | 2.96 | 5.75 |
| S4 | water_plant | 0.00 | 0.00 | 0.00 | 0.00 | 0.16 | 0.16 |
| S4 | **all** | **0.00** | **0.00** | **19.44** | **14.17** | **14.46** | **48.1** |
| S5 | road_boulder | 0.00 | 0.00 | 1.74 | 0.58 | 0.00 | 2.32 |
| S5 | road_cairn | 0.00 | 0.00 | 0.10 | 0.00 | 0.00 | 0.1 |
| S5 | road_rock_pile | 0.00 | 0.96 | 2.80 | 0.00 | 0.00 | 3.77 |
| S5 | boulder | 0.00 | 0.00 | 0.20 | 0.10 | 0.10 | 0.39 |
| S5 | canopy_tree | 0.00 | 0.00 | 1.93 | 2.71 | 8.42 | 13.06 |
| S5 | fern | 0.00 | 1.26 | 1.65 | 2.51 | 2.70 | 8.12 |
| S5 | herb | 0.00 | 0.68 | 0.29 | 0.29 | 1.16 | 2.42 |
| S5 | log | 0.00 | 0.10 | 0.87 | 1.16 | 1.64 | 3.77 |
| S5 | mushroom | 0.00 | 0.67 | 1.45 | 1.16 | 3.87 | 7.16 |
| S5 | understorey | 0.00 | 2.03 | 4.35 | 4.83 | 8.99 | 20.21 |
| S5 | **all** | **0.00** | **5.70** | **15.38** | **13.34** | **26.88** | **61.3** |
| S6 | road_boulder | 0.00 | 0.00 | 2.42 | 0.91 | 0.00 | 3.32 |
| S6 | road_cairn | 0.00 | 0.00 | 0.31 | 0.00 | 0.00 | 0.3 |
| S6 | road_rock_pile | 0.00 | 0.60 | 2.41 | 0.00 | 0.00 | 3.02 |
| S6 | boulder | 0.00 | 0.00 | 0.30 | 0.45 | 1.06 | 1.81 |
| S6 | canopy_tree | 0.00 | 0.00 | 1.36 | 2.26 | 6.11 | 9.73 |
| S6 | fern | 0.00 | 0.76 | 0.53 | 0.68 | 2.95 | 4.9 |
| S6 | herb | 0.00 | 0.53 | 2.19 | 1.88 | 3.02 | 7.62 |
| S6 | log | 0.00 | 0.08 | 0.23 | 0.90 | 1.96 | 3.17 |
| S6 | mushroom | 0.00 | 0.23 | 0.08 | 0.60 | 0.68 | 1.58 |
| S6 | reed | 0.00 | 0.08 | 0.38 | 0.68 | 1.06 | 2.19 |
| S6 | understorey | 0.00 | 1.13 | 3.47 | 2.49 | 5.50 | 12.59 |
| S6 | **all** | **0.00** | **3.41** | **13.68** | **10.85** | **22.34** | **50.2** |

Nearest natural ref (5th percentile of distance, m): S1 2.85, S2 4.81, S3 5.82, S4 4.53, S5 3.46, S6 3.59.

Whole-world flora classes (patched copy): canopy_tree 118584, palm 8909, understorey 121831, log 28118, herb 77569, fern 34677, reed 36846, road_rock_pile 2849, road_boulder 2130, boulder 31023, road_cairn 234, mushroom 20831, water_plant 3546, seabed_plant 12367, seabed_rock 1448, cliff 106, road_fence 713. Road dressing models: road_rock_pile: RockPileM03.nif, RockPileS02.nif, RockPileS03.nif, RockPileM01.nif, RockPileS01.nif, RockPileM02.nif, RockPileS04.nif; road_boulder: RockS03.nif, RockS02.nif, RockM02.nif, RockL02.nif, RockM04.nif, RockM01.nif, RockL03.nif; road_cairn: RockCairn02.nif, RockCairn04.nif, RockCairn01.nif, RockCairn03.nif; road_fence: fencewoven02.nif, SaxhleelFence01.nif, fencewoven01.nif, SaxhleelFence02.nif.

## Wilderness swathes

Selection mask: land, not margin, 30 m or more inland of the shore, 40 m or more from any road, 100 m or more from any place pad, outside the four sea regions: 14.4 km2 of 33.7 km2 land. Dominant texture = the diffuse file of the heaviest slot. Connected = 4-neighbour on the 1.83 m vertex lattice.

| measure | value |
|---|---|
| connected areas of one dominant texture (weight >= 0.5) | 25243 areas, largest 4.7 ha, 99th percentile 0.52 ha |
| share of the valid ground inside such areas over 1 / 5 / 10 ha | 7.29 % / 0.00 % / 0.00 % / 0.00 % / 0.00 % (1, 5, 10, 50, 100 ha) |
| connected areas with no grass-bearing texture at any vertex | 2994 areas, largest 2.38 ha; grassless vertices 4.0 % of the valid ground; share inside areas over 1 ha 0.29 % |
| commonest dominant textures on the valid ground | frozenmarshice01 6.0 %, pineforest03 5.8 %, ctq_grass_lush01 5.2 %, darklandgrassrocks 5.0 %, fieldgrass02 4.9 %, tundrarocks01 4.8 %, tundramoss01 4.7 %, mountainslab01 4.6 % |
| texcheck (base paint) | texture run p90 worst 11.0 m (skeith-isle), p99 22.2 m; grass-list run p90 17.3 m, p99 34.2 m; 1 km window max share 0.29 (marsh_grass) |

Top single-texture areas (ha): 4.7 fallforestleaves01, 3.7 mountainslab01, 3.4 ctq_grass_lush01, 2.7 fallforestleaves01, 2.7 pineforest03, 2.6 reachgrass01, 2.3 reachmoss01, 2.3 ctq_junglegrass01_d, 2.3 sandwet01_d, 2.1 fieldgrass02.

### The two samples

Chosen as the widest connected area of each kind: W1 = the 4.7 ha area of FallForestLeaves01 in aphon-isle (rainforest_floor habitat; widest point 70 m across), at world units 132736, 193152; W2 = the 2.4 ha grassless area in banujha-basin (rocky_outcrop habitat, 53 m across), at -242048, 218752.

| | W1 single texture (aphon-isle) | W2 grassless rock (banujha-basin) |
|---|---|---|
| centre material | leaf_litter~jungle 1.0 (Skyrim.esm:LFallForestLeaves01) | rock 1.0 (Black Marsh North.esp:DarkRock1) |
| grass list at centre | TropicalGrassPlant01, TropicalGrass01, ALPAGrassFern02 | none |
| 60 m disk: textures (share) | fallforestleaves01 0.726, pineforest02 0.138, ctq_undergrowth_01 0.047, ctq_junglegrass01_d 0.037 | apel_lh_rock_02 0.675, snowrocks01 0.142, darklandgrassrocks 0.06, mountainslab01 0.046 |
| 60 m disk: grass grows / grass-bearing wt / density index | 1.0 / 0.997 / 60.4 | 0.368 / 0.136 / 10.0 |
| E-W 300 m line: texture runs (mean / median / p90 / max m) | 33.3 / 21.0 / 63.6 / 118.0 | 17.6 / 9.0 / 41.6 / 64.0 |
| E-W: grass-grows runs (mean / max m); share of points | 300.0 / 300.0; 1.0 | 37.5 / 99.0; 0.593 |
| E-W: dominant weight mean; textures at weight 0.1+ | 0.726; 1.87 | 0.703; 2.09 |
| N-S 300 m line: texture runs (mean / median / p90 / max m) | 23.1 / 11.0 / 44.0 / 95.0 | 27.3 / 25.0 / 42.0 / 78.0 |
| N-S: grass-grows runs (mean / max m); share of points | 300.0 / 300.0; 1.0 | 60.0 / 116.0; 0.78 |
| N-S: dominant weight mean; textures at weight 0.1+ | 0.678; 2.22 | 0.726; 2.12 |
| placed flora per ha, 60 m disk vs 150-300 m ring | 170.6 vs 120.5 | 36.3 vs 70.7 |



Both are 240 m square texture-only renders (3 px per metre, centred on the widest point). W1 is nearly all one dark leaf texture (0.73 of the 60 m disk) with grass growing at every point of both lines (grass-grows run 300 m): the swathe is one texture under full grass. W2 is rock (0.675) with grass growing on 37 % of the disk and a grass weight of 0.14.

## Karsh-Naal Camp (place `tribal-camp-m2-m68`)

Centre -43827.2, 126976.0 (world units), place radius 45 m, cells [[-12, 29], [-12, 30], [-12, 31], [-11, 29], [-11, 30], [-11, 31], [-10, 30], [-10, 31], [-12, 32], [-11, 32]] hold a LAND record in the place file ArgoniaNWPlaces.esp (read here: BTXT/ATXT/VTXT per quadrant, 10 of the 16 cells of the window). Three readings of the same 90 m radius: (a) base paint (texture.py), (b) with the road-paint patch (roadpatch.py), (c) as the game file reads it (the place layer's LAND over (b)).

| m from centre | vertices | (a) base: grass grows / grass wt | (b) +road-paint: same | (c) game: grass grows / grass wt | (c) top ground (share) |
|---|---|---|---|---|---|
| 0-5 | 24 | 1.00 / 0.63 | 1.00 / 0.63 | 0.08 / 0.01 | wet_sand 0.543, verge 0.224, gravel_track 0.137 |
| 5-10 | 69 | 1.00 / 0.57 | 1.00 / 0.57 | 0.09 / 0.01 | mud_track 0.523, wet_sand 0.392, verge 0.052 |
| 10-15 | 119 | 1.00 / 0.50 | 1.00 / 0.50 | 0.19 / 0.02 | mud_track 0.666, wet_sand 0.289, verge 0.02 |
| 15-20 | 162 | 1.00 / 0.47 | 1.00 / 0.47 | 0.25 / 0.06 | mud_track 0.593, wet_sand 0.301, marsh_grass 0.056 |
| 20-25 | 210 | 1.00 / 0.50 | 1.00 / 0.50 | 0.29 / 0.16 | mud_track 0.554, wet_sand 0.174, marsh_grass 0.131 |
| 25-30 | 263 | 0.98 / 0.54 | 0.98 / 0.54 | 0.44 / 0.33 | marsh_grass 0.212, mud_track 0.211, riverbed_edge 0.194 |
| 30-35 | 305 | 0.97 / 0.59 | 0.97 / 0.59 | 0.74 / 0.47 | marsh_grass 0.287, riverbed_edge 0.278, wet_sand 0.136 |
| 35-40 | 352 | 1.00 / 0.61 | 1.00 / 0.61 | 0.78 / 0.51 | riverbed_edge 0.302, marsh_grass 0.278, dark_grass_rocks 0.109 |
| 40-45 | 402 | 1.00 / 0.65 | 1.00 / 0.65 | 0.81 / 0.56 | riverbed_edge 0.3, marsh_grass 0.246, dirt_slopes 0.117 |
| 45-50 | 444 | 1.00 / 0.68 | 1.00 / 0.68 | 0.82 / 0.59 | riverbed_edge 0.305, marsh_grass 0.206, dirt_slopes 0.141 |
| 50-55 | 490 | 1.00 / 0.68 | 1.00 / 0.68 | 0.88 / 0.63 | riverbed_edge 0.307, marsh_grass 0.184, dirt_slopes 0.177 |
| 55-60 | 538 | 1.00 / 0.69 | 1.00 / 0.69 | 0.93 / 0.65 | riverbed_edge 0.3, marsh_grass 0.184, dirt_slopes 0.18 |
| 60-65 | 585 | 1.00 / 0.71 | 1.00 / 0.71 | 0.99 / 0.70 | riverbed_edge 0.265, marsh_grass 0.196, dirt_slopes 0.153 |
| 65-70 | 647 | 1.00 / 0.74 | 1.00 / 0.74 | 1.00 / 0.74 | riverbed_edge 0.214, marsh_grass 0.198, dirt_slopes 0.138 |
| 70-75 | 676 | 1.00 / 0.75 | 1.00 / 0.75 | 0.99 / 0.75 | marsh_grass 0.193, riverbed_edge 0.169, dirt_slopes 0.168 |
| 75-80 | 730 | 0.98 / 0.76 | 0.98 / 0.76 | 0.98 / 0.76 | dirt_slopes 0.195, marsh_grass 0.192, riverbed_edge 0.145 |
| 80-85 | 781 | 0.99 / 0.79 | 0.99 / 0.79 | 0.99 / 0.79 | dirt_slopes 0.199, marsh_grass 0.181, wet_rock_moss 0.132 |
| 85-90 | 817 | 1.00 / 0.81 | 1.00 / 0.81 | 1.00 / 0.81 | dirt_slopes 0.178, marsh_grass 0.173, wet_rock_moss 0.137 |

(a) and (b) are identical in every ring: the road-paint patch changes nothing here. Base ground (a): wet_sand, marsh_grass~valley-of-storms and meadow within 15 m, then riverbed_edge, dark_grass_rocks and dirt_slopes: all grass growing.

Which stage cleared the grass: the place layer. Stage rows read: `newworld/places/tribal-camp-m2-m68/paint.jsonl` has 47 rows, 46 of them `stage: bare` strokes of `ArgoniaNewWorld.esm:000969` (ANW_Ground_mud_track, grassless), each under a deck, stair, fire set or bedroll (`draft bare`, tools/places/draft/bare.py); `paths.jsonl` has 4 dirt paths (160 and 128 units wide, 12 to 23 points); the place build's plan_paths lays both over the world paint, and its `zero` set (walkclear.zero_vertices: every vertex of a triangle a walk corridor or trodden area touches) moves every grassy texture there to its grassless twin (build.py docstring, lines 707 to 711). The ESP's LAND is the only reading in which grass is missing. The 25 m radius of mud_track is wider than the 46 strokes alone (the strokes stand under buildings), so the paths and zero set make the larger part of it; I did not split paths from strokes in the ESP, the stage rows being the attribution.

What stands in the cleared ground (references by distance, from the place file; plugin = the base's plugin):

| ring m | place file bases (ArgoniaNWPlaces.esp) | Skyrim.esm | ArgoniaNewWorld.esm | Black Marsh.esm |
|---|---|---|---|---|
| 0-15 | 24 | 29 | 1 | 0 |
| 15-30 | 104 | 46 | 1 | 0 |
| 30-45 | 37 | 11 | 0 | 0 |
| 45-60 | 1 | 0 | 3 | 1 |

World natural flora (patched copy) by ring: 45-60 m: boulder 8, understorey 6, fern 2, canopy_tree 1; 60-75 m: canopy_tree 6, understorey 9, boulder 13, herb 6, reed 4, log 1; 75-90 m: understorey 15, mushroom 1, fern 10, boulder 6, canopy_tree 10, log 1, herb 8, palm 2. None inside 45 m: the 91 plants cleared (place.json counts.plants_cleared) are absent from the world flora there, and 4 references at 45 to 60 m are initially disabled in the place file. Ground state inside: a mud-coloured bare disc about 50 by 60 m with the camp standing on it, grass starting 25 to 30 m out.

![](pictures/ours-128/karsh_c_game_place_layer.png)

Left: grass-bearing weight as the game reads it, metres from the centre (red circle = 45 m place radius); right: dominant material. Pictures a_base and b_roadpatch beside it: `pictures/ours-128/karsh_a_base.png`, `pictures/ours-128/karsh_b_roadpatch.png` (all grass).

## Which code makes each look, and what goes stale

Stage names and their reads from `tools/newworld/rebuild.py` STAGES (read programmatically: `STAGES[i].reads` and `.check_reads`).

| look | code | what it does here | rebuild stages stale if it changes (reads), and what follows from their output |
|---|---|---|---|
| road ramp, bare core, verge, two track materials (centre runs) | `world/roadpaint.py` (HALF_M major 3.45, minor 2.0; PULL_E -0.45..8.55; PULL_W 0.97..0; CORE_IN/OUT; TRACK_MIN 0.15) and `world/texture.py` step 5 (road_mix noise at 60 to 240 m, set per ground province) | the ramp is the measured 0.108 per metre; core falls over 6.5 m; verge keeps the rest | `paint` (21 min, base) reads both; `road-paint`, `edits` and `dressing` read texture.py; `esm` reads roadpaint (check) and the tex manifest, then border, markers, readback, upload. Places: `tools.places.build` plan_paths imports roadpaint (a place paint rebuild) |
| no grass in the road corridor, bare strip 3 to 5 m, hard start | `world/roadpatch.py` (+ `roadclear.py`, GRASS_REACH_M 1.06) | grass-bearing weight to 0 inside half width + reach, moved to the `~nograss` twin; every vertex of touched triangles | `road-paint` (0.2 min) reads roadpatch.py, roadpaint.py, texture.py, texcheck.py, roadclear.py; `edits` reads roadpatch/roadclear; `esm` reads the patch/tex rows, then the same tail |
| the ground each side (single verge texture at 3 to 6 m, province noise, swathes, runs) | `world/texture.py` (patch scales, AFF affinities, slope rock, FINE noise at 15 and 37 m, ROAD_SETS by province) | the base paint everywhere | `paint` (21 min) ; its checks `texcheck`, `grasscheck`, `ground_colour`; `road-paint` is stale with it (its base_key must agree) ; `dressing` ; then the `esm` tail |
| roadside scatter and its clear verge | `place/place.py` DRESS (rock_pile 40 per km at 1 to 4 m from the surface edge, boulder 30 per km at 2.5 to 7 m, cairn 3 per km at 1.5 to 4 m, per side by seeded Poisson) and FENCES (within 150 m of farm, estate, homestead places), ROAD_CLEAR (trees 2.5 m, boulders 1.0, else 0.5 from the surface), road_shortfall (walking width), 1 m spacing | rows with `cls: road_*`; natural flora refused where the corridor is | `place` (3.5 min; base, writes placed/flora) then `flora-patch` (0.2 min: re-places listed cells by today's rules over the fixed base), `edits`, `signposts`, `ecology-patch`; `navmesh` (17 min) and `esm` (3 min) read the placed set, then border, markers, readback, upload. A DRESS rule change is made in the placer and as an op row in `newworld/sources/flora_patches.jsonl` (the `road-fence-turn` row is the precedent) |
| place ground (Karsh-Naal) | `tools/places/build.py` plan_paths (paths, `paint_rows`, `zero`), `places/paint.py`, `places/draft/bare.py`, `walkclear.py` | the place layer's LAND | the places build (writes ArgoniaNWPlaces.esp), not the world stages |

A change to what the ground looks like in a swathe is `texture.py` (21 min paint plus road-paint, esm tail); a change to the corridor or bare strip is `roadpatch.py` alone (0.2 min plus esm); a change to roadside things is `place.py` DRESS (3.5 min plus patch, navmesh 17 min and esm) or a flora_patches op row.

## Recommendations

- The numbers above show the corridor and ramp are per construction: the verge band at 3 to 6 m is one material for hundreds of metres (S5 mean run 519 m); if that band is the owner's "flat swathe", the lever is `texture.py`'s verge choice (roadpaint.ROAD_SETS: verge / clay_verge) and `roadpatch.py`'s twin choice, not the wilderness. Evidence: runs at 3.5 m out, table above.
- The wilderness has no swathe above 4.7 ha, so a complaint of wide flat areas in the wild is not supported by one-texture or grassless area; check instead that textures do not read flat per se (a leaf texture under full grass is W1) when the parallel Skyrim measurement is compared. Evidence: swathes table.
- Karsh-Naal: the bare disc is 25 m of mud_track with grass resuming over 30 to 60 m; a narrower bare zone would be a `bare`/path change in the place's paint.jsonl and paths.jsonl (place build only, no world stage). Evidence: ring table (c).

Top-down texture renders of each sample are drawn from the mods' own textures, so they are not committed; the study's scripts in the lane's scratch drew them.
