# How Skyrim makes good-looking, cheap assets, and the budget our kits are held to

Every kit and every asset of ours is made the way Skyrim makes its own (owner, #131, 2026-12-23), and a kit city costs
the machine what a Skyrim city costs, by every means Skyrim uses and not by triangles alone (owner, chat, 2026-12-23).
How a place looks is the owner's bar and is never spent to save cost: a cost change that can be seen in stills from the
same eye is undone.

**No kit is made for one place alone**: a piece that is made is made for its general case, in the kit it belongs to ("Use, extend or make new",
the skill `place-kit-session`).

**When a piece is worth making** (owner, chat, 2026-12-23: "I'm not saying build everything ourselves, or always use
owned assets if they exist, I'm saying something smarter in between"). Piece by piece, in this order:

1. A loose thing that looks as if a player could take it is an item he can take, and nearly always the held one (garlic,
   a cup, a book, a sword). A new item is made now and then: its own small model, weight and value within those of like
   items, its row in the item database. A new weapon is made only on purpose and works as one held weapon (class, grip,
   length, reach, speed, damage). No armour or clothes are made. Hung herbs, garlic, fish and game are harvested where
   they hang, as Skyrim's own are; tools and rope that hang may be part of the room.
2. Where the people are Argonian, the mods' Argonian pieces, weapons and armour come first.
   A Hist tree is always one of the Hist models we hold, never a kit's: a kit build marks its spot, footprint and
   height, and our intake stands the held tree there (owner, chat, 2026-12-23).
3. Any other held piece, Skyrim's or a mod's, is used where a still of it in the place already looks right.
4. A new piece is made for what sets the place's character and looks plainly wrong as held (furniture, fixed
   fittings), and for what matters to the eye and nobody holds.

Each made piece carries one line: which held pieces were tried, and what the still showed.

A copy stands in the kit repository as `docs/skyrim-asset-methods.md`; this one is the original, and both change together.

Every figure here was read from Skyrim's own files on 2026-12-23 by `tools/kits/budgets.py` (every mesh of
`Skyrim - Meshes`, every texture head of `Skyrim - Textures`, every placed reference of `Skyrim.esm`; the mods we load
are not in it), unless another source is given. Run it again with `python -m tools.kits.budgets measure`, `cells`,
`kit <folder>` or `place <ids>`. A picture of a mesh with its figures, wireframe and collision:
`python -m tools.kits.picture <out.jpg> <mesh>...`.

## 1. The budget

A kit author designs to the middle column and stays under the last. Going over the last is allowed for a named landmark
only, and the city's total still has to fit.

### A kit piece (a wall, a stair, a roof bay, a post; up to about 8 m)

| | Aim for | Never over | Where it comes from |
|---|---|---|---|
| Triangles | 300 to 1,500 | 6,000 | Skyrim's sets: middle 284 (Whiterun) to 1,583 (Nordic ruin); nine in ten under 1,571 to 8,608 |
| Triangles a square metre of surface | 5 to 20 | 45 | middle 4 to 24; nine in ten under 24 to 131 |
| Shapes (each is one draw) | 3 or 4 | 8 | middle 3 to 5; nine in ten 6 to 15 |
| Textures | 3 or 4 | 7 | the same as shapes: one shape a material |
| Texture pixels a metre | 450 to 650 | 950 | town sets: middle 481 to 644, nine in ten under 865 to 941; ruins and caves are coarser, middle 272 to 299 |
| Widest texture | 2048 | 2048 | middle 2048 in the towns, 1024 in ruins, furniture and clutter |
| Collision | a simple mesh of about a seventh of the drawn triangles, or a few boxes | a quarter | middle share 0.11 to 0.21 |

### A whole building seen from outside

