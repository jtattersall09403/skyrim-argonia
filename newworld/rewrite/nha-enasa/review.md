# Nha-Enasa and Arnesian Jungle: the last reading

2026-12-24. The reader was a subagent with none of the writer's reasons. It read the records whole against the eleven questions of
[places-of-wonder](../../../docs/design/places-of-wonder.md), the writing rules, their own ties and the quests, and opened every source.

| Reading | Of | Passed |
|---|---|---|
| Ideas, three readings by one reader | 16 | 9, then 14, then 16 |
| Records in the older form, by a second reader | 16 | 0: 11 with faults of fact, 5 of prose only |
| Records in the form of place-record.md, three readings by a third reader | 16 | 2, then 13, then 16 |
| Finished records, `main` merged again, three readings by a fourth reader in a second session | 16 | 0, then 12, then 16 |

The table is the fourth reader's last verdict. After it one sentence was changed in the reader's own words: the Captain's Ring at Ship
Cairn. What the reading changed, and what was not taken from it, is at the end of [decisions.md](decisions.md).

| Place | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Snakeskin Hollow (`outpost-12-m63`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Canebrake Waystation (`imperial-ruin-m19-m82`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Ship Cairn (`kothringi-ruin-m19-m79`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Shellcutters' Landing (`outpost-m18-m84`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Hide Masts (`outpost-m20-m77`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Xal-Jum (`outpost-m23-m80`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Guxal (`guxal`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Cutbank Camp (`logging-camp-25-m63`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Thornway Watch (`outpost-23-m64`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Ovezza (`ovezza`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Tselan (`tselan`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Armanias (`armanias`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Boatbuilders' Slip (`kothringi-ruin-m17-m86`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Quarry of Faces (`kothringi-ruin-m21-m84`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Long Blind (`tribal-camp-m16-m82`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |
| Knocking Gate (`tribal-camp-m22-m83`) | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | PASS |

Question 6: one place needs magic, Knocking Gate, whose spirits the README allows.

## The checks, on `main` as it stood at the last merge

| Check | Result |
|---|---|
| `region_rewrite check nha-enasa` | 16 of 16 written, 0 faults |
| `place_record check --base origin/main` | 16 read, 0 faults |
| `prose_lint --base origin/main` | 0 hard hits, 6 warnings |
| `place_names check --base origin/main` | 16 read, 0 faults |
| `discovery check --base origin/main` | 0 faults, but it still reads the old design tables beside the new records |
| `place_designs check` | every outline its own, run with these places' outlines put into a copy of the shared table. Six shape words are not in its list yet: drop, plume, prow, bowl, slope, gate |

## Left to others

- **The portcullis at Canebrake Waystation.** Shadowscales 8 drops it on the bandit leader and no block does that. It is listed as owed.
- **Ovezza and Bala Karag** both have black Velothi arches going out into water. The region pages tell both to stay.
- **Ship Cairn and Boatbuilders' Slip** pass rule 8, but both are a Kothringi ship in a hill in one region, as their review rows ask.
- **The old names** elsewhere are moved by `names.json`, among them "Sarth-Hul Station" in MN19.
