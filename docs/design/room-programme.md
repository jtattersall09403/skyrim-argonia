# What goes in a room

How the contents of any interior are chosen, before anything is placed: a home, a shop, an inn, a smithy, a temple,
a ruler's hall, a jail, a barracks, a warehouse, an office, a works, a bath house, a ship, a tower, a mine, a tomb, a
cave, and every kind a place brings that is not on that list. `place-dressing` (Furnishing a room) reads this page
for what a room holds; `place-look` (Placing a thing) says how each thing is put in; [room goods](room-goods.md) says
which ware and soft goods a culture and wealth band use; `place-stock` says what a container and a trader hold.

## The whole building first

A room is part of a building, and the building is planned before any room of it. One building plan covers every
floor and every interior cell that belongs to it (the ground floor, lofts and upper floors, a cellar, a back room,
a dungeon or vault beneath, a yard or stall outside that the household works), read from the kit's or the source's
own records of which cells share a building and how they join (stairs, hatches, load doors).

The building plan says:

- who lives and works in the building, all of them, and the building's culture and wealth, decided once for all
  its rooms (below);
- what the building does, and each activity given to one place: where the trade is worked, where goods come in
  and are stored, where they are sold, where the household cooks, eats, sleeps, washes and keeps its own things,
  where a guest or a customer may go and where they may not. Nothing is planned twice (one kitchen, one store of
  flour, each sleeper one bed) and nothing the household needs is missing because each room assumed another held
  it;
- how the parts connect: the way a person walks through a day (bed, hearth, work, door), the way goods move
  (door, store, work, counter), which doors and stairs must stay clear for those ways, and what a visitor sees
  first on entering each cell;
- what differs by level: public below and private above, stores and anything hidden in the cellar, the best
  things where the household lives and not where strangers stand;
- what is shared across cells: the same ware and the same hand throughout, light and fuel, keys and locks, and
  the story's or a quest's things placed where the building's logic would put them.

Each room's plan then takes its share from the building plan. A building of one room has a building plan of a few
lines; it is still written, because it names what the household does elsewhere (works at a stall, eats at the
lodge) and so what this room does not hold.

## Measure the kind of room first

Nobody furnishes a kind of room from memory. Before a room of a kind is planned, read what people have put in
rooms of that kind:

- `python -m tools.places.room_census` prints, for every kind of interior among the sources we hold extracted
  (Skyrim, Dragonborn and the mods: over 700 rooms), how many things a bare, a middle and a full room of that kind
  holds for each use (sleeping, seats, tables, cupboards, storage, hearth and cooking, lights, tableware, food, floor
  and wall, work things, books, plants and keepsakes). [The table as last written](room-census.md).
  `--kind "<kind>" --cells` lists the rooms of one kind with their counts. A kind is taken from the cell's name; a
  room the names do not sort is under "other": read `--kind other --cells` for rooms like yours.
- Then open two or three of those rooms and look (`look --source <source_id> in <room> overview --walls`): the
  counts say how much; the rooms say what stands with what. Choose rooms by makers whose work is good and near our
  setting (the Argonian and Imperial houses of the mods we hold before a Nord farmhouse).
- A kind we hold no room of is extracted before it is planned (`python -m tools.places extract <source_id>`); a
  kind no source has at all is planned from the nearest two kinds, and that is said in the plan.

The table is never a count to reach. It is there so that a plan with a use missing, or far under the barest room of
its kind people have made, is seen on paper. The barest lived-in home in Skyrim, a poor farm, holds 46 things; a
middle home 109; a middle inn 235; a middle ruler's hall over 400. In every kind most things are small and belong
to a larger piece.

## The hierarchy

A room is planned, placed and judged level by level, each level settled before the one below it. The placing verbs
work at each level the same way: they are given the level above (a part, a piece, a surface, a group) and find the
free spot on its real faces, or say there is none (`place-look`).

1. **The room's parts.** What the room is for, split into the few places where each use happens: in a home, where
   they sleep, cook, eat, store, work and come in; in a shop, the counter, the stock, the keeper's seat, the back
   room; in a hall, where the holder sits, where comers wait and stand, where the records are. A part is a stretch
   of floor with a wall or a fitting it belongs to.
2. **The large pieces of a part.** The anchor (the bed, the hearth, the table, the counter, the bench, the altar,
   the rack) and what stands with it (its seats, its chest, its cupboard, its barrels). Large pieces say what the
   part is from the door.
3. **The surfaces of a piece.** Each real face a thing can rest on: a table top, each board of a shelf, a
   cupboard's shelves, a chest lid, a counter, a mantel, a sill, a barrel head, the floor beside a piece.
