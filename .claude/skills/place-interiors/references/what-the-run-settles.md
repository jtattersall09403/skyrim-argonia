# What the run settles

For every room and space the command places, whatever its list was written from ([place-interiors](../SKILL.md)): what nobody writes because the run does it, how it
composes a wall, and what its words mean.

**A room is placed once for what it is laid by**: its builder's three files, what it gives, its shell, who lives there, the pieces it asks for, what else stands
in it, and the placing code. The command passes over every other room in a tenth of a second, and one that was stopped takes up where it was.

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
  shop's wares out between them. The seller's own rooms over the shop are a home's, not a shop's. A room whose level
  ledges are the thing worked at (a boiling pan's rim, a forge's lip) says `"shelves": false` in its furnish.json, and
  nothing is laid along them;
- whose room it is: up to three of its owner's signature things on the tops nearest the door
  (`newworld/sources/art/whose-rooms.json`, the row's `whose`);
- how a thing is held, by the rule of [setting things](setting-things.md) (3): where a room has nothing to hang a hanging piece from it is not placed, and its row
  says so. `python -m tools.places.placing hangs <place>` reads a place's rooms, a copied one with all its source left standing, for any that is not held;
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
- what gives way: what stood in for furniture before the room was ever furnished (a bedroll at a kit's spot, a layout of an earlier way of working), the spots and ways the bare
  shell was first drawn with, and a thing the room can do without where it stands on the way to one it cannot;
- what stands, at the first placing and every later one, with the things laid round it: the room's stairs and doors, what a promise of the place points at, a jail's own bed,
  marker and evidence chests (place.json `draft.jail`), for which its builder writes no row, and what a hand set in the furnished room (a shrine's altar, a promised
  chest: a row whose `layout` is the room and whose id is no run's);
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
- how full the room is ([How full a room is](../SKILL.md)) and how its walls are composed (below);
- how many lamps burn: every candle and lantern laid down brings its light, and no spot has more on it than Skyrim's rooms let
  reach one (six, four of them casting shadows). The run leaves out its own lamps past that and never the builder's;
  `placing lamps <place> [--write "<why>"]` does the same for rooms already written;
- which rows leave out, and why: a bed or a seat nobody could reach, a thing in a doorway or on a street's walk, a
  hanging with no wall behind part of it.

**Goods lie where the shelf is solid**, never where it is only drawn: the run asks this of every sill, board, tray and basket before it lays a thing, by the piece's
own collision, and makes each shelf, rack and stand of the city's own that a list uses solid at its drawn boards as it takes it in (`ware/made.py`, `bear`). One the run says it cannot is its maker's
to mend, and so is a sill or a niche of the shell that drops its goods ([place-kit-session](../../place-kit-session/SKILL.md), A fault goes back to the kit).

**How a wall is composed** (`placing/walls.py`; the reasons and sources in
[wall-dressing](../../../../docs/research/new-art/wall-dressing.md), Skyrim's own walls in
`newworld/sources/life/skyrim_walls.json`). A wall is read as bays: flat stretches between posts, windows, doors and
corners, at the height things hang, so a wall set back over its dado is one like any other. What stands at its foot carries it, as in Skyrim, where one bay in twenty has something hung:

- *the foot*: a wide piece on the middle of a free stretch, a narrow one in a corner or beside what stands there, none
  across a window or in a way; the wall a visitor sees first is served first;
- *over it*: one thing or one group to a bay, on the middle of the furniture under it, else of the bay, half to four fifths
  as wide, a hand and a half over what stands below, else with its middle at 1.65 m. A small thing alone on a long wall is
  not hung. Shelves with things on them come before what is only to be looked at, of which a room has one to each 30 m2;
- *whose it is*: a home hangs its people's own cloths, baskets and shelves; a works, a store, a shop's back and a cooking wall hang what is used there (tool boards, rope
  coils, pegs, a narrow shelf) and nothing for show, no mirror, picture or tapestry; a banner hangs only where a power shows itself, and is no row of a list (`place-signs`);
- *left bare*: whole bays, never slivers.

A builder's row for something only to be looked at says which wall; the run sets it by these rules. What is used from the
wall (pegs, racks, a lamp by its bench) stands where he wrote it.

**Reading what the run says.** `clear` is done; `clear, owed <ids>` stands in the place files without those, which its builder said a room
must have and which found no place: write them another. A line `whose: nothing that shows <owner> lies on a table`
is an owner whose things are all too large for a top: write a stand, a rack or a hanging of theirs into the list. `whose: the room has no top for what shows <owner>`
wants a table or a shelf the same way. `to mend` means a bed or a work place found no spot, so nothing
of that room is written: its rows are listed by id with the reason.
