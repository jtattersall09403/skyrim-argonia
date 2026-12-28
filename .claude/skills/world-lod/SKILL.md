---
name: world-lod
description: Make the new world's far landscape (distant land, far trees and buildings, far grass, the world map) once, on the play machine, and from then on edit it - an edit makes again only the files over its own cells, everything else is used as made, and a check fails on any other file that changed. Holds what gets a far form by which mechanism, the rule that it is made for our worldspaces alone, the smallest thing each kind of file is made again by, the small world's proof and the edit's trial that come first, the checks and the machine's care. Use for the one make, for every change to the world or a place once it is made, and for any change to the LOD plan, scripts, settings or tools.
---

# The new world's far landscape: made once, then edited

What the player sees beyond the loaded cells of our worldspaces, and the world map drawn from it. It is made on the play
machine from `ArgoniaNewWorld.esm` and the places plugin by three tools (xLODGen, TexGen, DynDOLOD), laid in the NewWorld
profile, stored in the private bucket, never committed. One script drives it from the build VM: `infra/gpu-box/lod.sh`;
`lod.ps1` is the machine's half; `tools/newworld/world/farland.py` holds the record of what was made and works out an
edit. Measurements and reasons are in [the LOD design](../../../docs/design/lod.md).

**The rule.** What is made stays made (owner, 2026-12-26: "stuff that's been built stays built and if I want it edited then
it is edited"). The far landscape is made once. A new world file, a place, a tool, a version or a setting changes no far
file. An edit does, and only the files over its own cells.

## When

- **The one make**: once, before the owner's walk, over the game files the play machine holds (section 5, pinned). It is
  started only when the small world's map, opened in the game, shows leafy trees, a city's buildings and plain roads, and
  the far grass is seen from a player's eye height
  (section 4).
- **An edit**: whenever ground, paint, a road or a thing with a far form has changed since. Gather a session's changes into
  one edit.
- **Every update of the play machine** (`tooling/update_play_machine.sh`, its step 6) runs `lod.sh catch-up`: a place built or
  changed since the last edit gets its far view and its buildings on the world map with the update that carries it. Every
  built place is on the map (owner, chat, 2026-12-28), and nobody orders an edit for it by hand.
- **The small world**: for all work on the LOD plan, scripts, settings and tools (section 4).

## The order of work

The first make:

| Step | What | Where |
|---|---|---|
| 1 | **The small world made, and an edit tried on it** (`lod.sh trial`, which runs `selftest` first): the make and every edit refuse code not proven there | section 4 |
| 2 | The small world's map looked at in the game | section 4, "The map of the small world" |
| 3 | Preflight, and mend every fault it gives | section 5 |
| 4 | The one make, under the job guard: made, checked, recorded, stored | section 6 |
| 5 | **The map's trees given their crowns** (`lod.sh edit --crowns`): the make leaves them as crossed cards | section 1, "The world map"; section 10 |
| 6 | Read the checks | section 7 |
| 7 | The whole read-back in the game, the map first | section 8 |

A change afterwards: section 10 alone. What gets a far form: section 1. The worldspace rule: section 2. What an edit makes
again of each kind of file: section 3. Costs and the machine: section 9.

## 1. What gets LOD, and by which mechanism

`tools/newworld/world/lodplan.py` decides for each placed base and writes `out/newworld/plugin/map/lodplan.json`
(each base with its mechanism and the reason); `ArgoniaPlugin nwmap apply` turns the plan into records and the
files the tools read. Change the plan there, never in a tool's window.

| What | Mechanism | How it is made |
|---|---|---|
| Land and water | Terrain LOD: meshes and textures at levels 4, 8, 16 and 32 | xLODGen; then LODGen again on xLODGen's own input with our mesh settings (`lod-settings.json`, `terrain.post`) |
| Trees: TREE bases and static trees, at TexGen's size | One billboard a base, drawn from the full model in the object LOD (Ultra tree LOD) | The billboard must keep the tree's leaves and stand at the full model's height ("Far trees", below). The base is listed in our billboard file; a static tree carries "Has Tree LOD". A master's tree with a texture repair is placed as our copy, and the flag and billboard go to the copy. At most 256 billboards a world. A tree whose model has an LOD model DynDOLOD can find gets **no far form at all**, whatever its rule says: the LOD model is hidden by `IgnoreLODMesh` ("Far trees", below) |
| Statics with LOD models of their own (cliffs, mountain trims, cairns, cypress knees: `lod_models.json`) | Object LOD from those models | Nothing: DynDOLOD finds `<model>_lod_N.nif` by name |
| Large statics without LOD models, where the block budget allows | Object LOD from the full model at LOD4 (cliffs also LOD8) | A mesh rule in our rule file |
| Heavy statics: the full model is past the block budget | Object LOD from a derived LOD model | `lodmodels.py` derives `meshes\lod\<model>_lod.nif`; a mesh rule draws it with `Level0` at LOD4, `Level1` at LOD8, `Level2` at LOD16. Both halves matter: a file named `_lod_0` is drawn at LOD4 alone, so it never reaches the map. A model that fails its checks is not made, and its bases get none |
| A place's pieces (`ArgoniaNWPlaces.esp`, loaded after the world file in the real run) | The same mechanisms: LOD models of their own found by name; a large static without (a house, a tower, a temple, a hull: bounds diagonal 1,024 units and 256 high) the full model at LOD4 within the same block budget, a heavy one a derived LOD model; static trees and plants, small pieces and small rocks none; a place's TREE gets tree LOD only where the world already billboards its base | `lodplan.py --places` reads the built plugin's enabled exterior statics; `lod.sh` passes it in the real run, never in the small world (whose file stands in for the places plugin's master) |
| A kit-built city: what is seen is one merged model a square of cells (`<kit>\blocks\*.nif`, `joined\*.nif`); the pieces themselves are placed as unseen carriers of their collision (`solids\*.nif`) | The squares: a derived LOD model at LOD4, LOD8 and LOD16, planned before everything else in the block, to the most triangles any block of Tamriel's carries. The carriers: none | `squares.py` makes the far model from the square's large flat faces, never by collapsing edges, and a share of what is seen of the full model must stay (`SQUARE_SEEN`) |
| A place's landmark: a reference flagged Visible When Distant (a Hist, a Xanmeer, a ship at a landing: the skill `place-design`) | Its full model, or its derived LOD model, at LOD4, LOD8 and LOD16 (Landmarks, below) | A rule per reference (Landmarks, below) |
| Grass, beyond the loaded cells | Grass LOD at LOD4: billboards of the grass models, drawn where the grass cache says grass grows | The grass cache and Grass LOD in the `dyndolod` step (Grass, below) |
| Skyrim's own no-LOD families (small rocks, rock piles), harvestable flora, things under 512 units, ground cover under 256 units high | None | Drawn in the loaded cells only, as in Skyrim |

