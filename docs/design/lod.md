# The new world's far landscape: measurements and reasons

What the player sees beyond the loaded cells of our worldspaces, and the world map drawn from it. It is a derived output
(decision 0014): made on the play machine from the world file and the places plugin, laid in the NewWorld profile, stored
in the private bucket, never committed. It is made once and then used as made; an edit makes again only the files over its
own cells, and a check fails on any other that changed. The recipe is the skill `world-lod`; this file holds what was
measured and why each rule is so.

## The rule of the world

The LOD is built for our worldspaces only (the mainland and the two isles), never for any other world in the load order
(owner, 2026-11-11). Every run proves it four ways, and stops at the first that fails:

- xLODGen's world list: only ours are ticked (`Pick-World`), and the step stops the moment a folder of
  another world appears under its output (`Assert-Terrain-Ours`).
- DynDOLOD's preset (`Edit Scripts\DynDOLOD\Presets\DynDOLOD_SSE_Default.ini`): written before every run with our
  worlds at 1 and every other at 0 (`Set-DynDOLOD-Worlds`); the preflight writes it the same way and reads it back.
- DynDOLOD's logs: the step stops when a `LODGen_SSE_<world>_log.txt` of another world is written (`Assert-Only-Ours`).
- collect: files of any other world in an output folder are dropped before the mod is laid.

## What gets LOD, by which mechanism, and why

`tools/newworld/world/lodplan.py` decides per placed base and writes `out/newworld/plugin/map/lodplan.json`;
`ArgoniaPlugin nwmap apply` turns the plan into records and the files the tools read.

| what | mechanism | how it is made |
|---|---|---|
| land and water | terrain LOD (`.btr` meshes and textures at levels 4, 8, 16, 32) | xLODGen, then LODGen again with our mesh settings |
| trees: TREE bases, and STAT trees, at TexGen's size (bounds diagonal 512, height 256) | one billboard a base, drawn in the object tiles (Ultra tree LOD) | the base is listed in `DynDOLOD_SSE_TexGen_Billboards_<plugin>.txt` (TexGen's own filter wants "tree" in the model path and would drop most of ours); a STAT carries "Has Tree LOD" (a master's static tree on an override of ours; a master's base with a texture repair is placed as our copy of it, so the flag and the billboard go to the copy). At most 256 billboards a world. |
| statics with LOD models of their own (cliffs, mountains, cairns, cypress knees: `lod_models.json`) | object LOD from those models | nothing: DynDOLOD's preset finds `<model>_lod_N.nif` by name |
| large statics without LOD models (over 512 units; rocks over 1,500), where the block budget allows | object LOD from the full model at LOD4 (cliffs also LOD8) | a mesh rule in `DynDOLOD_SSE_argonianewworldesm.ini`: `<model>,Full,Full or None,None,None,FarLOD,Unchanged,0` |
| heavy statics: the full model is past the block budget | object LOD from a derived LOD model | `lodmodels.py` makes `meshes\lod\<model path>_lod.nif`; a mesh rule names it: `<model>,Level0,Level1 or None,Level2 or None,None,FarLOD,Unchanged,0` |
| a kit city's merged squares | object LOD from a far model of their large flat faces (`squares.py`), at LOD4, LOD8 and LOD16 | the same file name and rule; planned first in their blocks |
| Skyrim's own no-LOD families (RockL/M/S, rock piles), rocks under 1,500 units, harvestable flora, small things (under 512 units), low ground cover (under 256 units high) | none: drawn in the loaded cells only, as in Skyrim | |

The block budget: DynDOLOD does not decimate, so what a rule adds to one LOD block is capped at what Tamriel's own
object LOD carries there (the 90th percentile of Skyrim's `.bto` files: 9,327 triangles a LOD4 block, 14,263 a LOD8
block). Full models are taken largest first; a model that would carry a block past the budget is heavy. A heavy
model's LOD model gets a triangle target: Skyrim's own share of the full model (0.137, the median of its level-0 LOD
models against their full models), lowered until the model's densest block fits the budget beside everything already
there; under 12 triangles the model gets none.

DynDOLOD's rules, as they bear on the plan: rules apply top to bottom and the first match wins; a plugin's rule file
(`Data\DynDOLOD\DynDOLOD_SSE_<plugin, letters and digits>.ini`, section `[Skyrim LODGen]`) is listed ahead of the
preset's; a `plugin;form id` mask names a reference, never a base, so ours are mesh masks; billboards are keyed by
plugin and form id, so ours are made from our own records.

