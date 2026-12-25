# Tsonac: what a cloud session can finish (branch `cloud/tsonac`)

Made from origin/main. Push early and often to the branch named above; I (the people-and-talk role, agent aa9cd845ff0727ab7) merge it into my worktree and run the local checks. Decide from the files, write the reason in the row's `why`, never wait for me.
Read first, whole: CLAUDE.md; docs/rulings-for-current-work.md (people, stock, records); .claude/skills/place-stock/SKILL.md; docs/design/consistency.md; the place's STATE.md, design.md and its newworld/sources/people file. Opus 5.6, medium. Use your own reader subagent.
Run python as `PYTHONPATH=$PWD python3 -m ...`. Measured on a clone with no game files and no build: `tools.places.services_match`, `tools.places.stock.rules`, `tools.places.serves <place> --owed` and `tools.places promises <place> --check` all run there. `stock.rules` reads two things (useful, food) from game files, so it shows breaks of those two kinds that are not there on this machine: note its count before your first change and never raise it; any other kind of break is yours.
Never commit a game or mod file. Only items whose form id already stands in newworld/sources/stock/** or in the skill's own lists: you cannot look a new one up.

## Not yours
people.jsonl, place.json, spaces/**, promises.jsonl, formids.json, kit_*.json, land/paint/clear.jsonl, docs/place-progress/**, tools/**, .claude/**, newworld/sources/people/** (say in the last commit message what you find wrong there).

## Yours
newworld/sources/stock/places/tsonac.json (change rows in place, keep their order, never reformat the file), newworld/places/tsonac/STATE.md, docs/briefs/cloud-tsonac-spares.jsonl (new).

## Items
1. **Keys.** 26 locked containers have no `key`, and one has. By place-stock a lock whose keeper the record or the people source names gets its key: give each to its named keeper, named for the container, or say in its `why` that nobody keeps it. The caravan's money and the households' chests all have keepers. Done: all 26 settled.
2. **Containers that hold nothing.** 21 of 88 rows (10 outdoors, 6 in the Xanmeer, 3 in MasonWest, one each in TreeMindersHall and ListeningRoom). Fill each from its `why`, by whose it is and their wealth, at the row's own tier; a thing empty by its own words (water, lime) stays so and says so. A locked chest never stands empty (the pupil's in TreeMindersHall). Native goods first. Done: every row holds something or says why not.
3. **Spare keys.** Three or four, hidden where the keeper would hide them. Write each as a line of docs/briefs/cloud-tsonac-spares.jsonl: {"space","ref" of the container it lies in, "spare_key": {"space","ref"} or {"room"}, "why"}; I put them on the refs.
4. **STATE.md levelled**: it says 48 people and 79 of 82 promises. Rewrite it whole as it stands (57 people, 12 guards; promises pass; p18 the quest's), short, from the files.

## Mine, needing this machine
The build, the draft check, idle markers and point sounds, the lights, the one built check that waits on the world file's music, one bedroll of R30.
