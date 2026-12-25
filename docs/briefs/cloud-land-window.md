# Cloud brief: the kit ground tools read one place's window of the land

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-land-window-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/land-window and open one pull request into main.

## Item
`kit_land.ground`, `kit_land.water` and `kit_banks.ground` open the whole province's land (`world.Land`, 424 MB) for one place. `tools/cloud_data/land/<place>.npz` holds the same heights for the cells round each place: `steps` (int16, row 0 north), `cell` (x0, y0, x1, y1, both ends in), `water`, `step`; height = steps x step, laid out as `Land.heights`. Make the three functions read it.
The machine's own source is always read first, and the small file only where that source is absent, so nothing changes on the build machine. When the small file is read, one line on stderr says so, with the file. Where neither is there, the command stops with a plain sentence that says which file is missing: never an empty pass.
A vertex asked for outside the window stops the command, never a wrong height. With several places named, use the window of the first that covers them all, else stop.

## Files you own
tools/places/kit_land.py, tools/places/kit_banks.py, tools/tests/test_kit_land_window.py (new), tools/tests/test_kit_banks.py, docs/briefs/cloud-land-window-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
A unit test makes a small made-up land and its window and shows both give the same height at every vertex, the four edges among them. In your clone, with the kit repository's `export/<place>` branch beside it (Ysan or Thorn), `python -m tools.places.kit_land <place>` and `kit_banks <place>` run to their end. The build machine then compares the output on Castle Giovesse, byte for byte.
