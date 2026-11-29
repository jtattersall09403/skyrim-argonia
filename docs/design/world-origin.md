# The world's origin

Skyrim measures every place in a worldspace from its origin, and play goes wrong more than 64 cells from it
(docs/research/modding-skills/WORLD-ORIGIN.md; owner call #111). Our world keeps the source map's numbering, which
puts the whole province 79 to 258 cells south of the origin. Moving the origin into the province is a **relabel,
not a regeneration**: every stored world position gains (4096 dx, 4096 dy) units and every cell number (dx, dy).
Heights, textures, landcover and every record other than a position or a cell number stay byte for byte. A cell's
content moves with its new number.

## The shape

- **One constant.** `newworld/sources/world_origin.json` holds `shift_cells`, the origin's offset from the map's own.
  `tools/newworld/frame.py` reads it: a map pixel turns into world units through it, so the database (place
  positions, cells, roads, borders), the Atlas and everything else drawn from map pixels follow it when they are
  made again. Both numbers are even, because the scope, the regions and the database count map cells, and a map cell
  is two Skyrim cells. A move by an odd number is refused.
- **The map's frame for everything that must not move.** Seeds, placed references' identities and form ids, the
  order shards are read in, and the climate's latitude bands read a cell or a position in the map's own numbering
  (`frame.source_cell`, `source_key`, `seed_cell`, `source_xy`, `source_path_key`). At a zero shift these are the
  numbers as they were, so the build writes the same bytes. Under a shift, the rebuild places the same plants with
  the same form ids at the new numbers. Without this, a moved world would have different plants, different ids, and
  place clear rows that no longer matched.
- **The stores that hold copies are rewritten** by `python -m tools.newworld.origin apply DX DY` (the table below).
  A number is edited as the text it is stored as, with decimal arithmetic on that text and every other byte kept. So
  the move is exact, and a move by (a, b) followed by (-a, -b) gives the files back byte for byte.
- **Everything made from those stores is made again**, by the world rebuild and the place builds. Every stage after
  the base reads a moved store, so the plan shows it stale. That is the honest state: its output depends on the
  origin. Seeds and identities in the map's frame make the new output equal the old one moved.

## Every store, and how the move treats it

Kinds: units = absolute world units; cell = a Skyrim cell (4096 units); map cell = 8192 units; px = a pixel of
Project Tamriel's map; index = a sample or row counted from a stored origin.

| Store | File or stage | Keyed by | How the move treats it |
|---|---|---|---|
| The origin | `newworld/sources/world_origin.json` | - | rewritten: `shift_cells += (dx, dy)` |
| Map frame | `tools/newworld/frame.py` (`X0_PX`, `Y0_PX`) | px | derived from the origin; never edited |
| Terrain build (base) | `out/newworld/terrain/build.json` | units | rewritten: `origin_world_x/y`. The id and sha256 stay, because the heightmap is untouched |
| Heightmap, cliff, hillshade, water bodies (base) | `terrain/*.npy, *.png`, `water_bodies.json`, `water_classified.*`, `places_terrain.json`, `roads_terrain.json`, `check.json` | index, px | nothing: north-up samples from the build's origin, or map pixels |
| Landcover (base) | `out/newworld/landcover/legend.json`, `*.npy` | units, index | rewritten: `origin_world`; the rasters stay |
| Land (base) | `out/newworld/plugin/land/manifest.json`, `cy+NNN.bin` | units, cell rows | manifest rewritten: grid origin, `cx0 cx1 cy_top cy_bottom`, the start marker, the shard names. Shards renamed by row, bytes kept |
| Paint (base) | `out/newworld/plugin/tex/manifest.json`, `cy+NNN.bin/.json`, `check.json` | cell rows | shard names rewritten and the shards renamed; `check.json` `*_at` cells rewritten |
| Cells (base) | `out/newworld/plugin/cells.json` | `"cx,cy"` keys | keys rewritten; the records under them stay. Cell form ids are by grid index (`idspace.py`), so they stay |
| Scope, margin (base) | `scope_cells.json`, `margin_cells.json` | map cells | rewritten: `(dx/2, dy/2)` |
| Regions by cell (base) | `cell_region.json` | `"mx,my"` keys | keys rewritten |
| Flow cells (base) | `water_flow_cells.json` | cell | `cell` rewritten |
| Base pin | `newworld/sources/ground_base.json` | output digests | re-pinned by `rebuild.py pin-base --moved-by DX,DY`, which first proves the moved base moves back to the old pin's digests |
| Held ground | `newworld/sources/terrain_held.json` | place, cells | `cells` rewritten. The npz cache under `out/newworld/terrain_held/` is cut again |
| Ground patches | `newworld/sources/ground_patches.jsonl` | cell | `cell` rewritten; `verts` are cell-local |
| Place needs | `newworld/sources/needs/*.json` | place | `near.pos` rewritten |
| Ways owed | `newworld/places/ways_owed.jsonl` | place | `at` rewritten |
| A place's files | `newworld/places/<id>/`: `place.json`, `arrival.json`, `paths walk quests paint people clear land .jsonl`, `spaces/exterior/refs.jsonl` | ids | every vector in the exterior rewritten (below); `land.jsonl` cell rewritten; z, rotations and the source's frame kept |
| A room's refs | `spaces/<room>/refs.jsonl` | ids | only a door's `to_pos` that leads to the exterior |
| Agent edits, studio saves | `newworld/places/<id>/agent-edits/*.json`, `edits/*.json` | op | every exterior vector of every op, `before` and `after` alike, so an edit still applies to the moved files |
| Studio notes | `edits/notes.jsonl` | note | things' `pos`, the camera's `view.at` |
| The owner's autosave | `out/places/autosave/<place>.json` | place | as the saves (`--autosave`). His open tab is closed first |
| Database | `newworld/story/data/db/` (place, cell, road, border, encounter, terrain build, map frame) | ids | made again by the `db` stage from the map frame; never edited |
| Every stage after the base | placed and edited refs, mist, navmesh, map, markers, teleports, lod plan, ecology, harvest, dressing, the world file | cell rows, units | made again by the rebuild. Seeds and identities in the map's frame give the same content |
| Walk and travel spots | `tools/newworld/teleports.py` `WALK`, `SPOTS` | cell | written in the map's numbering and made the world's through the origin |
| Small test world | `tools/newworld/small/__init__.py` `BLOCK` | cell | the same |
| Travel network | `newworld/sources/travel/` | place ids | nothing: no positions; distances are read from the database |
| Quests, talk, story explorer | `newworld/story/quests/`, `talk/`, explorer | place ids, anchors | nothing: placements are anchors to places; the explorer is made again |
| Place builds | `out/places/bundles`, `shards/*/plan.json`, `nav/` | cells, units | made again: ground bundles extracted again from the moved world file, then each place built |
| Atlas | `out/newworld/map/` and its published page | px, units | made again (`map_page`) and republished |
| LOD | play machine `infra/gpu-box/lod.sh` | cells | made again from the moved world file. Its keys read the file's records, so every step runs |
| Prose and history | `timelog.jsonl`, `why` and `summary` text, playtest transcripts | words | left as written: a record of the past, never read as a position |
| Skyrim saves | the play machine's Saves folder and their copies in the bucket | binary | cannot be converted: a save holds the cells' form ids and grid and every changed reference's position. A new game is needed |

What lies in the exterior. A row's space is the nearest enclosing `space`. A place's own rows, and the rows of
`spaces/exterior/`, are the exterior unless they say otherwise. A door's or a room link's own `space` names where it
leads, and its `arrival` lies on this side. A door's `to_pos` lies in its `to_space`. These never move: the fit's
`pivot` and a district's `at` (the source place's frame), a room's `cut`, a seat's footprint, rotations.

