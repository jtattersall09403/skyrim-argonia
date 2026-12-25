# Starting from a bare shell

A room with nothing in it but its shell: a kit-built room (the owner's city kit, taken in by `place-kit-interiors`) or
a room made new from a kit (`place-kit-rooms`). Every thing in it will be ours. Where the loop of
[place-interiors](../SKILL.md) differs:

- **Step 1, the whole place.** The kit's own records say what the building is and which cells make it: `room.json`
  in the kit's room folder (name, brief, operator, services; where the kit writes them, `uses`, the parts of the room by what is done there, and
  `built`, for whom and by whom), `kit_intake spots <room folder>` for its reserved
  spaces by role (berth, wake, a station such as "baking station"), `python -m tools.places building <place> <room>`
  for its floors. The kit's labels and briefs are its agents' notes: a built thing is staffed first, then an empty
  pitch is made up from kit pieces. Kit signs, doors and lights stay exactly as the kit built them.
- **Step 2, the room plan.** The parts sit where the kit's views and reserves put them; where the kit gives none, the
  spots are learnt from makers' rooms of like shape and use (`spots`, which falls back to learnt maker spots).
- **Step 4, studies.** From the empty room: `study` renders each kit view with nothing of ours (`--view Hearth`).
- **Step 6, placing.** The layout starts from the kit's reserves (`fills`) and its datums (`kit:<role>`,
  `check:<name>`, `view:<name>`); every other group is a maker's arrangement on a wall or in a corner.
- **Step 7, inspecting.** Against the studies only; there is no before.
- **The kit's lights** are inventoried and lit first (`place-light`, The fittings already there); new light only where
  the plan still needs it.

**Cost.** Everything is placed: a home of the census's middle is about a hundred things, in one layout file grown
group by group, checked whole each time.
