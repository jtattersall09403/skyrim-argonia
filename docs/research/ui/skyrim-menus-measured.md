# How Skyrim's main menu and interface work, measured

Measured on 2026-12-10 from our own extracted copies of the game's files (Skyrim SE 1.7.104, `Skyrim - Interface.bsa`,
`Skyrim - Meshes1.bsa`, `Skyrim - Textures5.bsa`, `SkyUI_SE.bsa`), read with JPEXS (FFDec) into a private folder
outside the repo. Nothing extracted is in the repo. "Today" means what a player of our game sees now, read from the
profile's mod list (`NewWorld` profile, 216 enabled mods) and from walk stills taken today.

## The main menu

The main menu is made of four separate things. Each can be changed on its own.

| Part | File | What it controls | Measured |
|---|---|---|---|
| The menu itself | `interface/startmenu.swf` (Flash, ActionScript 2; in our profile SkyUI's copy wins, which looks like Skyrim's) | The list of choices, the save and load panels, the confirm boxes, the Bethesda logo in the corner, the "Skyrim Updates" news panel, the Creations button | Stage 1280 x 720 at 30 frames a second. The menu's origin is the bottom-right corner: the list holder sits at (-250, -390) from it, so the list ends 5% from the right edge. The Bethesda logo is a movie clip in the same file, at (-1220, -90) from that corner, so removing it is a Flash edit. |
| The big emblem | `meshes/interface/logo/logo.nif` (and `logo01ae.nif`, `logo01ae_animated.nif` for the Anniversary Edition) | The 3D dragon emblem, lit like any model | `logo.nif` 117 KB, textures `textures/interface/objects/logo02_d.dds` (1024 x 2048, DXT1) and `logo02_n.dds` (normal map). The Anniversary models use `logo01_d.dds` / `logo01ae_d.dds` (2048 x 2048). The animated one fades its alpha in with a controller. |
| The smoke | `meshes/interface/intmenufogparticles.nif` | The drifting smoke behind the emblem | A particle system using `textures/effects/fxsteamthinanim.dds` and `gradients/gradsteamthin.dds`. The same smoke plays behind loading screens. |
| The music | The game setting `sMainMenuMusic` in `Skyrim.ini` | The piece that plays | Ours already: it points at our own theme (`docs/design/music.md`, as built). |

The list of choices, measured from today's still of the menu (1280 x 720 picture, scaled x1.5 for 1080p):

- Right-aligned, its right edge at 94.7% of the screen width.
- The chosen entry is the largest: capital height 19 px at 720p (28 px at 1080p), white (255).
- Its neighbours step down: 15 px, then 12 px, then about 7 px capitals, in grey (about 156 of 255, so 61%).
- In the Flash file the entries are placed 18 px apart and scaled 0.64, 0.71 and 0.79 around the chosen one at scale 1:
  a list that seems to turn like a drum.
- Type: `$StartMenuFont`, mapped to Futura Condensed.
- The ground is near-black (mean brightness 16 of 255) with the grey smoke.

The emblem stands at about the left third of the screen, from 11% to 75% of the height.

What a player of ours sees today: Skyrim's own main menu, unchanged. The dragon emblem, the Bethesda logo, the
"Skyrim Updates" panel, the "Creations" entry and the grey smoke (still `today-mainmenu`). Only the music is ours.

## Fonts

`interface/fontconfig.txt` loads three font libraries (`fonts_console.swf`, `fonts_en.swf`, `fonts_cclub.swf`) and
maps names that menus ask for to fonts in them:

| Name the menus ask for | Font |
|---|---|
| `$StartMenuFont`, `$EverywhereMediumFont`, `$EverywhereBoldFont` | Futura Condensed |
| `$EverywhereFont`, `$DialogueFont` | Futura Condensed Light |
| `$ConsoleFont` | Consolas |
| `$SkyrimBooks` | SkyrimBooks_Gaelic |
| `$HandwrittenFont`, `$HandwrittenBold` | SkyrimBooks_Handwritten_Bold |
| `$DragonFont`, `$FalmerFont`, `$DwemerFont`, `$DaedricFont`, `$MageScriptFont` | the five script fonts |
| `$SkyrimSymbolsFont` | SkyrimSymbols (icons drawn as letters) |
| `ControllerButtons`, `ControllerButtonsInverted` | the button pictures |

`fonts_en.swf` contains 16 fonts; Futura Condensed has 206 characters. The `validNameChars` line lists the characters a
player may type into a name: full Western Latin with accents, the pound, yen, copyright and trademark signs.

Width matters more than looks. Every list, column and text field in Skyrim and SkyUI was laid out for Futura
Condensed, a very narrow face. Measured at equal capital height on the sample "Iron Dagger of Embers, Wait how long?
Loredas, 12:34 PM, 30th of Last Seed, What do you have for sale?":

