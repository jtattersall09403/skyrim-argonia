# Starting from its builder's furniture

A room or an outdoor space of a kit-built place, whose builder said while building it what stands in it: `furnish.json`
beside its `room.json`, in the kit's repository. The builder says each thing by its relation to the room; the kit's
`put.py` finds its place in the free space, on the room's own triangles; our run swaps in the held pieces, fills them
with goods, proves the whole and draws it. Nobody places a thing by hand, here or there. This replaces steps 2 to 6 of
[place-interiors](../SKILL.md); steps 1, 7 and 8 stand.

**What the builder is given** is in the kit's repository: `docs/furnish-while-building.md` (the words, the relations,
what a room is sent back for) and `kits/core/furnish/table.json` (every held and made piece with its measured size,
front, tops, seats and beds). A piece the table lacks is measured and added by us: its word in
`tools/places/placing/words.json`, then `python -m tools.places.placing table <out.json>`, pushed to the kit's `main`.

**The run.**

    python -m tools.places.placing rooms <place> --from <folder of room folders> [--rooms A,B] [--write "<why>"]
    python -m tools.places.placing rooms <place> --from <outdoors folder> --draft <ProjectDraft> [--rooms A,B]

The rooms' shells are taken in first (`place-kit-intake` section 4). Each room or space is placed, proved, applied to the
look session, drawn with its real pieces from its best eyes, and hung in the gallery with a caption that counts what the
picture shows; `--write` then puts the whole run into the place files as one save. Only what changed since the last run is done again. Run one city at a time: the renderer takes a core and more while
it draws, and the run closes the look it opened when it ends. One room alone is `placing furnish <place> <room>
--from <its folder>`; one space is `placing space <place> <space> --from <its folder> --draft <ProjectDraft>`.

**What the run settles, so nobody writes it:**

- which held item each row of goods is, by the household's kind, trade, culture and wealth (`goods.json`,
  `palettes.json`, `trades.json`), or by the builder's own list (`items`). The things a row's `why` speaks of lie there
  first and in sight, with fewer of the general kind beside them (`story.json`: the words, and the held things that are
  each); a word nobody holds a loose piece for is said back by row id, and the builder makes it as a fixed thing or
  says another. The same words stand in the kit's `kits/core/furnish/words.json`: change both together;
- which make stands for a plain word: in a temple, a hall and a well-off house a chair, bench, table, bed or cupboard is
  the finer held make of the same size (`words.json`, `fine`); hill stone and reed lodges keep the plain one;
- where it is drawn from: a room by the eyes that show most of it, a temple, hall, court or inn from its door and then by
  its builder's own views; never with one piece over a third of the picture or a surface nearer than a metre;
- how a selling top is set out (`goods: for sale` on a counter, a stall or a table): some of every kind all along it, small
  things in a bowl or a heap, jars two or three together, as many to a metre as Skyrim's shop counters and stalls hold
  (`goods.json`, `amounts`, `metre`; measured by `placing.markets --counters`). A counter with no goods row stays bare;
- what gives way: a bed or a layout a hand of ours stood there before, and the spots and ways the bare shell was first
  drawn with. The room's reserves, stairs and doors stand;
- how each thing lies: as Skyrim's own cells lay it (`resting.json`, measured from every placement we hold; `python -m
  tools.places.placing.resting` measures again when a mod is added). A hammer lies on its side, a jug stands;
- how many of one thing a surface takes: two of a tool, two to four of anything else, so a stall is never a heap of
  knives;
- which rows leave out, and why: a bed or a seat nobody could reach, a thing in a doorway or on a street's walk, a
  hanging with no wall behind part of it.

**Reading it.** `clear` is done. `to mend` lists rows by id with the reason. `not drawn` means a still showed a stand-in
or none was made: run it again. Look at each still cold, then give an `inspector` a sample (step 7).

**A fault goes to whoever made it.** A row in the wrong place or missing, a thin room, a made piece that looks plain: to
the builder, on the city's pull request, by room and row id, in words (no picture of a game's piece leaves our machines:
that repository is public). A thing that lies, faces or fills wrongly wherever it is used: to the code or its table here,
with a test.

**The mark a room stops at.** A reader's mark means something only beside Skyrim's own rooms in the same sitting. Draw
three of the game's rooms as ours are drawn, `python -m tools.places.placing cell --source skyrim.riverwood
RiverwoodRiverwoodTrader --out <folder>` (a farmhouse and an inn beside it, any cell of any source), cut every picture to
one shape and size, shuffle them, and give one `reader` the lot with no word of whose they are. The mean the game's rooms
get is the 90 line: a room at it or over is done. The same command counts what is in a room, the game's or ours
(`count.json`): hold a room called thin or crowded against those numbers before asking its builder for more or fewer.
