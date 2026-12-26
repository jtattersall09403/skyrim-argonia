# Thorn: state (26 December 2026)
**Bar (the owner, 25 Dec):** the built place (outside, inside, dressing, furnishing) at 90; everything else at 100 with no known gap.

**What it is.** The saltrice city, built whole by the city kit: outside at kit 2da671fb (export 5cda0060), 87 rooms at kit
15cb4b82 (`export/thorn-rooms` aa85b62e). Water 0. Fort Thornmoth is a kit and a place of its own; the ground cells 46,41 46,42
47,42 and 47,43 are the fort's.

**Figures.** Outside 94, rooms 93, furnishing 100 (87 of 87 rooms), dressing 90 (52 of 58 spaces; under it: WestRim, QuestBerth,
ClaimsStair, LowerPass, UpperPass, EastWalk). People, routines, services, quests, ground, doors, life 100; build 99.

**Last checks, 26 Dec.** Build thorn-b13 written. Its walking mesh: 155 people, 1,529 spots, 19 off; all 19 cured by three rows
of `walk.jsonl` (stilt 16's deck, the west stair of Canal23, the passage of Canal04Return1), each proved on the mesh of its own
room or cell, not by another build. Draft check of nine rules: 0 left. `serves` 0 faults. Stock rules 0 breaks. Boatman and bench of
quest 7 on the mesh; the Gallery House's key is in the game file. 424 idle markers for 117 residents.
**Not run:** a built check since those cures. The last one (26 Dec 08:20Z) was green on 18 of 27; each finding of it is cured or accepted
in the files. `people_mesh` has not been read on a build that holds the three joins. Both are read on the next build of Thorn.

**Next, for the next session.**
0. On the first build that holds 8b0b46dcb7: `people_mesh thorn` (0 off expected), then `check thorn`.
   **Owed to the world file:** cells 49,40 and 50,40 (41 doors) are Fort Thornmoth's in `map/locations.json`, so their ways out read
   the wrong place. `mapdata.place_locations` now gives them to Thorn (0 name faults on its table). The next world change runs `map`,
   then `esm` (`tools/newworld/rebuild.sh`); then build Thorn and the fort, `draft check thorn --only doors`: 41 to 0.
1. The kit's last outside export 14dd3559 (kit 161c4dd5, 194 models changed) as one intake (`placing same-rooms`, then the intake
   checks). ARGThoCurtain20a's origin moved 26 units north (its row in refs.jsonl); the HideStore hunter's sign hangs 1.6 m along its
   wall (reservations.json). See that no jar stands on the ritual pool (ARGThoDress_m2_m2a).
2. `python -m tools.places.placing rooted thorn --cure <ops.json>`: 46 beds for trees in paving, 104 climbers moved up, 457 plants
   taken up. The street figure is measured again after it and what falls short is filled.
3. The six spaces under the figure.
4. The arrival moment and two or three overheard town scenes: a small quest of the one form, the quest agent's.

**To furnish one room again.** A kit worktree at 15cb4b82 with its `.venv`; room.json and solids.json from the export's
`Data/<Room>`; `kit_intake.room_atlas(room.json, survey/placements.json, <our models>, work/Thorn/atlas/rooms/<Room>)`; then
`tools.places furnish thorn --from <rooms> --rooms <Room> --part rooms`. Canal04's list: `newworld/sources/furnish/thorn/Canal04.json`.

**Decisions.** `design.md`. The streets are dressed here, so a later kit export of the outside is taken without its street
dressing. The kit's 35 street lights are its own. Beds stand where the kit poses them. The room Hloris Dravel lets is the floor over
her own (Canal11_1); the Gallery House is the home for sale, its beds free on purpose. Seven guards stand their posts at all
hours, with no bed. No outdoor lamp casts shadows.
