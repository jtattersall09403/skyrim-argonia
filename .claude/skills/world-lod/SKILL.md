---
name: world-lod
description: Build the new world's LOD (far terrain, trees, objects, the map) on the play machine from the world file, running only the steps a change made stale, the small test world first; then check it and deploy. Holds what gets LOD by which mechanism, the rule that LOD is made for our worldspace alone, each step's key and save points, and the machine's care. Use once, at the very end, when the walks are done and place changes have stopped, and for any change to the LOD plan, scripts, settings or tools.
---

# Build the new world's LOD

What the player sees beyond the loaded cells of ArgoniaBlackMarsh, and the world map drawn from it. The LOD is
made on the play machine from `ArgoniaNewWorld.esm` by three tools (xLODGen, TexGen, DynDOLOD), laid in the NewWorld
profile, archived in the private bucket, never committed. One script drives it from the build VM:
`infra/gpu-box/lod.sh`; `lod.ps1` is the machine's half. A step runs only when something it reads has changed.
Measurements and reasons are in [the LOD design](../../../docs/design/lod.md).

## When the LOD is built

Once, at the very end: when the walks of the places are done and place changes have stopped. A LOD run is slow, and
every change to a thing with a distant model makes it stale, so a LOD built earlier is built again. Until then no
LOD stage is run on the whole world. A stale LOD never holds a deploy or a walk: both go ahead on the LOD that is
laid, or on none. Work on the LOD plan, scripts, settings and tools is proved on the small test world (section 4).

## The order of work

| Step | What | Where |
|---|---|---|
| 1 | The walks are done and place changes have stopped; the world file is green, settled and on the play machine, and every built place is level and checked on it | the skill `world-build`, section 7 |
| 2 | Read which steps the change makes stale | section 3, `lod.sh keys` |
| 3 | Run the stage on the small world when a script, a setting, a tool or the plan's code changed | section 4 |
| 4 | Preflight, and mend every fault it names | section 5 |
| 5 | Run the stage once, under the job guard | section 6 |
| 6 | Read the checks | section 7 |
| 7 | The whole read-back, then the owner's walk | section 8 |

What gets LOD: section 1. The worldspace rule: section 2. Costs and the machine: section 9.

## 1. What gets LOD, and by which mechanism

`tools/newworld/world/lodplan.py` decides for each placed base and writes `out/newworld/plugin/map/lodplan.json`
(each base with its mechanism and the reason); `ArgoniaPlugin nwmap apply` turns the plan into records and the
files the tools read. Change the plan there, never in a tool's window.

| What | Mechanism | How it is made |
|---|---|---|
| Land and water | Terrain LOD: meshes and textures at levels 4, 8, 16 and 32 | xLODGen; then LODGen again on xLODGen's own input with our mesh settings (`lod-settings.json`, `terrain.post`) |
| Trees: TREE bases and static trees, at TexGen's size | One billboard a base, drawn from the full model in the object LOD (Ultra tree LOD) | The billboard must keep the tree's leaves and stand at the full model's height ("Far trees", below). The base is listed in our billboard file; a static tree carries "Has Tree LOD". A master's tree with a texture repair is placed as our copy, and the flag and billboard go to the copy. At most 256 billboards a world |
| Statics with LOD models of their own (cliffs, mountain trims, cairns, cypresses: `lod_models.json`) | Object LOD from those models | Nothing: DynDOLOD finds `<model>_lod_N.nif` by name |
| Large statics without LOD models, where the block budget allows | Object LOD from the full model at LOD4 (cliffs also LOD8) | A mesh rule in our rule file |
| Heavy statics: the full model is past the block budget | Object LOD from a derived LOD model at LOD4 | `lodmodels.py` derives `meshes\lod\<model>_lod_0.nif`; a mesh rule names it. A model that fails its checks is not made, and its bases get none |
| A place's pieces (`ArgoniaNWPlaces.esp`, loaded after the world file in the real run) | The same mechanisms: LOD models of their own found by name; a large static without (a house, a tower, a temple, a hull: bounds diagonal 1,024 units and 256 high) the full model at LOD4 within the same block budget, a heavy one a derived LOD model; static trees and plants, small pieces and small rocks none; a place's TREE gets tree LOD only where the world already billboards its base | `lodplan.py --places` reads the built plugin's enabled exterior statics; `lod.sh` passes it in the real run, never in the small world (whose file stands in for the places plugin's master) |
| A place's landmark: a reference flagged Visible When Distant (a Hist, a Xanmeer, a ship at a landing: the skill `place-design`) | Its full model, or its derived LOD model, at LOD4, LOD8 and LOD16 (Landmarks, below) | A rule per reference (Landmarks, below) |
| Grass, beyond the loaded cells | Grass LOD at LOD4: billboards of the grass models, drawn where the grass cache says grass grows | The grass cache and Grass LOD in the `dyndolod` step (Grass, below) |
| Skyrim's own no-LOD families (small rocks, rock piles), harvestable flora, things under 512 units, ground cover under 256 units high | None | Drawn in the loaded cells only, as in Skyrim |

