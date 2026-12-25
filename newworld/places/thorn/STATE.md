# Thorn: state

**What it is.** The saltrice city, built whole by the city kit and taken in with Fort Thornmoth from one draft: outside
`build/thorn-exterior` 9f3da1ce, rooms `build/thorn-interior` c79cb0e0. Water 0. `kit_stage` parts the draft into Thorn and
the fort; the ground's cells are shared out by `--pin thorn 204000 162500 --pin fort-thornmoth 194500 171000`.

**Done.** The outside with water in its four basins; 87 rooms with every street door paired; the ground and the country up
to the walls; the roads of the fort, Coldbrine and the toll gate; 151 people with homes, days, a spot each and, for all who
sleep, a bed; the watch of 38, day and night; 23 rooms furnished; quest 7's boatman and bench; the one Hist (the held
model) with its sap pool; the Owing by the south paddies.

**Last checks (24 December).** The lane check passes on every changed row; promises and stock have no fault. The build of
f21076b34 went through. On its mesh every person stands on walkable ground, apart from the three sleepers of Canal 23: one
of their beds was moved and the two stairs joined by `walk.jsonl` after that build, so the next build is their proof.

**Next.** Each hand-over is taken only when the kit's `tools/handover.py check` passes, by changed pieces:
1. the outside, `build/thorn-exterior` (its draft no longer holds the fort: leave the fort's rows on main alone);
2. the rooms, `build/thorn-interior` (its newest commit, not ea263cf3);
3. the fort as a kit of its own, `build/fort-thornmoth` (namespace `thornmoth`, keys 0F6000 on).
Then blocks, windows, the build, `people_mesh`, `kit_backs` and clean stills. Look then at the heap of ground against the
palace wall near 207800, 168190, which half fills a blind arch. Furnishing is the furnishing agent's.

**Furnishing: 25 per cent.** 23 of the 87 rooms are furnished, stocked and in these files. What stops it reaching 90: 55 rooms
wait for the kit's newer rooms to be taken in, about ten at a time, and are furnished as each ten comes in; nine more stand
in the next run.

**Decisions.** `design.md`. The kit's 35 street lights are its own, so `kit_lights --outside --write` is not run here.
Beds stand where the kit poses them, moved only to clear a wall, a stair or a walk. Two bunks of the Old Keep and one bed each
of Canal 18 and the West Forge are left out until those rooms are furnished; four guards sleep in the Practice Hall and
Mudreen in the Rented Room meanwhile. Seven guards stand their posts at all hours, with no bed.
