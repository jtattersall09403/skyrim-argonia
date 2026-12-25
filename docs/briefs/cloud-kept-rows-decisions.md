# Kept check rows: what was decided, and why

The brief is [cloud-kept-rows](cloud-kept-rows.md); the code is `tools/places/draft/rowcache.py`, its tests
`tools/tests/test_rowcache_code.py`.

1. **A function is found again by its qualified name; its first line only proves the file is still the one that was
   loaded.** A line number in the stamp would make a row again for a comment above the function. Two functions of one
   name in a file (a property and its setter) are stamped together, since nothing but their place tells them apart.
   Where no function of that name stands on that line, the file moved under the process and counts whole.
2. **A docstring counts as a comment does.** No row's result is read from one, and `tools/newworld/codekey.py` leaves
   them out of a stage's key already.
3. **A default value or a decorator counts with its own function**, not with the file, so one on a function that did not
   run keeps the row. A decorator that may note its function in a table as the file loads also counts with the file.
4. **What ran before the row counts when the row leans on it.** The whole-file stamp covered these by accident, so
   leaving them out would have kept wrong rows: a function called as the file loads; a function behind a cache
   decorator; the function that fills a table or a global which a function that ran reads, with all it reaches. They
   are found in the syntax, since they do not start again inside the row.
5. **A constant of another file of ours counts when a function that ran names it.** The whole-file stamp missed this: a
   file of constants has no function to run. The brief says a changed constant must count.
6. **A row stands on the kept rows used inside it.** Before, the outer row saw the inner one's reads only when they
   happened to be hashed for the first time in it, and never its code.
7. **A forked worker tells its parent which functions it ran**, through a file both hold open (the carried walking mesh
   forks). Without this an edit to a worker would keep the row. A row that starts another Python counts whole every
   file of ours that ran.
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

## What it does not see

- A function reached only by a name made at run time (`getattr` with a built string) and answered from a store filled
  before the row. One that starts in the row is seen however it is reached.
- What a forked worker reads from disk. This was so before; only its code is told to the parent now.
