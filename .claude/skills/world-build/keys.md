# What a stage reads, and what it redoes

For whoever writes or cures a stage of the rebuild. The plan is right only when each stage names exactly what it reads and
redoes only what that reaches: a stage that reruns more than a change touches is cured here, before the run, never waited out.

## What a stage reads

Each stage's `reads` stand in `tools/newworld/rebuild.py`. A change that makes a stage's tool read a file or import a module it
did not before (a new table, a `stylesdb.py`) adds that file to the stage's `reads` in the same commit, every module it imports at any
depth, one imported inside a function too (a read-back's `esm.py`, a shared helper such as `tools/places/draft/rowcache.py`).

After any edit to a stage's tool, and for a new stage, run `python -m pytest tools/tests/test_newworld_rebuild.py -k "reads_the_code
and <stage>"` (half a minute): it names each file the `reads` leaves out. A stage's tool never imports another stage's code: the
code both need moves into a module each stage reads.

## Name only what is used

A read names exactly what its tool reads, and the stage goes stale by those alone: a note, a person's words or a record's prose never
marks a stage stale that does not read it.

| The stage uses | Write |
|---|---|
| some fields of a file, a field inside a field, each row's fields of a `.jsonl` | `<path>#<field>,<field>`, dotted for a field inside a field (`refs.jsonl#pos`) |
| the cells a position falls in, for a stage that works per cell | `#cells:pos` |
| which files exist | `#exists` |
| some columns of a table, all but some, or some of its rows | `db:<table>[col,col]`, `db:<table>[-col]`, `db:<table>{col=value\|value}` |
| another stage's output | its content digest (`relief/read/done.json#content,off`), never a record of that stage's inputs |
| some fields of every row of a set of shards | `refs/flora/cy*.jsonl#x,y,cls,base,cell,key`: a re-seat of the plants leaves the creatures current |
| what the reader's own functions return from a file | `map/teleports.json#fn=tools.newworld.ecology.place:landings,held_cells` |
| some groups of the read-back's check code | `verifygroups:relief`, which `check_code_specs` gives a `verify --only/--skip` check |
| some definitions of a module and all they reach across modules | `defs:tools.newworld.place.seat:mesh_points`: a change to the seat rules beside that function leaves the stage current |

After narrowing a read, add the old name to `WIDER` in `rebuild.py` and run `rebuild.sh rekey` once in the main tree: it records
again, under the narrower names, every stage that was current, and runs nothing.

- A file that holds none of the fields a stage reads is no file to it: a new place's `place.json` with no `fit` yet leaves the readers
  of `place.json#fit.anchor,radius_m` current, as their code passes such a place by.
- Where the changed thing does not reach the output (a constant of the navmesh's shard reading in a file the plants' placing also
  imports), move what the stage uses into a file of its own (`tools/navmesh/pose.py` holds the pose geometry the placement uses, apart
  from `placed.py`'s shard reading), point the stage's reads at it, and add the stage to the test that holds the reads narrow
  (`tools/tests/test_flora_patch_keys.py`).
- Code that only refuses a wrong interpreter (`tools/venv_guard.py`, imported by a package's `__init__`) is no code of a stage's
  (`codekey.GUARD`); a new module of that kind is named there in the commit that adds it, or every stage goes stale.
- A tool that hashes its own file into its key (`place/place.py`) goes stale with any edit to that file, a comment included, and
  everything after it with it. What is not the rule itself goes in another file (`tools/newworld/proofs.py` and
  `tools/newworld/keyed.py` hold those tools' proofs and the rebuild's key for that reason).

## Redo only the cells it reaches

A change that reaches some cells of a stage redoes those alone: the stage keys each cell (or row, or road) on what that cell reads,
keeps its results, and redoes only the cells whose key moved.

| Stage | Its key | What it keeps |
|---|---|---|
| the flora patch | `patch.cell_key`: its common reads, the cell's own base rows, the ground and the roads in a window round it; the installed mods and the mesh readers only as each plant's record, model and collision (`palette_key`) | `out/newworld/cache/flora-patch-cells` |
| the navmesh | `placed.row_key` | its rows |
| the relief's paint | windows round the wanted cells | |
| the road pieces | `roadpieces.road_key`: one road's spine, builder row and junction cut over a common key | `out/newworld/roadpieces-roads` |
| the mist | `mist.row_key`: one cell row's samples, cells and flora counts | `out/newworld/cache/mist-rows` |
| the road paint | one row of cells' paint and the next row's, its fields and swathes and the laid ways within reach | `out/newworld/plugin/patch/tex-cache`, with the province's swathe lattice |

1. **Nothing of the whole province in the common part.** A whole-province read there (the place table: `patch.common_key` leaves it out,
   as the placing reads places only through the road dressing a patched cell takes from the base) misses every cell at once. So
   does a record whose key carries another stage's inputs (the relief read's `done.json`): the cell keys hash the heights and layers
   themselves. A table of things on the map (roads) enters by the rows within the cell's reach; the installed mods and the code that
   opens them enter as what they give the stage (each model's bytes and collision), never as their list or their source.
   Before a world run, for each stage the plan calls stale by a table or a code change, name which part of its key
   that input enters and how many cells it moves: one cell's or a window's rows only, never the common part unless every cell's
   output truly depends on it.
2. **The code part** is the definitions that make the kept bytes and all they reach (`codekey.defs_code`: the navmesh's stitch salt
   over `stitch.run`, its rows over `placed._row_job,row_key`, its check memos over `checks._cell` and `province.seam_open_edges`),
   never a whole file's bytes: an edit to a reader or a check beside them keeps every cell (`tools/tests/test_navmesh_code_keys.py`).
3. **Its counter comes in the same commit** (`redo=` in the stage table, a command printing `{"redo", "of", "unit"}` that builds
   nothing: `tools.navmesh count`, `roadpatch count`), so the plan says its units, never "the whole province".
4. **Proof.** Its shards are byte for byte a whole run's on a copy (`cmp` against main's), with a test
   (`tools/tests/test_flora_patch_place_key.py`). When the keyed stage starts reading the world (`P._init()`, the ground, the keys),
   every existing test that runs it gives it a world of its own in the same commit (`own_world` in
   `tools/tests/test_newworld_flora_patch.py`: the plan's ground, `_init`, `common_key` and `cell_key` set by the test), since the tests run on
   a tree whose `out/` is empty.
5. **Filled once.** A new cache is filled in the main tree before the run that first uses it (its plan or count run there), so
   that run pays only the changed units. When a key's code part is narrowed, the kept cells are carried over, not rebuilt: build a
   sample of cells with the old and new code, compare bytes, then take a cell kept under the old key computed from the old code's
   revision (`navmesh/memo.py` `LEGACY_REV`) and write it back under the new key.

## A change that leaves the output as it was

A change proved to leave a stage's output as it was is recorded, not rerun: one row a read in
`newworld/sources/rebuild_same_output.jsonl` (the stage, the read, the digest its record holds, the proof). The
proof is one of: the stage run on a copy of main's output and its files compared, every one the same; the stage's
command run in the lane's own tree over a tracked output (the database: `build_db`, then `git status` clean); or
the changed lines guarded by a value no input of the stage holds (a `floor` key no shard carries, found by grep).
Then `rebuild.sh rekey` in the main tree takes the record as current under today's digests and fills the narrow
runs' stores from the standing output. A lane that commits a stage's tracked output it rebuilt by hand (the
database) writes this row in the same commit. A change with no such proof runs its stage.

## The keys of tools, checks and binaries

- The placed refs and the world file each skip, or resume by row, on a key of their own that covers less than their stage reads.
  The rebuild hands each its own key for the stage (`tools/newworld/keyed.py`, `world.sh`), so a stage the plan calls stale is always
  built again and a stopped run resumes where it stopped. Run by hand, each tool keeps its own key.
- Each check has a key of its own: the game files it judges, what the stage's checks alone read, and its own code (the module it
  runs, what that module loads and the modules it calls inside a function, `code:<module>`: `tools/newworld/codekey.py`). A changed
  check runs alone on the standing output; a check whose key stands is not run again.
- The read-back's `verify` is keyed by group: the game files, the dump, the group's own rows and what they use. A row mended in one
  group runs that group alone (the others give their kept rows, `out/newworld/verify/groups.json`), and the dump of the world file
  is made again only when the file or the dumper changes.
- The compiled tools are known by the digest of the sources they were compiled from, which every build of them writes beside them
  (`sources.sha256`): a build of the same sources anywhere leaves the `tools` stage current.
- A result kept by the place build's row cache (`tools/places/draft/rowcache.py`) holds only what the step makes, never its timings
  or anything else that differs run to run: the shared test makes every kept result again and compares, and the cache refuses a
  result holding a `times` key.
- A kept result that takes minutes and is made by one method (a place's outside walking mesh) is kept by that method's declared
  version in place of the code that ran (`cached(..., code=<step>)`), with a digest of its code beside the version. After an edit
  of that code run `python3 -m tools.places.meshcode`: it names what moved, and the edit is finished once you have said `bump "<why>"`
  (the mesh comes out otherwise, every place's is made again) or `same "<why>"`, committed with it.
- `plan` reads each file once and remembers its digest while the file is untouched; `run` reads every file it decides on.
