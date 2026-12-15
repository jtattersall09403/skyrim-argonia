# The interface's design system (draft 2, for the owner's approval)

One system for every screen in `inventory.md`. Nothing here is in the game; it is a design to approve. The working
files (tokens, components, mock-ups, pictures) are outside the repo, in the design page.

## The idea in one line

Skyrim's quiet layout in the colours of our own marsh at night, seen from inside a smokehouse by lantern light:
four small marks of our own (the xanmeer step, the sap drop, the reed weave, rope lashing), each in one place.

Skyrim's menus work because they are plain: a dark ground, one line of type per choice, almost no frames. That
stays. What changes is everything that says "Skyrim": the cold grey, the white Futura capitals, the silver rules, the
dragon. In their place: warm peat-dark panels, an amber accent taken from Hist sap and lantern light, a humanist
serif for names and headings, and four motifs, each used in one place only.

## Colour

Sampled on 2026-12-10 from 240 of today's walk stills, in six groups (Helstrom by day, the market and its stalls,
lantern-lit rooms, the marsh in mist and rain, the marsh in fair weather, night), seven colour clusters each, and from
the atmosphere classes (`newworld/sources/atmosphere/classes.json`). The stills are warm: brown, olive and umber
everywhere, very little green and no red at all.

| Token | Hex | Use | Where it came from |
|---|---|---|---|
| peat | `#12110d` | The ground behind everything | Darkest cluster of the misty marsh and of night |
| silt | `#1e1c15` | Panel fill, at 90% over the world | Lantern rooms `#241f14`, mist `#21201a` |
| silt-raised | `#2a271d` | A raised row or tab | Fair marsh `#2c291e` |
| reed-shadow | `#4d4636` | Rules, frames, empty bar tracks | Helstrom by day `#404136`, fair marsh `#474132` |
| dry-reed | `#ab9d7b` | Labels and second-rank text | Fair marsh `#948668`, lifted to read |
| mist | `#e9e3d0` | Main text | The brightest fair-marsh cluster `#e9e4d0` |
| sap | `#dba65e` | The one accent: the chosen row, the needle, progress | Lantern rooms `#b98d59`, market `#bc8753`, lifted |
| sap-deep | `#8a5f2c` | Sap as a fill under a chosen row (at 45%) | Market `#875c35` |
| hist-green | `#93a865` | Stamina, a good change | Green-marsh class, fill by day `140,180,110`, toned |
| black-water | `#6f9a9c` | Magicka | Mist over water `#899898` |
| clay | `#d1654a` | Health, danger, a bad change | Chosen, not sampled (the stills show no red) |
| ash | `#7d7563` | Disabled text | Between dry-reed and reed-shadow |

The three bar colours carry Skyrim's meaning (red health, blue magicka, green stamina) so players read them at once,
in our marsh's versions.

Contrast, WCAG ratio (4.5 is the floor for normal text, 3 for large text and for inactive text, 7 for a
high-contrast mode):

| Text on | peat | silt | silt-raised |
|---|---|---|---|
| mist | 14.7 | 13.3 | 11.6 |
| sap | 8.7 | 7.8 | 6.9 |
| dry-reed | 7.1 | 6.4 | 5.6 |
| hist-green | 7.2 | 6.5 | 5.7 |
| black-water | 6.1 | 5.5 | 4.8 |
| clay (`#c4573d` before it was lifted) | 4.3 | 3.9 | 3.4 |
| ash (disabled) | 4.1 | 3.7 | 3.3 |

Clay was lifted to `#d1654a` to clear 4.5 on peat; it is used for bars and numbers, rarely for running text. A filled
sap row with mist text measured 4.4, under the floor, so a chosen row is shown by sap-coloured text on a faint sap
wash and a sap marker, never by white text on a solid sap fill.

For a TV and a phone stream: text is warm off-white or amber on near-black, the pairs that survive video
compression best (Parsec's measurements of chroma subsampling: research file, section 12). No coloured text under 30
px. No line thinner than 2 px at 1080p.

## Type

| Role | Face | Licence | Why |
|---|---|---|---|
| Every list, label, number, button | Sofia Sans Condensed, weight 500 to 600 | Open Font License | The narrowest good face we found: 1.10 times Futura Condensed's width at equal x-height, so Skyrim's and SkyUI's fields fit the same text. Full Latin plus every character Skyrim lets a player type. |
| Names, headings, dialogue lines, journal and book text | Alegreya, weight 400 to 600, and its italic | Open Font License | A calligraphic serif drawn for long reading. It reads as written by a hand, not cut in stone, and has nothing Nordic or Roman about it. |
| The title's lettering | Texturina, weight 560, carved | Open Font License | Faceted capitals that look cut with a blade. Used for the title only. |
| Notes and letters | Kalam | Open Font License | A clear hand; legible at book sizes. Rougher hands (Nothing You Could Do) can mark a rough writer. |
| Console | stays Consolas | Skyrim's | A tool, not part of the look. |

Sizes at 1080p: captions 26 px, body 30 px, list rows 32 px, headings 40 px, titles 56 px, banners 88 px,
subtitles 46 px. The floor for body text at TV distance is 28 px (Game Accessibility Guidelines; Xbox's console floor
is 26 px); captions sit at the console floor and are never the only way something is said.

Pelagiad, the approved font of the retired version, lacks 30 of Skyrim's name characters and is 1.48 times Futura's
width, so it cannot carry lists. It stays available for one-off display uses.

## The title and the emblem

- **The title lettering** is Texturina's capitals (Open Font License) redrawn with intent, as vector outlines: the A
  is a xanmeer (battered legs, a temple of two tiers whose upper tier rises above the capitals, the gate beneath the
  crossbar); the R's leg is a tail that sweeps out past the baseline; the G's bar ends in a xanmeer step; the O is a
  Hist's ring with a drop of sap at its heart, in sap amber (in one colour the drop takes the letters' colour). It is
  drawn flat first and checked at the sizes it is used: 860 and 640 px wide on the main menu, 300 px on loading
  screens, 160 px at its smallest.
