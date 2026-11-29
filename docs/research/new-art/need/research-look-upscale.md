# Research: look and upscale
Web research 2026-11-29. [repo file:line] = repo fact; [OWN] = our inference; links = web claims. Where the web gave nothing it says so.
Already in repo: density maths and grade method in docs/research/new-art/cost-experiment.md (80-125), skyrim-asset-pipeline.md:45, buildings.md:95. Fold this note into them.

## 1. What makes AI models look off-putting
- Baked-in lighting; texture projected from a 2D image so its artefacts stay; dense automesh; jumbled auto UVs; ~50,000 tris for a crate that needs ~500; rarely symmetrical; limbs fused into featureless blobs; unsettling close-up detail (Liz Edwards): https://gamedeveloper.com/art/how-devs-can-spot-ai-generated-3d-models , https://www.creativebloq.com/ai/this-is-how-to-spot-ai-generated-3d-models . Caveat there: photogrammetry shares these traits.
- Cleanup costs like photogrammetry; faster to rebuild than fix topology (anecdotal): https://polycount.com/discussion/comment/2809109 , https://hn.svelte.dev/item/47157841
- Bad UVs: seams, stretched detail, baked shadows that stay when lighting changes (vendor): https://www.tripo3d.ai/blog/why-ai-3d-models-look-bad ; all parts should share one px/m unless a focal point (vendor): https://www.tripo3d.ai/blog/explore/texture-baking-from-ai-high-poly-to-low-poly ; plastic look (vendor, German): https://www.tripo3d.ai/de/blog/why-ai-3d-models-look-bad
- Built to look right, not run right: https://levelup.gitconnected.com/3d-artists-arent-being-replaced-by-ai-not-yet-in-real-game-pipelines-cf75a6ee3947
- Wear follows location, age, purpose, movement; consistent wear reads as story, inconsistent as noise: https://80.lv/articles/tips-on-environment-production , https://www.strayspark.studio/blog/visual-storytelling-through-surface-wear-game-design
- Hierarchy and rest: grayscale/squint tests, value contrast, interest balanced with rest: https://80.lv/articles/how-to-design-emotional-game-environments-for-sky-children-of-the-light , https://garagefarm.net/blog/environment-design-principles-for-building-immersive-worlds
NOT found as citable critiques: mushy silhouettes, uneven texel density as an artist complaint (vendor line only), plastic response beyond the vendor line, no kit logic, incoherent design language. These are [OWN], derived from the kit talk. Extra tells [OWN]: shells with no thickness at doors and roofs; scale-free detail (same plank size on hut and tower); identical wear on every edge.

## 2. Reading as hand-crafted and as Elder Scrolls
- Kit logic, Burgess and Purkeypile, Modular Level Design for Skyrim (GDC 2013): https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design , slides https://www.slideshare.net/JoelBurgess/gdc2013-kit-buildingfinal . Facts: character 128 units (~6 ft); one door-frame size across kits; footprints multiples of each other (512 with 256, never 384); snap to half the footprint; geometry inside the footprint; hallway kits tile one axis, rooms two, never all; standard pieces get most care; players notice repeated clutter before architecture so vary clutter first; pivots ground-centre; no patch-up pieces. It says NOTHING on texel density, vertex colour, silhouette or LOD.
- Art direction: Skyrim broke from Oblivion generic look; hand-built world just looks a lot better: https://gameinformer.com/b/news/archive/2011/10/28/bethesda-artists-discuss-conceptualizing-skyrim.aspx , https://www.gamebanshee.com/ud83 . No source found on Bethesda texture-painting or silhouette practice.
- Texel density: NO Bethesda or modder source gives a vanilla Skyrim px/m. Modder opinion: 4K wasteful for armour/weapons, ~3K max, 2K enough for most; mip0 2560 so mip1 is 1280: https://www.nexusmods.com/skyrimspecialedition/images/180985 , https://forums.nexusmods.com/topic/928112-textures-loading-slowly-from-custom-bsa , https://stepmodifications.org/wiki/Guide:DDSopt/FAQ . Fallout 4 vanilla 2K ground/plant (modder claim): https://www.nexusmods.com/fallout4/mods/978 . Method R*sqrt(C)/sqrt(A): https://thetechnicalartist.com/tools/texel-density/index.html . Our own measurement is the only hard number: wood 420-830 px/m (median 650), stone ~330 [repo cost-experiment.md:81,115-117]; normals tilt 7-22 deg; median lightness 24-35 of 100.
- Format conventions (forum-grade, contradictory; verify on vanilla files): _n tangent normal with specular alpha, _msn model-space, _m environment mask, _p parallax (BC4): https://forums.nexusmods.com/topic/5837202-what-is-the-difference-detween-these-textures , https://wiki.beyondskyrim.org/wiki/Arcane_University:NetImmerse_Format . SE accepts BC7: https://forums.nexusmods.com/topic/4591655-le-skyrim-all-about-textures/page/2

