# How Skyrim lays its roads and paths: measured from Skyrim.esm

Owner #128 item 24: "Roads between places still look bad. Wide swathes of just flat repeating texture. How does Skyrim make these nice?"
Every number below was measured from the game's own files for this report. Nothing is from memory.

## 0. What the repo already says, and what this adds

Live docs on the subject:

- [road-edges](../../design/road-edges.md) (the one doc to edit when this is folded in): how a road's paint fades at its edge, and how near the edge things grow. Its table (a) says a wild road's trodden weight is 0.46-0.98 at 3 m from the spine and 0.07-0.67 at 8 m, and (b) that shrubs are densest in the first 2 m.
- [nw-02 ground rules](../../phases/research/nw-02-ground-water-rules.md) s2.1-2.4: what a road mesh is (30 NIFs, a surface and a skirt) and the roadside counts per km.
- `newworld/sources/skyrim_road_edges.json` and `tools/newworld/world/edges/`: the earlier extraction.

Confirmed here: the road paint is a hand-over between the region's own dirt and the surrounding ground, about 4 m wide, starting at the road surface's edge (table in section 3); rock piles are the roadside marker (section 6); shrubs are denser at the verge than in open ground (12.8 times at 0-1 m).

New here, none of it in those docs: (1) the road mesh is mostly small "chunk" pieces, not only long straights (section 2); (2) the ground under every road is the engine's default dirt plus LDirt02, not a road texture (section 3); (3) the grass fringe is richer than the open ground at 7-10 m from the centre (section 4); (4) edge wobble, patch lengths and how often textures change, which explain why Skyrim's verge is not a flat swathe (sections 5 and 8); (5) the painted tracks, which have no mesh and are a different recipe (section 7); (6) there is no pebble, gravel, rut or decal object in the game (section 6).

Superseded: nothing contradicts road-edges; one point is sharpened. Its "nothing grows or stands on the surface" (item 59) is our rule, not Skyrim's: Skyrim has 3.6 shrubs and 1.2 flowers per 100 m of road inside the road mesh footprint, at 1.5-3.5 m from the centre line (the rim of the surface, section 6).

## 1. Method

Files read: `Skyrim.esm` and `Update.esm` (the Update's records override the master's where they share an id). Tropical Skyrim and the mods were not applied: the question is how Bethesda did it, and all of these LTEX, GRAS and road records are Bethesda's.

What was read and how:

- Land: every LAND record in Tamriel: base texture (BTXT), the extra layers (ATXT, each with VTXT opacities), vertex colours (VCLR), heights (VHGT). Each vertex is 1.83 m (128 game units) from the next. Weights are the engine's view as `tools/newworld/world/texcheck.py` states it: each extra layer is added at its opacity, the base takes what is left (1 minus the sum, never below 0). Between vertices the weights are interpolated linearly.
- Roads: all 5,498 placed road meshes in Tamriel. The mesh shapes were read from the BSA with `nifdump` (surface shape `:0`, skirt shape `:2`). Placement uses the full rotation, not only the heading. I tried all 12 sign and order combinations of the three rotations and kept the one where the road surface follows the land best (median height spread 11 game units = 16 cm over 120 straight pieces; heading-only gave 29 units). That is: angles negated, applied heading first, then pitch, then roll.
- A road sample is a connected chain of road pieces. Its centre line is the skeleton of the surface drawn at 0.5 m per pixel, smoothed over 8 m. Distances are measured from that centre line (left negative, right positive) or from the nearest edge of the road surface (0 on it).
- Scatter: every non-disabled placed object in Tamriel in the sample's window (about 75 m beyond the road), grouped by what it is. Counts are per 100 m of centre line, or per 100 m2 of ground in the distance band, set against the same object type 30-60 m from any road (the "background").
- Grass: each LTEX lists the GRAS records it grows. The "grass index" at a vertex is the sum over its textures of weight times the summed densities of the grass types that texture lists. It is a computed number for comparing places. It is not the engine's own placing rule. Texture weights, and which texture lists which grass, are the measured facts; how the engine turns weight into tufts is not measured here.
- Machine note: all jobs ran through `~/.argonia/bin/heavy` after the machine hit its memory limit.

Samples: 16 mesh roads and 9 painted paths (no road mesh, found as ground where a path texture, `LDirtPath01` or `LDirtSnowPath01`, is over 0.5 and no road mesh is within 20 m). Lengths 160-890 m, 12.0 km in all (9.2 km of mesh road, 2.8 km of path).

| sample | where | length m | ground under the surface (mean weight on the centre line) | pieces |
|---|---|---|---|---|
| w_north | Whiterun, tundra; cells (8, -3) | 836 | noBTXT 0.76, LDirt02 0.24 | 130 (91 chunks) |
| w_east | Whiterun, tundra; cells (21, -4) | 890 | noBTXT 0.68, LDirt02 0.30 | 131 (78 chunks) |
| f_west | Falkreath, pine forest; cells (-2, -19) | 629 | noBTXT 0.65, LDirt02 0.35 | 153 (92 chunks) |
| f_riv | Falkreath, pine forest; cells (5, -22) | 859 | LDirt02 0.52, noBTXT 0.48 | 396 (329 chunks) |
| r_ff1 | Rift, fall forest; cells (28, -23) | 388 | LFallForestDirt01 1.00, LFallForestLeaves01 0.00 | 70 (44 chunks) |
| r_ff2 | Rift, fall forest; cells (52, -27) | 309 | LFallForestDirt01 1.00, LRocks01NoRocks 0.00 | 37 (23 chunks) |
| p_snow | Pale, snow; cells (8, 18) | 798 | LSnow01 0.99, noBTXT 0.01 | 63 (14 chunks) |
| h_snow | Hjaalmarch, snow marsh edge; cells (-13, 15) | 616 | LSnow01 0.95, noBTXT 0.03 | 48 (15 chunks) |
| h_marsh | Hjaalmarch, marsh and pine; cells (-20, 11) | 506 | noBTXT 0.88, LDirt02 0.10 | 73 (48 chunks) |
| wh_snow | Winterhold, mountain snow; cells (29, 14) | 458 | LSnow01 0.97, LGrassSnow01 0.03 | 34 (11 chunks) |
| reach1 | Reach; cells (-35, 5) | 492 | LReachDirt01 0.89, noBTXT 0.09 | 91 (71 chunks) |
| reach2 | Reach edge; cells (-15, -8) | 618 | noBTXT 0.70, LReachDirt01 0.20 | 101 (76 chunks) |
| e_plain | Eastmarch; cells (26, 8) | 240 | noBTXT 0.49, LDirt02 0.45 | 94 (70 chunks) |
| r_plain | Rift (Riften side); cells (29, -11) | 584 | noBTXT 0.89, LPineForest02 0.09 | 99 (59 chunks) |
| e_snow | Eastmarch, snow; cells (38, 9) | 336 | LSnow01 0.99, noBTXT 0.00 | 39 (23 chunks) |
| haaf | north-west forest; cells (-25, 20) | 666 | noBTXT 0.82, LDirt02 0.12 | 149 (113 chunks) |
| pa_rift | cell [42.0, -9.2] | 404 | LDirtPath01 0.93, LPineForest02 0.02 | no mesh |
| pa_reach1 | cell [-34.1, -6.2] | 262 | LDirtPath01 0.90, LReachDirt01 0.06 | no mesh |
| pa_reach2 | cell [-27.7, 0.1] | 471 | LDirtPath01 0.92, LReachDirt01 0.04 | no mesh |
| pa_rift_ff | cell [35.9, -22.5] | 346 | LDirtPath01 0.94, LFallForestDirt01 0.03 | no mesh |
| pa_hj1 | cell [-18.3, 22.4] | 162 | LDirtPath01 0.95, LPineForest02 0.03 | no mesh |
| pa_hj2 | cell [-6.0, 20.8] | 230 | LDirtPath01 0.95, LFrozenMarshGrass01 0.03 | no mesh |
| pa_nw1 | cell [-36.1, 14.6] | 184 | LDirtPath01 0.82, LReachDirt01 0.14 | no mesh |
| pa_nw2 | cell [-29.8, 29.1] | 261 | LDirtPath01 0.53, LDirtSnowPath01 0.39 | no mesh |
| pa_rift2 | cell [42.6, -16.8] | 437 | LDirtPath01 0.99, LFallForestDirt01 0.01 | no mesh |

Scripts and data: `~/.argonia/scratch/ground-128/roads/` (`ext.py` reads the plugins, `sample.py` is the per-sample measure, `results.json` holds every table including the raw rows).

## 2. What the road is made of

A road is not a ribbon. Tamriel holds 1,672 body pieces (straights, curves, S-bends, ramps, 3-ways) and 3,826 chunk pieces. Chunks are small patches of the same surface texture.

| piece | surface size, m (across x along) | skirt size, m |
|---|---|---|
| RoadStraight01 | 6.9 x 10.3 | 13.9 x 14.6 |
| RoadStraight02, StraightLong01 | 6.9 x 17.6; 6.9 x 24.9 | 13.9 x 21.9; 13.9 x 29.3 |
| Road3way01 | 11.6 x 10.3 | 17.0 x 14.6 |
| RoadCurve90R01 | 8.1 x 10.7 | 15.0 x 19.9 |
| RoadCurveLong45R01, RoadSCurveR01 | 13.8 x 23.4; 9.6 x 28.3 | 21.9 x 30.2; 16.7 x 32.6 |
| chunks S01-S04 | 1.0-1.2 x 0.7-1.0 | |
| chunks M01-M04 | 2.4-6.0 x 1.0-2.3 | |
| chunks L01-L03 | 3.0-3.9 x 4.1-5.3 | |

Each piece has two shapes. The surface (`Road01.dds`) lies between 5 cm below and 22 cm above its own origin. The skirt carries the plain ground texture (`Dirt02.dds`, or the variant: fall-forest, Reach, snow) and is about twice the surface area (1.76-2.26 times in the samples). Its rim dips 53-114 cm below the origin, so the skirt goes under the land at its edge and there is no vertex fade: the hand-over is the land showing through. (Vertex alpha of both shapes is 1.0 everywhere.)

How the pieces sit (all 16 samples):

| sample | chunks per 100 m | big pieces per 100 m | chunk centre distance from centre line: median (p10-p90) m | piece area / union area | skirt area / surface area | surface above ground: mean cm (sd) | XSCL |
|---|---|---|---|---|---|---|---|
| w_north | 10.9 | 4.7 | 1.3 (0.2-2.6) | 0.81 | 1.90 | 12.7 (31.2) | 0.9-1.1 |
| w_east | 8.8 | 6.0 | 1.4 (0.3-2.5) | 0.78 | 1.99 | 20.1 (12.6) | 0.9-1.1 |
| f_west | 14.6 | 9.7 | 2.1 (0.2-28.7) | 0.76 | 1.97 | 18.0 (14.5) | 0.91-1.09 |
| f_riv | 38.3 | 7.8 | 2.2 (0.3-92.9) | 0.79 | 1.90 | 11.4 (24.6) | 0.43-1.1 |
| r_ff1 | 11.3 | 6.7 | 1.7 (0.3-14.6) | 0.74 | 2.23 | 11.8 (9.7) | 1.0-1.0 |
| r_ff2 | 7.4 | 4.5 | 1.8 (0.4-2.7) | 0.73 | 2.26 | 15.6 (10.3) | 1.0-1.0 |
| p_snow | 1.8 | 6.1 | 149.6 (141.1-159.0) | 0.79 | 1.96 | 6.1 (63.1) | 0.91-1.1 |
| h_snow | 2.4 | 5.4 | 1.6 (0.8-7.4) | 0.78 | 1.99 | 18.8 (12.8) | 0.97-1.0 |
| h_marsh | 9.5 | 4.9 | 1.1 (0.2-2.5) | 0.82 | 1.87 | 15.8 (10.4) | 0.9-1.09 |
| wh_snow | 2.4 | 5.0 | 2.1 (1.6-2.5) | 0.79 | 1.91 | 21.9 (16.1) | 0.95-1.0 |
| reach1 | 14.4 | 4.1 | 0.5 (0.1-2.0) | 0.75 | 1.98 | 11.3 (6.2) | 0.9-1.09 |
| reach2 | 12.3 | 4.0 | 1.0 (0.1-13.5) | 0.79 | 1.90 | 12.0 (11.4) | 0.9-1.1 |
| e_plain | 29.1 | 10.0 | 0.8 (0.1-18.0) | 0.77 | 1.99 | 9.9 (7.1) | 0.9-1.1 |
| r_plain | 10.1 | 6.9 | 1.3 (0.3-30.6) | 0.78 | 1.95 | 23.7 (33.0) | 0.73-1.08 |
| e_snow | 6.8 | 4.8 | 1.8 (0.6-2.3) | 0.83 | 1.85 | 12.3 (15.5) | 0.96-1.08 |
| haaf | 17.0 | 5.4 | 2.2 (0.4-20.7) | 0.8 | 1.76 | 15.9 (14.1) | 0.91-1.09 |