**A far model of another building.** DynDOLOD pairs a full model with a far one by file name alone, whatever the folder and over
our rule, so a mod's `dome_lod.nif` draws any `dome.nif`. The preflight fails on a planned building it would pair with one from an
unrelated folder (`lodplan.stranger`): give the far model's path a part in `IgnoreLODMesh` (`lod-settings.json`,
`dyndolod.ini`), and where the far landscape is made already, set the lines right by `lod.sh edit --planned <editor id>`.

**What gets no far form for its state or its place.** A thing a quest's state shows or hides (an enable parent) has none:
a far tile is fixed. A plant of the sea bed has none at level 16: the map draws the water over it.

DynDOLOD does not decimate, so what a rule adds to one LOD block is capped at what Skyrim's own object LOD carries
there. Dynamic LOD, occlusion data and the terrain underside are not made: only DynDOLOD's own plugins use them,
and none is enabled.

A derived LOD model is made once, by `lod.sh models` (`lodmodels.py build`), and used as made: a full model, a triangle
target or the maker's code that has changed since is printed and changes nothing. A far model that is wrong is edited by
name: `python3 -m tools.newworld.world.lodmodels build --plugin <plugin folder> --out out/newworld/lodmodels --again
<full model> --why "<what for>"`, then the edit of section 10 for the tiles that draw it (`--model`). A made file that was
altered stops the run; a lost one comes back from the private bucket.

### Landmarks

**The levels.** As Skyrim's landmarks (High Hrothgar's tower, the Blue Palace, Windhelm's bridge: LOD models at LOD4, LOD8 and LOD16, none at LOD32; Skyrim's Is Full LOD flag is for clouds, dragon perches and lights, never a landmark): its full model at LOD4, LOD8 and LOD16 within the LOD4 and LOD8 budgets; past them (a Hist of 38,018 triangles) its derived LOD model at the same three levels; a static tree as well, since it has no billboard.

**The rules.** One rule per reference (`ArgoniaNWPlaces.esp;<form id>`: the plugin that adds the reference, its form id with the load-order byte as 00), listed ahead of the model rules, and a rule for its model at the same levels. The model's rule is the one that decides: a reference is drawn at the levels of the rule that names its model, whatever its own rule adds, so a landmark whose model's rule stops at LOD4 is not on the map. Every other static of that model is then drawn at those levels too. The preflight refuses a reference rule whose model has none. A model rule draws every base of that model, TREE bases too, and takes their billboards away. So where a landmark's model is also a billboarded tree's (a Hist, a Hist shrine), the trees of that model get no rule of their own: they are drawn by the one rule for every tree (the mask `tree`), written above the landmark's model rule, which then draws the statics alone by the full model. It is never given a derived LOD model, which DynDOLOD would find for the trees too and leave them with nothing; one whose full model is over `lodplan.LANDMARK_FULL` triangles has no far form. An activator (a Hist that is a shrine) only as a landmark.

