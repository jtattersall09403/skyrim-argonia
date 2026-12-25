# Cloud brief: quest forms are gated in a clone

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-quest-ids-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/quest-ids and open one pull request into main.

## Item
`tools.questform gate` and `compile --world` stop in a clone, as `baseindex.new_world()` reads the game's plugins. `tools/cloud_data/ids.jsonl` holds the type, editor id and name of the 2,302 records our own files name now. Make `new_world()` give that table where the load order is absent.
The machine's own source is always read first, and the small file only where that source is absent, so nothing changes on the build machine. When the small file is read, one line on stderr says so, with the file. Where neither is there, the command stops with a plain sentence that says which file is missing: never an empty pass.
A key that is not in the table cannot be judged there: `form_faults` says "not in the kept table: judged on the build machine" for it as a row of its own kind that does not count as a fault and is counted in the last line. It never says the key is in no plugin, which only the load order knows. Our own plugins' keys (ArgoniaNWPlaces.esp, ArgoniaNewWorld.esm) that a step needs are the same: said, never guessed.
Then run `pytest tools/tests -k quest` in your clone. 17 tests failed there for want of the records (the list is in ~/.argonia/state/cloud-movable-jobs.md of the build machine; you will see them yourself). Write which pass now, and for each that does not, the file it asks for.

## Files you own
tools/questform/baseindex.py, tools/questform/__main__.py, tools/tests/test_baseindex_places_dir.py, tools/tests/test_baseindex_table.py (new), docs/briefs/cloud-quest-ids-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
Unit tests show: a key in the table is judged; one that is not is said, not failed; with a load order present the table is never opened. `questform gate` runs over every form in your clone and its last line counts what was left to the build machine.
