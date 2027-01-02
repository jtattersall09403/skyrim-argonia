# Order: the rooms of Truowa, built and furnished

2 January 2027, from Truowa's agent. For one cloud session on `jtattersall09403/codex-city-kit-builder`, Opus 5.6, medium effort, no connectors. Everything it needs is in that repository and on this page.

Branch `build/truowa-rooms` from `origin/build/truowa` (where the town stands), with a draft pull request. Read first, in this order: `AGENTS.md`, `docs/light-kit.md`, `docs/furnish-while-building.md`, `docs/rooms-for-furnishing.md`, `docs/layout.md`, `docs/cost.md`, `docs/solved-materials.md`, `docs/argonia.md`, `docs/handover.md`, then `cities/truowa/PROGRAMME.md`. They bind you, the owner's words in them above all. His newest bearing on this: whatever looks as if a player could take it is a held item; every room serves the player; no room is a near copy of another; most books are fixed and some are real ones.

**What Truowa is.** Traders who wouldn't live under the Xeech-Leel joined their platforms into one wooden floor 9 metres over Lake Ulaish, and the harbour is underneath it. Most are Argonian, of Lilmoth's stock; a few are Imperial, Khajiit and Bosmer. They outfit hunters and salvagers for the lake: tridents, light scaled armour, oilskins, waterbreathing. Everything comes up through the floor by hoist or stair, and water shows between the boards.

