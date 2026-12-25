# Gideon: what a cloud session can finish (branch `cloud/gideon`)

Made from origin/main. Push early and often to the branch named above; I (the people-and-talk role, agent aa9cd845ff0727ab7) merge it into my worktree and run the local checks. Decide from the files, write the reason in the row's `why`, never wait for me.
Read first, whole: CLAUDE.md; docs/rulings-for-current-work.md (people, stock, records); .claude/skills/place-stock/SKILL.md; docs/design/consistency.md; the place's STATE.md, design.md and its newworld/sources/people file. Opus 5.6, medium. Use your own reader subagent.
Run python as `PYTHONPATH=$PWD python3 -m ...`. Measured on a clone with no game files and no build: `tools.places.services_match`, `tools.places.stock.rules`, `tools.places.serves <place> --owed` and `tools.places promises <place> --check` all run there. `stock.rules` reads two things (useful, food) from game files, so it shows breaks of those two kinds that are not there on this machine: note its count before your first change and never raise it; any other kind of break is yours.
Never commit a game or mod file. Only items whose form id already stands in newworld/sources/stock/** or in the skill's own lists: you cannot look a new one up.

## Not yours
people.jsonl, place.json, spaces/**, promises.jsonl, formids.json, kit_*.json, land/paint/clear.jsonl, docs/place-progress/**, tools/**, .claude/**, newworld/sources/people/** (say in the last commit message what you find wrong there).

## Yours
newworld/sources/stock/places/gideon.json (but the rows of a room only as they stand: the furnishing owner adds rows for rooms it lays, so change rows in place, keep their order, never reformat the file), newworld/places/gideon/STATE.md, docs/briefs/cloud-gideon-spares.jsonl (new).

## Items
1. **Containers that hold nothing.** 93 of 247 container rows had no items and no gold when counted (24 outdoors, 9 in CouncilSeat, the rest one to four a room); count them again first. For each, its `why` says what the furnisher meant ("a pie cut in six, cups", "a horn, a braid of horse hair, a shell"). Put in what that person would keep there, by their identity, trade and wealth band, at the row's own tier and security; a thing that is empty by its own words (water, an empty barrel) stays with no items, its `why` saying so. Nothing random, nothing levelled, no two rooms alike. Done: every row holds something or says why not.
2. **Keys.** Six locked containers have no `key`. Give one to the named keeper where the record or the people source has a keeper; a lock nobody keeps stays keyless and its `why` says so. Done: all six settled.
3. **Spare keys.** Choose the few locked things and rooms whose spare a player would enjoy finding, five to eight in the city, each hidden where its keeper would hide it. The rows themselves are in spaces/**, mine, so write each as a line of docs/briefs/cloud-gideon-spares.jsonl: {"space","ref" of the container it lies in, "spare_key": {"space","ref"} or {"room"}, "why"}. A spare needs its lock to have a key (item 2). Read the ones already in spaces/*/refs.jsonl (`spare_key`) first and do not repeat them.
4. **The one shop store of the fifth security level**: STATE.md says one is owed. Five rows are S5 today; say which is the shop's, or make the best shop's store so by the skill.
5. **STATE.md levelled**: it says 55 people, p006 and p008 open and idle markers owed as a list of old work. Rewrite it whole as it stands now (74 people, 22 guards; promises pass), short, as current truth, from the files.

## Mine, needing this machine
The build, the draft check, idle markers and point sounds, `stock.fill --placed`, the relic dealer's spot (F010), lights F021 and F026, the small life. Lodge6's chest is the furnishing owner's.
