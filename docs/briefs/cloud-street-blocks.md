# Cloud brief: the street blocks read a place's walking mesh from a small file

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-street-blocks-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/street-blocks and open one pull request into main.

## Item
`tools.kits.economy.blocks` (2.1 hours of this machine a day) reads only the kit's models, the place files and ONE plugin, for the walking mesh, in `ways()`. `tools/cloud_data/walk/<place>.npz` holds exactly what `ways` returns: `V` (float32, game units), `T` (triangles), `ends` (where each mesh's triangles end), `built` (when its plugin was built). Make `ways` give the same list of arrays from it (divide by UNITS).
The machine's own source is always read first, and the small file only where that source is absent, so nothing changes on the build machine. When the small file is read, one line on stderr says so, with the file. Where neither is there, the command stops with a plain sentence that says which file is missing: never an empty pass.
`--navmesh` still wins over both. The line printed says `built`, so a session knows how old the walk is. Places held: Gideon, Giovesse, South Watch (imperial-ruin-m25-m85), Tsonac, Thorn, the fort, outpost-m11-m63, outpost-m6-m66. A place without a file is written on the build machine by `python -m tools.cloud_inputs walk <place>`.
Then run `python -m tools.kits.economy.blocks giovesse` whole and put its time and its last lines in the decisions file. If anything else of this machine is asked for, write which.

## Files you own
tools/kits/economy/blocks.py, tools/tests/test_kit_blocks.py, docs/briefs/cloud-street-blocks-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
The unit test shows `ways` from a made-up file equals the arrays it was made from. The command runs in your clone for one place whose kit models are on an export branch.