## Far trees: leaves and height

Measured 2026-12-23 on the LOD made on 2026-12-19 (the owner's bare, hovering mangroves, #131 item 25), from the archived
LOD, the staged meshes and textures, and stills of the same trees close to and far off.

- **Leaves.** All 179 billboards in the mainland's atlas have an alpha of 0 or 255 only. The leaf textures `gkbbranch10.dds`
  and `gkbbranch1.dds` (DXT3) hold their leaves at alpha 85 to 119, and every model in the stack that uses them tests at
  70. Drawn off the game with the test at 128, the four mangroves come out as their billboards are: branches and a few
  specks. Of the leaves and twigs the full model draws, the mangroves' billboards keep 9 to 13 %, the
  `gkbjungletreenew` trees 2, 6, 8, 12, 15, 17 and 20 keep 16 to 23 %, and every other billboarded tree 71 % or more. With
  the alpha raised, all keep over half, and the full models draw pixel for pixel as before.
- **Height.** In the `.btt` files each ref's height is its own height plus the billboard's shift (the mesh's lowest point),
  and the shift is the same at every scale: -126 units for 01MANGROVE2 at scales 6.9 to 9.1. The full model's lowest
  point is the shift times the scale. The difference, for a base's median tree: 01MANGROVE2 887 units (12.7 m),
  01MANGROVE4 570, 01MANGROVE 499, 01MANGROVE3 351, 01briscone 641, 01swamptreecool 309; 14,363 of the 138,799 trees
  hang over 70 units.
- In object LOD the billboard is a quad built round the model's origin with its shift, then turned, scaled and moved with the
  ref as any model is (LODGen's published source of 2016, `LODApp.cs`; the build in use is Alpha-217, whose Ultra run
  `farheight.py` measures).

## What the world map needs

Measured 2026-12-27 on the far landscape made on 2026-12-19 and on six runs of the small world. The map draws the object
tiles of level 16 and the ground textures of level 32, nothing else.

| On the map | What stood in the files | Why |
|---|---|---|
| No leafy tree | Every billboard was in the tree tiles (`.btt`) of level 4 | Ultra tree LOD was not on in that make |
| Bare trees | Three landscape cypresses, drawn from their own LOD models | Those models are bark with no leaf |
| No building | The level-16 tiles held none; a kit city's seen model is a merged square, and it had 70 to 94 triangles | The plan spent each block's budget on the unseen carriers of the pieces' collision |
| No road | The level-32 textures had the road averaged into the ground | No pass over the roads was in that make. A road darkened to 0.6 of its ground could not be seen on the game's map either (ground luminance about 0.2); pale earth at 2.2 times it is plain at both zooms |

Two rules of DynDOLOD (3 alpha 217) that the small world's exports show and its help pages do not say:

- With Ultra on, a tree whose model has an LOD model gets no row in the export at any level. Eleven of the block's leafy
  bases had none, under the rules `Billboard1`, `Billboard4` and `Level0` alike; with those LOD models in `IgnoreLODMesh`,
  every one had a row for each of its references at LOD4, LOD8 and LOD16.
- A model named `<model>_lod_0.nif` is drawn at LOD4 only, whatever the rule asks at LOD8 and LOD16. Named `<model>_lod.nif`
  and ruled `Level0,Level1,Level2`, the same file is drawn at all three.

## Far grass from the ground

Measured 2026-12-27 in the game at two open stands, eye height, noon, fair weather, on the far landscape of 2026-12-19.

| | Ultra's 7,000, fade 1,000 | 13,000, fade 2,000 |
|---|---|---|
| Near grass ends | 8,000 units | past the loaded cells |
| Far grass begins | past the loaded cells (8,192 to 12,288) | the same |
| Between them | a bare ring | grass |
| Graphics card, capped frame rate, one pose | 58 to 59 % | 64 to 65 % |

The far band was 16 to 28 % paler than the near grass beside it. DynDOLOD's grass brightness at 0.85 of its default is in the
made tiles (the billboards' vertex tint) and darkens the band on the screen by 2 levels of 136: the rest of the difference is
the weather's haze at that distance, so a lower brightness gains little. No Grass In Objects was not needed.

## Derived LOD models

Skyrim's native far-off shape of a static is a LOD model: a low-triangle copy of the shape with the same textures,
named `<model>_lod_0.nif` (and `_lod_1`, `_lod_2` for the farther levels) or `<model>_lod.nif` for all of them, anywhere under `meshes\`; DynDOLOD scans
for the name, merges the model into each block's `.bto` and its textures into the atlas, and never decimates
(dyndolod.info, Mod-Authors and Help/Object-LOD). The game reads only the `.bto`, so the LOD models are needed while
DynDOLOD runs and at no other time.

`python -m tools.newworld.world.lodmodels build` derives one for each model `lodplan.json` gives a target
(`lod_targets`), into `out/newworld/lodmodels/` (a manifest and a Data-shaped `meshes\` tree):

1. The full model is read with nifdump (nifly). Its drawn shapes (not hidden, not skinned, lit by a
   BSLightingShaderProperty, textured) are baked into the root's space.
2. Each shape is simplified by quadric edge collapse (fast-simplification) on its position-welded surface, so a UV
   seam cannot open; the target is shared between the shapes by area.
3. Every vertex of the result is one of the full model's own: the position of the source vertex nearest the
   collapsed point, the UV, normal and colour of a source vertex in the same UV island. The bounds cannot grow and no
   UV leaves the source's range, so DynDOLOD treats the textures as it would the full model's.
4. `niflod` (tools/newworld/niflod, built against nifly) writes the nif as Skyrim's own LOD models are laid out,
   measured on 28 `*_lod_*.nif` of Skyrim - Meshes: a BSFadeNode root; BSTriShape children, each with a
   BSLightingShaderProperty of type 0 and a BSShaderTextureSet of diffuse and normal map; shader flags
   0x80400300 and 0x8001 (0x20 with vertex colours, 0x10 two-sided); an alpha property only for an alpha test
   (LOD has no blending and tests at 128); no collision, no extra data, no other node.

A model is kept only when every check on the written file passes; otherwise it is not in the manifest and its
bases stay without LOD, with the reason in the manifest's `failed` and in `lodplan.json`:

- it reads back with both readers (nifdump and `niflod --info`), which count the same triangles;
- it has triangles, and no more than its target;
- root and blocks are the layout above;
- its bounds lie inside the source's, and no side falls short of the source's by more than a tenth of that axis's
  extent (or 8 units);
- no UV leaves the source's range for that texture;
- every texture it names is in the profile.

After a DynDOLOD run, `lodplan coverage` proves from DynDOLOD's own export that each such base was drawn from its
derived model.

A made model is used as made: its manifest row holds the digest of its file and of the full model it came from, its file is
stored in the private bucket by digest (`nw/lodmodels/kept/`), and only `--again <model> --why` makes it anew. `lod.sh send`
lays the folder on the machine (`C:\argonia\lod\lodmodels`) when a model was added or edited; the tools' steps link it into
Data.

What decides whether a heavy model gets one is the density of its refs, not the tool: where a block holds hundreds
of logs and stumps, the budget leaves each a dozen triangles, and no faithful shape exists at that count. Those
bases stay without LOD.

## The mesh settings of our terrain pass

xLODGen keeps its mesh options in its window, so its own LODGen input (`LODGen_Terrain_<world>.txt`, kept beside
the output) is rewritten with `lod-settings.json`'s `terrain.post` keys and LODGen run again on the same height
data: sheson's recipe (LOD4 quality 4 with protected cell borders; LOD8/16/32 quality 6/8/10 with Optimize Unseen
550). The meshes are replaced, the textures kept.

Read from the rewritten `.btr` (the pass rewrites every one: 2,484 / 672 / 195 / 56 at levels 4 / 8 / 16 / 32 in
82 s): LOD water is two triangles for each cell that holds water, at the water height. At LOD8, 16 and 32 land
more than 550 units under the water is not drawn as land: an all-sea block's land becomes one coarse sheet (640
triangles) pushed far below (7,600 to 9,800 units down), and in a shore block no land triangle is left lying wholly
deeper than 550 under. Land less than 550 under the water keeps its shape at every level, and LOD4 keeps
everything. So the setting clears the deep sea floor from under the far water and off the map; it does nothing for
marsh land a few units above or below the water, whose far-off flicker against the water plane is a matter of the
land's relief at the waterline.

## What each tool makes alone

What the smallest remake of each kind of file is, from the tools' own documentation, their files, and runs of them. "Here"
is a run on the build machine (2026-12-26): the small world's own export files read by xLODGen's `LODGenx64.exe` for land and
by DynDOLOD 3's `LODGenx64Win10.exe` for objects, both .NET programs. "The play machine" is a run of the small world there
(December 2026). What neither shows is settled by the trial (the skill `world-lod`, section 4).

**Land meshes: one tile.** LODGen takes `--lodLevel N --x W --y S`. Here, two whole runs gave the same bytes (26 tiles, each
with the vertex count of the play machine's), one tile asked for alone was byte for byte the whole run's at all four levels,
and one changed cell changed exactly its own tile at each level. xLODGen itself always writes them all ("Generating Meshes
always overwrites old files", Terrain-LOD readme), so an edit uses LODGen, as our mesh pass does. This build of LODGen reads
no `LimitCoords` for land.

**Land textures: one tile's pair.** xLODGen's Terrain-LOD readme: "If terrain LOD textures already exist in the output folder,
their generation will be skipped." and "If the diffuse or normal texture for a higher LOD level already exists, then all
lower LOD levels that are covered by the higher LOD level are skipped as well. So in order to re-generate a LOD level 4
texture ... the higher LOD level diffuse and normal textures files need to be deleted as well." So an edit puts copies of
the made textures in the output folder, all but its own tiles', and a cell's tiles at 4, 8, 16 and 32 are always made
together. On the play machine, a run stopped with 290 of 340 textures written and carried on gave all 340 the same bytes as
an unstopped run. (The tool's "Specific chunk" option makes one chunk too, by a window to drive.)

**Object tiles: one tile, a level a run.** dyndolod.info, Expert Mode: "The Specific Chunk drop downs can be used to limit
object LOD generation to specific LOD levels or even specific object LOD *.BTO files.", "The button Execute LODGen starts
LODGen for the selected worldspaces again that already have existing object LOD data exported by DynDOLOD", which "can also be
used to update object LOD after changing existing LOD models, after updating grass cache or after updating terrain LOD
meshes." The window writes lines into LODGen's settings file; an edit writes them itself. Here:

- `LimitCoords4=4,36;4,40;8,32` made exactly those tiles, each alike the whole run's (a `|` between them is no separator: it
  makes everything).
- A run of all levels at once drops the triangles buried in the ground unevenly from run to run, since it clears a level's
  ground while tiles of that level are still being cut. A level a run (`--lodLevel N`) gave the same triangles in every tile
  every time, with one thread or all. So an edit runs a level at a time.
- The order of a tile's shapes differs from run to run, so its bytes do: a tile is compared by its triangles, and a tile
  outside an edit is never taken from a run.
- A line of the export is a reference's own place, turn and size, then columns that are its base's: so for all 242 lines of
  the small world, and in the province for all but 4 of 165 bases, whose lines split by the landmark flag. So a moved,
  turned, scaled, added or deleted thing of a base already drawn needs no DynDOLOD run.
- Five edits of the small world (a thing moved 5,831 units, ground raised, a thing deleted, ground and thing together, a
  thing scaled), each made by `farland.py`'s order and held against the whole make of the edited world: every tile that
  truly changed was in the edit's area, only the area's tiles were written, and each was alike the whole make's.

**A thing new to the far landscape: one TexGen and one DynDOLOD run.** Neither documents a smaller run. TexGen: "Any existing
old files in the output folder will be overwritten". Of the two runs an edit takes the new thing's lines and billboard. The
atlas is not made again: "If any of the used textures has a different resolution, the positions of textures on the atlas
will change ... Update the object LOD meshes after rebuilding the atlas" (Expert Mode), which would be every tile. A texture
the atlas list does not hold is drawn from its own file: "Object LOD uses the single texture in case the UV coordinates of a
3D shape do not allow the use of the object LOD texture atlas" (dyndolod.info), and here, with no atlas list at all, each shape of a tile
carried its model's own texture path.

**Far grass: the cells of the edit's level-4 tiles.** It is drawn in the level-4 object tiles alone. FasterNGIO's readme: "To
investigate a small area, use `--radius <x> <y> <r>` (a square of cells) or `--cell <x> <y>`. These generate ordinary caches
with the same settings and worldspace-wide smooth calibration as a full run. Choose a separate `--out` folder". The whole
province's cache is 19.1 GB in 447 s.

**Tree tiles: none.** Ultra tree LOD puts the trees in the object tiles, "while the standard tree LOD system is being
disabled" (dyndolod.info, Ultra Tree LOD).

**A tool's new version: nothing.** dyndolod.info, Updating: "There is no requirement to generate LOD again just because the
DynDOLOD Standalone or DynDOLOD Resources was updated".

## The record and the edit

`tools/newworld/world/farland.py`. `out/newworld/lod/made/` holds `made.json` (every far file's digest, the edits since),
`look.json.gz` (each cell's land, paint and land textures, each reference's place and base) and `export/` (the tools' own
files, which an edit's lines are rewritten in); all of it and every made file are in the bucket under `nw/farland/`, one tar
of the make and one an edit. Reading the province's two plugins takes 11 s and 1.2 GB (51,892 cells, 733,932 references).

- A cell is edited when its own land, water height, land flags, paint or land textures differ from the record, or a thing
  that has a far form came, left or changed in it. The world file's bytes, form ids of other things and every other record
  decide nothing.
- Raised ground cuts the triangles buried in it, so the object tiles over it are made again, with those of the things whose
  far model (its real triangles) reaches into the cell.
- The kept ground heights are changed only when every other cell of them reads as the world file's.
- Small things with no far form do not make far grass anew: a blade under a crate is seen by nobody at that distance.

What decides nothing about a file still decides what must be *proven*: `lodkeys.py` hashes each step's scripts, settings,
tools and plan code, the selftest and the trial record what ran green on the small world, and a make or an edit refuses
code that has not.

## Save points of the one make

| Tool | Handle | Lost by a stop |
|---|---|---|
| xLODGen | Textures already written are skipped; the newest (twice the thread count) and empty files are made again | The textures being written; meshes, seconds |
| LODGen (land) | Run again on xLODGen's kept input file: 35 meshes the same bytes, 2 s | That pass |
| TexGen | None: no skip of existing files | The run, 3 to 6 minutes |
| DynDOLOD | None part-way | The run, 16 minutes |

Two faults of the tools' own state, found by the first small runs and held since by the scripts: TexGen and
DynDOLOD each open with the output path their preset file saved at the run before, whatever `-o:` says, so a run
for another folder writes into the last one's. Each preset's `OutputPath` is written before every run, and each
step fails when its tool wrote nowhere under its own folder. And TexGen refuses to start while an earlier TexGen
output is in the Data folder it reads, so the small world runs against a Data folder of its own (hard links to the
game's, without our LOD mod's files).

xLODGen's finish line can come back unreadable from its window (one small run in seven sat idle on it): the terrain
step also ends when the output has settled (files there, their count unchanged and the tool idle for 90 s).

## The small world

`ArgoniaSmallWorld`: the block of cells (4, -134) to (19, -119) of the real build, cut and built by
`tools/newworld/edit.sh small` (the skill `world-build`), renamed for the play machine by `small play`.
Its plan holds 94 of the world's 172 billboard bases, 12 bases with LOD models of their own, 9 rule-matched
bases and one of the three derived cliff models.

| Step | Small world | Whole world |
|---|---|---|
| prepare (its own game folder: 104,650 hard links) | 52 s | 1 min |
| terrain: xLODGen, then our mesh pass (375 files) | 77 s | 34 min, then 82 s |
| texgen | 195 s | 6 min |
| dyndolod | 194 s | 16 min |
| collect | 17 s | 2 min |
| the whole selftest, preflight and checks included | 612 s | about an hour |

What is fixed in a small run: TexGen spends 98 s loading the load order and making its object textures
whatever the world holds, then 88 s on the block's 94 billboards (it renders only bases the loaded plugins hold, and
keeps none between runs); DynDOLOD's 148 s is 11 s of loading and the rest its own pass over the load order's rules.
A step proven for today's code whose output stands is skipped. `lod.sh`, `lod.ps1` and `pscheck.ps1` are part of every step's
code, so a change to one of them asks the small world for all of them again; it asks the real landscape for nothing.
What the small world cannot prove is listed in the skill `world-lod`, section 4.