| | Aim for | Never over | Where it comes from (107 closed buildings of one mesh) |
|---|---|---|---|
| Triangles | 5,000 to 15,000 | 40,000, a landmark | middle 5,091; nine in ten under 15,285; the most 39,493 (Solitude's Bards College) |
| Triangles a square metre | 5 | 10 | middle 4.8; nine in ten under 9.4 |
| Shapes | 9 | 15 | middle 9, nine in ten under 15 |
| Textures | 8 | 13 | middle 8, nine in ten under 13 |
| Collision triangles | 400 | 1,500 | middle 414 |

### Furniture, clutter, plants

| | Triangles: middle / nine in ten under | Shapes | Pixels a metre, middle |
|---|---|---|---|
| Furniture | 826 / 4,932 | 2 / 7 | 563 |
| Clutter | 516 / 2,228 | 1 / 4 | 714 |
| Plants | 257 / 1,794 | 1 / 2 | 765 |
| Rocks and cliffs | 1,260 / 3,968 | 2 / 4 | 704 |
| Trees | 498 / 3,269 | 2 / 5 | 254 |

### What is loaded at once: 25 cells outside, one cell inside

The game holds five by five exterior cells around the player. Everything placed in them counts, dressing and plants
included; people do not.

| | Triangles | Draws (a shape of a placed thing) | Placed things | Models | Times each model is used | Occlusion planes | Textures, and their memory |
|---|---|---|---|---|---|---|---|
| Whiterun, the heaviest square | 909,137 | 2,778 | 1,095 | 303 | 3.6 | 44 | 313, 528 MB |
| Solitude | 979,674 | 2,964 | 1,103 | 254 | 4.3 | 45 | 338, 540 MB |
| Markarth | 930,510 | 3,477 | 1,188 | 356 | 3.3 | 38 | 304, 437 MB |
| Open Tamriel, middle / nine in ten under / most | 897,690 / 1,383,654 / 2,320,455 | 2,238 / 4,031 / 7,374 | 1,007 / 1,630 / 2,586 | 174 / 273 / 408 | 5.5 / 8.3 | 0 / 9 / 31 | 183 / 288 / 413; 379 / 540 / 728 MB |
| An interior, middle / nine in ten under / most | 266,763 / 1,351,043 / 2,964,582 | 916 / 3,612 / 7,987 | 418 / 1,486 / 3,093 | 136 / 305 / 530 | 3.2 / 5.6 | with rooms and portals: see 2.9 | 151 / 260 / 445; 211 / 316 / 538 MB |
| **A kit city of ours, the budget** | **under 979,674** | **aim 3,000, never over 4,000** | **aim 1,200, never over 1,650** | **under 350** | **3.5 or more** | **40 or more** | **under 340, 540 MB** |
| **of that, the kit's own part** (the rest is dressing and plants) | **529,000 in one view** | **1,500 before we join them, 750 after** | | | | | **90 textures, 340 MB** |

### What stands in one view

The target is the frame rate Jal-Veesa and Helstrom give in the game at 1080p on the play machine, 60 frames a second. Read there by hand on
2026-12-24, by day, with the frame cap off: a walk through Jal-Veesa took 12.4 ms a frame in the middle, one through
Helstrom 15.4; 16.7 is 60 frames a second. At the cap, facing Jal-Veesa's heaviest view, the busiest thread of the
processor was 85 to 88 in 100 busy and the graphics card 67 to 68; under Helstrom's great Hist the card was full.

The budget is the count that stands in for it off the game, the smaller of two measures: what those readings leave room for
(draws, textures, lamps and leaves), and what Skyrim's own artists put in the heaviest view of a walled city (triangles). In its
heaviest view, with dressing, lamps and the world's own plants counted (`python -m tools.kits.view_cost <place>`), a place has at most:

| | Draws | Triangles | Textures | Lamps | Layers of leaves, cloth and other cut-out cards over the picture | Lamps that cast a shadow outdoors |
|---|---|---|---|---|---|---|
| **All in it** | **1,750** | **920,295** | 330 | 60 | 90 | none |
| The kit's own | 750 | 529,000: buildings, paving and rock 404,000, wares and furniture 125,000 | 90 | 40 | | none |

| Heaviest view, all in it, 2026-12-25 | Draws | Triangles | Lamps | Layers |
|---|---|---|---|---|
| Skyrim's five walled cities (without grass and people) | 2,099 to 2,890 | 0.54 to 0.92 M | 20 to 34 | |
| of these, buildings / dressing / plants | | 180,000 to 404,000 / 32,000 to 125,000 / 70,000 to 162,000 | | |
| Jal-Veesa | 1,516 | 1.00 M | 12 | 7 |
| Helstrom | 1,740 | 0.97 M | 40 | 89 |

The kit repository counts the kit's own share while a piece is made: the model writer stops at a model over the limit of its kind, and
neither its export nor its hand-over passes over the view (`docs/cost.md` there, with the limits by kind). Gideon, Thorn and Tsonac were
made before that limit; what each may have stands in `kits/core/lite/limits.json` there and only falls.

What a lamp costs in milliseconds is not in these readings; the budget is a count, and a place inside it is
no dearer than the two in any figure but by the room said above.

### A room's empty shell, before furniture

Measured in 193 interiors of Skyrim's towns, the shell being every placed piece from its building sets.

| | The shell: middle / nine in ten under | The furnished interior: middle / nine in ten under | Aim for a home's shell |
|---|---|---|---|
| Triangles | 39,389 / 190,874 | 159,019 / 432,794 | 15,000 to 40,000; a hall or palace to 190,000 |
| Draws | 292 / 1,085 | 616 / 1,793 | 100 to 300 |
| Placed pieces | 113 / 405 | 318 / 901 | 50 to 120 |
| Models | 29 / 71 | 119 / 233 | 20 to 60 |
| Textures | 30 / 50 | 162 / 265 | 30 |
| Lights | | 9 / 27 | one a fixture |

## 2. The methods

### 2.1 Pieces on a grid, used many times

Skyrim builds from sets of pieces that meet on a grid: footprints that are multiples of each other, the snap half a
footprint and as large as it can be, the origin on the ground plane and centred, one doorway size across every set, a
small "glue" set where two kits meet (Burgess and Purkeypile, GDC 2013, in `docs/research/new-art/buildings.md` C.1).
Measured grids: Whiterun's inside floors 256 and 1024 square and walls 512 long; Imperial halls 128 (the same file and
`.claude/skills/place-kit-rooms/SKILL.md`). A model is used 3.3 to 4.3 times in a walled city and 5.5 times in open
country. Reuse is a saving in memory and authoring, not in draws: each placed copy is still drawn.