4. **The groups on a surface.** What people set together: a place at table (a plate or a bowl, a cup, the knife,
   fork or spoon beside it, as the makers of our source rooms set them), a serving group at the table's middle (a
   jug, a loaf on a board, a bowl of fruit, a candle), a shelf's run of pots with a gap and a leaning book, a stack
   of bowls, a row of bottles, a heap of sacks, a counter's goods on show, a writing set (ink, quill, paper, a
   book). A surface holds groups with clear top between them, never a scatter and never a full, even row.
5. **The things in a group.** The food on the plate, the bread in the basket, the coins by the ledger, the herbs in
   the bowl, the candle in its holder, lit.

A plan says every level for every part: a table with nothing on it, a shelf with one pot, a plate with no food and
no cup beside it are the same fault as a room with no table. How a group is laid (the distance of a cup from its
plate, which side the knife lies, how far settings stand apart, how many things a shelf board holds) is read from
the makers' own rooms of that kind, the same way as the counts, never invented.

## Where each thing goes is read from the room

- **A kit-built room** says its own parts: `room.json` in the kit's room folder lists its views by use (a Gideon
  home: Entry, Hearth, Work, Craft, Rise, Loft) and its reserved spaces by role (berth, wake, a station such as
  "baking station"); its name, brief, operator and services say what the building is (`kit_intake spots <room
  folder>` prints the spaces). The parts sit where the room gives them.
- **A carried room** says them by what its maker did: where the maker stood each bed, table, shelf, chest, seat and
  counter, what the maker set on each surface and where on it, and the clear ways the maker left. Those places are
  the room's spots, with the use the maker gave them; a thing of ours that replaces or joins the maker's goes into
  such a spot.
- **A bare room of a known shell** (a kit shell, a building several makers furnished) takes its spots from how
  people furnished that shell or rooms of like shape and use: the wall a bed stands on, how far a table stands from
  a hearth, which corner takes the stores.
- Nothing is planned against the room: cooking is at the room's hearth, sleeping where the room sleeps, the trade
  at its station, and the stretch a person walks from the door to each part stays clear.

## Who the room belongs to

Read the household or the holder (`place-people`): how many sleep or work here and who they are to each other; the
trade and whether it is done here or elsewhere (then only what comes home with the worker is here); the wealth
band; their line of story and any quest that uses the room (`place-story`). A piece is in the
plan because a named person uses it for a named thing. A piece nobody here would use is left out, however well it
would fill a corner; a piece we do not hold is left out and written down as a lack, never stood in for by a wrong
thing.

The culture of a room is decided in this order, and written into the plan with its source. First the building:
who built it and in what style (a kit's Imperial town house is furnished as an Imperial town house). Then what the
lore says of this person's people in this place, read in the place's lore file, never taken from race alone:
Gideon's Argonians are Lukiul, "accustomed to Cyrodiilic customs and trade" (`story/lore/gideon.md`), so a Gideon
Argonian's home holds Cyrodilic town ware, and marsh or tribal ware belongs to a person the records say lives that
way. Then the person: only what their own row and story give them that differs from their neighbours. The ware,
the pieces and the rooms measured for how groups are laid all come from that culture's makers.

Wealth changes how much and how good, never whether: a poor room is the same room with fewer, plainer, mended
things and one or two better ones kept with care; a rich room is fuller at every level, not only in its metal.
Every room above the destitute has a place to eat with a seat more than its sleepers, and a light in each part.

## The plan

Written per room before a hand is laid on it, level by level: each part with where the room gives it; its anchor
and what stands with it; each surface with its groups; what is in each group; for each line whose it is and why;
the held pieces by editor id, with the sizes that would serve where a spot may take one of several; then the plan
held against the census for its kind, each use that is missing or under the barest room either filled or given its
reason in a clause. One small arrangement in each room says something of its people that a stranger could read.

The place's agent sends the plan of the first room of each kind in a place to the lead, who reads it before any
placing; the other rooms of that kind are planned the same way, each from its own people, no plan copied.

## What the craft guides add

The modders' guides we hold read item by item ([Project Tamriel's interior guides](../research/pt-interiors/ITEMS.md))
and our own study of dressing by hand ([interior dressing](../research/new-art/interior-dressing.md)) say the same
order and the same care: decide the household first; large furniture first to set the layout; seat a table before
anything goes on it; choose the flat face before the thing; clothing in chests and closets tells who lives here;
give the people character through their things; no room a copy of another; at the end take out what is too much.
`place-dressing` holds each as a step.
