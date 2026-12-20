# What goes in a room

How a room's contents are chosen, before anything is placed. `place-dressing` (Furnishing a room) reads this page for
what a room holds; `place-look` (Placing a thing) says how each piece is put in; [room goods](room-goods.md) says
which tableware and soft goods a culture and wealth band use. Nothing here is a count to reach: the numbers say what
Skyrim's own homes hold, so a plan far under them is seen before a single piece is placed.

## What Skyrim's homes hold

Measured over the 22 house interiors of Skyrim we hold extracted (`python -m tools.places.home_census --cells`
prints every one), things per home by what they are for, markers left out:

| Use | A bare home (the tenth) | An ordinary home (the middle) | A well-kept home (three in four hold fewer) |
|---|---|---|---|
| Sleep: beds | 1 | 2 | 2 |
| Seats | 2 | 3 | 4 |
| Tables, counters, desks | 3 | 7 | 8 |
| Cupboards, shelves, wardrobes, end tables | 1 | 2 | 3 |
| Storage: chests, barrels, crates, sacks, baskets | 8 | 16 | 20 |
| Hearth and cooking: fire, pot, spit, fuel, pans | 6 | 12 | 15 |
| Lights | 4 | 8 | 10 |
| Tableware | 1 | 20 | 25 |
| Food and drink | 4 | 34 | 40 |
| Floor and wall: rugs, hangings, mounted things | 2 | 9 | 11 |
| Work things and tools | 2 | 4 | 10 |
| Books and papers | 0 | 1 | 4 |
| Plants and keepsakes | 0 | 1 | 2 |
| All things in the home | 87 | 149 | 216 |

The barest lived-in home Skyrim makes (Salvius Farmhouse, a poor farm) still holds 46 things: a bed, four seats,
three tables, ten storage pieces, a hearth with its gear, food, a rug, tools and two books. A home of five or six
loose things is not a poor home; it is an empty one.

What the table shows of how Bethesda furnishes: every home has every use (somewhere to sleep, to sit, to cook, to
eat, to store, to work, light at each), and most of what is in a home is small and belongs to a larger piece: the
food and tableware on the tables and shelves, the pans at the hearth, the sacks and barrels in a group by a wall.
Large furniture is about one thing in six.

## The programme

A room is planned as a few parts, each for one use, each made of an anchor piece, what stands with it and what lies
on it. The plan is written before anything is placed and is judged as a plan.

1. **Read what the room already is.** A kit-built room says its own parts: `room.json` in the kit's room folder
   lists its views by use (a Gideon home: Entry, Hearth, Work, Craft, Rise, Loft) and its reserved spaces by role
   (berth, wake, a station such as "baking station", "prep idle"); `kit_intake spots <room folder>` prints the
   spaces. The kit's name and brief for the room, its station and its services say what the building is (an arcade
   bakery, a packer's house). A carried room says it by its fittings: where its hearth, its stair, its counters
   and its maker's walking mesh are. Each part of the plan sits where the room already gives that use: cooking at
   the hearth, sleeping at the berth, the trade at its station, eating in the open floor the entry view crosses.
   Nothing is planned against the room.
2. **Read who lives there** (`place-people`): how many sleep here and who they are to each other, the trade and
   where it is done (here, or at a stall, a quay or a hall elsewhere: then only its traces come home), the wealth
   band, the culture and race (a Gideon home is Gideon Frontier ware whoever lives in it; an Argonian household
   in it holds its own people's things beside that, an Imperial one Cyrodiilic things), their line of story and
   any quest that uses the room.
3. **Write the parts.** Every home has all of these; a single room has them small, a larger house has each in its
   own floor or corner. For each part write the anchor, what stands with it, what is on it, and the one reason it
   is this household's and no other's.
   - **Sleep**: the bed or mat for each sleeper (by wealth: `place-dressing`, One set, one band), and beside each
     a surface or a chest for what they own, a light to see by, a floor cover to step onto; clothes and the
     person's own things here, never in the open room.
   - **Hearth**: the room's own fire lit, its pot or spit, fuel beside it, the cook's tools within reach, and the
     stores the cook draws on standing together at the nearest wall (a sack, a barrel, a basket, hanging food).
   - **Table**: one table that seats the household, a seat for each who lives here and one for a guest in a
     house that has them, a place set for each (bowl or plate, cup, by culture and band), food on it that this
     household eats, a jug, a light.
   - **Store**: a cupboard or shelves filled, with the household's ware and food in groups; barrels, crates and
     sacks together by one wall; the valuables in a chest or strongbox sized to its band and to the spot it fits
     (`place-look` offers the held pieces that fit).
   - **Trade**: where the trade is done here, its station with the materials it uses coming in on one side and
     the finished work going out on the other, and its tools at the hand; it is the first thing seen from the door.
     Where the trade is done elsewhere, what comes home with the worker (a courier's satchel and boots by the
     door, a judge's case papers on the table, a guard's spare kit on its peg).
   - **Entry**: what stands by a door in use: a mat, a broom and bucket, a basket or a peg for what is carried
     in and out; kept clear for walking.
   - **Walls and floor**: floor covers under the table and at the bed; a hanging or a shelf on each long wall
     that would otherwise be bare; things hung at the height a person hangs them.
   - **Light**: each part has its own light (the hearth lights its own); a home is never left lit only by its fill.
   - **A telling thing or two**: one small arrangement that says something of these people that a stranger could
     read (`place-dressing`, Who lives here decides it).
4. **Hold the plan against Skyrim's homes** by the table above: a use the plan leaves out, or a plan under the
   bare home in any row, is either filled or has its reason written (a porter who eats at the eating house has a
   small table and little food; nobody has no hearth gear in a house with a hearth). A rich house is fuller in
   every row, not only in its metal; a poor house is the same home with fewer, plainer, mended things, never an
   empty floor.
5. **Choose each piece from what we hold** for the culture and band (the piece index, `look find`; room goods for
   ware), one set per room. Where a spot may take one of several sizes, list them for the placing verb to fit.
   A piece is in the plan because a named person uses it for a named thing; a piece nobody in the household would
   use is left out, however well it would fill a corner.
6. **The plan is read before the hands start**: the place's agent sends the room's written plan (parts, pieces,
   reasons) to the lead for the first room of each kind in a place, and furnishes the others of that kind from
   their own plans once that one is right in its stills.

## Rooms that are not homes

The same programme with the parts the room's use gives it. A shop: the counter and what is on show (the trader's
own goods, `place-stock`), the stock behind, where the keeper sits and keeps accounts, the till or strongbox, and
the keeper's home above or behind as a home. A workshop: the stations in the order the work passes through them,
stores in and out. An eating house or inn: tables with their settings for the number it serves, the bar or hearth
that serves them, the store behind, the rooms let. A hall or office: where the person who holds it sits, where
those who come to them wait and stand, the records and the things of the office. A store or warehouse: goods in
ranks by kind with a clerk's corner. Each is held against Skyrim's rooms of that kind the same way: extract a few
(`python -m tools.places extract <source>`) and read what they hold before planning one.
