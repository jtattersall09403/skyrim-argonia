# Cloud brief: the world's database builds in a clone

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-build-db-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/build-db and open one pull request into main.

## Item
`tools.newworld.build_db` (0.7 hours a day) needs nine small files of `out/newworld`: they are in `tools/cloud_data/map/` with the same names and folders. Make build_db, and the modules it calls that read `frame.OUT` (water_db among them: follow the reads by running it), find them there.
The machine's own source is always read first, and the small file only where that source is absent, so nothing changes on the build machine. When the small file is read, one line on stderr says so, with the file. Where neither is there, the command stops with a plain sentence that says which file is missing: never an empty pass.
Put the choice in one function beside `frame.OUT` (`frame.made(name)`), used by every reader, never a copy of the test in each.

## Files you own
tools/newworld/build_db.py, tools/newworld/water_db.py, tools/newworld/frame.py, tools/tests/test_build_db_whole.py, tools/tests/test_build_db_water.py, docs/briefs/cloud-build-db-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
In your clone `python -m tools.newworld.build_db` exits 0 and `git diff --stat story newworld/story` shows no table changed against main. A difference is a finding: write which file and which row, and do not commit the changed table.
