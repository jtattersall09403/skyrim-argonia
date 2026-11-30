# Make 1: the design note

The lane *make 1* of [nw-art](../../phases/nw-art.md) (rows A6, A7, A12). How each row is made, what it goes on and how
it is checked. Made pictures and textures live outside git (`out/newart/`, synced to the private bucket); the recipe,
the prompts and the asset records are committed.

## What we hold to paint on (measured 2026-11-30)

- **Incaendo's Banner Resource** (held, `incaendo-banner-resource`): 59 hanging banners, each one shape of 35 vertices
  with two textures: its own colour texture (512 by 1,024) and the game's shared cloth normal
  `textures\clutter\GenericBanner01_n.dds`. The plain cloths to paint on: 26 (bare linen, round foot), 41 to 47 (seven
  dyed, ragged foot), 05 (black). The pack has no flags or tapestries as separate models; its long and broad cloths
  (49, 59) are the tapestry shape.
- **Jokerine's sign boards** (the mod row added in this lane): `SignInnBlank.nif` and its double-sided copy, with a
  colour texture and its own normal (`SignInnBlank.dds`, `SignInnBlank_n.dds`); `SignSolitude.nif` with
  `SignSolitudeBlank.dds` and its normal.

## Per row

| Row | Method | Held model it goes on | Check |
|---|---|---|---|
| A6 emblems (7 factions) | One flat design per emblem, made with Fal as a black-on-white stencil from a written brief grounded in the faction's page; cleaned to a two-tone mask by hand-set threshold; painted into the cloth's colour texture as dye (multiplied into the weave, so the cloth's folds, wear and grain stay), in the faction's colours graded to the game's cloth band; the shared normal kept, the copy's colour texture upscaled by `upscale.py` | Banner 26 (linen) for the Archwardens, the Topal Bay Company and the Lampbearers; the dyed ragged cloths 41 to 47 for the Brethren, the Blackguards' heirs, the Sisei-Xul and House Cardruhn; the tapestry cloth for each faction's hall | Rendered beside the game's own banner at 2, 8 and 30 m; the §9 checklist by a reader; colour within the band of the held cloth |
| A6 scratched marks (Eelskins, Chainbreakers) | The same stencil, then broken into scratch strokes (rough, uneven, partly worn out) and cut into the ragged cloths as pale scraped lines, not dye | Ragged cloths 41 to 47 and 50 | As above; the marks must read as scratched by hand, not printed |
| A7 trade marks (8) | The same stencil method, painted onto the blank board's colour texture as burnt-in or painted wood marks; the board's normal kept, its colour texture upscaled | Jokerine's `SignInnBlank` (single and double sided) | As above, beside the game's own Whiterun and Solitude signs |
| A12 claw and rapier | After the owner's answer on the glaive: Animated Armoury's own claw and rapier models changed to [weapon-measures.md](weapon-measures.md) (grip on the donor's origin and axis, grip 3 to 4 cm across) | Animated Armoury's models (held) | Measured from real triangles; side and end-on views beside the donor |

## The open call, and the leaning

The pack holds banners only, no separate flag or tapestry models. Leaning: the hanging banner and the broad cloth carry
every emblem; a flag is not made unless a place record names one.
