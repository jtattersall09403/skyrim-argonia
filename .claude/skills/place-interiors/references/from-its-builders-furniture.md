# Starting from its builder's furniture

A room or an outdoor space of a kit-built place, whose builder said while building it what stands in it: `furnish.json`
beside its `room.json`, in the kit's repository. The builder says each thing by its relation to the room; the kit's
`put.py` finds its place in the free space, on the room's own triangles; our run swaps in the held pieces, fills them
with goods and proves the whole. The steps are [place-interiors](../SKILL.md)'; this page says how the builder's list is written; what the run then settles by
itself, and what its words mean, is [what the run settles](what-the-run-settles.md).

**The checkout.** `--from` is the folder of room folders in a checkout of the kit's repository, on the city's branch, with the kit's main branch merged
into it: the command refuses one whose shape table is behind. A list is edited there and nowhere else, and pushed there once it is placed. The rooms' shells are taken
in first (`place-kit-interiors`).

**What the builder is given** is in the kit's repository: `docs/furnish-while-building.md` (the words, the relations,
what a room is sent back for), `kits/core/furnish/table.json` (every held and made piece with its measured size,
front, tops, seats and beds) and `kits/core/furnish/held.json` (every loose thing we can lay, by name, kind and size).
The builder chooses the loose things as it chooses the furniture: each goods row says in `items` the ids of what lies
there, and the run lays those first. A piece the table lacks is measured and added by us: its word in
`tools/places/placing/words.json`, then `python -m tools.places.placing table <out.json>`, pushed to the kit's `main`.
A rug, a hanging, a banner or any other patterned piece is first seen flat on and large, each of its makes for itself, and its pattern read: one that shows a sign
of our own world (a hooked cross, a flag, lettering) gets its row in `newworld/places/barred_pieces.jsonl` with the clean piece that stands in for it, and the draft check refuses it everywhere.

**Writing it.**

- Write to the brief's counts, which are a tenth over Skyrim's middle, since a piece or two of any list finds no place. Its lights and its fire come
  by their own steps and are not in the count. The pot of an open fire is written, on its `pot frame` at that fire (`place-light`, What cooks).
- Look at the room as you write: in the kit's checkout `python kits/core/furnish/check.py <room folder> --plan <plan.png>` poses every row, draws the plan with the
  floor that is left free, and says what meets what (seconds for a home, a minute or more for a hall). Cure in the list what it finds no wall or floor for, what is placed by such a
  thing, and what stands more than a hand into another; the run moves the rest clear by itself. Of what it does not know as a piece, `lists` is the judge: our own words are not all in its table.
- A list written over an older one has rows for the same spot twice. Each spot has one.
- A seat is `at` its table or bench and faces it. At a wide work bench it wants a `gap`, or is a chair: a stool drawn up to a deep top meets it.
- A kind the room does without: `"without": {"bed": "he sleeps over the shop"}` (`floor` and `walls` too, for a room whose shape leaves no more).
- `left_free` is for a wall or a spot and its reason (what the room is known by, a founder's plaque), never for a room.
- A bed goes on a wall longer than it, a store in a corner, a shelf where a person has room before it; a free wall, a window's sill and the ways are in `room.json`.
- Nothing is written under a boxed-in stair or in a doorway: what stands there counts for nothing.

**One room or space by itself**, while its builder is at work on it: `python -m tools.places.placing furnish <place> <room> --from <its folder>`, and an outdoor space before
its city is taken in: `placing space <place> <space> --from <its folder> --draft <ProjectDraft>` (`<ProjectDraft>` is the kit's output, `place-kit-intake`, 1);
all of a draft's spaces: `placing rooms <place> --from <outdoors folder> --draft <ProjectDraft> --write "<why>"`.

**A fault goes to whoever made it.** A row in the wrong place or missing, a thin room, a made piece that looks plain: to
the builder, on the city's pull request, by room and row id, in words (no picture of a game's piece leaves our machines:
that repository is public); where the city has no builder at work, whoever furnishes it mends the row. A thing that lies, faces or fills wrongly wherever it is used: to the code or its table here,
with a test.