### Production recipe (Tripo H3.1 via Fal, Blender, grade)
1. Brief for silhouette: bold simple outline; reject melted forms at a 128 px thumbnail and in a squint test.
2. Scale to 70 units/m, ground-centre pivot, Z up [repo buildings.md:73]; snap size to the kit grid (multiples of 128/256).
3. Decimate or retopo to budget; keep thick walls and the one door size; split into kit parts (wall, roof, posts, door), not one shell.
4. Delight the albedo (section 3), cap contrast, remove cast shadow; grade to the measured palette [repo grade.py].
5. Re-UV at a constant px/m target per material (cube project in metres [repo buildings.md:95]); bake normal and AO from the high mesh.
6. Replace the generator wear: edge wear by mask from curvature and AO (edges, contact points, bottoms); leave rest areas calm.
7. Add a tiled detail layer (shared grain, stone, thatch) for close-up density; vary only clutter between copies.
8. Maps: _n at measured tilt, specular from roughness, BC7/BC5 with mips; make a LOD.
9. Line up beside three vanilla pieces in one renderer at 2, 8 and 30 m; reject if it jumps out.

### Acceptance checklist (thresholds in 1, 4, 6, 12 are our proposals; others from repo measurements)
1. Triangles within class budget (prop <=2k, small building <=8k).
2. Texel density 420-830 px/m wood, ~330 stone, +-25%; max/min island density <=1.5x.
3. Median albedo lightness 24-35 of 100 (+-5); saturation inside the material measured band.
4. Flat-face luminance gradient <0.15 of range; no directional light ramp in the albedo.
5. Normal map mean tilt 7-22 deg; unit-length error <1%.
6. Wear mask rank-correlates >0.5 with curvature/AO, covers <=35% of surface; >=40% of surface is rest (detail energy under median).
7. Silhouette identifiable at 128 px by an unaware viewer; no fused parts (1/0).
8. Dimensions snap to kit grid; door opening standard; pivot ground-centre; footprint inside the cell.
9. Zero non-manifold edges, flipped normals, open holes; wall thickness >= 8 units.
10. UV padding >=16 px at 2K (5 mips); no seam visible at mip 3.
11. Texture <=2048 (<=3K hero), BC7/BC5, full mip chain; VRAM in class budget.
12. LOD present; LOD1 silhouette area within 10% of LOD0 at 30 m.
13. Palette distance to reference (lineup.json) <=3.5 [hut reached 3.2, cost-experiment.md:117].
14. Line-up beside vanilla at 3 distances: reviewer cannot pick the new piece beyond chance.

