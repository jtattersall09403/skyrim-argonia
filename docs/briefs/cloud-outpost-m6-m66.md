# The six small places: one cloud session (branch `cloud/outpost-m6-m66`)

Hist-Deek Fen `outpost-m6-m66`, Risen Lotus `outpost-m11-m63`, Castle Giovesse `giovesse`, Urvyn Farm `farm-m6-m64`, Gideon South Watch `imperial-ruin-m25-m85`, Calvian Waystation `imperial-ruin-m7-m61`. Nearly all that is left at them needs the build, so they are one short session together, not six.

Made from origin/main. Push early and often to the branch named above; I (the people-and-talk role, agent aa9cd845ff0727ab7) merge it into my worktree and run the local checks. Decide from the files, write the reason in the row's `why`, never wait for me.
Read first, whole: CLAUDE.md; docs/rulings-for-current-work.md (people, stock, records); .claude/skills/place-stock/SKILL.md; docs/design/consistency.md; the place's STATE.md, design.md and its newworld/sources/people file. Opus 5.6, medium. Use your own reader subagent.
Run python as `PYTHONPATH=$PWD python3 -m ...`. Measured on a clone with no game files and no build: `tools.places.services_match`, `tools.places.stock.rules`, `tools.places.serves <place> --owed` and `tools.places promises <place> --check` all run there. `stock.rules` reads two things (useful, food) from game files, so it shows breaks of those two kinds that are not there on this machine: note its count before your first change and never raise it; any other kind of break is yours.
Never commit a game or mod file. Only items whose form id already stands in newworld/sources/stock/** or in the skill's own lists: you cannot look a new one up.

## Not yours
people.jsonl, place.json, spaces/**, promises.jsonl, formids.json, kit_*.json, land/paint/clear.jsonl, docs/place-progress/**, tools/**, .claude/**, newworld/sources/people/** (say in the last commit message what you find wrong there).

## Yours
newworld/sources/stock/places/{farm-m6-m64,giovesse,imperial-ruin-m25-m85}.json (rows in place, order kept); the notes of Hist-Deek Fen's record alone in newworld/sources/research/places/northwest.json; STATE.md of the six. Calvian's stock file is mine: I have changes to it that are not on main.

## Items
1. **Hist-Deek Fen's record** has no `idea`, `conflict` or `arrival` note (`python3 -m tools.places.character outpost-m6-m66`, 3 faults; run it first and tell me if it needs game files). Write the three from what is built and already told: design.md, promises.jsonl, the people and their lines, the lore they cite. Skill place-research and text-review's writing rules. No new fact, tie, person or promise. Done: 0 faults, and `promises outpost-m6-m66 --check` passes as before.
2. **Containers that hold nothing**: Giovesse 4 (an outdoor barrel, three urns in the Gaol), South Watch 2 (outdoors), Urvyn Farm 4 (end tables and a satchel). Each gets what its `why` and its people warrant, or a `why` that says plainly it is empty and the reason. Risen Lotus's home chest is empty on purpose, the player's own.
3. **Urvyn Farm's food seller**: read her list against the record's give and the skill's rule that most of a list is of use to the player; correct it or write in your last commit message that it stands and why.
4. **STATE.md of the six** levelled: short, as they stand, from the files. No history.

## Mine, needing this machine
Every build and draft check, idle markers, point sounds, Nur-daro's day (changed already), the farm's talk in the scenes game file, the lights.
