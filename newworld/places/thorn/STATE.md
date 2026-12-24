# Thorn: state

**What it is.** The saltrice city, built whole by the city kit and taken in with Fort Thornmoth from one draft: outside
`build/thorn-exterior` 9f3da1ce, rooms `build/thorn-interior` c79cb0e0. Water 0. `kit_stage` parts the draft into Thorn and
the fort; the ground's cells are shared out by `--pin thorn 204000 162500 --pin fort-thornmoth 194500 171000`.

**Done.** The outside with water in its four basins; 87 rooms with every street door paired; the ground and the country up
to the walls; the roads of the fort, Coldbrine and the toll gate; 151 people with homes, days, a spot each and, for all who
sleep, a bed; the watch of 38, day and night; the Dock Tavern furnished; quest 7's boatman and bench; the one Hist (the held
model) with its sap pool; the Owing by the south paddies.

**Last checks.** The rules life, doors, ways, lights, floating, promises, seat and rooms were run alone on 24 December and
their reds cured; the place's build has not been run since the outside of 9f3da1ce came in.

**Next.** The build, `people_mesh` and `kit_backs` on it. Then the kit's newer commits by changed pieces only: rooms
ea263cf3, outside 8ef21d4f. The furnishing of the other 86 rooms (the furnishing agent), then the outdoor goods.

**Decisions.** `design.md`. The kit's 35 street lights are its own, so `kit_lights --outside --write` is not run here.
Beds stand where the kit poses them, moved only to clear a wall, a stair or a walk. Two bunks of the Old Keep and one bed each
of Canal 18 and the West Forge are left out until those rooms are furnished; four guards sleep in the Practice Hall and
Mudreen in the Rented Room meanwhile. Seven guards stand their posts at all hours, with no bed.
