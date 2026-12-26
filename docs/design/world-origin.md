# The world's origin

Skyrim measures every place in a worldspace from its origin, and play goes wrong more than 64 cells from it
(docs/research/modding-skills/WORLD-ORIGIN.md; owner call #111). The source map's numbering put the whole province 79
to 258 cells south of the origin, so the origin was moved into the province. A move is a **relabel, never a
regeneration**: every stored world position gains (4096 dx, 4096 dy) units and every cell number gains (dx, dy);
heights, textures, landcover, plants, creatures, form ids and every other record stay what they are, and a cell's
content keeps its bytes under its new number. The offset is whole and even cells on each axis.

## Where it stands

The origin is at map cell (8, -166): `newworld/sources/world_origin.json` holds `shift_cells: [-8, 166]`, and the
province now straddles zero. The move of 2026-11-30 rewrote 2,433 files and proved 2,554 against the old ones moved.
The stages were **not** re-recorded as moved in the real run: the re-record refused on a glob (`needs/**/*` against a
file straight under the folder; mended in `rebuild.restamp_moved`), and the stages that read the mod stack run again
at the new origin in any case, with the magic, art and music rows that land the same day. So every stage runs again
once at the new origin, and the rebuild regenerates the world there. Identities, seeds, form ids, place ids and
shard order read the map's frame, so that run gives every placed thing the identity and form id it had; from then
on a stage run again with unchanged rules reproduces the same world at this origin. Checked on the relabelled
stores: 4,996 of 4,996 sampled flora identities are the ones the placement code computes at the moved positions, and
every ecology, critter, harvest and dressing id carries its cell in the map's frame.

The two isles beyond the origin's 64 cells, Aphon and Skeith, are worldspaces of their own, made from the moved world
file by a relabel step of the same kind: [worldspaces](worldspaces.md).

## The shape

- **One constant.** `newworld/sources/world_origin.json` holds `shift_cells`, the origin's offset from the map's own.
  `tools/newworld/frame.py` reads it. A map pixel turns into world units through it, so anything the build makes
  from map pixels follows it. Both numbers are even, because the scope, the regions and the database count map
  cells, and a map cell is two Skyrim cells. An odd offset is refused.
- **The map's frame for what must not move.** Seeds, placed references' identities and form ids, a place's id, the
  order shards are read in, and the climate's latitude bands all read a cell or a position in the map's own
  numbering: `frame.source_cell`, `source_map_cell`, `source_key`, `seed_cell`, `source_xy` and `source_path_key`.
  At a zero shift these are the numbers as they were. Measured on the small world, old code against new at shift 0,
  13,427 of 13,427 world-file records are byte-identical and every output matches.
- **Every store is relabelled, generated ones included.** `python -m tools.newworld.origin` edits each stored number
  as the text it is written in, with decimal arithmetic on the token and every other byte kept. Shards move to their
  new row names. The encoded navmesh is decoded and encoded again: each vertex becomes the float32 nearest the moved
  value. Each stage's digest of its own shards is made again exactly as that stage makes it. At a zero shift the
  remake writes nothing.
- **A move re-records the stages it relabelled (the design; see Where it stands for the real run).** Regenerating is not a relabel. Floating-point arithmetic on
  absolute coordinates is not shift-exact, and on the small world a regeneration after a move scattered about 30% of
  cells differently. So each step and built layer the move relabelled is recorded at its new numbers
  (`worldfile.restamp_moved`, `built.write`), but only on the proof made in the same run. Its outputs must be its old outputs moved by
  exactly the offset, every changed input must be a moved store, the database or the origin, and every output the
  move left as it was must hold no world position. The record says `moved: {by, from_key, proof}`. Any failure
  refuses, names the first cause and re-records nothing. The base's pin is made again the same way
  (`edit.sh pin-base --moved-by`). The world file, its map data and the read-back are then written from the
  relabelled outputs.
- **The navmesh is laid by a `mesh` edit over every cell, not moved** (decided by the lead, 2026-11-29). A place's walking mesh joins the world's
  round the place: it joins its own to it edge for edge, and that join needs the world's mesh to be the one the
  navmesh tool makes at the moved numbers. A relabelled float32 vertex differs from it by one float32 step, and the
  seams no longer link. So after a move the `navmesh` stage runs again at the new origin. The navmesh tool computes
  in float32 from the absolute grid corner, so the remade mesh is the old one moved in almost every record but not
  in all: over the province, 12,328 of 12,375 navmeshes have the same triangles and links with vertices within a
  float32 step, and 47 differ by a few triangles or links. On the small world all 196 match. The walking mesh is
  nothing the owner placed or sees, every place's own mesh is rebuilt at the final build anyway, and the place
  builds and checks after the move prove that people's stops, door arrivals and patrols stand on the remade mesh. A
  shift-exact navmesh tool (computing in cell-local coordinates) would buy exactness that nobody meets, so it is not
  made.

## Where the owner chooses it

The Atlas has a layer, **Worldspace limit**: the square of 64 cells each way that the game plays properly inside,
drawn over the map, starting at the recommended origin (`map_page.LIMIT_RECOMMENDED`, on the source map's numbering).
The owner slides it by its centre or an edge, reads the share of the province's land and the places inside and
outside, and presses "I want it here" with a note. Each press is one document of the Atlas's database, collection
`origin_choices`: `at`, `origin` (Skyrim cells in the world's present numbering), `origin_on_source_map`,
`origin_from_now`, `note`, `land_share`, `places_outside`. An agent reads them with the ArtifactData tool (list,
the Atlas's url, that collection); the newest is his choice. The shift to give `origin move` is minus
`origin_from_now`. A choice in the Atlas is not yet the owner's word to move: he confirms on the owner issue.

## Every store, and how the move treats it

Kinds: units = absolute world units; cell = a Skyrim cell (4096 units); map cell = 8192 units; px = a pixel of
Project Tamriel's map; index = a sample or row counted from a stored origin.

| Store | File or stage | Keyed by | How the move treats it |
|---|---|---|---|
| The origin | `newworld/sources/world_origin.json` | - | `shift_cells += (dx, dy)` |
| Map frame | `tools/newworld/frame.py` (`X0_PX`, `Y0_PX`) | px | derived from the origin; never edited |
| Terrain build (base) | `out/newworld/terrain/build.json` | units | `origin_world_x/y`. Its id and sha256 stay, because the heightmap is untouched |
| Heightmap and water rasters (base) | `terrain/*.npy, *.png`, `water_*.json/png`, `places_terrain.json`, `roads_terrain.json` | index, px | nothing |
| Landcover (base) | `landcover/legend.json`, `*.npy` | units, index | `origin_world`; the rasters stay |
| Land (base) | `out/newworld/plugin/land/manifest.json`, `cy+NNN.bin` | units, cell rows | grid origin, `cx0 cx1 cy_top cy_bottom`, the start marker, the shard names; the shards are renamed with their bytes kept |
| Paint (base) | `out/newworld/plugin/tex/manifest.json`, `cy+NNN.bin/.json`, `check.json` | cell rows | shard names and shards renamed; `check.json`'s `*_at` cells |
| Cells (base) | `out/newworld/plugin/cells.json` | `"cx,cy"` | keys. Cell form ids are by grid index (`idspace.py`), so they stay |
| Scope, margin, regions by cell (base) | `scope_cells.json`, `margin_cells.json`, `cell_region.json` | map cells | `(dx/2, dy/2)` |
| Flow cells (base) | `water_flow_cells.json` | cell | `cell` |
| Base pin | `newworld/sources/ground_base.json` | output digests | `pin-base --moved-by`: re-pinned only when the moved base, moved back in scratch, is the old pin to the byte; the offset and the old outputs are recorded |
| Database | `newworld/story/data/db/`: place, road_vertex, road_node, border_vertex, cell, place_encounter, terrain_build, map_frame | ids | `world_x/y`, map-cell `cell_x/y` and `x/y`, `origin_world_x/y`, the frame's origin pixel; prose stays |
| Placed and edited refs | `out/newworld/plugin/placed/flora/`, `out/newworld/plugin/refs/flora/` (`cy+NNN.jsonl`, `counts.json`, `edits.json`, manifests) | cell rows | `x`, `y`, `pos`, `cell`; renamed; `counts` keys; `shard_sha256` remade |
| Mist, creatures, critters, harvest, dressing | `out/newworld/plugin/refs/mist/`, `out/newworld/plugin/ecology/{,critters/,harvest/}`, `out/newworld/plugin/dressing/` | cell rows | `x`, `y`, `cell`; renamed; manifests' `shard_sha256` remade |
| Patched land | `out/newworld/plugin/patch/land/` | cell rows | as the land |
| Map, markers, teleports | `out/newworld/plugin/map/map.json`, `markers.json`, `teleports.json` | cells, units | boxes of cells; the LOD grid made again by `mapdata.lod_settings` from the moved bounds; `x`, `y`, `cell`, `place_cell` |
| Navmesh | `out/newworld/plugin/navmesh/build.json`, `check.json`, `navm/cy+NNN.jsonl.gz`, `navi.json` | cells, units, encoded records | relabelled by the move (box and spots; each NVNM's cell, vertices and grid bounds (float32 nearest the moved value), each NVMI's location and pathing cell; renamed; `sha256` remade. Its working files (`in/` rasters, `rows/`, `cache/`, `stitch/`) are removed), then the `navmesh` stage remakes the whole at the moved origin (below) |
| Held ground | `newworld/sources/terrain_held.json` | place, cells | `cells`; the npz cache under `out/newworld/terrain_held/` is cut again |
| Ground patches | `newworld/sources/ground_patches.jsonl` | cell | `cell`; the `verts` are cell-local |
| Place needs, ways owed | `newworld/sources/needs/*.json`, `newworld/places/ways_owed.jsonl` | place | `near.pos`, `at` |
| A place's files | `newworld/places/<id>/`: `place.json`, `arrival.json`, `paths walk quests paint people clear land .jsonl`, `spaces/exterior/refs.jsonl` | ids | every vector in the exterior (below); the land rows' cell; z, rotations and the source's frame kept |
| A room's refs | `spaces/<room>/refs.jsonl` | ids | a door's `to_pos` when it leads to the exterior |
| Agent edits, studio saves, notes | `agent-edits/*.json`, `edits/*.json`, `edits/notes.jsonl` | op, note | every exterior vector of every op, `before` and `after` alike; things' `pos`, the camera's `view.at` |
| The owner's autosave | `out/places/autosave/<place>.json` | place | as the saves (`--autosave`). His studio tabs are closed first |
| Walk and travel spots, the small world's block | `tools/newworld/teleports.py` (`WALK`, `SPOTS`), `tools/newworld/small/__init__.py` (`BLOCK`) | cells | written in the map's numbering and made the world's through the origin |
| The proving ground's centre and its station forms | `tools/questform/provingground/stations.py` (`SOURCE_CENTRE`, `centre()`), its forms `forms/pg*.json` | units | the centre written in the map's numbering and made the world's through the origin; the forms made again by `stations write` |
| Travel network, quests, talk | `newworld/sources/travel/`, `newworld/story/quests/`, `talk/` | place ids, anchors | nothing: no positions |
| The world file and its map data | `out/newworld/plugin/ArgoniaNewWorld.esm`, its stamp, checks, `.lod` | records | written again by the `esm` stage from the relabelled outputs |
| Place builds | `out/places/bundles`, `shards/*/plan.json`, `nav/` | cells, units | made again: the ground bundles extracted from the moved world file, then each place built from its moved files |
| Atlas, story explorer | `out/newworld/map/`, the explorer | px, units | made again and republished |
| LOD | play machine `infra/gpu-box/lod.sh` | cells | made again whole from the moved world file |
| Prose and history | `timelog.jsonl`, `why` and `summary` text, playtest transcripts | words | left as written: a record of the past |
| Skyrim saves | the play machine's Saves folder and their copies in the bucket | binary | cannot be converted: a save holds the cells' form ids and grid and every changed reference's position. A new game is needed |

What lies in the exterior. A row's space is the nearest enclosing `space`. A place's own rows, and the rows of
`spaces/exterior/`, are the exterior unless they say otherwise. A door's or a room link's own `space` names where it
leads, and its `arrival` lies on this side. A door's `to_pos` lies in its `to_space`. These never move: the fit's
`pivot` and a district's `at` (the source place's frame), a room's `cut`, a seat's footprint, rotations.

`tools/places/shift.py` is a different operation. It moves one place across the world: it moves that place's rows
by any vector, then lays them again on the ground they now stand on (its land and clear rows are dropped and made
again). The origin's move changes no place's ground. Every place moves with the world, and its land rows keep their
verts and change only their cell number.

## The proofs

- `origin prove DX DY --scratch <dir> [--autosave <folder>]` works on a hard-linked copy of every store. It checks
  the field rules against the data (the band proof, below). It checks that the
  stages' digests, made again unmoved, are the stages' own. Then it moves the copy and checks every file against the
  old one moved. A text store must match with its moved values blanked, every moved value must be the old one plus
  the offset, and the move back must be byte for byte. An encoded navmesh must be exactly the move made again from
  the old, with nothing but cells, vertices, bounds and locations differing when decoded. Finally it moves the copy
  back and compares.
- `origin move DX DY` is the real move: the same proof on the stores themselves, then the base pin and the stages
  re-recorded on it. `--small` applies it to the small world.
- `origin compare <before> <after> DX DY` compares two builds of one world, the second moved. Every file must be
  identical or differ by the offset, and every record of the world file must be identical or differ only in moved
  fields (decoded for NVNM and NAVI).
- `origin extent DX DY`: land cells, places and regions within 64 cells after the move.
- Tests: `tools/tests/test_newworld_origin.py` (each store's mover, the encoded navmesh, the map's LOD grid, the
  digests, the proof on fixtures, the frame at an origin the test sets, never the live one, the band proof's
  refusal, and that every position the field lists name lies inside the world's extent on the committed data) and
  `test_newworld_ground_base.py` (the moved pin, and the re-record with each of its refusals).

## A later move

The stores' field lists are the rule of which numbers are positions. The **band proof** was a second, independent
check that the lists are complete: while the world lay wholly south of y = -300,000, every number in that band was a
world y, so each had to be one the move changes, and no file the stores leave could hold one. That holds only while
the origin is the map's own (shift 0, 0), so it served the first move alone. The world now straddles zero, a
position is no longer told by its size, and the band says nothing.

So `box_check` and `rebuild.restamp_moved` refuse for any origin but (0, 0) (`origin.band_refusal`), saying the
band proof is void, and no move runs until a new independent proof of the field lists is written and the refusal
is replaced by it. The check is never skipped. What is still checked at any origin
(`origin.field_extent_check`): every x and y the field lists name lies inside the world's extent, the map image with
a cell of margin.

## Rehearsal and the real run

The rehearsal's results and times are in docs/phases/owner-108.md (row W1). The runbook is the skill
`world-base`, Moving the world's origin. Row Z1 holds the steps the lead runs on the owner's word.