`tools.newworld.place_shift` (`tools/places/shift.py`) is a different operation. It moves one place across the
world: it moves that place's rows by any vector, then lays them again on the ground they now stand on (its land and
clear rows are dropped and made again). The origin's move changes no place's ground: every place moves with the
world, and its land rows keep their verts and change only their cell number.

## The proof

`python -m tools.newworld.origin prove DX DY --out <a build> --repo <a tree> [--autosave <folder>] --scratch <dir>`
copies every store to the scratch folder. It checks the field rules against the data, moves the copy, and dumps
every position and cell number before and after. Each difference must be exactly the offset, and nothing else may
differ: each file is compared with its moved values blanked, and every shard that moves by name keeps its bytes.
Then it moves the copy back and requires byte-identical files. The field rules are checked against the data in this
way. While the world lies wholly south of y = -300,000, any number in that band is a world y, so every such number
must be one the move changes, every y it changes must be one, and no file outside the stores may hold one. The test
`tools/tests/test_newworld_origin.py` runs that check on the committed places, and runs each store's mover on a
small fixture.

`python -m tools.newworld.origin extent DX DY` gives what lies within 64 cells of the moved origin: land cells (a
cell with a height sample above the water), the places outside by name, and the regions.

## Rehearsal and the real run

The rehearsal and its times are in docs/phases/owner-108.md (row W1). The runbook is the skill `world-build`,
section 12, and row Z1 has the steps the lead runs on the owner's word.