### Grass

FasterNGIO makes the cache (`Data\Grass\*.cgid`) on the machine from the laid Data, headless and for our worlds alone, inside the `dyndolod` step; TexGen ticks Grass LOD billboards, DynDOLOD ticks Grass LOD, in grass mode 1 (no NGIO in the game). The cache and DynDOLOD's output go on the machine's NVMe instance disk G: (empty after every stop: a `dyndolod` step whose output is gone runs again); only the collected mod is on C:. Data\Grass reaches the cache by a junction that only the grass step makes, over a cache that stands; the junction is removed when DynDOLOD ends or fails, and at the start of every `lod.ps1` call, so a stop never leaves it dangling. A stop costs the cache's remake: 447 s for the province's 19.1 GB. The cache is never kept on C: Its size is set by `grass.density`, in a straight line, about 1.1 GB a percent for the province. The density is chosen by look, on a window of the province: add `--radius <x> <y> <r>` and `--world {index:ArgoniaNewWorld.esm}000800` to `grass.args` (lod.ps1 works the world's index out of the load order at each run; never write a number there), run one density at a time, keep each run's LOD4 blocks, and compare them by the trial recipe of section 8. C: is then grown by the shortfall above its 30 GB floor plus a fifth. `grass.on: false` makes the far landscape without grass.

What a player at eye height sees is one carpet from the feet to the horizon, so three things must meet at the edge of the loaded cells (8,192 to 12,288 units off): the near grass reaches it (`stack.ps1`: `fGrassStartFadeDistance` and `fGrassMaxStartFadeDistance` 13,000, `fGrassFadeRange` 2,000; at the game's Ultra 7,000 the near grass ends at 8,000 and a bare ring of ground lies before the far grass); the far grass begins there; and it is as near in colour as the weather's haze lets it be (`dyndolod.ini`'s grass brightness, read back as the vertex tint of the made tiles). The proof is taken from there: third person, on open ground that falls or rises away from the player, noon, a fair weather forced, time stopped; the far landscape on and off (`tll`) at one pose; the same pose in a mist weather, and before and after any change of these numbers. A still from the air, or a pose behind a hedge, proves nothing about it. The grass distances are read at the game's start: a change by `setini` in a running game shows nothing.

An edit grows the grass of its own level-4 tiles alone, in one square of cells a world.

### The world map

The world map is drawn from this LOD alone, as Tamriel's is (Skyrim.esm and its LOD archives): the
ground at LOD32, the objects at LOD16 (the game's `[MapMenu] uLockedObjectMapLOD`), roads as part of the ground's
texture (Tamriel's road meshes carry no LOD; its roads are painted ground baked into the far ground's texture). So the
build that gives the map its trees, buildings and roads must hold:

- the roads: the map draws the LOD32 ground textures, 256 px for 32 cells a side (512 units a texel). Our roads are
  ground paint 4 to 7 m wide (280 to 480 units, under one texel), which xLODGen's bake averages into the ground around
  them. The `roads` step (section 6) puts our own pass over those textures after `terrain`: the share of each texel a road
  covers, from `landcover/road.npy`, is drawn one to three texels wide so that it stands out from the ground beside it:
  over dark ground in the colour of dry trodden earth at `pale` times that ground's luminance, over light ground at
  `ratio` of it (`lod-settings.json` `roads`). Skyrim's roads are dark lines on pale tundra; Black Marsh's map ground is
  itself nearly as dark as such a line, and a dark road there cannot be seen. The texture is written uncompressed with its
  eight mips; the step's own check refuses one that is not square with its full mips. A change of its numbers is judged on
  the game's own map: put the made textures in the game's Data and start the game anew (it reads a map texture once a
  session), then look at both zooms, at noon and in the morning;
- trees: standard tree LOD is hidden on the map (dyndolod.info Help/Ultra-Tree-LOD: "By default the map shows object LOD
  from LOD level 16, so billboard trees at that level can appear"). So the `dyndolod` settings tick Ultra
  (`dyndolod.tick`, which `lod.ps1` ticks beside the unticks) and the plan writes a tree rule for each planned tree's
  model: `Billboard1` at LOD4, LOD8 and LOD16 when it is leafy, `None` at LOD16 when it is bare (a model path or editor
  id with leafless, leefless, dead, dry, twig, trunk, stump or snag: `lodplan.BARE_TREE`), the bare rules written above
  the leafy ones and both above the object rules. The mangroves are leafy trees;
- the trees' crowns: a billboard is two upright cards crossed, and the map's camera, high and tilted, sees every one as a
  cross; all six of DynDOLOD's billboard kinds are upright cards. So at level 16 each leafy tree wears a crown
  (`maptrees.py`): a low uneven roof wearing the tree as drawn from straight above, over cards that end under it and wear
  the tree from the side, 4 to 10 triangles, all made by code from the tree's own model and leaves, on one shared texture
  whose smaller copies keep each crown's cover. A crown bare in its middle from above is filled with the tree's own
  leaves; a star of fronds is a palm and is right. `lod.sh edit --crowns` makes the crowns of every kind the kept export
  draws as a billboard, writes them into that export's level-16 column and makes the level-16 tiles that hold one:
  levels 4 and 8 keep the billboard, which is seen from the ground. The crowns are stored with the far landscape's record
  (`made/crowns/`); a new kind gets its own with the edit that brings it. Judge a change to them in the preview from the
  map's angles, a lone tree and a wood at both zooms, by a reader told nothing: a cross, a star of cards or a ring is a
  fault. The trees come on top of the block budget below, which holds buildings and rocks;
- buildings: a kit city's merged squares first (section 1), at all three levels; then a place's large statics (the `PLACE_MAGNITUDE` rule: a house, a tower, a temple, a hull) are drawn at LOD4,
  LOD8 and LOD16 by their full-model rule; a place's building under that floor (a hut, a small house, a wall run, a
  gate, a watchtower: a building word in its model path, from 450 units across and 100 high; never a boat, dock,
  tent, post, rock or plant: `lodplan.is_building`) and a large one the LOD4 budget refused are drawn at LOD16 alone,
  by the full model when the block has room, else by a derived LOD model (`lodmodels.py`, shrunk to the room left),
  owed until it is made. Every block is held to Tamriel's own LOD16 p90, measured from its 48 LOD16 `.bto` (p50 4,301,
  p90 14,748, max 24,508 triangles; Whiterun's block carries 20,323, Riften's 10,827 to 15,818: `lodplan.BUDGET[16]`).
  Largest first, so a block past the budget drops its smallest buildings first. A place's landmarks keep their own
  LOD16 rule. A place with nothing at LOD16 is bare on the map;
- a place's building with far models of its own (a kit's `<model>_lod_0.nif`), which DynDOLOD draws at LOD4 alone, has that
  model at LOD16 too where its block has room (`lodplan.own_on_map`);
- a place's large building whose full model does not fit its LOD16 block is drawn by a light far model of its own, near and on
  the map, so that no large building is left off for another's detail (`lodplan.far_levels`); what only a quest shows takes no
  room there, and only small pieces (a shed wall, a hut's entrance) are left off a full block;
- a place's Hist, whose model trees of the forest have too, is drawn as such a tree is: its billboard at LOD4 and LOD8, its
  crown on the map (`lodplan.stand_ins`). One a quest changes (living, sick, dead on one spot) is drawn once, since a tree
  stands there whatever the quest has done; a thing that is there only after a quest has no far form;
- the check: `mapcheck.py`, part of `lod.sh check` (alone: `lod.sh mapcheck`), reads the laid LOD16 object tiles and LOD32
  textures and fails when a leafy tree wears crossed cards, when a block's leafy trees, a place's planned buildings or a road that stands out from its ground are not in them where
  they stand in the world; and it fails by name for a built place with no building on the map, and for a building or a Hist of
  a built place that the plan leaves off it (`places_fault`; tents, boats, docks, walkways, rocks and what lies wholly under
  water are left off). The coverage reads LODGen's own export of this run for what was drawn at each level; with Ultra
  on, DynDOLOD writes no `BillboardsUsed` list, so one found on the machine is an older run's and proves nothing;
- the look: a still of the map in the game over a city, a wood and a road, closest and widest zoom, beside a still of
  Skyrim's own map (section 8).

### Far trees: their leaves and their height

A far tree looks like its full model when three things hold. Each is made by a setting or a table, and proved by a check.

- **Leaves.** TexGen makes a billboard's alpha fully clear or fully solid at 128, whatever threshold the model draws its
  leaves at. A leaf texture whose alpha lies under 128 is drawn whole close to and is gone from the billboard. Such a
  texture gets a row in `newworld/sources/flora/recolour.json` with `alpha_test` set to the threshold the models draw it
  at (read it from every model that uses the texture; they must agree): the leaves' alpha is raised over 128 and the
  full model draws the same texels as before. `stack.py stage` lays the file. The preflight measures every planned tree
  (`lodplan.leaf_kept`) and refuses one whose billboard keeps under half its leaves, naming the texture; it also refuses
  a machine whose laid leaf textures are not these.
- **No LOD model in its way.** With Ultra on, DynDOLOD exports nothing for a tree whose model has an LOD model it finds, by
  file name alone in whatever folder, whatever the rule: no billboard, no model, at any level. Those LOD models are bark without leaves (cypresses) or
  another mod's. Each is listed in `lod-settings.json` `dyndolod.ini.IgnoreLODMesh`; the preflight refuses a planned tree
  whose model still has one, and `lodmodels.py` never keeps a derived one for a tree's model.
- **Height.** The billboard hangs from the model's lowest point, so a tree with deep roots placed at three to ten times its
  size needs that depth scaled with it. Standard tree LOD (`.btt`) does not scale it and the tree hangs in the air by
  its depth times its scale less one; Ultra tree LOD (`.bto`) carries the billboard as a model that scales whole. So
  `Ultra` stays in `dyndolod.tick`. After each run `farheight.py` fetches the six blocks with the most such trees and
  fails when a tenth of them stand over 70 units (1 m) off their full models. Where it fails with Ultra on, the listed
  bases get LOD models of their own (`lodmodels.py`), never a change to where the trees are placed.

A far tree that looks wrong is first compared with the same tree close to. Where the close tree is right, the fault is
here; the plants are not touched.

**Every kind is counted.** `mapcheck.py` looks for up to 40 trees of every leafy kind the plan places, in the level-16 tiles
where they stand, each wearing its own billboard from the atlas; a kind under half found fails by name, and the count of
each is in `logs/map-kinds.txt`. Run it on the small world and again on the province. The kinds the small world lacks are
proven by the preflight before the make: rule, billboard list, model, leaves, no LOD model in the way.

**Bare or leafy** is read from the model's path and editor id (`lodplan.BARE_TREE`). A new tree caught by it, or one that
is bare and is not, is drawn and looked at once: "browntwigs" is a leaf texture's name, and its trees have golden leaves.

## 2. The worldspace rule

LOD is built for our worldspaces alone, never for another world in the load order. Ours are the mainland and the
two isles ([worldspaces](../../../docs/design/worldspaces.md)), read from the plan beside the world file
(`out/newworld/plugin/worldspaces.json`), and each tool makes all three in one run (`lod.ps1 -World A,B,C`). Each isle
has its own `.lod`, written by the plan from its scenery box. The mainland's
own LOD grid is the one it always was: the isles add only their scenery boxes. Each run holds each tool to the rule
and stops at the first breach:

| Tool | Held by | Checked by |
|---|---|---|
| xLODGen | Its world list: ours ticked (all three), Tamriel unticked | The step stops the moment a folder of another world appears under its output |
| DynDOLOD | Its preset file, written before every run with our worlds at 1 and every other at 0 | The preflight writes it the same way and reads it back; the step stops when a LODGen log of another world is written |
| TexGen | It has no world: it makes textures for the load order. Its preset's output path is written before every run, as DynDOLOD's is | Every planned billboard is found by form id; each tool's step fails when it wrote nowhere under its own folder |
| collect | Files of any other world in an output folder are dropped before the mod is laid | `mapdata.py check` on the laid folder's listing |

## 3. What an edit makes again

A tile of level 4, 8, 16 or 32 covers that many cells a side, counted from the world's south-west corner (its `.lod`).
The first four rows are what `farland order` works out from the edited cells; it writes every file by name.

| Files | The smallest remake | Which cells' tiles |
|---|---|---|
| Distant land meshes (`.btr`) | One tile: LODGen makes a single tile from the kept ground heights | Cells whose land, water height or land flags changed, at 4, 8, 16 and 32 |
| Distant land textures (`.dds`, `_n.dds`) | One tile's pair: xLODGen makes only the textures that are not in its output folder, so the rest are put there first | Cells whose ground or paint changed, at 4, 8, 16 and 32; a road's change, the level-32 pair alone (what the map draws) |
| Object tiles (`.bto`: far buildings, cliffs, trees, far grass; the map's level 16) | One tile: LODGen makes the listed tiles of a level from the kept export with only the changed things' lines rewritten | The old and the new cell of each changed thing with a far form, at 4, 8 and 16; the tiles over moved ground, which cuts the triangles buried in it, and of the things that reach into it; for paint, the level-4 tile (its grass) |
| Grass cache (`.cgid`) | One cell; it is no part of the far landscape itself, so an edit grows it for its level-4 tiles and throws it away | The cells of the edit's level-4 object tiles |
| Tree tiles (`.btt`) | None are owed: with Ultra on, far trees are in the object tiles | |
| Billboards, and the object textures and their atlas | TexGen has no smaller run than the whole; of its run only a new thing's billboard is taken. The atlas is never made again: every tile's texture places are read from it. A new thing's texture is drawn from its own file | Only for a thing new to the far landscape, or `--redo` |
| A new thing's lines in the export | DynDOLOD has no smaller run than the whole; of its run only the new thing's lines are taken | The same |
| DynDOLOD's plugins | None: none is enabled | |
| Derived LOD models | One model (section 1) | The tiles that draw it |
| The world map | Nothing of its own: the level-32 land and level-16 objects above | |

A thing with no far form (a plant drawn in the loaded cells only, clutter, a person, a marker) changes no far file.

## 4. The small world first

    tools/newworld/edit.sh small
    tooling/job_guard.sh run --gpu nw-lod-small -- infra/gpu-box/lod.sh selftest     # before the make
    tooling/job_guard.sh run --gpu nw-lod-trial -- infra/gpu-box/lod.sh trial        # before an edit
    tooling/job_guard.sh wait <the job>

The small world is one 16 by 16 cell block of the real one with one of everything the plan has a rule for,
written by the real writer (the skill `world-build`, section 6), with a test isle `ArgoniaTestIsle`, so an isle's distant land
is made and checked too. It runs under its own names (`ArgoniaSmallWorld.esm`, `out/newworld-small/lod/` here,
`C:\argonia\lod-small\` there) with a game folder of its own (hard links to the game's Data without our far landscape), and
never writes the profile, the game's Data or the real far landscape. It is thrown away, so it is made again freely.

- **`lod.sh selftest`** makes it whole (preflight, prepare, terrain with the mesh pass, TexGen, DynDOLOD with the rules and
  LOD models, collect, check, coverage). Each step that ends green is recorded on the machine with its code. A step
  proven for today's code and standing is skipped.
- **`lod.sh trial`**, asked before an edit, runs the selftest and then proves the edit with the edit's own code:
  1. the small world's landscape is recorded as made, and its map's trees get their crowns, read back in the tiles;
  2. edit 1: one far thing moved, on ground raised in its cell;
  3. edit 2: one base drawn by its billboard, made anew by the tools' own run, as a thing new to the far landscape is;
  4. the edited world made whole, and every land mesh and texture compared byte for byte, and every object tile of the
     two edits thing by thing: LODGen does not give one tile twice alike (grass kept by chance, a few buried triangles
     more or fewer), so a tile is right when every corner of one stands in the other and the grass is as many
     (`farland.alike`). An edit that changed another file stops at 2 or 3.

  Only this run can settle five things, each measured or documented off the machine so far (the LOD design, "What each tool
  makes alone"): xLODGen making an area's missing textures alone; LODGen's tile limits on DynDOLOD's own export under
  Windows; the new thing's lines and lists taken from a second DynDOLOD run; a billboard taken from a second TexGen run;
  the square of cells FasterNGIO grows. Where it fails, the comparison lists the files: mend `farland.py` or `lod.ps1`, and
  run it again.
- Run the selftest and the trial whenever `lod.sh`, `lod.ps1`, `pscheck.ps1`, `lodkeys.py`, `farland.py`, the plan's code
  (`mapdata.py`, `lodplan.py`, `lodmodels.py`, `maptrees.py`, `niflod.cpp`, `lod_models.json`, `NewWorldMap.cs`), `lod-settings.json` or a
  tool changed: the selftest before a make, the trial before an edit; each refuses code it has no proof of. `lod.sh keys` prints the code as it is beside what is proven. This proves code; it never makes a file of the
  real landscape again.
- `lod.sh selftest pass` runs our mesh pass alone over the standing terrain output;
  `LOD_FORCE=terrain SELFTEST_STOP=<seconds> lod.sh selftest prepare terrain` stops the terrain tool part-way, and
  `lod.sh selftest prepare terrain` then carries the run on.
- After changing `lod.ps1`, read it with the script checker first (`pscheck.ps1 -Files <path>`; PowerShell 7's
  Linux archive, unpacked in your scratch folder, runs it here).

The small world holds no place, so its plan carries probes (`lodplan.py probe_row`, made at fixed ids by `NewWorldMap.cs
Probe`, never in the province's file): `ANW_LodProbeLandmark`, a landmark whose model is the block's most-placed
billboarded tree's; `ANW_LodProbeSquare`, one merged square of a city; and the four mangroves at the scales the province
places them. The coverage reads each at every level it is planned for.

### The map of the small world

The checks read files; the map is what the player sees. Before the one make, the small world is opened in the game:

1. Run the selftest with `SELFTEST_KEEP=1`, so its laid folder stays.
2. `lod.ps1`'s laid folder and `ArgoniaSmallWorld.esm` are laid beside the real profile with the agents' hand plugin, a new
   start by the console (`coc <a small world cell>`), never one of the owner's saves.
3. The map at its closest and widest over the city square, a wood and the mangroves; then a mangrove and a cypress close
   to, and from beyond the loaded cells (over 12,000 units, with a clear line to the crown worked out from the height map
   first), the far landscape on and off: leaves, height, footing.
4. The far grass from eye height (section 1, Grass) at an open stand.
5. The small world has no road field: the province's own LOD32 textures, put through the roads pass, are laid for the
   real world beside it and looked at on its map.
6. The console's `cow ArgoniaSmallWorld <x> <y>` reaches a cell outside the world's border only with
   `bBorderRegionsEnabled:General` at 0 (`setini` from a `bat` file: the hand tool cannot type the colon).
7. All of it is taken out again, and the profile is set up as it was.

What the small world cannot prove, so what the one make still risks: memory and time at the province's reference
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

- the world file is settled (`tools/newworld/edit.sh settled` exits 0; the skill `world-build`, section 5,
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
- each step's code, and the edit's, was proven on the small world (section 4).

A far landscape made over the copy the machine holds while main has moved on (the places or the world file made again
since the last update, not yet checked) runs pinned. Set three variables:
- `LOD_PINNED_WORLD=<the machine's world file sha256>`, in place of the settled check (both copies must be that file).
- `LOD_PLUGIN=<the plugin folder holding that file and its map/>`, so the plan is that file's.
- `LOD_PLACES=<the seal's ArgoniaNWPlaces.esp>`, from the checked game files the machine holds
  (`~/.argonia/state/seals/<key>/places/plugin/`).
Every make and edit refuses before any step when the local world file is not the machine's.
`stage` with `NW_LOD=1` reads the map, the LOD plan and the world file as `tools/newworld/edit.sh` left them and never
writes them.

A fault about the machine quotes what the machine printed, in place of the line the preflight wanted. A machine
that answered with no report at all gives one fault that says so. Mend every fault and run the preflight again: no
long step starts on a red preflight.

## 6. The one make

    NW_LOD=1 tooling/job_guard.sh run --gpu nw-lod -- infra/gpu-box/lod.sh stage
    tooling/job_guard.sh wait nw-lod

| Step | Where | What it does | Time |
|---|---|---|---|
| `prepare` | machine | The NewWorld profile laid fresh without our far landscape; the outputs already finished linked into Data again | 1 min |
| `terrain` | machine | xLODGen, then our mesh pass | 34 min, then 82 s |
| `roads` | build VM, over the machine's files | Our road emphasis (`tools/newworld/maproads.py`) over the level-32 land textures: fetched, recoloured, checked for size and mips, put back (none on the small world, which has no road field) | under a minute |
| `texgen` | machine | TexGen with our billboard files, then every planned billboard checked | 6 min |
| `dyndolod` | machine | The grass cache, then DynDOLOD (preset Medium) with our rule file and the derived LOD models, over the world file and the places plugin; LODGen's export copied out for the edits to come | 16 min |
| `collect` | machine | The outputs into the derived mod folder; the profile laid again with it | 2 min |
| `check` | both | Section 7 | |
| `made` | both | Every file's digest, what stood in every cell and the tools' exports recorded (`out/newworld/lod/made/`), the files and the record stored (`nw/farland/` of the private bucket) | |

- Run it from the main tree. Never stop a `--gpu` job with `job_guard.sh stop`: it stops the machine.
- The make has one id, given at its start with the digests of the world file and the places plugin it is made over. **A
  stopped or failed make is carried on by the same command, over those same files**: what the machine finished is used,
  whatever code or setting was mended since. When the build has moved on, point `LOD_PLUGIN` and `LOD_PLACES` at the held
  copies. No lane that changes a source of the world file is started or landed while it runs.
- Save points inside a step, each marked the moment it is whole:

| Save point | Marked when | What is lost by a fault after it |
|---|---|---|
| each terrain texture | xLODGen has written it | Nothing: a stopped run is carried on, the newest textures made again, the rest skipped; meshes are written again (seconds) |
| `terrain-tool` | xLODGen says it has finished | Our mesh pass, the counts and the link: 82 s |
| `texgen-tool` | TexGen says it has completed | Our billboard check and the link: seconds |
| `dyndolod` | DynDOLOD's finish line | Leaving the tool, collect, check, made |

- TexGen and DynDOLOD keep nothing part-way: a fault inside either costs that run again (6 and 16 minutes).
  That is the worst rerun.
- `LOD_FORCE="texgen dyndolod"` runs the named steps of an unfinished make again, tool and all: for an output the checks
  show wrong, once its cause is mended.
- Once it is recorded, `stage` and `run` refuse, here and on the machine. `lod.sh made` finishes a recording that was
  stopped.

## 7. The checks after

- `out/newworld/lod/check.txt`, for every worldspace of `worldspaces.json` (the mainland and each isle): its
  `.lod`, its terrain at every level with each mesh's two textures (the mainland's every expected file), its
  object and tree LOD; then each world's DynDOLOD lists (billboards found, export rows), a world without them a
  fault; then the coverage over all the worlds' lists together: every base planned for a billboard has one in
  some world, every base planned for object LOD is in some world's DynDOLOD export
  drawn from the model planned, every rule of ours matched references; then the far forms: every billboard drawn
  is of a base the plan draws as a tree (another one is left from a base since dropped or renamed), made from that base's
  own model and of its size, and every base's own LOD model of its full model's size
  (`lodplan.far_form`); then the far trees' height against their full models (`farheight.py`: section 1, "Far trees").
  Exit 1 on any miss.
- `out/newworld/lod/logs/`: each step's log and the tools' message panes; `metrics/`: seconds and peak memory.
- A miss is mended at its cause: the plan (`lodplan.py`), a model, a rule, a setting. Before the landscape is recorded, the
  step that made it is run again (`LOD_FORCE`); after, it is an edit (section 10).
- A `note:` line of the coverage names a model DynDOLOD found LOD models of that the list lacks: add it to
  `tools/newworld/world/lod_models.json` in its sorted place, so the plan gives its bases no rule of ours.
- **`lod.sh check-made`**, at any time after: every far file on the machine is as it was made or as its edit left it; each
  that is not is listed, exit 1. `lod.sh restore` puts those back from the store. A file nobody edited is never made again
  to mend it.
- Findings beyond the checks are weighed by what the player would notice (the skill `world-build`, section 4).

## 8. Deploy, read-back, walk

- Every step that writes game files on the machine or starts a program there (`lod.sh send`, `deploy`, `preflight`, `run`,
  `survey`, `selftest`, `trial`, `edit`, `made`, `check-made`, `restore`, and `stage` with `NW_LOD=1`; `deploy.sh`; `places_deploy.sh`) asks one guard first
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
  this skill's files and the machine's copy of the world file). It passes in full before the owner is asked to walk.
- A choice by look (a setting, a density, a billboard) is settled by A/B pairs of one LOD block in the game:
  1. Swap the block in the derived folder, `C:\argonia\ours\derived-NewWorld\argonia-newworld-lod\Meshes\terrain\<world>\Objects\`.
     Put the made block back after (`lod.sh restore`). Never swap it in the game's Data: each game start
     lays Data again from the derived folders by hard link (`stack.ps1`), which undoes a hand edit there without a word.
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
- The one make is about 1 h 40 min of machine time, the selftest 13 minutes, and the trial two selftests and two edits.
- The three tools have no unattended mode: each is driven by window messages in the desktop session. An unknown
  pop-up stops the step and is named in its log; add it to the known list in `lod.ps1` with its answer only when the
  tool's documentation gives the answer.

## 10. An edit

What an update of the play machine carries is edited by the update itself (`lod.sh catch-up`: the plan and the far models of
what is new, then `edit --moved`, then the map check); what it could not edit is the first line of the update's summary. By
hand, for a change of the plan or a look:

    infra/gpu-box/lod.sh moved
    tooling/job_guard.sh run --gpu nw-lod-edit -- infra/gpu-box/lod.sh edit --moved --why "<what was changed>"
    tooling/job_guard.sh wait nw-lod-edit

1. **Change the world or the place first**, by the skill that owns the change, and have the new world file and places plugin
   on the play machine.
2. **`lod.sh moved`** (no machine) lists the cells whose ground, paint or far things are not as the far landscape was made,
   or that hold a place's building or Hist the plan puts on the map and the made tiles do not.
   Read it: a cell listed that nobody edited is a fault of the world's own files, looked into there, never carried into the
   far landscape by an edit.
3. **`lod.sh edit`** with `--why` and one of:

| The edit | The words |
|---|---|
| Every cell that differs | `--moved` |
| Some of them now, the others by an edit of their own | `--cells ArgoniaBlackMarsh:12,-40 ... --kind ground\|paint\|things` |
| The road field or its emphasis over some cells | `--cells ... --kind road` |
| A far model edited in place (a derived LOD model made again) | `--model <the model's path>` |
| The map's trees, from crossed cards to their crowns (once, after the make) | `--crowns` |
| A base the tools drew with another far model than its row of the plan | `--planned <the base's editor id>` |
| A billboard, a leaf texture or a rule of a base wanted anew | `--redo <the base's editor id or plugin:form id>` |

It writes the order (`out/newworld/lod/edit/edit.json`: every file it will make), sends the game files, makes the ordered
files beside the made landscape (a thing new to it first costs one TexGen and one DynDOLOD run, of which only its lines
and billboard are used), lays those files alone, then reads the digest of every far file on the machine: one changed,
lost or added outside the order stops it by name and nothing is recorded. Then the record takes the edit and its files
are stored.

- A stopped edit is carried on by `lod.sh edit resume`, from the step it stopped at, over the same game files.
  `lod.sh edit drop` gives one up that has laid nothing.
- A new setting, tool or rule is used by the next edit's files alone. Where the owner wants it seen everywhere, that is an
  edit over everything it reaches, ordered for that reason.
- A changed map box, marker, teleport or cell name changes no far file: `lod.sh map-only`.
