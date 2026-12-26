# Starting from its builder's furniture

A room or an outdoor space of a kit-built place, whose builder said while building it what stands in it: `furnish.json`
beside its `room.json`, in the kit's repository. The builder says each thing by its relation to the room; the kit's
`put.py` finds its place in the free space, on the room's own triangles; our run swaps in the held pieces, fills them
with goods and proves the whole. The steps are [place-interiors](../SKILL.md)'; this page says how the list is written and what the run does with it.

**The checkout.** `--from` is the folder of room folders in a checkout of the kit's repository, on the city's branch, with the kit's main branch merged
into it: the command refuses one whose shape table is behind. A list is edited there and nowhere else, and pushed there once it is placed. The rooms' shells are taken
in first (`place-kit-interiors`).

**What the builder is given** is in the kit's repository: `docs/furnish-while-building.md` (the words, the relations,
what a room is sent back for), `kits/core/furnish/table.json` (every held and made piece with its measured size,
front, tops, seats and beds) and `kits/core/furnish/held.json` (every loose thing we can lay, by name, kind and size).
The builder chooses the loose things as it chooses the furniture: each goods row says in `items` the ids of what lies
there, and the run lays those first. A piece the table lacks is measured and added by us: its word in
`tools/places/placing/words.json`, then `python -m tools.places.placing table <out.json>`, pushed to the kit's `main`.

**Writing it.**

- Write to the brief's counts, which are a tenth over Skyrim's middle, since a piece or two of any list finds no place. Its lights, its fire and its pot come
  by their own steps and are not in the count.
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

**A room is placed once for what it is laid by**: its builder's three files, what it gives, its shell, who lives there, the pieces it asks for, what else stands
in it, and the placing code. Every other room is passed over in a tenth of a second and its last result said again, `--again` or not, so the same line is run each
time over the whole city: a trial is the line without `--write`, the same line with `--write` puts what the trial placed into the place files and places nothing twice, and a run
that was stopped is run again from its start. `--keep` passes over a change of the placing code alone.

**When the code changes.** A change to the placing code that lays every room as before is written in `placing/as_before.json` (each file's git blob now and
the blob it lays rooms like), proved by one room's `ops.json` before and after, so no city is placed again for it; the rooms a cure does
reach are taken by name (`placing rooms <place> --from <folder> --rooms A,B --again --write "<why>"`). The run's measure is processor seconds a room, in each room's
`taken.json` (`parts`): one far over the others is asked why before the next city.

**Goods lie where the shelf is solid**, never where it is only drawn: the run asks this of every sill, board, tray and basket before
it lays a thing, by the piece's own collision. A thing that still falls (`placing borne`) lies on one that is drawn and not solid. The goods stay; the piece is made solid
there: `python -m tools.places.kit_baked spots <place> <points.json>` lists the spots by model, and the kit's
`kits/core/lite/goods_solids.py <meshes> <folder> --at <points.json>` writes those models with boards at them, their drawn
faces untouched (never a door's leaf). `kit_intake swap <folder>` sets them in and gives the rooms' own files the new solids; then
`placing borne <place> --settle` lays small drops down. The kit's own writer does it for each shelf, tray and niche of a new city as it writes it.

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
  shop's wares out between them. The seller's own rooms over the shop are a home's, not a shop's;
- whose room it is: up to three of its owner's signature things on the tops nearest the door
  (`newworld/sources/art/whose-rooms.json`, the row's `whose`);
- how a thing is held, by how it was made to be used. A piece modelled hanging goes only on what it hangs from: a
  lantern, herbs, a basket or a net from the beam or the roof, on a cord where that is high; a cooking pot over its
  fire from the frames of `hung.json`, by `place-light`'s rule (A camp fire). Where a room has nothing to hang it from it is not placed, and
  its row says so. The candle lantern alone may also stand on a table or the floor, as it does in most of Skyrim's rooms.
  `python -m tools.places.placing hangs <place>` reads a place's rooms, a copied one with all its source left standing, for
  any that is not held (a loop put over a pole is);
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

**How full a room is** is the brief's to say. Its figures are the middle of Skyrim's own rooms of the kind (`newworld/sources/life/skyrim_rooms.json`, read by
`placing/density.py`), and every kind has them, a ship's hold, a fighting pit, a gaol, a mine and a cave among them. A kind the table
lacks is measured before its room is written: the cells of that kind go into `SKYRIM` in `density.py`, every one the game
has and never a single one, then

    ~/.argonia/bin/heavy python -m tools.places.placing.density skyrim --only "<kind>"

and its row in `fuller.json` says what stands and hangs in such a room, from what those cells hold. Skyrim's abandoned
prison has chairs, crates, straw, shelves and bedrolls in it, and its holds are stacked with crates, straw and casks: a room whose use is over is dressed with what
was left behind, what fell apart and whoever came after. The open middle of a pit, a court or a passage is a way and stays
one; the room round it is filled till the whole reaches the figure. A room may stay under the figure only where Skyrim's own of its kind are as bare, and both figures are written beside its row in
`~/.argonia/state/furnish-density-others.md`.

The builder stands the main
furniture; the run adds what a wall still wants after him, by the trade of whoever lives or works there and by whose
house it is (`fuller.json`: `trades`, `stand`, `hang`; a new kind of room or trade is a row there), never more than
two of a word, three of a barrel, crate or sack where goods are kept, and more of each in a great room
(`walls.most`). A store or a hold
gets its goods before its clerk's shelves, and a shelf stands only where a person has room before it. What stands on a way, in a doorway or at a
stair's foot counts for nothing, since the proof leaves it out; once the walls are lined and the floor is still bare, what
covers most floor comes first. Several rooms of one
kind short together are the run's own fault, cured there and never room by room.
The rooms are held to the figures by one table, `~/.argonia/state/furnish-density-<place>.md`, which the command's `count` writes: each room's kind, its
figures, and `Under` for what is short. A room's kind is its list's; where a list's kind misleads, the list is what is mended.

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

**Reading what the run says.** `clear` is done; `clear, owed <ids>` stands in the place files without those, which its builder said a room
must have and which found no place: write them another. A line `whose: nothing that shows <owner> lies on a table`
is an owner whose things are all too large for a top: write a stand, a rack or a hanging of theirs into the list. `whose: the room has no top for what shows <owner>`
wants a table or a shelf the same way. `to mend` means a bed or a work place found no spot, so nothing
of that room is written: its rows are listed by id with the reason.

**A fault goes to whoever made it.** A row in the wrong place or missing, a thin room, a made piece that looks plain: to
the builder, on the city's pull request, by room and row id, in words (no picture of a game's piece leaves our machines:
that repository is public); where the city has no builder at work, whoever furnishes it mends the row. A thing that lies, faces or fills wrongly wherever it is used: to the code or its table here,
with a test.
