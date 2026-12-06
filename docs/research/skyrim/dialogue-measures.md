# How long Skyrim's lines are, measured

Measured from Skyrim.esm, Update.esm, Dawnguard.esm, HearthFires.esm and Dragonborn.esm (41,188 INFOs) by
`ArgoniaPlacesBuild dialogue` (tools/ArgoniaPlaces/Build/Dialogue.cs) and split into kinds by
`.claude/skills/dialogue-write/skyrim_split.py`. The extract holds game text and stays in
`$ARGONIA_PRIVATE/dialogue/skyrim/`, never here. Figures are percentiles 10 / 50 / 90 / 99, then the maximum.

Skyrim shows one response at a time as a subtitle. An INFO is one turn of the speaker: one or more responses.

| Kind | Words per response | Characters per response | Sentences per response | Responses per INFO | Words per INFO |
|---|---|---|---|---|---|
| Greeting (Hello) | 3 / 12 / 19 / 26, max 29 | 17 / 62 / 101 / 137, max 149 | 1 / 2 / 2 / 4 | always 1 | 3 / 12 / 19 / 26 |
| Answer to a player-chosen topic (town talk) | 7 / 17 / 25 / 29, max 33 | 37 / 88 / 131 / 146, max 149 | 1 / 2 / 3 / 5 | 1 / 1 / 3 / 4, max 6 | 7 / 24 / 60 / 88, max 121 |
| Answer to a player-chosen quest line | 6 / 15 / 24 / 29, max 33 | 30 / 82 / 130 / 147, max 151 | 1 / 2 / 3 / 5 | 1 / 1 / 3 / 4, max 8 | 7 / 21 / 51 / 83, max 132 |
| Quest line said unprompted | 5 / 13 / 23 / 28 | 26 / 67 / 121 / 145 | 1 / 2 / 3 / 5 | 1 / 1 / 2 / 4 | 5 / 13 / 31 / 71 |
| Service (trade, training, rooms, followers) | 3 / 12 / 23 / 28 | 14 / 63 / 119 / 142 | 1 / 2 / 3 / 4 | 1 / 1 / 2 / 3 | 2 / 11 / 42 / 68 |
| Directions-like answer | 8 / 17 / 24 / 29 | 44 / 90 / 126 / 145 | 1 / 2 / 3 / 5 | 1 / 2 / 3 / 5 | 12 / 27 / 53 / 83 |
| Rumour | 13 / 20 / 24 / 26 | 76 / 114 / 142 / 148 | 1 / 2 / 3 / 4 | 1 / 1 / 1 / 2 | 14 / 20 / 26 / 40 |
| Scene line | 4 / 11 / 21 / 27 | 20 / 58 / 113 / 143 | 1 / 2 / 3 / 5 | 1 / 1 / 1 / 2 | 4 / 11 / 23 / 40 |
| Bark (idle, combat, detection) | 2 / 9 / 19 / 27 | 13 / 46 / 101 / 140 | 1 / 1 / 2 / 4 | 1 / 1 / 1 / 2 | 2 / 9 / 19 / 36 |

- No response passes 158 characters; 99% stay under 150. A long answer is cut into more responses, not longer ones.
- Of 8,360 responses that are followed by another in the same INFO, 8,347 (99.8%) end at a sentence end.
- Greetings: of 561 named townspeople (unique, in a Town faction), 528 have no Hello of their own; they greet
  from their voice type's pool (median 3 Hellos available, 90th percentile 8). Of 1,239 named people, 86 have Hellos
  of their own (median 5, max 15). Of 457 Hellos naming a speaker, 128 are gated on a quest's state. Time of day
  gates 22 of 649 Hellos (GameHour); relationship rank 19.

## Characters per response, all kinds together, and how ours are cut

Over all 44,470 responses of the five files: 64 characters at the median, 95 at the 75th percentile, 120 at the
90th, 132 at the 95th, 145 at the 99th, 149 at the 99.9th, 158 the longest. 5,559 of 36,110 INFOs hold more than one
response. The builder cuts a line into responses the same way (tools/ArgoniaPlugin/QuestForm.cs, `Pieces`): whole
sentences packed while a response stays within 120 characters (`Pack`, Skyrim's 90th percentile), never cut inside a
sentence; one sentence alone may run to 150 (`SentenceMax`, Skyrim's 99th percentile rounded up), and the prose
linter's B30 warns on any longer sentence, which the writer splits. The selftest (`questform --selftest`, "pieces")
holds the rule.
