# Cloud brief: stock is judged in a clone

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-stock-goods-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/stock-goods and open one pull request into main.

## Item
The stock rules give a FALSE red in a clone, as `draft.io.catalogue_bases` finds no asset catalogue. `tools/cloud_data/goods.jsonl` holds what they read of it for every base our stock lists and places name. On the build machine all 450 rule runs over the places gave the same findings from this table as from the catalogue. Make `catalogue_bases` read the table where the catalogue is absent.
The machine's own source is always read first, and the small file only where that source is absent, so nothing changes on the build machine. When the small file is read, one line on stderr says so, with the file. Where neither is there, the command stops with a plain sentence that says which file is missing: never an empty pass.
A base in neither is a row of its own ("not in the kept table: judged on the build machine"), never "of no use". The table is for the stock rules: another reader of `catalogue_bases` that needs a field it does not hold (model, bounds) must still stop for want of the catalogue, so the table is given only where the stock rules ask.

## Files you own
tools/places/draft/io.py (catalogue_bases alone), tools/places/stock/rules.py, tools/places/stock/useful.py, tools/tests/test_stock_rules.py, docs/briefs/cloud-stock-goods-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
In your clone `python -m tools.places.stock.rules` over every place gives the findings main has (put its last lines in the decisions file); unit tests for the three cases: catalogue there, table alone, base in neither.
