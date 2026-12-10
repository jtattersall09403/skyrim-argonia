# First thoughts against the research, and the method chosen

`initial-thoughts.md` was written before any research (2026-12-10, 23:30 UTC). This page sets it against what the
research found (`research.md`) and what the first rounds of mock-ups taught, and says how the work is now done.

## Where the first thoughts were right

- **Tokens first.** The research agrees: a single tokens file (the W3C design tokens format reached a stable version
  in October 2025; Style Dictionary reads it) feeding every screen. Done: one `tokens.json`, turned into CSS by a
  script, and every mock-up built from the same component sheet.
- **Real type, never generated type.** Every practitioner source says generated lettering is the commonest give-away.
  Done: all interface text is set in real fonts in HTML.
- **Generators for plates and materials, not for exact things.** Confirmed: good for whole-scene plates and for
  materials, bad at matching sets, lettering and nine-slice frames.
- **Restraint, few motifs, a grid, a small palette.** Confirmed by Anthropic's own design guidance (one strong
  choice, a dominant palette with a sharp accent) and by the anti-"AI look" sources (glow, gloss and ornament without
  purpose are the tells).
- **Screenshot loops.** Confirmed as the method that works for coding agents (render, screenshot, look, fix; two or
  three rounds is normal), with the warning that the agent's own look is not enough: the owner judges.

## Where they were wrong or short

- **Width, not looks, decides the body face.** I had not thought about it. Measured: Skyrim's and SkyUI's fields are
  cut for Futura Condensed. A good-looking humanist face (Alegreya Sans) is 1.44 times wider and would cut item names.
  The body face is chosen for width first (Sofia Sans Condensed, 1.10), and character comes from the display face.
- **Pelagiad cannot be the body face.** It lacks 30 of the characters Skyrim lets a player type.
- **"Stepped" lettering looks like pixels.** I expected terrace-shaped capitals to read as xanmeer stone. Drawn twice,
  they read at once as an 8-bit game logo. The step belongs in frames and the emblem, not in letters.
- **"Draw every frame as a vector by hand" is mostly right, but materials should come from our own game.** The
  research and the first plates showed the stronger move: give the image model one of our own in-game stills as the
  reference. A plate made from text alone drew Chichen Itza for "xanmeer"; made from our own still of the Helstrom
  xanmeer, it showed our serpent statues and our stone. The same for the Hist: from our still, our pale swollen Hist with
  lanterns, not a generic fantasy tree. Rule now: every generated plate starts from a still of ours.
- **Lettering material from real type.** A better method than either drawing or generating lettering: set the title in
  a real font, then ask the image model to re-render only the material (carved stone with amber, or bone), keeping the
  letterforms. The letters stay true; the surface is rich.
- **The interface is mostly SkyUI's, and SkyUI is configurable.** I expected every colour to need a Flash edit. SkyUI's
  `config.txt` contains its list text colours, sizes and the source of its icon sets (it already ships four sets), so part
  of the restyle is a settings file and a picture library.
- **A heading face matters more than a frame.** The first round leaned on frames; what made screens read as ours was
  the serif for names and lines against the condensed sans for lists (as Hades does: ornament in headers, plain body).
- **Accessibility numbers.** I had a 7:1 aim; the research gives the right floors: 28 px body text at 1080p for TV
  distance, 46 px subtitles with a backing, 4.5:1 contrast for text and 3:1 for large or inactive text, no text
  coloured only by hue. Built in.

## What I missed entirely

- Players compare any Skyrim interface with SkyUI's sortable lists; SkyUI's behaviour stays, restyled.
- A plain reading mode and text scaling (Pentiment, Xbox guidelines) are worth a setting later.
- Today's main menu music is already ours; the menu's own Flash file is SkyUI's copy of Skyrim's.
- The retired version built a working theme pipeline (font library builder, bitmap recolouring, a Flash-to-picture
  renderer). It is reusable method.

## The method now

1. Measure Skyrim's file for a screen (sizes, fields, fonts) and take today's still of it.
2. Build the screen in HTML at 1920 x 1080 from the shared tokens and components, over one of our own stills.
3. Screenshot it, read it cold (legible at a glance, ours and not Skyrim with a new coat, not generic fantasy, nothing
   Nordic, simple), change, repeat at least twice; put it beside today's still.
4. Generated art only for plates and materials, always from a reference still of ours, never for text, icons or frames.
5. Once the owner approves, carry each screen into the game by the cheapest route in `plan.md` (settings, then
   pictures, then fonts, then Flash edits) and check it with a rendered still of the Flash file before the game.

Fal is used where it is good: background plates from our stills, the title's material from real type. Interface icons
follow the map-marker lane's family (filled silhouettes, agreed style); frames and type are never generated.
