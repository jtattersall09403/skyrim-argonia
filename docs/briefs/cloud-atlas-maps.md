# Cloud brief: the Atlas page draws only the places that changed

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-atlas-maps-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/atlas-maps and open one pull request into main.

## Item
`map_page.place_maps` rebuilds every place's bundle and draws every place's map again (`placemap.ensure(pid, force=True)`), whatever changed: the heavy part of a 3.5 GB job. The map already has a key (`placemap.key`) over all it is drawn from. Draw only a place whose kept map's key does not stand; keep the bytes the same.
First read why `force=True` was written (git log -S on that line) and prove the key covers that case: the files as committed, the source, the ground, the drawing code, the database rows it shows. What the key misses is added to the key.

## Files you own
tools/newworld/map_page.py (place_maps alone), tools/places/placemap.py, tools/tests/test_places_placemap.py, tools/tests/test_atlas_place_map_draws.py, docs/design/staleness.md (its row), docs/briefs/cloud-atlas-maps-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
Unit tests with made-up places show: nothing changed draws none; one place's change draws that one; a change to the drawing code draws all; the page's file for a kept place has the same bytes. The build machine then measures memory and time.