| Face (all under the Open Font License) | Width against Futura Condensed |
|---|---|
| Sofia Sans Condensed | 1.21 (1.10 at equal x-height) |
| Asap Condensed | 1.21 |
| Alumni Sans | 1.18 (very small capitals) |
| Cabin Condensed, Encode Sans Condensed | 1.28 |
| Fira Sans Extra Condensed | 1.31 |
| Alegreya Sans | 1.44 |
| Alegreya (serif) | 1.48 |
| Pelagiad | 1.48, and it lacks 30 of the characters Skyrim lets a player type |

A face much wider than 1.2 overflows item names and topic lines unless the Flash fields are widened too.

## The other screens, as measured

Every menu is one Flash file on the same 1280 x 720 stage. Sizes below are at 720p; multiply by 1.5 for 1080p.

| Screen | File | Measured |
|---|---|---|
| Dialogue | `dialoguemenu.swf` | Topics 24 px, `$EverywhereMediumFont`, rows 40 px apart, white. Subtitle 22 px, 800 px wide, centred. Speaker name 22 px. The whole menu sits a little right of centre. |
| Message boxes (wait, sleep, confirm) | `messagebox.swf` | Centred on the screen; text 22 px in a 350 px field; buttons 22 px; a divider under the text. |
| Loading screens | `loadingmenu.swf`, plus a model and a line of text from each loading screen record (LSCR) in the plugins | Text 22 px, right-aligned, 500 px wide; the level bar with a 16 px label in grey (153). The model is lit in 3D over the smoke. |
| HUD | `hudmenu.swf` (11.6 MB as XML: the compass, the bars, the crosshair, the activate prompt, the sneak eye, subtitles, notifications, location and quest banners all live here) | Today our compass bar is off by the owner's ruling; Simple Compass Hud Widget draws a small dial at the bottom right instead. TrueHUD draws the player's bars at the bottom left (x 4.5%, from the settings in `mods/dependencies.json`), the lock-on reticle and the boss bars. |
| Inventory, magic, container, barter, gift, favourites, crafting, map, journal and the rest | SkyUI's archive (`SkyUI_SE.bsa`, 71 files) carries 30 menu files that take the place of Skyrim's: `bartermenu`, `bookmenu`, `console`, `containermenu`, `craftingmenu`, `creditsmenu`, `dialoguemenu`, `fadermenu`, `favoritesmenu`, `giftmenu`, `hudmenu`, `inventorymenu`, `levelupmenu`, `loadingmenu`, `loadwaitspinner`, `lockpickingmenu`, `magicmenu`, `map`, `messagebox`, `quest_journal`, `racesex_menu`, `sharedcomponents`, `sleepwaitmenu`, `startmenu`, `statsmenu`, `textentry`, `titles`, `trainingmenu`, `tutorialmenu`, `tweenmenu` | SkyUI's lists still use Futura Condensed and add columns (name, type, weight, value), category icons and a search field. Today's barter still shows them. Most of the other files look like Skyrim's own; SkyUI carries them so its menus work together. |

Colour in these files is not one setting. Text colours are written into each text field (white, 221, 204 or 153 grey),
and frames are drawn shapes or bitmaps inside each file. A full restyle means editing each file.

## What our profile adds to the interface today

From each enabled mod's `interface` folder:

- **SkyUI**: the menus above, and the mod configuration menu (MCM) with our "Argonia" settings page.
- **TrueHUD**: `TrueHUD.swf`, `TrueHUD_Widgets.swf` and three asset files: the player's bars, enemy bars over heads,
  boss bars, the lock-on reticle.
- **Simple Compass Hud Widget**: one Flash file and picture files for the dial: 47 bases, 12 needles and 8 glass
  overlays, chosen in its settings. A new dial can be added as pictures alone.
- **SKSE Menu Framework** with **ImGui Icons**: the settings windows of FreeClimb and TK Dodge, drawn with Dear ImGui
  (Jost font, Font Awesome icons). These are developer-style windows, not Skyrim menus.
- **Community Shaders**: its own ImGui window (fonts Inter, Jost, Crimson Pro and others). A tool window, opened only
  on purpose.
- The soulslike collection (xyf1u3) installs no interface files in our profile beyond TrueHUD and the MCM pages of its
  combat mods. There is no "you died" screen or bonfire screen.

## The retired version's theme, as built

The Black Marsh and Valenwood version (retired) built a working theme pipeline, still in git history
(`tools/ui_theme`, removed in commit d269dbf52):

- `fontlib.py` built a font library file from Pelagiad (274 characters, 40 KB) and a `fontconfig.txt` for it.
- `retheme.py` recoloured the bitmaps of Dear Diary's menu files (44 files in 7 seconds).
- `flash_still.py` rendered a themed Flash menu to a picture with a patched Ruffle exporter (the binary is kept at
  `~/.argonia/tools/ruffle/bin/ruffle-exporter`), so a menu could be looked at without the game.

These are reusable methods for the plan (`plan.md`); their look is not.
