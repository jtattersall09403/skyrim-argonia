# The interface: first thoughts, before research

Written 2026-12-10, 23:30 UTC, before any web research for this work. It records what I already believed,
so the research can be compared against it (`compared.md`). It is not edited after this date.

## What the job is

Every screen a player sees should feel like one designed thing, made for Black Marsh. Skyrim's interface is
built on the Nordic idea: cold grey smoke, white serif capitals, thin silver rules, the dragon emblem and a
look of carved stone and frost. Ours should feel warm, wet and alive: black water, mist, Hist-sap amber,
reed green, mud, the stepped stone of the xanmeer. It should stay as plain as Skyrim's. Skyrim's menus are
good because they are quiet: a dark ground, one line of type per choice, and almost no frames.

## How I would design it

1. **Start from tokens, not pictures.** A short list of colours, type sizes, spacing steps, line weights and
   motion timings, written once. Every mock-up is built from those values, so that one change moves every
   screen. Colours are sampled from our own game stills, not picked by taste.
2. **Few motifs, all from the setting.** Three at most: the xanmeer's stepped outline (a step corner in place
   of a rounded corner or a filigree flourish), the Hist's ring growth (a thin concentric arc for
   selection or progress), and a reed or scale line for dividers. Everything else is plain.
3. **Real type does the work.** One title face with some character, one plain body face that reads at TV
   distance, one handwritten face for notes and books. All free fonts under the Open Font License, so they
   can ship. Pelagiad is already approved.
4. **Dark, low-contrast ground; high-contrast text.** Text near warm off-white on a near-black green, with
   amber for the selected thing. Contrast checked by WCAG numbers: 7:1 for body text, since players read at
   a distance on a TV and on a compressed stream.
5. **Build it in HTML and SVG first.** A 1920x1080 page per screen, built from shared components (panel,
   row, tab, bar, tooltip). A browser screenshot is then a true picture of type and spacing. Only after the
   owner approves does any of it become Flash (SWF) edits, font libraries and textures in the game.
6. **Main menu:** the title in our own lettering, a slow mist over black water with a faint amber glow, and
   the short list of choices in the body face. No emblem unless one earns its place.

## How I would make it in the game, later

- The main menu is `startmenu.swf` plus the logo model under `meshes/interface/logo` and the fog particles.
  Replacing the logo's model and texture changes the title without editing Flash; moving the menu list or
  adding a background needs a Flash edit.
- Fonts go in through `interface/fontconfig.txt` and a font library file (`fonts_en.swf` style). That swaps
  the type everywhere at once, which is the cheapest large change.
- Colours inside menus live in the Flash files themselves. A full reskin means editing each menu's Flash
  file with JPEXS (FFDec): SkyUI's menus for inventory, magic, container, barter and favourites; Skyrim's
  own for dialogue, the HUD, message boxes, the map, the journal, loading and the main menu.
- The soulslike collection adds its own HUD parts (TrueHUD's bars and lock-on). Those are skinned through
  their own files and settings, and must follow the same tokens.
- Order: fonts first (one file, every screen), then the main menu and loading screens (first impression),
  then the HUD, then dialogue, then the inventory family, then the rest.

## Where I would use an image generator

- Good for: background plates (mist over water), materials (wet stone, bark, sap), and early ideas for a
  title's lettering and an emblem.
- Bad for: real lettering, exact frames, sets of icons that match, nine-slice panel edges, anything that
  must line up to the pixel. Those I would draw by hand in SVG.
- So: generate ideas and textures, then redraw the chosen lettering and every frame as vectors.

## What I expect makes generated UI art "look AI"

- Too much polish: everything glossy, glowing and lit from several directions at once.
- Symmetric filigree with no meaning: curls that go nowhere, ornament for its own sake.
- Lettering that is almost letters: warped, merged or invented glyphs.
- Detail that turns to mush on a close look, and line weights that change at random.
- The generic fantasy look: gold on black, a central glowing gem, purple-blue gradients, a dragon or a
  rune circle.
- No grid: things placed by eye with uneven spacing.

The cure I expect: restraint, real fonts, a strict grid, a small palette taken from our own game, motifs
that come from Black Marsh's lore, and every lasting shape redrawn as a clean vector by hand.