What that says:

- Chunks are the edge. Counting the pieces in each sample per 100 m of centre line: plain roads 7-17 chunks (median 12; two roads with 29 and 38) and 4-10 body pieces; snow roads 2-7 chunks. The median chunk centre is 0.5-2.2 m from the centre line (every sample but the Pale snow road, whose 14 chunks mostly belong to side branches): chunks lie on the body, mostly near its side, and stick out past the edge. 20-27% of piece area overlaps another piece (piece area over union area 0.73-0.83).
- Chunks face every way: their headings fill all eight 45 degree sectors (537, 560, 437, 387, 398, 537, 520, 450 chunks).
- Pieces lean to the slope. Pitch and roll of chunks: median 5 degrees, 90th percentile 17-19 degrees. Body pieces: 3-4 degrees median, 15-17 degrees at the 90th percentile (all of Tamriel).
- Scale is 0.90-1.10 in nearly every sample, spread across the whole range.
- The surface sits 10-24 cm above the land on average, with a spread (sd) of 6-33 cm (63 cm on the Pale snow road, which crosses a bank), so it lifts off and sinks into the ground along the way.
- Width is never constant. Measured across the road every metre along it, the surface is 4.9-6.1 m wide on average (the 10th percentile 2.8-5.0 m, the 90th 6.8-7.0 m), with a spread (sd) of 0.9-1.6 m, and within any 100 m the width ranges over 5-14 m (median per road; junction and gap metres are left out of the mean and sd):

| sample | length m | surface width mean | p10-p90 | sd (all) | sd per 100 m: median (range) | window range per 100 m: median |
|---|---|---|---|---|---|---|
| w_north | 836 | 6.03 | 5.0-7.0 | 0.92 | 0.78 (0.57-1.13) | 5.1 |
| w_east | 890 | 5.95 | 4.5-7.0 | 0.99 | 1.02 (0.66-1.24) | 6.5 |
| f_west | 629 | 5.86 | 4.0-7.0 | 1.24 | 1.14 (0.82-1.46) | 13.5 |
| f_riv | 859 | 5.70 | 3.5-7.0 | 1.28 | 1.12 (0.90-1.62) | 6.5 |
| r_ff1 | 388 | 5.54 | 3.2-7.0 | 1.40 | 1.42 (1.22-1.55) | 7.5 |
| r_ff2 | 309 | 5.61 | 3.5-7.0 | 1.27 | 1.18 (1.13-1.45) | 6.8 |
| p_snow | 798 | 6.05 | 5.0-7.0 | 1.01 | 0.99 (0.69-1.28) | 7.8 |
| h_snow | 616 | 5.87 | 4.2-7.0 | 1.09 | 1.10 (0.95-1.25) | 7.0 |
| h_marsh | 506 | 5.96 | 4.5-7.0 | 1.03 | 0.89 (0.78-1.34) | 5.2 |
| wh_snow | 458 | 5.96 | 5.0-7.0 | 0.87 | 0.84 (0.75-0.99) | 5.0 |
| reach1 | 492 | 5.26 | 3.0-7.0 | 1.52 | 1.48 (1.06-1.73) | 7.8 |
| reach2 | 618 | 5.70 | 3.5-7.0 | 1.26 | 1.29 (0.87-1.54) | 6.8 |
| e_plain | 240 | 4.91 | 2.8-6.8 | 1.61 | 1.58 (1.55-1.61) | 7.2 |
| r_plain | 584 | 5.72 | 3.5-7.0 | 1.33 | 1.30 (0.77-1.61) | 7.1 |
| e_snow | 336 | 6.01 | 5.0-7.0 | 0.96 | 0.78 (0.74-1.27) | 5.5 |
| haaf | 666 | 6.00 | 4.5-7.0 | 1.15 | 1.01 (0.76-1.50) | 13.8 |

(Snow roads do not have an "edge position" from the paint, because the snow around them is the same texture as the road ground; their edge numbers are the snow weight itself, section 3. Their widths are real.)

![surface width along each road](pictures/roads/width_along.png)

## 3. Ground paint across a road: how the texture fades

The ground under a Skyrim road mesh is not a road texture. In the 12 samples without snow:

- Plain roads (Whiterun, Falkreath, Hjaalmarch, Eastmarch, Rift near Riften, the north-west): the default ground (a quadrant with no base texture, or a layer with the null texture; the engine draws its default dirt) carries 0.48-0.89 of the weight on the centre line, and `LDirt02` the rest in most (0.02-0.52; pine-forest ground 0.06-0.09 on two).
- Fall-forest roads (Rift): `LFallForestDirt01` 0.997.
- Reach roads: `LReachDirt01` 0.89 on one, and the default dirt 0.70 with `LReachDirt01` 0.20 and `LDirt02` 0.10 on the plain-piece one.
- Snow roads: `LSnow01` 0.95-0.995. There is no separate road texture, so the road is the same as the snow beside it.

None of the road ground textures lists a grass.

Fade across the width. Weight of the trodden dirt family (default dirt, LDirt01/02, path, fall-forest and Reach dirt), 12 non-snow mesh roads, by metres from the **centre line** (1 m bins, lowest and highest sample in brackets; full per-sample tables are in `results.json`):

| m from centre | dirt weight | grass-bearing weight | grass index | brightness | layers | slope deg | left dirt | right dirt |
|---|---|---|---|---|---|---|---|---|
| 0-1 | 0.98 (0.90-1.00) | 0.02 | 2 | 250 | 1.06 | 10 | 0.77 | 0.77 |
| 1-2 | 0.98 (0.91-1.00) | 0.02 | 1 | 250 | 1.09 | 11 | 0.78 | 0.78 |
| 2-3 | 0.96 (0.82-1.00) | 0.02 | 2 | 251 | 1.13 | 12 | 0.77 | 0.75 |
| 3-4 | 0.89 (0.66-0.99) | 0.06 | 4 | 251 | 1.24 | 14 | 0.73 | 0.70 |
| 4-5 | 0.76 (0.51-0.95) | 0.12 | 8 | 250 | 1.35 | 14 | 0.63 | 0.57 |
| 5-6 | 0.54 (0.34-0.79) | 0.22 | 15 | 250 | 1.45 | 15 | 0.48 | 0.40 |
| 6-7 | 0.35 (0.18-0.53) | 0.32 | 22 | 248 | 1.48 | 16 | 0.30 | 0.26 |
| 7-8 | 0.25 (0.10-0.37) | 0.37 | 26 | 248 | 1.45 | 18 | 0.20 | 0.19 |
| 8-9 | 0.22 (0.09-0.35) | 0.37 | 25 | 248 | 1.45 | 20 | 0.15 | 0.17 |
| 9-10 | 0.20 (0.07-0.32) | 0.37 | 25 | 248 | 1.43 | 22 | 0.14 | 0.16 |
| 10-11 | 0.22 (0.08-0.39) | 0.34 | 23 | 248 | 1.41 | 23 | 0.17 | 0.18 |
| 11-12 | 0.22 (0.07-0.42) | 0.34 | 23 | 248 | 1.41 | 24 | 0.18 | 0.17 |
| 12-13 | 0.24 (0.07-0.47) | 0.31 | 20 | 248 | 1.38 | 25 | 0.19 | 0.19 |
| 13-14 | 0.24 (0.05-0.50) | 0.30 | 20 | 248 | 1.41 | 25 | 0.19 | 0.19 |
| 14-15 | 0.26 (0.06-0.51) | 0.30 | 20 | 248 | 1.39 | 26 | 0.21 | 0.21 |
| 15-16 | 0.25 (0.05-0.52) | 0.29 | 20 | 248 | 1.38 | 26 | 0.22 | 0.18 |
| 16-17 | 0.28 (0.06-0.52) | 0.28 | 18 | 247 | 1.39 | 27 | 0.25 | 0.21 |
| 17-18 | 0.26 (0.04-0.51) | 0.29 | 19 | 248 | 1.39 | 27 | 0.23 | 0.18 |
| 18-19 | 0.28 (0.04-0.50) | 0.27 | 18 | 247 | 1.38 | 28 | 0.24 | 0.21 |
| 19-20 | 0.27 (0.04-0.47) | 0.27 | 18 | 246 | 1.39 | 28 | 0.24 | 0.18 |

The same, by metres outside the surface's edge, mean of the 12 and of the 9 paths:

| | on surface | 0-1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 | 6-8 | 8-12 | 12-20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Mesh roads, 12 without snow: trodden-dirt weight | 0.97 | 0.93 | 0.78 | 0.53 | 0.33 | 0.23 | 0.20 | 0.20 | 0.23 | 0.26 |
| Mesh roads, 12 without snow: weight on grass-bearing ground | 0.02 | 0.04 | 0.12 | 0.24 | 0.34 | 0.38 | 0.37 | 0.36 | 0.31 | 0.28 |
| Mesh roads, 12 without snow: grass index | 2 | 3 | 8 | 16 | 23 | 26 | 25 | 24 | 21 | 18 |
| Mesh roads, 12 without snow: texture layers at a vertex | 1.09 | 1.17 | 1.35 | 1.46 | 1.49 | 1.48 | 1.44 | 1.42 | 1.40 | 1.39 |
| Painted paths, 9: trodden-dirt weight | 0.97 | 0.43 | 0.32 | 0.24 | 0.23 | 0.21 | 0.23 | 0.25 | 0.25 | 0.24 |
| Painted paths, 9: weight on grass-bearing ground | 0.01 | 0.30 | 0.33 | 0.34 | 0.29 | 0.29 | 0.27 | 0.26 | 0.27 | 0.28 |
| Painted paths, 9: grass index | 1 | 25 | 27 | 27 | 23 | 22 | 21 | 19 | 21 | 21 |
| Painted paths, 9: texture layers at a vertex | 1.40 | 1.90 | 1.61 | 1.47 | 1.45 | 1.44 | 1.46 | 1.44 | 1.47 | 1.43 |

For the paths, "outside the edge" is outside the painted contour (weight over 0.5), so its first metre falls steeply by construction; read paths by distance from the centre line (section 7).

Snow roads, weight of the snow by metres outside the edge:

| snow road | on surface | 0-1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 | 6-8 | 8-12 | 12-20 |
|---|---|---|---|---|---|---|---|---|---|---|
| p_snow (snow weight) | 0.98 | 0.97 | 0.95 | 0.88 | 0.76 | 0.67 | 0.58 | 0.51 | 0.54 | 0.54 |
| h_snow (snow weight) | 0.95 | 0.93 | 0.89 | 0.83 | 0.69 | 0.57 | 0.48 | 0.44 | 0.42 | 0.50 |
| wh_snow (snow weight) | 0.98 | 0.97 | 0.94 | 0.87 | 0.79 | 0.77 | 0.72 | 0.71 | 0.73 | 0.75 |
| e_snow (snow weight) | 1.00 | 0.99 | 0.93 | 0.82 | 0.71 | 0.64 | 0.62 | 0.60 | 0.61 | 0.66 |

Reading it:

1. From the centre to 2 m the dirt weight is flat at 0.98 (never below 0.90 in any sample). It starts to fall at about 3 m from the centre, which is the rim of the standard 6.9 m surface (3.45 m).
2. It falls in a straight-looking ramp 3.5 m to 7.5 m from the centre: 0.89 at 3-4, 0.76 at 4-5, 0.54 at 5-6, 0.35 at 6-7, 0.25 at 7-8. Half weight comes at 5.5 m from the centre, 2 m outside the surface edge. The ramp runs from 0.89 at 3.5 m to 0.25 at 7.5 m from the centre, about 4 m (two vertices).
3. It does not fall to zero. Beyond 8 m the dirt family stays at a mean of 0.20-0.26 (single roads 0.04-0.52). The wilderness itself carries dirt-family weight of about a fifth to a quarter; the road paint blends into that, not into pure grass.
4. Snow roads fade more slowly: the snow weight is 0.82-0.88 at 2-3 m outside the edge and 0.48-0.72 at 5-6 m, and ends at the snow's own level of 0.42-0.75 (the surroundings are partly rock and grass patches).
5. Left and right ramps agree: the default-dirt weight alone (the "left dirt" and "right dirt" columns) differs by at most 0.08 between the sides in every 1 m bin out to 8 m.
6. Vertex colour does not darken roads: brightness is 251 on the surface and 247 at 8-12 m (pooled mean, 255 = untinted). Single samples vary with the forest shade of the area (f_west dips to 231 at 5-6 m).

