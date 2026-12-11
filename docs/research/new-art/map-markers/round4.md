# Round 4: glyphs drawn from our places, and finishes (2026-12-11)

The owner asked for a set drawn from what our places are, easily told apart, and for finishes other than black and
white. The plan and reasons are in [round4-brief.md](round4-brief.md). The sheet (private, with Skyrim's own art)
shows every round side by side.

## What was measured

- Which marker type each place is given: [assignment.md](assignment.md). 116 of 259 places have a world marker,
  given by kind in `tools/newworld/world/mapdata.py`: City 11, Town 10, Settlement 53, Camp 41, Landmark 1. The
  other 143 have none.
- What the places of each kind are: [places-settlements.md](places-settlements.md),
  [places-outposts.md](places-outposts.md), [places-ruins.md](places-ruins.md), [places-work.md](places-work.md).
  2 of 11 cities stand on stilts and 6 do not; 6 of 53 villages and hamlets are said to. No place on land is a
  xanmeer: the only ones are the seven drowned spires.

## How alike the glyphs are

Each glyph's filled shape at the game's size laid over every other: overlap at 24 pixels (the map) and at 18 pixels
after a slight blur (the compass); a pair scores the larger. The bar is Skyrim's own closest pair of place markers,
Dwemer and Fort, 0.773. Round 4's closest pair is 0.705; round 3 had one pair over
the bar (DLC02CastleKarstaag and Doomstone, 0.804).

| Round 4, closest pairs | Score | Map overlap | Compass overlap |
|---|---|---|---|
| NordicDwelling and Town | 0.705 | 0.490 | 0.705 |
| DLC02CastleKarstaag and ImperialTower | 0.696 | 0.659 | 0.696 |
| Altar and Dwemer | 0.672 | 0.450 | 0.672 |
| Cave and Fort | 0.640 | 0.507 | 0.640 |
| Altar and ImperialCamp | 0.612 | 0.454 | 0.612 |
| DLC02StandingStones and NordicRuin | 0.610 | 0.523 | 0.610 |
| DLC02TelvanniTower and Shack | 0.598 | 0.598 | 0.580 |
| DLC02TelvanniTower and NordicRuin | 0.597 | 0.597 | 0.590 |

| Skyrim's own, closest pairs | Score | Map overlap | Compass overlap |
|---|---|---|---|
| Dwemer and Fort | 0.773 | 0.705 | 0.773 |
| City and Settlement | 0.728 | 0.645 | 0.728 |
| ImperialTower and NordicTower | 0.707 | 0.619 | 0.707 |
| Cave and OrcStronghold | 0.695 | 0.571 | 0.695 |
| Fort and Settlement | 0.686 | 0.562 | 0.686 |

## Finishes

Made by hand in code over the same shapes. A glyph reads at game size when its outer pixel ring or its inner fill
clears 3 to 1 against the ground (WCAG ratio); counted over six cases (two states, three grounds), the worst of
eight glyphs deciding.

| Finish | Reads, thin edge (round 2 on) | Reads, Skyrim's edge weight |
|---|---|---|
| black and white (as now) | 1 of 6 | 3 of 6 |
| bone and obsidian | 1 of 6 | 4 of 6 |
| Hist amber and root wood | 0 of 6 | 3 of 6 |
| verdigris bronze and mud clay | 0 of 6 | 3 of 6 |

No finish reads in both states on every ground: the edge is what makes a pale glyph read on paper and a dark one
on a dark map, which is why Skyrim's edge is thick. A flat two-colour finish is a fill change in the marker art; a
textured one needs a small bitmap per marker inside its symbol, or loses its texture to a flat tint.

Fal fees for all four rounds: about 5.40 US dollars, 93 pictures.
