# Decisions: the kit ground tools read one place's window of the land

## Decisions

1. **The machine's own land counts as present when `out/newworld/plugin/land/manifest.json` is there.** That is the file
   `world.Land.load` opens first. A machine that has it runs the same reads as before, whatever small files are beside it.
2. **`ground` in `kit_land` takes the places as a second argument, which may be left out.** `kit_spikes`, `kit_backs`,
   `kit_ends`, `holes` and the draft check's land rule call it with none, and those files are not this brief's to change.
3. **Several places named:** the file used is the first, in the order they are named, whose cells hold every outdoor piece of
   all of them. If none does, the command stops.
4. **No place named:** each vertex is read from every small file that has it. If two files give it different heights the
   command stops, since one of them is then out of date. On 25 December 2026 all fourteen pairs that overlap agreed at
   every vertex they share.
5. **`water()` reads the water from every small file** and stops if two differ. All ten say 0.
6. **`kit_banks` asks for its whole box at once.** The box reaches 60 vertices past the pieces. The small files reach 384
   past the pieces' own positions, so one place always fits; a box that does not fit stops the command.
7. **A height outside the window stops the command only when a small file is read.** On the build machine the reads are
   left exactly as they were.
8. **No step version is raised** (`tools/output_versions.json`): the same land gives the same output.

## Runs in this clone, 25 December 2026

The models came from the kit repository's branches `export/ysan` (95860bf) and `export/thorn` (59e752d).

| Command | Time | Result |
|---|---|---|
| `kit_land ysan` | 1.2 s | ran to its end: none of Ysan's pieces is paving by the tool's own name rule, so there was nothing to lower |
| `kit_banks ysan` | 4.9 s | ran to its end: no cliff, 2 crests at the water's edge (221440, 131456 and 223616, 134528), so its exit is 1 |
| `kit_land thorn` | 3.9 s | ran to its end: land over the paving at 5 of 354,717 points, so its exit is 1 |
| `kit_banks thorn` | 1.3 s | stopped: `ARGThoMooringPost.nif` and `ARGThoDress_2_m3a.nif`, which Thorn's rows use, are not on `export/thorn` |

Exit 1 means that a fault was found in the place's ground. The real-place proof of `kit_land` is Thorn's run, since Ysan's asked for
no height. No place file was changed here.

**Comparing the old code with the new.** In three scratch copies of the repository each command was run with `--write`: main's code
over a land folder made from the place's window, the new code over the same folder, and the new code with the small file
alone. The printed text and every place's `land.jsonl` were the same byte for byte in all three, for both commands on Ysan
and for `kit_land` on Thorn. The whole province's land is not in this clone, so the build machine's comparison on Castle
Giovesse is still the proof there.

## What a clone needs before these commands run

Python packages `numpy scipy numba lz4 trimesh`, with `embreex` for the neighbouring tools' tests; `nifdump` (`tools/places/assets/nifdump/build.sh`);
meshoptimizer as a library at `~/.argonia/tools/meshoptimizer/libmeshopt.so` (built here from the PyPI source package, all
of `src/*.cpp` but `module.cpp`); and the export branch's `Data/meshes` in `$ARGONIA_DERIVED/argonia-<namespace>/meshes`.
Ysan's namespace is `tsonac`.
