# Starting from a bare shell

A room with nothing in it but its shell: a kit-built room (the owner's city kit, taken in by `place-kit-intake`) or
a room made new from a kit (`place-kit-rooms`). Every thing in it will be ours. Where the loop of
[place-interiors](../SKILL.md) differs:

- **Step 1, the whole place.** The kit's own records say what the building is and which cells make it: `room.json`
  in the kit's room folder (name, brief, operator, services), `kit_intake spots <room folder>` for its reserved
  spaces by role (berth, wake, a station such as "baking station"), `python -m tools.places building <place> <room>`
  for its floors. The kit's labels and briefs are its agents' notes: a built thing is staffed first, then an empty
  pitch is made up from kit pieces. Kit signs, doors and lights stay exactly as the kit built them.
- **Step 2, the room plan.** The parts sit where the kit's views and reserves put them; where the kit gives none, the
  spots are learnt from makers' rooms of like shape and use (`spots`, which falls back to learnt maker spots).
- **Step 4, studies.** From the empty room: `study` renders each kit view with nothing of ours (`--view Hearth`).
- **Step 6, placing.** Every large piece goes to a reserve or a learnt spot first (`spots`, `fits`), then `put
  ... near` where neither serves.
- **Step 7, inspecting.** Against the studies only; there is no before.
- **The kit's lights** are inventoried and lit first (`place-light`, The fittings already there); new light only where
  the plan still needs it.

**Cost.** Everything is placed, so the finder's strokes are the bill: a home of the census's middle is about a
hundred things, most of them small and laid in groups by `on` and `--beside`, which cost less than a large piece's
`put`. Plan a whole level before placing it, so a level is one session.
