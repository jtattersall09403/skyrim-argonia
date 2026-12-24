# Tsonac: state

**What it is.** The Stone-Sleepers' one city, built whole by the city kit and taken in from its branches
`build/tsonac-exterior` (af2637b9, plant rows 4f707060) and `build/tsonac-interior` (011748e8). 0,0 of the kit is the
place's pin; water 0.

**Done.** The outside (340 pieces, 31 leaves, 9 signs, plants, fires, street lights), 27 rooms with every door paired,
the ground patch and paint, the road and rope bridge to the Thorn Gate, the country up to the walls, wild life off the
city's cells. 48 people with days, spots on the walking mesh and four patrols. Quest 7's spots. 79 of 83 promises built.

**Open promises.** p18, the communion, is the quest's. p22, the hall's and the inn's music, is made by `hall-music`.

**Kit faults sent back.** The cornices and post caps have no underside, so sky shows through the head of a wall from
the street (`kits/arnesian/sleeper_kit.py`, `crown` and `post`). The next hand-over also has climbers and 58 street
things. Take it in by `refs`, then `clear-ways`, `draft clearance` and the draft check; never by `rooms`, which would
write over the furnishing.

**Decisions.** `design.md`. `kit_lights --outside --write` is not run here: the kit's 18 street lights are its own.