The city kit (`jtattersall09403/codex-city-kit-builder`) joins by sockets, bearing planes and fitted party walls
instead of a fixed grid. That is right for crooked streets, and costs reuse: Gideon's pieces are used 3.4 times each, inside
Skyrim's range, but by carrying 763 models where Skyrim's cities carry 254 to 356.

### 2.2 Detail in the texture, form in the triangles

This is the main reason Skyrim is cheap. A Whiterun house is 7,335 triangles: its roof is a few dozen flat triangles
with a shingle texture, its walls are planes with plank and plaster textures, and the triangles go to the outline (the
carved gable heads, posts, eaves, steps). Rules that follow:

- Spend triangles where they change the outline against the sky or against the next wall, or where a person walks or
  touches. A board's edge, a nail, a chamfer under 3 cm, wood grain, tool marks and mortar are the normal map's.
- A flat surface is flat: two triangles, whatever its size. Never cut it finer to carry detail.
- Never model what cannot be seen from where a player can stand: the back of a board on a wall, the frame inside a
  closed house, the underside of a floor nobody goes beneath.
- A row of small alike things (tiles, shingles, reed, wattle, bars) is one plane with a texture, with real edges only
  at its rim, and an alpha-tested card where light must pass through.

### 2.3 Tiling textures, shared by a whole town

86 in 100 of Whiterun's meshes, and 72 to 94 in 100 of the other building sets', repeat their texture over the surface.
One material is one shape. A set shares a few textures: a square metre
of wall costs no new memory. Trims (a carved band, an edge, a beam end) come from strip textures laid along the piece:
`Skyrim - Textures` has 40 with "trim" in the name, `woodedgetrim01` and `stoneedgetrim01` among them, used across
kits. Formats: colour BC1, or BC3 where it needs alpha; the normal map BC3 with the shine in its alpha. Sizes 2048
at the most; the smaller copies (mips) always present.

### 2.4 Vertex colour: shade, damp and dirt for nothing

91 to 100 in 100 of every building and ruin set carry vertex colours. They darken corners and the undersides of eaves,
stain the foot of a wall and break up a repeated texture, with no texture and no extra draw. Gideon's kit has none.
For us: bake corner shade (ambient occlusion) and a damp foot into vertex colour in the export; the shader flag is
0x20 in the second flag word (`docs/design/lod.md`).

