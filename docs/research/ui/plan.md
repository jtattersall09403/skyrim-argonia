# The interface overhaul: plan

A plan to schedule later. Nothing is installed now; nothing goes into the game until the owner approves the design
(`design-system.md`, the main menu direction and the mock-ups). Screens are those in `inventory.md`.

## Rules for every phase

- **We ship no mod's or game's file** (decision 0003). Every menu file we change belongs to Skyrim or to SkyUI (whose
  repository carries no licence) or to TrueHUD. So we never ship an edited copy. We ship a recipe, and the installer
  makes the edited files on the player's machine from the player's own copies (decision 0014), as the retired
  version's theme step did. What we do ship is ours: fonts under the Open Font License, our pictures, our models, our
  recipes and settings.
- **The way others ship this already.** Dynamic Interface Patcher (github.com/Cutleast/Dynamic-Interface-Patcher)
  applies a reskin as a patch on the player's machine: copy the file, turn it into XML, patch the XML, turn it back.
  Our recipes do the same with our own writer, or with that tool if it fits (research Part 2).
- **TrueHUD is the exception.** Its Flash sources are public under GPL-3.0 with a modding exception, so its widgets
  can be redrawn from source and our version shipped with its source, if the owner prefers that to a patch.
- **Nothing Nordic in what we add** (decision 0006).
- **Cheapest route first.** For each screen: a settings file, then pictures, then fonts, then a Flash edit. A Flash
  edit is a recipe of changes applied to the player's file by our own writer, never a hand-saved file.
- **Width parity.** The body face stays as narrow as Futura Condensed, so no field has to be widened.

## Phases

Sizes are small, medium or large in agent work; none is timed here.