DynDOLOD does not decimate, so what a rule adds to one LOD block is capped at what Skyrim's own object LOD carries
there. Dynamic LOD, occlusion data and the terrain underside are not made: only DynDOLOD's own plugins use them,
and none is enabled.

### Landmarks

**The levels.** As Skyrim's landmarks (High Hrothgar's tower, the Blue Palace, Windhelm's bridge: LOD models at LOD4, LOD8 and LOD16, none at LOD32; Skyrim's Is Full LOD flag is for clouds, dragon perches and lights, never a landmark): its full model at LOD4, LOD8 and LOD16 within the LOD4 and LOD8 budgets; past them (a Hist of 38,018 triangles) its derived LOD model at the same three levels; a static tree as well, since it has no billboard.

**The rules.** One rule per reference (`ArgoniaNWPlaces.esp;<form id>`: the plugin that adds the reference, its form id with the load-order byte as 00), listed ahead of the model rules. A reference rule only overrides the rule that drew its base: DynDOLOD passes over a base that no model rule draws (no LOD models of its own and no rule naming its model), reference rules and all, and a model rule with every level None draws nothing. So a landmark whose base has no LOD models of its own also gets a model rule for its model at LOD4 (every other reference of that model is drawn at LOD4 too); the preflight refuses a reference rule without one. A model rule draws every base of that model, TREE bases too, and takes their billboards away, so a landmark whose model is also a billboarded tree's (a Hist, a Hist shrine) gets no model rule: it is planned heavy, `lodmodels.py` derives `meshes\lod\<model>_lod_0.nif`, DynDOLOD finds that by its file name for a static or an activator alike, and the reference rule draws it at Level0 at LOD4, LOD8 and LOD16; the preflight refuses a model rule on such a model, and such a landmark whose LOD model is not made. An activator (a Hist that is a shrine) only as a landmark.

### Grass

