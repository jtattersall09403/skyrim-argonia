# What goes in a room

How the contents of any interior are chosen, before anything is placed: a home, a shop, an inn, a smithy, a temple,
a ruler's hall, a jail, a barracks, a warehouse, an office, a works, a bath house, a ship, a tower, a mine, a tomb, a
cave, and every kind a place brings that is not on that list ([every kind of interior](interior-kinds.md), counted from
the place records). `place-interiors` (Furnish a place) reads this page
for what a room holds; `place-look` (Placing a thing) says how each thing is put in; [room goods](room-goods.md) says
which ware and soft goods a culture and wealth band use; `place-stock` says what a container and a trader hold.

## The whole place first

A room is part of something larger, and that whole is planned before any room of it. The whole is whatever a
visitor would call one place: a house with its loft and cellar, a mansion, a hall of rule or a courtroom with its
cells, a bathhouse, a guild or faction house, a smithy with its yard, a ship or a wreck with its decks and hold, a
tower, a castle, a hut or a hovel, a mine, a cave, a pirates' nest, a ruin, a Xanmeer, a Kothringi ruin, a root
cavern, a dungeon, a cavern nobody built. One plan covers every floor, deck, level and interior cell of it and
any yard, stall or mooring outside that belongs to it, read from the kit's or the source's own records of which
cells make one place and how they join (stairs, hatches, ladders, load doors, flooded or fallen ways).

No list of activities is assumed. The plan starts from questions that fit any place, answered from the place's
record, its people, its story and the lore:

- **What is it, and whose?** Who made it, for what, and who uses it now (a household, an office, a crew, a cult, a
  band, beasts, the dead, nobody). Where the maker and the present user differ (a ruin lived in, a wreck looted, a
  mine abandoned and taken by something), the plan holds both layers: what the makers left, what time did to it,
  what the present users brought and how they changed it. Culture and wealth are decided here, once, for each
  layer (below).
- **What happens here?** Every activity of this place's own, found by asking what its users do through a day, a
  season or a visit, and what the place was built to do: rule, judge, hold prisoners, bathe, worship, bury, forge,
  trade, store, sail, mine, hide, guard, brew, teach, heal, feast, plot, nest, feed. Each activity is given to one
  part of the place, with what it needs to be done there. Nothing is planned twice, and nothing the users need is
  missing because each room assumed another held it. A lived-in place also has the plain needs of whoever lives
  there (food, sleep, washing, their own things); a place nobody lives in has none, and is not dressed as if it
  had.
- **Who may go where?** The public part and the kept part; what a stranger, a member, a servant, a prisoner or the
  holder sees; what is locked, guarded, hidden, trapped, flooded or collapsed, and why there.
- **How do people and things move through it?** The ways of its users through their day, the ways of goods, ore,
  water, prisoners or loot, the ways that must stay clear, and what a visitor sees first on entering each part.
  For a place a player fights or explores through, the same question is the player's way: the order the parts are
  met, where the place shows what it is, where it rests, where it rewards, and what tells its story on the way
  (who was here, what happened, what went wrong).
- **What differs by level or depth?** Above and below, front and back, near the door and deep in: the best and
  the most private things, the oldest layer, the danger and the reward each have their place.
- **What is shared across it?** The same ware and the same hand throughout a layer, light and fuel as its users
  would have them (or none, where nobody tends a flame), keys and locks, and the story's or a quest's things set
  where the place's own logic would put them.

Each room's plan then takes its share from this. A place of one room has a plan of a few lines; it is still
written, because it says what its users do elsewhere and so what this room does not hold.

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
would fill a corner; a piece we do not hold is made where [when a piece is worth
making](skyrim-asset-methods.md) says so, else left out and written down as a lack, never stood in for by a wrong thing.

Whose room it is comes first, because a stranger should be able to tell it from the door. A room a faction, an office
or a faith runs has that owner in its row of the place's programme (`whose`, with `side` for a front or the rooms
behind it), and its look, its signature things and what it hides are in [whose room it is](whose-room-it-is.md). A
member's own home is the member's, not the faction's.

The culture of a room is decided in this order, and written into the plan with its source. An owner's look comes with
its culture, and that settles it. In every other room, first the building:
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
reason in a clause. The held pieces are read from the catalogue, never found by a word search, once per profile (the kind of place, whose it is, the culture layer of who lives there, the wealth band) and kept: write the profile's paragraph (the building, whose it is and the signature things of their look, who lives there and what the lore says of their people in this place, the wealth, what it wants and must not have) to a file, run `python -m tools.places pieces read-briefs --kind <kind> --culture <culture> --wealth <band> --about @<file>`, launch one `tally` child per brief it prints, all in one turn (none when the profile is already read), then for each room `python -m tools.places pieces read-gather --kind <kind> --culture <culture> --wealth <band> --use <use> --where <where>` (wall takes hung and standing; `--not-culture` turns away the cultures the profile must not hold, as unsure picks may carry them) for its held list (one line a model, by where it goes, with its size, unsure marked); `pieces thumb <editor id>` shows a piece to judge by eye. The list is a choice to judge by look, never a list of permitted spots, and a wanted
thing it lacks is a lack in the plan. One small arrangement in each room says something of its people that a stranger could read.

The place's agent sends the plan of the first room of each kind in a place to the lead, who reads it before any
placing; the other rooms of that kind are planned the same way, each from its own people, no plan copied.

## What the craft guides add

The modders' guides we hold read item by item ([Project Tamriel's interior guides](../research/pt-interiors/ITEMS.md))
and our own study of dressing by hand ([interior dressing](../research/new-art/interior-dressing.md)) say the same
order and the same care: decide the household first; large furniture first to set the layout; seat a table before
anything goes on it; choose the flat face before the thing; clothing in chests and closets tells who lives here;
give the people character through their things; no room a copy of another; at the end take out what is too much.
`place-interiors` holds each as a step.