| Phase | What | Files touched (on the player's machine) | Tools | Size |
|---|---|---|---|---|
| 0 | The owner chooses: main menu direction, palette, faces; approves the system | none | the design page | none |
| 1 | **Fonts everywhere**: a font library of Sofia Sans Condensed, Alegreya and Kalam with every character `validNameChars` lists, and a `fontconfig.txt` that maps Skyrim's names to them (`$EverywhereFont`, `$EverywhereMediumFont`, `$EverywhereBoldFont`, `$StartMenuFont`, `$DialogueFont`, `$SkyrimBooks`, `$HandwrittenFont`, `$HandwrittenBold`). Script fonts, console and button fonts stay. | `interface/fontconfig.txt`, a new `interface/fonts_argonia.swf` (ours) | the retired `tools/ui_theme/fontlib.py` and `swf.py`, restored from git history and brought up to the new faces | small |
| 2 | **Main menu**: the emblem and the title lettering as flat models with our textures in place of the dragon; for an illustrated choice, our plate as a plane behind them; the smoke replaced by a slow low mist (its texture) or removed; `startmenu.swf` recipe: list colours and sizes to the tokens, the Bethesda logo, the news panel and the Creations entry hidden | `meshes/interface/logo/logo.nif` and `logo01ae*.nif` (ours, replacing by path), `textures/interface/objects/` (ours), `meshes/interface/intmenufogparticles.nif` (ours), `startmenu.swf` (recipe on SkyUI's copy, since it wins) | a model writer for two textured planes; our Flash writer; JPEXS to read | medium |
| 3 | **HUD**: the compass dial as a new base, needle and overlay picture set for Simple Compass Hud Widget, chosen by default; TrueHUD bar colours and frame to the tokens; prompt, banners, subtitles and notifications: colours, rule and backing in `hudmenu.swf` | `interface/exported/widgets/SimpleCompassHud/{Bases,Needles,Overlays}/` (ours), TrueHUD settings and a recipe on `TrueHUD_Widgets.swf`, a recipe on `hudmenu.swf` | picture tools; Flash writer | medium |
| 4 | **SkyUI's lists** (inventory, container, barter, gift, magic, favourites, crafting): its `config.txt` colours and sizes to the tokens; our category and item icon sets as a fifth SkyUI icon library, in the shared marker style; the panel, the item card and the bottom bar by recipe | `interface/skyui/config.txt` (recipe), `interface/skyui/icons_category_argonia.swf` and `icons_item_argonia.swf` (ours), recipes on `inventorylists.swf`, `itemcard.swf`, `bottombar.swf` | Flash writer; icon library builder | large |
| 5 | **Dialogue, message boxes, journal, map, loading screens** | recipes on `dialoguemenu.swf`, `messagebox.swf`, `sleepwaitmenu.swf`, `quest_journal.swf`, `map.swf`, `mapmarkerart.swf` (the marker lane's set), `loadingmenu.swf`; loading screen records of our own with our models | Flash writer; Spriggit records for loading screens | large |
| 6 | Batch 2 screens: tween, stats panel, level up, training, books and notes, save and load, character creation, MCM splash, cursor, local map | recipes on each; our book page picture | Flash writer | large |
| 7 | Batch 3: the skills sky (models and textures of our own night), lockpicking (an Argonian lock model), tutorials, credits, the wait spinner, button art | models, textures, recipes | model tools | large |

Phases 1 and 2 give the most for the least: after them, every screen already reads in our type and the first thing a
player sees is ours.

## How each phase is tested

- **Before the game, on the build machine** (part of the lane check):
  - glyph coverage of the font library against `validNameChars` and every string in our plugin and quest text, by tool;
  - every token pair used for text meets its WCAG floor, by tool;
  - each recipe applies to the player's file it targets and fails loudly when that file's version differs from the one
    measured (the retired recolouring tool did this);
  - each changed Flash file renders to a still with the Ruffle exporter (`flash_still`, restored), and the still is read
    cold beside its mock-up.
- **In the game**, in the walk session after the one full update of the play machine, by an agent's hand-driven walk:
  each restyled screen opened once, a still taken and read against its mock-up; text that does not fit, a missing
  character (a box), a field cut off or an unchanged colour is a fault card. Only taste goes to the owner.

## Risks and how each is caught

| Risk | Check |
|---|---|
| Scaleform refuses or garbles our font library | the first in-game still of phase 1 shows boxes or the old font; the retired library was never proven in game, so phase 1 proves this first |
| A face slightly wider than Futura cuts long names | width table in `skyrim-menus-measured.md`; a tool sets our longest item, place and topic names in each field width and reports what overflows |
| SkyUI or TrueHUD update changes the files a recipe expects | recipes check the file's measured shape and stop with a clear message |
| A recipe on `hudmenu.swf` fights TrueHUD | TrueHUD hides the vanilla bars (`bPlayerWidgetHideVanillaBars=1`); our `hudmenu` recipe does not touch the bars |
| The soulslike collection's mods | none of them carries interface files beyond TrueHUD and their own MCM pages (measured); the MCM pages follow SkyUI's restyle |
| Generated art looks generated | every plate starts from one of our stills; all text is real type; frames and icons are drawn, not generated; the owner judges |
| The map-marker lane and the interface drift apart | one icon family agreed (filled silhouettes, 48 px grid, tokens); both lanes read the same `tokens.json` |

## What each phase can show

Every mock-up element is labelled (a) restyle, (b) Flash layout edit or (c) data the game does not give. Phases 1 to
5 above are built from (a) alone. The (b) and (c) items found so far, for a later phase or for our own plugin:

| Item | Kind | What it would take |
|---|---|---|
| The spoken line inside the dialogue panel (Skyrim shows it as a subtitle) | b | an edit of `dialoguemenu.swf` |
| Key hints inside the dialogue panel | b | an edit of `dialoguemenu.swf` |
| Quests grouped under their place in the journal | b | an edit of `quest_journal.swf` |
| The emblem in the corner of loading screens | b | an edit of `loadingmenu.swf` |
| Who a speaker is, under their name ("Keeper of the Pilgrims' Rest") | c | our plugin passing the person's role to the menu |
| A line under a discovered place's name | c | our plugin and a `hudmenu.swf` edit |
| Who gave a quest, in the journal | c | our plugin |
| A heading over a loading text | c | loading screen records carry only text; our plugin or a split of the text |
| A line of prose on an ingredient's card | c | not given for ingredients; our plugin, or only for books |
| A sky of our own on the skills screen | c | new sky models and new perk tree data |
| An Argonian lock | new models | a lock model and texture of ours; the menu itself is unchanged |

## Choices for the owner (phase 0)

1. The main menu: the simple one (near-black ground, marsh mist, the Hist emblem, the lettering, the list where
   Skyrim puts it), which leads; the same with the list moved under the title (a Flash edit); the hybrid (our Hist
   faint behind); or the illustrated ones (the Hist at night; the xanmeer through a doorway).
2. The title lettering (the A as a xanmeer and the O as a Hist ring with sap), or one of its two sister studies.
3. The emblem: the Hist (one of five studies), or the xanmeer.
4. The palette, the three faces and the four motifs, as on the design page.
5. The panel material on large menus, or plain everywhere.
6. Whether a death screen of our own is wanted (none exists today).
7. The colour of undiscovered places on the map, shared with the map markers: Skyrim's (a dark mark on a pale rim) or
   our dry-reed fill.