FasterNGIO makes the cache (`Data\Grass\*.cgid`) on the machine from the laid Data, headless and for our worlds alone, inside the `dyndolod` step; TexGen ticks Grass LOD billboards, DynDOLOD ticks Grass LOD, in grass mode 1 (no NGIO in the game). The cache and DynDOLOD's output go on the machine's NVMe instance disk G: (empty after every stop: a dyndolod key whose output is gone is dropped and the step runs again); only the collected mod is on C:. Data\Grass reaches the cache by a junction that only the grass step makes, over a cache that stands; the junction is removed when DynDOLOD ends or fails, and at the start of every `lod.ps1` call, so a stop never leaves it dangling. A stop costs the cache's remake: 447 s for the province's 19.1 GB. The cache is never kept on C: Its size is set by `grass.density`, in a straight line, about 1.1 GB a percent for the province. The density is chosen by look, on a window of the province: add `--radius <x> <y> <r>` and `--world {index:ArgoniaNewWorld.esm}000800` to `grass.args` (lod.ps1 works the world's index out of the load order at each run; never write a number there), run one density at a time, keep each run's LOD4 blocks, and compare them by the trial recipe of section 8. C: is then grown by the shortfall above its 30 GB floor plus a fifth. `grass.on: false` makes the far landscape without grass, every other key unchanged.

### The world map

The world map is drawn from this LOD alone, as Tamriel's is (Skyrim.esm and its LOD archives, read 2026-12-15): the
ground at LOD32, the objects at LOD16 (the game's `[MapMenu] uLockedObjectMapLOD`), roads as part of the ground's
texture (Tamriel's road meshes carry no LOD; its roads are painted ground baked into the far ground's texture). So the
build that gives the map its trees, buildings and roads must hold:

- the roads: the map draws the LOD32 ground textures, which are 256 px for 32 cells a side (512 units a texel) in
  Tamriel's, uncompressed with eight mips. Tamriel's roads show in them as dark lines one to three texels wide, about
  a quarter darker than the ground beside (0.75 of its luminance, measured from its textures). Our roads are ground
  paint 4 to 7 m wide (280 to 480 units, under one texel), which xLODGen's bake averages into the ground around them
  (road texels 1.24 times the luminance of the ground beside, under the ground's own noise), so they do not read.
  The `roads` step (section 3) puts our own pass over the LOD32 textures after `terrain`: for each texel the share a
  road covers, from `landcover/road.npy`, is taken to 0.6 of the ground beside it (`lod-settings.json` `roads`;
  Skyrim's 0.75 is barely a line once the map's haze flattens it in the preview, 0.55 reads plainly) and drawn one to
  three texels wide, and the texture is written uncompressed with its eight mips; the step's own check refuses a
  texture that is not square with its full mips. Judge a change of its numbers off-game: `python -m
  tools.newworld.mappreview --tex 256 --roads --height 50000` and `160000` against the same without `--roads`, over a
  city and a road between two places;
- trees: standard tree LOD is hidden on the map (dyndolod.info Help/Ultra-Tree-LOD: "By default the map shows object LOD
  from LOD level 16, so billboard trees at that level can appear"). So the `dyndolod` settings tick Ultra
  (`dyndolod.tick`, which `lod.ps1` ticks beside the unticks) and the plan writes a tree rule for each planned tree's
  model: `Billboard1` at LOD4, LOD8 and LOD16 when it is leafy, `None` at LOD16 when it is bare (a model path or editor
  id with leafless, leefless, dead, dry, twig, trunk, stump or snag: `lodplan.BARE_TREE`), the bare rules written above
  the leafy ones and both above the object rules. The mangroves are leafy trees;
- buildings: a place's large statics (the `PLACE_MAGNITUDE` rule: a house, a tower, a temple, a hull) are drawn at LOD4,
  LOD8 and LOD16 by their full-model rule; a place's building under that floor (a hut, a small house, a wall run, a
  gate, a watchtower: a building word in its model path, from 450 units across and 100 high; never a boat, dock,
  tent, post, rock or plant: `lodplan.is_building`) and a large one the LOD4 budget refused are drawn at LOD16 alone,
  by the full model when the block has room, else by a derived LOD model (`lodmodels.py`, shrunk to the room left),
  owed until it is made. Every block is held to Tamriel's own LOD16 p90, measured from its 48 LOD16 `.bto` (p50 4,301,
  p90 14,748, max 24,508 triangles; Whiterun's block carries 20,323, Riften's 10,827 to 15,818: `lodplan.BUDGET[16]`).
  Largest first, so a block past the budget drops its smallest buildings first. A place's landmarks keep their own
  LOD16 rule. A place with nothing at LOD16 is bare on the map;
- a map session in the read-back (section 8): a still of the map over the province (buildings and green trees over Helstrom and Gideon at the highest and lowest zoom), the south coast at the camera's
  lowest pan, and a road between two places, judged against a still of Skyrim's map.

### Far trees: their leaves and their height

A far tree looks like its full model when two things hold. Each is made by a setting or a table, and proved by a check.

- **Leaves.** TexGen makes a billboard's alpha fully clear or fully solid at 128, whatever threshold the model draws its
  leaves at. A leaf texture whose alpha lies under 128 is drawn whole close to and is gone from the billboard. Such a
  texture gets a row in `newworld/sources/flora/recolour.json` with `alpha_test` set to the threshold the models draw it
  at (read it from every model that uses the texture; they must agree): the leaves' alpha is raised over 128 and the
  full model draws the same texels as before. `stack.py stage` lays the file. The preflight measures every planned tree
  (`lodplan.leaf_kept`) and refuses one whose billboard keeps under half its leaves, naming the texture; it also refuses
  a machine whose laid leaf textures are not these.
- **Height.** The billboard hangs from the model's lowest point, so a tree with deep roots placed at three to ten times its
  size needs that depth scaled with it. Standard tree LOD (`.btt`) does not scale it and the tree hangs in the air by
  its depth times its scale less one; Ultra tree LOD (`.bto`) carries the billboard as a model that scales whole. So
  `Ultra` stays in `dyndolod.tick`. After each run `farheight.py` fetches the six blocks with the most such trees and
  fails when a tenth of them stand over 70 units (1 m) off their full models. Where it fails with Ultra on, the listed
  bases get LOD models of their own (`lodmodels.py`), never a change to where the trees are placed.

A far tree that looks wrong is first compared with the same tree close to. Where the close tree is right, the fault is
here; the plants are not touched.

## 2. The worldspace rule

LOD is built for our worldspaces alone, never for another world in the load order. Ours are the mainland and the
two isles ([worldspaces](../../../docs/design/worldspaces.md)), read from the plan beside the world file
(`out/newworld/plugin/worldspaces.json`), and each tool makes all three in one run (`lod.ps1 -World A,B,C`). Each isle
has its own `.lod`, written by the plan from its scenery box, and each step's key covers every `.lod`. The mainland's
own LOD grid is the one it always was: the isles add only their scenery boxes. Each run holds each tool to the rule
and stops at the first breach:

| Tool | Held by | Checked by |
|---|---|---|
| xLODGen | Its world list: ours ticked (all three), Tamriel unticked | The step stops the moment a folder of another world appears under its output |
| DynDOLOD | Its preset file, written before every run with our worlds at 1 and every other at 0 | The preflight writes it the same way and reads it back; the step stops when a LODGen log of another world is written |
| TexGen | It has no world: it makes textures for the load order. Its preset's output path is written before every run, as DynDOLOD's is | Every planned billboard is found by form id; each tool's step fails when it wrote nowhere under its own folder |
| collect | Files of any other world in an output folder are dropped before the mod is laid | `mapdata.py check` on the laid folder's listing |

## 3. What each step reads, and what a change reruns

| Step | Where | What it does | Keyed on | Time |
|---|---|---|---|---|
| `map` | build VM | Map box, markers, the `.lod` file, teleports, the plan; the derived LOD models; the records and plan files applied to the world file and checked. While the plan and the markers stand, every apply writes the same bytes | Not keyed: seconds; each LOD model on its full model and target | under a minute |
| `prepare` | machine | The NewWorld profile laid fresh without our LOD; the outputs that stand linked into Data again | Runs when a step will | 1 min |
| `terrain` | machine | xLODGen, then our mesh pass | The ESM's land, water, cell grid and ground textures (each land texture and the texture set it names); the `.lod`; the xLODGen archive; `terrain.tool` for the tool run, `terrain.post` for our pass | 34 min, then 82 s |
| `roads` | build VM, over the machine's files | Our road emphasis (`tools/newworld/maproads.py`) over the terrain output's LOD32 ground textures: the 96 files fetched, recoloured, checked for size and mips, put back; `roads.key` written beside the output | `terrain`'s key, the road field (`landcover/road.npy`, `roadcls.npy`, the land's grid), `maproads.py`, `lod-settings.json` `roads` (`off` when `roads.on` is false; skipped on the small world, which has no road field) | under a minute |
| `texgen` | machine | TexGen with our billboard files, then every planned billboard checked | The billboard files; the ESM's tree and static base records; the corrected leaf textures (`recolour.json`); the DynDOLOD archives; `texgen.tool`, `texgen.post` | 6 min |
| `dyndolod` | machine | DynDOLOD (preset Medium) with our rule file and the derived LOD models, over the world file and the places plugin | The whole ESM bar markers and names; the places plugin's bytes (the one `places_deploy.sh` laid: `lod.sh send` stops when the machine's differs from the game files'); the plan files; the LOD models' key; the terrain and texgen keys; the `dyndolod` settings; the preset; the archives | 16 min |
| (grass) | machine | Inside `dyndolod`, before the tool: FasterNGIO's cache, linked into Data; skipped when its folder's `grass.key` is the one wanted | The whole ESM, the places plugin, `grass` settings, the tool; enters `dyndolod`'s key; `texgen-tool` reads only the `grass` settings | measured in the selftest |
| `collect` | machine | The three outputs into the derived mod folder; the profile laid again with it | Skipped when the mod holds the three keys | 2 min |
| `check` | both | Every expected terrain LOD file a level; then the plan's coverage | | seconds |
| `archive` | build VM | The mod folder and the LOD models to the private bucket | The three keys | 2 min |

`infra/gpu-box/lod.sh keys` prints each step's key as wanted and as the machine holds it. A step whose key stands
on the machine is skipped; nothing that is current is made again. A key is read from the world file's own records
and from the settings of its step, never from a script's text or a stamp beside the file, and each step has its
own: a change reaches only the steps that read it.

| A change to | Reruns | Leaves alone |
|---|---|---|
| Placed references only (places built and laid by `places_deploy.sh`, plants scattered again with the same bases) | `map` (the plan reads the places), `dyndolod`, `collect` | `terrain`, `texgen` |
| A re-place or a navmesh rebuild (land, water and ground paint as they were) | `dyndolod`, `collect`; `texgen` only when a tree or static base is new or changed | `terrain`, always: every record keeps its registered form id (the skill `world-build`) |
| Edits of placed things, one thing or every thing of a base (`seat`, `drop`) (the skill `world-build`, [changes.md](../world-build/changes.md)) | `dyndolod`, `collect`, once for a session's edits; `texgen` only when an edit brings a tree or static base new to the world. Without the run an edit shows in the loaded cells and not far off: a seated or dropped tree's billboard stands where it stood | `terrain`, always |
| A new or changed tree base, or the billboard plan | `texgen`, `dyndolod`, `collect` | `terrain` |
| A new or changed static base that is no tree | `texgen` (it reads every static base record), `dyndolod`, `collect` | `terrain` |
| Terrain, water or ground paint, in any cells | `terrain` (its textures are made again only for what is missing: section 6), `roads`, `dyndolod`, `collect` | `texgen` |
| The road field, `maproads.py` or the `roads` settings | `roads`, `collect` | `terrain`, `texgen`, `dyndolod` |
| The mesh settings of our pass (`terrain.post`) | Our mesh pass alone (82 s), `dyndolod`, `collect` | xLODGen's run, `texgen` |
| A rule, a derived LOD model, the DynDOLOD settings or preset | `dyndolod`, `collect` | `terrain`, `texgen` |
| Map markers, teleports, cell names, the map box | Nothing on the machine: `map` alone | every machine step |
| A fix to how `lod.ps1` or `lod.sh` drives a window or a step | Nothing by key. The small world first (section 4); raise the step's `rev` in `lod-settings.json` only when the fix changes what the step writes | every output |
| The plan's code or list, the plan coming out the same (`lodplan.py`, `lod_models.json`, `NewWorldMap.cs`) | Nothing by key. The small world first (section 4) | every output |
| A leaf texture's colour or alpha (`newworld/sources/flora/recolour.json`), once `stack.py stage` has laid it and the stack is pushed | `texgen`, `dyndolod`, `collect` (its rows are in the key) | `terrain` |
| A tool update (`lod-tools.json`) | That tool's steps and what stands on them: xLODGen `terrain` and `dyndolod`; DynDOLOD or its Resources `texgen` and `dyndolod` | the other tool's step |

## 4. The small world first

    tools/newworld/rebuild.sh small
    tooling/job_guard.sh run --gpu nw-lod-selftest -- infra/gpu-box/lod.sh selftest
    tooling/job_guard.sh wait nw-lod-selftest

The small world is one 16 by 16 cell block of the real build with one of everything the plan has a rule for,
written by the real writer (the skill `world-build`, section 5). `lod.sh selftest` runs this whole stage on it
(preflight, prepare, terrain with the mesh pass, TexGen, DynDOLOD with the rules and LOD models, collect, check,
coverage) on its mainland and its test isle `ArgoniaTestIsle`, so an isle's distant land is made and checked as
in the real run, under its own names: the world `ArgoniaSmallWorld` in `ArgoniaSmallWorld.esm`, `out/newworld-small/lod/`
here, `C:\argonia\lod-small\` there, with a game folder of its own that the tools are pointed at (hard links to
the game's Data without our LOD mod). It never lays the profile and never writes the game's Data or the real
LOD's folders and keys. About ten minutes from nothing; a step proven for today's code is skipped, and when
every step is proven for today's code on today's small world (the block's own LOD key, recorded beside the code
keys) it ends at once, before anything is laid.

- Run it whenever `lod.sh`, `lod.ps1`, `pscheck.ps1`, `lodkeys.py`, the plan's code (`mapdata.py`, `lodplan.py`,
  `lodmodels.py`, `niflod.cpp`, `lod_models.json`, `NewWorldMap.cs`), `lod-settings.json` or a tool changed. Each
  step that ends green is recorded on the machine with its code key; `lod.sh stage` refuses a step that will run
  and whose code key is not recorded. A step whose code stands is skipped here and asks for nothing there.
  `lod.sh keys` prints each step's code key beside the one proven.
- Mend what it finds and run it again: a fault costs minutes here.
- `lod.sh selftest pass` runs our mesh pass alone over the standing terrain output;
  `LOD_FORCE=terrain SELFTEST_STOP=<seconds> lod.sh selftest prepare terrain` stops the terrain tool part-way, and
  `lod.sh selftest prepare terrain` then carries the run on.

The small world holds no place, so its plan carries one LOD probe of its own: `ANW_LodProbeLandmark`, a static whose model is the block's most-placed billboarded TREE's, its one reference flagged Visible When Distant beside those trees (`lodplan.py probe_row`, made at fixed ids by `NewWorldMap.cs Probe`, never in the province's file). The self-test's coverage reads both sides of a landmark that shares a tree's model: the probe drawn from its derived LOD model, and the trees still billboarded. A full run after a change to landmarks' rules or LOD models comes only after a green self-test, once, with the whole LOD at the end of a round of work.

What the small world cannot prove, so what a full run still risks: memory and time at the province's reference
counts (DynDOLOD's own pass above all); the limits a whole world reaches and a block does not (256 billboards, the
object atlas's size, the block budget where placing is densest); the bases, rules and LOD models of ground the
block does not hold (its plan carries about half the world's tree bases and one of the three derived cliff
models); the terrain at sea, at the province's edge and on the map.

## 5. Preflight

    infra/gpu-box/run.sh up
    infra/gpu-box/lod.sh map
    infra/gpu-box/lod.sh preflight

One `FAULT ...` line a fault, exit 1 on any, kept in `out/newworld/lod/preflight.txt`. It proves, before any long
step:

- the world file is settled (`tools/newworld/rebuild.sh settled` exits 0; the skill `world-build`, section 7,
  step 3), so the file cannot change under the run;
- the map and plan against the world file; the plan is this build's, the billboard files list the planned
  trees and no others, the rule file names the planned models and no others, every planned and derived model is
  there;
- the tools are at their pinned hashes on both machines; the machine holds the world file, the `.lod`, the plan
  files and the LOD models built here;
- the machine's scripts pass the script checker (`pscheck.ps1`: a parse error, a function's variable that hides
  one of the script's own under another case, an exit code read from a process whose handle was never taken), and
  every step has its code;
- every planned tree's billboard keeps its leaves, and the machine holds the corrected leaf textures laid here (section 1,
  "Far trees");
- no tool or game is running; disk and memory are enough; DynDOLOD's preset holds our world alone;
- every step that will run was proven on the small world.

A far landscape made over the copy the machine holds while main has moved on (the places or the world file rebuilt
since the last update, not yet checked) runs pinned. Set three variables:
- `LOD_PINNED_WORLD=<the machine's world file sha256>`, in place of the settled check (both copies must be that file).
- `LOD_PLUGIN=<the plugin folder holding that file and its map/>`, so the keys and the plan are computed from it.
- `LOD_PLACES=<the seal's ArgoniaNWPlaces.esp>`, from the checked game files the machine holds
  (`~/.argonia/state/seals/<key>/places/plugin/`).
Every `run` refuses before any step when the local world file is not the machine's: a step's key always stands for
the file its tool read.
`stage` with `NW_LOD=1` reads the map, the LOD plan and the world file as the rebuild's map and esm stages left them
and never writes them; a changed plan is made by `tools/newworld/rebuild.sh`, never by the LOD stage.

A fault about the machine quotes what the machine printed, in place of the line the preflight wanted. A machine
that answered with no report at all gives one fault that says so. Mend every fault and run the preflight again: no
long step starts on a red preflight.

## 6. Run

    NW_LOD=1 tooling/job_guard.sh run --gpu nw-lod -- infra/gpu-box/lod.sh stage
    tooling/job_guard.sh wait nw-lod

- Run it from the main tree. `stage` runs `map`, the preflight, the stale machine steps, `check` and `archive`.
  Never stop a `--gpu` job with `job_guard.sh stop`: it stops the machine.
- No lane that changes a source of the world file is started or landed while the stage runs.
- A stopped or failed run is started again with the same command. Finished steps are skipped by their keys.
- Save points inside a step, each marked the moment it is whole:

| Save point | Marked when | What is lost by a fault after it |
|---|---|---|
| each terrain texture | xLODGen has written it | Nothing: a stopped terrain run of the same key is carried on, the newest textures made again, the rest skipped; meshes are written again (seconds) |
| `terrain-tool` | xLODGen says it has finished | Our mesh pass, the counts and the link: 82 s |
| `texgen-tool` | TexGen says it has completed | Our billboard check and the link: seconds |
| `dyndolod` | DynDOLOD's finish line | Leaving the tool, collect, check, coverage, archive |

- TexGen and DynDOLOD keep nothing part-way: a fault inside either costs that run again (6 and 16 minutes).
  That is the worst rerun.
- `LOD_FORCE="texgen dyndolod"` runs the named steps, tool and all, whatever their keys. Use it only when an output
  is wrong for a reason no key reads, and say why in the commit message.

## 7. The checks after

- `out/newworld/lod/check.txt`, for every worldspace of `worldspaces.json` (the mainland and each isle): its
  `.lod`, its terrain at every level with each mesh's two textures (the mainland's every expected file), its
  object and tree LOD; then each world's DynDOLOD lists (billboards found, export rows), a world without them a
  fault; then the coverage over all the worlds' lists together: every base planned for a billboard has one in
  some world, every base planned for object LOD is in some world's DynDOLOD export
  drawn from the model planned, every rule of ours matched references; then the far forms: every billboard drawn
  is of a base the plan draws as a tree (a stale one means the LOD predates a drop or a rename: a fresh run mends
  it), made from that base's own model and of its size, and every base's own LOD model of its full model's size
  (`lodplan.far_form`); then the far trees' height against their full models (`farheight.py`: section 1, "Far trees").
  Exit 1 on any miss.
