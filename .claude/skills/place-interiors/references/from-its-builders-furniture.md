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

    python -m tools.places.placing rooms <place> --from <folder of room folders> --write "<why>"
    python -m tools.places.placing rooms <place> --from <folder of room folders> --draw A,B
    python -m tools.places.placing rooms <place> --from <outdoors folder> --draft <ProjectDraft> [the same words]

The rooms' shells are taken in first (`place-kit-intake` section 4). **Place first, then draw.** The first line places and
proves every room of the city in one process and puts the clear ones into the place files as one save, about half a
minute a room, so the beds and work spots its people wait on are there at once; a model used in forty rooms is read once.
The second draws the rooms a reader will look at (`all`, or the ones listed) with their real pieces from their best eyes,
and hangs them in the gallery with a caption that counts what the picture shows. A room whose files and code are as they
were is passed over; `--rooms A,B` takes some of them, `--again` takes them whatever has changed. One city at a time.
One room alone is `placing furnish <place> <room> --from <its folder>`; one space is `placing space <place> <space>
--from <its folder> --draft <ProjectDraft>`. After a run the people's beds are given again (`place-npcs`).

**What the run settles, so nobody writes it:**

- which held item each row of goods is, by the household's kind, trade, culture and wealth (`goods.json`,
  `palettes.json`, `trades.json`), or by the builder's own list (`items`). The things a row's `why` speaks of lie there
  first and in sight, with fewer of the general kind beside them (`story.json`: the words, and the held things that are
  each); a word nobody holds a loose piece for is said back by row id, and the builder makes it as a fixed thing or
  says another. The same words stand in the kit's `kits/core/furnish/words.json`: change both together;
- which make stands for a plain word: in a temple, a hall and a well-off house a chair, bench, table, bed or cupboard is
  the finer held make of the same size (`words.json`, `fine`); hill stone and reed lodges keep the plain one;
- where it is drawn from: a market by a buyer's eyes before each counter, a room by the eyes that show most of it, a temple, hall, court or inn from its door and then by
  its builder's own views; never with one piece over a third of the picture or a surface nearer than a metre;
- how a selling top is set out (`goods: for sale` on a counter, a stall or a table): some of every kind all along it, small
  things in a bowl or a heap, jars two or three together, as many to a metre as Skyrim's shop counters and stalls hold
  (`goods.json`, `amounts`, `metre`; measured by `placing.markets --counters`). A trade with three kinds of its own or more
  sells those alone; one with fewer has the household's beside them, so give a trade its kinds in `trades.json`. A counter
  with no goods row stays bare;
- what is round a selling counter out of doors: things hung from its frame and stock at its back and ends, by what it
  sells (`goods.json`, `stalls`), added to what its builder wrote till there is as much as round Skyrim's own stocked
  stalls (`newworld/sources/life/skyrim_markets.json`). A stepped stand is filled board by board, and a drying frame has
  its fish hung along its rail;
- how a pier, a bridge or a stair is dressed: along the side its builder's spots are on, the other side kept free from
  end to end, each end of it proved joined to the rest. The run names what an earlier dressing left on the free side:
  take it up (`place-look`);
- what gives way out of doors: the low grass our own seam dressing put where a thing is set down. The ground is as it
  stands, not the builder's level floor, so a thing goes to the nearest spot within a stride that bears it;
- where a thing stands when its real shape does not quite fit its place: a bed at the nearest clear spot round its berth,
  a thing against a wall at the nearest clear spot along that same wall, a pot with its cook on the side clear of the flame;
- what gives way: a bed or a layout a hand of ours stood there before, and the spots and ways the bare shell was first
  drawn with. The room's reserves, stairs and doors stand;
- how each thing lies: as Skyrim's own cells lay it (`resting.json`, measured from every placement we hold; `python -m
  tools.places.placing.resting` measures again when a mod is added). A hammer lies on its side, a jug stands;
- how many of one thing a surface takes: two of a tool, two to four of anything else, so a stall is never a heap of
  knives;
- what the room gives the player (its row in the place's programme, `place-design`): a room that gives treasure and whose
  builder stood no chest gets the city's own chest against a wall by its owner's bed; a skill book, the row's `item`, lies
  on the desk, table or shelf nearest the bed before anything else is laid there. `taken.json` lists every container and
  the book with the id each has in the place, for `place-stock` to fill and lock;
- how often one hanging or rug comes in a city: in no more than one room in three. The other rooms that ask for it have
  one of the word's others by who lives there and how rich, or a bare wall (`words.json`, `else`);
- which rows leave out, and why: a bed or a seat nobody could reach, a thing in a doorway or on a street's walk, a
  hanging with no wall behind part of it.

**Reading it.** `clear` is done; `clear, owed <ids>` stands in the place files without those, which its builder said a room
must have and which found no place: they go back to him like any fault. `to mend` wants a bed or a work place,
and nothing of that room is written: its rows are listed by id with the reason. `not drawn` means a still showed a stand-in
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
