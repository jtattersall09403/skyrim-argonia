# Banujha Basin and Kotherra Mangroves: the readers' last table

Readers with fresh context, given none of the author's reasons, read the finished records. All sixteen places pass. The ideas had two
readings before this and the records three:

- First (two readers, eight places each): 5 passed, 11 failed. Every breach was cured, and four places were given another trouble, because
  about eleven of the sixteen told of a beast in the lower room.
- Second (one of the two, all sixteen whole): 14 passed. Ropewalk and Red Wallow failed on one sentence or door each and were cured.
- Third (the same reader): Red Wallow and Ropewalk whole, and the changed sentences of five others. All passed.

After the third reading two small notes of its own were taken: one piece of Red Wallow says that its gap is too tight for a person, and
Glasswood's history says what the soldiers were caught in.

## The eleven questions

Four, six, seven and nine have one answer for all sixteen: the maker and the reason are found on the spot, no magic is needed, nothing is
whimsical or office work, and the story does not stand without the form.

| Place | 1 form, met | 2 the documented thing, the one change | 3 hard fact | 5 what the player does; takes | 8 whose | 10 | 11 name | Verdict |
|---|---|---|---|---|---|---|---|---|
| Xul-Uxith | halls leaning on a tree, afar | houses sank in the soil; on one side only | wood, no stone | down through the halls; Winding Root | Mine-Burners | yes | Jel, both words attested | PASS |
| Old Cookhouse | a house caged by a tree, afar | burned timber camp; grown over | respected | down among the roots; Weeper | the Empire's camp, Soulrest's crew | yes | English | PASS |
| Oeneas | chime willow, afar | hundreds of chimes in branches; a whole islet's on one tree | Kothringi dead since 2E 560 | climbs the crown for the key; Withy | Chime-Keepers | yes | map | PASS |
| Black Mouths | shaped earth, afar | burning ground and fumes; mine mouths raised in clay | respected | down the cold neck; Air-Door | Mine-Burners | yes | English | PASS |
| Tusk Bend | bone, afar | leviathan's tusk; washed bare, a lodge round it | respected | down inside the tusk; Bull's Brow | Mine-Burners | yes | English | PASS |
| Gar Pens | spiral fence, afar | bridled gars; hunting in a walled lane | respected | swims the lane; Old-Gar | Naka-Desh | yes | English | PASS |
| Rootsling | living root, afar | trained living root; over water | respected | climbs the arch; Binder's Gloves | Root-Folk | yes | English | PASS |
| Red Wallow | shaped earth, afar | wallowing in cool mud; roofed and dug on | respected | swims dome to dome; Black Stave | Paatru | yes | English | PASS |
| Fort Silvermoth | reed towers on brick, afar | Murkmire's high platforms; on a fort's stumps | another people's stone, none new | crosses a walk and goes down; Tribune's Sword | Archwardens | yes | map | PASS |
| Leafstone Shrine | living root, inside | open Kothringi shrine; roofed by roots | respected | under the slab; Leaf Beads | Kothringi, Gideon | yes | English | PASS |
| Ropewalk | delve, inside | metal-strand rope; its quantity | Flu date right | crosses a gap on cables; Hauler's Gloves | Naka-Desh | yes | English | PASS |
| Standing Skins | three lit bells, afar | moulted skin; saved and stitched | respected | in under a bell, opens the son's jar; Second Skin | Mine-Burners | yes | English | PASS |
| Xal-Gah | hollow trunk, inside | tenders who read to eggs; hung up a wall | eggs are at their Hist's roots | down among the roots; Brood-Wrap | Root-Folk | yes | Jel, both words attested | PASS |
| Glasswood | glass trunks, afar | the Great Burn; clay fired to glass | respected | through the galleries; Emberglass | Mine-Burners | yes | English | PASS |
| Hixinoag | afloat, afar | drifting village; huts of refugees' houses | respected | dives into the mouth; Poler's Bracers | Gideon frontier | yes | lore | PASS |
| Olvani | net tent on masts, afar | moonstone statues; one on a harbour bed | respected | dives to the statue; Kynareth's Band | Lukiul, bay coast | yes | map | PASS |

The reader opened every citation. The needs of MN15, Lampbearers 13, Merchants 1, 2, 3 and 13 and Pirates 1, 2, 4 and 6 are met.

## The checks

Run in a throwaway worktree of `origin/main` with this folder applied.

| Check | Result |
|---|---|
| region_rewrite check, apply | 16 of 16 written, 0 faults, every passage found |
| place_record check | 16 read, 0 faults |
| place_names check | 16 read, 0 faults |
| prose_lint | 0 hard hits, 8 warnings |
| discovery check | 16 read, 0 faults |
| place_designs check | 259 places, every outline its own. It reads the old designs table, so the new outlines were compared by the same measure in a script: none is above the pass marks against `main` and the finished records of the other regions' branches |
| section limits | counted by a script: every section is inside its limit. `place_record check` does not judge them for these places, because their old records have no `lore` |

## Left as they are

- A beast in the lower part, killed for the household, is still told at Tusk Bend, Fort Silvermoth and Xal-Gah, and more loosely at Red
  Wallow, Gar Pens and Glasswood. The reader failed none for it.
- Leafstone Shrine and Old Cookhouse are both caged by a mangrove. Their outlines and insides differ.
