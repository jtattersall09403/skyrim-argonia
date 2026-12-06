# The reviewer's sheet

Questions a person answers by looking at a made place: a room, a building, a street, a way in, its people, a whole
town. It is read after the cold look of the place-look skill (say what is in the picture before judging it), never
in place of it. It is not a script and no tool scores it: each answer is a sentence about what the eye saw, with the
image it was seen in.

The model is Project Tamriel's review: a reviewer who did not make the room walks it, fixes what is small, writes
down what was changed, and sends a substantial fault back to its maker (PT G64, G65). Ours does the same: a small
fault is fixed and listed, a large one goes back to the skill that owns it, and nothing is waved through with
"reads well".

Each question carries its source in brackets and where it can be judged: **[S]** from a studio still, **[G]** only
in the game (it goes on the walk sheet), **[S+G]** both. Sources: PT = Project Tamriel's interior guides, item by
item ([ITEMS](../research/pt-interiors/ITEMS.md)); IBK = [interiors-by-kind](../research/new-art/interiors-by-kind.md);
IDR = [interior-dressing](../research/new-art/interior-dressing.md); RG = [room-goods](room-goods.md); TL =
[town-life](../research/skyrim/town-life.md) rules; LT = [living-towns](../research/skyrim/living-towns.md); PIP =
[people-in-places](../research/skyrim/people-in-places.md); AW = [approaches-and-ways-in](../research/skyrim/approaches-and-ways-in.md)
and [town-approaches](town-approaches.md); TC = [town-character](town-character.md); HC =
[Helstrom's design](../../newworld/places/helstrom/design.md); SD = [skyrim-does-it-this-way](../research/skyrim/skyrim-does-it-this-way.md).

## What a studio still cannot show

Read this before judging any still. What the studio does not draw, or draws its own way, is judged in the game.

| The still shows | Why | Real fault or the viewer, in one step |
|---|---|---|
| A red CAPTURE FAILED banner | the tool's guess that the camera missed its subject | Look and decide by eye whether the still shows its subject well enough to judge, and say so in a line; ask for another angle only when it does not. |
| A lit fire as a plain soft flame; no smoke, mist, steam or sparks | a lit fire (`FXfire...`) is drawn as a simple flame with its light; other effects are not drawn | No flame where a fire stands: `pick` it; a base named `...Off`, or a fire ring with no fire record, is a real dead fire. |
| No glowing point where a light hangs | a still draws each light's effect on what is round it; the light's own mark shows only with `--helpers` | A pool of light with no lantern, candle or fire near it: `--helpers` shows the light; one with no fixture within about 30 units is a real fault (IDR C3-10). |
| A room's light and dark | a room is drawn in its cell's own ambient and lights, mixed as the game mixes them, with no shadows and no flicker (`--lit` adds a neutral fill for judging shape) | Darkness between lights and the warmth of a hearth are judged from the still; shadows, flicker and the outside by night are judged on the walk. |
| A dark lacquer, a glaze or metal with a soft sheen | an environment-mapped surface draws its highlights and a plain room's reflection, not the room's own | A surface black with no sheen at all: `look materials`. |
| Flat green, teal or sky colour past an open side | beyond a room's shell the studio draws its backdrop | `in <room> probe --all` lists openings onto the void: an opening is a real fault; colour behind a window or door the game fills is the viewer. |
| A wall or floor in one flat colour | a texture not held, or a near-black diffuse, or the real texture (walls, floors and furniture draw their normal maps, so relief shows) | `look materials`: a listed shape is drawn wrong; if not listed, compare with the source mod's still: flat there too is a real fault of the room (cold look). |
| A window or porthole glowing like lava | a glow map drawn as the surface's own light | `pick` it; judged in the game at day and night. |
| No people, animals, idle use of furniture | people are not drawn (strip legend) | Who is here, and doing what, is judged in the game. |
| No weather, fog, water movement, grass | not drawn, or drawn as a stand-in (`--grass` tufts, water.js surface) | Bare ground and still water are not faults; judged in the game. |
| No sound | never drawn | Judged in the game. |
| Far land and LOD | not the game's | Judged in the game. |

## A room

**Shell and materials**
- Does each wall, floor and ceiling read as a material: plaster with its stains, wattle, planks, mud, stone? [S] (cold look; IBK: houses mix 6 to 13 textures)
- Is the shell one style, rich, middle or poor, never mixed without the household's reason? [S] (PT G79, G81; IBK §4.2)
- Does the room fit the building outside: its shape, a little larger at most, its door on the outside door's side? [S] (PT G86 to G93, M10)

**Fire and cooking**
- Is the fire one built for indoors: a hearth, a stone-edged pit, an oven, never a camp's ring of logs and field stones on a timber floor? [S] (cold look; Bethesda's pit and iron arm)
- Is a fire meant to burn a lit fire (its base not an "Off" one)? [S] the base; [G] the flame and its light
- Does a pot hang from an arm, a spit, a tripod or a chain to a beam, over the fire? [S] (cold look)
- Is there somewhere to cook and eat: most homes have a pot or spit (79%) and a table (96%)? [S] (IBK §2)

