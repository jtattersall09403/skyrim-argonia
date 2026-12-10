# Every screen with interface on it, in our load order

Listed from the files on 2026-12-10: Skyrim's `interface` folder (49 Flash files), SkyUI's archive (30 menu files and
its own `interface/skyui` parts), and the `interface` folders of the 216 mods enabled in the `NewWorld` profile. "Whose"
says whose file the player sees today. "How" says how it can be restyled; the methods are explained in `plan.md`.

Methods, short:

- **Fonts**: one font library and `fontconfig.txt` change the type everywhere at once.
- **Flash edit**: edit the menu's Flash file with JPEXS (colours of text fields, drawn shapes, bitmaps, positions).
- **Pictures**: replace textures or picture files the menu loads; no Flash edit.
- **Settings**: a mod's own settings file or settings page.
- **Model**: replace a model (`.nif`) and its texture.

| # | Screen | What the player sees | File | Whose today | How | Batch |
|---|---|---|---|---|---|---|
| 1 | Main menu | Emblem, smoke, list of choices, news panel, Bethesda logo | `startmenu.swf`; `meshes/interface/logo/logo*.nif`; `meshes/interface/intmenufogparticles.nif` | SkyUI's copy of Skyrim's; Skyrim's emblem and smoke | Model (emblem and background as a lit plane), Flash edit (list, remove logo, news, Creations) | 1 |
| 2 | Loading screens | A model or picture, a line of lore, the level bar | `loadingmenu.swf`; loading screen records (LSCR) | SkyUI's copy; Skyrim's records filtered to ours | Flash edit (text, bar), records and models of our own | 1 |
| 3 | HUD: player's bars | Health, magicka, stamina, bottom left, shown when not full | `TrueHUD.swf`, `TrueHUD_Widgets.swf` | TrueHUD | Flash edit of its widget art; colours partly in its settings | 1 |
| 4 | HUD: compass | A small dial bottom right (the bar is off by ruling) | `SimpleCompass.swf` and its `Bases`, `Needles`, `Overlays` pictures | Simple Compass Hud Widget | Pictures: add our own base, needle and overlay | 1 |
| 5 | HUD: crosshair, activate prompt | The dot, "E Talk Kuxeesh" | `hudmenu.swf` | SkyUI's copy of Skyrim's | Fonts; Flash edit for colour and the key box | 1 |
| 6 | HUD: sneak eye, detection | The eye over the crosshair | `hudmenu.swf` | Skyrim's | Flash edit | 3 |
| 7 | HUD: enemy bars, boss bars, lock-on | Bars over heads, a boss bar at the bottom, the reticle | `TrueHUD*.swf` | TrueHUD | Flash edit of its art; settings for size and place | 1 |
| 8 | HUD: subtitles | The line spoken by someone near | `hudmenu.swf` | Skyrim's | Fonts; Flash edit for backing | 1 |
| 9 | HUD: notifications, quest started or done, location discovered, level up, skill up | The banners and corner notes | `hudmenu.swf` | Skyrim's | Fonts; Flash edit for layout and rules | 1 |
| 10 | HUD: shout and spell meter, enchantment charge | Small arcs by the bars | `TrueHUD*.swf` (our settings show the charge meter) | TrueHUD | Flash edit | 2 |
| 11 | Dialogue | Topics, the line, the speaker | `dialoguemenu.swf` | SkyUI's copy of Skyrim's | Fonts; Flash edit for the panel and colours | 1 |
| 12 | Inventory | Lists with columns, category icons, item card, bottom bar | `inventorymenu.swf`, `skyui/inventorylists.swf`, `skyui/itemcard.swf`, `skyui/bottombar.swf`, `skyui/icons_category_*.swf`, `skyui/config.txt` | SkyUI | Fonts; Flash edit; a category icon set of our own (SkyUI already offers four sets, so a fifth is a picture library); colours and sizes partly in `config.txt` | 1 |
| 13 | Container | Two lists | `containermenu.swf` and SkyUI's shared parts | SkyUI | As inventory | 1 |
| 14 | Barter | Two lists, gold of both | `bartermenu.swf` | SkyUI | As inventory | 1 |
| 15 | Gift | One list | `giftmenu.swf` | SkyUI | As inventory | 2 |
| 16 | Magic | Spells and powers by school | `magicmenu.swf` | SkyUI | As inventory, plus school icons | 2 |
| 17 | Favourites | The quick list | `favoritesmenu.swf` | SkyUI | As inventory | 2 |
| 18 | Map, world | The 3D world map, markers, the marker tooltip, the bottom bar | `map.swf`, `skyui/mapmarkerart.swf`, `skyui/mapfinderpanel.swf` | SkyUI | Flash edit; markers are the map-marker lane's sheet in the shared icon style | 1 |
| 19 | Map, local | The top-down local map | `map.swf` | SkyUI | Flash edit (frame and colours) | 2 |
| 20 | Journal: quests | Quest list, entry text, objectives | `quest_journal.swf` | SkyUI's copy of Skyrim's | Fonts; Flash edit | 1 |
| 21 | Journal: stats, system (save, load, settings, controls, mod configuration) | The other tabs | `quest_journal.swf`, `skyui/configpanel.swf` | SkyUI | Fonts; Flash edit | 2 |
| 22 | Mod configuration menu (MCM) | Settings pages of mods, our "Argonia" page | `skyui/configpanel.swf`, `skyui/mcm_splash.swf` | SkyUI | Fonts; Flash edit; our own splash picture | 2 |
| 23 | Save and load lists | Saves with a picture | `startmenu.swf`, `quest_journal.swf` | SkyUI's copy | Flash edit | 2 |
| 24 | Tween menu | The four-way hub (items, magic, map, skills) | `tweenmenu.swf` | SkyUI's copy | Flash edit | 2 |
| 25 | Skills and perks | The night-sky constellations | `statsmenu.swf`; `meshes/interface/intperkskydome.nif`, `intperkstars01.nif`, `intperkline01.nif`, `constalation.nif`; `textures/interface/intfullnebulapanarama*.dds` and others | SkyUI's copy; Skyrim's sky models | Models and pictures (a new sky), Flash edit for the panel | 3 |
| 26 | Level up | Choose health, magicka or stamina | `levelupmenu.swf` | SkyUI's copy | Flash edit | 2 |
| 27 | Crafting: smithing, tempering, alchemy, enchanting, cooking | Lists and a preview | `craftingmenu.swf` | SkyUI | As inventory | 2 |
| 28 | Lockpicking | The lock, the pick | `lockpickingmenu.swf`; `meshes/interface/lockpicking/*.nif` | SkyUI's copy; Skyrim's models | Models (an Argonian lock); Flash edit | 3 |
| 29 | Books | Open book pages | `bookmenu.swf`, `book.swf`; `textures/interface/books/*` | SkyUI's copy | Fonts (books and handwriting); pictures for the page | 2 |
| 30 | Notes and letters | A single sheet | `bookmenu.swf`, `book.swf` | SkyUI's copy | As books, the handwriting face | 2 |
| 31 | Message boxes | Wait, sleep, confirm, warnings | `messagebox.swf`, `sleepwaitmenu.swf` | SkyUI's copies | Fonts; Flash edit | 1 |
| 32 | Training | Trainer's skill and cost | `trainingmenu.swf` | SkyUI's copy | Flash edit | 2 |
| 33 | Character creation (race menu) | Race list, sliders, name | `racesex_menu.swf`, `textentry.swf` | SkyUI's copies | Fonts; Flash edit | 2 |
| 34 | Tutorials and help | The help boxes | `tutorialmenu.swf` | SkyUI's copy | Fonts; Flash edit | 3 |
| 35 | Credits | Rolling credits | `creditsmenu.swf`, `credits.txt` | SkyUI's copy | Fonts; our own credits text | 3 |
| 36 | Fader, wait spinner, titles | Fades, the spinning sign while loading, title cards | `fadermenu.swf`, `loadwaitspinner.swf`, `titles.swf` | SkyUI's copies | Flash edit (the spinner is the only visible art) | 3 |
| 37 | Cursor | The arrow on PC | `cursormenu.swf` | Skyrim's | Flash edit (one small shape) | 2 |
| 38 | Controller button art | Key and pad button pictures | `fonts_buttons.swf`, `interface/controls`, `skyui/buttonart.swf` | Skyrim's and SkyUI's | Fonts and pictures; low value, last | 3 |
| 39 | Console | The developer console | `console.swf` | SkyUI's copy | Leave as is (a tool) | none |
| 40 | Settings windows of FreeClimb and TK Dodge | ImGui windows | SKSE Menu Framework, ImGui Icons fonts | those mods | ImGui style settings if offered; leave otherwise | none |
| 41 | Community Shaders window | ImGui window | Community Shaders | that mod | Leave as is (a tool) | none |
| 42 | Bethesda.net login, Creations, mod manager | Store screens | `bethesdanetlogin.swf`, `creationclubmenu.swf`, `modmanager.swf`, `logindialog.swf` | Skyrim's | Hidden from the main menu by the Flash edit of item 1 | 1 |

Not in our load order: a death screen ("you died") and a bonfire-style rest screen. The soulslike collection brings
neither; death falls back to Skyrim's fade and reload. If the owner wants one, it is a new HUD message of our own
(a scripted banner), designed in the same system.

Batches, by how often and how early a player sees each screen: batch 1 first (seen in the first ten minutes of
every session), batch 2 next, batch 3 last.