![dirt, grass and brightness against distance from the centre](pictures/roads/cross_sections_mesh_roads.png)

![by distance from the surface edge](pictures/roads/cross_by_edge.png)

## 4. Grass and plants across the width, from cleared to dense

Which textures carry grass (from the LTEX records of Skyrim.esm; slope and water columns are from the GRAS records; min slope is 0 for all 27):

| texture | grass types (density, max slope in degrees) |
|---|---|
| LFieldGrass01 | TundraGrass01 (40, 28), TundraGrass04 (50, 38) |
| LTundra01 | TundraGrass04 (50, 38), TundraGrass03 (40, 37) |
| LFieldGrass02 | FieldGrass01 (64, 45), FieldGrass02 (20, 45) |
| LPineForest02 | ForestGrass01 (30, 33), SnowGrass01Forest (30, 48), ForestGrass02 (10, 33) |
| LPineForest03 | FernGrass01 (74, 50), SnowGrass01Forest (30, 48) |
| LFallForestGrass01 | FallForestGrass01 (65, 38), FallForestGrass02 (45, 34) |
| LReachGrass01 | ReachGrass02 (28, 35), ReachGrass01 (28, 35), TundraGrass03 (40, 37) |
| LGrassSnow01 | SnowGrass01Light (50, 45), SnowGrass02 (30, 45) |
| LFrozenMarshGrass01 | FrozenMarshGrass01 (70, 42), SnowGrass01 (40, 48) |
| rock textures (LRocks01, LTundraRocks01, LReachMossyRocks01) | RockGrass01 (40, 40) |
| LDirt01/02, LDirtPath01, LDirtSnowPath01, LFallForestDirt01, LReachDirt01, LSnow01, LPineForest01, the default dirt | none |

Many textures have a "NoGrass" or "NoRocks" twin (LFieldGrass01NoGrass, LTundra01NoGrass, LPineForest02NoGrass ...): the same diffuse picture and no grass list. All grass types: position range 29-68, height range 0.20-0.40, colour range 0.05-0.30, flag value 6, wave period 50-600; full list in `gras.py` output (`GRAS` DATA).

Grass across the road (12 non-snow mesh roads, by metres outside the surface edge; "grass-bearing" is the weight on textures that list a grass):

| metres outside the edge | on surface | 0-1 | 1-2 | 2-3 | 3-4 | 4-5 | 5-6 | 6-8 | 8-12 | 12-20 |
|---|---|---|---|---|---|---|---|---|---|---|
| weight on grass-bearing ground | 0.02 | 0.04 | 0.12 | 0.24 | 0.34 | 0.38 | 0.37 | 0.36 | 0.31 | 0.28 |
| grass index | 2 | 3 | 8 | 16 | 23 | 26 | 25 | 24 | 21 | 18 |

And by metres from the centre line (the full 20-bin table in section 3): grass-bearing weight 0.02 out to 3 m, 0.06 at 3-4, 0.12 at 4-5, 0.22 at 5-6, 0.32 at 6-7, 0.37 at 7-10, then slowly down to 0.27 at 19-20.

What that means:

1. Cleared: no grass on the surface and up to its edge (grass index 1-2 against 20-26 in open ground).
2. A ramp from the surface edge: 12% at 1-2 m outside, 24% at 2-3 m, 34% at 3-4 m. Full open-ground density is reached 4-5 m outside the edge, 8 m from the centre.
3. It overshoots. The grass index peaks at 26 at 4-6 m outside the edge, against 18 at 12-20 m: the fringe is about 1.4 times richer than the open ground beyond. In Whiterun and Falkreath it peaks at 40-43 at 7-9 m from the centre (w_north, f_west, h_marsh) while the open ground is 25-30. This richness comes from the textures: grass-bearing share goes up to 0.5-0.65 in those samples while the far field settles at 0.3-0.45.
4. It then eases off over 10-20 m, as the wilderness's own mixture (rocks, no-grass twins, dirt) takes over.
5. Slope: the land under the road is flat. Mean slope of the land is 10 degrees at the centre, 14 at 3-5 m, 20 at 8-9 m and 28 at 19 m. Grass stops at its max slope (28-55 degrees depending on type), so on steeper verges grass thins by slope, not only by paint.

Plants (counts per 100 m2 of ground, mean of 16 mesh roads, set against the same type 30-60 m from any road). "Shrubs and ferns" are the `TreeThicket01`, `TreePineShrub`, `TreeSwordFern` family; "flowers and herbs" are `TreeFlora*` (mountain flowers, thistle, lavender, juniper, snowberry), vine maple and the like. All placed objects:

| category | background (30-60 m out) per 100 m2 | 0-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 | 12-20 | on surface per 100 m of road |
|---|---|---|---|---|---|---|---|---|---|
| other | 0.23 | 0.41 (1.8x) | 0.33 | 0.29 | 0.40 (1.7x) | 0.36 (1.6x) | 0.30 | 0.22 | 4.1 |
| tree | 0.22 | 0.10 (0.5x) | 0.20 | 0.32 | 0.44 (2.0x) | 0.55 (2.5x) | 0.47 (2.1x) | 0.32 | 0.1 |
| shrub_fern | 0.22 | 2.79 (12.8x) | 2.17 (9.9x) | 1.19 (5.4x) | 0.94 (4.3x) | 0.72 (3.3x) | 0.58 (2.7x) | 0.39 (1.8x) | 3.6 |
| boulder | 0.09 | 0.08 | 0.18 (2.0x) | 0.34 (3.9x) | 0.28 (3.2x) | 0.25 (2.9x) | 0.19 (2.2x) | 0.16 (1.9x) | 0.1 |
| flora | 0.08 | 1.59 (20.8x) | 1.01 (13.2x) | 0.53 (6.9x) | 0.31 (4.0x) | 0.22 (2.9x) | 0.15 (2.0x) | 0.11 | 1.2 |
| rockpile | 0.07 | 0.34 (5.1x) | 0.65 (9.9x) | 0.27 (4.1x) | 0.18 (2.8x) | 0.17 (2.5x) | 0.10 (1.6x) | 0.09 | 0.1 |
| clutter_misc | 0.05 | 0.04 | 0.13 (2.6x) | 0.09 (1.8x) | 0.07 | 0.10 (2.1x) | 0.03 | 0.05 | 0.2 |
| snowdrift | 0.02 | 0.03 | 0.12 (4.9x) | 0.18 (7.1x) | 0.15 (6.1x) | 0.04 (1.8x) | 0.09 (3.8x) | 0.06 (2.6x) | 0.3 |
| cliff | 0.02 | 0.00 (0.2x) | 0.02 | 0.02 | 0.03 | 0.04 (1.8x) | 0.02 | 0.02 | 0.0 |
| fence | 0.02 | 0.14 | 0.08 | 0.06 | 0.12 | 0.11 | 0.04 | 0.05 | 0.4 |
| decal_ground | 0.02 | 0.06 | 0.11 | 0.08 | 0.08 | 0.07 | 0.03 | 0.01 | 0.5 |
| barrel | 0.01 | 0.00 | 0.00 | 0.01 | 0.02 | 0.02 | 0.01 | 0.02 | 0.0 |
| wall | 0.01 | 0.27 | 0.61 | 0.14 | 0.01 | 0.02 | 0.02 | 0.01 | 0.1 |
| log_stump | 0.01 | 0.01 | 0.05 | 0.04 | 0.04 | 0.03 | 0.02 | 0.02 | 0.0 |
| bench_seat | 0.01 | 0.02 | 0.02 | 0.01 | 0.01 | 0.02 | 0.02 | 0.01 | 0.2 |
| crate_sack | 0.01 | 0.03 | 0.04 | 0.01 | 0.03 | 0.05 | 0.02 | 0.02 | 0.2 |
| cart_wagon | 0.01 | 0.03 | 0.02 | 0.01 | 0.03 | 0.04 | 0.02 | 0.02 | 0.1 |
| lamp | 0.01 | 0.00 | 0.02 | 0.01 | 0.04 | 0.02 | 0.01 | 0.01 | 0.1 |
| woodpile | 0.01 | 0.01 | 0.04 | 0.01 | 0.03 | 0.04 | 0.01 | 0.01 | 0.1 |
| cairn | 0.00 | 0.02 | 0.03 | 0.12 | 0.01 | 0.02 | 0.00 | 0.01 | 0.0 |
| signpost | 0.00 | 0.23 | 0.24 | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.2 |

Here is how plants go from cleared to dense:

| metres outside the edge | shrubs and ferns per 100 m2 | flowers and herbs | trees | what it is |
|---|---|---|---|---|
| on the surface (inside the mesh footprint, mostly its rim) | 3.6 per 100 m of road | 1.2 per 100 m | 0.1 per 100 m | few, at 1.5-3.5 m from the centre |
| 0-1 | 2.79 (12.8x background) | 1.59 (20.8x) | 0.10 (0.5x) | densest verge |
| 1-2 | 2.17 (9.9x) | 1.01 (13.2x) | 0.20 | |
| 2-3 | 1.19 (5.4x) | 0.53 (6.9x) | 0.32 | |
| 3-5 | 0.94 (4.3x) | 0.31 (4.0x) | 0.44 (2.0x) | trees reach background here |
| 5-8 | 0.72 (3.3x) | 0.22 (2.9x) | 0.55 (2.5x) | trees peak |
| 8-12 | 0.58 (2.7x) | 0.15 (2.0x) | 0.47 (2.1x) | |
| 12-20 | 0.39 (1.8x) | 0.11 | 0.32 | |
| background | 0.22 | 0.08 | 0.22 | |

So the verge is the opposite of a cleared strip. The ground is bare (no grass), but shrubs and flowers crowd the first 3 m outside the edge, falling off over 20 m, and trees stand back until 3-5 m. That is why a Skyrim road reads as lined and framed with the bare ground in between. Plant types most enriched within 8 m of a road (per 100 m2, versus 30-60 m out): `TreeThicket01` 10x, `TreeThicket01Snow` 9x, `TreeFloraMountainFlower02Purple` 28x and `...Blue` 22x, `TreePineShrub02Snow` 7x, `TreeSwordFernCluster02/03` 9-12x, `TreeFloraThistle01` 11x, `TreeFloraSnowberry01Snow` 11x, `TreeVineMaple01(Snow)` 8-9x, `TreeReachShrub02` 9x.

## 5. Where the paint and the plants break up along the road

How the weight at a fixed distance from the centre changes as you walk along the road. At each metre of road, the dominant texture (the one with the most weight) at a set offset; "changes" are how often that dominant texture flips, per 100 m. (The weights come from a 1.83 m vertex grid, so the shortest run is 2 m.)

| sample | centre: changes/100 m | surface edge-1 m | edge+2 m | edge+5 m | edge+10 m | layers>5% at edge+5 m | wild: layers per vertex | wild texture changes / 100 m (east-west) |
|---|---|---|---|---|---|---|---|---|
| w_north | 1.0 | 1.4 | 9.0 | 26.8 | 21.8 | 2.03 | 1.55 | 15.3 |
| w_east | 2.0 | 2.6 | 16.1 | 23.6 | 21.2 | 1.69 | 1.4 | 13.4 |
| f_west | 1.9 | 3.7 | 29.0 | 28.8 | 23.3 | 1.83 | 1.42 | 12.0 |
| f_riv | 1.8 | 2.6 | 24.5 | 28.0 | 21.7 | 1.97 | 1.34 | 11.1 |
| r_ff1 | 0.0 | 0.2 | 15.0 | 28.9 | 24.6 | 2.05 | 1.45 | 16.0 |
| r_ff2 | 0.0 | 0.3 | 9.4 | 31.1 | 23.6 | 2.02 | 1.54 | 11.8 |
| p_snow | 0.3 | 0.7 | 3.6 | 19.8 | 26.7 | 1.69 | 1.4 | 14.9 |
| h_snow | 0.8 | 1.1 | 5.8 | 24.8 | 29.7 | 1.68 | 1.31 | 17.4 |
| h_marsh | 0.2 | 1.7 | 15.6 | 26.5 | 20.2 | 1.94 | 1.37 | 14.1 |
| wh_snow | 0.7 | 1.0 | 5.0 | 12.6 | 13.0 | 1.62 | 1.4 | 10.8 |
| reach1 | 4.1 | 7.1 | 22.8 | 18.6 | 14.4 | 1.76 | 1.51 | 15.9 |
| reach2 | 1.6 | 3.2 | 23.6 | 25.5 | 20.9 | 1.89 | 1.3 | 14.1 |
| e_plain | 3.8 | 5.0 | 18.1 | 19.6 | 18.1 | 2.06 | 1.49 | 11.6 |
| r_plain | 3.3 | 3.8 | 11.9 | 26.1 | 20.4 | 1.80 | 1.35 | 13.1 |
| e_snow | 0.0 | 0.0 | 4.5 | 18.9 | 20.6 | 1.75 | 1.41 | 10.7 |
| haaf | 2.3 | 4.3 | 16.5 | 20.6 | 21.0 | 1.77 | 1.42 | 15.5 |
| pa_rift | 0.0 | 0.0 | 24.4 | 20.4 | 19.6 | 1.77 | 1.28 | 14.8 |
| pa_reach1 | 0.0 | 0.0 | 20.5 | 20.8 | 17.2 | 1.91 | 1.3 | 16.0 |
| pa_reach2 | 0.0 | 0.0 | 22.1 | 22.4 | 17.2 | 1.87 | 1.28 | 16.1 |
| pa_rift_ff | 0.0 | 0.0 | 13.3 | 17.1 | 17.4 | 1.93 | 1.59 | 17.2 |
| pa_hj1 | 0.0 | 0.0 | 16.8 | 12.9 | 17.4 | 1.83 | 1.42 | 15.6 |
| pa_hj2 | 0.0 | 0.0 | 13.8 | 19.9 | 20.8 | 1.83 | 1.27 | 17.5 |
| pa_nw1 | 0.0 | 0.0 | 15.0 | 15.6 | 19.8 | 1.75 | 1.43 | 15.2 |
| pa_nw2 | 10.1 | 13.2 | 15.6 | 19.6 | 17.3 | 1.88 | 1.43 | 11.7 |
| pa_rift2 | 0.0 | 0.0 | 23.0 | 21.4 | 21.8 | 2.00 | 1.47 | 18.6 |

