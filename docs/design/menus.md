# The main menu and the loading screens

The owner approved both mock-ups on #128 (2026-12-15): "Implement that for our game now, including our rotating
selection of Argonia facts" and "I also love this homepage, implement this too ... with one of the new fonts". This
page is how they are built. The design page (`docs/research/ui/`, the private page `ui-design`) holds the wider
interface plan; nothing else from it is in the game.

## How Skyrim builds them (read from its files, 2026-12-15)

- **Main menu.** `interface/startmenu.swf` draws the list over a 3D scene. The scene's model is
  `meshes/interface/logo/logo.nif` (`logo01ae.nif`, `logo01ae_animated.nif` in the Anniversary build): a lit
  `BSLightingShaderProperty` model in the X-Z plane, y 14 to 19.6, z -37 to 37. The list's face is fontconfig's
  `$StartMenuFont` (Futura Condensed).
- **Loading screens.** One loading screen record (LSCR) per text. Each has a model (a STAT) drawn behind
  `interface/loadingmenu.swf`, a scale, rotation and translation, and conditions. The engine picks one eligible record
  at random on each load. Dragonborn holds its screens to Solstheim with `GetInWorldspace`. The text field is
  right-aligned, 500 px wide on a 1280 x 720 stage, `$EverywhereMediumFont` at 22.
- **In our load order** SkyUI's copies of `startmenu.swf` and `loadingmenu.swf` win. No other mod ships either file,
  or a `fontconfig.txt`. Measured over the staged mods.
- **Loading screens in the load order:** Skyrim.esm 298, USSEP 114, Dragonborn 30, Dawnguard 19, King of the Murkmire 18,
  Survival Mode 13, Odin 6, Apocalypse 5, Fish 5, Hearthfires 4, Update 3, Adventurer's Guild 2.

## What we build

| Part | Made by | Where |
|---|---|---|
| The Hist plate: the approved loading mock-up with its fact text and level bar lifted off | `tools/newart/menus.py` | `textures/argonia/menus/loadplate.dds` |
| The menu plate: the approved menu mock-up with the list, version and old name lifted off, the R's gap filled, THE ELDER SCROLLS set over ARGONIA in Alegreya | `tools/newart/menus.py` | `textures/argonia/menus/menuplate.dds` |
| One flat plane per screen, laid out as Skyrim's logo is, u from -X to +X: both views show +X at screen right (measured on walk 128 by fitting the mock-ups to the stills; u from +X showed both plates mirrored). Size and centre in `menus.json` `planes`, measured from those stills to fill the screen with 3% over. | `menus.py` through `niflod` | `meshes/argonia/menus/loadplate.nif`; the three logo paths |
| The font library: Pelagiad (the menu list) and Alegreya Italic (the facts) | `menus.py` through `tools/ui_theme/fontlib.py` | `interface/fonts_argonia.swf` |
| The player's fontconfig with our library added, `$StartMenuFont` set to Pelagiad and `$ArgoniaLoadingFont` added for Alegreya Italic. Every other map is kept. | `menus.py` | `interface/fontconfig.txt` |
| The player's SkyUI loading menu with the fact field centred under the plate (860 px wide, top at 548 of 720), in Alegreya Italic, cream `#E9DFC6`. It is changed by JPEXS's XML round trip. | `menus.py` | `interface/loadingmenu.swf` |
| The player's SkyUI start menu with Bethesda's logo (`Logo_mc`), the Skyrim Updates panel (`MessageOfTheDay_mc`) and the Anniversary banner (`bg_Sky10`, `Sky10Text`, `Sky10SelectionHint_mc`) renamed and set off the stage, so its class never shows them. Changed by JPEXS's XML round trip; a file without all five stops the build. | `menus.py` | `interface/startmenu.swf` |
| One LSCR per fact of `story/lore/loading-facts.json`, model `ARG_LoadPlate`, translation (-53, 0, -5), no turning. A fact with regions shows only while the player is in one of them (`IsPlayerInRegion` over `ANW_Region_<id>`). | `tools/ArgoniaPlugin/Loading.cs`, in the Argonia.esp seed | `ARG_Load_<slug>` |
| Every other LSCR held off by a never-true condition (`ARG_LoadNever` = 1), as decision 0012 quarantines Skyrim's | `Loading.cs` | Argonia.esp overrides |

The two mock-ups and the font files are our sources. They are kept in the bucket
(`s3://argonia-private-050977237313/nw/art/menus/`) and fetched once into `~/.argonia/art/menus/`. Everything in the
table is made on the build VM into `~/.argonia/derived/argonia-menus`. `places_deploy.sh` builds and checks it (step
`menus`) and sends it, and `stack.ps1` lays it over every mod. Nothing derived is committed.

## Checks

- `python -m tools.newart.menus check`: every file is there; the plates are DDS with full mips; fontconfig maps both
  faces and loads our library; the R's junction has no gap; no type is left where the fact text, the level bar, the
  list or the version stood. The marks before and after are counted against the mock-ups.
- `python -m tools.newart.menus render`: stills of both screens made outside the game, the list and a fact set in
  their faces where the menus put them.
- `tools/tests/test_newart_menus.py`: the fontconfig merge, the loading menu recipe on the measured layout, the R fill.
- The Argonia.esp seed fails on a fact that is not plain ASCII, or that names a region with no `ANW_Region_` record.

## What the walker must see (a new shape)

1. **Main menu**, at the start of the game. The Hist plate fills the screen with no black border and no stretching.
   THE ELDER SCROLLS sits over ARGONIA at the upper right, and the R's leg joins its bowl. The list is set in
   Pelagiad, not Futura, at the right. No Skyrim dragon, no Bethesda logo behind the plate. Take one still. Fill and
   placement are set in `newworld/sources/art/menus.json` `planes.menu` (width, height, centre). A plate shown too
   small or off-centre is fixed there and checked on the next update.
2. **Loading screen**: go through any door in the new world. The Hist plate fills the screen. One fact shows,
   centred under the tree in cream italic Alegreya, and the level bar is the game's own. No Skyrim loading model, no
   Skyrim tip. Take a still of three loads in two regions, for example in Helstrom (Murkwood) and at Ashgate Landing.
   Each fact read must be one of that region's facts or a province-wide one: look it up by its text in
   `story/lore/loading-facts.json`.
3. **The plate's light.** Both planes use Skyrim's lit shader, as the logo does. A plate far darker or brighter
   than the mock-up is a fault. Its cure is in `menus.py` (the plate's level) or the plane's shader.
