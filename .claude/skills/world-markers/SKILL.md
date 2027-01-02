---
name: world-markers
description: The world map's markers - which places have one, of what type, name, spot and drawing, laid by the marker plugin over the world file, and the lists in Argonia.esp that name them. Use when a place's map marker is added, moved, retyped, renamed, redrawn, hidden or reported missing or in Skyrim's own drawing, or when a new place needs its marker.
---

# The world map's markers

The map's lettering, like every screen's, is [interface-look](../interface-look/SKILL.md)'s.

Which places have a marker, and of what type, is `tools/newworld/world/mapdata.py` (`MARKER_TYPE` by kind, `MARKER_TYPE_OF` by
place); it stands at the place's arrival (`place-streets`). A change there reaches the game by the marker
plugin laid after the world file, as Dawnguard and Dragonborn add markers to Tamriel: `ArgoniaMapMarkers.esp`, kept as Spriggit
YAML in `plugin/ArgoniaMapMarkers`.

**What the plugin holds** is what the built world file lacks and nothing else: a new marker as a reference of its own, a changed
type or a missing persistent flag as an override of the world file's reference by its form id, each in an override of its worldspace and persistent cell copied
from the world file. Its description carries the world file's sha256, so it stands over that file alone.

## Change a marker

In the lane, after the change (`ARGONIA_NW_ROOT=<main tree>` in a worktree):

    tooling/job_guard.sh run markers -- bash tools/ArgoniaPlugin/plugin.sh markers
    tooling/job_guard.sh wait markers

1. It makes the map data fresh from the places in a scratch copy, writes the plugin, serializes it into the YAML, round-trips it
   clean and checks the world file and the plugin together; it ends "the world file and the marker plugin hold every marker as the
   places give it".
2. Commit `plugin/ArgoniaMapMarkers` and `plugin/ArgoniaMapMarkers.formids.json` with the change. A place's form id there is never
   changed or removed.
3. `bash tooling/map_check.sh <the lane's tree>` exits 0 with no `owed:` line. Any `FAIL` line is a marker the world file
   already holds that the change moved or dropped: mend it in the change.

`tools/newworld/edit.sh write` ends by writing the plugin over the world file it wrote; where that file holds every marker, the plugin holds no
record.

## How a marker is drawn

- The map draws SkyUI's `interface/map.swf`, which takes its markers from `interface/skyui/mapmarkerart.swf`: a marker of type
  number n shows frame n + 1, and 80 frames on while undiscovered. Ours is that file with our drawing on every type a place of ours
  can have, both states: one glyph a type in `newworld/art/map-markers/<Type>.svg`, bone fill, dark rim at the 'between' edge and a
  narrow glow.
- To change one, or to give a type its first: the glyph's SVG, its number in `NUMBER` (`tools/newart/mapmarkers.py`), then

      python -m tools.newart.mapmarkers check             # it reads as a fill at map size
      python -m tools.newart.mapmarkers build && python -m tools.newart.mapmarkers built
      python -m tools.newart.mapmarkers drawn <folder>    # the built file's markers in one picture: look at it

  `built` reads the file as the map does and fails on any type of `MARKER_TYPES` that would show Skyrim's drawing.
- The map's cursor is drawn with them: `newworld/art/map-markers/cursor/Pointer.svg`, its point at the upper left, made by
  the same build into `interface/cursormenu.swf` (`tools/newart/mapcursor.py`) as large as Skyrim's arrow and with its
  point on the arrow's; `built` fails when it is not ours. The game has that one cursor for every menu, so the file holds both, and our plugin
  `skse/ArgoniaLocalMap` shows ours over the world map and the arrow elsewhere. To change it, draw the SVG, build, and look at
  `python -m tools.newart.mapcursor sheet <file>.png`, which sets it beside the markers.
- The update makes the file, puts its folder in the set of game files and copies it. A change is on the play machine only when the
  update's log says `step mapmarkers`; a folder that is made and not in the set is printed `NOT IN THIS SET OF GAME FILES`.

## Records of ours that name a marker

- A record of ours that names a world-file marker by form id is written by the `markers` step too, since a new world file numbers
  its markers afresh: the settings page's lists, the FormLists ARG_CitiesOnMap and ARG_MapMarkersRetired
  (`python3 -m tools.newworld.settings_cities fix`, then `check`). Any other such record is added to the step the same way, never
  left to a seed run by hand.
- Every placed thing a list or a script of ours names carries the persistent record flag (0x400) in its last record, as each of the
  71 that Skyrim's own form lists name and each of its map markers does; standing in the persistent group is not enough, and a list
  read by `GetAt` crashes a new game on one without it. The marker writers set it (`NewWorldMarkers.Persistent`). After adding a
  list, or a thing to one, run `python3 -m tools.places.placed_links <world file> <Argonia.esp> <the marker plugin> <the places
  plugin> <the scenes> <the quests>`: 0 faults, or no set of game files is made.
- A script never takes a list of world markers as a property: a save keeps the values a property was first given, so a game already
  running would keep an old list. The script reads the list as a FormList record by `Game.GetFormFromFile(<id>, "Argonia.esp")`
  each time it runs.
- The flags a save holds of a marker (its visible flag among them) outlast any list that dropped it. So a marker a list once showed
  goes in the retired list, which the script passes to `ArgoniaLocalMap.HideIfUnfound` to hide it again unless the player found it.

## How it reaches the play machine

The shared test's map check (`tooling/map_check.sh`) makes the map data fresh from the places and reads the world file and the
marker plugin together against it.

| What it reads | What it means |
|---|---|
| a marker either file holds | present |
| a marker neither holds | listed `owed:` to the marker plugin, never a fault: `plugin.sh markers` writes it |
| a marker the built map data holds and the world file lacks or has wrong | a fault, said first by the update: cured by `tools/newworld/edit.sh write`, never by hand |
| the plugin written over another world file (its key), a record that is no worldspace, cell or map marker, an override that is not the world file's own record, a marker in both files | the plugin's own faults: it fails |

The update carries the plugin with the places' game files: the shared test builds it from its YAML (`plugin.sh markers-esp`) and puts it
into the checked game files only when `plugin.sh markers --check` passes against the world file it sends, and the copy lays it at
`ours/newworld/ArgoniaMapMarkers.esp`, straight after the world file (stack.ps1). A plugin added to or moved in that load order
(`$OursPlugins`, and start_check's copy) is changed together with every test that pins the list, run whole before landing:
`pytest $(grep -rl stack.ps1 tools/tests tooling/tests)`.
