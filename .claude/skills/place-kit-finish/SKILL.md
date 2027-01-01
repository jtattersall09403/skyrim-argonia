---
name: place-kit-finish
description: A kit-built place's outside finished to run as Skyrim's towns run - no model showing walkers its back, lanterns and windows lit by night, the streets joined into one model for each stretch of ground, and what its heaviest view costs to draw brought inside the budget, its dressing with it. Use when a kit's pieces and ground are in and right, after any change of its fixed pieces or their models, when a wall or a road's side is a hole, a window stays dark, or a view costs too much to draw.
---

# A kit's outside at Skyrim's cost

The last part of step 2a of the place path ([place-system](../place-system/SKILL.md)), over the pieces `place-kit-intake` placed. How a
kit is built cheap in the first place is [skyrim-asset-methods](../../../docs/design/skyrim-asset-methods.md); how a refused model goes
back is `place-kit-session`, A fault goes back to the kit; the cure is made in the kit's own part, for every place that uses it, since no kit is
made for one place alone (the same skill, "Use, extend or make new").

| # | Step | When |
|---|---|---|
| 1 | Backs and walked surfaces | as soon as the refs are in, before the ground and the build are fitted to them; the walked check again once the walking mesh is built |
| 2 | Lanterns and windows | once the pieces stand, for every place of the kit |
| 3 | The streets joined | once every piece, floor and light above is right |
| 4 | The whole cost counted, the dressing with it | after step 3, and again when the place's dressing is in |

## 1. Backs and walked surfaces

- `~/.argonia/bin/heavy python -m tools.places.kit_backs <place[,place]>`: walkers' eyes over the paving and the fields round it list
  each model that shows them its back, which the game does not draw, so a wall, a road's side or a roof turned about is a hole
  there. It also looks at each street door's leaf from the step before it and lists a door that stands behind its own wall. Each
  is refused: it goes back to the kit's session with its spot (its own checks are `lite.faces.backs(triangles, eyes)`, whose
  previews draw one side, and `lite.leaves.hidden`, before it exports), and only its model is taken again. The rooms are read the
  same way with `--rooms` (`place-kit-interiors`).
- In the kit's checkout `python kits/core/lite/walked.py <city>` walks a light kit's export, its outside and each room whose models are in it. A
  drawn step with nothing solid under it, or a solid that hangs in clear air over a walk, breaks our walking mesh there and goes back with
  its spot; only that model's solids are made again, its look untouched. A floor nobody can see (a solid to stand on with nothing
  drawn) goes back with its spot too: a missing sill is drawn, and a solid that stands out from its stone is made again.
- Once the pieces are placed and the walking mesh is built, `python -m tools.kits.economy.walked <place[,place]>` reads our own mesh. A place's outside is done on this check, never on the kit's own of the line above:

  | It finds | Its cure |
  |---|---|
  | a piece under a walked point that has no collision | `--write` gives it the shape people see, as flat stone prisms, in the model and in its copy in the street blocks; `python -m tools.places built edit <place> piece:<its name in the kit> --why "<why>"` then cuts the walking mesh round it on the paving, the check is run once more, and `reach` is asked along every walk the piece touches: a trunk made solid leaves 60 units of floor beside it (at 32 the walking mesh broke, at 56 to 60 it joined), or its stem is moved in the kit |
  | the walking mesh over a kit solid with neither a drawn piece nor our land within 0.6 m (42 units) | a floor nobody can see: back to the kit, as above, a room through a tower most of all: its solid wall stands where its inner wall is drawn, lean and all. Only a pocket with a solid less than a body's height (128 units) over it is left |
  | a bank steeper than a stair that rises from where people walk | back to the kit: a town's ground meets a height with a wall or a stair (measure it first: the foot of a leaning wall, near 70 degrees, is a wall) |

## 2. Lanterns and windows

Run it for every place of the kit before the streets are joined: a street's joined model takes its glass from these.

