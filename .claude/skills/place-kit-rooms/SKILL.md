---
name: place-kit-rooms
description: Grow a room from a modular kit - a copied cell's entrance or part kept and extended by the kit's own halls, chambers and dead ends, measured from the pieces' geometry, laid on the kit's grid so every opening meets another or is closed, then the room's doors, light, navmesh and look as for any room. Use when a place or a quest needs a ruin, a cave run or a dungeon chamber that no source cell holds as it is, or a carried room must grow by a hall or a chamber.
---

# Rooms grown from a kit

A room is carried from a source wherever one serves (`place-rooms`). Where none holds what the place needs, a source
cell built from the same kit is copied, only the part that serves is kept (its way out among it), and the kit's own
pieces grow it. The copy brings the cell's lighting, sound and flags; the pieces are ours.

## Choose the kit and the cell

- The kit of the culture the record names, from the mods we hold; the Nordic one never for an Argonian space. A
  marsh ruin uses the Ayleid kit King of the Murkmire places (`AYLDInt...` statics: small halls `AYLDIntSmHall...`,
  large halls `AYLDIntLrgHall...`, the narrow-to-wide `...TransNarrow...`, `...DeadEnd...`).
- The cell to copy is one of that mod's interiors built from the kit, entered by a load door: its entrance and first
  hall become the room's way in. Find them in the source bundle (`out/places/bundles/src.<source>/spaces/<cell>`).
- One kit per room; two kits meet at the kit's own glue piece (a `TransNarrow` between small and large halls).

## Measure the pieces

`python3 -m tools.places.kit <mesh>... [--json] [--corner x,y --heading deg]` reads each piece's rendered geometry:
its **openings** (the sides a neighbour continues and the plane each lies on, with span and floor), the **cells** it
covers, its **pivot** (the mesh origin from its first cell's corner) and the grid's **phase**. Measure every kit;
never assume its module. Skyrim's Imperial halls sit on a 128 grid, pivots centred; the Ayleid large halls on a 512
module with a phase of 64 (`AYLDIntLrgHall01`: pivot [192, 256], openings at -192 and +320). A piece whose openings
disagree sits off the module on the kit's fine step (16 units).

## Lay the pieces

- Read the kept pieces' positions from the source cell; the room stays on their grid.
- Give each new piece a heading of 0, 90, 180 or 270 (clockwise from above, `docs/design/place-studio.md`,
  rotations: at 90 a `+Y` opening faces `+X`) and place it so its opening's plane lies on its neighbour's: `kit`'s
  `placed_at(piece, [x, y, z], heading)` gives every opening's world side, plane, span and floor.
- Check the whole room before laying it: `kit.unjoined(pieces)` lists every opening no other piece meets (opposite
  side, same plane, overlapping span, same floor). The room is laid when it lists nothing.
- Close every open side with the kit's dead end or a door frame and door; a cut copy's cut edge is closed the same way.
- Lay the pieces as rows of `draft.add` in the room (`space`, `pos` [x, y, z], `rot_z`, `base` the kit static, `why`)
  and run `python3 -m tools.places draft add <place_id>`, or by hand with `look <place> in <room> place <base>
  <x,y,z> --rot <deg> --why "<why>"` (`place-look`).

## Kit craft

- Every shell piece stays on the kit's grid and square to it: positions on the module (or its fine step where the
  kit needs it, never finer), headings in right angles (or the half of one its corner pieces use), level. A piece nudged goes back on the
  grid with what stands on it. `interiors <place> check` names a shell piece turned or tilted off the grid.
- A kit piece is used as what it is: never a pile of rocks for a stair, a floor piece stood up as a wall, or a
  chair bled through a wall to make a shelf. A shape the kit lacks is taken from a kit that has it, met at a glue
  piece, or named to the lead as a gap.
- One culture's kit and one wealth's furniture in a room (`place-dressing`, Furnishing a room); a second kit only
  where the place's story joins two (a cave dug into a ruin), at a doorway or a glue piece.
- Statics and rocks may be scaled within reason; a kit shell piece keeps the kit's scale, so its openings meet.
- A room is as large as the ground outside can hold it: a cave into a hill or a ruin under a mound is laid over the
  exterior's own relief (`place-rooms`, Fitting the building outside), deeper where the hill rises, before anything
  is furnished.

## Caves

- Cave walls are solid rock (only a mud or sand cave's floor gives): loose things stand on the rock, never in it.
  Beams, ramps, platforms and posts are structure and go into the rock at their ends, as a builder would set them;
  the boards of a platform barely, so the rock still reads as solid over them. A ramp or a dock's boards are seldom
  level: what stands on them is tilted to them.
- Rocks of the cave's own set add detail, never the exterior's rocks; the cave wall stays visible between them,
  at the density of the source's own caves of that set (compare one in `look --source <source> in <cave>
  overview`).
- The way in from the world is a doorless mouth where the source has one (the kit's black-door load piece), with
  a passage on to the next cave cell the same way.
- Size by chambers: a small cave holds one to four chambers between its halls, a medium three to seven, a large six
  or more, each in one cell; only a huge cave, or a part that needs water when the rest does not, takes a second
  cell. A mine's dig is a large chamber where it fits.

## Ruins and tombs

- A tomb or barrow descends from its way in (a stair down at the entrance) and keeps working downwards; a medium or
  large one ends in its great chamber.
- A tomb holds the dead and their offerings: urns on its altars, banners of its own people rather than tapestries,
  no rugs, shelves, crates, barrels or planters except where a story places them.
- A haunted room carries its sound (the source's acoustic space and sound markers, kept by the copy).

## Wrecks and flooded rooms

- A wreck holds no tapestries or rugs, and its shelves are not tidy: plates and bottles fallen and scattered.
  Only what a script holds afloat floats; everything else lies where it fell, on the hull's real surfaces.
- A flooded room's water height is the cell's (`place-rooms`, Cell settings), set to the same height against its
  door as the water outside; plants that grow to the surface break it, those that grow under it stay under.
- Bulk goods on a ship are secured: on shelves along the hull's posts, never loose stacks on the deck; a ship at
  sea creaks (its sound marker).
- A room laid at a tilt to match a wreck outside is tilted last, after it is furnished and its mesh walked.

## Make it a room

The door row's `room` copies the cell with a `cut` box keeping the entrance (`place-rooms`); the build meshes the cut
room's floor from what it keeps and what is laid (one island reaching every arrival). Lights with their fixtures
come from `place-dressing`; people, things and quest spots follow the usual steps.

## Look

`look <place> in <room> overview`, `walk` from the door to each end, `probe --all`. A joint that shows a seam, a step
or a gap is moved onto the grid, never hidden with a prop.

Checked by: `kit.unjoined` (nothing open), `probe --all` (holes, floating pieces), `interiors <place> check`
(shell pieces off the grid), the build's `doors` and `navmesh`
checks (each arrival on the room's mesh, one island), `playwalk --rooms`.
