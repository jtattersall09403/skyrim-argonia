# Hatandros Bight and Aunike Ridge: the readers' last table

Two readers with fresh context, given none of the author's reasons, read the finished records whole in the second session, with their ties,
the main quest's needs and every changed quest passage in its place. Their first pass failed eight of the ten places: seven blocking faults
in the ruins and Yuva-Goli, five on the ridge and at Arorha. All were cured, or answered from the brief's own rules. In their second pass
all ten places pass with no blocking fault. The ten small wording faults that they still named were cured after it and were not sent back.

## The ruins of the bight, the camp and Yuva-Goli

| | Bala Karag | Kornakim | Field of Many Swords | Virtluush | Yuva-Goli |
|---|---|---|---|---|---|
| 1 form, met | tomb towers, afar | domes in a dune and a hooked tower, afar and inside | sword totems, afar | walls roofed in silk, afar and inside | canopy, afar |
| 2 sentence, citation | Velothi tombs, stood in the sea | villages emptied by the Flu, buried by sand | totems, plumed with swords | a spider cult's house, spun over | nests hung on cliffs, hung in a tree |
| 3 hard facts, stone | none broken | none broken | none broken | none broken | none broken |
| 4 maker, found where | lords' names over the ash pits, house footings | shoal names in the watch-room | trench, shields, irons | cages, pulley, tablets | flat shore, storm line |
| 5 act, prize | crosses the arches; boots | climbs down the sand; ring | goes into the trench; lessons | goes down the pit, swims; amulet | crosses bridges; a nest |
| 6 magic | the dead only fight | the dead only fight | the dead only fight | the dead only fight | sap brings visions, documented |
| 7 to 11 | pass | pass | pass | pass | pass |
| Verdict | PASS | PASS | PASS | PASS | PASS |

House Cardruhn 3, 5 and 10, Chainbreakers 7, Pirates 8 and MN07 are delivered.

## The ridge and Arorha

| | Nacydes | Tydeos | Aunike Crown | Four Smokes | Arorha |
|---|---|---|---|---|---|
| 1 form, met | cliff, afar | cliff, afar | leaning mast, afar, and cairn hall | four chimneys, afar | clay ring, rim and inside |
| 2 sentence, citation | cave-dwellers, in a mined-out seam | harpoons, as a stair | beaded cairns, in a cavern | huts with chimneys, sunk in a hill | common pottery, a pit dug to the sea |
| 3 to 11 | pass | pass | pass | pass | pass |
| Verdict | PASS | PASS | PASS | PASS | PASS |

MN11, MN07, Sisei-Xul 1, Merchants 7 and Pirates 7 are delivered at Arorha.

## The checks

Run in a throwaway worktree of this branch, with `origin/main` at `1a65937` merged in and this folder applied.

| Check | Result |
|---|---|
| region_rewrite check and apply | 10 of 10 written, 0 faults, every passage found |
| place_record check | 10 read, 0 faults; every section within its limit |
| place_names check | 10 read, 0 faults |
| prose_lint | 0 hard hits; 9 warnings read: semicolons in lists, a quest's letter, and the scrolls of Frenzy |
| discovery check | 10 read, 0 faults |
| place_designs check | 259 places, every outline its own |
| seller_lint | no trader of these places is short |

`record_check` reads the built database, so the lane runs it after its build. `make land` was not run, as the brief says.
