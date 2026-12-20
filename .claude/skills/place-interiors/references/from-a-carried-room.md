# Starting from a carried room

A room carried furnished from a source place (its maker's furniture, clutter, lights and markers with it), whether
in its own place or rehoused for another household (`place-rooms`). The end is the same as from a bare shell: a room
furnished for who uses it now. The way differs: the maker's work is the start, and is kept wherever it serves.
Where the loop of [place-interiors](../SKILL.md) differs:

- **Step 1, the whole place: read the room as the maker left it first.** `look <place> in <room> overview --walls`
  and the room's source cell (`space.json` `copy_of`; `look --source <source> in <cell> overview`), and the maker's
  list of things by kind. Write what the room says of its old use and old user (a bunkhouse's six beds and a keeper's
  table say a company's workers ate and slept here), beside what the record says the room is now. The difference is
  the work. The room's family is the new use's, never the maker's.
- **Step 2, the room plan: a decision per piece and per group.** Each of the maker's things, or each group as the
  maker set it, is one of: **keep** (it serves the new users as it stands); **relabel** (it serves under a new
  owner or use: ownership, a name, a marker's user); **swap like for like** (right place, wrong culture or band:
  `place-adapt` owns the swap pass and its candidates tool); **move** (right thing, wrong part of the room);
  **remove** (nobody here would use it); then **add** what the plan still lacks. A room is never stripped to start
  again. The maker's placements are the first spots for anything of ours that replaces or joins them.
- **Step 4, studies.** From the room as carried, not empty (`study ... --as-carried`, its prompt saying only what
  the plan changes: "keep everything that stands; change only ..."), so the study keeps the maker's composition.
- **Step 6, placing.** A hand never moves what the maker placed well. The layout holds only what is added: each
  thing by a relation to the maker's own pieces (`at` or `on` a maker's piece by its id, `walls` beside it); the
  tool counts every maker's piece as standing. What rests on a moved piece moves with it (`place-look`).
- **Step 7, inspecting.** Before and after: the same views as carried and as changed, side by side, as well as
  against the study; a change that reads worse than the maker's original is undone.
- **The maker's lights** are inventoried and lit first (`place-light`, The fittings already there).

**Cost.** A shorter layout than a bare shell (most things are kept or relabelled, which costs no placing), more
reading: the maker's list and the room's sheet are read whole before any decision, and every change is judged
against the before. A room that keeps most of its maker's work is the cheapest room of all; one whose old use is far
from its new (a bunkhouse made a family home) is near the cost of a bare shell, and its plan says so.
