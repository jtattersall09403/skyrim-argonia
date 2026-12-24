# Nushara Bayou and Benthic Yobesh: the readings

The readers were subagents with fresh context. They were given the rules, the research, the region's page and the work, and told not to
read `decisions.md`, which has the writer's reasons.

| Reading | Of what | Result |
|---|---|---|
| 1 | the ideas | 7 of 14 passed |
| 2 | the ideas, cured | 14 of 14 passed |
| 3 | the finished records, with a second reader for the prose alone | 6 of 14 passed |
| 4 | the records, cured | 9 of 14 passed. The eleven questions passed everywhere; five places contradicted themselves, a tie or a quest page |
| 5 | the lines changed after reading 4, each inside its whole record | 14 of 14 passed, nothing to cure |

## The last table

The numbers are the eleven questions of `docs/design/places-of-wonder.md`, from reading 4. The verdict is reading 5's.

| Place | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Echo Deep | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Stone Claws (was The Held Breath) | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Rormasu Spire (was Thul-Kesh Spire) | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Fort Swiftmoth | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Dralas Tomb (was Nyrath-Ven) | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Drowned Tree (was The Drowned Tree) | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Sunstone Spire (was The Noonday Spire) | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Badal | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Inoio | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Oju | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Shalaia | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Siluo | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Tapauo | P | P | P | P | P | P | P | P | P | P | P | PASS |
| Xi-Inou | P | P | P | P | P | P | P | P | P | P | P | PASS |

## The checks

They were run in a throwaway clone, because the repository's guard refuses commands that put files back.

| Check | Result |
|---|---|
| `region_rewrite check` and `apply` | 14 of 14 written, 0 faults |
| `place_record check --base origin/main` | 14 read, 0 faults. It does not judge the word limits of a record that is new in this form, so those were counted by a script: all are inside |
| `place_names check --base origin/main` | 14 read, 0 faults |
| `prose_lint --base origin/main` | 0 hard hits, 0 warnings |
| `discovery check` | **not run as it stands**: it does not read the new form on `main` yet. Its rules on office words, moving things, sellers' goods, summaries and marked gives were run on these records by a script: nothing found |
| `place_designs check` | **not run as it stands**, for the same reason. The outlines were compared by its own measure with every design on `main` and every record on the other regions' branches: none is above 0.80, and none above 0.70 with its eight nearest |

**Left as taste by the reader**: beasts lie in the back or lower part of eight of the places, each a different beast in a different space.