- `out/newworld/lod/logs/`: each step's log and the tools' message panes; `metrics/`: seconds and peak memory.
- A miss is mended at its cause: the plan (`lodplan.py`), a model, a rule, a setting. Then the same command runs
  the one step that reads the mend.
- A `note:` line of the coverage names a model DynDOLOD found LOD models of that the list lacks: add it to
  `tools/newworld/world/lod_models.json` in its sorted place, so the plan gives its bases no rule of ours.
- Findings beyond the checks are weighed by what the player would notice (the skill `world-build`, section 6).

## 8. Deploy, read-back, walk

- Every step that writes game files on the machine or starts a program there (`lod.sh send`, `deploy`, `preflight`, `run`,
  `survey`, `selftest`, and `stage` with `NW_LOD=1`; `deploy.sh`; `places_deploy.sh`) asks one guard first
  (`infra/gpu-box/stream_guard.sh`). While the owner is streaming it refuses at once, never waiting: `lod.sh` exits 4
  (5 when the state cannot be read), saying nothing was sent; run it again when the stream has ended. Ask the state
  alone with `infra/gpu-box/run.sh streaming` (`streaming`, `idle` or `stopped`).
- A world-file-only change is deployed by `lod.sh deploy`: `lod.sh send` (the world file to
  `C:\argonia\ours\newworld\`, the `.lod`, the plan files and the LOD models to `C:\argonia\lod\`, each when
  changed), then the NewWorld profile set up (`stack.ps1 -World NewWorld on`), then the SHA-256 of the world file in the
  game's Data folder read back and compared with the game files' (`infra/gpu-box/readback.sh`; exit 1 when it differs).
  The game loads the Data copy, which changes only when the profile is set up, so that hash is the proof of a deploy;
  `send` alone proves nothing about it. `collect` sets up the profile again with the LOD folder.
- The place layer follows with `infra/gpu-box/places_deploy.sh`, and the whole stack with `infra/gpu-box/deploy.sh`;
  each reads back the Data copy of the plugins it copies by the same function and fails when one differs. A changed
  mod stack goes with `python3 infra/gpu-box/stack.py stage` and its push.
- Then the whole read-back on the build VM: `python3 -m tools.newworld.verify` (the `lod` and `deploy` rows read
  this stage's files and the machine's copy of the world file). It passes in full before the owner is asked to walk.
- A choice by look (a setting, a density, a billboard) is settled by A/B pairs of one LOD block in the game:
  1. Swap the block in the derived folder, `C:\argonia\ours\derived-NewWorld\argonia-newworld-lod\Meshes\terrain\<world>\Objects\`.
     Never swap it in the game's Data: each game start lays Data again from the derived folders by hard link
     (`stack.ps1`), which undoes a hand edit there without a word.
  2. Start the game fresh (`tools/ingame/walk_ready.sh`).
  3. Before any still, read the MD5 of the block in Data and check that it matches the swapped file.
  4. Set the pose by console (`tcl`, `player.setpos`, `player.setangle`), with the weather forced fair and time
     stopped. Check the still's status `pos` before reading the still.
  5. Stand inside the band where level-4 object LOD is in view: from `uLargeRefLODGridSize`/2 cells out to
     `fBlockLevel0Distance`/4096 cells.
  6. Put the pair side by side.
- The owner judges the look in the walk; what a file proves is never asked of the owner.

## 9. Costs, and the machine's care

- The play machine costs about $0.80 an hour while it runs and stops itself when idle. Start it for this stage
  (`infra/gpu-box/run.sh up`), run every machine step as a job under `tooling/job_guard.sh run --gpu`, and stop it
  when the stage and the deploy are done (`infra/gpu-box/run.sh stop`). Never leave it waiting on a build that has
  not finished on the build VM.
- A whole LOD is about an hour of machine time; object and tree LOD alone (after places) about 20 minutes; the
  selftest ten minutes.
- The three tools have no unattended mode: each is driven by window messages in the desktop session. An unknown
  pop-up stops the step and is named in its log; add it to the known list in `lod.ps1` with its answer only when the
  tool's documentation gives the answer.
