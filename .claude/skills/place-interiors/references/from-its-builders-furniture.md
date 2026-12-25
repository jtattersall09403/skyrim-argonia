# Starting from its builder's furniture

A room or an outdoor space of a kit-built place, whose builder said while building it what stands in it: `furnish.json`
beside its `room.json`, in the kit's repository. The builder says each thing by its relation to the room; the kit's
`put.py` finds its place in the free space, on the room's own triangles; our run swaps in the held pieces, fills them
with goods, proves the whole and draws it. Nobody places a thing by hand, here or there. This replaces steps 2 to 6 of
[place-interiors](../SKILL.md); steps 1 and 7 to 10 stand.

**What the builder is given** is in the kit's repository: `docs/furnish-while-building.md` (the words, the relations,
what a room is sent back for) and `kits/core/furnish/table.json` (every held and made piece with its measured size,
front, tops, seats and beds), and `kits/core/furnish/held.json` (every loose thing we can lay, by name, kind and size).
A checkout of the kit made for one place needs the kit's `.venv` and a `work/<City>/src` with the room's judge beside its own
(link both from the kit's main checkout) before the first run. The builder chooses the loose things as it chooses the furniture: each goods row says in `items` the ids of what lies
there, and the run lays those first. A room comes with its loose things chosen or it does not come. A piece the table lacks is measured and added by us: its word in
`tools/places/placing/words.json`, then `python -m tools.places.placing table <out.json>`, pushed to the kit's `main`.

**A room is right at its first placing.** Its author is told how much it wants before writing a line, by this room's own floor
and walls, from Skyrim's rooms of its kind: square metres of floor under furniture, metres of wall used, pieces, small and hung things, and which kinds
of thing such rooms hold, how many, and what lies beside each:

    python -m tools.places.placing enough <place> --from <folder of room folders> [--rooms A,B] --told

Write the list to those counts, a tenth over, since a piece or two of any list finds no place. The kinds are what a life or a trade
needs, never their make: each is stood by whose room it is. A kind this room truly does without is said, with its reason, in `furnish.json`: `"without": {"bed":
"he sleeps over the shop"}` (`floor` and `walls` too, for a room whose shape leaves no more). Its lights, its fire and its pot come by their own steps and are not in the count.
Every room of a place is written before the first is placed; writing queues for nothing.

**The lists are read, then run.** Both take seconds, and every line they give is cured before a room is queued:

    python -m tools.places.placing check-words <place> --from <folder of room folders> [--rooms A,B]
    python -m tools.places.placing enough <place> --from <folder of room folders> [--rooms A,B]

The first tells each piece, part, wall, kind of goods and loose thing that does not resolve, with the nearest there is; the
second each list too thin for its room, with how much to write. `rooms` asks the second itself and places no room that fails it.

    python -m tools.places.placing rooms <place> --from <folder of room folders> --write "<why>"
    python -m tools.places.placing rooms <place> --from <folder of room folders> --draw A,B --held
    python -m tools.places.placing rooms <place> --hang A,B
    python -m tools.places.placing rooms <place> --from <outdoors folder> --draft <ProjectDraft> [the same options]

The rooms' shells are taken in first (`place-kit-interiors`); `<ProjectDraft>` is the kit's output (`place-kit-intake`, 1), and the last
line does an outdoor space as the others do a room. **Place first, then draw.** The first line places and
proves every room of the city in one process and puts the clear ones into the place files as one save, so the beds and work spots its people wait on are there at once; a model used in forty rooms is read once.
The second draws the rooms a reader will look at (`all`, or the ones listed) with their real pieces from their best eyes, each with a
caption that counts what the picture shows; the third hangs those a reader has passed (Stills, below). A room whose files and code are as they
were is passed over. With `--keep` a room in the place files stays as it stands unless its own three files or what it gives
the player changed: use it for every run after a city's first, and take the rooms a cure of the code reaches by name
(`--rooms A,B --again`). `--at-once 2` places two rooms side by side, each run let in by the machine's admission when there is room for it; runs
of several cities share the catalogue and the archives' lists on disk, so they may go side by side too. The measure is processor
seconds a room, in each room's `taken.json` (`parts`): one far over the others is asked why before the next city. A change to
the placing code that lays every room as before is written in `placing/as_before.json` (each file's git blob now and the blob
it lays rooms like), proved by one room's `ops.json` before and after, so no city is placed again for it.
One room alone is `placing furnish <place> <room> --from <its folder>`; one space is `placing space <place> <space>
--from <its folder> --draft <ProjectDraft>`. A stock row belongs to a chest that stands in the place's files: rooms
are written first, their chests' rows after them, and both go in one commit with nothing of the place's files left out or
taken from another tree. Four things follow every written run, before it lands, for one room as for sixty:

    python -m tools.places.stock.fill <place> --placed       a row for every chest that opens and has none; the rows of chests that are gone go
    python -m tools.places.stock.rules <place>               to 0 breaks: the same reading stops the place's build
    python -m tools.places.placing borne <place>             to 0: each loose thing lies on what the game makes solid
                                                             (--settle lays small drops down after a shelf's model changed;
                                                             --take-up takes away the rest in a room that gets no other run)
    tooling/check_my_place.sh <place>                        the rows the run changed and the rules they reach

Then the people's beds are given out again (`place-npcs`, Beds decide the people).

Goods lie where the shelf is solid, never where it is only drawn: the run asks this of every sill, board, tray and basket before
it lays a thing, by the piece's own collision. A thing that still falls lies on one that is drawn and not solid. The goods stay; the piece is made solid
there: `python -m tools.places.kit_baked spots <place> <points.json>` lists the spots by model, and the kit's
`kits/core/lite/goods_solids.py <meshes> <folder> --at <points.json>` writes those models with boards at them, their drawn
faces untouched (never a door's leaf). `kit_intake swap <folder>` sets them in and gives the rooms' own files the new solids.
The kit's own writer does it for each shelf, tray and niche of a new city as it writes it.

**What the run settles, so nobody writes it:**

- which held item each row of goods is, by the household's kind, trade, culture and wealth (`goods.json`,
  `palettes.json`, `trades.json`), or by the builder's own list (`items`). The things a row's `why` speaks of lie there
  first and in sight, with fewer of the general kind beside them (`story.json`: the words, and the held things that are
  each). What nobody holds under its own word stands as the nearest held thing: rope, cord, twine, thread and straps as
  leather strips, cloth, sailcloth and blankets as a linen wrap, charts, maps and scrolls as a rolled paper, dough as a
  sack of flour, oil as a jar, dye as a pot of colour, resin as a sap jar or amber, dice and beads as pebbles. A new such
  word is added to that table, for every place at once; one with no near thing is said back by row id, and the builder
  makes it as a fixed thing or says another. The same words stand in the kit's `kits/core/furnish/words.json`: change both together;
- which make stands for a plain word: in a temple, a hall and a well-off house a chair, bench, table, bed or cupboard is
  the finer held make of the same size (`words.json`, `fine`); hill stone and reed lodges keep the plain one;
- where it is drawn from: a market by a buyer's eyes before each counter, a room by the eyes that show most of it, a shop, workshop, temple, hall, court or inn from its door, where its customer stands, and then by
  its builder's own views; never with one piece over a third of the picture or a surface nearer than a metre;
- how a selling top is set out (`goods: for sale` on a counter, a stall or a table): some of every kind all along it, small
  things in a bowl or a heap, jars two or three together, as many to a metre as Skyrim's shop counters and stalls hold
  (`goods.json`, `amounts`, `metre`; measured by `placing.markets --counters`). A trade with three kinds of its own or more
  sells those alone; one with fewer has the household's beside them, so give a trade its kinds in `trades.json`. A counter
  with no goods row stays bare; where what the room itself has flat is a pier's cap and no shelf, `left_free` says so with `at: built`.
  An open basket nobody spoke for is filled by what it is: a net or a fish basket with the
  catch, never bread or a cooked dish (`own`: `catch`, `baskets`);
- the counters and shelves that are part of the building itself: read off its triangles (a window's sill and a stair's
  tread are neither), a counter set out for the buyer and the shelves behind it filled from the seller's own list
  (`shelving.py`, `trades.json`), where the builder's rows left them bare. Each thing goes to the nearest spot where its
  own shape clears the frame, the arch, the grille and its neighbours; a pigeonhole has one ware, and the holes share the
  shop's wares out between them. The seller's own rooms over the shop are a home's, not a shop's;
- whose room it is: up to three of its owner's signature things on the tops nearest the door
  (`newworld/sources/art/whose-rooms.json`, the row's `whose`);
- how a thing is held, by how it was made to be used. A piece modelled hanging goes only on what it hangs from: a
  lantern, herbs, a basket or a net from the beam or the roof, on a cord where that is high; a cooking pot over its
  fire from the frames of `hung.json`, by `place-light`'s rule (A camp fire). Where a room has nothing to hang it from it is not placed, and
  its row says so. The candle lantern alone may also stand on a table or the floor, as it does in most of Skyrim's rooms.
  `python -m tools.places.placing hangs <place>` reads a place's rooms, a copied one with all its source left standing, for
  any that is not held (a loop put over a pole is);
- where on a top goods may lie: only where the shelf, sill or basket is solid under what is drawn, since the game holds a
  loose thing by nothing else. A kit's shelf is solid board by board, as Skyrim's are: where a run
  says that things fall from it, the shelf's collision is cured in its kit and the room is placed again. A room thinned
  by such falls is not written;
- what is round a selling counter out of doors: things hung from its frame and stock at its back and ends, by what it
  sells (`goods.json`, `stalls`), added to what its builder wrote till there is as much as round Skyrim's own stocked
  stalls (`newworld/sources/life/skyrim_markets.json`). A stepped stand is filled board by board, and a drying frame has
  its fish hung along its rail;
- how a pier, a bridge or a stair is dressed: along the side its builder's spots are on, the other side kept free from
  end to end, each end of it proved joined to the rest. The run names what an earlier dressing left on the free side:
  take it up (`place-look`);
- what gives way out of doors: the low grass our own seam dressing put where a thing is set down. The ground is as it
  stands, not the builder's level floor, so a thing goes to the nearest spot within a stride that bears it;
- where a thing stands: where its builder stood it (the row's `pose`), and only when its real shape does not fit there, the
  nearest place that keeps the relation he wrote: a bed at the nearest clear spot round its berth,
  a thing against a wall at the nearest clear spot along that same wall, a pot with its cook on the side clear of the flame;
- what gives way: a bed or a layout a hand of ours stood there before, and the spots and ways the bare shell was first
  drawn with; and a thing the room can do without, where it stands on the way to one it cannot. The room's stairs and
  doors stand, and so do a jail's own bed, marker and evidence chests (place.json `draft.jail`): its builder writes no row
  for those;
- which floor is the room's: every storey its stairs lead to, each furnished and dressed like the first, and never the
  hollow under a boxed-in stair. What is left free is each door, the foot and head of each stair and a real way between
  them walked round the furniture, never a straight line from the door to the stair;
- how each thing lies: as Skyrim's own cells lay it (`resting.json`, measured from every placement we hold; `python -m
  tools.places.placing.resting` measures again when a mod is added). A hammer lies on its side, a jug stands;
- how many of one thing a surface takes: two of a tool, two to four of anything else, so a stall is never a heap of
  knives;
- what the room gives the player (its row in the place's programme, `place-design`): a room that gives treasure and whose
  builder stood no chest gets the city's own chest against a wall by its owner's bed; a skill book, the row's `item`, lies
  on the desk, table or shelf nearest the bed before anything else is laid there. `taken.json` lists every container and
  the book with the id each has, for `place-stock` to fill and lock once the room is written;
- how often one hanging or rug comes in a city: in no more than one room in six. The other rooms that ask for it have
  one of the word's others by who lives there and how rich, or a bare wall (`words.json`, `else`);
- a narrow piece, a fixed set or a trade's own rack is one of the dressing kit's 83 shapes (`words_dressing.json`: shop and
  book shelves that run on, barrel, herb and spice stands, tool boards, rails, chests of drawers), said by its word; the
  run stands it in the make of whose house it is (Argonian, marsh Imperial, Dunmer, patched), so no session makes one again;
- how full the room is and how its walls are composed (below);
- how many lamps burn: every candle and lantern laid down brings its light, and no spot has more on it than Skyrim's rooms let
  reach one (six, four of them casting shadows). The run leaves out its own lamps past that and never the builder's;
  `placing lamps <place> [--write "<why>"]` does the same for rooms already written;
- which rows leave out, and why: a bed or a seat nobody could reach, a thing in a doorway or on a street's walk, a
  hanging with no wall behind part of it.

**How full a room is.** Every room is near the middle of Skyrim's own rooms of its kind for floor covered and walls used
(done at nine tenths of it, and left alone from there), in things that serve the life lived there, never by one thing
repeated. Every kind has its figures, a ship's hold, a fighting pit, a gaol, a cellar, a lean-to, a mine, a cave and a ruin
among them: `newworld/sources/life/skyrim_rooms.json`, read from Skyrim's cells by `placing/density.py`. A kind the table
lacks is measured before its room is written: the cells of that kind go into `SKYRIM` in `density.py`, every one the game
has and never a single one, then

    ~/.argonia/bin/heavy python -m tools.places.placing.density skyrim --only "<kind>"

and its row in `fuller.json` says what stands and hangs in such a room, from what those cells hold. Skyrim's abandoned
prison has chairs, crates, straw, shelves and bedrolls in it, and its holds are stacked with crates, straw and casks: a room whose use is over is dressed with what
was left behind, what fell apart and whoever came after. The open middle of a pit, a court or a passage is a way and stays
one; the room round it is filled till the whole reaches the figure. `left_free` is for a wall or a spot and its reason,
never for a room. A room may stay under the figure only where Skyrim's own of its kind are as bare: write both figures beside its row in
`~/.argonia/state/furnish-density-others.md` and tell the lead.

The builder stands the main
furniture; the run adds what a wall still wants after him, by the trade of whoever lives or works there and by whose
house it is (`fuller.json`: `trades`, `stand`, `hang`; a new kind of room or trade is a row there), never more than
two of a word, three of a barrel, crate or sack where goods are kept, and more of each in a great room
(`walls.most`). A store or a hold
gets its goods before its clerk's shelves, and a shelf stands only where a person has room before it. What stands on a way, in a doorway or at a
stair's foot counts for nothing, since the proof leaves it out; once the walls are lined and the floor is still bare, what
covers most floor comes first. The figures are read after the first two rooms of a batch, before the rest run: several of one
kind short together are the run's own fault, cured there and never room by room.
A place's rooms are held to the figures by one table, which this writes; copy the table's first line, the place's per cent, into the place's
STATE.md:

    ~/.argonia/bin/heavy python -m tools.places.placing.density <place> [--rooms A,B] [--kinds Room=inn,Other=home]

It writes `~/.argonia/state/furnish-density-<place>.md`: each room's kind, its figures, and `Under` for what is short.
`--kinds` sets the kind where the name misleads. A room the run left short says so with its verdict: `SHORT ... add 3.2 m2 of floor
under furniture and 2 m of wall used`, beside each row it left out and why (`placing why <place> <room>` says it again later). Write all of it at once (standing furniture: a second table, a work bench, a rack of the trade's tools), on walls and floor
the refusals show to be free, and run that room once more. Stills and the reading come when the whole place is at the figure.

**How a wall is composed** (`placing/walls.py`; the reasons and sources in
[wall-dressing](../../../../docs/research/new-art/wall-dressing.md), Skyrim's own walls in
`newworld/sources/life/skyrim_walls.json`). A wall is read as bays: flat stretches between posts, windows, doors and
corners, at the height things hang, so a wall set back over its dado is one like any other. What stands at its foot carries it, as in Skyrim, where one bay in twenty has something hung:

- *the foot*: a wide piece on the middle of a free stretch, a narrow one in a corner or beside what stands there, none
  across a window or in a way; the wall a visitor sees first is served first;
- *over it*: one thing or one group to a bay, on the middle of the furniture under it, else of the bay, half to four fifths
  as wide, a hand and a half over what stands below, else with its middle at 1.65 m. A small thing alone on a long wall is
  not hung. Shelves with things on them come before what is only to be looked at, of which a room has one to each 30 m2;
- *whose it is*: a home hangs its people's own cloths, baskets and shelves; a banner hangs only where a power shows itself
  (`place-signs`); a cooking wall has tools and nothing for show;
- *left bare*: whole bays, never slivers.

A builder's row for something only to be looked at says which wall; the run sets it by these rules. What is used from the
wall (pegs, racks, a lamp by its bench) stands where he wrote it.

**A banner taller than the wall** (a faction's is 2.9 m) is no row: hang it after the run at its scale with `signhang ...
--kind flat --rod --space <room> --on <the shell's ref>` (`place-signs`), on a stretch of wall seen from the door.

**Stills.** None is taken of a room before its whole place is at the figure by the density table; then one call for all its rooms on one daemon, one sheet and one
cold read: `python -m tools.places look <place> stills <Room> <Room> .. --sheet <out.jpg>`. `--held` draws a room's stills and hangs none; `--hang` puts them in the gallery once a reader with no brief has
passed them for how the walls are composed and how full the room is.

**Reading it.** `clear` is done; `clear, owed <ids>` stands in the place files without those, which its builder said a room
must have and which found no place: they go back to him like any fault. A log line `whose: nothing that shows <owner> lies on a table`
is an owner whose things are all too large for a top, so the room shows nothing of them: write a stand, a rack or a hanging of theirs into its
`furnish.json` and run the room again. `whose: the room has no top for what shows <owner>` wants a table or a shelf the same way. `to mend` means a bed or a work place found no spot, so nothing
of that room is written: its rows are listed by id with the reason. `not drawn` means a still showed a stand-in
or none was made: run it again. Look at each still cold, then give an `inspector` a sample (step 7).

**A fault goes to whoever made it.** A row in the wrong place or missing, a thin room, a made piece that looks plain: to
the builder, on the city's pull request, by room and row id, in words (no picture of a game's piece leaves our machines:
that repository is public). A thing that lies, faces or fills wrongly wherever it is used: to the code or its table here,
with a test.

**Where a city stops.** One sitting for the whole batch: a sample of its rooms, a few of Skyrim's own among them drawn the
same way (`python -m tools.places.placing cell --source skyrim.riverwood RiverwoodRiverwoodTrader --out <folder>`, any
cell of any source), read by one reader with no word of whose they are. Before a still is hung, ask of each thing in it
whether it rests or hangs the way it is made to. What is cured from that sitting, what is left and when the next city starts is
the 90 per cent bar (`place-system`); each cure is made once, in the code or its table. `count.json` of the same command counts what is in a room, the game's or ours, when a room is called thin.
