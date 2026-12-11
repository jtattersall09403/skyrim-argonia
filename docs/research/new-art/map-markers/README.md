# Map markers for Black Marsh: how Skyrim does it, and how ours would go in

Draft design work for the owner's look ([nw-art](../../../phases/nw-art.md), row A24). Nothing here is in the game.
The sheet itself (Skyrim's markers beside ours, at large size and at game size) is a private page on the build
machine at `~/.argonia/scratch/map-markers/index.html`, because it shows Skyrim's own art. The table of every type
is [table.md](table.md).

## How Skyrim does it (measured, 2026-12-10)

**The types.** A map marker is a placed reference with a type number. The type list is fixed in the game. The world
map reads it as an index into one list in `interface/map.swf` (`Map.MapMarker.IconTypes`, read from the
decompiled script). That list has 66 entries:

- 0 to 34: the place types. Empty, City, Town, Settlement, Cave, Camp, Fort, Nordic ruin, Dwemer ruin, Shipwreck,
  Grove, Landmark, Dragon lair, Farm, Wood mill, Mine, Imperial camp, Stormcloak camp, Doomstone, Wheat mill,
  Smelter, Stable, Imperial tower, Clearing, Pass, Altar, Rock, Lighthouse, Orc stronghold, Giant camp, Shack,
  Nordic tower, Nordic dwelling, Docks, Shrine.
- 35 to 52: a castle and a capital marker for each of the nine holds (Riften, Windhelm, Whiterun, Solitude,
  Markarth, Winterhold, Morthal, Falkreath, Dawnstar).
- 53 to 59: Dragonborn's types. Miraak's temple, Raven Rock, the standing stones, Telvanni tower, to Skyrim, to
  Solstheim, Castle Karstaag.
- After them come markers that are not places: door, quest target, quest door, many quest targets, the player's own
  marker and "you are here".

**Where the art lives.** Each type is a vector symbol exported by name, `<Type>Marker` and
`<Type>MarkerUndiscovered` (for example `NordicRuinMarker`). In the game's own files they are in
`interface/map.swf` inside `Skyrim - Interface.bsa`. We play with SkyUI, and SkyUI moves them into its own
`interface/skyui/mapmarkerart.swf`, so in our game that is the file to change. The compass draws its markers from
one symbol in `interface/hudmenu.swf`, "Compass Marker": a clip of 152 frames, one frame per type, with the
location frames (5 to 63) and the undiscovered frames (72 to 130) in two runs in the same order.

**Size.** The menus are drawn on a 1280 by 720 stage and scaled to the screen. A city marker is about 27 by 41 stage
pixels at rest (measured from the symbol at 4 times zoom: 110 by 163). A compass frame is about 41 by 34. The game
scales both: the map by its zoom, the compass by distance. SkyUI has a base size in its script that size mods
lower to 50 or 75 per cent. A marker need read only on the in-game map: our game has the compass strip off and plans
no paper map (owner, 2026-12-11: "no our game doesn't use the compass strip and we aren't planning the paper map any
more. Only needs to read on the in game map"). Our sheet tests each marker at 24 pixels on the in-game map's ground.

**The two states.** Both states share one silhouette. Discovered: a pale grey glyph with a dark rim, faded at
rest, growing and turning solid when the pointer is on it. Undiscovered: the same glyph in near black with a pale
rim, laid over the first. The rim is about 6 per cent of the glyph's height. Inner details (windows, doors) are
holes that show the rim colour. One colour, no gradient, no texture.

**How mods change them** (sources and links in [modding.md](modding.md); Nexus pages refused automated reading, so these
facts come from search results and the framework's own page):

- To re-draw a type, replace its two symbols in the art file with JPEXS FFDec (import an SVG or a shape). Atlas Map
  Markers and the paper-map marker mods do this.
- New types cannot be added by a plugin alone: the type is a number the menu looks up in its fixed list.
- New types need SKSE. Map Marker Framework (Exit-9B, <https://github.com/Exit-9B/MapMarkerFramework>) reads
  `Data/MapMarkers/<plugin>.json`: each icon points to a swf with exactly two exported sprites (discovered,
  undiscovered) and a scale (it suggests 1.33 for towns, 0.67 for small places), and each marker reference is
  given its icon. CoMAP (<https://www.nexusmods.com/skyrimspecialedition/mods/56123>) does the same with JSON
  and no plugin. Neither is in our mod list today.

## What our places use now

`tools/newworld/world/mapdata.py:54` gives a type only to settlements: city to City, town to Town, village and hamlet
to Settlement, outpost to Camp, lookout to Landmark. The built places: Helstrom (City), Jal-Veesa (Town), the three
outposts (Camp). Karsh-Naal, a tribal camp, gets no world marker yet. The province's 259 places come in 31 kinds
(`newworld/story/data/db/place_kind.jsonl`); 22 of those kinds have no marker type yet. The table gives each kind
its type.

## How a round is made and shown

Each round is iterated by the agents until every measurable bar is met (distinctness at or under Skyrim's own
closest pair, every glyph reading at game size on the in-game map's ground) before the owner is shown it; a choice is
put down to him only from his own words (owner, 2026-12-11: "your job is to iterate these rounds until whatever
necessary bars are hit").

The finish is bone and obsidian only (owner, 2026-12-11: "Do the obsidian and bone ones only, I don't like the
others"). His page shows the final best set: each marker beside the Skyrim original it stands for, what it is used
for and why ("I need to see the final best set, what each is used for and why, against the Skyrim original"). The
working (rounds, scores, the finishes tried) goes on a second sheet.

## How the made icons would go in, once approved

One step, re-drawing only; no new types. The compass is not re-drawn: its strip is off in our game.

Open SkyUI's `mapmarkerart.swf` in JPEXS FFDec on the play machine, and replace the two symbols of each type we re-draw with our vector glyph (each icon traced to SVG first). Ship the changed file as our own
   interface file, as the retheme tool already ships our themed menus (`tools/ui_theme/retheme`).

Then `mapdata.py` gives each place kind its type from the table. Every place kind fits one of Skyrim's types, so
no SKSE framework is needed. If we later want more types than Skyrim's list has room for, Map Marker Framework is the
way, with its JSON beside our plugin.

## How the glyphs were made

Fal's Nano Banana 3 (`google/nano-banana-3`), the model Fal recommends for flat icon sets, at 1024 pixels: one black
silhouette on white per type, from a written subject and one shared style line. The Archwardens' post was made by
its edit model (`google/nano-banana-3/edit`) from the stencil of the Archwardens' own banner. A script then cleaned
each picture: it cut it to a black-and-white shape, removed specks, filled holes too small to show at 24 pixels,
slimmed every part a little, fitted it to one box and drew both states with one edge. Nothing was redrawn by
hand, and nothing is in vector form yet; tracing to vector is the first install step.

Two rounds of review. Round 1: 59 pictures over three passes of my own. Round 2, after the lead's notes: 21 more,
which gave every stone building its own silhouette (fort, keep, Imperial ruin, prison), set the city, town and
village apart by shape, and drew the sunken ruins, the estates, the outlaw camps and the state's posts as the
records describe them. Round 3: 5 more, for the city, town, landmark, prison and landing. Round 4 drew the set from our places
([round4.md](round4.md)): 8 more. 93 pictures in all, about 5.40 US dollars of Fal fees.

**The two states, measured.** Skyrim's `<Type>Marker` (discovered) is a pale glyph with a dark edge;
`<Type>MarkerUndiscovered` is a near-black glyph with a pale edge, laid over it. The undiscovered sprite's pale edge
is 35 to 55 per cent of its painted area. City, town and settlement are all about 160 pixels tall at 4 times zoom:
Skyrim sets them apart by silhouette, not by size. Ours use the same pair of states with a thinner edge.

Rounds 5 and 6 (every place typed, the set in obsidian and bone, the bars met): [round6.md](round6.md).
