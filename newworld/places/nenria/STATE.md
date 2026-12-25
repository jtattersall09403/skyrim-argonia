# Nenria: state

- **What it is**: a ruined Ayleid hall, no residents, by the source-place method from Ranmora (Nyhus), turned 55 degrees
  on our own mound. One interior, the source's Lower Sanctum (`NyhusAyleidRuin`), its treasury wing cut.
- **Outside**: eleven columns of the source's drums in a rising spiral, twelve fallen drums, twenty ward-stakes (four
  pulled up), seams dressed, climbers on the columns, the looter's pack with his note at STAKE08, the Ayleid cask inside
  the arch, a lit Welkynd stone at the hall's door.
- **Inside**: hall, chapel (the knight's armour on the table, two Welkynd stones in the maker's holders), crypt flooded
  to -600 (76 units, 1.1 m, over the floor at -676), the reliquary is the crypt's chief coffin, 08B74B, in the south niche.
- **Foes** (`foes.jsonl`, fixed levels): three skeletons and a robed ghost at the arch, the ghost-knight in the maker's armour, two giant snakes.
- **Stock**: `newworld/sources/stock/places/nenria.json`; the picks for the reliquary's lock are in the drowned pack.
- **Way in**: minor road 320 through the gap in the stakes; arrival 15 m outside the ring.
- **Decided**: the hermit is left out (hostile dead); the youth stays Jal-Veesa's; no banner, nobody runs it.
- **Checks (24 December)**: whole `draft check` PASS, every place written together; `look probe` 0 faults on 271 pieces
  before the last row changes; the way from the road to the door is a yes (101 m).
- **The dead looter** (promise a8): his bones lie in the hall (`nenria.IN_skull`, `IN_ribs`) with his satchel and lantern. The second
  looter, Brannic, is bones in the flooded crypt. No body is owed.
- **Quests: none stands here.** No quest record places a person, a thing, a door, a marker, a stage or an objective at Nenria. Main quest 4
  passes it as a landmark, out and back (`mn04.yaml` 453, 454, 683, 684). The stakes, the youth and the lights are hooks
  for minor quests that the owner has not asked for.

## How far each item stands

`docs/place-progress/nenria.json` holds the figures (`python3 tooling/place_progress.py show`). 

- **Walking mesh and built checks, 100 (25 December)**: built alone and checked whole, `places check nenria` 27 of 27; `look probe --all` no
  faults; the ways are a yes from the road to the door (67.7 m), and inside to the chapel (30.8 m) and to the reliquary's niche (59.2 m,
  steepest step 0.97 m up in 1.8 m, the maker's stair).
  A follower on the spiral stair (the mesh is 59 to 70 degrees steep there) is seen only in the game, in the next walk the owner asks for.

## Building, left at 90, with why


- The crypt's water reads as a flat pane in the studio still: water is judged in the game.
- How a follower takes the spiral stair: the source's walking mesh is steep there (59 to 70 degrees); the player's own
  way was traced on the stone, largest step 15 units (0.21 m). For the walk.
- The armour on the chapel table is hard to read from the door: the crosshair says what it is.
- Two piers with a flat underside over the hall's rim, one brighter ivy and thorns through the hall's arch stone: as the
  source's maker set them.
- The nailed plank by the pulled stake lies a little proud of the mud at one end: small.
