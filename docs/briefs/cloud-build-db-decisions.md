# Decisions: the world's database builds in a clone

## The rules that bind this work

| Rule | Source | At the end |
|---|---|---|
| "check what is currently running on the build machine and move to cloud sessions anything that can be" | owner, chat, 2026-12-25 | met: the database builds in a clone |
| "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible" | owner, #131, 2026-12-19 | the build redoes no more than before; the cost of the edit to `frame.py` is handed back below |
| This machine's own source is always read first, and nothing changes on the build machine | the brief | met: with all nine files in `out/newworld` no small copy is read and every table is as on main |
| Never an empty pass | the brief | met: a missing file stops the command, and the message says which |
| The choice is in one function that every reader uses | the brief | met, with one bridge for `travel.py` (decision 2) |
| Touch only the files the brief gives | the brief | met |
| Nothing is reported as finished that is not | owner, 2026-11-24 | the hand-back list says what is left |

## Decisions

1. **`frame.made(name)` makes the choice.** It returns the file under `frame.OUT` when it is there, else the small copy,
   said once a file on stderr. With neither it stops with exit code 1.
2. **`travel.py` is not among the files given, and it opens three of the nine files by itself**: the classified water's
   raster and rows under `frame.OUT`, and `cell_region.json` under `worldspaces.ROOT`, where a missing file read as "every
   place is on the mainland" with no word said. `build_db.load_travel` finds all three through `made` and points both
   names at their folders for that one call. The water's raster, its rows and the database's bodies number each other, so
   where `out/newworld` holds only a part of this machine's own water the command stops instead of mixing it with a
   small copy.
3. **Files that were optional now stop the build when they are in neither folder**: the margin cells, the roads, the
   borders, the terrain build and the water. The build used to leave those tables empty and exit 0.
4. **The build machine's own unclassified water still comes before the small copy.** Where `water_bodies.json` is there
   and `water_classified.json` is not, `water_db` reads the first, as it did. A whole build then stops at the travel
   routes, as it did before for want of the raster.
5. **A zero is written without a sign.** The first run here changed 22 rows of `flora_base.jsonl`, each only from `0.0`
   to `-0.0` (`sink_m`, `sink_lo_m` or `sink_hi_m`). The source `newworld/sources/flora/bases.json` holds those 22 as
   `-0.0`. Measured by storing -0.0 in a REAL column and reading it back: SQLite 3.45.1 and 3.53.1 give 0.0, 3.55.0 (the
   Python of this clone) gives -0.0. `build_db.unsigned_zeros` writes 0.0 before the tables are saved, so the version no
   longer matters. The changed table was not committed.

## Measured

- In this clone `python -m tools.newworld.build_db` exits 0 and `git diff --stat story newworld/story` is empty, both
  with nothing kept from an earlier run and again with the slow parts kept.
- The nine small copies put in `out/newworld`: exit 0, no line about a small copy, the tables as on main.
- `borders.json` taken out of both folders: exit 1, the file said, no table changed.

## Handed back

- **The edit to `frame.py` makes 28 of the 41 stages of the world rebuild read as stale**, since each lists that file
  whole among its reads. No function a stage calls has changed. The cure is outside the files given: one row a stage in
  `newworld/sources/rebuild_same_output.jsonl` with `"read": "src:tools/newworld/frame.py"` and
  `"was": "750e0c776556c663555c"` (the file's digest on main before this change), then `rebuild rekey` on the build
  machine. Nothing is run or lost until then: a world rebuild runs only when the owner asks.
- `tools/newworld/travel.py`: its four reads of `f.OUT / "water_classified..."` become `f.made(...)`, as does
  the read of `cell_region.json` in `homes`, and `build_db.load_travel` goes.
- `tools/argonia_world/db.py`, `write_table`: the sign of a zero is better dropped there, for every writer of a table.
  The loaders that `refresh` runs alone do not pass through `build_db.save_whole`.
- Five tests are red on main without this change, none of them from a file it touches: `test_places_variant.py` (1),
  `test_dead_paths.py` (1: briefs that name decision files not written yet), `test_newworld_worldspaces.py` (2) and
  `test_newworld_record_check.py` (1). The first two are among those `make land` runs.
