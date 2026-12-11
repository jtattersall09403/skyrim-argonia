# First thoughts against the research, and the method chosen

Rewritten whole on 2026-12-11 after the deeper research pass. `initial-thoughts.md` (written before any research,
2026-12-10) is set against three things: the first research pass, the deeper pass (two research agents, about 87
sources opened and read, `research.md` parts 5 and 6), and what two rounds of mock-ups taught.

## Where the first thoughts were right

- **Tokens first, one sheet of parts.** Confirmed from every side: Beastieball's indexed palette and single motif,
  the "UI art bible" headings, Kollo (Splash Damage) on deciding the look early, Kurvitz and Howard each anchoring a
  whole interface on one idea. Done: one tokens file, one parts sheet, every mock-up built from them.
- **Real type, never generated type.** Every practitioner source says it, and the deeper pass sharpened why: image
  models now spell well (eleven of 26 models were exact on IMG.LY's text test), but generated lettering is still
  "almost right" in kerning, baseline and weight, and it cannot be edited. The workflow that ships, in every account,
  is: the model draws the picture, a person sets the type.
- **Restraint and few motifs.** Confirmed by the people who list the tells: generated work "fills every pixel
  because it has nothing telling it to stop" (Mika Reyes); ornaments "for flash", bridges that "led nowhere" (Miguel
  Nogueira); work that "looks like everything, approximately" (Tanya Donska).
- **Screenshot loops.** Confirmed, with a correction below.

## Where they were wrong or short

1. **Width decides the list face, not looks.** Not in my first thoughts. Skyrim's and SkyUI's fields are cut for
   Futura Condensed; Sofia Sans Condensed (1.10 times its width at the same x-height) fits, a handsome humanist face
   (Alegreya Sans, 1.44) would cut names.
2. **Pelagiad cannot carry lists.** It lacks 30 characters a player may type.
3. **Lettering built from steps reads as pixels.** Drawn twice, the terraced capitals read at once as an 8-bit logo.
4. **Setting a typeface with a texture on it is not title art.** Round 1 did exactly that. Title lettering is a face
   redrawn with intent, letter by letter, as outlines we control, proved flat in one colour and at small size before
   any material (the Folk Tale logo write-up on Game Developer works this way: black and white first, then scale,
   then effects). Round 2 does this: Texturina's capitals with the A redrawn as a xanmeer (a temple of two tiers on
   battered legs) and the O redrawn as a Hist's ring with a drop of sap at its heart.
5. **"Clearly our own" needs a motif vocabulary, not one notched corner.** Round 1 had one motif and could have
   belonged to any tasteful dark game. Round 2 has four, each from our world and each allowed in one place only: the
   xanmeer step (panel heads), the sap drop (the chosen row), the reed weave (dividers), rope lashing (the scroll
   thumb). Bone tally marks were dropped: tallies and ledgers are the bureaucratic feel the owner ruled out.
6. **Materials: texture the frame, never the text.** The only measured rule found (Xbox guidelines): contrast is
   measured against the worst spot of a textured ground. So the panel material (smoked planks from our smokehouse
   still) lives in a frame band, and text sits on a flat field. Judged on three screens: the material is better on
   large menus that stand for an object (journal, inventory, books) and worse on overlays where the world should show
   through (dialogue, message boxes, the HUD).
7. **What the game can show is part of the design.** I mocked what looked right, not what the menus can show. Every
   element is now labelled: (a) a restyle of what the screen already has, (b) a layout change needing a Flash edit,
   (c) data the game does not give. The first phase uses only (a).
8. **Words must come from our records.** Round 1 invented a quest, a moss and a dialogue around real people. Round 2
   uses record text only: the journal of "The Sweet Water Turns", items from Helstrom's stock with the names and
   numbers the game gives, a loading text from our own set, the real switches of the "Argonia" settings page.
9. **Generated plates start from our own stills.** A plate from words alone drew Chichen Itza; from our still of the
   Helstrom xanmeer it showed our serpent statues. Our own Hist came out only when the model was given our Hist.
10. **Simple beats illustrated.** The owner asked for a menu as simple as Skyrim's: a near-black ground, drifting
    mist, one emblem, the title, the list. The illustrated directions stay as options; the simple one leads.
11. **The agent's look is not enough.** The deeper pass found a warning I had missed: full-page screenshots scale
    small spacing errors away, and an agent "designs blind" without a reference. So each loop now checks exact
    values in code (sizes, contrast ratios, widths) beside reading the picture, and every screen stands beside
    today's still.

## What the side-by-side test of image models showed

The same two briefs on several models (pictures on the design page):

- **A material from our still** (smoked planks): Seedream 5 Pro gave our dark, stained planks best and tiled
  acceptably; Nano Banana 3 gave the grey-green of our wood; GPT Image 2 was flat and even (tiles best, says least);
  FLUX Kontext ignored the brief and drew modern decking with a header board.
- **An ornament** (a reed-weave band in flat ink): Recraft V4 drew clean over-and-under strands, closest to vector;
  Nano Banana 3 drew a crisp basket grid; FLUX 1.1 Ultra drew a hatched, uneven band. None was good enough to use as
  it came; the reed weave in the mock-ups is drawn by hand in CSS.
- No model is proven to tile; any texture is offset-tiled and looked at for seams before use.

## The method now

1. Measure Skyrim's file for a screen and take today's still of it.
2. Label what the screen can show: (a), (b) or (c). The first phase uses (a) only.
3. Build it in HTML at 1920 x 1080 from the tokens and parts, with words from our records, over our own still.
4. Screenshot it; read it cold; check exact values in code; change; repeat at least twice; set it beside today's.
5. Lettering and emblems: drawn as vector outlines by hand, flat in one colour, proved at 24 to 96 px, then a
   material if one helps.
6. Generated art only for plates and materials, always from a still of ours, offset-tiled; never for type, icons or
   frames. The model is chosen per job from the side-by-side test (Seedream or Nano Banana for materials from our
   stills, Nano Banana for plates, Recraft if a vector ornament is ever wanted).
7. Once approved: carry each screen into the game by the cheapest route in `plan.md`, and check it with a rendered
   still of the Flash file before the game.