### 2.5 Shader and alpha

Skyrim's buildings use the plain lit shader (type 0) for walls and roofs; the glow type (2) with a `_g` map on lit
windows (0 to 20 in 100 of town meshes); environment maps on 0 to 13 in 100 of the building sets, and on 63 in 100 of the
Dwemer metal. Cut-outs are alpha tested, not blended (9 to 78 in 100 of building meshes carry one: lattice, thatch edge,
moss). Two-sided is rare on buildings (0 to 15 in 100) and usual on leaves (82).

### 2.6 Collision

Skyrim gives nearly every building piece one simplified mesh (74 to 99 in 100), about a seventh of the drawn
triangles; boxes and hulls are for clutter. The city kit writes boxes only (`targets/skyrim-se/writer.cpp`), 781 of
Gideon's 1,015 models with some and 234 with none, at 0.4 in 100 of the drawn count: cheap, and right for walls,
floors and steps. Stairs: Skyrim's treads are real steps of 14 to 24 units, sometimes a ramp
(`docs/research/new-art/buildings.md` H.1); our walking mesh climbs 32 units and 45 degrees
(`tools/navmesh/params.py`). A roof, chimney, creeper or paving laid on ground needs none.

### 2.7 Far-off models

Past the 25 loaded cells the game draws only merged far-off blocks, made from each model's `_lod_0` (and `_1`, `_2`).
Skyrim's share of the full model is 0.137 at the middle; nine in ten of its blocks hold under 9,327 triangles at the
first level and 14,263 at the second; a thing under 512 units gets none (`docs/design/lod.md`). Skyrim's
buildings have no levels of detail inside the loaded cells: a full model is drawn whole at any distance up to that edge.
The format has a shape that can lose detail there (BSLODTriShape), and Skyrim uses it on 34 of 20,773 models, plants and
trees all; its two distances are settings (`fMeshLODLevel1FadeDist`, `fMeshLODLevel2FadeDist`), 4,000 and 1,600 units in
the game's Low preset, 6,000 and 3,000 in Medium, 999,999 in High and Ultra (Skyrim's own archives and presets, 2026-12-24). This is why the full
model must be cheap, and why the kit's "distant" cut saves nothing near the player.

A walled town has a second way. Whiterun, Solitude and Windhelm are each a world of their own behind the gate, and the
open world holds another town outside: its walls whole, and each house as a small model made for it (`...lod.nif`). The
17 of Whiterun that can be paired have 0.036 of the full house's triangles at the middle (149 to 1,328 against 3,361 to
20,103) and one draw in place of ten. All of the town's own set that stands in the open world within 12,000 units
of its middle comes to 2,058 draws and 255,000 triangles for Whiterun, farms and stables with it, 577 and 220,000 for
Solitude, 427 and 218,000 for Windhelm (Skyrim.esm and its own archives, 2026-12-23). A city of ours that
stands open in the world has no such switch: what is seen from outside the walls is the street blocks themselves, so
their draws and triangles have to be right for that view too.

### 2.8 Fewer draws: whole blocks as one model

Skyrim ships a house as one model, never as forty placed parts, and a street of them as one model too. Its five
walled towns hold 178 to 367 building pieces each and draw 1,051 to 1,439 shapes of them. Windhelm's stone quarter is
one model of 45 shapes and 8,188 triangles, its grey quarter one of 35 and 10,556, Solitude's castle one of 71 and
32,833. The middle piece has 2 to 4 shapes, nine in ten under 5 to 15.

