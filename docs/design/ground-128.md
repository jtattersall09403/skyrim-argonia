# Roads and bare ground: what ours does differently from Skyrim, and the patches proposed (#128 items 24, 25)

Design note for the lead. Measurements: [Skyrim's roads](../research/skyrim/roads.md) (16 mesh roads, 9 painted
paths, 12 km), [Skyrim's place ground](../research/skyrim/place-ground.md) (35 camps, farms, villages, clearings;
7 open-ground boxes), [ours](../research/world/ours-ground-128.md) (6 roads, Karsh-Naal Camp, the two widest
wilderness swathes). Every change below is a local patch over the fixed base; nothing regenerates the ground.

## What differs, measured

| | Skyrim | ours | what the player sees |
|---|---|---|---|
| ground just outside the road (3-6 m from centre) | dominant texture changes every 3-11 m | one verge texture for 150-520 m (mean run) | **the "flat repeating swathe"** |
| road edge (where road weight is 0.5) | wanders 1.2-2.4 m sd, repeat 3-7 m, flips 4-16 times per 100 m | sd 0.24-1.14 m, smooth | a ruled band |
| grass across the width | 0.02 to 3 m, 0.12 at 4-5 m, full by 7 m, 1.4x open ground at 4-6 m out | 0 to 3 m (minor) / 5 m (major), full by 9-12 m | a bare strip 6-10 m wide |
| shrubs, ferns, flowers at the edge | 2.8 shrubs and 1.6 flowers per 100 m² in the first metre outside the edge (13x and 21x background) | nothing within 2 m; first plants at 2.8-5.8 m | bare, unlined edge |
| rocks beside the road | 5.8 rock piles and 5.2 boulders per 100 m within 8 m | 2.3 and 1.5 | |
| trees | kept back 3-5 m, peak 2.5x at 5-8 m | canopy 0 to 8 m, ramp to 12 m | |
| road surface | mesh pieces of 6.9 m with chunks; ground the region's own dirt | paint only | (no mesh proposed: see below) |
| cleared ground at a camp | grass 0.45 of the field at 0-3 m from a structure, 0.65 at 3-6 m, 0.88 by 30 m; cleared with the no-grass twin of the same texture | grass 0.01 to 10 m, 0.16 at 20-25 m, full at 65 m; one mud texture over a 50 x 60 m disc | **Karsh-Naal's bare disc** |
| cleared ground mosaic | 4-5 textures, spots of 7-12 m² median, flat 3x3 blocks 14-19% | mud_track 0.52-0.67 over 25 m radius | flat paint |
| wilderness single-texture area | 99% of flat patches under 660 m²; largest 0.07-0.5 ha | largest 4.7 ha (leaf litter, Aphon Isle); 7.3% of wild ground in areas over 1 ha | the wild swathes |
| vertex colour | none at roads, fires, tents | none (all 255) | same |
| gravel, pebbles, ruts, decals | none | none | same |

## Changes proposed

1. **Road verge mosaic and ragged edge** (`world/roadpatch.py`, the `road-paint` stage, 0.2 min): in the quadrants a
   road touches, repaint the band from the surface edge to 8 m out as a mosaic of the region's own ground and its
   twins (spots 3-11 m along, 2-3 textures at 0.1+), and move the road ramp's 0.5 line by value noise (sd 1.5 m,
   3-7 m scale). The grassless corridor keeps its rule (half width plus grass reach, item 59 stands); outside it,
   grass ramps from 0.12 to full over 4 m. Check: `roadclear paint` plus new rows in texcheck (run length at 3.5 m
   out, p50 under 11 m; edge sd 1.2 m or more). Stale: road-paint, esm and its tail; roadpaint.py is not touched,
   so no place rebuild.
2. **Road verge plants and rocks** (`place/place.py` DRESS plus a `flora_patches.jsonl` op row `road-verge` over
   the cells roads cross, like `road-fence-turn`): shrubs and ferns at Skyrim's rates in the first 3 m outside the
   corridor, flowers likewise, rock piles to 5.8 and boulders to 5.2 per 100 m, trees kept 3-5 m back; nothing on
   the walked width. Check: patch check rows per band against the study's table. Stale: flora-patch, edits,
   navmesh (17 min), esm and its tail.
3. **Wild swathes over 2,000 m²** (a second op of the road-paint stage, renamed paint patch): break each
   single-texture area over 2,000 m² with spots of its region's companion textures (rule 13 of the place study),
   only in those quadrants. Check: texcheck largest flat patch under 2,000 m² outside places and snow. Stale: as 1.
4. **Places' cleared ground** (`tools/places/draft/bare.py`, build.py zero set): clear with the grassless twin of
   the texture under it, not mud_track, so cleared ground keeps its picture; grass apron by distance from each
   structure per the study's rule 2. This touches every place's paint: a places build of every place. Proposed
   for the place skills' owners; not done in this lane without the lead's yes.
5. **Karsh-Naal Camp**: its place agent's work list, below.

Not proposed: a road mesh (Skyrim's roads are meshes, ours paint; a mesh is new art and a new block, the owner's
call); vertex colour (Skyrim uses none).

End of chain owes: the terrain LOD (world-lod) after 1 and 3, the object LOD after 2.

## Karsh-Naal Camp: work list for its place agent

- Replace the 46 `bare` mud_track strokes and the paths' zero set colour with the grassless twins of the ground
  around (marsh_grass, riverbed_edge, wet_sand), so the camp floor is the marsh's own picture.
- Shrink the bare disc: grass at 0.45 of the field 0-3 m from each tent, deck and fire, 0.65 at 3-6 m, 0.75 at 6-10
  m; bare only under decks, the fire and the walked paths. Today grass is 0.01 out to 10 m and full only at 65 m.
- Break the cleared ground into 4-5 textures in spots of 7-12 m² (flat 3x3 blocks under 20%).
- Small clutter within 3 m of a structure; rocks 0.6-0.9 and shrubs 0.7-1.4 per 100 m² at 3-10 m.
- An irregular edge between cleared and wild, ramping over 8-15 m, never a circle.