- **The emblem** (where Skyrim's dragon sits on the main menu, and small on loading screens and the wait spinner) is
  the Hist drawn from our own Hist's silhouette: a buttressed trunk tapering up into three limbs under a broad, flat
  crown, roots meeting the water, a drop of sap cut into the trunk. Flat, one colour; checked at 32, 64 and 256 px and
  beside the nine faction emblems, whose bold flat silhouettes it matches without borrowing a mark (the nearest are
  Sisei-Xul's leaf with a drop and Xeech-Leel's sprout). Four sister studies (no drop, red-flower cut-outs in the
  crown, no crown, no water) and the xanmeer emblem stand beside it as alternatives.

## Motifs: four, from our own world, each in one place

| Motif | From | Allowed only in |
|---|---|---|
| The xanmeer step | the stepped lintels over the Helstrom xanmeer's doors (today's stills `15355-xh5`, `15390-xh37`) and the xanmeer's terraces | panel heads (the two-step corbel), the compass dial's north mark, the title's A |
| The sap drop | the Hist's sap, its soul (`story/lore/topics/hist-and-sap.md`) | the chosen row's marker, the title's O, the emblem |
| The reed weave | the woven reed mats of the stilt houses | dividers |
| Rope lashing | the lashed poles of the stilt houses and walks | the scroll thumb |

Bone tally marks were considered and dropped: tallies and ledgers are the bureaucratic feel the owner ruled out.
Everything else is plain: no filigree, no knotwork, no gems, no gold metal, no runes.

## Material

One material: the smoked, water-stained planks of a Helstrom smokehouse, made from our own still. It is used faintly
in a frame band around the large menus that stand for an object (journal, inventory, books, the configuration
pages). Text always sits on a flat field inside the band, so contrast is never measured against wood grain. Overlays
that should let the world show through (dialogue, message boxes, the HUD) stay plain.

## What a screen can show

Every element of every mock-up is labelled: **(a)** a restyle of what the screen already has (colour, type, the
picture inside an existing clip), **(b)** a layout change that needs a Flash edit, **(c)** data the game does not
give that screen (it needs our plugin, or it is not possible). The first phase is built from (a) only.

## Components

| Component | Rule |
|---|---|
| Panel | silt at 90%, corbel top, no other border, 36 px inner margin |
| List row | 54 px tall, 32 px type; chosen: sap text, a sap drop on its left, a sap wash fading right; disabled: ash |
| Tabs | dry-reed; the open tab in mist with a 3 px sap underline |
| Column heads | 22 to 26 px dry-reed over a 2 px reed-shadow rule |
| Key hints | the key in a 2 px dry-reed box, the action in dry-reed beside it |
| Bars | 14 px tall (8 px over heads, 16 px for a boss); track peat at 80% with a 2 px reed-shadow outline; fill clay, black-water or hist-green; a fresh loss shows as a pale stretch before it drains |
| Item card | name in the display face 40 px, three numbers in a row, a line of lore in italic dry-reed |
| Banner | display face 88 px with a waterline beneath and one line of plain text, on a soft dark wash |
| Compass dial | a peat disc with a dry-reed ring, the four points in the UI face, a sap needle, the corbel step as the north mark |
| Lock-on | four corner brackets in sap, 3 px |
| Icons | filled silhouettes with one light halo on a 48 px grid, shown at 24 px on the map and 32 px in menus; mist on dark grounds (the in-game map; no paper map is planned, owner 2026-12-11); undiscovered places dimmer; the quest target only in sap. Agreed with the map-marker lane, so markers and interface icons are one family. |

## Motion

120 ms for a change of choice, 240 ms for a panel to settle, and one slow drift (about 40 s a cycle) for the mist on
the main menu. No bounce, no glow pulses.

## Rules of use

- One accent. If two things are sap-coloured on one screen, one of them is wrong.
- Every gap is a step of 6 px (6, 12, 18, 24, 36, 48, 72).
- Text left-aligned in lists and journal; centred only in banners, the main menu column and message boxes.
- Sentence case everywhere except the small "THE ELDER SCROLLS" over the title.
- Lore lives in item and loading texts (as FromSoftware does), in our own writing, never in ornament.