## 3. Raising texture resolution after generation
- Normal maps: use a normal-specific model (RunDevelopment 4x Normal RG0 family, BC1 and BC7 variants), input RG0 (B=0, no alpha), renormalise output; do not rely on the network producing unit vectors: https://openmodeldb.info/models/4x-Normal-RG0 , https://openmodeldb.info/models/4x-Normal-RG0-BC1 , https://openmodeldb.info/collections/c-normal-map-upscaling . Never push an albedo upscaler through a normal map.
- Fal endpoints that exist: fal-ai/esrgan ($0.00111 per compute second), fal-ai/seedvr/upscale/image ($0.001 per MP; also /seamless), fal-ai/topaz/upscale/image (+ generative, precision; $0.24-0.48 per 6000x4000 generative), fal-ai/clarity-upscaler, fal-ai/aura-sr, flux-vision-upscaler: https://fal.ai/learn/tools/image-to-image-upscalers , https://fal.ai/models/fal-ai/esrgan/llms.txt , https://fal.ai/models/fal-ai/seedvr/upscale/image/llms.txt , https://fal.ai/models/fal-ai/topaz/upscale/image/llms.txt , https://fal.ai/models/fal-ai/clarity-upscaler/llms.txt , https://fal.ai/models/fal-ai/aura-sr
- Model character: GAN (Real-ESRGAN, 4x-UltraSharp) fast, edge-sharpening; diffusion (SUPIR, Clarity, Topaz generative) invent detail: https://botmonster.com/ai/local-ai-image-upscaling-real-esrgan-topaz-supir/ , https://github.com/Phhofm/models (4x-UltraSharp, Remacri for textures); Topaz edge is faces: https://wavespeed.ai/blog/posts/real-esrgan-vs-topaz . Bigger tiles give fewer chunk-edge seams (botmonster). No source tested any of these on a baked atlas, island padding or mips.
- Delighting: Substance Sampler Delight (AI) https://helpx.adobe.com/substance-3d-sampler/filters/tools/delight-ai-powered.html ; Unity De-Lighting (needs AO, normal, bent normal; 2017) https://sketchfab.com/blogs/community/de-lighting-3d-scans-in-unity-by-pete-mcnally ; Agisoft De-Lighter https://www.agisoft.com/index.php?id=71 ; Meshy Remove Lighting https://docs.meshy.ai/ph/webapp/guides/3d-model/ai-texturing ; Tripo guide https://www.tripo3d.ai/game-development/remove-baked-lighting-shadows-image-to-3d-ai-game-assets . Nothing found on Hunyuan3D PBR delighting.

What realistically reaches Skyrim level [OWN, consistent with repo measurement]: an upscale adds pixels, not information. 183 px/m becomes more pixels with invented grain: soft but denser, enough for 2-8 m viewing. Our densify.py hit the same limit: close up, the painted look is the same [cost-experiment.md:97-99]. Skyrim close-up density comes from tiled materials plus unique detail, so: (a) re-UV at the target px/m and reproject the generator atlas as a low-frequency colour layer, (b) overlay tiled detail and normal grain, (c) upscale only the colour layer, mildly (GAN 2x or SeedVR2 low strength), then regrade.
Practical tips [OWN, test first]: dilate island borders 16+ px before upscaling and re-dilate after; upscale the whole atlas or overlapping tiles >=512 with blending; SeedVR /seamless only for tileable textures, not atlases; upscale normals only with the RG0 model then renormalise, or rebuild them from a height bake; upscale albedo and roughness separately; delight BEFORE upscaling; BC7 round trip last; judge at mip 1.
Priority experiment: one hut atlas, three arms (densify.py; ESRGAN 2x + grade; re-UV + tiled detail), judged by checklist items 2, 3, 4, 10.

## Recommendations
- Fold into cost-experiment.md (density section): the three-arm experiment and the normal-map rule; put the checklist in the asset acceptance doc that tooling/plan_find.py names, not a new file.
- Measure vanilla px/m from Skyrim NIFs (no web source exists); skyrim-asset-pipeline.md:263 already says it is unmeasured.

Covered: web (Game Developer, Polycount, Tripo, Nexus/STEP, fal, OpenModelDB, GDC kit talk) and repo cost-experiment/pipeline/buildings (grep) · Skipped: Nexus 403 pages, slide deck itself, any Bethesda texture-painting source (none found).
