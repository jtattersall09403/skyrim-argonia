# Kept check rows: what was decided, and why

The brief is [cloud-kept-rows](cloud-kept-rows.md); the code is `tools/places/draft/rowcache.py`, its tests
`tools/tests/test_rowcache_code.py`.

1. **A function is found again by its qualified name; its first line only proves the file is still the one that was
   loaded.** A line number in the stamp would make a row again for a comment above the function. Two functions of one
   name in a file (a property and its setter) are stamped together, since nothing but their place tells them apart.
   Where no function of that name stands on that line, the file moved under the process and counts whole.
2. **A docstring counts as a comment does**, as `tools/newworld/codekey.py` has it for a stage's key, except in a file
   that reads one (`__doc__`): there docstrings count.
3. **A default value or a decorator counts with its own function**, not with the file, so one on a function that did not
   run keeps the row. A decorator that may note its function in a table as the file loads also counts with the file.
4. **What ran before the row counts when the row leans on it.** The whole-file stamp covered these by accident, so
   leaving them out would have kept wrong rows: a function called as the file loads; a function behind a cache
   decorator; the function that fills a table, a global or an object's attribute which a function that ran reads, with
   all it names. They are found in the syntax, since they do not start again inside the row. A function that has never
   run in the process stands behind nothing: Python 3.13 rewrites a function's first instruction when it first runs, and
   the cache tries this on two functions of its own before it relies on it (where it fails, every function may have
   run). Without this, the draft check's rows stood on 162 functions of `build.py` they never ran; with it, on one.
5. **A constant of another file of ours counts when a function that ran names it.** The whole-file stamp missed this: a
   file of constants has no function to run. The brief says a changed constant must count.
6. **A row stands on the kept rows used inside it.** Before, the outer row saw the inner one's reads only when they
   happened to be hashed for the first time in it, and never its code.
7. **A forked worker tells its parent which functions it ran**, through a file both hold open (the carried walking mesh
   forks). Without this an edit to a worker would keep the row. A row that starts another Python (a subprocess, a
   spawned worker, `os.system`) counts whole every file of ours that ran.
8. **Loading a module of ours inside a row is no reading of its file, nor of its folder.** Otherwise the first run after
   an edit, which reads the source, would stamp the file whole again. A file opened as data still counts whole.
9. **`.git`, `heavy_lock.py` and `outlink.py` are left out**, each with its reason beside `LOCKS`. So is the copy of
   heavy_lock under `~/.argonia/lib`, which is the same program.
10. **The cache's own code is each entry's version.** An entry with another version, or none, is stale: the rows kept
    before this change are made again once. An edit of `rowcache.py` still makes every row again, as it did before.
11. **The small name resolver is written here, not taken from `codekey.py`.** Importing that file would bring in the
    package's guard for numpy and scipy, and would need a new line in `tools/newworld/rebuild.py`, which is not this
    lane's file.
12. **An unchanged file is never taken apart.** Each entry also holds the content hash of every file its functions are
    in, and a file that still has it stands with all its parts; only a changed file is parsed, once a process.

13. **An independent reader judged the code by scripts of its own** and proved fourteen kept rows that should have been
    made again, one crash and one row made again needlessly. All but one are cured, each with its test, and its scripts
    were run again on the cured code. The one left is the first line below.

## What it does not see

- A helper that made a value before the row, where the row's function only captures the value. The value belongs in the
  `args` of `cached`, which are hashed by content: then a helper that makes the same value keeps the row, as it should.
  The callers were read (rooms, exterior and group walking meshes, collision, the draft check, doors, the gear list and
  the item sources): each passes what it captures, or makes it from what it passes.
- A function reached only by a name made at run time (`getattr` with a built string) and answered from a store filled
  before the row. One that starts in the row is seen however it is reached.
- What a forked worker reads from disk. This was so before; only its code is told to the parent now.

## At the merge, on the build machine (2026-12-25)

- Python 3.12, which runs the place tools there, does not show in its bytecode whether a function ever ran, so every
  function a filler names counted: 5,116 of them for one place's collision, and an edit of a function nothing had run made
  it all again. `tools/places/started.py` now watches what starts from the first import of the place tools. The same
  row stands on 37 functions, the outdoor walking mesh on 461.
- The outdoor walking mesh's kept result no longer holds the name of the output folder, nor what lies in the generator's own folder (`cached(..., work=)`).
- outpost-m13-m65 planned with a store of its own: 56.0 s the first time, 15.5 s again, 14.9 s after an edit of an
  unrelated function of build.py (98 s before the watch was added), and no kept row differed from a fresh one with
  ARGONIA_ROWCACHE_VERIFY=1.
- Left: a row that builds the list of loose model files stands on every folder of it, so a kit piece written while other
  lanes run makes such a row again. Seen once in this trial (`argonia-joined`).