So a kit may author as many small parts as it likes, and the game files join them: every part in one block of
40 m of ground becomes one drawn model, one shape a material (Gideon: 13,526 draws as built, 1,993 by blocks of 20 m, 861
by 40 m; Skyrim's own single pieces of a city span 80 to 160 m). Doors stay their own pieces. A shape is at most 65,535
corners (the format's limit). Before that, the cheaper way: join the shapes of one material in a building, use 9
materials at most in it, and put small materials on one shared sheet.

The same is done for the dressing, at the build, for every kit place (`tools/places/joined.py`): one model a square, a shape a
material, each thing its own collision where it stands. What is joined is said in `place-kit-finish`, section 4.

### 2.9 Not drawing what cannot be seen

- Outside: occlusion planes, upright, wholly inside closed solid mass. Skyrim sets them in its walled cities (26 to
  45 in each) and in the open world alike: 525 in Tamriel, at most 21 in one cell and 31 in 25 cells, and 53 on
  Solstheim, at most 22 in 25 cells. In Tamriel 370 of the 525 have their middle inside the box of a big placed
  model: mountains and rocks, fort towers, farmhouses and inns. The middle plane there is 13 m wide and 21 m high; in
  the cities 8 to 18 m wide and 17 to 38 m high. So: one in each long solid run (curtain wall, terrace, stepped
  temple, closed house), the biggest first, and no more than 45 in any 25 cells.
  A plane is right when no level or rising line from any point of it gets out to the open air.
- Inside: room and portal boxes. 244 of 558 interiors have them; those have 973 placed things at the middle and
  12 rooms. A home has none and needs none; a hall, a ruin or a dungeon over about 900 things gets one box a room.

### 2.10 Lights

An interior has 13 lights at the middle, 44 at nine in ten, with 2 and 6 casting shadows. At any spot no more than six
reach, four of them with shadows (`.claude/skills/place-light/SKILL.md`, 63 interiors). A big mesh is lit by every
light that touches it, so a street's long paving is cut where lamps crowd: the kit does this (`pack.py`, four lamps a
shape). Four a shape and six a spot are two different limits and both hold. Walled cities hold 24 to 29 lights in
their heaviest square, none with shadows.

### 2.11 The walking mesh and the file

The walking mesh is made from the collision by our build, never by the kit. A static is a BSFadeNode with
BSTriShapes, a lit shader and a texture set each; names, blocks and flags as `tools/newworld/niflod` and the kit's
writer make them, read back after writing. 70 units a metre.

### 2.12 A city by night

Measured in Skyrim.esm on its five walled cities. A street lantern is a light record beside the lantern, not in it:
Solitude's `SLightCandleStreet01` and Whiterun's `WRLightFireStreet01`, radius 512, 24 to 30 lights in a city, none with a
shadow, the light 21 to 108 units from the lantern (57 in the middle). 29 of Solitude's 30 take their strength by the hour
from the region `FXLightRegionInvertLightsWhiterun` (Skyrim.esm:08282B): 83, 60, 34 by day and 238, 184, 70 by night. The
glass shines by its own shader: own emission, colour 1, .804, .463. A window lit from inside is the glow shader (type 2)
with a glow picture, multiple 2 to 2.5, and all 76 such pieces in the cities take the hour from a region the same way.
A kit's lantern glass is one material of its own, and so is a window's pane, or neither can be lit.

## 3. Where our own papers disagreed, settled

- "500 to 8,000 triangles for a four-metre piece, 2,000 to 8,000 for a hut" (`buildings.md`, copied into the kit's
  `guide-skyrim-se.md`) was never measured. The measured figures are in section 1; 8,000 is the far end, not a middle.
- Texel density "150 to 500 a metre" (`skyrim-asset-pipeline.md`) was a guess. Measured: towns 481 to 644.
- 2K or 4K: 2048. Four thousand is for ground and rock only.
- A building made by an image-to-3D generator has no floor and no allowance of its own: it meets the whole-building
  budget in section 1 like any other, its round parts carried by the outline and its surface by the normal map. The
  one bar is high visual quality at Skyrim's own measured cost, by Skyrim's methods.
- A single kit piece (middle 284 to 1,583) and a whole building of one mesh (middle 5,091, most 39,493) are different
  things: compare like with like.

## 4. Gideon against the budget (2026-12-23, as it stands in our place files)

| | Gideon's kit | Skyrim, the same job | Times |
|---|---|---|---|
| One model: triangles, middle | 9,740 | 284 to 1,583 | 6 to 34 |
| nine in ten under | 100,343 | 1,571 to 8,608 | 12 to 64 |
| the most | 1,881,556 (Dibellaseum) | 65,758 (a moving Dwemer machine) | 29 |
| Triangles a square metre, middle | 191 | 4 to 24 | 8 to 45 |
| Shapes a model, middle / nine in ten | 4 / 14 | 3 to 5 / 6 to 15 | 1 |
| Texture pixels a metre, middle | 1,170 | 481 to 644 | 2 |
| A home's inside, one mesh and still empty (49 of them): triangles, middle | 525,812 | 266,763, a whole furnished interior | 2 |
| the most | 1,881,556 (Dibellaseum) | 2,964,582, the heaviest dungeon | |
| draws, middle | 36 | 916, furnished | |
| The heaviest outside roof (Hip11x3) | 610,083 | 39,493, the heaviest whole building | 15 |
| Heaviest 25 cells: triangles | 61,088,922 | 909,137 to 979,674 | 62 to 67 |
| draws | 14,006 | 2,778 to 3,477 | 4 to 5 |
| placed things | 2,604 | 1,095 to 1,188 | 2.2 |
| models | 763 | 254 to 356 | 2 to 3 |
| textures, and their memory | 84, 576 MB | 304 to 338, 437 to 540 MB | 1.1, before any dressing |
| occlusion planes | 0 | up to 45, one in each long solid run | |
| vertex colours | none | nearly every mesh | |

Where the triangles are, outside, of 63.4 million placed in Gideon and Giovesse: oak 10.1 million, dressed stone 9.3,
fired tile and brick 6.2, weathered copper 5.6, iron 5.4, driftwood 4.8, cedar 3.0, smoked tile 2.6, ivory stone 2.4, cord
2.3, bronze 2.1. The walls (plaster, ochre, brick, ashlar, wash) come to 0.8 million together. So the walls are right
already, and the timber, the carved stone, the roof tile and the metal are modelled at 2 to 3 cm where Skyrim uses the
normal map. The kit's own far cut of the same models comes to 1.43 million, inside reach of the budget.

Its texture memory goes to 20 of its 86 textures at 4096 square, where Skyrim's towns stop at 2048. At 2048 throughout
all 86 would take 344 MB, and the dressing has room.

Frame time, walked in the game at the same spots before and after the streets were joined and cut (23 December 2026, 1080p,
milliseconds a frame; draws and triangles are the city's own in that view, from the files):

| view | before: draws, triangles, ms | after: draws, triangles, ms |
|---|---|---|
| Coach Gate, looking in | 10,252, 46.5 M, 49.8 | 626, 4.3 M, 27.5 |
| Castle court | 10,313, 46.0 M, 39.7 | 665, 4.2 M, 27 |
| River side | 10,731, 46.3 M, 64.9 | 664, 4.2 M, 29.2 |
| Outside, south | 12,644, 56 M, 71.4 | 680, 4.7 M, 36 |
| Blackwood Way, day | 5,354, 25.8 M, 43.9 | 372, 2.6 M, 31.2 |
| Pilgrim Lane, night | 5,593, 27.1 M, 41.5 | 394, 2.8 M, 29.1 |
| Blackwood Way, night | 5,354, 25.8 M, 33.7 | 372, 2.6 M, 34.4 |

With the city behind the eye the frame is 25 ms, so the city adds 2 to 11 ms after the cut. Joining has a price at
night: a joined block is reached by 8.4 lamps on average where a single piece was reached by 1.9, and 48 in 100 block
shapes by more than four, against 14. The cure is fewer lights, no two nearer than Solitude's 588 units, and every
other lantern glowing without one (`tools/places/kit_lights.py`).

## 5. The recipe for a kit author

1. Set the building's budget before modelling: triangles, 9 shapes, 8 textures. Choose the materials for the whole
   place first, from its coarse whole build, and hold the list to about 25.
2. Model the outline and what a hand or foot meets. Leave the rest to the normal map (2.2).
3. Leave out what is never seen. A house entered by a load door is a closed shell with a painted recess.
4. One shape a material a building. Two materials with small areas share one sheet.
5. UVs in metres, 512 pixels a metre, 2048 textures repeating every 4 m.
6. Vertex colour: corner shade and a damp foot, made by the export.
7. Collision by boxes or a simple mesh; the far-off model; the lamp check.
8. Measure: `python -m tools.kits.budgets kit <folder>` (seconds; only changed meshes are read again), then stills
   before and after from the same eye (`tools/kits/picture.py`).
9. The place: the 25-cell total, occlusion planes in the long solid runs, then the walk for frame time.
