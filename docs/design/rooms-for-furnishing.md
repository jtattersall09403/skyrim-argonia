# Rooms made to be furnished

For whoever builds the inside of a building from the city kit. The room you build is filled afterwards by code: it
reads the shell's real triangles and the markers in `room.json`, then puts in furniture, ware and stores by their
relation to your walls, floors, windows and beams (`tools/places/placing` in skyrim-argonia). A shell that offers
what is listed here can be filled with nobody giving a position by hand.

All sizes are metres. A person is 1.83 tall and 0.91 across.

This is the first version, written from one room, the baker's house in Gideon. The sizes in the table are the
pieces' own sizes with room for a person beside them. They are changed here when a second room shows otherwise.

## What the shell offers, by use

| Use | Free wall | Clear floor before it | Height |
| --- | --- | --- | --- |
| Bed, single | 2.1 along its long side, or 1.0 at its head | 0.95 on one long side | 1.3 over the mattress, 1.86 where the sleeper stands up |
| Table for two | 1.3, or free floor of 2.8 by 1.2 | 0.6 at each seat | 1.93 |
| Work table | free floor of 2.4 by 1.0 | 0.95 along the working side | 1.93 |
| Counter or kitchen bench | 1.6 | 0.95 | 1.93 |
| Hearth or oven | the building's own | 0.95 before the mouth, the full width of the mouth | 1.93 |
| Dresser or cupboard | 1.4 | 0.95 | 2.05 |
| Chest | 1.2 | 0.8 | 1.3 for the lid |
| Shelf on a wall | 1.5 with no window in it | none | from 1.2 to 2.0 over the floor |
| Stores (barrels, sacks, crates) | 1.5 into a corner | 0.6 | 1.5 |
| Pegs for clothes | 1.0 | 0.5 | 1.9 |

A free wall is a flat run with no window, door, post or stair in it. A skirting or a wall timber up to 0.06 proud is
allowed. A run shorter than 0.6 takes only a tool or a sack.

- Give a home at least one free run of 2.4, one of 1.4 and one free corner on every floor people live on.
- Put windows with their sills at 0.95 or higher, so that a table or a chest stands under them. Leave 0.6 of wall
  between a window and a corner.
- Leave beams or joists showing over work and cooking areas. Goods hang from them. The underside of the beams is 2.6
  or more over the floor, so that a string of garlic 0.67 long clears a person's head.
- Give every way that people walk a clear width of 1.2, stairs and their foot included.
- Leave each floor level to 0.02 under anything that stands on it.

## How full a room is

Measured on Skyrim's own rooms, by kind, from the cells of Skyrim.esm. Each figure is the middle room of its kind; the
barest tenth is in brackets. Aim at the middle. A room under the barest tenth on floor or walls goes back to its builder.

| Kind of room | Furniture and containers to 10 m2 of floor | Floor covered | Walls used | Hung things to 10 m of wall | Small things to 10 m2 | Tops with something on them |
| --- | --- | --- | --- | --- | --- | --- |
| general store | 2.27 | 20% (16%) | 62% (46%) | 1.14 | 5.41 | 37% |
| apothecary | 2.58 | 23% (18%) | 60% (45%) | 1.31 | 7.86 | 45% |
| books and learning | 1.18 | 12% (3%) | 43% (16%) | 1.77 | 3.15 | 20% |
| smith | 2.36 | 21% (18%) | 64% (44%) | 1.05 | 4.69 | 39% |
| inn | 2.26 | 25% (14%) | 61% (38%) | 1.22 | 4.07 | 33% |
| home | 2.81 | 28% (19%) | 73% (55%) | 2.42 | 6.35 | 38% |
| rich house | 2.04 | 21% (12%) | 54% (44%) | 0.7 | 4.54 | 35% |
| temple | 1.36 | 16% (9%) | 55% (35%) | 1.22 | 2.14 | 26% |
| guard room | 2.76 | 23% (17%) | 65% (53%) | 0.81 | 3.2 | 29% |
| hall | 2.08 | 19% (9%) | 57% (29%) | 0.68 | 2.98 | 29% |
| store or works | 2.27 | 24% (17%) | 59% (33%) | 1.15 | 2.62 | 27% |
| bunkhouse | 1.99 | 24% (21%) | 66% (49%) | 0.57 | 3.69 | 35% |

- **The builder answers for floor covered and walls used.** That is main furniture, and it is what our rooms lack: 53 of
  Gideon's 61 stood under the middle on floor covered. Code adds the small stores, the hangings and the goods afterwards.
- Reach it with another working part of the same life (a second bench with its work, a store in the corner, a seat by
  the light), never by repeating one thing and never by blocking a way.
- The reader of the finished room is given the row of its kind.

## What belongs to the building, what to the furnishing

Build into the shell: walls, floors, stairs and rails, windows, doors, hearths, ovens and their hoods, chimney
breasts, fixed counters, built-in benches, basins, pools and altars, cell bars, and the brackets or niches of fixed
lights.

