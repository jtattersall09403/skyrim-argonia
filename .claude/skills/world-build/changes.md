# Each kind of change: its source, its edit, what follows

An edit lays its kind's layers over its own cells or roads, in the order they lie, and nothing else changes in the world. `--also`
adds a layer where a change reaches further, `--not` leaves one alone. Where ground moves, nothing on it is laid anew: each plant, rock, sign,
cache, creature and small thing in the area is carried up or down with its own spot (a thing over water stays by its surface). Then the game's
files are written.

| Kind | The layers it lays, in order |
|---|---|
| `ground` | ground, the paint of hills and roads, mist, walking mesh; everything standing there rides with it |
| `hills` | hills, then as `ground` |
| `road` | that road alone: its place on the ground, bed, ground, plants (its roadside taken up and laid by the new line, the new line cleared, the old strip given back), pieces, kit road, verge, paint, signpost arms, walking mesh; everything else standing there rides with the bed |
| `plants` | plants, single things, walking mesh |
| `thing` | the things its new rows speak of, and no neighbour; walking mesh |
| `creatures` | creatures |
| `signpost`, `cache` | that layer, walking mesh |
| `dressing`, `mist`, `mesh` | that layer |
| `paint` | the paint of hills, the paint of roads |

"The far view" in the last column is the edit of the same area by [world-lod](../world-lod/SKILL.md), once the far view has been built. A place
beside the area is named by the edit where its ground would move, and stops it (SKILL.md, section 4).

## The ground and what stands on it

| A change to | Its source | Edit | Beyond the world file |
|---|---|---|---|
| A place's own ground, pad, bank, hollow, paint, paths | the place's `land.jsonl`, `paint.jsonl`, `paths.jsonl` (`place-site`, `place-change`) | the place's own | the place |
| Ground outside any place | a row of `newworld/sources/ground_patches.jsonl` (`world-ground`) | `ground` over the row's cell | the far terrain |
| A hill | the place's or road's row that shapes it (`world-ground`, The hills) | `hills` over its reach | the far terrain, trees |
| A road added, moved, or laid otherwise | the road table, its builder row, its level line, the pieces' rules (`world-roads`) | `road --road <id>` | the far terrain, objects; the Atlas |
| A road's paint alone | `tools/newworld/world/roadpatch.py`, `groundmosaic.py` | `paint --road <id>` | the far terrain |
| Plants of some cells: a flora set, a placing rule | `newworld/sources/flora/`, `tools/newworld/place/`, and a row of `newworld/sources/flora_patches.jsonl` naming the cells (`world-plants`) | `plants` over those cells | the far trees |
| One placed tree, rock or plant | `python3 -m tools.newworld.place edit` (below) | `thing` | the far trees |
| How a family of water plants meets the surface | a `water` row of `newworld/sources/placed_edits.jsonl` (`world-plants`) | `thing` over the cells that hold it | none |
| Creatures, hostile people, critters | a row of `newworld/sources/ecology_patches.jsonl` (`world-creatures`) | `creatures` over the row's cells | none |
| A signpost | `newworld/sources/signpost_patches.jsonl`, `tools/newworld/signposts.py` ([signposts](../../../docs/design/signposts.md)) | `signpost` | the Atlas |
| A region's small signature things | `newworld/sources/dressing/kinds.json`, `tools/newworld/dressing/place.py` | `dressing` over the cells | none |
| Mist, the sea's wave markers | `tools/newworld/world/mist.py`, `shore_sound.py` | `mist` over the cells | none |
| The walking mesh of some cells (a fault of the mesh itself) | `tools/navmesh/`, tried by its fast test first ([checks.md](checks.md)) | `mesh` over the cells | a place whose mesh joins them |
| The base's relief, water, landcover, paint, a region's ground colour or grass | the owner's order alone (`world-base`) | | |

**One placed thing.**

1. List what stands there: `python3 -m tools.newworld.place refs --cell CX CY` (or `--fid HEX`, `--at X Y`).
2. Append the edit row: `python3 -m tools.newworld.place edit remove|move|swap|add|restore --by <who> ...`. It validates the row; never
   write the file by hand, and never change a rule to move one thing.
3. `tools/newworld/edit.sh thing --why "..."`: it finds the rows no edit has laid yet and changes those things alone. A row over every thing of one base or
   family (`seat`, `drop`, `water`) names its cells with `--cells`.

A row whose thing no longer stands is printed `ORPHANED`: answer it with a new row or `edit restore`.

The owner's water edits are pulled, never typed: list the Atlas's `water_edits` and `water_paint` collections into a folder, then
`python3 -m tools.newworld.water_overrides_pull <folder>`. They reach the world only with his order for the base.

## Records: changed at their source, written out by `edit.sh write`

| A change to | Its source | Beyond the world file |
|---|---|---|
| Water's look or flow | `tools/ArgoniaPlugin/WaterBlend.cs` | |
| Weathers, light, sight, a region's air and sound | `newworld/sources/atmosphere/`, `newworld/sources/identity/regions.json`, `newworld/sources/soundscape/` (check: `python -m tools.newworld.identity check`) | the stack's files for height fog |
| Community Shaders settings | `tools/newworld/atmosphere_cs.py` | the stack alone |
| A shader mod | its row, by [mod-stack](../mod-stack/SKILL.md); a row of shader files alone is listed in `SHADER_ROWS` (`tools/newworld/worldfile.py`) | the stack alone |
| Music | `newworld/sources/music/`, `tools/ArgoniaPlugin/NewWorldMusic.cs` ([music](../../../docs/design/music.md)) | the stack where the sound files change |
| Items, recipes, the forge | `newworld/sources/stock/`, `tools/newworld/world/smithing.py` | |
| Map data, teleports | `tools/newworld/world/mapdata.py`, `tools/newworld/teleports.py`; a marker, `world-markers` | |
| The travel menu | `tools/newworld/travel_menu.py` (its `check` holds every page to one row of buttons) | |
| An isle, a border, a pan box | `world-spaces` | |
| Where a new game starts | `papyrus/ARG_QF_MQ101.psc`, the start marker in `NewWorld.cs`; `python3 -m tools.newworld.start_check` names where it starts | |
| The name a creature kind shows | its row of `newworld/sources/ecology/bindings.json` (`world-creatures`) | the places' game files |
| A place's words, people, position or needs in the record | its record (`place-research`); the ground a need asks for is the place's own | the Atlas |
| A mod added, removed or reordered | [mod-stack](../mod-stack/SKILL.md) | the stack; what already stands keeps its record and model |
| The far view's plan | `tools/newworld/world/lodplan.py`, `lod_models.json` (`world-lod`) | the far view |
| The Atlas page itself | `tools/newworld/map_page.py` | `owner-pages` |

A tool that comes to write a file otherwise is proved by the file: written before and after on a copy, compared, each difference read.
