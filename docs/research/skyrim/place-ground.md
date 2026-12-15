# How Skyrim paints and dresses the ground around camps, farms, villages and in the open

Owner #128 item 25. Skyrim.esm with Update.esm (latest record wins), read straight from the files: 35 samples (16 camps, 7 farms, 7 villages, 5 wild clearings) plus 7 stretches of open ground with no structure in them. Decision 0034: every number here was taken from the records; nothing is guessed. All distances are metres; one terrain vertex is 1.83 m apart, so one vertex cell is 3.35 m2.

## 0. What the plan already says, and the one doc to edit

- [road-edges.md](../../design/road-edges.md) does the same job for roads and streets. Its method is the one used here (extract the land layers and placed refs from the plugin, band them by distance). It says nothing about camps, farms, villages or open ground. This study is the camp, farm, village and open-ground counterpart.
- [nw-02-ground-water-rules.md](../../phases/research/nw-02-ground-water-rules.md) (as built) lists the land textures with their grass lists and the road, water and shore bands. It lists the "NoGrass" textures but never says how a place uses them. This study adds that.
- `tools/newworld/world/groundtex.py` states the engine rule "a quadrant's base texture grows its grass over the whole quadrant, an alpha layer's grass only where the layer weighs enough". I read the records only and ran no trial in the game. The records agree with it: 89% of quadrant bases in Tamriel carry no grass, both within 25 m of a structure and 80 m or more from one (section 4).
- [places-feel-owned.md](places-feel-owned.md) is about banners and rule; it does not touch ground.
- The one doc to edit: `docs/phases/research/nw-02-ground-water-rules.md`, in its ground rules (section 2), with a short pointer to this file once committed as `docs/research/skyrim/skyrim-place-ground.md`. No new rules file.

## 1. Findings first

1. **Skyrim does not clear grass by painting a different, flat ground.** 19 of Skyrim.esm's 68 land textures are no-grass twins (names ending `NoGrass`, `NoRocks`, `NoFern`). Each uses the very same diffuse file as its grassy partner (`LFieldGrass01NoGrass` and `LFieldGrass01` both use `Landscape\FieldGrass01.dds`; same for Tundra01, TundraRocks01, Rocks01, ReachGrass01, PineForest02 and 03, FrozenMarshGrass01, RiverMud01, and the rest). A camp's cleared ground therefore looks like the ground around it. Only the grass is missing. Within 3 m of structures the strongest texture is a twin at 59% of vertices in bandit camps, 77% in Forsworn camps, 50% in army camps, 37% in giant camps, 43% on farms, 20% in villages (table in section 3).
2. **The grass-free apron is narrow.** Pooled over all 35 sites, grass weight is 44% of the open-field value within 3 m of the nearest structure, 66% at 3-6 m, 77% at 6-10 m, 80% at 10-15 m, 85% at 15-20 m, 88% at 20-30 m, 92% at 30-45 m, 97% at 45-60 m, and 98-100% from 60 m. Without Forsworn and army camps the figures are about the same (44, 65, 77, 81, 85, 90, 91, 96, 98). Grass density follows the same ramp (44, 68, 79, 83, 90, 93, 94, 96, 98 %). The exceptions are Forsworn camps (4% of the field value at 3 m, 50% at about 45 m, 87% at 60-90 m) and army camps (the whole site is on grassless ground: 8% everywhere).
3. **The open field is itself mostly grassless.** In open ground with no structure within 60 m and no snow, 39 to 69% of vertices have grass weight under 0.1 in six of seven regions (Whiterun plains 55%, Hjaalmarch 39%, Reach 69%, Eastmarch 60%, Pale 61%, Falkreath 66%; the Rift 92%). Grass is the exception on the ground, so a camp's apron does not stand out from the field: field grass weight is only 0.23 to 0.37.
4. **Skyrim's ground is a fine mosaic, and flat blocks are rare and small.** One texture over a 3x3 vertex block (a flat patch) covers 14 to 19% of vertices in every kind of site except hunter camps (37%, on snow), and 9 to 19% of open ground (the Rift, where most quadrants have no base texture, 42%). Median flat patch: 8 to 10 m2. 90% are under 75 to 150 m2 in sites and 50 to 180 m2 in open ground. 99% of open-ground flat patches are under 211 to 660 m2 (Rift 2,828). The largest single-texture patch in open ground is 662 to 5,049 m2. Camps are no flatter than the field (flat share 0.14-0.19 against 0.17).
5. **Vertices are rarely blends; the mosaic is made of hard-edged spots.** A vertex carries 1.2 to 1.5 textures at 0.1 weight or more. At 81 to 87% of vertices in most kinds the strongest texture is 0.7 or more. Spots of one dominant texture are small: median 7 to 12 m2, about 2 spots per 100 m2, a run of one texture along a row has median 3.7 to 4.9 m and 90th percentile 12 to 17 m (hunter camps on snow 33 m).
6. **Any camp, farm or village ground uses 4 to 5 textures at 5% weight or more** (bandit 4.5, Forsworn 4.3, army 5.0, giant 3.7, farm 4.4, village 5.1). Hunter camps, on snow, use 2.5.
7. **Quadrants next to structures are painted with more layers.** Within 25 m of a door, fence, campfire, building or giant piece a quadrant has 4.2 alpha layers on average and 51% have five. At 80 m or more it is 2.5, and 5 layers is 15%. Layers near structures are smaller (median 42 painted vertices of 289 against 59) and 35% of their painted vertices are fully opaque against 27%. The base is grassless in 89% of quadrants in both cases.
8. **Scatter is denser near structures than in the field.** Rocks and rock piles: 0.6-0.9 per 100 m2 at 3-10 m in bandit, Forsworn, village and giant sites against 0.2 at 30-90 m. Shrubs and ferns: 0.7-1.4 against 0.3-0.4. Flowers, plants and crops 0.2-0.55 against 0.1-0.2. Trees follow the field rate (0.1-0.3) except in wild clearings (0.8 against 0.4). Tables in section 5.
9. **Small clutter stays within 3 m of a structure.** Clutter, food and potion refs (not counted as structures) are 0.1 to 3.5 per 100 m2 in the first 3 m of a site (camps 0.3-3.5, farms and villages 0.1-0.5) and 0.00-0.07 beyond 6 m in every kind but one (hunter camps 0.26 at 10-15 m). Of the placed hay mounds, hay scatter, hay bales, bedrolls and bloody bones, 95 to 100% (bones 63-68%) sit within 8 m of a structure.
10. **No ground decals, mud or puddle meshes are placed.** Across the about 250,000 enabled placed refs of Tamriel whose base is a static, tree, plant, furniture, activator, container, light, misc item, door or similar, the only bases with decal, splat, stain, footprint, trample or puddle in the name are 7 oil-trap puddles. Skyrim's ground dirt comes from texture alone.
11. **Rocks match the ground they sit on.** About 8,100 rock and rock-pile refs use a variant named after a ground texture (`RockPileS01ReachDirt01`, `RockPileM02FallForestDirt01`, `RockPileL01TundraRocks`, `RockPileS01VolcanicDirt01`, `Rock...FieldGrass01Moss`). The 1,596 dirt-cliff, volcanic-plateau and tundra-pond pieces come the same way (`DirtCliffsIsland01PineForest02`, `...FieldGrass01`, `...VolcanicDirt01`) and sit at only 0.0-0.17 per 100 m2 near structures.
12. **Vertex colour is not used to darken under tents or fires.** Mean brightness within 1 m of a fire or tent is 246 (255 is untouched), 247 at 3-5 m and 242-245 beyond. Only Bruca's Leap Redoubt has dark vertices at its fires (129).
13. **The edge between cleared and wild ground is a ramp over about 8 to 15 m, and it is ragged.** Distance from grass weight 0.1 to 0.9 along rays: median 12.5 m bandit, 12 farms, 15 villages, 8 clearings, 36 Forsworn, 38 giant. The radius at which grass weight crosses 0.5 varies by 13 to 31 m (standard deviation) around the site, and the grassless region's outline is 3 to 6 times longer than a circle of the same area.
14. **On open grassless ground Skyrim still places scatter, boulders and rock piles more densely than on grassy ground, trees less.** Per 100 m2 on grassless ground: shrubs 0.09-0.72, boulders 0.08-0.26, rock piles 0.06-0.13, flowers and plants 0.10-0.27, trees 0.05-0.39, logs 0.02-0.14 (the Rift, with 0.04 km2, is lower). Boulders and rock piles are 1 to 4 times denser on grassless than grassy ground in 5 of 7 regions; trees are 2 to 8 times rarer (section 8).

## 2. Method and limits