Reading it:

1. On the road itself the texture almost never changes (0-4 flips per 100 m on the centre line, 0-7 along the surface's inner edge; snow and fall-forest roads 0-1). The road is one texture along its length.
2. At 2 m outside the edge it starts to break: 9-29 flips per 100 m on the non-snow roads (4-6 on snow roads), a new dominant texture every 3-11 m.
3. At 5 m outside it is as busy as the wilderness: 13-31 flips per 100 m. The wilderness itself (more than 25 m from any road, walking east to west) flips 11-19 times per 100 m, a change every 5-9 m.
4. Texture layers: a vertex holds on average 1.3-1.6 textures (counting any weight over 0.4%); beside the road at 5 m, 1.6-2.1 textures have over 5% each. Cells with roads have more layers per quadrant than other cells: 41% of their quadrants carry 6 textures (the base plus five layers), against 22% elsewhere; 70% carry 5 or 6, against 38% elsewhere (3,032 road-cell and 27,277 other quadrants).

Where the paint's edge sits along each road, measured as the distance from the centre line at which the trodden-dirt weight falls under 0.5 (every metre of road, both sides; only where the centre is dirt). Spread = standard deviation; correlation distance = how far along the road before the wobble has lost half its memory; the "runs" rows are how long the dirt weight stays over 0.5 at a fixed 5 m from the centre.

| road | left: mean m / sd / 5th-95th | right: mean / sd / 5th-95th | correlation distance m (L, R) | at 5 m from centre: share dirt / flips per 100 m / run median, p90 m (left) |
|---|---|---|---|---|
| w_north | 6.8 / 1.4 / 4.6-9.1 | 6.5 / 1.5 / 4.5-9.5 | 7, 5 | 0.92 / 3.9 / 7, 62 |
| w_east | 6.7 / 1.7 / 4.0-9.3 | 5.4 / 1.9 / 2.9-8.7 | 4, 4 | 0.84 / 6.8 / 4, 40 |
| f_west | 5.0 / 1.2 / 3.1-6.7 | 5.4 / 2.2 / 2.8-10.6 | 3, 5 | 0.54 / 15.7 / 3, 15 |
| f_riv | 5.2 / 1.3 / 3.0-7.5 | 5.4 / 1.4 / 2.9-7.5 | 6, 5 | 0.54 / 12.3 / 4, 20 |
| r_ff1 | 6.3 / 2.0 / 3.6-10.4 | 5.5 / 1.9 / 3.0-9.5 | 3, 3 | 0.76 / 8.6 / 4, 29 |
| r_ff2 | 6.5 / 1.7 / 4.2-9.3 | 6.5 / 1.9 / 4.5-11.8 | 3, 5 | 0.84 / 6.6 / 7, 44 |
| h_marsh | 6.0 / 1.7 / 3.4-8.9 | 5.7 / 1.7 / 2.9-8.3 | 3, 3 | 0.78 / 9.0 / 4, 24 |
| reach1 | 5.0 / 2.2 / 2.1-9.1 | 4.1 / 1.9 / 1.7-7.9 | 5, 4 | 0.52 / 8.8 / 6, 27 |
| reach2 | 6.0 / 2.1 / 2.8-10.2 | 5.3 / 2.2 / 2.3-10.1 | 4, 4 | 0.72 / 9.1 / 7, 23 |
| e_plain | 5.0 / 1.4 / 2.9-7.3 | 4.8 / 1.7 / 2.5-7.8 | 4, 4 | 0.59 / 11.5 / 6, 17 |
| r_plain | 6.1 / 2.1 / 3.3-9.9 | 6.5 / 2.3 / 2.7-10.1 | 4, 6 | 0.73 / 8.5 / 5, 27 |
| haaf | 6.3 / 2.4 / 2.7-10.3 | 5.9 / 2.3 / 2.7-10.3 | 4, 4 | 0.75 / 8.5 / 7, 29 |

Reading the edge table: the 50% point of the dirt paint sits 4.1-6.9 m from the centre line (mean about 5.8 m, which is 2.3 m outside the surface rim), with a spread of 1.2-2.4 m, and the wobble repeats over 3-7 m of road (two to four vertices). At 5 m from the centre the dirt is over half weight for 52-92% of a road's length and flips in and out 4-16 times per 100 m, in runs of 3-7 m (median) and 15-62 m (90th percentile). So the paint edge is a ragged line, not a smooth ribbon. Snow roads have no such edge (their ground is the snow around them).

![where the road ground's weight falls under half, along each road](pictures/roads/edge_position_along.png)

## 6. What stands and lies near the road

Objects per 100 m of road by distance outside the surface edge (mean of 16 mesh roads; a bin's width is shown in the header):

| category | on surface | 0-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 | 12-20 | within 8 m total |
|---|---|---|---|---|---|---|---|---|---|
| other | 4.1 | 1.4 | 1.0 | 1.0 | 2.4 | 3.0 | 3.2 | 4.6 | 12.9 |
| tree | 0.1 | 0.3 | 0.5 | 0.9 | 2.6 | 4.3 | 5.0 | 6.8 | 8.7 |
| shrub_fern | 3.6 | 8.0 | 5.9 | 3.3 | 4.9 | 5.3 | 5.8 | 7.9 | 31.0 |
| boulder | 0.1 | 0.3 | 0.5 | 0.9 | 1.5 | 1.9 | 1.9 | 3.4 | 5.2 |
| flora | 1.2 | 4.5 | 2.7 | 1.4 | 1.6 | 1.6 | 1.5 | 2.3 | 13.0 |
| rockpile | 0.1 | 1.0 | 1.7 | 0.7 | 0.9 | 1.3 | 1.1 | 1.9 | 5.8 |
| clutter_misc | 0.2 | 0.1 | 0.3 | 0.3 | 0.4 | 0.7 | 0.3 | 1.0 | 2.1 |
| snowdrift | 0.3 | 0.1 | 0.3 | 0.4 | 0.7 | 0.4 | 0.9 | 1.2 | 2.1 |
| cliff | 0.0 | 0.0 | 0.0 | 0.0 | 0.1 | 0.3 | 0.2 | 0.4 | 0.5 |
| fence | 0.4 | 0.5 | 0.3 | 0.2 | 0.7 | 0.9 | 0.5 | 1.1 | 2.9 |
| decal_ground | 0.5 | 0.2 | 0.4 | 0.3 | 0.5 | 0.7 | 0.4 | 0.2 | 2.7 |
| barrel | 0.0 | 0.0 | 0.0 | 0.1 | 0.2 | 0.2 | 0.1 | 0.4 | 0.5 |
| wall | 0.1 | 0.8 | 1.7 | 0.4 | 0.1 | 0.2 | 0.2 | 0.2 | 3.3 |
| log_stump | 0.0 | 0.0 | 0.1 | 0.1 | 0.2 | 0.2 | 0.3 | 0.4 | 0.7 |
| bench_seat | 0.2 | 0.1 | 0.1 | 0.0 | 0.0 | 0.1 | 0.3 | 0.3 | 0.6 |
| crate_sack | 0.2 | 0.1 | 0.1 | 0.0 | 0.2 | 0.4 | 0.2 | 0.4 | 0.9 |
| cart_wagon | 0.1 | 0.1 | 0.0 | 0.0 | 0.2 | 0.4 | 0.3 | 0.5 | 0.9 |
| lamp | 0.1 | 0.0 | 0.1 | 0.0 | 0.2 | 0.1 | 0.1 | 0.2 | 0.5 |
| woodpile | 0.1 | 0.0 | 0.2 | 0.1 | 0.2 | 0.4 | 0.2 | 0.2 | 0.9 |
| cairn | 0.0 | 0.1 | 0.1 | 0.3 | 0.1 | 0.2 | 0.0 | 0.2 | 0.7 |
| signpost | 0.2 | 0.7 | 0.6 | 0.2 | 0.0 | 0.0 | 0.0 | 0.0 | 1.6 |

Densities per 100 m2 with the multiple of the 30-60 m background (shown only where it differs by more than half) are in the table in section 4.

Rules the counts support:

- Rock piles (`RockPileS01-04`, and small ones of M and L) mark a road: 0.34 per 100 m2 in the first metre (5.1x), 0.65 at 1-2 m (9.9x), 0.27 at 2-3 m (4.1x), then 2.5x at 5-8 m. `RockPileS02` is 48x, `S03` 65x, `S01` 33x, `S04` 29x the background within 8 m.
- Boulders (`RockL01`, `RockS03`...) peak a bit further out: 0.34 per 100 m2 at 2-3 m (3.9x); close to nothing at 0-1 m.
- Walls (`Stonewall01/02`, `StonewallEndL01/R01`): on 11 of the 16 roads (over 0.5 per 100 m of road within 8 m), in the first 3 m (0.27, 0.61, 0.14 per 100 m2 at 0-1, 1-2, 2-3 m; 0.02 beyond); end pieces 42-52x the background.
- Signposts (`RoadSignPost`, `RoadSign<Town>01`): within 2 m of the edge only (0.23 and 0.24 per 100 m2 at 0-1 and 1-2 m, 0.07 at 2-3), 1.6 per 100 m of road in all, in the towns' road ends.
- Cairns: 5 of 16 roads; peak 0.12 per 100 m2 at 2-3 m (0.01-0.03 elsewhere); 0.7 per 100 m.
- Fences: 8 of 16 roads; 0.14, 0.08, 0.06 per 100 m2 in 0-3 m; 2.9 per 100 m of road within 8 m. Signposts: 9 of 16 roads.
- Left and right are balanced to within 1.35x. Counts within 8 m, left then right: shrubs 1,291 / 1,273, flowers 543 / 582, rock piles 244 / 330, boulders 212 / 281, trees 365 / 452, walls 138 / 110.
- Logs and stumps, cairns, carts, crates, barrels, benches, lamps: each under 1 per 100 m of road on average, at near-background density. They are not road dressing at the wild-road level.
- Mixed dressing sets used only by quests or camps show as large ratios (`BurntRubble`, `StockadeScaffold`, `TrapFallingRock`, the Helgen set): not road rules.

Which objects are NOT there. A search of all 24,911 base records of Skyrim.esm and Update.esm for names or models containing pebble, gravel, decal, rut, wheel track, footprint, hoof print, or trail found none that are ground dressing (only trailer cameras, loft rails and a campfire's `VolcanicTundraGravel01` texture name). The only dirt and puddle pieces are the road meshes themselves and `DirtCliffs*` meshes. So Skyrim has no gravel, pebble, rut or decal scatter on its roads: what reads as gravel and wear is the `Road01.dds` texture, the chunk pieces and the rock piles.

Most placed bases within 8 m of the road, with the ratio to 30-60 m away (all 16 mesh roads; markers such as `XMarkerHeading` and `CollisionMarker` are invisible):

| base | type | placed | ratio |
|---|---|---|---|
| TreeThicket01 | shrub | 758 | 10x |
| TreeThicket01Snow | shrub | 423 | 9x |
| TreeFloraMountainFlower02Purple | flower | 191 | 28x |
| TreeFloraMountainFlower02Blue | flower | 148 | 22x |
| TreePineForest03 | tree | 135 | 2.6x |
| TreeDeadShrub, TreeDeadShrubSnow | shrub | 127, 123 | 4x |
| TreePineShrub02, ...Snow | shrub | 106, 126 | 4x, 7x |
| TreeVineMaple01Snow | flower | 124 | 8x |
| TreeFloraSnowberry01Snow | flower | 100 | 11x |
| RockPileS02, S03, S01, S04 | rock pile | 90, 69, 53, 46 | 48x, 65x, 33x, 29x |
| TreeSwordFernCluster02, 03 | fern | 85, 50 | 9x, 12x |
| TreeFloraThistle01 | flower | 84 | 11x |
| StonewallEndR01, EndL01 | wall | 56, 55 | 42x, 52x |
| RockL01 | boulder | 49 | 6x |
| FenceWoven02 | fence | 43 | 11x |

Shrubs and flowers inside the surface footprint: 306 shrubs, 107 flowers, at a median of 2.6 and 2.8 m from the centre line (10th to 90th percentile 1.5-3.6 m). These stand in the rim of the road (chunks and the surface's edge), not on its middle: nothing grows closer than 1.5 m from the centre in 90% of cases.

## 7. Painted paths (no mesh): a different recipe

A painted path has no road mesh. It is a stripe of `LDirtPath01` (or `LDirtSnowPath01` in snow) painted into the land. 9 paths, 160-470 m each, in the Rift, Reach, Hjaalmarch and the north-west:

| path | length m | painted width mean | p10-p90 | edge 50% point (m from centre) mean / sd / p5-p95 | edge sd correlation distance m |
|---|---|---|---|---|---|
| pa_rift | 404 | 3.21 | 2.0-4.2 | 1.61 / 0.69 / 0.7-2.6 | 3, 2 |
| pa_reach1 | 262 | 2.95 | 1.8-4.0 | 1.48 / 0.64 / 0.6-2.6 | 2, 2 |
| pa_reach2 | 471 | 2.91 | 2.0-4.0 | 1.44 / 0.71 / 0.7-2.2 | 2, 2 |
| pa_rift_ff | 346 | 3.79 | 2.5-5.0 | 1.89 / 0.73 / 1.0-2.9 | 3, 2 |
| pa_hj1 | 162 | 3.52 | 2.0-5.0 | 1.81 / 0.84 / 0.8-3.0 | 2, 1 |
| pa_hj2 | 230 | 4.19 | 2.8-5.8 | 2.09 / 0.73 / 0.8-3.4 | 3, 2 |
| pa_nw1 | 184 | 3.44 | 2.2-4.8 | 1.58 / 0.63 / 0.8-2.6 | 2, 2 |
| pa_nw2 | 261 | 3.66 | 2.2-5.0 | 0.87 / 0.92 / 0.0-2.4 | 4, 4 |
| pa_rift2 | 437 | 4.52 | 3.2-6.0 | 2.28 / 0.69 / 1.3-3.5 | 3, 3 |

By metres from the centre line (mean of 9 paths):

| m from centre | dirt weight | grass-bearing weight | grass index | brightness | layers | slope deg | left dirt | right dirt |
|---|---|---|---|---|---|---|---|---|
| 0-1 | 0.98 (0.95-1.00) | 0.01 | 1 | 222 | 1.29 | 10 | 0.91 | 0.91 |
| 1-2 | 0.81 (0.69-0.95) | 0.09 | 8 | 220 | 1.67 | 11 | 0.61 | 0.60 |
| 2-3 | 0.44 (0.21-0.74) | 0.29 | 23 | 222 | 1.77 | 12 | 0.17 | 0.15 |
| 3-4 | 0.29 (0.03-0.63) | 0.33 | 26 | 220 | 1.58 | 14 | 0.04 | 0.03 |
| 4-5 | 0.24 (0.00-0.52) | 0.32 | 26 | 224 | 1.46 | 15 | 0.02 | 0.01 |
| 5-6 | 0.24 (0.00-0.49) | 0.30 | 24 | 221 | 1.43 | 17 | 0.01 | 0.01 |
| 6-7 | 0.22 (0.00-0.47) | 0.29 | 23 | 224 | 1.45 | 18 | 0.01 | 0.01 |
| 7-8 | 0.24 (0.00-0.52) | 0.28 | 21 | 219 | 1.45 | 19 | 0.01 | 0.01 |
| 8-9 | 0.24 (0.00-0.55) | 0.26 | 20 | 221 | 1.44 | 20 | 0.00 | 0.01 |
| 9-10 | 0.26 (0.00-0.52) | 0.25 | 19 | 219 | 1.47 | 20 | 0.01 | 0.01 |
| 10-11 | 0.25 (0.00-0.51) | 0.25 | 19 | 219 | 1.48 | 21 | 0.00 | 0.01 |
| 11-12 | 0.25 (0.01-0.48) | 0.27 | 20 | 220 | 1.46 | 22 | 0.01 | 0.00 |
| 12-13 | 0.25 (0.00-0.47) | 0.28 | 21 | 218 | 1.48 | 21 | 0.01 | 0.01 |
| 13-14 | 0.25 (0.00-0.48) | 0.27 | 20 | 219 | 1.49 | 22 | 0.02 | 0.01 |
| 14-15 | 0.25 (0.00-0.45) | 0.26 | 20 | 217 | 1.46 | 21 | 0.02 | 0.02 |
| 15-16 | 0.27 (0.00-0.51) | 0.28 | 22 | 218 | 1.43 | 22 | 0.01 | 0.01 |
| 16-17 | 0.26 (0.00-0.48) | 0.28 | 22 | 219 | 1.45 | 21 | 0.02 | 0.01 |
| 17-18 | 0.25 (0.00-0.50) | 0.29 | 22 | 219 | 1.44 | 22 | 0.02 | 0.02 |
| 18-19 | 0.24 (0.00-0.44) | 0.29 | 22 | 217 | 1.42 | 21 | 0.01 | 0.02 |
| 19-20 | 0.26 (0.00-0.47) | 0.26 | 20 | 216 | 1.41 | 22 | 0.03 | 0.03 |

Reading it:

1. Width: 2.9-4.5 m wide (10th to 90th percentile 1.8-6.0 m), so one to two vertices wide. The 50% point of the path weight is 1.4-2.3 m from the centre.
2. Profile: 0.98 on the first metre, 0.81 at 1-2 m, 0.44 at 2-3 m, 0.29 at 3-4 m, then the wilderness level (the left-right columns of the table show the path texture itself is at 0.17 by 2-3 m and 0.04 by 3-4 m). The ramp from 80% to 20% of the path texture is 1.3-2.3 m, usually 1.4-1.6 m, one vertex spacing (1.83 m); a path has a hard edge compared with a road (a road's is about 4 m).
3. Wobble: the edge position along the path has a spread (sd) of 0.6-0.9 m and a correlation distance of 2-3 m: the path snakes at the scale of two or three vertices (3-5 m).
4. One texture along the whole path: texture changes along the centre are 0 per 100 m (one exception, pa_nw2, which mixes the dirt and snow path textures, 10 per 100 m).
5. Beside the path the texture is the ordinary wilderness mix, with 1.9 textures per vertex at the first metre outside the painted edge (against 1.4 beyond): the grass-bearing share is 0.30 at once, with a grass index of 25-27 right at the edge (no cleared margin).
6. Vertex colour is the area's own (131-255, region by region), and does not change with the path.
7. Plants: the verge is not crowded as with roads: `TreeThicket01` 1.8x, `TreeReachShrub02` 5x, `TreeFloraJuniper01` 5x, `TreeReachShrub01` 11x, `TreePineForestCutLog01` (a cut log; only near paths), `FenceWoven02` and `FirewoodPileLarge01` (camp pieces). Trees stand 2-4 times more often within 8 m than at 30-60 m.

Objects per 100 m2 for the paths (9 samples), and per 100 m of path:

| category | background (30-60 m out) per 100 m2 | 0-1 | 1-2 | 2-3 | 3-5 | 5-8 | 8-12 | 12-20 | on surface per 100 m of road |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.24 | 0.07 (0.3x) | 0.39 (1.7x) | 0.37 (1.6x) | 0.70 (3.0x) | 0.49 (2.1x) | 0.46 (1.9x) | 0.34 | 0.1 |
| shrub_fern | 0.20 | 0.37 (1.9x) | 0.63 (3.2x) | 0.96 (4.9x) | 0.75 (3.8x) | 0.44 (2.2x) | 0.47 (2.4x) | 0.30 | 0.3 |
| other | 0.17 | 0.25 (1.5x) | 0.59 (3.5x) | 0.41 (2.5x) | 0.45 (2.7x) | 0.27 (1.7x) | 0.27 (1.6x) | 0.24 | 1.7 |
| flora | 0.09 | 0.18 (2.1x) | 0.28 (3.2x) | 0.45 (5.2x) | 0.37 (4.3x) | 0.27 (3.1x) | 0.16 (1.8x) | 0.12 | 0.7 |
| boulder | 0.07 | 0.00 (0.0x) | 0.14 (2.0x) | 0.10 | 0.16 (2.2x) | 0.17 (2.3x) | 0.13 (1.7x) | 0.09 | 0.0 |
| rockpile | 0.06 | 0.02 (0.4x) | 0.11 (2.0x) | 0.17 (3.0x) | 0.10 (1.8x) | 0.16 (2.8x) | 0.08 | 0.06 | 0.0 |
| clutter_misc | 0.05 | 0.27 (5.1x) | 0.21 (4.0x) | 0.19 (3.6x) | 0.06 | 0.04 | 0.03 | 0.06 | 0.2 |
| fence | 0.05 | 0.28 (6.3x) | 0.18 (4.0x) | 0.22 (4.8x) | 0.32 (7.2x) | 0.05 | 0.07 (1.6x) | 0.12 (2.8x) | 0.4 |
| crate_sack | 0.04 | 0.19 (5.5x) | 0.12 (3.5x) | 0.12 (3.5x) | 0.00 (0.0x) | 0.01 (0.3x) | 0.03 | 0.03 | 0.0 |
| snowdrift | 0.02 | 0.00 | 0.00 | 0.00 | 0.09 | 0.00 | 0.08 | 0.02 | 0.0 |
| log_stump | 0.02 | 0.03 | 0.06 | 0.15 | 0.12 | 0.30 | 0.03 | 0.02 | 0.0 |
| cliff | 0.02 | 0.00 | 0.01 | 0.00 | 0.03 | 0.05 | 0.03 | 0.02 | 0.0 |
| barrel | 0.02 | 0.05 | 0.05 | 0.04 | 0.01 | 0.03 | 0.01 | 0.02 | 0.5 |
| decal_ground | 0.01 | 0.00 | 0.06 | 0.06 | 0.03 | 0.10 | 0.14 | 0.12 | 0.0 |
| lamp | 0.01 | 0.00 | 0.03 | 0.06 | 0.06 | 0.00 | 0.02 | 0.03 | 0.2 |
| wall | 0.01 | 0.00 | 0.32 | 0.17 | 0.06 | 0.06 | 0.05 | 0.02 | 0.1 |
| woodpile | 0.01 | 0.19 | 0.22 | 0.29 | 0.01 | 0.03 | 0.01 | 0.00 | 0.1 |
| bench_seat | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.01 | 0.0 |
| cart_wagon | 0.01 | 0.06 | 0.00 | 0.02 | 0.00 | 0.00 | 0.02 | 0.01 | 0.2 |
| cairn | 0.00 | 0.00 | 0.21 | 0.29 | 0.00 | 0.00 | 0.02 | 0.01 | 0.0 |

![paths against the centre line](pictures/roads/cross_sections_paths.png)

## 8. Wilderness textures: patch sizes, and how Skyrim avoids flat swathes

For every sample's window, beyond 25 m from the road or path, I took the dominant texture at each vertex and measured how far it runs along a row (east to west) before it changes, and the connected area of each texture. (A run cannot be shorter than 1.83 m.)

| texture | samples | run median m | run p90 m | run max m | share of wilderness |
|---|---|---|---|---|---|
| LSnow01 | 18 | 5.5 | 22.0 | 214 | 0.274 |
| LRocks01NoRocks | 22 | 5.5 | 18.3 | 201 | 0.115 |
| noBTXT | 25 | 5.5 | 20.1 | 143 | 0.087 |
| LSnowRocks01 | 17 | 5.5 | 15.7 | 95 | 0.090 |
| LReachDirt01 | 6 | 3.7 | 13.9 | 101 | 0.212 |
| LFallForestDirt01 | 6 | 3.7 | 13.7 | 95 | 0.182 |
| LRocks01 | 24 | 3.7 | 9.2 | 75 | 0.041 |
| LPineForest02 | 10 | 3.7 | 11.0 | 68 | 0.073 |
| LRiverMud01 | 19 | 5.5 | 12.8 | 59 | 0.038 |
| LSnow02 | 18 | 3.7 | 6.2 | 48 | 0.036 |
| LTundraRocks01NoRocks | 7 | 3.7 | 12.8 | 79 | 0.069 |
| LRiverbedEdge01 | 15 | 5.5 | 12.8 | 80 | 0.032 |
| LReachGrass01 | 6 | 3.7 | 9.2 | 51 | 0.072 |
| LFallForestGrass01NoFern | 6 | 3.7 | 9.2 | 40 | 0.070 |
| LFieldGrass01NoGrass | 6 | 3.7 | 13.7 | 55 | 0.069 |
| LFrozenMarshDirtSlopes01 | 4 | 5.5 | 13.7 | 48 | 0.102 |

(41 further textures in `results.json`; all medians 1.8-7.3 m.)

Patch areas (connected vertices of the same dominant texture; 4-neighbour):

| texture | samples | patch area median m2 | p90 m2 | largest m2 |
|---|---|---|---|---|
| noBTXT | 25 | 7 | 77 | 11025 |
| LRocks01 | 24 | 10 | 74 | 7632 |
| LRocks01NoRocks | 21 | 13 | 151 | 34711 |
| LDirtPath01 | 20 | 11 | 70 | 784 |
| LDirt02 | 19 | 7 | 46 | 3034 |
| LRiverBottom01 | 19 | 8 | 50 | 4822 |
| LRiverMud01 | 19 | 10 | 94 | 3915 |
| LSnow01 | 18 | 7 | 85 | 74416 |
| LSnow02 | 18 | 10 | 33 | 2254 |
| LSnowRocks01 | 17 | 17 | 213 | 7130 |
| LGrassSnow01 | 15 | 7 | 27 | 265 |
| LRiverbedEdge01 | 15 | 10 | 131 | 3402 |
| LRiverBottom01NoGrass | 13 | 10 | 90 | 3138 |
| LDirtSnowPath01 | 12 | 3 | 20 | 234 |

Reading it:

1. The dominant texture changes every 5-9 m along any line in the wilderness (11-18 changes per 100 m). A run of the same dominant texture is 3.7-5.5 m at the median and 9-22 m at the 90th percentile; a few run 100-214 m (snow fields, `LRocks01NoRocks`, Reach and fall-forest dirt).
2. Patches have a median area of 7-17 m2 and a 90th percentile of 27-213 m2. The few giant patches are single snow fields (`LSnow01` 74,416 m2) or paint-over areas.
3. Each vertex mixes 1.3-1.6 textures on average, and the dominant one flips every 5-9 m: Skyrim avoids flat swathes by small patches of many textures, not by large ones.
4. This agrees with the repo's own check (texcheck: texture p90 2.6-10.7 m, p99 7.5-33.7 m).
5. A "NoGrass" or "NoRocks" twin of a texture is the same picture; the plain and the twin sit next to each other in the same area. `LFieldGrass01NoGrass` is 0.069 of the wilderness (mean share in the samples that have it) and `LFieldGrass01` 0.052; `LRocks01NoRocks` 0.115 and `LRocks01` 0.041. Both appear in the same wilderness in similar shares, so the grass breaks up without the look changing.

## 9. Pictures

Top-down strips of the game's blend were drawn from the game's own textures; they are game art, so they are not committed (scripts `scripts/` of the study re-draw them on a machine that holds the game). The plots below are committed. Strips of the game's blend (each metre of the road laid out straight; the land texture is the game's diffuse texture drawn at the repo's 6 repeats per cell edge, as `texcheck.py` does; the road surface is `Road01.dds`; this is a look at the blend, not a screenshot: textures are shrunk to 256 pixels and read pixel by pixel, so fine detail is lost; for the paths, ignore the words "road mesh" in the title).









## 10. Rules a road painter and scatterer can implement

Each is "Skyrim does X at Y m", measured above. Distances from the centre line unless it says "from the edge" (surface edge: 3.45 m from the centre of a standard 6.9 m piece).

**The mesh**

1. Build the road from a chain of 6.9 m wide body pieces (10-25 m long) with scale 0.90-1.10, then add small, medium and large chunk pieces on top: 7-17 chunks (median 12) and 4-10 body pieces per 100 m on a plain road, 2-7 chunks per 100 m on a snow road.
2. Put each chunk's centre 0.5-2.2 m from the centre line (median), with any heading (uniform over 360 degrees), tilted to the land (5 degrees median, 17-19 at the 90th percentile), so that 20-27% of the piece area overlaps another piece.
3. The width must not be constant. Skyrim's surface is 4.9-6.1 m wide on average, with its 10th percentile at 2.8-5.0 m and its 90th at 6.8-7.0 m; its spread is 0.9-1.6 m and the width moves over 5-14 m in any 100 m.
4. Lift the surface 10-24 cm on average over the land and let it wander (spread 6-33 cm). Give each piece a skirt of the region's dirt twice its area, whose rim sinks 53-114 cm below the land: the skirt, not a vertex fade, makes the hand-over.

**The paint across a mesh road**

5. Under the road the ground is the region's own dirt, not a road texture: default dirt 0.48-0.89 plus `LDirt02` (0.02-0.52) on plain roads; `LFallForestDirt01` in the Rift; `LReachDirt01` in the Reach; `LSnow01` on snow.
6. Dirt weight 0.98 from the centre to 2 m, 0.96 at 2-3 m, 0.89 at 3-4 m, 0.76 at 4-5 m, 0.54 at 5-6 m, 0.35 at 6-7 m, 0.25 at 7-8 m. (The ramp is 4 m wide: from the surface rim, 3.5 m from the centre, to 4 m outside it.)
7. Make the paint edge ragged: its 50% point wanders 1.2-2.4 m (sd) either side of 5.8 m from the centre, with a repeat length of 3-7 m, so that at 5 m from the centre the road is dirt for 52-92% of its length and flips in and out 4-16 times per 100 m.
8. Do not fade to nothing: beyond 8 m the dirt family stays at a mean of 0.20-0.26 (single roads 0.04-0.52), the wilderness's own share.
9. On snow roads let the snow fade slowly: 0.95-1.0 on the surface, 0.82-0.88 at 2-3 m outside the edge, 0.42-0.75 at 6-12 m.
10. Do not darken the road with vertex colour: brightness 251 on the road against 247 at 8-12 m.

**Grass and plants across the width**

11. Grass: none on the surface. Grass-bearing weight 0.02 out to 3 m, 0.12 at 4-5 m, 0.22 at 5-6 m, 0.32 at 6-7 m, full 0.37 at 7-10 m. Let the fringe overshoot: 1.4 times the open-ground grass index at 4-6 m outside the edge.
12. Plants, per 100 m2 outside the edge: shrubs and ferns 2.8 at 0-1 m, 2.2 at 1-2 m, 1.2 at 2-3 m, 0.9 at 3-5 m, 0.7 at 5-8 m, 0.6 at 8-12 m, 0.4 at 12-20 m (background 0.22). Flowers and herbs 1.6, 1.0, 0.5, 0.3, 0.2, 0.15, 0.11 (background 0.08).
13. Trees: none on the road (0.1 per 100 m of road); 0.1 per 100 m2 at 0-1 m (half the background), reach the background (0.2-0.3) at 2-3 m, peak at 5-8 m (0.55, 2.5x), then 0.3-0.5.
14. A road is lined with shrubs and flowers and keeps its trees back by 3-5 m. Allow 3.6 shrubs and 1.2 flowers per 100 m of road within the surface footprint at 1.5-3.5 m from the centre (Skyrim does this; our rule 59 says not).

**Rocks and other dressing**

15. Rock piles: 0.34 per 100 m2 at 0-1 m, 0.65 at 1-2 m, 0.27 at 2-3 m, 0.18 at 3-5 m, 0.17 at 5-8 m, 0.10 at 8-12 m (background 0.07). About 5.8 per 100 m of road within 8 m. Use `RockPileS01-S04` first.
16. Boulders: 0.18 at 1-2 m, 0.34 at 2-3 m, 0.28 at 3-5 m, 0.25 at 5-8 m (background 0.09); 5.2 per 100 m within 8 m.
17. Walls on 11 of 16 roads: 0.27, 0.61, 0.14 per 100 m2 at 0-3 m, 0.02 after 3 m, with end pieces (42-52x). Signposts: 0.23, 0.24, 0.07 per 100 m2 at 0-3 m, 1.6 per 100 m. Cairns: 0.12 per 100 m2 at 2-3 m. Fences: 0.14 at 0-1 m, 2.9 per 100 m.
18. Left and right balanced: neither side more than 1.35x the other for any of shrubs, flowers, rock piles, boulders, trees, walls.
19. Do not scatter gravel, pebbles, ruts or decals: Skyrim has none. The wear is `Road01.dds` plus chunks.

**Breaking up along the road**

20. Hold one texture along the road itself (0-4 changes per 100 m); change the dominant texture every 3-11 m at 2 m outside the edge, and every 3-8 m from 5 m outside, as in the wilderness (13-31 changes per 100 m).
21. A vertex carries 1.3-1.6 textures; give 41% of the quadrants in road cells 6 textures (22% elsewhere).
22. Wilderness: 11-18 texture changes per 100 m along any line; a run of one texture is 3.7-5.5 m median, 9-22 m at the 90th percentile; patches are 7-17 m2 median; keep twins of a texture, with and without grass or rocks, in similar shares.

**Painted paths (no mesh)**

23. A path is 2.9-4.5 m wide: weight 0.98 for the first metre, 0.81 at 1-2 m, 0.44 at 2-3 m, 0.29 at 3-4 m; the whole ramp is one vertex spacing (1.4-1.6 m from 80% to 20%).
24. The path edge wobbles by 0.6-0.9 m (sd) with a 2-3 m correlation distance. One texture (`LDirtPath01`) the whole way.
25. No cleared grass margin and no crowded verge beside a path: grass-bearing weight 0.30 right at the painted edge, grass index 25-27; the shrub species listed in section 7 are 2-11x background within 8 m, trees 2-4x.
26. Leave vertex colour alone along paths too: it is the area's own, whatever the path.


## 11. What is not measured here

- The engine's rule that turns texture weight into grass tufts (the weight at which grass stops, per-tuft placement). The tables above give the weights and which textures list which grass.
- Tropical Skyrim's and the mods' changes to the landscape textures: not applied.
- The Update.esm's placements: only its LTEX, GRAS, LAND and base records were merged (its REFR overrides were not).
- Region records (REGN grass lists, object lists): not read; the texture-driven grass is what the road tables show.

Covered: Tamriel LAND, all 5,498 road meshes, 24,911 base records, 693,333 placed objects; Skyrim.esm, Update.esm, Meshes0/1.bsa, Textures0-8.bsa · Skipped: other worldspaces (their roads are the same pieces); interiors.

## 12. How the pieces are chained (measured 2026-12-19, #131 roads)


Units: 70 game units = 1 m (tools/game_units.py:17). Every number measured 2026-12-19 from the files on this machine:
`Skyrim.esm` + `Update.esm` (Update overrides refs by id), `King of the Murkmire.esp` (all in /home/ubuntu/games/skyrimse/Data),
meshes through `tools/places/assets` (resolver + nifdump), Skyrim meshes as resolved by the NewWorld profile (USSEP's
`Unofficial Skyrim Special Edition Patch.bsa` supplies most road NIFs; Meshes1.bsa the rest). Repo docs read first: docs/research/skyrim/roads.md
(sizes, chunks, lift, width, paint: not repeated), docs/design/road-edges.md. The one doc to edit: docs/research/skyrim/roads.md (add this as its
section on laying) or the road design doc that consumes it; no new file.
Scripts and tables: ~/.argonia/scratch/roads/measure/ (ext.py, ext2.py, lib.py, pairs2.py, pairs3.py, slope.py, turn3.py, way3.py, k*.py).

Method notes (all measured here): REFR rotation convention chosen by minimum height spread of the surface over the land among 296 sloped
straights: matrix = Ry(-ry) Rx(-rx) Rz(-rz) (heading first, then X, then Y, all angles negated); median spread 27 units (0.4 m), the
textbook order Rz Ry Rx gave 69. Land from every Tamriel LAND VHGT (Skyrim + Update), bilinear. Body refs in Tamriel (world 0x3C), not
deleted or initially disabled, signs excluded: 1,672 (matches roads.md). Road refs carry no flags (6,095 body+chunk refs all 0x0).

### A. SKYRIM BODY PIECES

### A1. Base records and meshes (Skyrim.esm STAT, model under Meshes\Landscape\Roads\)
Plain-dirt EDIDs; each has Snow (flag 0x10800), FallForestDirt01, ReachDirt01, CaveDirt, ice variants sharing the same NIF with other textures.

| EDID (plain) | model | surface across x along (m) | origin-to-end along y (m) | surface z (m) | placed in Tamriel |
|---|---|---|---|---|---|
| RoadStraight01 | RoadStraight01.nif | 6.9 x 10.3 | -5.1..+5.2 | 0.02..0.22 | 459 |
| RoadStraight01End | RoadStraight01End.nif | 6.9 x 7.2 | -4.4..+2.8 | 0.04..0.23 | 74 |
| RoadStraight02 | RoadStraight02.nif | 6.9 x 17.6 | -8.8..+8.8 | -0.59..-0.36 (origin sits 0.8 m above land) | 218 |
| RoadStraightLong01 / 02 | RoadStraightLong01/02.nif (identical size) | 6.9 x 24.9 | -12.4..+12.5 | -0.05..0.18 | 100 / 94 |
| RoadStraight02Down01 | RoadStraight02Down01.nif | 6.9 x 17.2 | -8.8..+8.4 | falls 2.5 m (-0.37 to -2.87) | 31 |
| RoadStraightLongRamp01 | ...Ramp01.nif | 6.9 x 24.8 | -12.4..+12.4 | rises 2.06 m (4.75 deg built in) | 65 |
| RoadStraightLongRamp02 | ...Ramp02.nif | 6.9 x 24.5 | -12.4..+12.1 | rises 3.95 m (9.2 deg built in) | 41 |
| RoadCurve90R01 | RoadCurve90R01.nif | 8.1 x 10.7 | -5.3..+5.3 (x -4.1..+4.0) | -0.05..0.14 | 114 |
| RoadCurveLong45R01 | RoadCurveLong45R01.nif | 13.8 x 23.4 | -12.9..+10.5 (x -7.5..+6.3) | -0.05..0.17 | 203 |
| RoadSCurveR01 | RoadSCurveR01.nif | 9.6 x 28.3 | -14.1..+14.2 | -0.05..0.20 | 90 |
| RoadSCurveRamp01 | RoadSCurveRamp01.nif | 10.6 x 28.0 | -12.2..+15.8 | rises 2.1 m | 62 |
| RoadStrToCurveRampL01 / R01 | RoadStrToCurveRampL01/R01.nif | 7.4 x 24.7 | -13.0..+11.7 | -0.85..1.23 | 27 / 13 |
| RoadCurveLong45L/RRamp01, 02 | RoadCurveLong45LRamp01/02, RRamp01/02.nif | 13.8 x 23.4 | | falls 1.6 m (01) / 4.4 m (02) | 18+17+6+12 |
| Road3way01 | Road3way01.nif | 11.6 x 10.3 (x -3.6..+8.0) | -5.1..+5.2 | 0.02..0.22 | 28 |
| RoadChunkS/M/L 01-04 (not body) | RoadChunk*.nif | see roads.md | | | 3,826 |

Each NIF = 2 shapes: `:0` the road surface (Road01.dds) and `:2` the skirt (Dirt02.dds, rim down to -0.53..-1.14 m; ramps -2.2..-5.2 m).
Pieces are centred on their origin along y (straights: symmetric +-L/2 to within 0.1 m); across x the surface centre is at -0.17 m.
Only R (right) curves exist; the L curve of a bend is the same R mesh laid reversed (all measured exits are on the +x side of the piece,
see A4). L-named meshes exist only as ramps (LRamp, StrToCurveRampL).

### A2. Spacing of consecutive straight bodies (direct neighbours only: nearest piece ahead along the axis, lateral offset < 5 m; n = 573 pairs)
Gap = centre-to-centre distance along the piece axis minus the mean of the two lengths (negative = overlap).

| quantity | value |
|---|---|
| gap, median | +0.17 m (mean +0.50) |
| gap, p5 / p25 / p75 / p95 | -2.02 / -0.54 / +1.30 / +4.38 m |
| share overlapping > 0.1 m / abutting +-0.1 m / gapped > 0.1 m | 42% / 6% / 52% |
| lateral offset of next origin in this piece's frame, median / p75 / p95 | 0.89 / 1.57 / 3.04 m |
| heading change between neighbouring straights: median / p25-p75 / p95 | 5.4 / 1.6-10.0 / 18.3 deg (21% under 1 deg) |
| vertical mismatch between the two facing ends (957 pairs): median / p90 / p99 | 0.12 / 0.52 / 1.41 m; 57% under 0.15 m |
| pitch difference between neighbouring plain pieces: median / p90 | 2.9 / 8.4 deg |
| per-type-pair median gap (n>=8) | 01-01 +0.37 (151) · 01-02 +0.57 · 02-01 -0.08 · 02-02 +0.41 · 02-Long01 -0.44 · Long01-Long01 -0.15 · 01-RampLong01 -0.35 |
Rule: **Skyrim sets the centre spacing to the average piece length (median gap 0.17 m), tolerating -2..+4 m, and does not butt exactly; the
ragged mesh ends and the skirt (longer than the surface by 2 m each end, roads.md) hide the slack. Heading steps 5 deg median, never a clean
grid; lateral origin wobble ~0.9 m.**

### A3. Pitch follows the ground 1:1 (per piece, 1,500 straights)
Pitch = tilt of the piece's long axis (from REFR rotation); ground slope = land height at +-L/2 along that axis.

| piece | n | corr | fit pitch = a*ground + b | median abs(pitch - ground) | ground slope p5..p95 (deg) | surface above land at centre, median (p10-p90) m |
|---|---|---|---|---|---|---|
| Straight01 | 459 | 0.92 | 0.88 g + 0.43 | 0.9 deg | -17..+22 | 0.30 (0.10-0.71) |
| Straight01End | 74 | 0.98 | 0.97 g - 1.15 | 1.6 | -19..+16 | 0.24 |
| Straight02 | 218 | 0.99 | 1.01 g + 0.20 | 0.7 | -17..+18 | 0.34 (0.14-0.69) |
| StraightLong01 | 100 | 0.99 | 1.00 g + 0.02 | 0.5 | -20..+9 | 0.34 (0.21-0.87) |
| StraightLong02 | 94 | 0.94 | 0.97 g + 0.33 | 0.4 | -13..+12 | 0.36 (0.10-0.81) |
| Straight02Down01 | 31 | 0.93 | 0.98 g + 6.84 | 7.2 | -22..+5 | |
| StraightLongRamp01 | 65 | 0.99 | 1.05 g - 4.70 | 4.3 | -7..+21 | 0.50 (0.19-1.04) |
| StraightLongRamp02 | 41 | 0.99 | 1.04 g - 9.24 | 8.5 | +4..+26 | 0.63 (0.13-1.00) |
| Curve90R01 / CurveLong45R01 / SCurveR01 | 114/203/90 | | | | | 0.29 / 0.35 / 0.37 |
Cross slope: piece roll vs land cross-slope corr 0.43-0.83 (median |roll| 0.1-1.2 deg): roll follows loosely, heading/pitch strictly.
Rule: **each straight is pitched to the land slope along its own axis (fit slope 0.88-1.05, offset 0-0.4 deg), rolled loosely (<=1.2 deg median),
and sits so its surface centre is 0.3-0.36 m above the land (0.5-0.63 for ramps). A ramp is pitched to (land slope - its built-in 4.7 / 9.2 deg),
Down01 to (land slope + 6.8 deg).**

### A4. Which curve piece for which turn (exit-side nearest straight, local x > 4 m; entry = local -y end)
| piece | n | heading change entry->exit straight: median / p25 / p75 | exit neighbour centre in piece frame | entry neighbour centre |
|---|---|---|---|---|
| Curve90R01 | 65 | -38.3 / -51.7 / -25.0 deg (hist peak -50..-30 deg; 6 of 65 near +-90) | (+8.8, +10.2) m | (-1.2, -12.4) m |
| CurveLong45R01 | 113 | -41.7 / -48.2 / -36.8 deg | (+10.8, +16.1) m | (-4.7, -21.4) m |
| CurveLong45RRamp02 | 9 | -42.9 | (+10.6, +15.1) | (-4.5, -20.5) |
| CurveLong45LRamp01 | 10 | +44.9 | (-11.9, +18.2) | (+5.2, -24.8) |
| SCurveR01 | | exit parallel (neighbour heading diff 5-12 deg), shifted sideways | | |
Chains in Falkreath use curve pieces back to back: 7 CurveLong45R01 and 3 Curve90R01 in one 33-piece chain with 24-85 deg heading steps between neighbours.
Rule: **the name "90" is not the turn. Both Curve90R01 (10.7 m) and CurveLong45R01 (23.4 m) turn the road about 40 deg (measured exit-straight
heading -38 and -42 deg median); Curve90 is the tight one (8.1 x 10.7 m, exit 9 m right, 10 m ahead) and Long45 the wide one (exit 11 m right, 16 m ahead).
A 90 deg corner is two or three of them in a row; turns of any angle are made by choosing a curve, then letting the following straights wobble 5 deg.**
(Not measured: curve piece ports from mesh tangents; UV is planar, not along the road, so the centre-line tangent could not be read from it.)

### A5. 3-way junction (Road3way01, 28 placed; 8 have all three arms found, 10 have only the through-road)
- Mesh: through-road along local y (-5.1..+5.2 m), branch toward local +x ending at x = +8.0 m; origin = the point on the through-road where the branch
  leaves (the through road is centred x ~ -0.2 m, branch y ~ 0 m).
- Placed neighbours (nearest piece on each arm; gap measured from the mesh end of the arm, negative = overlap):

| arm | n | gap from arm end: median / p25-p75 | lateral centre offset median | heading diff to arm axis |
|---|---|---|---|---|
| -y (through, behind) | 30 | +1.19 / -0.04..+8.0 m | -1.56 m | 5 deg |
| +y (through, ahead) | 29 | +1.47 / -0.09..+8.7 | +0.08 | 10 deg |
| +x (branch) | 14 | +0.86 / +0.07..+8.7 | +0.10 | 82 deg (perpendicular) |
Arm neighbours are Straight01 (8,8,7), Straight02, CurveLong45R (6 behind, 4 ahead). Arms found: both through sides 10, all three 8, one side 5, none 2.
Rule: **put the Road3way01 origin on the through-road centre-line where the side road leaves; the through-road continues with ordinary bodies at
the mesh's +-5.2 m ends (gap about 0-1.5 m), the side road starts at 8.0 m along the branch, perpendicular within 8 deg. The junction mesh is the same
10.3 m long as Straight01, so it swaps in for a straight.**

### A6. Ramps: no slope threshold; they are chosen for roughly 8-25% of steep placements
Share of straight-family placements (plain 01/02/Long/End vs ramp pieces) by |land slope along the axis|:

| |slope| bin deg | total | plain | Ramp01 | Ramp02 | Down01 |
|---|---|---|---|---|---|
| 0-2 | 261 | 98% | 1% | 0% | 2 |
| 2-4 | 145 | 95% | 2% | 1% | 3 |
| 4-6 | 145 | 86% | 12% | 1% | 2 |
| 6-8 | 116 | 84% | 8% | 3% | 6 |
| 8-10 | 93 | 74% | 15% | 8% | 3 |
| 10-12 | 81 | 86% | 2% | 7% | 3 |
| 12-15 | 65 | 77% | 8% | 9% | 4 |
| 15-20 | 87 | 75% | 8% | 11% | 5 |
| 20-60 | 89 | 84% | 7% | 6% | 3 |
Median |slope| under pieces: plain 4.0-5.6 deg, Ramp01 8.4, Ramp02 12.8, Down01 9.4. Plain pieces are still pitched up to 20-35 deg on the steepest ground.
Rule: **Skyrim has no slope cut-off. Plain pieces are pitched to any slope; Ramp01 (4.75 deg built in) is used mostly on 4-10 deg, Ramp02 (9.2 deg) on 8-20 deg,
~16% of placements above 4 deg.**

### A7. Scale
Of 1,672 body refs: scale exactly 1.00: 1,596 (95.5%); 97% within 0.95-1.05; range 0.80-1.09. (Scale is not a width control.)

### A8. LOD
- No road base has the STAT "Has Distant LOD" flag (0x8000): 142 road STAT bases, 0 with it (all STAT bases: 814 of 9,908 have it). Flags are 0x0 (98 bases) or 0x10800 (44 snow/ice variants).
- No LOD model exists: Meshes\Landscape\Roads in all archives holds the 28 body/chunk NIFs and nothing named lod; no road ref has the Visible-When-Distant flag
  (6,095 refs, all flags 0x0; for comparison 11,776 of 388,459 STAT refs have it).
Rule: **road meshes have no distant LOD at all; the far view of a road is only the terrain texture (roads.md).**

### A9. Three real roads (largest chain in each region; same measurements, piece by piece)
Columns: centre distance from previous (m), gap (m), heading change (deg, axis mod 180), piece pitch (deg), land slope along (deg). Full lists in ex.py output.
- Whiterun-Riverwood (cells 4..10 x -18..-4), chain of 11: Curve90R01, SCurveRamp01, StraightLongRamp01, Road3way01, Straight01, SCurveR01, Straight01, CurveLong45R01, Straight01.
  gaps -0.82, +2.30, -0.44, -1.32, +0.91, +1.19, +1.11, -2.07 m.
- Falkreath (cells -4..8 x -26..-18), chain of 33 (path of 14): CurveLong45R x7, Ramp02 x5, Straight01 x4, SCurveR x3, Curve90R x3, 3way x2. Gaps -5.9..+0.7 m (curves overlap more: -3 to -8 m), headings +-24..+85 deg.
- Hjaalmarch marsh (cells -22..-8 x 8..16), chain of 13: Straight02 x6, StraightLong02 x2, CurveLong45R x2, 3way, Straight01, SCurveR. Gaps -2.6..+4.1 m, pitch follows land (-11.1 vs -12.0; 22.3 vs 23.8 deg), no ramps used on a 22 deg stretch.
Curve pieces show gaps of -3 to -8 m against their neighbours in the chain lists (gap measured with the bounding length).

### B. KING OF THE MURKMIRE BOARDWALKS (King of the Murkmire.esp; mod meshes in ~/.argonia/stack/MO2/mods/king-of-the-murkmire/meshes/argonia/)

Plugin ids: STAT bases below; 449 placed refs (not deleted/disabled): 224 in worldspace `ArgoniaWorld` (default water 0.0 units, land -2048), 225 in interior cells.
Mesh dimensions from the NIF vertices (all shapes, with their transforms) - deck = the top flat-up-facing level holding >=25% of the largest flat area.
Mesh origin is NOT the piece centre for walkways (it is for dock modules).

### B1. Bases, models and sizes
| EDID | model (meshes\argonia\...) | bbox (m) x,y,z | deck top above origin | deck size m | refs |
|---|---|---|---|---|---|
| MurkmireWalkwayLong01 (+Cypress) | blackwood\walkway01.nif | 5.3 x 19.0 x 7.4 (x 154..524, y -542..787 u) | 0.91 m (z 64 u) | 4.79 x 18.26 (deck width 4.6 m) | 15 (+1) |
| MurkmireWalkwayShort01 | walkway02.nif | 6.2 x 11.9 x 7.3 | 0.91 | 5.74 x 11.38 (side stub: widens to 5.7 m) | 11 |
| MurkmireWalkwayCurved01 / 02 | walkway03 / 04.nif | 20.5 x 13.5 / 27.5 x 12.8 | 0.91 | 19.2 x 11.3 / 23.2 x 12.0 | 0 / 2 |
| MurkmireWalkwayShort02 | walkway05.nif | 5.3 x 16.4 x 7.3 | 0.91 | 5.34 x 15.37 | 4 |
| MurkmireWalkwayShort03 (+Cypress) | walkway06.nif | 6.2 x 9.6 x 7.1 | 0.91 | 5.67 x 9.09 | 1 (+1) |
| MurkmireWalkwayLong02 | walkway07.nif | 19.8 x 10.4 x 5.5 | 3.66 m (z 256 u): raised deck | 17.5 x 5.5 | 0 |
| MurkmireWalkwayStairs01 | walkwaystairs.nif (shape RTCanalsStairs01: a Riften canal stair) | 3.05 x 11.9 x 12.8 | treads rise 90 -> 514 u (1.3 -> 7.3 m) over 10 m at 33 deg | width 3.0 | 9 |
| MurkmirePlatform2way01..04, 3way01, 4way01, Cor | blackwood\dockscentre, dockscentrealt, dockscentrenopost, dockscentresmall, docks3way, docks4way, dockscorner.nif | 3.66 x 3.7 x 9.2 (nopost 7.6) | 0.23 m (z 16 u) | 256 u = 3.66 m square (centresmall 1.83 x 3.7) | 18 nopost, 7 small, 5 4way, 2 cor, 1 centre |
| MurkmirePlatformEnd01 / End02 | docksend / docksendnopost.nif | 2.5 x 3.7 x 9.2 / 7.6 | 0.23 | 2.52 x 3.7 | 55 / 75 |
| MurkmirePlatformPillar01 / 02 | dockspilings / dockspilingsdamage.nif | 0.74 x 0.75 x 8.3 / 0.39 x 0.39 x 8.4 | top 4.1 m above origin, bottom 4.1 m below | | 154 / 1 |
| MudHutWalkway01 / 02 / 03 | mudhuts\Tamu_WoodDock01 / 02 / Short01.nif | 3.66 x 1.83 x 2.0 (short 1.94 x 1.83) | 1.43 m (z 100 u) at scale 1 | deck 1.74 m wide, 3.66 long (short 1.66) | 25 / 21 / 34 |
| MudHutWalkway04 | mudhuts\WoodDockBroken01.nif | 4.8 x 11.8 x 7.8 | | 4.25 x 4.0 | 3 |
| CypressStockadeBridgeA01..A04 | stockades\stockadebridge short01 / long01 / extralong01 / extraextralong01.nif | 4.9 / 7.7 / 10.4 / 15.8 m long x 2.22 wide x 0.41-0.97 high | deck ~0.1-0.2 m above origin | 2.2 m wide | 0 placed in any plugin (checked: 0 refs in King of the Murkmire.esp) |
Docks modules carry their pilings in the mesh: z -514..+130 u (7.3 m below deck top, 1.6 m of posts above; "nopost" variants stop at +17 u = 0.24 m).
Walkways carry supports to -5.6 m below the origin and rails to +1.8 m. Stockade bridges are a 2.2 m wide plank span, 0.4-1.0 m thick: no pilings.
Base fields: all STAT, no Has-Distant-LOD flag on the Murkmire pieces (flags 0x0), the tamu docks 01-03 carry 0x8000.

### B2. Dock modules lie on a 256-unit (3.657 m) grid
Nearest-neighbour centre distance among 164 dock modules (159 with a neighbour): median 3.657 m; histogram (0.25 m bins from 3.0): [2, 9, 95, 8, 15 ...]; 111 are exactly one module apart:
|dx| 3.63 m, |dy| 0 in the module's frame, |dz| 0.00 (max 0.05 m), headings 0 or 180 deg (neighbouring ends face each other), 90 deg for corners (5+5 pairs).
Deck-to-deck contact (sampled deck points, ends of modules): Platform nopost 53% of ends touch another piece, dockscentresmall 79%, docksend 49%, 4way 30%; when they touch the gap is 0.18-0.30 m and the height mismatch 0.02-0.04 m.
Rule: **dock modules are 256 u squares set centre to centre at exactly 256 u, same height (mismatch < 0.05 m), end pieces (docksend) at the open ends, rotation in 90 deg steps.**

### B3. Walkways (Long01 / Short01 / Short02 / Short03 / Curved) meet docks and each other
- Decks of walkways are 4.6 m wide, 0.91 m above the origin: the same height as everything else they meet: connected deck ends differ by 0.03 m (median |dz|) for walkway01, 02, 04, 06.
- Contact gap between deck edges when touching: walkway01 0.18 m (partners: docksend 6, walkway02 5, walkway01 3), walkway02 0.16 m (walkway01 9, walkway05 3), walkway04 0.07 m, walkway06 0.16 m.
- Only 21-50% of walkway ends touch another placed piece (the rest are open ends or end at the shore, ladders or houses).
- Walkway origins are offset from the deck centre (walkway01 deck centre local x +4.6 m, y +1.6 m): the author places by deck ends, not origins: two Long01 in a row have rows like
  (12.1,-14.2) m with 90 deg turn or (18.5, 3.2) at 180 deg, never origin-to-origin multiples of the length.
- Placed heights: walkways are not at one level: deck top above the world default water (0): walkway01 median 1.27 m, walkway02 2.81, walkway05 1.40; deck above the land: 2.1 / 2.4 / 1.6 m (range 0.3-10.7 m above water: runs are raised onto stairs).

### B4. Heights: deck over water and ground (224 exterior refs; water = world default 0 because only 15 cells carry their own XCLW, none with these refs)
| piece | n ext | deck top above water, median [min..max] m | above land, median |
|---|---|---|---|
| docks4way | 5 | 0.21 [0.14, 0.37] | 0.14 |
| dockscentre | 1 | 0.37 | 0.22 |
| dockscentrenopost / small | 13 / 5 | 4.5 [0.28..10.35] / 4.6 | 1.9 / 2.8 |
| docksend | 51 | 4.62 [-4.8..10.8] | 3.96 |
| docksendnopost | 33 | 1.01 [0.09..7.9] | 1.58 |
| walkway01 | 16 | 1.27 [0.26..10.7] | 2.10 |
| walkway02 | 11 | 2.81 [0.27..10.4] | 2.42 |
| tamu_wooddock01 / 02 / short01 | 20 / 19 / 13 | 0.81 [0.28..2.8] / 0.77 / 1.13 | 0.89 / 1.44 / 1.73 |
So the lowest decks (4way hubs, centre modules) sit 0.14-0.37 m above the water plane (the 3.7 m piles stand in water), the mud-hut docks at 0.8-1.1 m, and the long raised
runs rise in 2-4 m steps via stairs to 4-10 m above water; mesh piles are always long enough: docksend's pile bottom (origin - 514 u) is below land in 78% of refs (median 3.6 m below), nopost variants 100% (median 6.0 m below), docks4way 100% (7.4 m below).

### B5. Pilings (dockspilings 154 refs, one piling mesh)
Scales: 1.0 (84), 0.74 (61), 0.59 (4), 0.71 (3), 0.5 (2), 1.3 (1). Only 37 of 155 stand within 12.9 m of a dock module (the rest stand under walkways and mud-hut platforms).
For those 37: position in the nearest module's frame |x| 2.06 m, |y| 2.10 m (i.e. at the corners and ends beyond the 1.83 m half-width), z median -0.46 m below module origin; top of the piling
(origin + 290 u*scale) is 3.46 m above that module's deck on median (p10 -0.08, p90 +8.3 m): pilings carry the higher decks next to it. Bottom of the piling vs land (12 exterior): median 2.91 m below ground (p10 -4.7, p90 -1.3).
Rule: **the piling's bottom is always set 1.3-4.7 m into the ground/bed (never short of it); the same holds for the piles baked into the dock modules. Pilings are added next to modules at corners and where the deck steps up.**

### B6. Stairs connect decks, not ground (9 refs)
- Mesh: low tread at z +90 u (deck is 64 u: the first riser is 0.37 m), top tread 506-514 u: 5.9 m rise over 10 m run (33.4 deg fit z = 0.659 y + 364).
- Of 9 stairs, 7 have a deck piece (walkway01 3, docksendnopost 2, docksend 1, walkway05 1) within 5.7 m at the low end, and 7 at the high end (walkway01 3, dockscentrenopost, docksendnopost, dockscentresmall, docksend).
  Horizontal gap to the nearest deck point: low end 1.31 m median, high end 0.63 m; deck minus tread height: +0.11 m (low), -0.04 m (high): decks and the tread level agree to a few cm.
- Heading steps in the stairs placements: -174, -157, -90, -67, 0, 90, 113 deg .
- Low tread above the land at the stair origin: 1.26, -1.57, 1.32, -0.18, 1.37, -1.77, -0.44, 0.61 m: no rule against the ground; a stair meets a deck at the top, and its foot ends on a deck, a landing or the water edge.
Rule: **a stair joins two DECKS (low end 0.11 m above the lower deck top, high end level with the upper deck), 5.9 m rise in 10 m; the ground is not part of it.**

### B7. Mud-hut docks (Tamu_WoodDock01/02/Short01, 80 refs)
- Scale: 73 at 2.0, 6 at 1.4, 1 at 1.5 (so 7.3 m x 3.5 m at 2.0; short 3.9 m).
- Forward neighbours along the long axis (53): gap median -0.50 m (overlap), p10 -0.77, p90 +4.2; lateral |0.07| m; |dz| 0.00; heading wobble median 9 deg.
- Runs: 4, 4, 3 x10, 2 x6, singles; most piers are 1-4 pieces, deck 0.8-1.7 m above the ground/water.
- Deck above land median 0.89 (01), 1.44 (02), 1.73 (short): sits on posts at the shore.
Rule: **mud-hut docks overlap by 0.5 m end to end at the same height, in runs of at most 4, 7 m a piece at scale 2.**

### B8. Stockade bridges (dimensions only)
No placed refs in any plugin on the machine (King of the Murkmire.esp has bases CypressStockadeBridgeA01..A04 and 0 refs); spans 4.9, 7.7, 10.4, 15.8 m long x 2.2 m wide; so the rule for span vs gap cannot be measured here.
