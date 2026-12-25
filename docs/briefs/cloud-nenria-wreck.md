# Cloud brief: Nenria and the wreck of the Pale Harvest, everything that is not building

## Read first, whole, and obey
CLAUDE.md; docs/design/consistency.md; docs/rulings-for-current-work.md; .claude/skills/README.md and the skill that owns each item (place-system routes them). The owner, #131, 2026-12-25: "the 90% quality bar always applied only to the building (interiors and exteriors) and dressing and furnishing. Quests and people and dialogue and services and stocking and navmesh etc etc as usual just need to be delivered to my specifications with no known gaps or issues." Scope (owner, chat, 2026-12-25): "Your responsibility is to deliver up to the end of main quest 7 (the one that goes to the pale harvest), not the whole game!" Nothing for main quests 8 to 19.
You have no game files, no build, no studio, no play machine: never run a placing run, a build or a world step. Decide from the files, write each decision with its reason in your decisions file, carry on; never wait.

## Items
1. Nenria (place id nenria): promise a8 is open (no body for the dead looter). Close it: where the body would need placing by a build, the record sentence gives way (consistency.md: cosmetic prose first), said everywhere it is said.
2. Nenria: state whether a quest stands here (read newworld/story/quests and the place record); write it in STATE.md.
3. Nenria and the wreck (shipwreck-33-m67): for each item of "everything else" under 100 (python3 tooling/place_progress.py show <place>), close its gap where text or data closes it, or write in STATE.md that it waits on the build and exactly what the local agent must run. State each figure with python3 tooling/place_progress.py set, with its evidence.
4. Stock: bring both places' stock to no known gap by the skill place-stock.

## Files you own
newworld/places/nenria/{promises.jsonl,foes.jsonl,STATE.md}, newworld/places/shipwreck-33-m67/STATE.md, newworld/sources/stock/places/{nenria,shipwreck-33-m67}.json, Nenria's record under newworld/sources/research/places/, docs/place-progress/{nenria,shipwreck-33-m67}.json.
Not yours: spaces/**, place.json, land, paint, clear rows, formids, copyids, kit files, tools.

## Checks
python3 -m tools.places promises <place> --check; python3 -m tools.places.stock.rules <place>.

## Done means
a8 closed; quest presence stated; every figure under 100 has its gap closed or written as waiting on the build with the command.