- Skyrim.esm and Update.esm (1,743 LAND overrides, 15 LTEX, 27 GRAS, refs) read with `tools/navmesh/esm.py`; later record wins; deleted refs removed. Tropical Skyrim and every other mod are not read. Extraction script, analysis scripts and results are in `~/.argonia/scratch/ground-128/places/` (not committed).
- **Layer weights.** Each quadrant has a base texture (BTXT) and alpha layers (ATXT + VTXT) in layer order. Weight of a texture at a vertex is its opacity times the product of (1 - opacity) of every layer above it, as in `tools/newworld/world/edges/measure.py`. A vertex is 1.83 m from the next.
- **Grass-bearing weight G.** The sum of the weights of textures whose LTEX has a GNAM grass list. The records, not a game trial: Skyrim.esm REGN records carry no grass data (types seen: objects 69, weather 55, map 7, land 1, sound 60, none of type grass) so a texture's own GNAM list is the only grass source in the records.
- **Grass density sum.** The same weights times the sum of the GRAS density bytes of the texture (a full `LFieldGrass01` is 40 + 50 = 90).
- **Distance.** From the nearest placed tent, fire, door, building, fence, wall, bench, barrel, crate, sack, hay, woodpile, lamp, cart, giant piece or ruin piece within the site radius of the map marker (45 to 80 m by kind). The 0-3 m band therefore includes the structures themselves.
- **Flat patch.** A vertex whose strongest texture weighs at least 0.9 and whose 3x3 neighbourhood has the same strongest texture at 0.9 or more. Spots finer than one vertex cannot be seen in this data (the engine's texture blend is drawn between vertices; the layer data itself is per vertex).
- Samples were chosen from the 346 map markers of Tamriel. Open ground is 7 boxes of cells (Whiterun plains, Falkreath, Hjaalmarch, Reach, Rift, Eastmarch, Pale) minus every vertex within 60 m of a structure or map marker and minus snow textures (`LSnow01`, `LSnow02`, `LSnowRocks01`, `LSnowCobble01`, `LFrozenMarshIce01`, `LDirtSnowPath01`); 0.04 to 0.5 km2 each.
- Object classes come from the base's editor id and model path (`tools/` regexes in `lib.py`). "building" means Architecture models and shack frames, "ruin piece" Nordic or Dwemer rubble and walls, "giant" the giant camp props.
- No claim here is about how the game draws the ground; every number is from the plugin records.

## 3. Ground texture by distance

**grass-bearing texture weight (0 to 1)** by distance (m) from the nearest tent, fire, building, fence or wall

| kind | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 | >90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bandit camps | 0.08 | 0.12 | 0.20 | 0.23 | 0.23 | 0.27 | 0.24 | 0.25 | 0.28 | 0.30 |
| Forsworn camps | 0.01 | 0.03 | 0.04 | 0.04 | 0.08 | 0.06 | 0.12 | 0.14 | 0.20 | 0.26 |
| Hunter camps | 0.08 | 0.23 | 0.36 | 0.29 | 0.28 | 0.27 | 0.22 | 0.19 | 0.22 | 0.33 |
| Army camps | 0.08 | 0.15 | 0.12 | 0.08 | 0.07 | 0.12 | 0.13 | 0.12 | 0.08 | 0.09 |
| Giant camps | 0.18 | 0.23 | 0.26 | 0.28 | 0.24 | 0.26 | 0.29 | 0.31 | 0.30 | 0.31 |
| Farms | 0.11 | 0.18 | 0.20 | 0.21 | 0.24 | 0.24 | 0.24 | 0.27 | 0.24 | 0.22 |
| Villages | 0.12 | 0.16 | 0.18 | 0.18 | 0.20 | 0.20 | 0.22 | 0.24 | 0.25 | 0.26 |
| Wild clearings | 0.27 | 0.33 | 0.31 | 0.30 | 0.32 | 0.27 | 0.30 | 0.30 | 0.26 | 0.24 |

**grass density sum (GRAS density bytes weighted by texture weight; one full TundraGrass texture = 90)** by distance (m) from the nearest tent, fire, building, fence or wall

| kind | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 | >90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bandit camps | 6.3 | 9.3 | 16.1 | 18.5 | 18.8 | 21.9 | 18.8 | 19.4 | 22.7 | 23.3 |
| Forsworn camps | 1.0 | 3.2 | 4.0 | 3.5 | 6.5 | 5.1 | 7.6 | 9.8 | 13.0 | 16.0 |
| Hunter camps | 6.1 | 15.3 | 20.2 | 17.2 | 18.1 | 19.6 | 15.8 | 12.9 | 15.0 | 23.0 |
| Army camps | 5.0 | 9.9 | 7.6 | 4.5 | 4.8 | 8.5 | 9.2 | 9.4 | 5.6 | 7.0 |
| Giant camps | 11.3 | 14.7 | 18.6 | 21.9 | 18.3 | 19.1 | 20.9 | 19.9 | 19.8 | 21.0 |
| Farms | 8.8 | 15.4 | 16.6 | 17.9 | 19.6 | 19.8 | 19.1 | 20.3 | 18.1 | 17.7 |
| Villages | 8.7 | 12.3 | 13.4 | 13.3 | 15.0 | 15.4 | 16.4 | 17.1 | 18.4 | 19.1 |
| Wild clearings | 18.2 | 23.2 | 21.0 | 22.2 | 24.5 | 20.9 | 23.6 | 22.6 | 19.3 | 17.8 |

![grass weight, grass density, flat patches and textures per vertex by distance](pictures/place-ground/by_distance.png)

**share of vertices whose strongest texture is a NoGrass/NoRocks/NoFern variant** by distance

| kind | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 | >90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bandit camps | 0.59 | 0.57 | 0.52 | 0.53 | 0.51 | 0.49 | 0.48 | 0.50 | 0.42 | 0.39 |
| Forsworn camps | 0.77 | 0.72 | 0.69 | 0.66 | 0.60 | 0.58 | 0.51 | 0.41 | 0.33 | 0.26 |
| Hunter camps | 0.03 | 0.06 | 0.06 | 0.06 | 0.08 | 0.10 | 0.11 | 0.10 | 0.07 | 0.14 |
| Army camps | 0.50 | 0.49 | 0.52 | 0.57 | 0.55 | 0.45 | 0.25 | 0.21 | 0.25 | 0.26 |
| Giant camps | 0.37 | 0.35 | 0.36 | 0.37 | 0.38 | 0.45 | 0.41 | 0.39 | 0.40 | 0.32 |
| Farms | 0.39 | 0.35 | 0.34 | 0.36 | 0.38 | 0.37 | 0.38 | 0.33 | 0.35 | 0.34 |
| Villages | 0.19 | 0.23 | 0.28 | 0.34 | 0.33 | 0.34 | 0.31 | 0.30 | 0.26 | 0.22 |
| Wild clearings | 0.16 | 0.20 | 0.27 | 0.29 | 0.30 | 0.34 | 0.29 | 0.28 | 0.28 | 0.29 |

![share of vertices dominated by a no-grass twin](pictures/place-ground/nograss_share.png)

What the ground is made of within 10 m of structures (share of the weight of the four strongest textures, summed over the samples of a kind):

- Bandit camps: LTundraRocks01NoRocks 30%, LDirt02 12%, LTundra01NoGrass 9%, LPineForest02NoGrass 8%, LFieldGrass01NoGrass 8%, LTundra01 5%, LVolcanicTundraDirt01NoGrass 5%, LRocks01NoRocks 4% (share of the top-4 weights)
- Forsworn camps: LRocks01NoRocks 40%, LReachDirt01 17%, LRiverMud01NoGrass 17%, LReachGrass01NoGrass 11%, LRiverBottom01NoGrass 6%, LDirtPath01 4%, LFieldGrass01NoGrass 2%, DEFAULT0 1% (share of the top-4 weights)
- Hunter camps: LSnow01 40%, LDirt02 19%, LRocks01 11%, LPineForest02 11%, LDirtSnowPath01 10%, LRocks01NoRocks 6%, LPineForest03 2%, LGrassSnow01 1% (share of the top-4 weights)
- Army camps: LRocks01NoRocks 28%, LPineForest01 21%, LTundra01NoGrass 19%, LSnow01 12%, LFieldGrass01NoGrass 8%, LTundraRocks01 5%, LGrassSnow01 4%, DEFAULT0 4% (share of the top-4 weights)
- Giant camps: LTundraRocks01NoRocks 19%, DEFAULT0 15%, LVolcanicTundraDirt01NoGrass 14%, LTundraRocks01 12%, LFieldGrass01NoGrass 9%, LTundra01 8%, none 6%, LVolcanicTundraRocks01 6% (share of the top-4 weights)
- Farms: LTundraRocks01NoRocks 18%, LFieldGrass01NoGrass 17%, LSnow01 14%, LDirt02 9%, none 7%, LDirt01 6%, LFieldGrass01 4%, LTundra01 4% (share of the top-4 weights)
- Villages: LDirt02 24%, LFallForestDirt01 7%, LRiverMud01 6%, none 6%, LFrozenMarshDirtSlopes01 6%, LReachDirt01 6%, LFieldGrass02NoGrass 4%, LVolcanicTundraDirt01NoGrass 4% (share of the top-4 weights)
- Wild clearings: LFallForestDirt01 14%, LSnow01 12%, LTundraRocks01NoRocks 11%, LRiverbedEdge01 10%, LPineForest02 10%, LRiverMud01 9%, LFallForestGrass01NoFern 5%, LFallForestRocks01 4% (share of the top-4 weights)

The twins and their grassy partners are the same picture. A cleared bandit or army camp is `LTundraRocks01NoRocks`, `LTundra01NoGrass`, `LFieldGrass01NoGrass`, `LRocks01NoRocks` with a little `LDirt02` and `LDirtPath01`. A Forsworn camp is `LRocks01NoRocks`, `LReachDirt01`, `LRiverMud01NoGrass`, `LReachGrass01NoGrass`. Villages are `LDirt02`, `LFallForestDirt01`, `LReachDirt01`, `LFrozenMarshDirtSlopes01` and no-grass twins. Hunter camps are on `LSnow01`, `LDirt02`, `LDirtSnowPath01`, `LRocks01`.

## 4. How patchy: spot sizes, flat blocks, blends

Per kind, over the camp disc (site radius + 40 m):

| kind | flat share of disc | flat patch p50 / p90 / max m2 | share of flat area in patches >= 200 m2 | dominant-texture patch p50 / p90 / max m2 | run length of one texture p50 / p90 m | dominant patches per 100 m2 | textures >=5% in the grassless ground | grassless-ground perimeter vs circle |
|---|---|---|---|---|---|---|---|---|
| Bandit camps | 0.17 | 8 / 99 / 1009 | 0.49 | 7 / 74 / 3301 | 4.0 / 14.3 | 1.98 | 4.5 | 5.3 |
| Forsworn camps | 0.14 | 8 / 84 / 750 | 0.53 | 7 / 75 / 3067 | 3.7 / 13.4 | 2.22 | 4.3 | 3.0 |
| Hunter camps | 0.37 | 8 / 115 / 6423 | 0.73 | 7 / 59 / 9168 | 4.6 / 32.7 | 1.46 | 2.5 | 3.6 |
| Army camps | 0.19 | 8 / 147 / 1615 | 0.53 | 8 / 79 / 2979 | 3.7 / 14.6 | 2.04 | 5.0 | 4.0 |
| Giant camps | 0.17 | 8 / 75 / 994 | 0.37 | 12 / 175 / 2920 | 4.9 / 17.1 | 1.70 | 3.7 | 5.4 |
| Farms | 0.15 | 10 / 80 / 1076 | 0.51 | 7 / 75 / 3850 | 3.7 / 12.5 | 2.16 | 4.4 | 6.1 |
| Villages | 0.16 | 9 / 88 / 1307 | 0.49 | 8 / 78 / 4216 | 3.9 / 14.4 | 1.91 | 5.1 | 6.0 |
| Wild clearings | 0.14 | 9 / 110 / 603 | 0.54 | 7 / 67 / 3277 | 3.7 / 12.9 | 2.40 | 4.4 | 4.7 |


**share of vertices in a flat patch (one texture 0.9+ over a 3x3 block)** by distance (m) from the nearest tent, fire, building, fence or wall

| kind | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 | >90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bandit camps | 0.13 | 0.10 | 0.10 | 0.12 | 0.16 | 0.17 | 0.19 | 0.20 | 0.13 | 0.16 |
| Forsworn camps | 0.17 | 0.14 | 0.09 | 0.15 | 0.10 | 0.13 | 0.15 | 0.15 | 0.16 | 0.18 |
| Hunter camps | 0.08 | 0.06 | 0.12 | 0.16 | 0.31 | 0.41 | 0.49 | 0.50 | 0.40 | 0.30 |
| Army camps | 0.03 | 0.04 | 0.16 | 0.25 | 0.23 | 0.23 | 0.21 | 0.17 | 0.25 | 0.27 |
| Giant camps | 0.09 | 0.09 | 0.12 | 0.15 | 0.16 | 0.16 | 0.21 | 0.17 | 0.19 | 0.22 |
| Farms | 0.10 | 0.09 | 0.12 | 0.11 | 0.11 | 0.14 | 0.16 | 0.16 | 0.22 | 0.26 |
| Villages | 0.25 | 0.21 | 0.13 | 0.12 | 0.13 | 0.15 | 0.19 | 0.15 | 0.17 | 0.18 |
| Wild clearings | 0.13 | 0.10 | 0.14 | 0.13 | 0.13 | 0.13 | 0.12 | 0.14 | 0.16 | 0.18 |

**textures at 0.1+ weight per vertex** by distance (m) from the nearest tent, fire, building, fence or wall

| kind | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 | >90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bandit camps | 1.30 | 1.33 | 1.34 | 1.31 | 1.31 | 1.32 | 1.30 | 1.30 | 1.33 | 1.28 |
| Forsworn camps | 1.20 | 1.32 | 1.40 | 1.37 | 1.37 | 1.39 | 1.43 | 1.41 | 1.41 | 1.38 |
| Hunter camps | 1.45 | 1.39 | 1.49 | 1.40 | 1.35 | 1.24 | 1.17 | 1.16 | 1.21 | 1.26 |
| Army camps | 1.42 | 1.55 | 1.45 | 1.29 | 1.34 | 1.33 | 1.38 | 1.47 | 1.31 | 1.29 |
| Giant camps | 1.45 | 1.45 | 1.34 | 1.28 | 1.25 | 1.24 | 1.20 | 1.18 | 1.20 | 1.20 |
| Farms | 1.27 | 1.29 | 1.27 | 1.29 | 1.29 | 1.29 | 1.30 | 1.31 | 1.31 | 1.30 |
| Villages | 1.19 | 1.23 | 1.30 | 1.29 | 1.29 | 1.30 | 1.29 | 1.32 | 1.30 | 1.29 |
| Wild clearings | 1.44 | 1.46 | 1.37 | 1.40 | 1.37 | 1.38 | 1.36 | 1.38 | 1.34 | 1.31 |

**share of vertices whose strongest texture is under 0.7 (a real blend)** by distance (m) from the nearest tent, fire, building, fence or wall

| kind | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 | >90 |
|---|---|---|---|---|---|---|---|---|---|---|
| Bandit camps | 0.14 | 0.15 | 0.15 | 0.14 | 0.14 | 0.15 | 0.14 | 0.13 | 0.15 | 0.13 |
| Forsworn camps | 0.07 | 0.14 | 0.17 | 0.16 | 0.16 | 0.17 | 0.19 | 0.19 | 0.19 | 0.17 |
| Hunter camps | 0.26 | 0.18 | 0.23 | 0.19 | 0.16 | 0.12 | 0.08 | 0.07 | 0.10 | 0.12 |
| Army camps | 0.20 | 0.27 | 0.20 | 0.13 | 0.14 | 0.15 | 0.17 | 0.21 | 0.15 | 0.14 |
| Giant camps | 0.21 | 0.20 | 0.15 | 0.12 | 0.10 | 0.11 | 0.09 | 0.09 | 0.09 | 0.09 |
| Farms | 0.12 | 0.14 | 0.13 | 0.13 | 0.13 | 0.13 | 0.13 | 0.14 | 0.14 | 0.13 |
| Villages | 0.08 | 0.10 | 0.13 | 0.13 | 0.13 | 0.14 | 0.13 | 0.15 | 0.14 | 0.13 |
| Wild clearings | 0.18 | 0.22 | 0.16 | 0.17 | 0.17 | 0.17 | 0.17 | 0.17 | 0.15 | 0.14 |

Layers per quadrant (all of Tamriel, 2,380 quadrants within 25 m of a door, fire, fence, building or giant piece, 20,959 at 80 m or more):

| | within 25 m of a structure | 80 m or more |
|---|---|---|
| alpha layers per quadrant, mean | 4.2 | 2.5 |
| quadrants with 5 alpha layers | 51% | 15% |
| quadrants with no or one layer | 4% | 35% |
| median painted vertices per layer (of 289) | 42 | 59 |
| share of a layer's painted vertices at full opacity | 35% | 27% |
| base texture without grass | 89% | 89% |
| share of alpha layers whose texture carries grass | 28% | 28% |

## 5. What lies on the cleared ground: counts per 100 m2 by distance

Pooled over the samples of each kind. Distance is from the nearest structure, so the 0-3 m column contains the structures themselves. Objects are counted out to the site radius plus 60 m, so the last band (60-90 m) is partly counted. Rows under 0.005 everywhere are left out.

**Bandit camps** (pooled area per band m2: 4079, 5668, 5908, 7038, 7871, 18063, 33778, 42107, 109178, 286339)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.15 | 0.23 | 0.42 | 0.33 | 0.22 | 0.29 | 0.30 | 0.23 | 0.22 |
| shrub_fern | 0.96 | 0.99 | 0.42 | 0.58 | 0.42 | 0.39 | 0.48 | 0.41 | 0.33 |
| flora | 0.64 | 0.60 | 0.22 | 0.30 | 0.22 | 0.13 | 0.14 | 0.14 | 0.12 |
| boulder | 0.59 | 0.46 | 0.24 | 0.48 | 0.16 | 0.26 | 0.18 | 0.16 | 0.12 |
| rockpile | 0.25 | 0.33 | 0.15 | 0.20 | 0.19 | 0.12 | 0.14 | 0.13 | 0.08 |
| log_stump | 0.02 | 0.02 | 0.03 | 0.00 | 0.01 | 0.04 | 0.03 | 0.03 | 0.02 |
| bones_skull | 0.10 | 0.02 | 0.02 | 0.07 | 0.02 | 0.01 | 0.01 | 0.01 | 0.02 |
| dirt_mesh | 0.17 | 0.05 | 0.03 | 0.01 | 0.02 | 0.03 | 0.02 | 0.02 | 0.02 |
| fence | 2.70 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| wall | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| barrel | 0.64 | 0.00 | 0.02 | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| crate | 0.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sack | 0.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| woodpile | 0.27 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 0.66 | 0.03 | 0.02 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
| food_item | 0.78 | 0.02 | 0.07 | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
| hide_rack | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| campfire | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 0.22 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| table_work | 0.12 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| bench_seat | 0.17 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| cart_wagon | 0.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| giant | 0.44 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |
| ruin_piece | 1.64 | 0.05 | 0.10 | 0.14 | 0.03 | 0.01 | 0.00 | 0.00 | 0.04 |
| building | 0.54 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| door | 0.22 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

**Forsworn camps** (pooled area per band m2: 3220, 2939, 3370, 3989, 3979, 9262, 17300, 21493, 55686, 138776)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.03 | 0.10 | 0.12 | 0.13 | 0.20 | 0.18 | 0.17 | 0.19 | 0.18 |
| shrub_fern | 1.21 | 1.02 | 0.65 | 0.73 | 0.53 | 0.68 | 0.37 | 0.46 | 0.24 |
| flora | 0.40 | 0.20 | 0.27 | 0.22 | 0.05 | 0.12 | 0.05 | 0.07 | 0.09 |
| boulder | 0.49 | 0.51 | 0.45 | 0.32 | 0.45 | 0.29 | 0.18 | 0.13 | 0.15 |
| rockpile | 0.31 | 0.44 | 0.15 | 0.23 | 0.20 | 0.12 | 0.10 | 0.06 | 0.06 |
| log_stump | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.01 |
| bones_skull | 0.09 | 0.03 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |
| dirt_mesh | 0.00 | 0.00 | 0.03 | 0.00 | 0.00 | 0.02 | 0.03 | 0.01 | 0.01 |
| fence | 4.82 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.04 | 0.00 | 0.00 |
| barrel | 0.43 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| crate | 0.37 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sack | 0.56 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hay | 0.56 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| woodpile | 0.09 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 1.18 | 0.38 | 0.06 | 0.10 | 0.05 | 0.04 | 0.02 | 0.00 | 0.02 |
| food_item | 0.96 | 0.07 | 0.03 | 0.02 | 0.03 | 0.02 | 0.02 | 0.00 | 0.01 |
| campfire | 0.09 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |
| lamp | 0.37 | 0.00 | 0.00 | 0.00 | 0.05 | 0.01 | 0.01 | 0.00 | 0.01 |
| table_work | 0.06 | 0.00 | 0.00 | 0.00 | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 |
| bench_seat | 0.19 | 0.00 | 0.00 | 0.00 | 0.03 | 0.01 | 0.00 | 0.00 | 0.00 |
| planter_crop | 0.03 | 0.00 | 0.00 | 0.00 | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 |
| ruin_piece | 0.99 | 0.00 | 0.00 | 0.10 | 0.03 | 0.01 | 0.00 | 0.00 | 0.02 |
| building | 0.25 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| door | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |

**Hunter camps** (pooled area per band m2: 772, 950, 1421, 1933, 2080, 5022, 9800, 12636, 33724, 105005)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.39 | 0.42 | 0.21 | 0.21 | 0.24 | 0.30 | 0.36 | 0.33 | 0.26 |
| shrub_fern | 0.52 | 0.53 | 0.84 | 0.67 | 0.43 | 0.16 | 0.17 | 0.21 | 0.22 |
| flora | 0.65 | 0.21 | 0.07 | 0.00 | 0.14 | 0.06 | 0.05 | 0.19 | 0.07 |
| boulder | 0.00 | 0.10 | 0.07 | 0.05 | 0.00 | 0.08 | 0.08 | 0.05 | 0.05 |
| rockpile | 0.00 | 0.00 | 0.07 | 0.05 | 0.00 | 0.00 | 0.09 | 0.16 | 0.07 |
| cairn | 0.00 | 0.00 | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 |
| log_stump | 0.00 | 0.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.06 | 0.04 |
| bones_skull | 0.13 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| dirt_mesh | 0.00 | 0.00 | 0.07 | 0.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
| fence | 3.63 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 |
| wall | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| barrel | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| crate | 0.26 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
| sack | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hay | 0.91 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| woodpile | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 2.33 | 0.00 | 0.07 | 0.26 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| food_item | 2.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
| hide_rack | 1.94 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| campfire | 0.52 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 1.42 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| table_work | 0.52 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| bench_seat | 0.78 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| building | 7.25 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

**Army camps** (pooled area per band m2: 1337, 1588, 1869, 2267, 2461, 5865, 10994, 13856, 36165, 96940)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.30 | 0.57 | 0.64 | 0.44 | 0.16 | 0.41 | 0.29 | 0.48 | 0.26 |
| shrub_fern | 0.75 | 0.13 | 0.48 | 0.00 | 0.08 | 0.31 | 0.43 | 0.37 | 0.11 |
| flora | 0.23 | 0.19 | 0.05 | 0.00 | 0.00 | 0.09 | 0.14 | 0.16 | 0.04 |
| boulder | 0.15 | 0.19 | 0.16 | 0.13 | 0.12 | 0.07 | 0.08 | 0.13 | 0.09 |
| rockpile | 0.07 | 0.38 | 0.11 | 0.05 | 0.08 | 0.05 | 0.09 | 0.10 | 0.07 |
| cairn | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.02 | 0.00 |
| log_stump | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.04 | 0.07 | 0.01 |
| bones_skull | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.13 | 0.00 | 0.04 |
| dirt_mesh | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.03 | 0.00 | 0.00 |
| fence | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 |
| barrel | 0.60 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.00 |
| crate | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sack | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.03 | 0.01 |
| hay | 0.97 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| woodpile | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 2.39 | 0.13 | 0.00 | 0.00 | 0.00 | 0.07 | 0.00 | 0.06 | 0.05 |
| food_item | 0.82 | 0.19 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.01 | 0.03 |
| campfire | 0.23 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 1.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.02 |
| table_work | 1.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| bench_seat | 0.53 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| cart_wagon | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 |
| giant | 0.15 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ruin_piece | 2.24 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

**Giant camps** (pooled area per band m2: 2983, 4842, 5039, 4848, 4852, 10830, 19587, 23720, 60159, 123154)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.13 | 0.12 | 0.14 | 0.17 | 0.17 | 0.27 | 0.22 | 0.31 | 0.20 |
| shrub_fern | 1.48 | 1.40 | 0.73 | 0.39 | 0.37 | 0.72 | 0.49 | 0.53 | 0.25 |
| flora | 0.87 | 0.27 | 0.20 | 0.25 | 0.27 | 0.22 | 0.16 | 0.21 | 0.10 |
| boulder | 1.07 | 0.56 | 0.46 | 0.33 | 0.21 | 0.15 | 0.09 | 0.30 | 0.12 |
| rockpile | 0.97 | 0.47 | 0.32 | 0.33 | 0.08 | 0.12 | 0.12 | 0.12 | 0.07 |
| log_stump | 0.06 | 0.04 | 0.02 | 0.00 | 0.02 | 0.12 | 0.02 | 0.02 | 0.02 |
| bones_skull | 0.57 | 0.23 | 0.04 | 0.00 | 0.00 | 0.02 | 0.01 | 0.00 | 0.01 |
| dirt_mesh | 0.00 | 0.00 | 0.04 | 0.04 | 0.04 | 0.04 | 0.04 | 0.03 | 0.02 |
| decal_mud | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| fence | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| barrel | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sack | 0.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hay | 0.17 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 0.27 | 0.06 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 |
| food_item | 1.24 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hide_rack | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| campfire | 0.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| cart_wagon | 0.07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| giant | 4.19 | 0.00 | 0.02 | 0.06 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |
| ruin_piece | 0.84 | 0.00 | 0.00 | 0.06 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 |
| building | 0.23 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| door | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

**Farms** (pooled area per band m2: 10282, 8215, 9239, 10743, 11124, 24950, 45099, 54692, 137057, 295297)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.05 | 0.12 | 0.11 | 0.14 | 0.20 | 0.20 | 0.14 | 0.14 | 0.07 |
| shrub_fern | 0.98 | 0.69 | 0.81 | 0.58 | 0.50 | 0.50 | 0.43 | 0.45 | 0.25 |
| flora | 0.61 | 0.43 | 0.31 | 0.16 | 0.20 | 0.17 | 0.20 | 0.18 | 0.11 |
| boulder | 0.20 | 0.11 | 0.12 | 0.12 | 0.10 | 0.11 | 0.13 | 0.09 | 0.07 |
| rockpile | 0.12 | 0.26 | 0.13 | 0.11 | 0.07 | 0.08 | 0.07 | 0.08 | 0.06 |
| cairn | 0.00 | 0.00 | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| log_stump | 0.00 | 0.00 | 0.03 | 0.01 | 0.04 | 0.03 | 0.04 | 0.05 | 0.01 |
| bones_skull | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.02 |
| dirt_mesh | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.01 | 0.01 |
| fence | 3.53 | 0.12 | 0.12 | 0.04 | 0.01 | 0.05 | 0.08 | 0.10 | 0.08 |
| wall | 0.04 | 0.01 | 0.02 | 0.00 | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 |
| barrel | 0.53 | 0.00 | 0.00 | 0.00 | 0.01 | 0.02 | 0.03 | 0.04 | 0.02 |
| crate | 0.11 | 0.00 | 0.04 | 0.00 | 0.01 | 0.00 | 0.00 | 0.01 | 0.01 |
| sack | 0.35 | 0.00 | 0.00 | 0.01 | 0.02 | 0.03 | 0.00 | 0.02 | 0.01 |
| hay | 0.87 | 0.00 | 0.00 | 0.07 | 0.04 | 0.00 | 0.04 | 0.01 | 0.01 |
| woodpile | 0.30 | 0.00 | 0.00 | 0.00 | 0.02 | 0.00 | 0.01 | 0.01 | 0.01 |
| clutter_misc | 0.26 | 0.03 | 0.09 | 0.03 | 0.01 | 0.02 | 0.00 | 0.03 | 0.04 |
| food_item | 0.05 | 0.01 | 0.00 | 0.00 | 0.01 | 0.01 | 0.00 | 0.02 | 0.01 |
| campfire | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 0.10 | 0.00 | 0.00 | 0.00 | 0.02 | 0.01 | 0.01 | 0.02 | 0.02 |
| table_work | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 | 0.00 |
| bench_seat | 0.02 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| cart_wagon | 0.12 | 0.01 | 0.00 | 0.00 | 0.01 | 0.04 | 0.01 | 0.01 | 0.00 |
| planter_crop | 1.97 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.04 | 0.09 | 0.03 |
| giant | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 |
| ruin_piece | 0.30 | 0.04 | 0.06 | 0.02 | 0.02 | 0.01 | 0.02 | 0.02 | 0.01 |
| building | 0.88 | 0.04 | 0.08 | 0.04 | 0.00 | 0.03 | 0.09 | 0.08 | 0.07 |
| door | 0.12 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 |

**Villages** (pooled area per band m2: 15254, 15668, 16581, 17307, 16270, 33878, 57036, 66365, 161302, 785252)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.11 | 0.18 | 0.19 | 0.24 | 0.26 | 0.26 | 0.24 | 0.25 | 0.22 |
| shrub_fern | 1.88 | 1.62 | 1.24 | 0.87 | 0.61 | 0.38 | 0.36 | 0.40 | 0.34 |
| flora | 0.95 | 0.67 | 0.43 | 0.26 | 0.24 | 0.24 | 0.20 | 0.16 | 0.16 |
| boulder | 0.54 | 0.54 | 0.44 | 0.31 | 0.35 | 0.27 | 0.18 | 0.15 | 0.15 |
| rockpile | 0.14 | 0.17 | 0.13 | 0.09 | 0.16 | 0.07 | 0.08 | 0.09 | 0.06 |
| cairn | 0.00 | 0.01 | 0.01 | 0.00 | 0.00 | 0.01 | 0.01 | 0.00 | 0.00 |
| log_stump | 0.01 | 0.03 | 0.07 | 0.06 | 0.06 | 0.04 | 0.04 | 0.04 | 0.01 |
| bones_skull | 0.41 | 0.01 | 0.00 | 0.00 | 0.06 | 0.00 | 0.00 | 0.00 | 0.00 |
| dirt_mesh | 0.01 | 0.01 | 0.01 | 0.05 | 0.01 | 0.01 | 0.01 | 0.01 | 0.01 |
| decal_mud | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |
| fence | 1.72 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| wall | 0.58 | 0.01 | 0.03 | 0.04 | 0.02 | 0.05 | 0.03 | 0.01 | 0.00 |
| barrel | 0.39 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| crate | 0.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| sack | 0.02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 |
| hay | 0.20 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 |
| woodpile | 0.52 | 0.01 | 0.02 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 0.46 | 0.08 | 0.01 | 0.00 | 0.01 | 0.00 | 0.01 | 0.01 | 0.01 |
| food_item | 0.20 | 0.03 | 0.00 | 0.00 | 0.01 | 0.00 | 0.01 | 0.00 | 0.00 |
| hide_rack | 0.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| campfire | 0.03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 0.10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| table_work | 0.05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| bench_seat | 0.18 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| cart_wagon | 0.07 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |
| planter_crop | 1.34 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| giant | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| ruin_piece | 0.64 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.01 | 0.01 | 0.01 |
| building | 1.53 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.05 | 0.03 |
| door | 0.24 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 | 0.00 | 0.00 | 0.00 |

**Wild clearings** (pooled area per band m2: 849, 1361, 1993, 3063, 3829, 9988, 20895, 27966, 77062, 286352)

| kind of thing | 0-3 | 3-6 | 6-10 | 10-15 | 15-20 | 20-30 | 30-45 | 45-60 | 60-90 |
|---|---|---|---|---|---|---|---|---|---|
| tree | 0.35 | 0.74 | 0.90 | 0.69 | 0.68 | 0.76 | 0.58 | 0.53 | 0.33 |
| shrub_fern | 0.83 | 1.10 | 1.36 | 1.50 | 0.42 | 0.44 | 0.63 | 0.70 | 0.36 |
| flora | 1.30 | 0.37 | 0.65 | 0.65 | 0.08 | 0.19 | 0.21 | 0.23 | 0.17 |
| boulder | 0.94 | 0.81 | 0.65 | 0.69 | 0.39 | 0.18 | 0.16 | 0.12 | 0.10 |
| rockpile | 0.47 | 0.29 | 0.30 | 0.16 | 0.18 | 0.10 | 0.11 | 0.10 | 0.07 |
| log_stump | 0.35 | 0.07 | 0.05 | 0.16 | 0.03 | 0.03 | 0.07 | 0.05 | 0.03 |
| bones_skull | 2.24 | 0.59 | 0.85 | 0.07 | 0.00 | 0.00 | 0.01 | 0.01 | 0.01 |
| dirt_mesh | 0.00 | 0.00 | 0.05 | 0.03 | 0.08 | 0.06 | 0.05 | 0.03 | 0.03 |
| decal_mud | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 |
| fence | 1.18 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| wall | 0.35 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| barrel | 0.47 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| hay | 0.23 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| clutter_misc | 2.12 | 0.59 | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.00 |
| food_item | 3.53 | 0.44 | 0.70 | 0.00 | 0.00 | 0.00 | 0.00 | 0.01 | 0.00 |
| hide_rack | 0.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| campfire | 0.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| lamp | 0.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| planter_crop | 0.00 | 0.00 | 0.00 | 0.00 | 0.03 | 0.00 | 0.01 | 0.01 | 0.01 |
| ruin_piece | 1.77 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.03 | 0.00 |
| building | 3.18 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| door | 0.12 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

![objects by distance](pictures/place-ground/placed_by_distance.png)

Scatter next to structures against scatter in the field (per 100 m2; 3-10 m / 10-30 m / 30-90 m):

| kind | rocks, rock piles, cairns | shrubs and ferns | trees | flowers, plants, crops | logs, stumps, bones |
|---|---|---|---|---|---|
| Bandit camps | 0.59 / 0.44 / 0.24 | 0.70 / 0.44 / 0.37 | 0.33 / 0.28 / 0.23 | 0.41 / 0.19 / 0.13 | 0.04 / 0.05 / 0.04 |
| Forsworn camps | 0.76 / 0.50 / 0.22 | 0.82 / 0.66 / 0.32 | 0.11 / 0.17 / 0.18 | 0.24 / 0.13 / 0.08 | 0.02 / 0.01 / 0.01 |
| Hunter camps | 0.17 / 0.07 / 0.16 | 0.72 / 0.33 / 0.21 | 0.29 / 0.26 / 0.29 | 0.13 / 0.07 / 0.09 | 0.04 / 0.00 / 0.04 |
| Army camps | 0.41 / 0.15 / 0.19 | 0.32 / 0.19 / 0.23 | 0.61 / 0.36 / 0.32 | 0.12 / 0.05 / 0.09 | 0.00 / 0.01 / 0.08 |
| Giant camps | 0.90 / 0.37 / 0.25 | 1.06 / 0.56 / 0.36 | 0.13 / 0.22 / 0.23 | 0.23 / 0.24 / 0.14 | 0.16 / 0.08 / 0.03 |
| Farms | 0.31 / 0.20 / 0.15 | 0.76 / 0.52 / 0.33 | 0.11 / 0.19 / 0.10 | 0.37 / 0.19 / 0.19 | 0.02 / 0.03 / 0.04 |
| Villages | 0.65 / 0.41 / 0.23 | 1.42 / 0.56 / 0.36 | 0.19 / 0.25 / 0.23 | 0.55 / 0.25 / 0.17 | 0.06 / 0.06 / 0.02 |
| Wild clearings | 1.01 / 0.45 / 0.20 | 1.25 / 0.63 / 0.48 | 0.83 / 0.73 / 0.42 | 0.54 / 0.25 / 0.20 | 0.81 / 0.07 / 0.05 |

Nearest-neighbour distances of scatter to the structures (metres):

*to fire*: shrub_fern p10 23.8 / p50 70.7 (n 3417); tree p10 38.5 / p50 79.4 (n 1574); flora p10 28.1 / p50 71.9 (n 1391); barrel p10 18.7 / p50 33.8 (n 96); sack p10 29.1 / p50 35.7 (n 60); hay p10 25.4 / p50 33.8 (n 83); crate p10 23.1 / p50 34.2 (n 29); food_item p10 17.5 / p50 37.0 (n 183); clutter_misc p10 13.3 / p50 40.0 (n 299); boulder p10 26.3 / p50 72.3 (n 1516); rockpile p10 30.1 / p50 74.0 (n 777); log_stump p10 42.8 / p50 76.7 (n 207); woodpile p10 20.9 / p50 35.9 (n 83); dirt_mesh p10 40.0 / p50 74.9 (n 115); bones_skull p10 36.1 / p50 53.0 (n 86)

*to wall_fence*: shrub_fern p10 11.5 / p50 48.8 (n 5247); tree p10 28.3 / p50 65.3 (n 2351); flora p10 10.6 / p50 48.3 (n 2186); barrel p10 11.0 / p50 26.9 (n 227); sack p10 15.7 / p50 23.8 (n 96); hay p10 3.8 / p50 14.5 (n 195); crate p10 22.1 / p50 32.9 (n 63); food_item p10 12.0 / p50 19.5 (n 233); clutter_misc p10 10.9 / p50 27.8 (n 404); boulder p10 11.7 / p50 47.5 (n 2072); rockpile p10 16.8 / p50 47.9 (n 1137); log_stump p10 40.0 / p50 60.5 (n 310); woodpile p10 7.4 / p50 30.6 (n 169); dirt_mesh p10 28.4 / p50 47.9 (n 150); bones_skull p10 29.1 / p50 37.5 (n 151)

*to building*: shrub_fern p10 14.1 / p50 48.6 (n 6027); tree p10 22.5 / p50 59.0 (n 3171); flora p10 12.8 / p50 49.3 (n 2544); barrel p10 9.7 / p50 22.5 (n 250); sack p10 12.7 / p50 19.3 (n 113); hay p10 3.7 / p50 13.0 (n 216); crate p10 21.2 / p50 33.2 (n 63); food_item p10 9.7 / p50 18.6 (n 264); clutter_misc p10 9.1 / p50 27.5 (n 498); boulder p10 13.5 / p50 49.8 (n 2347); rockpile p10 20.5 / p50 51.8 (n 1277); log_stump p10 32.1 / p50 55.9 (n 378); woodpile p10 3.9 / p50 18.4 (n 172); dirt_mesh p10 31.9 / p50 54.1 (n 209); bones_skull p10 26.0 / p50 31.8 (n 203)

What stands on grassless ground inside the camp disc against grassy ground (per 100 m2, mean of the samples of a kind):

- Bandit camps: grassless: shrub_fern 0.57, boulder 0.24, rockpile 0.19, flora 0.18, tree 0.18, fence 0.10, ruin_piece 0.10, food_item 0.04, dirt_mesh 0.04, log_stump 0.03 | grassy: tree 0.85, shrub_fern 0.42, flora 0.33, boulder 0.19, rockpile 0.07, ruin_piece 0.02, fence 0.01, dirt_mesh 0.01
- Forsworn camps: grassless: shrub_fern 0.56, boulder 0.27, fence 0.23, tree 0.16, rockpile 0.14, flora 0.12, clutter_misc 0.10, food_item 0.07, ruin_piece 0.05, sack 0.03 | grassy: shrub_fern 0.40, tree 0.33, rockpile 0.12, flora 0.10, boulder 0.07, clutter_misc 0.02, fence 0.02
- Hunter camps: grassless: shrub_fern 0.30, building 0.20, flora 0.18, rockpile 0.17, tree 0.14, fence 0.09, food_item 0.07, clutter_misc 0.07, hide_rack 0.07, boulder 0.07 | grassy: tree 0.83, shrub_fern 0.38, boulder 0.10, flora 0.09, rockpile 0.07, log_stump 0.04, clutter_misc 0.04, dirt_mesh 0.01
- Army camps: grassless: tree 0.36, shrub_fern 0.29, clutter_misc 0.15, boulder 0.13, rockpile 0.12, flora 0.10, ruin_piece 0.07, bones_skull 0.07, food_item 0.06, lamp 0.05 | grassy: tree 0.58, shrub_fern 0.39, flora 0.23, dirt_mesh 0.04, cairn 0.04, log_stump 0.04, food_item 0.02, ruin_piece 0.02
- Giant camps: grassless: shrub_fern 0.52, flora 0.27, boulder 0.26, giant 0.19, rockpile 0.18, tree 0.13, ruin_piece 0.06, food_item 0.06, bones_skull 0.05, dirt_mesh 0.04 | grassy: shrub_fern 0.48, tree 0.45, boulder 0.19, flora 0.12, rockpile 0.08, giant 0.06, bones_skull 0.05, log_stump 0.02
- Farms: grassless: shrub_fern 0.56, fence 0.30, flora 0.26, planter_crop 0.20, rockpile 0.12, building 0.12, boulder 0.12, tree 0.11, hay 0.08, barrel 0.06 | grassy: shrub_fern 0.38, tree 0.23, flora 0.17, fence 0.16, boulder 0.11, log_stump 0.03, clutter_misc 0.03, lamp 0.03
- Villages: grassless: shrub_fern 0.68, flora 0.31, boulder 0.28, tree 0.17, rockpile 0.10, fence 0.10, building 0.09, planter_crop 0.09, wall 0.07, ruin_piece 0.05 | grassy: tree 0.40, shrub_fern 0.34, flora 0.18, boulder 0.15, fence 0.05, building 0.04, rockpile 0.03, bones_skull 0.02
- Wild clearings: grassless: shrub_fern 0.63, tree 0.59, boulder 0.33, flora 0.29, rockpile 0.17, ruin_piece 0.10, food_item 0.09, bones_skull 0.07, log_stump 0.06, dirt_mesh 0.05 | grassy: tree 0.95, shrub_fern 0.71, boulder 0.23, flora 0.21, rockpile 0.09, bones_skull 0.08, clutter_misc 0.06, food_item 0.04

Placed items that only ever sit with structures (all Tamriel; refs / within 8 m of a structure): `HayMound01` 123 / 117, `HayScatter05` 107 / 105, `HayMound02` 96 / 96, `HayBale01` 80 / 80, `HayMoundL01` 68 / 67, `HayScatter06` 61 / 61, `Bedroll01F` 106 / 102, `Bedroll01L` 66 / 65, `Bedroll01R` 43 / 41, `HagravenBloodbowl01` 50 / 48, `BoneHumanBloodyBone` 106 / 70, `BoneHumanBloodySkull` 56 / 38. Stumps (`TreePineForestCutStump02`, `TreeReachTreeStump01`, `TreeAspenStump01`) sit within 8 m of a structure in 15 to 25%, so they are field scatter that a camp also uses.

Most common bases on grassless camp ground: `TreeThicket01` (the thicket shrub), `TreeDeadShrub`, `TreeYellowShrub02`, `TreeReachShrub01/02`, `TreeReachBush02`, `TreeTundraShrub05`, `RockS02`, `RockS03`, `RockPileM02`, `RockL04`, `BarrelFood01`, firewood piles, `TreeFloraTundraCotton01`, mountain flowers, `TreeFloraJazBay01`, dragon's tongue, `TreeDriftWood`.

## 6. Vertex colour (VCLR)

| distance from nearest fire or tent (m) | mean brightness | min over samples | samples |
|---|---|---|---|
| 0-1 | 246 | 129 | 15 |
| 1-2 | 246 | 131 | 17 |
| 2-3 | 247 | 189 | 17 |
| 3-5 | 247 | 200 | 17 |
| 5-8 | 244 | 200 | 17 |
| 8-12 | 242 | 211 | 17 |
| 12-20 | 245 | 222 | 17 |

far brightness (>30 m from structures): Angi's Camp 240 (2 sources), Brandy-Mug Farm 253 (1 sources), Bruca's Leap Redoubt 237 (1 sources), Cliffside Retreat 249 (1 sources), Dragon Bridge 237 (1 sources), Falkreath Stormcloak Camp 243 (1 sources), Greenspring Hollow 235 (1 sources), Guldun Rock 246 (1 sources), Halted Stream Camp 240 (1 sources), Hunter's Rest 238 (2 sources), Karthspire Camp 228 (1 sources), Kynesgrove 248 (1 sources), Riverwood 231 (1 sources), Rorikstead 245 (1 sources), Steamcrag Camp 243 (1 sources), Talking Stone Camp 239 (1 sources), Whiterun Stormcloak Camp 245 (2 sources)

Share of vertices under brightness 225, by distance from a structure, pooled by kind: bandit 24% at 0-2 m and 12-17% elsewhere; farms 17% at 0-2 m and 10-18% elsewhere; villages 21% at 0-2 m and 14-18% elsewhere. Vertex colour is mottled everywhere in Skyrim and is not tied to fires or tents. Only Bruca's Leap Redoubt shows a dark patch at its fires (129 within 1 m, against 237 far).

## 7. The edge between cleared and wild ground

Grass weight along 72 rays from each site's centre. The radius is where grass weight first rises above 0.5 after the first grassless vertex; the ramp is the distance from weight 0.1 to 0.9.

| sample | rays | radius where grass weight crosses 0.5, mean (m) | std | 10%-90% ramp p10/p50/p90 (m) |
|---|---|---|---|---|
| Angi's Camp | 65 | 22 | 21 | 2.0/5.5/66.30000000000001 |
| Autumnshade Clearing | 72 | 10 | 8 | 2.1000000000000005/14.5/47.999999999999986 |
| Battle-Born Farm | 61 | 30 | 18 | 5.0/43.0/74.29999999999998 |
| Bilegulch Mine | 50 | 42 | 18 | 2.0/7.0/36.20000000000002 |
| Brandy-Mug Farm | 56 | 46 | 27 | 2.0/5.5/44.49999999999999 |
| Broken Limb Camp | 66 | 46 | 32 | 22.0/45.0/93.0 |
| Bruca's Leap Redoubt | 61 | 76 | 26 | 2.0/36.0/81.0 |
| Chillfurrow Farm | 71 | 31 | 13 | 2.0/14.0/58.0 |
| Cliffside Retreat | 65 | 40 | 36 | 10.5/51.0/97.0 |
| Dragon Bridge | 71 | 54 | 29 | 4.0/25.0/88.2 |
| Embershard Mine | 47 | 15 | 19 | 2.0/7.0/21.0 |
| Evergreen Grove | 72 | 11 | 7 | 2.1000000000000005/8.0/28.0 |
| Falkreath Stormcloak Camp | 60 | 26 | 20 | 2.200000000000001/39.5/86.5 |
| Greenspring Hollow | 69 | 29 | 14 | 4.0/14.0/37.400000000000006 |
| Guldun Rock | 72 | 5 | 3 | 2.0/3.0/10.0 |
| Halted Stream Camp | 62 | 40 | 25 | 3.0/38.5/89.9 |
| Hlaalu Farm | 54 | 18 | 14 | 2.0/12.0/52.5 |
| Hunter's Rest | 72 | 11 | 6 | 2.0/7.0/37.0 |
| Ivarstead | 69 | 41 | 34 | 5.2/39.0/90.0 |
| Karthspire Camp | 48 | 69 | 31 | 2.0/18.0/47.2 |
| Karthwasten | 72 | 63 | 33 | 2.0/23.0/87.6 |
| Katla's Farm | 72 | 17 | 12 | 2.0/10.0/53.0 |
| Kynesgrove | 65 | 42 | 29 | 1.0/3.0/48.300000000000004 |
| Loreius Farm | 57 | 19 | 11 | 2.0/8.0/37.4 |
| Morthal | 72 | 8 | 18 | 2.0/6.0/21.9 |
| Pelagia Farm | 54 | 24 | 22 | 2.0/46.0/84.2 |
| Riverwood | 66 | 51 | 32 | 2.0/8.0/60.19999999999999 |
| Rorikstead | 72 | 28 | 21 | 2.0/15.0/60.8 |
| Shrouded Grove | 28 | 55 | 27 | 1.0/2.0/13.0 |
| Silent Moons Camp | 63 | 45 | 23 | 1.7000000000000002/18.0/74.30000000000001 |
| Sleeping Tree Camp | 72 | 12 | 8 | 2.0/7.0/36.0 |
| Steamcrag Camp | 64 | 37 | 27 | 3.2/40.0/104.4 |
| Talking Stone Camp | 70 | 42 | 17 | 2.0/38.0/82.80000000000003 |
| Whiterun Stormcloak Camp | 57 | 40 | 31 | 2.0/9.0/69.80000000000003 |
| Witchmist Grove | 71 | 9 | 8 | 2.0/4.0/15.400000000000006 |

The pooled ramp by structure distance is in section 3 (44% of field grass within 3 m, 90% by 20-30 m).

## 8. Open ground with no place in it

Open ground = vertices more than 60 m from any structure or map marker and not snow.

| region | open ground km2 (no structure within 60 m, no snow) | grass weight mean | share with grass weight under 0.1 / under 0.5 / 0.9 and over | flat share | textures per vertex | quadrants with a grassless base | grassy base covered by NoGrass layers |
|---|---|---|---|---|---|---|---|
| Whiterun plains | 0.26 | 0.37 | 0.55 / 0.63 / 0.29 | 0.19 | 1.34 | 0.68 | 0.12 |
| Falkreath forest | 0.10 | 0.29 | 0.66 / 0.70 / 0.23 | 0.17 | 1.34 | 0.82 | 0.05 |
| Hjaalmarch marsh | 0.11 | 0.53 | 0.39 / 0.46 / 0.43 | 0.09 | 1.26 | 0.66 | 0.12 |
| The Reach | 0.50 | 0.25 | 0.69 / 0.75 / 0.19 | 0.17 | 1.33 | 0.82 | 0.07 |
| The Rift | 0.04 | 0.07 | 0.92 / 0.94 / 0.05 | 0.42 | 1.24 | 0.94 | 0.02 |
| Eastmarch tundra | 0.19 | 0.36 | 0.60 / 0.63 / 0.33 | 0.17 | 1.17 | 0.74 | 0.08 |
| Pale | 0.21 | 0.28 | 0.61 / 0.73 / 0.19 | 0.17 | 1.42 | 0.81 | 0.07 |

| region | grassless (under 0.1) patches per km2 | size p50 / p90 / p99 / max (m2) | share of grassless area in patches of 1,000 m2 or more | single-texture patches per km2 | size p50 / p90 / p99 / max (m2) | share of that area in patches of 200 m2 or more | textures at 10%+ in a grassless patch of 300 m2 or more (mean) |
|---|---|---|---|---|---|---|---|
| Whiterun plains | 3428 | 7 / 119 / 3927 / 14545 | 0.74 | 3981 | 7 / 117 / 660 / 1605 | 0.57 | 2.2 |
| Falkreath forest | 7897 | 10 / 133 / 1764 / 3952 | 0.50 | 4150 | 10 / 96 / 459 / 1662 | 0.46 | 2.4 |
| Hjaalmarch marsh | 7214 | 7 / 89 / 1034 / 2046 | 0.30 | 4319 | 7 / 50 / 211 / 662 | 0.20 | 1.6 |
| The Reach | 2244 | 7 / 87 / 6835 / 52763 | 0.89 | 4009 | 7 / 84 / 626 / 2294 | 0.55 | 2.7 |
| The Rift | 2170 | 13 / 318 / 7998 / 19260 | 0.83 | 3243 | 13 / 179 / 2828 / 5049 | 0.79 | 2.1 |
| Eastmarch tundra | 3325 | 7 / 98 / 4306 / 20296 | 0.80 | 4602 | 7 / 70 / 539 / 2805 | 0.51 | 2.0 |
| Pale | 2628 | 7 / 87 / 2151 / 71739 | 0.87 | 3628 | 10 / 102 / 555 / 1819 | 0.56 | 1.9 |

![how big a single-texture patch gets](pictures/place-ground/wild_flat_sizes.png)

![200 m squares of open ground, texture mosaic with the 0.5 grass line](pictures/place-ground/wild_mosaic.png)

What the grassless ground is made of:

| region | grassless ground is mostly (weight) |
|---|---|
| Whiterun plains | LFieldGrass01NoGrass 0.22, LTundraRocks01NoRocks 0.18, LRocks01NoRocks 0.17, LTundra01NoGrass 0.11, LDirt02 0.06 |
| Falkreath forest | LRocks01NoRocks 0.41, LDirt02 0.15, DEFAULT0 0.12, none 0.10, LPineForest01 0.08 |
| Hjaalmarch marsh | LFrozenMarshDirtSlopes01 0.41, LCoastBeach01 0.27, LFrozenMarshLichen01NoGrass 0.06, LFrozenMarshGrass01NoGrass 0.05, DEFAULT0 0.04 |
| The Reach | LReachDirt01 0.26, LRocks01NoRocks 0.23, LReachGrass01NoGrass 0.08, LFieldGrass01NoGrass 0.08, LReachMoss01 0.07 |
| The Rift | none 0.43, LRocks01NoRocks 0.22, DEFAULT0 0.15, LFallForestDirt01 0.09, LFallForestLeaves01 0.03 |
| Eastmarch tundra | LVolcanicTundraDirt01NoGrass 0.30, none 0.28, LVolcanicTundraRocks01 0.17, DEFAULT0 0.09, LVolcanicTundraGravel01 0.06 |
| Pale | LCoastOceanFloor01NoGrass 0.35, LCoastBeach01 0.28, LRiverMud01NoGrass 0.15, LDirt01 0.11, LRocks01NoRocks 0.05 |

What lies on it (per 100 m2):

| region | on grassless ground (shrubs / boulders / rock piles / flora / trees / logs) | on grassy ground (same order) |
|---|---|---|
| Whiterun plains | 0.72 / 0.26 / 0.10 / 0.15 / 0.14 / 0.04 | 0.36 / 0.12 / 0.04 / 0.10 / 0.12 / 0.01 |
| Falkreath forest | 0.38 / 0.19 / 0.08 / 0.10 / 0.26 / 0.02 | 0.23 / 0.16 / 0.04 / 0.10 / 0.56 / 0.01 |
| Hjaalmarch marsh | 0.39 / 0.12 / 0.13 / 0.17 / 0.39 / 0.14 | 0.61 / 0.03 / 0.04 / 0.17 / 1.12 / 0.03 |
| The Reach | 0.34 / 0.16 / 0.09 / 0.11 / 0.15 / 0.02 | 0.26 / 0.12 / 0.05 / 0.10 / 0.23 / 0.01 |
| The Rift | 0.02 / 0.02 / 0.01 / 0.00 / 0.05 / 0.00 | 0.15 / 0.00 / 0.00 / 0.07 / 0.11 / 0.00 |
| Eastmarch tundra | 0.26 / 0.08 / 0.11 / 0.27 / 0.21 / 0.02 | 0.26 / 0.18 / 0.17 / 0.20 / 0.64 / 0.01 |
| Pale | 0.09 / 0.10 / 0.06 / 0.21 / 0.05 / 0.04 | 0.18 / 0.04 / 0.01 / 0.15 / 0.45 / 0.02 |

Grassless vertices within 3 m of a shrub: 6 to 19% (grassy ground: 8 to 27%); within 3 m of a boulder: 4 to 9% (grassy: 0 to 8%). The scatter does not ring the grassless patches; it is spread across both.

Grass lists of the textures that carry grass (density per GRAS; slope limits are 28 to 55 degrees; position range 29 to 68 units, height range 0.2 to 0.4): `LFieldGrass01` TundraGrass01 40 + TundraGrass04 50; `LTundra01` TundraGrass04 50 + TundraGrass03 40; `LFieldGrass02` FieldGrass01 64 + FieldGrass02 20; `LReachGrass01` ReachGrass02 28 + ReachGrass01 28 + TundraGrass03 40; `LPineForest02` ForestGrass01 30 + SnowGrass01Forest 30 + ForestGrass02 10; `LPineForest03` FernGrass01 74 + SnowGrass01Forest 30; `LFallForestGrass01` FallForestGrass01 65 + FallForestGrass02 45; `LFrozenMarshGrass01` FrozenMarshGrass01 70 + SnowGrass01 40; `LRocks01` / `LTundraRocks01` / `LReachMossyRocks01` RockGrass01 40; `LVolcanicTundraDirt01` VolcanicGrass02 45 + VolcanicGrass01 62; `LGrassSnow01` SnowGrass01Light 50 + SnowGrass02 30. Dirt, path, snow, beach and the no-grass twins have none.

## 9. The samples

| sample | kind | structures | G 0-6 m | G 15-30 m | G >60 m | flat 0-10 m | flat >60 m | textures/vertex 0-10 m | grass density 0-6 / >60 m | edge: ground 10-90% ramp p50 (m) | brightness at fire/tent 0-2 m vs far |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Angi's Camp | camp hunter | 97 | 0.08 | 0.08 | 0.09 | 0.10 | 0.50 | 1.4 | 4.2 / 4.7 | 5.5 | 255 vs 240 |
| Autumnshade Clearing | clearing | 28 | 0.27 | 0.26 | 0.23 | 0.07 | 0.11 | 1.5 | 19.8 / 16.6 | 14.5 | - |
| Battle-Born Farm | farm | 155 | 0.09 | 0.29 | 0.19 | 0.12 | 0.27 | 1.4 | 7.7 / 16.9 | 43.0 | - |
| Bilegulch Mine | camp bandit | 81 | 0.05 | 0.18 | 0.19 | 0.06 | 0.22 | 1.4 | 3.6 / 13.6 | 7.0 | - |
| Brandy-Mug Farm | farm | 69 | 0.09 | 0.05 | 0.16 | 0.17 | 0.26 | 1.2 | 7.2 / 11.4 | 5.5 | 254 vs 253 |
| Broken Limb Camp | camp bandit | 9 | 0.09 | 0.07 | 0.17 | 0.07 | 0.14 | 1.3 | 9.4 / 12.9 | 45.0 | - |
| Bruca's Leap Redoubt | camp forsworn | 27 | 0.02 | 0.03 | 0.33 | 0.02 | 0.16 | 1.4 | 1.7 / 20.3 | 36.0 | 129 vs 237 |
| Chillfurrow Farm | farm | 109 | 0.10 | 0.29 | 0.17 | 0.01 | 0.34 | 1.5 | 9.1 / 15.2 | 14.0 | - |
| Cliffside Retreat | camp forsworn | 27 | 0.07 | 0.08 | 0.30 | 0.05 | 0.18 | 1.6 | 6.4 / 17.5 | 51.0 | 255 vs 249 |
| Dragon Bridge | village | 108 | 0.12 | 0.32 | 0.37 | 0.12 | 0.17 | 1.4 | 5.4 / 22.3 | 25.0 | 254 vs 237 |
| Embershard Mine | camp bandit | 36 | 0.31 | 0.44 | 0.28 | 0.06 | 0.20 | 1.5 | 16.3 / 19.9 | 7.0 | - |
| Evergreen Grove | clearing | 12 | 0.59 | 0.62 | 0.49 | 0.03 | 0.17 | 1.6 | 40.3 / 35.8 | 8.0 | - |
| Falkreath Stormcloak Camp | camp military | 38 | 0.10 | 0.11 | 0.05 | 0.02 | 0.29 | 1.6 | 8.0 / 3.4 | 39.5 | 255 vs 243 |
| Greenspring Hollow | clearing | 4 | 0.02 | 0.19 | 0.35 | 0.35 | 0.13 | 1.2 | 0.8 / 27.7 | 14.0 | 255 vs 235 |
| Guldun Rock | camp giant | 45 | 0.58 | 0.50 | 0.45 | 0.18 | 0.27 | 1.2 | 32.7 / 25.5 | 3.0 | 255 vs 246 |
| Halted Stream Camp | camp bandit | 84 | 0.07 | 0.17 | 0.34 | 0.04 | 0.13 | 1.4 | 6.5 / 27.9 | 38.5 | 255 vs 240 |
| Hlaalu Farm | farm | 79 | 0.22 | 0.10 | 0.19 | 0.09 | 0.32 | 1.2 | 17.9 / 13.2 | 12.0 | - |
| Hunter's Rest | camp hunter | 60 | 0.38 | 0.57 | 0.50 | 0.07 | 0.16 | 1.5 | 29.0 / 35.9 | 7.0 | 254 vs 238 |
| Ivarstead | village | 205 | 0.05 | 0.14 | 0.13 | 0.17 | 0.26 | 1.4 | 3.5 / 8.7 | 39.0 | - |
| Karthspire Camp | camp forsworn | 230 | 0.02 | 0.09 | 0.07 | 0.21 | 0.18 | 1.2 | 1.7 / 6.7 | 18.0 | 255 vs 228 |
| Karthwasten | village | 79 | 0.03 | 0.11 | 0.26 | 0.10 | 0.17 | 1.4 | 2.5 / 14.5 | 23.0 | - |
| Katla's Farm | farm | 155 | 0.20 | 0.31 | 0.30 | 0.15 | 0.17 | 1.2 | 13.9 / 19.2 | 10.0 | - |
| Kynesgrove | village | 142 | 0.06 | 0.27 | 0.21 | 0.23 | 0.16 | 1.2 | 3.5 / 15.0 | 3.0 | 255 vs 248 |
| Loreius Farm | farm | 111 | 0.25 | 0.43 | 0.37 | 0.19 | 0.17 | 1.2 | 21.9 / 30.8 | 8.0 | - |
| Morthal | village | 97 | 0.44 | 0.26 | 0.36 | 0.20 | 0.10 | 1.2 | 30.3 / 34.5 | 6.0 | - |
| Pelagia Farm | farm | 271 | 0.11 | 0.21 | 0.22 | 0.07 | 0.22 | 1.3 | 9.9 / 18.0 | 46.0 | - |
| Riverwood | village | 330 | 0.08 | 0.15 | 0.17 | 0.28 | 0.23 | 1.2 | 6.8 / 11.1 | 8.0 | 250 vs 231 |
| Rorikstead | village | 215 | 0.18 | 0.18 | 0.32 | 0.17 | 0.14 | 1.2 | 16.3 / 27.1 | 15.0 | 255 vs 245 |
| Shrouded Grove | clearing | 4 | 0.03 | 0.01 | 0.03 | 0.23 | 0.33 | 1.4 | 1.1 / 1.9 | 2.0 | - |
| Silent Moons Camp | camp bandit | 77 | 0.05 | 0.29 | 0.39 | 0.21 | 0.14 | 1.3 | 4.5 / 31.3 | 18.0 | - |
| Sleeping Tree Camp | camp bandit | 11 | 0.30 | 0.37 | 0.43 | 0.07 | 0.10 | 1.2 | 27.3 / 35.4 | 7.0 | - |
| Steamcrag Camp | camp giant | 52 | 0.09 | 0.09 | 0.23 | 0.10 | 0.18 | 1.2 | 7.9 / 16.5 | 40.0 | 255 vs 243 |
| Talking Stone Camp | camp giant | 84 | 0.05 | 0.18 | 0.23 | 0.06 | 0.17 | 1.6 | 4.4 / 19.7 | 38.0 | 255 vs 239 |
| Whiterun Stormcloak Camp | camp military | 62 | 0.13 | 0.10 | 0.12 | 0.13 | 0.23 | 1.4 | 7.4 / 9.8 | 9.0 | 255 vs 245 |
| Witchmist Grove | clearing | 45 | 0.32 | 0.30 | 0.10 | 0.06 | 0.15 | 1.3 | 22.8 / 8.9 | 4.0 | - |

Pictures, one per sample, are `pictures/map_<name>.png` in this folder (left: dominant texture with the 0.5 grass line; right: grass weight and every placed object by kind). The ones to look at first:

![Halted Stream Camp](pictures/place-ground/map_Halted_Stream_Camp.png)
![Karthspire Camp (Forsworn)](pictures/place-ground/map_Karthspire_Camp.png)
![Bruca's Leap Redoubt (Forsworn)](pictures/place-ground/map_Brucas_Leap_Redoubt.png)
![Guldun Rock (giant)](pictures/place-ground/map_Guldun_Rock.png)
![Pelagia Farm](pictures/place-ground/map_Pelagia_Farm.png)
![Riverwood](pictures/place-ground/map_Riverwood.png)
![Rorikstead](pictures/place-ground/map_Rorikstead.png)
![Hunter's Rest](pictures/place-ground/map_Hunters_Rest.png)
![Greenspring Hollow (clearing)](pictures/place-ground/map_Greenspring_Hollow.png)

## 10. Rules a ground painter and dresser can implement

1. **Clear grass with the no-grass twin of the same texture.** Wherever grass must be absent, paint the twin of the surrounding grassy texture (same diffuse), never a different bare-dirt texture. Skyrim has 19 twins for 20 grass textures. Our ground needs a twin for each grass texture we use; a cleared place is then the same picture as the ground around it.
2. **Grass apron: multiply the open-field grass weight and density by 0.45 at 0-3 m from the nearest structure, 0.65 at 3-6 m, 0.75 at 6-10 m, 0.8 at 10-15 m, 0.85 at 15-20 m, 0.9 at 20-45 m, 0.95 at 45-60 m, 1.0 beyond 60 m.** Wide exception where the site is a hard-ground camp (Forsworn-style): 0.05 at 0-3 m, 0.15 at 3-15 m, 0.3 at 15-30 m, 0.5 at 30-45 m, 0.6 at 45-60 m, 0.85 at 60-90 m. Army-style camps stand on ground that is already grassless: 0.08 everywhere.
3. **The ground is a mosaic of hard-edged spots.** Divide cleared and open ground into spots so that the strongest texture weighs 0.7 or more at 81-87% of vertices. Spot (dominant-texture patch) area: median 7-12 m2, 90th percentile 60-80 m2, about 2 spots per 100 m2, run of one texture along a row 3.7-4.9 m median, 12-17 m at the 90th percentile.
4. **Flat blocks are a minority and bounded.** No more than 17-19% of any stretch may be a single texture over 3x3 vertices. Median flat patch 8-10 m2, 90% under 100 m2, 99% under 660 m2, nothing over 2,000-3,000 m2 (largest in open ground 662-5,049 m2; camps' largest averaged 600-1,600 m2, 6,400 on snow). Snow is the one ground that is flat (hunter camps, 37%); there a single patch of 6,000 m2 is normal.
5. **Four to five textures at 5% weight or more in any camp, farm or village ground, 1.2-1.5 per vertex.** Pair each ground with its twins and its rock and dirt companions: for tundra `LTundra01NoGrass`, `LFieldGrass01NoGrass`, `LTundraRocks01NoRocks`, `LRocks01NoRocks`, `LDirt02`, `LDirtPath01`; for the Reach `LReachDirt01`, `LRocks01NoRocks`, `LReachGrass01NoGrass`, `LReachMoss01`, `LRiverMud01NoGrass`.
6. **Layer count near structures: up to five alpha layers per quadrant** (4.2 mean) against 2.5 in the field; layers painted as small spots (median 42 vertices of 289, a third of them fully opaque), the base left grassless (89% of Skyrim's bases are).
7. **Scatter rates (per 100 m2) around a structure.** Rocks and rock piles 0.6-0.9 at 3-10 m, 0.4-0.5 at 10-30 m, 0.2 at 30-90 m. Shrubs and ferns 0.7-1.4 at 3-10 m, 0.45-0.65 at 10-30 m, 0.35 at 30-90 m. Flowers and crops 0.4-0.55, 0.2-0.25, 0.15. Trees at the field rate (0.1-0.3; 0.8 at 3-10 m in a wild clearing). Logs, bones and stumps at the field rate (0.01-0.06), higher (0.16-0.8) only on giant sites and in clearings.
8. **Small clutter stays within 3 m of a structure**: clutter, food and potion items 0.3-3.5 per 100 m2 in the first 3 m of a camp (0.1-0.5 on farms and villages), none beyond 6 m (barrels, sacks and crates count as structures and form the 0-3 m ring). Hay mounds, hay scatter, hay bales, bedrolls and bloody bones go within 8 m of a structure (95-100%).
9. **Dress with the ground's own variants.** Use the rock, rock pile and dirt-cliff variant named for the texture under it (`...FieldGrass01`, `...ReachDirt01`, `...PineForest02`, `...VolcanicDirt01`, `...TundraRocks`), so the object's texture matches the ground.
10. **Place no decal, mud, puddle, leaf-litter or splat objects, and no flat dirt mesh.** Skyrim has none (7 oil puddles among about 250,000 refs). Dirt-cliff pieces only at cliff edges: 0.0-0.17 per 100 m2 near structures.
11. **Do not darken vertex colour at fires or tents.** Leave the colour as the field's own mottling (mean brightness 240-247).
12. **Edge: ramp the grass from 10% to 90% over 8-15 m** (36-38 m for Forsworn and giant sites), at an irregular radius: the 0.5 crossing varies ±13-31 m around the site and the outline is 3-6 times a circle's length. Never a round or straight cut.
13. **Open ground without a place: mostly grassless, never one colour.** 39-69% of open vertices (six of seven regions) carry grass weight under 0.1, yet the grassless ground is 2 to 3 textures at 10% weight or more over any patch of 300 m2 or more, patches of 7-10 m2 in median, 2,200-7,900 grassless patches per km2, flat single-texture patches 3,200-4,600 per km2. Put scatter on grassless ground at shrubs 0.1-0.7, boulders 0.1-0.26, rock piles 0.06-0.13, flowers 0.1-0.27, trees 0.05-0.4 per 100 m2 (rocks denser than on grassy ground, trees sparser).
14. **Check:** for every cleared patch, report the share of flat 3x3 blocks (limit 0.20), the largest single-texture patch (limit 2,000 m2), the number of textures at 5%+ (4-5), the grass ramp against rule 2, and the scatter per band against rule 7; each is a number that can fail.

Covered: all of `/home/ubuntu/games/skyrimse/Data/Skyrim.esm` and `Update.esm` Tamriel LAND, REFR, LTEX, GRAS, TXST, LCTN, REGN; 35 sites (16 camps: Halted Stream, Broken Limb, Silent Moons, Sleeping Tree, Bilegulch Mine, Embershard Mine; Karthspire, Bruca's Leap, Cliffside Retreat; Hunter's Rest, Angi's Camp; Falkreath and Whiterun Stormcloak camps; Talking Stone, Guldun Rock, Steamcrag; 7 farms: Pelagia, Chillfurrow, Battle-Born, Loreius, Brandy-Mug, Hlaalu, Katla's; 7 villages: Riverwood, Rorikstead, Kynesgrove, Morthal, Dragon Bridge, Ivarstead, Karthwasten; 5 clearings: Evergreen Grove, Greenspring Hollow, Shrouded Grove, Autumnshade Clearing, Witchmist Grove) and 7 open-ground boxes · Skipped: Dawnguard, Dragonborn and all mods (not vanilla Tamriel); interiors and the other worldspaces (Whiterun, Riften, Solitude are their own worlds); in-game rendering (records only); mesh footprints (counts are of ref positions, not mesh areas); Chillfurrow-style crop-row geometry (crops counted, rows not measured).
