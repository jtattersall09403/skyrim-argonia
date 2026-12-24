# Tulmek Washes: the readers' last table

Fresh readers, who had not seen the writer's reasons, read the finished records four times against the eleven questions of
[places-of-wonder](../../../docs/design/places-of-wonder.md), the writing rules, each record's ties and its quests. After each reading only what
failed was cured and read again. What was cured, and what was not taken from the readers and why, is in [decisions](decisions.md).

| Place | Passed at reading | What the last fault was, now cured |
|---|---|---|
| Broken Shell | 3 | the den lay beyond the wall, where no stall of the village could sink |
| Hanging Paddies | 4 | its economy contradicted its gives |
| Delta Ferry | 3 | the summary and the present disagreed on when the tunnel is used |
| Khariton | 3 | one collapse told twice |
| Brushmound | 2 | falling canes, which nothing can deliver |
| Lujei Ferry | 2 | the oars stood blade up and were carved from the grip |
| Salaxul | 4, after its last sentence was cured | the reason why the stave cannot be brought in was missing |
| Tei-Kur | 2 | mudcrabs, which are Natai's |
| Amalaja | 4 | why the caged drake matters could not be understood |
| Bucalos | 2 | the whole maze was said to be in view, with half of it below ground |
| The Open Hands | 3 | hands, bowls and arms did not agree in number |
| Mudmoth | 2 | the gate and the road were told twice |
| Ka-Asei | 3 | a sentence that could not be followed |
| Kite Hollow | 4 | the summary and the history disagreed on whose children died |
| Tailhollow | 4 | the summary read as if a family lived there now |
| Lujei | 3 | a way in that only a swimmer could open |
| Natai | 2 | a bunk that waited on a chore |
| Tarak Shan | 3 | the mines acted like people |

## The eleven questions, as the last reader answered them for the five read last

| | Hanging Paddies | Salaxul | Amalaja | Kite Hollow | Tailhollow |
|---|---|---|---|---|---|
| 1 form, and where met | slab on its edge, from afar | cask houses, from afar | reed trap, from afar | warren, poles and then the hall inside | willow plait, from afar |
| 2 sentence, citation | yes | yes | yes | yes | yes |
| 3 hard facts | kept | kept | kept | kept | kept |
| 4 maker, why here, learnt how | villagers and still water; water-lines and the broken dyke | coopers with no timber but wrecks; the planks | Blackrose families and drakes; the trap | fox-folk in hiding; the passage and the school | growers with room for one ring; the old ties |
| 5 act and prize | climbs the root; an axe | goes down into the store; boots | climbs from the pool to the ledge; a ring | walks down the ramp; a mask | climbs the rooms; a bow |
| 6 magic | none | none | none | the dead alone | none |
| 7 tone | plain | plain | plain | plain | plain |
| 8 whose, and where | marsh rice farmers | coopers of the south shore | Argonian fishers | Lilmothiit | growers of the interior |
| 9 story without the form | no | no | no | no | no |
| 10 delivered by | huts, slab, cavern; miregaunt, snakes | wreck timber; slaughterfish | woven reed; sea-drake | den kit; held foes | root kit; voriplasm |
| 11 name | fits | the map's | the map's | fits | fits |

## The checks

Run on 2026-12-24 in a throwaway clone with the records, ties and passages applied: `region_rewrite check` 18 of 18 with 0 faults; `place_record`,
`place_names`, `prose_lint` and `discovery` with `--base` at origin/main, 0 faults each. The outlines in `made` were compared with every other
place's by `outlines.pairs`: none of the 18 is above 0.80, or above 0.70 with a near neighbour. `place_designs check` passes too, but it reads the old
designs of these places.