**Light and fixtures**
- Does every light have its fixture, and every fixture its light? [S] by `pick` (IDR C3-10)
- Many small lights rather than one bright one; every seat, bed and work spot near one (a seat about 1.7 m)? [S] (PT G52, G136; IBK §2 F)
- Is a lived-in room warm, a ruin or cave dark between its lights, nothing green-cast from a flame too close? [G] (PT G128, G129, G142)

**Furniture and its use**
- Can you say who lives here, how many, their trade, wealth and culture, from the furniture alone? [S] (PT G45, M14; IDR C4)
- Large pieces set the layout: beds and chests against a wall, tables squared to the room, seats facing their table or fire? [S] (PT M15; IBK §2: bed on a wall 77%, seats face 69%)
- One bed place per sleeper; beds in houses, bedrolls only for camps, guards, beggars? [S] (TL 29, 30; PT M17)
- Is the middle open and every bed, seat and station reachable from the door? [S+G] (IDR C3-4; PT G59)
- No piece used as what it is not: a chair as a shelf, a rock as a stair? [S] (PT G77)

**Clutter and how it sits**
- Enough for the household and no more: a poor hut sparse, a trader's full; three bottles on a poor shelf is too many? [S] (PT G17, M21; IBK: 32, 43, 135 small things poor, middle, rich)
- Does each small thing meet its surface, from two sides close by: no gap under it, nothing sunk in? [S] (PT G99 to G101, I14, I15)
- Are things placed by a hand, not by arithmetic: a spoon in its bowl, an axe head-down against the wall, no row of three alike at one spacing? [S] (PT G19, G20; IDR C3-5)
- Is nothing on the bare floor that would not be there (cups, plates, food, books, coins)? Marsh rooms keep stores raised or hung. [S] (IDR C3-1, C3-9)
- Does furniture stand wholly on a rug or wholly off it? [S] (PT A18)
- One or two tapestry designs; books shelved as if read, never in a ruled line, one to three in a home? [S] (PT A19, A31, A35)
- Is the food mostly local and the drink fitting the wealth? Too many foreign goods make the world small. [S] (PT A22 to A25; RG)

**What hangs, and from what**
- Does every hung thing hang from something: a hook, a beam, a bracket, a rope with both ends tied? [S] (cold look; IDR C3-2)
- Do banners and hangings sit on their wall, their pole into the wall, their ropes clear of the ceiling? [S] (PT A20)

**Containers**
- Are the containers of this household's culture and province? [S] (PT G84)
- Are they at their true size: crates, barrels, chests never scaled; baskets and sacks within limits? [S] (PT G111 to G117)
- Does what a closet or chest would hold say who lives here (clothes of the people of the house)? [G] by opening it (PT M16)

**Beds**
- Is each bed made, with its bedding, and against a wall with its head to it? [S] (cold look; IBK §2)
- Do the beds match the household: a double for a couple, a mat for a grown child? [S] (PT M17; TL 29)

**Signs of the trade and the household**
- Is there one thing that tells this household's story (a debt, a hobby, a grief)? [S] (PT M19, G46)
- Does the trade show at its work spot: a bench, a rack, drying herbs, nets? [S] (IBK, what marks a trade; IDR C5)
- Are tableware and soft goods of the household's culture and band (no Nordic pottery in a Saxhleel house without a reason)? [S] (RG; PT A1, A3)
- Does any skill book match a skill of its owner? [S] (PT A36 to A38)

**What is left from the source**
- What here tells the source's story, not ours: another culture's emblem, a trade nobody here has, a quest item? [S] (PT G108; cold look)
- What is missing that any such room has? [S] (IBK §2, presence table)

