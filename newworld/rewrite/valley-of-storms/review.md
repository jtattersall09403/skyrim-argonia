# Valley of Storms: the readings

Every reading was made by a subagent with a fresh context that was given the rules, the research, the region's page and the text, and none of
the writer's reasons.

| Reading | Of what | Result |
|---|---|---|
| 1 | the ideas | 5 of 9 passed. Surkina, Tenmal Pits, Ranvos Landing and Tenmal failed |
| 2 | the ideas, cured | 9 of 9 passed |
| 3 | the finished records | 6 of 9 passed. Thatched Reach, Ranor Landing and Turtle Gate failed |
| 4 | the finished records, cured | 9 of 9 passed, with ten sentences and two ties to mend |
| 5 | the records in the one form, by a new reader | 5 of 9 passed. Fort Willowmoth, Crooked Causeway, Tenmal Pits and Tall Sedge failed |
| 6 | the same, cured | 9 of 9 passed, with thirteen small mends in seven places |
| 7 | the thirteen mended passages | all sound. 9 of 9 pass, with nothing left to mend |

Readings 6 and 7 were made by the reader of reading 5.

## The last table, from reading 6

The numbers are the eleven questions of `docs/design/places-of-wonder.md`. "Agrees" is the record with itself, its ties, the quests and the lore.

| Place | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Agrees |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Fort Willowmoth | P | P | P | P | P | P | P | P | P | P | P | P |
| Thatched Reach (was Weaverbird) | P | P | P | P | P | P | P | P | P | P | P | P |
| Surkina | P | P | P | P | P | P | P | P | P | P | P | P |
| Crooked Causeway (was The Crooked Causeway) | P | P | P | P | P | P | P | P | P | P | P | P |
| Tenmal Pits | P | P | P | P | P | P | P | P | P | P | P | P |
| Ranor Landing (was Ranvos Landing) | P | P | P | P | P | P | P | P | P | P | P | P |
| Turtle Gate (was The Smallest Gate) | P | P | P | P | P | P | P | P | P | P | P | P |
| Tall Sedge (was Sedge-Kal Camp) | P | P | P | P | P | P | P | P | P | P | P | P |
| Tenmal | P | P | P | P | P | P | P | P | P | P | P | P |

## The checks

| Check | Result |
|---|---|
| `region_rewrite check` and `apply` | 9 of 9 written, 0 faults |
| `place_record check` | 9 read, 0 faults. The limits of the sections were measured apart, since the check skips them where `main` has the old form |
| `prose_lint` | 0 hard hits, 9 fields with warnings (semicolons in lists, a letter that a quest needs) |
| `place_names check` | 9 read, 0 faults |
| `discovery check` | 9 read, 0 faults |
| `place_designs check` | 0 faults, with the outlines of `made` put in the place of the old design rows |

They were run in a throwaway clone.
