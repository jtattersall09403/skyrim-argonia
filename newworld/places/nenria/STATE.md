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

`docs/place-progress/nenria.json` holds the figures (`python3 tooling/place_progress.py show`). Under 100:

- **Walking mesh and built checks, 95: waits on the build.** The probe ran before the last row changes, and the time log shows no
  whole built check after them. The local agent runs, in a worktree with the game's files:
  1. `tooling/job_guard.sh run nenria-whole -- tooling/check_my_place.sh nenria --whole --keep "built check owed since the last rows"`
     (the foes' levels and factions, the stock, the seats and the footing are read back from the made files);
  2. `python3 -m tools.places look nenria probe --all`;
  3. `python3 -m tools.places reach nenria --from=-58581,143424,790 --to=-55153,141108,918`, then with `--space NyhusAyleidRuin`
     `--from=108,-388,1 --to=1902,-560,-18` (the chapel) and `--to=1138,-2900,-676` (before the reliquary's niche). All three were a yes on 24 December.
  A follower on the spiral stair (the mesh is 59 to 70 degrees steep there) is seen only in the game, in the next walk the owner asks for.
- **Records, 95: every promise is met; two sentences are still false.** Neither waits on the build:
  1. `design.md`, step 4: take out "a jewelled necklace". The reliquary's goods are worth 1,335 of the 1,600 its tier allows, and the
     cheapest jewelled necklace of that tier is 380. The last section, "Designed and not yet built", goes too: the page is built.
  2. The record's `people` note says "Ayleid shrine fragments lie on the mound." They are in the chapel. Change it to "Ayleid shrine
     fragments lie in the chapel.", run `python3 -m tools.newworld.refresh` (it needs the world's build), then give promise a2 its new key
     (`python3 -m tools.places promises nenria --gather --new`, then `--fill`). The `present` note's "Someone" breaks a writing rule: cure it in the same pass.

## Building, left at 90, with why


- The crypt's water reads as a flat pane in the studio still: water is judged in the game.
- How a follower takes the spiral stair: the source's walking mesh is steep there (59 to 70 degrees); the player's own
  way was traced on the stone, largest step 15 units (0.21 m). For the walk.
- The armour on the chapel table is hard to read from the door: the crosshair says what it is.
- Two piers with a flat underside over the hall's rim, one brighter ivy and thorns through the hall's arch stone: as the
  source's maker set them.
- The nailed plank by the pulled stake lies a little proud of the mud at one end: small.