**No Fal and no picture maker.** Nothing is generated. The studies to read against exist: `docs/identities/stilt-reed/studies/` (`lake.jpg` and the rooms' own).

## The bar

Each room 90 by itself as a built room, and 90 by itself for its furnishing. Furnishing is finished by the counts of `rooms-for-furnishing.md` (aim at the middle of its kind, never under its barest tenth) and by the checks in code, with no stills taken while you furnish. At the end, and once for the first three, a sample drawn by a seed (one room in eight, at least three) is read cold by a fresh reader of your own; a fault it finds becomes a check in code run over every room. Stop at 90: no rounds for taste. `tools/solved.py` and `tools/furnished.py` pass; a room's model is at most 40,000 triangles, a ware and a piece of furniture as `docs/cost.md` says; ten sheet pairs more than the outside's for all the rooms together. Everything that has to work does: each door, each stair with headroom the whole way, each bed with a side to get out of, each seat facing its table.

## How a room is made here

- The house is written once, in `cities/truowa/houses.py`. Take the object from `HOUSES` and build the room with `house.inside(h)`, so that doors and windows agree with the outside. Front to -y, middle at the origin, floor at z = 0, metres. Change nothing in `houses.py`, `plan.py` or `town.py`; where a room can't work in its house, write the change you need as a comment on the pull request and go on with the next.
- Your files: `cities/truowa/rooms.py` (and files beside it that it calls), and `cities/truowa/draft/rooms/<slot>/`. The template is `cities/show-stilt-reed/lakerooms.py` with `dress.py`. `room.Room.write` has the show's name in it: make that an argument, the show's as its default.
- Each room gives `room.json` and `furnish.json` as `docs/furnish-while-building.md` says, with `serves` listing the ids of `programme.json`'s needs that it meets, `people` with who works and sleeps there, and the door's slot written `truowa/<slot>`.
- Models take the prefix `ARGTru` and the folder `Truowa`. Sheets: `python tools/export.py sheets show-stilt-reed` gives the finished ones in seconds; never paint them again.
- The kits stand at 96.2 (stilt-reed) and 95.9 (floating) in the register of kits; what you add to them is made to the same 95. New furniture is a last resort, made for its general case in `kits/argonian-stilt-reed`, never for Truowa alone.

Not in any room: a tally board, a ledger, a list, bills, a toll or an office of dues; a banner; a jail, a cell or a prisoner; anything of slavery; anything Nordic; a fire on planks without stone or an iron tray under it; the show's words "pledge", "unclaimed cargo" and "tally of the trade"; an altar to Sithis in a shop.

## The rooms, in this order

Inside measures are width by depth, then floors by their height. "Up" is the stair's well that the kit cuts in the east wall's side.

**Main quest 5 first: push these three as soon as they stand.**

| Slot | Measures | Its one idea | Fixed and must have | Beds |
|---|---|---|---|---|
| `HalfStair` | An open space, not an interior: floor from x 4.8 to 14.6, y 50.4 to 57.6, at z 4.8 in the town's frame (`town.py`, `tavern`). Write it as a `Yard` is in `cities/show-stilt-reed/yards.py`, kind inn | A drinking room hung half way up a stair: one side open to the stair, one to the lake, the street's own boards its ceiling | The counter stands at x 12.6, y 54.55, server to the east; four tables stand as in `tavern`. The table nearest the stair (6.9, 55.6) has Nedhiel's seat with her back to the lake and the player's across from it: a bench or two stools each table. Three bottles of ale on a shelf beside the counter in reach from in front of it, each able to be stolen. Kegs behind. A cooking pot hung over its own fire on a stone slab against the back wall (y 50.6), its cook's side clear. Cups, bowls of stew, bread, a dice cup or cards on two tables | 0 |
| `HalfStairRoom` | 5.6 x 4.4, 1 x 2.7 | The room he lets, a board's breadth from the noise, and his own corner behind a curtain | The rented bed with a chest and a lamp; Hums-at-Dusk's own bed behind a curtain or a screen; his locked store (kegs, rice, brandy, a strongbox) | 2 |
| `NedhielLoft` | 4.8 x 5.0, 1 x 2.25, a low reed roof | Two pairs of hammock hooks over each other, and one hammock | One hammock in use on the lower hooks; the upper hooks bare, clean and not rusted. Nets hung to dry, one of them half mended with the needle in it. Her cooking things for one. A shelf with her husband's book (a skill book on light armour or sneaking, a real one) and two Bosmer things: a bone carving, a jar of meat in salt. No leaf or plant food: she keeps the Green Pact | 1 |

**Then the rest.**

| Slot | Measures | Its one idea | Fixed and must have | Beds |
|---|---|---|---|---|
| `LampbearersHouse` | 5.4 x 5.6, 2 x 2.6, up at the east | Every lamp of the harbour comes home here to be filled | The Lampbearers': a counter, lamps hung at three heights, oil jars, torches in a rack, a mending bench with glass; a case table with two chairs for clients. Above: three beds, chests; fit to become the player's home, so a wardrobe, a bookcase with real books, a display shelf with room on it | 3 |
| `CraneHouse` | 6.0 x 7.2, 1 x 2.85, the trapdoor (-1.1, -0.4) to (1.1, 2.4) | The town's council sits round a hole with the lake at the bottom of it | A winch the player works, its drum and the rope's run over the trapdoor left clear as spot `winch`; seats for seven round the hole with no two alike, each merchant's own; a guard rail that lifts off; hooks, blocks, slings. No table: what is being judged lies in the net | 0 |
| `SaltAndTin` | 4.8 x 5.6, 2 x 2.6 | Salt below, tin above it, and the lake's own things in between | General goods: bins of salt in blocks, tin and iron tools on the wall, arrows, two hunting bows, lockpicks under the counter, sap jars, feathers | 2 |
| `HerbHouse` | 4.3 x 5.4, 2 x 2.6 | She dives for her own stock, and it is still wet | An alchemy table free to use (held station), potions and tomes of waterbreathing, weed and roots on lines over a dripping tray, a diver's weights and a knife by the door | 1 |
| `MapHouse` | 4.2 x 5.4, 2 x 2.6 | An old lake pilot who can't go out any more sells where he has been | Books real and fixed, charts hung and rolled, a sounding line on its reel, a great chart of the lake floor made of string and shell on the wall; a skill book on his own shelf above | 1 |
| `SailHouse` | 4.5 x 5.4, 2 x 2.6 | Coats that were sails | A clothier: oilskins on a line, an oiling trough, a long cutting table, bolts, sandals, hoods, a tall glass or a polished tin | 2 |
| `SpiceHouse` | 4.8 x 6.0, 2 x 2.6 | The best smelling room in town has a door nobody mentions | Cloth and spice: jars, scales, sacks with their mouths open. Above, behind a hung carpet, the room set aside for the Chainbreakers: two pallets, water, bandages, a file, plain clothes for a traveller. The merchant's locked chest | 2 |
| `FletcherHouse` | 4.4 x 5.8, 2 x 2.6 | A Bosmer who can't cut wood works in bone, horn and lake birds' feathers | A bench with a bow on it half laced, arrows by their kinds, feathers hung in bunches, a target above | 1 |
| `WatchHouse` | 6.0 x 5.4, 2 x 2.6 | A watch that looks out over water, so its wet gear is by the door | Spears and boat hooks in a rail, the chest of stolen goods (locked, in sight), a table with a meal and a game, five beds above, the captain's own behind a screen with her trophy | 5 |
| `TreeMinderHouse` | 4.8 x 5.4, 1 x 2.7, a tall reed roof | An empty pool | In the middle a low round pool of lake water, kept clean and warm by stones beside a small clay hearth, with no eggs in it. Gifts left for the Hist on a ledge; her bed; sap jars | 1 |
| `FloorLayersHouse` | 6.2 x 5.6, 2 x 2.6 | They live on offcuts of the town | A joiner's bench, planks in racks, pitch in a pot on stone, sections of old trunk with the worm's galleries in them; a dish of coins and small silver that fell through the boards; four beds above, one of them made up for the woman who works off an Owing | 4 |
| `FisherLoft` | 5.6 x 4.8, 1 x 2.25 | Three generations in one net | Four hammocks and a cradle, one hammock free to use, racks of roe, scales and pearls to harvest, a pot for the whole family on a clay tray | 4 |
| `SmugglerShed` | 4.2 x 4.0, 1 x 2.3, a hatch (0.4, 0.3) to (1.5, 1.4) in the floor | Nothing in it is for sale, and everything is | A fence: a bench, crates under sailcloth, bolts of cloth from Lilmoth in one of them (main case of the Lampbearers: leave spot `cloth`), a cot, the hatch under a mat with water below and a rope down | 1 |

**Last, when their kit's rooms are pushed on `kits/id-imperial-frontier`** (`kits/blackwood/lakeside.py`: Merchant, Smithy, Store, Cellar): merge that branch and furnish these for Truowa from its shells.

| Slot | Measures | Its one idea | Must have | Beds |
|---|---|---|---|---|
| `FactorHouse` | 9.0 x 7.2, 3 floors, `HOUSES["FactorHouse"]` | The one house with a front door for show | An Imperial of the council who teaches Speech: a table for bargaining with one chair better than the other, silks and wine; on the second floor a desk with a drawer that holds a letter for cloth bought cheap (spot `receipt`); on the third the best strongbox in town, in his bedroom; a maid's bed or a clerk's | 2 |
| `Smithy` | the back room of `HOUSES["Smithy"]` | Tridents | Tridents, spears, scaled armour on a stand; two beds; the forge, anvil, workbench, grindstone and tanning rack are outside in the yard: write those as a `Yard` | 2 |
| `SaltStore` and its cellar | `HOUSES["SaltStore"]` | Under the salt there is a door to the harbour | Salt in blocks and sacks to the beams, a strongroom with its own lock, porters' two cots in the loft; the cellar flooded .5 deep, with the opening 1.4 wide | 2 |

## Pushing

Push at least every 20 minutes. After each group passes, `python tools/export.py push truowa-rooms cities/truowa/draft/Data` (its own branch of exports), and one line on the pull request with the slots, their counts and what the checks say. Merge `origin/build/truowa` into yours each hour: the town outside goes on changing there, the houses don't. When every room has passed, merge `origin/main`, settle the conflicts and put your finished work on main yourself (`git push origin HEAD:main`); until then it stays on your branch. Decide from the files and carry on; write each decision with its reason in `cities/truowa/ROOMS.md`. You wait for nobody.
