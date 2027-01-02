---
name: interface-look
description: How the game's own screens look - the one face every text is set in, the main menu, the loading screens with their facts, and the menus and HUD of the game and its mods where their lettering is changed. Use when a text shows in another font or is cut off, when a mod brings a new menu, and when the main menu, a loading screen or any menu's lettering is changed.
---

# The game's own screens

What the player reads on a screen: the menus, the HUD, books, subtitles and loading screens. The world map's markers and its cursor are
[world-markers](../world-markers/SKILL.md)'; the words themselves belong to whoever writes them (`dialogue-write`, `quest-write`). How each screen is built, measured from the game's files, is
[the menus' design](../../../docs/design/menus.md).

1. **One face for every text: IM Fell Double Pica**, the owner's choice. Only what is no ordinary lettering stays otherwise: handwriting, the scripts of the
   lore, the signs and the pictures of a controller's buttons. Each of those is a row with its reason in `newworld/sources/art/menus.json`, `fonts.kept`.
2. **A design before the game.** A new look for a screen is a mock-up on a design page ([design-pages](../design-pages/SKILL.md)) until the owner approves it. A wrong
   font or a cut word is a fault, cured at once.
3. **The cure is a row, never an edited movie.** In `menus.json`: map the name a movie asks for, or give a field that neither grows nor shrinks its longest text
   (`play.longest`). `tools/newart/fonts.py` and `tools/newart/menus.py` make the files from the player's own.
4. **Build, check, look:** `python -m tools.newart.menus build`, then `check` (every movie of the load order: a name that nothing maps, a face not ours, a text that
   runs out of its field), `shapes` and `screens` (the menus drawn at each screen shape), and open the pictures.
5. **A mod that brings a menu**, or a font file of its own, is checked so in the change that adds it ([mod-stack](../mod-stack/SKILL.md)).

Tested on: [what your change is tested on](../../../docs/design/what-your-change-is-tested-on.md), The main menu and the loading screens. The files reach the play
machine with the next update, whose log says `step menus`.
