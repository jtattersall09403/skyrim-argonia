# Starting from a bare shell

A room of the owner's city kit whose builder left no `furnish.json`: nothing in it but its shell. Whoever furnishes the place writes the file, in the kit's
checkout beside `room.json`, exactly as its builder would have ([from its builder's furniture](from-its-builders-furniture.md)); from there it is one of those rooms. What is read before writing it:

- `room.json`: name, brief, operator, services; where the kit writes them, `uses`, the parts of the room by what is done there, and
  `built`, for whom and by whom; its views, routes and check points;
- `python -m tools.places.kit_intake spots <room folder>`: its reserved spaces by role (berth, wake, a station such as "baking station"). Each reserve is
  filled by the piece it was kept for, and the parts of the room sit where the kit's views and reserves put them;
- `python -m tools.places building <place> <room>`: the floors and cells that make the one building.

The kit's labels and briefs are its agents' notes: a built thing is staffed first, then an empty pitch is made up from kit pieces. Kit signs, doors and
lights stay exactly as the kit built them; new light only where the plan still needs it (`place-light`).