**The door and arrival**
- What is the first thing a player sees from the arrival, facing as they are turned: one focal thing, not a sprawl? [S] (IDR C4)
- Are the arrival and the space in front of each door clear? Do doors sit in their frames? [S] (IDR C3-4; PT M13)
- Are floors joined by stairs, not trapdoors, with no gaps? [S+G] (PT G11, G31)

**Scale**
- Against the 1.8 m figure: doors, tables, seats, the ceiling (about 3.4 to 3.6 m)? [S] (IBK §2)

**Emptiness**
- Is any floor or wall bare without a reason? Houses leave about half their wall bare, not all of it. [S] (IBK §2 E)

**Copies**
- Is this room a near copy of another of the place or its source? Are two tables, two stalls, two shelves identical side by side? [S] (PT G69; IDR C3-11)

## A building from outside

- Does it say what it is from the street: a shop by its sign, an inn by its sign and its door, a home by its quiet? [S] (TL 35; PIP §13)
- Is its sign on the street side, naming the trade by its shape? [S] (TL 35)
- Does it sit on our ground: posts meeting the land, nothing floating, a deck at a walkable height? [S] (place-site; SD §3)
- Is it of one culture with its neighbours, or a stated exception? [S] (PT G83, G85)
- Is there a reason to go in: a service, a named person, a quest, a store? [S+G] (TL 23; HC: 82% of Skyrim's homes hold something)
- Is it open when its sign says it is? [G] (TL 34)

## A street and a square

- Does the street run to something worth walking to? [S] (AW 7)
- Is it clear to walk: no crate, rock or stall in the way, lanes reaching every porch? [S+G] (place-streets; LT §13)
- Is there light along it at night: lamps with fixtures, braziers? [G] (AW 8)
- Does a square have a use: a market, a well, a shrine, seats? [S] (TC)
- Are the pieces of one culture and the materials real, not flat? [S] (SD §4)
- Is something happening in it: someone working, selling, talking? [G] (LT §1.2, §14)

## A way into a town

Stand at each station of `strip` and ask:
- Do you arrive outside, facing in, the town's face in the first frame? [S+G] (AW 2)
- Is the landmark promised far out, lost under the walls or trees, then given back inside? [S] (AW 3)
- Does the road run unbroken to the threshold? [S] (AW 4)
- Do the outskirts show the town's living: a farm, a dock, a mill? [S] (AW 5)
- Is the threshold a pause with someone at it? [S] the narrowing; [G] the person (AW 6)
- Inside, within a few strides: a lamp, a door, a sign, a street on? [S] (AW 7)
- Does the town's music begin at the threshold, not before? [G] (AW 9)
- Where the way is water, is the landing a gate and the landmark seen across the water? [S] (AW 10)

## People and their day

- Do the people look different from each other, guards too? Do neighbours sound different? [G] (TL 39, 40; LT §14)
- Is each at work at their own station, not all at one spot or on one clock? [G] (TL 31 to 33)
- Is every shop's keeper inside in its hours, its door open? [G] (TL 34)
- At night, are they home, at the inn, on watch, and is nobody standing in the dark? [G] (TL 27)
- Is there a moment on arrival that says the town's quarrel? [G] (LT §1.2; TC)
- Do a few people stand out, rather than a crowd of the same? [G] (LT §1.5)
- No hostile in sight of the town's edge? [S+G] (TL 24)

## A whole town as a place in a game

- Can you say what the town is in one sentence, and does each layer say it: the gate, the ruler, the shops, the talk? [S+G] (LT §1.1; TC)
- Are most buildings not homes: an inn, shops, halls, a temple, workplaces, an oddity? [S] (HC: homes are a fifth of a city's buildings)
- Can a player walk into about 60% of the buildings at two in the afternoon? [G] (HC, Access counted)
- Do functions sit where a walker needs them: an inn and a guard inside the gate, shops round the market, power at the far end, the poor and secret at the edge? [S] (HC)
- Is any building plan used twice? [S] (HC; PT G69)
- Is the place heard: water, a tavern, embers, work? [G] (LT §1.7)
- Is there something to read and do in every quarter? [G] (LT §1.8)
- What would the owner say in the first three seconds? Write the sentence. [S+G] (cold look)

## On a walk in the game

At each stop of a walk, after the cold look, answer this sheet's questions marked [G] or [S+G] for what the stop
shows, each with a capture, on the walk sheet; feel is written as the walker's impression.
