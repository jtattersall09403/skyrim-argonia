# Starting from a carried room

A room no kit of ours built: carried furnished from a source place (its maker's furniture, clutter, lights and markers with it), whether
in its own place or rehoused for another household (`place-rooms`), or made from a modular kit (`place-kit-rooms`). The maker's work is the
start and is kept wherever it serves; a list adds what the room wants beyond it. The steps are [place-interiors](../SKILL.md)'; what differs:

**The maker's pieces first.** Read what stands there (the brief says the kinds; `look <place> in <room> probe --all` each piece) beside what the
record says the room is now: a bunkhouse's six beds and a keeper's table say a company's workers ate and slept here. The difference is the work. Each of
the maker's things, or each group as the maker set it, is one of: **keep**; **relabel** (it serves a new owner: ownership, a name, a marker's
user); **swap like for like** (right place, wrong culture or band: `place-adapt` owns the swap and its candidates); **remove** (nobody here would use
it). A room is never stripped to start again, and what the maker placed well is not moved. These few changes are the hand's
(`place-look`, Placing a thing) and are made before the room is measured. The room's kind and family are the new use's, never the maker's.

**The list** is `newworld/sources/furnish/<place>/<Room>.json`, in the form `tools/places/placing/carried.py` says in its first lines:

    {"kind": "home", "about": "a netmaker's, who mends by the door", "palette": "reed lodge", "most": 2,
     "things": [{"piece": "woven table", "put": {"free": "hearth"}, "goods": "household", "seats": 3, "why": "she eats and mends here"},
                {"piece": "store barrel", "put": {"corner": "door"}, "why": "fish oil"},
                {"piece": "wall shelf", "put": {"hung": "one before"}, "goods": "household"}],
     "without": {"bed": "she sleeps on the raft"}, "left_free": ["grate"]}

- `put` is one relation and what it is near: `against` a wall, in a `corner`, `free` on the floor, `hung` on a wall, `over` a thing from above; near the door,
  hearth, bed, table, window, stair, station or middle, or `one before`, the row above it.
- The first rows are the ones the room is known by: the run goes through the rows in order, and again while the room still wants more, up to `most` of a word, and
  leaves the last out once the room is at Skyrim's middle.
- Write over half as much again as the room is short of: a third of a list finds no place among a maker's pieces.
- `about` says whose room it is and what is done there; each `why` says the thing's own use.

**The maker's lights** are inventoried and lit first (`place-light`, The fittings already there).

**Cost.** A room that keeps most of its maker's work is the cheapest room of all; one whose old use is far from its new (a bunkhouse made a family home) is near a bare shell.
