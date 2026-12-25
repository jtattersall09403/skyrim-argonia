# Cloud brief: a kept check result stands until the code it ran changes

## Read first, whole, and obey
CLAUDE.md; docs/rulings-for-current-work.md; docs/design/staleness.md; docs/design/what-your-change-is-tested-on.md; the module docstring of tools/cloud_inputs.py. The owner, chat, 2026-12-25: "check what is currently running on the build machine and move to cloud sessions anything that can be. That is the standing rule going forward as well, so things don't queue for the build machine unless they absolutely have to". The owner, #131, 2026-12-19: "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible".
You have no game files, no build, no studio, no play machine. Decide from the files, write each decision with its reason in docs/briefs/cloud-kept-rows-decisions.md, carry on; never wait. Change no other file than those you own. Work on the branch cloud/kept-rows and open one pull request into main.

## Item
`tools/places/draft/rowcache.py` keeps each row of the draft check and the build (rooms' walking meshes, places' rows, doors) by a hash of every file read, and of the WHOLE source file of every function that ran. So any edit of tools/places/build.py makes every room's mesh of every place again. Measured on this machine's kept rows: of 2,823 room meshes made again in two days, 1,974 (70 in 100) came out the same; build.py was the one thing changed for 160 of them, own_bases.py for 34. smithing-gear was made 15 times, the same each time, for a change of `.git` or of heavy_lock.py.
Stamp code by what ran: for each function that ran, the hash of its own source (`co_qualname` and its first line, read through `ast`, so a comment or a move down the file changes nothing), and for each file, the hash of its module-level statements outside function bodies, as a changed constant must still count. Functions nested in a function count with their outer one. Decorators and default values count.
Then: `.git`, and tools/places/heavy_lock.py and tools/places/outlink.py, are how the machine runs, never what a result is; leave them out, each with its reason, as LOCKS is.
Where the interpreter cannot say (no sys.monitoring, source unreadable, a function made by exec), fall back to the whole file, never to nothing. The old kept rows must be read as stale once, not misread.

## Files you own
tools/places/draft/rowcache.py, its tests in tools/tests (test_*rowcache*), docs/design/staleness.md (its row), docs/briefs/cloud-kept-rows-decisions.md.

## Checks
pytest on the test files above; make land GATE_BASE=origin/main.

## Done means
Unit tests with a made-up module: an edit of a function that did not run keeps the row; of one that ran makes it again; of a constant makes it again; a comment keeps it; a called helper in another file counts; a default value counts. The build machine then checks kept against fresh with ARGONIA_ROWCACHE_VERIFY=1.