Leave to the furnishing: beds, tables, chairs and stools, chests, cupboards, dressers, shelves on brackets, racks,
barrels, baskets, tools, rugs, hangings, ware, food, clothes, and lights that stand or hang. A room is delivered
empty of these. Mark where they are used instead. No dyed cloth, mat, rug or hanging is part of the shell: whose colours a
room wears is settled by who lives there now.

A fixed counter or shelf needs a real flat top of 0.25 or deeper. Goods are laid on its triangles.

A window's panes are of the material `quarry`, or of one with `glass` in its name, and nothing else is. The code finds
a window by them.

## What `room.json` says

The kit writes these fields for each room already. The code reads them as they are:

- `arrival`: `[x, y, z, turn]`, where a person comes in.
- `checks`: `{"name": [x, y, z]}`, every spot a person must reach on foot, at least one for each floor and each part.
- `routes`: `{"name": [[x, y, z], ...]}`, the stairs and any way that must stay open.
- `views`: `{"name": [eye, target, lens]}`, the eyes the room is judged from.
- `reserves`: `[{"role", "position": [x, y, z, turn], "extent": [wide, deep, high]}]`. A reserve is space for one
  thing or one person: `berth` for a bed, `wake` for where its sleeper stands up, a station by its trade
  (`baking station`), and the `idle` spot of whoever works there. The bed's reserve is 2.1 by 0.95 by 1.3.
  A built surface that goods lie on (`role: top`, `built: true`: a counter, a table, one board of a shelf) is the solid up to its top:
  `position` is its foot and `extent[2]` the height from there to the board. Goods are laid at the sum of the two. `head` is the free
  height over the board, so that nothing tall goes on a low shelf. Give every board of a shelf a reserve of its own.

Add one field, `uses`, with a row for each part of the room. It is what lets the furnishing find its own places:

```json
"uses": [
  {"use": "bake", "at": [2.1, -0.9, 0.0], "size": [2.6, 1.9]},
  {"use": "eat", "at": [2.8, 2.4, 0.0], "size": [2.4, 1.4]},
  {"use": "store", "at": [4.2, -2.6, 0.0], "size": [1.6, 1.2]},
  {"use": "sleep", "at": [-3.1, -2.0, 3.4], "size": [2.6, 1.9]}
]
```

`at` is the middle of the area on its own floor, and `size` is its width along x and its depth along y. The words are
`enter`, `sleep`, `eat`, `cook`, `wash`, `sit`, `store`, `work`, `sell`, `rule`, `judge`, `guard`, `hold`, `pray`,
`heal`, `write` and `keep` (valuables), or the trade's own word (`bake`, `forge`, `weave`, `dye`). Two areas of one
use are two rows, the second as `store 2`.

Who lives or works there is not written in the room. It comes from the place's people records (their race, trade,
household and wealth). Say only what the shell itself decides, in `built`:

```json
"built": {"for": "the Sapseller's house and shop", "by": "Saxhleel", "holder": "the Sapseller", "sleeps": 3}
```

`by` is the people who built it. `sleeps` is how many beds the plan was drawn for.

`uses` is read today as a place other things are set near. The code that fits a whole set into an area, and the code
that reads `built`, are being written now. Write both fields from the start, because their form will not change.

## Lights

Write each fire, lamp and candle fixture as a row of `fires` (`docs/fire-kit.md` in the kit repository), its light
with it, and mark its spot by the reserve role `light`. At most six lights reach any one
spot, and at most four of them cast shadows. Leave two of the six for the furnishing: a lantern over the work and a
candle at the bed. Every part a person uses after dark has a fixed light or a hearth.

## Plants

Build a pot or a trough with bare earth in it and write its plant as a row of `plants` (`docs/plant-kit.md` in the kit
repository). The held plant goes there at the intake.

## What cost most in the baker's house

1. Walls cut into short runs. The west wall of the ground floor is several faces, none longer than 1.04, so nothing
   large stands there. Give one long run instead of several short ones.
2. A window in the middle of a free wall. The loft's south wall is a run of 2.93 with its window at the centre, and a
   shelf was first hung across the panes. Set the window to one side.
3. A stair along one long side of the ground floor. Every large thing competes for the floor that is left. Put the
   stair's foot near the door, and leave the wall opposite it whole.
4. The oven's mouth close to other faces. The plain walls at its south side are 0.39 long, so its tools have nowhere
   to stand. Leave 0.6 of plain wall at one side.
5. No area marked for eating, storing or washing. The room marked only the bed and the baking station, so about 30
   positions were given by hand. `uses` cures this.
6. A bed's reserve of 2.05 by 0.86, which is smaller than most beds. Use the size given above.

## Before a room is handed over

- Walk it empty with the kit's own check: every check is reached.
- In skyrim-argonia, `~/.argonia/venv/bin/python -m tools.places.placing plan <place> <room>` writes `plan.json` and
  a picture of each floor with every free run and its length. Compare it with the table above. A room that has not
  been taken into skyrim-argonia yet is measured from its drawing.
