# Main quests 8 to 19: what waits on the places

**Not current work.** The work in hand ends with main quest 7 (owner, chat, 2026-12-25: "Your responsibility is to deliver up to the end of main quest 7 (the one that goes to the pale harvest), not the whole game!"). Nothing on this page is begun until he asks; it stays for when he does.

The records, reviews, paper runs and lines of quests 8 to 19 are done (`newworld/story/quests/main/mn08.yaml` to `mn19.yaml`). Their game files
wait on the places below. What each place must have, as a player would see it, is in one table: "What each quest needs of its places" in
[main-plot](../../story/design/quests/lines/main-plot.md); the place studio and the place's brief show each place its rows. Each spot's own
words are the `anchor.need` of its row in the quest's record.

| Place | Id | Quests | Things to set |
|---|---|---|---|
| Toklea | `toklea` | 8 | 5 |
| Zul-Etha, the drowned street | `abandoned-village-m4-m109` | 8 | 7 |
| Eurydike | `kothringi-ruin-m25-m80` | 9 (8 sends the player there) | 13 |
| Vicrium | `vicrium` | 10 | 15 |
| Arorha, the boat to the isle | `arorha` | 11 | 1 |
| The beach below Hollow Tide Camp on Skeith Isle | `outlaw-camp-36-m80` | 11 | 1 |
| The Grey Tooth and its cave | `peak-39-m79` | 11 | 6 |
| The Stormwidow | `shipwreck-36-m82` | 11 | 9 |
| Noota Nara | `noota-nara` | 12, 16 | 4 |
| Fort Chalkmoth | `fort-chalkmoth` | 12, 19 | 21 |
| Lilmoth, the quay | `lilmoth` | 13 | 1 |
| Bell Station | `bell-station` | 13, 17 | 8 |
| Teku-Sul Spire, the gate, the guardian's hall and the Root | `sunken-ruin-23-m112` | 13, 17, 18, 19 | 70 |
| Blackrose, the quay | `blackrose` | 14 | 1 |
| Blackrose Prison | `blackrose-prison` | 14 (13 sends the player there) | 31 |
| Kyrenos | `kothringi-ruin-m12-m93` | 15 (13) | 10 |
| Orestheia | `orestheia` | 15 (13) | 33 |
| Vorannuhl | `velothi-ruin-23-m73` | 16 (13) | 21 |
| Marzai, Korydon, Sarth-Hul Station and Uluo: their trees living or dead at the ending | `marzai` (the parent marker) | 19 | 1 |

## When a place is made

1. The place's agent sets each spot and binds each door to the place's own (`<place>:door:<key>`), row by row, in the place's `quests.jsonl`.
2. `python3 -m tools.questform compile quest.main.mnNN`: no `not-placed` or `door-new` line left for that place.
3. The directions that end at the place are read again beside what stands there; where they differ,
   the place is made as its signed-off record has it (the owner, 24 December 2026: the main quest's destinations are not reauthored).
   Only for a place that a quest merely passes through do the directions follow the place.
4. Once every place of a quest is set, quest-build from its section 2: the walk, the build, the read-back and the paper run of the built quest.