- **The first kit's lanterns.** `python -m tools.places.kit_lights <place> --outside --write` gives every pane of lantern glass the
  glow Skyrim gives a lit window and sets Solitude's street light, brighter by night, at the glass of as many lanterns as can have one
  8.4 m (588 units) or more from the next. The glass is the kit's texture for it (`--glass`, Gideon's `amber`). It fails on a lantern left dark or two
  lights too near. The same run gives every house window its night, dark by day and full after dark: a glow picture made from the
  kit's window texture (`--window`, Gideon's `quarry`), and on each piece with a window the region Solitude's houses name.
- **A light kit** places its own street lights, one row each in `fires.json`: `kit_fires` lays them and gives them the night, so
  `--outside` is not run for it. Its windows glow at every hour until `kit_lights <place> --windows --window <the kit's glass>
  --write` (Tsonac's glass is `glow`, Thorn's the shapes called `paneglass`).
- **A sheet the kit made glow** because the day shines through it from above (a great leaf's under side) takes the sun's hours by the same
  command with `--sun`. Under a roof of rock no day shines through anything: a room's model with such a sheet at its daylight strength
  reads as fire, and goes back to the kit.
- **A new kit's glass** has its row in `kit_lights.NIGHT`; from then on every model `data`, `changed` or `swap` writes gets its glow
  as it is written. The draft check fails on a placed lantern or window that stays dark.

## 3. The streets joined

The streets are drawn as one model, a block, for each 40 m of ground, made once when the outside is in and standing from then on. A changed kit
piece (moved, come, gone, or its model or its glow changed) changes the block of its own square and no other: `python -m tools.places built edit <place> ...`
(`place-change`, Making the change into what is built) makes that block as part of the edit. The draft check and `tooling/check_my_place.sh` fail on a square whose
block no longer draws what stands there, since its pieces are then drawn alone, right but dear.

`python -m tools.kits.economy.blocks <place> --write` is the same step by itself: it makes only the squares that need it, and says when there is none.
`--squares <2_-3,...>` makes those asked for; `--all` makes every square, once, when a place's blocks are first made or somebody asks for all of them.

**A light kit** (its shade in its models' corners) is right-sized as made, so nothing of it is cut: seconds a place.

**The first kit** has each part cut to the nearest spot a walker can see it from. A picture from a stand shows only what that stand
sees, so the cut is proved by glances first and looked at second:

1. `python -m tools.kits.economy.blocks <place> --squares <the changed ones> --out <folder>` makes the cut and changes nothing.
2. `python -m tools.kits.economy.holes <place[,place]> <folder>` sends some 1.5 million glances from walkers' eyes all over the city
   into the pieces and into the blocks. It lists each piece with a hole wider than one degree of the eye, or that lets more than one in
   twenty through, and writes them to `<folder>/leaks.json`.
3. `blocks` again with `--mend <folder>/leaks.json` leaves those pieces whole; then step 2 again, until it lists none. A kind of
   thing on the list everywhere (hung cloth, thatch, panes, hanging moss) is a fault of the cutting code, cured there once for every city
   (`CLOTH`, `FIBRE`, `LEAFY` in `blocks.py`), never by mending each.
4. `tools.kits.shot` compares both from the same stands: an outline change under 0.2 in 100, nothing seen from behind, and one
   `reader` sitting that finds nothing plainly broken by the cut. The stands include a banner, a lit lantern, a thatched roof and a
   tree's moss close to, since those are what a cut spoils.
5. `blocks` with the same `--mend` and `--write` makes the game models of those squares and their entries in the place's `kit_blocks.json`. The kit's other
   places are looked at, since their pieces hide one another's, and stay as they are. Each written cut leaves its `leaks.json` for the
   next one, which starts from it without `--mend`.

## 4. The whole cost, counted

    ~/.argonia/bin/heavy python -m tools.kits.view_cost <place[,place]> [--check] [--at=X,Y,Z,HEADING]

The places a player sees together go in one run. It counts the heaviest view with everything in it (what is built, dressing, plants, lamps) and prints which
things cost most; `--at` counts one stand.

It is for a place built from a kit of ours. A carried place stays as its maker joined it: it may be counted, and no figure is held against it.

**The target is the frame rate Jal-Veesa and Helstrom give in the game**; no count is that target. How it is read is `place-walk`'s (Memory and frame rate). Two
counts stand in for it off the game:

- **The budget**, which `--check` holds and every new place is made inside: 1,750 draws, 920,295 triangles, 330 textures, 60 lamps, 90 layers of leaves and other cut-out
  cards, no lamp that casts a shadow outdoors. It is the smaller of what those two leave room for and what Skyrim's own artists put in one view ([what stands in one view](../../../docs/design/skyrim-asset-methods.md)).
- **Skyrim's heaviest walled city**, which the lane check holds every change to: 2,890 draws, 920,295 triangles and 364 textures in the heaviest view, or in each of the
  three the place's own figure where main is over it already.

**What is joined.** The build joins the dressing of every place built from a kit in squares of 40 m, or 20 m where more than eight lamps reach (`tools/places/joined.py`); there is nothing to run.
Into the square goes each plain static, and each plant and small tree our own code planted, which stands still there as Skyrim's ivy and moss do; every
solid shape in it is cut to what a walker two metres off can tell. A thing that opens, burns, glows by the hour, is taken, has its picture swapped by its record, or
sways because a builder or a hand planted it so, is drawn by itself, once for each of its materials, each time it is placed.

A place that stands is cut further only when he asks (the ruling `P-triangle-cutting-stops-until-his-walk` in `docs/rulings-index.jsonl` says which wait on his walk). A place being made is made light as it goes.

A place comes out at its cost the first time, because each part is made light where it is made:

1. **The built part** is its kit's session's, made inside the share of the view that `place-kit-session` gives it (Made to its cost the first time). Its things that open or are sat on are cut as they are taken in (`tools/kits/economy/alone.py`).
2. **The dressing** is `place-interiors`', and its one command spends no more than the street needs, before it writes anything:
   - a dear held piece (over 700 triangles, or of several materials) gives way to the light one that looks right in its place, by `newworld/sources/life/light_kin.json`,
     one row for every place. What a trader of the place sells, and what stands for sale at a stall, stays as it is;
   - a small plant with room round it stands nearer the size it was modelled at, where it shows more for the same triangles;
   - each plant is weighed by what walkers see of it against its triangles, and one that shows too little is not planted, while every street stays over Skyrim's dressed share;
   - a stall sets out its seller's light wares, and the dear ones (a mask, a medallion, a helmet of several thousand triangles) stay in his chest.
3. **What a view still has too much of** is read off the count's list. A piece that is dear for what it is gets its light kin in that table. A cask or a crate
   that nobody opens is a static. Then fewer fires near one another. Goods come last, since a full stall is what the place is for.
4. **Occlusion planes** spare the draws and triangles of what stands behind a wall. A kit's own come in with its pieces (`place-kit-intake`). Where it gave none,
   `~/.argonia/bin/heavy python -m tools.places.occluders <place> --write` sets them inside the place's own closed walls and buildings, where no ray gets out and nobody
   walks. It is run once the walls stand; when one moves, its own plane is moved with it. The count leaves them out, as it does for Skyrim's cities.
5. **Lamps** and shadow lamps by `place-light`.

Dressing that stands is made lighter only where that is asked for: `python -m tools.places.placing thrift <place> --write "<why>"`, then its edit.

## Tested on

`python3 -m pytest tools/tests/test_kit_economy.py tools/tests/test_kit_lights.py tools/tests/test_places_joined.py
tools/tests/test_places_occluders.py tools/tests/test_placing_thrift.py tools/tests/test_kit_blocks.py`, then the place's edit and `draft check` (`place-check`).
