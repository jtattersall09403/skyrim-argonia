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
- **Other screen shapes.** A menu is a 1280 x 720 stage. Bethesda pins each part to a corner of `Stage.visibleRect`
  (the part of the stage the screen shows) less `Stage.safeRect` with `MovieClip.Lock` (Shared/GlobalFunc.as). The
  start menu pins its list to the bottom right (`StartMenu.InitExtensions`: `this._parent.Lock("BR")`). The loading
  menu sets `Stage.scaleMode = "showAll"`, pins the level meter top right and pins the fact's fader bottom right
  (`LoadingMenu.InitExtensions`). A model drawn by the 3D scene behind a movie is one fixed shape: on the owner's
  near-square phone screen (#128, 2026-12-18), our menu plane left Skyrim's own menu showing above and below.
- **What the game gives a menu on a screen that is not 16:9** (his 2352 x 2172 still, #131, 2026-12-19): the movie's
  `Stage.visibleRect` is the 1280 x 720 stage, the screen's centred 16:9 band, not the whole screen: the title
  pinned to its top and the list pinned by `Lock("BR")` sat at the band's edges, and the list's last entry was drawn
  below the band, so the movie is not clipped to it. The 3D plane spans the screen's width only. SKSE gives every
  movie `_global.skse.GetINISetting` (skse64 `Hooks_Scaleform.cpp`, `SKSEScaleform_GetINISetting`; it searches
  Skyrim.ini's settings, then SkyrimPrefs.ini's), through which a movie reads the screen's `iSize W:Display` and
  `iSize H:Display`.
- **The list's face**: SkyUI's start menu imports only `$EverywhereFont` and `$EverywhereMediumFont` from
  gfxfontlib; its list entries (DefineEditText 316 and 318) ask for `$EverywhereFont`. No field asks for
  `$StartMenuFont`, so mapping it alone changes nothing.
- **In our load order** SkyUI's copies of `startmenu.swf` and `loadingmenu.swf` win. No other mod ships either file,
  or a `fontconfig.txt`. Measured over the staged mods.
- **Loading screens in the load order:** Skyrim.esm 298, USSEP 114, Dragonborn 30, Dawnguard 19, King of the Murkmire 18,
  Survival Mode 13, Odin 6, Apocalypse 5, Fish 5, Hearthfires 4, Update 3, Adventurer's Guild 2.

## What we build

| Part | Made by | Where |
|---|---|---|
| The Hist plate: the approved loading mock-up with its fact text and level bar lifted off | `tools/newart/menus.py` | `textures/argonia/menus/loadplate.dds` |
| The menu plate: the approved menu mock-up with the list, version and old name lifted off, the R's gap filled, THE ELDER SCROLLS set over ARGONIA in Alegreya | `tools/newart/menus.py` | `textures/argonia/menus/menuplate.dds` |
| The picture drawn by each menu movie itself, under everything else in the movie: a clip on the root that is scaled evenly every frame until it covers the screen both ways: `Stage.visibleRect` grown to the screen's shape read through `skse.GetINISetting` (unchanged without SKSE). It is cropped, never stretched and never letterboxed, and its focus point (`menus.json` `cover`, on the tree's side) stays in view. The main menu's lettering is its own layer (the menu plate split into a bare scene and the title by `menu_split`), pinned to the screen's top right at the mock-up's 16:9 size, and the list (`MenuHolder`) to its bottom right as `Lock("BR")` places it at 16:9. This is bytecode and tags we write into the player's movies (`menu_cover.add_cover`); nothing is compiled. | `tools/newart/menu_cover.py` | `interface/startmenu.swf`, `interface/loadingmenu.swf` |
| One flat plane per screen, laid out as Skyrim's logo is, u from -X to +X: both views show +X at screen right (measured on walk 128 by fitting the mock-ups to the stills; u from +X showed both plates mirrored). Size and centre in `menus.json` `planes`, measured from those stills to fill the screen with 3% over. | `menus.py` through `niflod` | `meshes/argonia/menus/loadplate.nif`; the three logo paths |
| The font library: IM Fell Double Pica (the menu list) and Alegreya Italic (the facts) | `menus.py` through `tools/ui_theme/fontlib.py` | `interface/fonts_argonia.swf` |
| The list's entries given their own import of `$StartMenuFont` from gfxfontlib (fields 316 and 318 repointed), so the fontconfig's map reaches them | `menus.py` (`list_face`) | `interface/startmenu.swf` |
| The player's fontconfig with our library added, `$StartMenuFont` set to IM Fell Double Pica (owner, chat, 2026-12-18: "Font use IM Fell Double Pica") and `$ArgoniaLoadingFont` added for Alegreya Italic. Every other map is kept. | `menus.py` | `interface/fontconfig.txt` |
| The list's entries in Proper case (owner, chat, 2026-12-18: "use Proper case for the menu items"; `menus.json` `list.names`): the capitals are the game's English text of each `$KEY`, so each `$KEY` in StartMenu's constant pool (read only as list entries) is replaced by its own text, every entry `setupMainMenu` can push covered (Continue, New, Load, Transfer Data, Add-Ons, Creations twice, Credits, Quit, Help). | `menus.py` (`rename_entries`) | `interface/startmenu.swf` |
| Each face's OFL text, sent with the font as the licence asks (`menus.json` `fonts.licences`). | `menus.py` | `interface/licences/` |
| The player's SkyUI loading menu with the fact field centred under the plate (860 px wide, top at 548 of 720), in Alegreya Italic, cream `#E9DFC6`. It is changed by JPEXS's XML round trip. The class's `Lock("BR")` on the fact's fader is turned off (its one "BR" constant made "--", the same length), because the lock would carry the centred field below the screen; a file with no single such constant stops the build. | `menus.py` | `interface/loadingmenu.swf` |
| The player's SkyUI start menu with Bethesda's logo (`Logo_mc`), the Skyrim Updates panel (`MessageOfTheDay_mc`) and the Anniversary banner (`bg_Sky10`, `Sky10Text`, `Sky10SelectionHint_mc`) renamed and set off the stage, so its class never shows them. Changed by JPEXS's XML round trip; a file without all five stops the build. | `menus.py` | `interface/startmenu.swf` |
| The list's selector: the talon he chose (owner, chat, 2026-12-18: "do the talon, make it the same colour as the font"; `menus.json` `selector.mark`, `selector.colour`; an empty mark keeps SkyUI's knot): SkyUI draws it as `DefineShape` 358, a white vector 29 x 30.75 stage px at (0,0), the only shape of sprite 359, placed as `SelectionArrow` (measured). The swap puts a bitmap-filled shape of the same id and bounds in its place (the mark drawn in `selector.colour` on alpha, 116 x 123 px), so the sprite, its placement and its tint stand. The colour is the title's cream, (233,227,208), the median of the title layer's opaque pixels, and the list's entries take it too: SkyUI's lists set their text white in code (`Shared.BSScrollingList.SetEntryText` pushes 16777215 twice, `Shared.CenteredScrollingList.SetEntry` once; measured from the decompiled `startmenu.swf`), and the build replaces those three pushes (`recolour_list`). The unchosen entries keep SkyUI's own dimming, the entry clip's `_alpha` (60 on PC, 100 chosen), and a disabled entry keeps its grey, 6316128. | `menus.py` (`swap_selector`) | `interface/startmenu.swf` |
| One LSCR per fact of `story/lore/loading-facts.json`, model `ARG_LoadPlate`, translation (-53, 0, -5), no turning. A fact with regions shows only while the player is in one of them (`IsPlayerInRegion` over `ANW_Region_<id>`). | `tools/ArgoniaPlugin/Loading.cs`, in the Argonia.esp seed | `ARG_Load_<slug>` |
| Every other LSCR held off by a never-true condition (`ARG_LoadNever` = 1) standing alone, its own conditions cleared (added after them it was OR-ed with them wherever the last carries OR: 32 of Skyrim's and the DLCs' screens still showed, #131), as decision 0012 quarantines Skyrim's | `Loading.cs`; checked by `python -m tools.newart.loading_check out/Argonia.esp` | Argonia.esp overrides |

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
- `python -m tools.newart.menus shapes`: both menus drawn by Ruffle at 4:3, near-square, his phone's 2352 x 2172,
  16:9, 21:9 and 9:16 with `Stage.visibleRect` the 1280 x 720 stage and `skse.GetINISetting` giving the shape, as
  the game gives them (Ruffle has neither). Drawn without the SKSE stand-in (`render_shapes(skse=False)`) it shows his
  still's fault, 1,994,496 bare pixels at 2352 x 2172. The render's library gives the menu face only to a field that
  asks for `$StartMenuFont`; a field asking for another name shows Alegreya Italic, so a list in the wrong face shows. The screen behind the movie is painted magenta, and any magenta pixel left fails.
  A loading screen whose fact puts fewer than 500 text pixels on the screen also fails. Ruffle reads neither a
  fontconfig nor the game's translation file, so the render does what they do: each field's `$Face` is mapped by the
  built fontconfig to our library's font, and each `$KEY` text shows through the load order's
  `interface/translate_english.txt` (with SkyUI's). The stills read as the game does: Alegreya Italic facts and
  CONTINUE, not $CONTINUE. `menus check` fails while
  the fader is still pinned, a movie lacks the picture, the selector is not what `selector.mark` asks for, the lists' text is not `selector.colour`, an entry is not shown as `list.names` gives it, the menu's face lacks a glyph for a character the start menu shows, a face's licence text is not sent with it, or the fact's field does not reach Alegreya Italic through the
  built fontconfig and library.
- `tools/tests/test_newart_menu_cover.py`: the unlock, the tags of the cover, showAll's visible part.
- `tools/tests/test_newart_menus.py`: the fontconfig merge, the loading menu recipe on the measured layout, the R fill.
- The Argonia.esp seed fails on a fact that is not plain ASCII, or that names a region with no `ANW_Region_` record.

## What the walker must see (a new shape)

1. **Main menu**, at the start of the game. The Hist plate fills the screen with no black border, no stretching and
   no strip of Skyrim's own menu at any edge.
   THE ELDER SCROLLS sits over ARGONIA at the upper right, and the R's leg joins its bowl. The list is set in
   IM Fell Double Pica in Proper case (Continue, New, Load), not Futura, at the right, with the talon pointing at the chosen entry. No Skyrim dragon, no Bethesda logo behind the plate. Take one still. Fill and
   placement are set in `newworld/sources/art/menus.json` `planes.menu` (width, height, centre). A plate shown too
   small or off-centre is fixed there and checked on the next update.
2. **Loading screen**: start a new game from the menu (the first load), then go through any door in the new world. The Hist plate fills the screen. One fact shows,
   centred under the tree in cream italic Alegreya, and the level bar is the game's own. No Skyrim loading model, no
   Skyrim tip. Take a still of three loads in two regions, for example in Helstrom (Murkwood) and at Ashgate Landing.
   Each fact read must be one of that region's facts or a province-wide one: look it up by its text in
   `story/lore/loading-facts.json`.
3. **The plate's light.** Both planes use Skyrim's lit shader, as the logo does. A plate far darker or brighter
   than the mock-up is a fault. Its cure is in `menus.py` (the plate's level) or the plane's shader.
