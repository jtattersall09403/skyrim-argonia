# Tsonac: state

**What it is.** The Stone-Sleepers' one city, built whole by the city kit and taken in from its branches
`build/tsonac-exterior` (hand-over 4, 7064c617) and `build/tsonac-interior` (011748e8). 0,0 of the kit is the
place's pin; water 0.

**Done.** The outside (340 pieces, 31 leaves, 9 signs, plants, fires, street lights), 27 rooms with every door paired,
the ground patch and paint, the road and rope bridge to the Thorn Gate, the country up to the walls, wild life off the
city's cells. 48 people with days, spots on the walking mesh and four patrols. Quest 7's spots. 79 of 83 promises built.

**Owed promises.** p18, the communion, is the quest's. p22, the hall's and the inn's music, is made by `hall-music`.

**Landed** at deed3e151 with the kit's fourth hand-over. All 27 rooms are furnished, with a bed for every resident.

**Next.** The rooms' containers have no stock rows (place-stock); the streets' loose things, by the furnishing run;
window glow (`kit_lights tsonac --windows --window glow --write`); `ground-paint`; the kit's newer rooms branch. A kit hand-over is taken by `data`, `statics`, `refs`, `planes`, `clear-ways` and the lane
check; never by `rooms`, which would write over the furnishing.

**Decisions.** `design.md`. `kit_lights --outside --write` is not run here: the kit's 18 street lights are its own.
