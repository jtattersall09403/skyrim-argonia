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
- **What the game gives a menu on a screen that is not 16:9.** `Stage.visibleRect` is the whole screen. In the owner's
  stills of a 1280 x 1024 frame (#131, 2026-12-19 and 2026-12-27) the title's capitals stand 131 stage px below the
  frame's top, as they do at 16:9. The 3D scene's plane spans the screen's width and keeps its one shape: registered on
  the still of 2026-12-27 it lies at rows 138 to 878 of 1024, where its measured size puts it (139 to 886), with the
  scene's smoke over it.
- **What the game draws of a movie's bitmaps.** A lossless bitmap (`DefineBitsLossless2`) is drawn: the title, 700 x
  160, and the talon. One 1600 x 900 JPEG tag (`DefineBitsJPEG2`) in the same clip as the title was not, so the still
  showed the plane behind it with black above and smoke below. SkyrimSE.exe holds "libjpeg not included" and "Jpeg
  System is not installed - can't load jpeg image data", and no movie of the load order holds a JPEG tag; their
  largest bitmap is 645 x 334.
- **The faces.** Every text field of the start menu, of the screens behind it and of the in-game system menu asks for
  `$EverywhereFont`, `$EverywhereMediumFont`, `$EverywhereBoldFont` or `$CClub_Font`, which the fontconfig maps to
  Futura and Eurostile. None asks for `$StartMenuFont`, so mapping that name alone changes nothing. The files:
  `startmenu.swf` (the list, New, Load with its character list, the confirm screen), `messagebox.swf`,
  `quest_journal.swf` with `skyui/configpanel.swf` (Save, Load, Settings, Controls, Help, mod configuration),
  `creationclubmenu.swf`, `modmanager.swf`, `creditsmenu.swf`, `bethesdanetlogin.swf`, `logindialog.swf`.
- **In our load order** SkyUI's copies of `startmenu.swf` and `loadingmenu.swf` win. No other mod ships either file,
  or a `fontconfig.txt`. Measured over the staged mods.
- **Loading screens in the load order:** Skyrim.esm 298, USSEP 114, Dragonborn 30, Dawnguard 19, King of the Murkmire 18,
  Survival Mode 13, Odin 6, Apocalypse 5, Fish 5, Hearthfires 4, Update 3, Adventurer's Guild 2.

## What we build

| Part | Made by | Where |
|---|---|---|
| The Hist plate: the approved loading mock-up with its fact text and level bar lifted off | `tools/newart/menus.py` | `textures/argonia/menus/loadplate.dds` |
| The menu plate: the approved menu mock-up with the list, version and old name lifted off, the R's gap filled, THE ELDER SCROLLS set over ARGONIA in IM Fell Double Pica | `tools/newart/menus.py` | `textures/argonia/menus/menuplate.dds` |
| The picture drawn by each menu movie itself, under everything else in the movie: a clip on the root that is scaled evenly every frame until it covers `Stage.visibleRect` both ways, cropped, never stretched and never letterboxed, its focus point (`menus.json` `cover`, on the tree's side) in view. It is carried as lossless tiles no larger than the title's bitmap, each 2 px under its neighbours so no seam shows. The main menu's lettering is its own layer (the menu plate split into a bare scene and the title by `menu_split`), pinned to the screen's right at the mock-up's size, its top at 120 of 720 of the screen's height. The menu (`MenuHolder`) stands in the bottom right corner as `Lock("BR")` places it at 16:9 and is raised whole on a taller screen (`list_up`), so the list stands at the mock-up's share of the height. Bytecode and tags we write into the player's movies (`menu_cover.add_cover`); nothing is compiled. | `tools/newart/menu_cover.py` | `interface/startmenu.swf`, `interface/loadingmenu.swf` |
| The title and the list give way while a panel is open over them (the characters, the saves, the add-ons, their confirm texts, the quit and new-game question, the login: `PANEL_STATES`) and come back on Back; the title fades out and in with the menu. | `menu_cover.py` (`fit_function`) | `interface/startmenu.swf` |
| The dark panels behind the saves, the add-ons and the quit question (shapes 292, 350 and 361, cut for a 16:9 screen) drawn five times as tall, so neither end shows on a taller screen. | `menus.py` (`PANELS`) | `interface/startmenu.swf` |
| One flat plane per screen, laid out as Skyrim's logo is, u from -X to +X: both views show +X at screen right (measured on walk 128 by fitting the mock-ups to the stills; u from +X showed both plates mirrored). Size and centre in `menus.json` `planes`, measured from those stills to fill the screen with 3% over. | `menus.py` through `niflod` | `meshes/argonia/menus/loadplate.nif`; the three logo paths |
| The font library: IM Fell Double Pica | `menus.py` through `tools/ui_theme/fontlib.py` | `interface/fonts_argonia.swf` |
| Every menu of the home screen and behind it, and the in-game system menu, in the menu face (owner, #131, 2026-12-27: "Wrong old Skyrim font on menus on home screen - only correct for very first screen"): each import of the names above becomes one import of `$StartMenuFont`, and each field asks for it (`menus.json` `menu_face`). IM Fell is 1.4 times as wide as Futura, so each one-line field that was tight has the longest text the game puts in it in `menu_face.longest`, and its letters are set at the size that text fits at. | `menus.py` (`set_face`, `fit_sizes`) | the nine files above |
| The player's fontconfig with our library added and every name that shows ordinary letters mapped to IM Fell Double Pica ("One face everywhere", below). | `menus.py` | `interface/fontconfig.txt` |
| The list's entries in Proper case (owner, chat, 2026-12-18: "use Proper case for the menu items"; `menus.json` `list.names`): the capitals are the game's English text of each `$KEY`, so each `$KEY` in StartMenu's constant pool (read only as list entries) is replaced by its own text, every entry `setupMainMenu` can push covered (Continue, New, Load, Transfer Data, Add-Ons, Creations twice, Credits, Quit, Help). | `menus.py` (`rename_entries`) | `interface/startmenu.swf` |
| The face's OFL text, sent with the font as the licence asks (`menus.json` `fonts.licences`). | `menus.py` | `interface/licences/` |
| The player's SkyUI loading menu with the fact field centred under the plate (860 px wide, top at 548 of 720), in IM Fell Double Pica, cream `#E9DFC6`. It is changed by JPEXS's XML round trip. The class's `Lock("BR")` on the fact's fader is turned off (its one "BR" constant made "--", the same length), because the lock would carry the centred field below the screen; a file with no single such constant stops the build. | `menus.py` | `interface/loadingmenu.swf` |
| The player's SkyUI start menu with Bethesda's logo (`Logo_mc`), the Skyrim Updates panel (`MessageOfTheDay_mc`) and the Anniversary banner (`bg_Sky10`, `Sky10Text`, `Sky10SelectionHint_mc`) renamed and set off the stage, so its class never shows them. Changed by JPEXS's XML round trip; a file without all five stops the build. | `menus.py` | `interface/startmenu.swf` |
| The list's selector: the talon he chose (owner, chat, 2026-12-18: "do the talon, make it the same colour as the font"; `menus.json` `selector.mark`, `selector.colour`; an empty mark keeps SkyUI's knot): SkyUI draws it as `DefineShape` 358, a white vector 29 x 30.75 stage px at (0,0), the only shape of sprite 359, placed as `SelectionArrow` (measured). The swap puts a bitmap-filled shape of the same id and bounds in its place (the mark drawn in `selector.colour` on alpha, 116 x 123 px), so the sprite, its placement and its tint stand. The colour is the title's cream, (233,227,208), the median of the title layer's opaque pixels, and the list's entries take it too: SkyUI's lists set their text white in code (`Shared.BSScrollingList.SetEntryText` pushes 16777215 twice, `Shared.CenteredScrollingList.SetEntry` once; measured from the decompiled `startmenu.swf`), and the build replaces those three pushes (`recolour_list`). The unchosen entries keep SkyUI's own dimming, the entry clip's `_alpha` (60 on PC, 100 chosen), and a disabled entry keeps its grey, 6316128. | `menus.py` (`swap_selector`) | `interface/startmenu.swf` |
| One LSCR per fact of `story/lore/loading-facts.json`, model `ARG_LoadPlate`, translation (-53, 0, -5), no turning. A fact with regions shows only while the player is in one of them (`IsPlayerInRegion` over `ANW_Region_<id>`). | `tools/ArgoniaPlugin/Loading.cs`, in the Argonia.esp seed | `ARG_Load_<slug>` |
| Every other LSCR held off by a never-true condition (`ARG_LoadNever` = 1) standing alone, its own conditions cleared (added after them it was OR-ed with them wherever the last carries OR: 32 of Skyrim's and the DLCs' screens still showed, #131), as decision 0012 quarantines Skyrim's | `Loading.cs`; checked by `python -m tools.newart.loading_check out/Argonia.esp` | Argonia.esp overrides |

The two mock-ups and the font files are our sources. They are kept in the bucket
(`s3://argonia-private-050977237313/nw/art/menus/`) and fetched once into `~/.argonia/art/menus/`. Everything in the
table is made on the build VM into `~/.argonia/derived/argonia-menus`. `places_deploy.sh` builds and checks it (step
`menus`) and sends it, and `stack.ps1` lays it over every mod. Nothing derived is committed.

## One face everywhere

The owner, #131, 2027-01-02: "Change all font everywhere to the one I chose." The face is IM Fell Double Pica.
`tools/newart/fonts.py` makes it so, from `menus.json` `fonts` and `play`, in the same build and the same check.

- **The names.** A movie's field, its code or a book's text asks for a name, and `interface/fontconfig.txt` maps the
  name to a face. `fonts.maps` gives his face to every name that shows ordinary letters: the dialogue, subtitles,
  journal, inventory, the HUD, the map, the console, the settings pages and printed books.
- **What stays, and why** (`fonts.kept`). Handwriting stays as it is, since the reader must see that a letter or note
  was written by somebody's hand. So do the scripts of the lore (dragon, Falmer, Dwemer, Daedric, the mages'), the
  writing nobody is meant to read, the signs and the pictures of a controller's buttons. They are not ordinary letters.
- **Movies that carry a face inside them** (the HUD, the console, the credits, the overlay, the settings page's first
  screen) have it exchanged for his in place, under the same id.
- **Menus drawn by a plugin with no movie** read a .ttf file (`fonts.files`): SKSE Menu Framework's, where the climbing
  and dodge settings are, and Community Shaders'. His file stands at the path each reads.
- **Sizes.** His face is about a third wider than Futura. Many fields grow or shrink with their text in their own code. Each
  that does not is set at the size its longest text fits at: a field that shows a `$KEY` by the game's own English, any
  other by `play.longest`. `play.same` sets the fields of one row to one size, `play.widen` gives a label the empty room
  beside it, `play.edge` keeps letters off a frame, and `play.header` sets SkyUI's list headings in its `config.txt`.
- **A new mod or movie.** `menus check` reads every movie of the load order and fails on a name that nothing maps, on a face
  that is neither his nor kept, and on a text that runs out of its field. Cure it in `menus.json`: map the name, or
  list it in `kept` with the reason, or give the field its longest text.

## Checks

- `python -m tools.newart.menus check`: every file is there; the plates are DDS with full mips; fontconfig maps every name to
  the one face or to a kept one and loads our library; the R's junction has no gap; no type is left where the fact text, the level bar, the
  list or the version stood. The marks before and after are counted against the mock-ups.
- `python -m tools.newart.menus render`: stills of both screens made outside the game, the list and a fact set in
  their faces where the menus put them.
- `python -m tools.newart.menus shapes`: both menus drawn by Ruffle at 4:3, near-square, the Honor Magic V5's inner
  screen (2340 x 2160, what it asks the stream for) and the 1280 x 1024 frame it is given, its cover screen (2376 x
  1060), 16:9, 21:9 and 9:16. A bitmap not known to draw in the game is left out of the drawing. The screen behind
  the movie is painted magenta, and any magenta pixel left fails. A loading screen whose fact puts fewer than 500
  text pixels on the screen also fails. Ruffle reads neither a fontconfig nor the game's translation file, so the
  render does what they do: each `$Face` is mapped by the built fontconfig to our library's font or the game's own
  (a field in Skyrim's face shows in Skyrim's face), and each `$KEY` text shows through the load order's
  `interface/translate_english.txt` (with SkyUI's).
- `python -m tools.newart.menus screens [--out D]`: the screens behind the first, opened as the game opens them (the
  character list, the saves, every state of the start menu with a panel and the start menu again after Back, a message box, the system menu, its settings and its saves, the world map's bar, the credits, the login), at
  the same shapes. Each still is its own exporter run, one at a time, so its memory goes back before the next; a run
  that passes `flash_still.EXPORTER_BYTES` is stopped and its movie named (a script that searches without end, as the
  message box's focus search does in Ruffle, takes all the machine has).
- `menus check` fails while the fader is still pinned, a movie lacks the picture, a movie holds a JPEG tag or a tile
  over the title's size, any field of the nine files asks for a face other than the menu's, a `longest` text does not
  fit its field, the selector is not what `selector.mark` asks for, the lists' text is not `selector.colour`, an entry
  is not shown as `list.names` gives it, the menu's face lacks a glyph for a character the menus show, a face's
  licence text is not sent with it, or any text of any movie fails "One face everywhere".
- `tools/tests/test_newart_menu_cover.py`: the unlock, the tags of the cover, showAll's visible part.
- `tools/tests/test_newart_menus.py`: the fontconfig merge, the loading menu recipe on the measured layout, the R fill.
- The Argonia.esp seed fails on a fact that is not plain ASCII, or that names a region with no `ANW_Region_` record.

## What the walker must see (a new shape)

1. **Main menu**, at the start of the game. The Hist plate fills the screen with no black border, no stretching and
   no strip of Skyrim's own menu at any edge.
   THE ELDER SCROLLS sits over ARGONIA at the upper right, and the R's leg joins its bowl. The list is set in
   IM Fell Double Pica in Proper case (Continue, New, Load), not Futura, at the right, with the talon pointing at the chosen entry. No Skyrim dragon, no Bethesda logo behind the plate. Take one still. Fill and
   placement are the movie's own (`menus.json` `cover`). A black band or grey smoke at any edge means the movie's
   picture is not drawn and the plane behind it shows. Open Load: the title and the list
   go while its panel is open and come back on Back. Open a save's confirm box, then the system menu in
   play: every word is in IM Fell.
2. **Loading screen**: start a new game from the menu (the first load), then go through any door in the new world. The Hist plate fills the screen. One fact shows,
   centred under the tree in cream IM Fell, and the level bar is the game's own. No Skyrim loading model, no
   Skyrim tip. Take a still of three loads in two regions, for example in Helstrom (Murkwood) and at Ashgate Landing.
   Each fact read must be one of that region's facts or a province-wide one: look it up by its text in
   `story/lore/loading-facts.json`.
3. **The plate's light.** Both planes use Skyrim's lit shader, as the logo does. A plate far darker or brighter
   than the mock-up is a fault. Its cure is in `menus.py` (the plate's level) or the plane's shader.
