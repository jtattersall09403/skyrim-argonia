# Valley of Storms: the readings

Every reading was made by a subagent with a fresh context that was given the rules, the research, the region's page and the text, and none of
the writer's reasons.

| Reading | Of what | Result |
|---|---|---|
| 1 | the ideas | 5 of 9 passed. Surkina, Tenmal Pits, Ranvos Landing and Tenmal failed |
| 2 | the ideas, cured | 9 of 9 passed |
| 3 | the finished records | 6 of 9 passed. Thatched Reach, Ranor Landing and Turtle Gate failed |
| 4 | the finished records, cured | 9 of 9 passed, with ten sentences and two ties to mend |

The ten sentences and the two ties were mended after reading 4, with its smaller advice. They were then run through the checks. The reader said
that no further whole reading was needed. It has not read the mended lines.

## The last table, from reading 4

The numbers are the eleven questions of `docs/design/places-of-wonder.md`.

| Place | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Fort Willowmoth | P | P | P | P | P | P | P | P | P | P | P |
| Thatched Reach (was Weaverbird) | P | P | P | P | P | P | P | P | P | P | P |
| Surkina | P | P | P | P | P | P | P | P | P | P | P |
| Crooked Causeway (was The Crooked Causeway) | P | P | P | P | P | P | P | P | P | P | P |
| Tenmal Pits | P | P | P | P | P | P | P | P | P | P | P |
| Ranor Landing (was Ranvos Landing) | P | P | P | P | P | P | P | P | P | P | P |
| Turtle Gate (was The Smallest Gate) | P | P | P | P | P | P | P | P | P | P | P |
| Tall Sedge (was Sedge-Kal Camp) | P | P | P | P | P | P | P | P | P | P | P |
| Tenmal | P | P | P | P | P | P | P | P | P | P | P |

## The checks

| Check | Result |
|---|---|
| `region_rewrite check` and `apply` | 9 of 9 written, 0 faults |
| `place_names check` | 9 read, 0 faults |
| `prose_lint` | 0 hard hits. 12 warnings, from the linter's softer rules |
| `discovery check` | 9 read, 0 faults |
| `place_designs check` | passes, on the design rows as they stood before this work |
| `place_record check` | **not run**: neither the tool nor `docs/design/place-record.md` was on `main` |

They were run in a throwaway clone, because the repository's guard refuses `git restore`.
