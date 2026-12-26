# Decisions: the street blocks read the walking mesh from a small file

The brief is [cloud-street-blocks](cloud-street-blocks.md). All runs were made in a cloud session on 25 December 2026.

## What was decided, and why

1. **The order is `--navmesh`, then the built plugin, then the small file.** One function, `walked`, settles it for `ways`
   and for `eyes`. `eyes` read the plugin's age before it called `ways`, so with no plugin a change to `ways` alone would
   still have failed in `eyes`. The build machine works out the key of its stored eye points as before.
2. **If any one of the places has no file, the run stops.** The message gives the missing plugin, the missing files and
   the command that writes them. Streets cut from the walk of half the places would lose faces that people can see.
3. **The eyes from a small file are not stored.** They take under a second to work out. Because the file is read each
   time, every run prints when the plugin behind its walking mesh was built, one line for each place.
4. **A walking mesh that two neighbours both have is counted once.** The files of Gideon, Castle Giovesse and South Watch
   overlap. Those of Thorn and the fort overlap too. Gideon with its two neighbours gives the same 87 meshes and 720,272
   eyes as Gideon alone.
5. **The unit test writes its file with `tools.cloud_inputs walk` itself**, so a change to the form of the file on either
   side turns the test red.

## What was run

- `python -m tools.kits.economy.blocks giovesse` does not finish here. It stops after 0.6 s, before the walk is read:

      FileNotFoundError: [Errno 2] No such file or directory: '/root/.argonia/derived/argonia-gideon/meshes/Argonia/Gideon/ARGGidKeepWard.nif'

  Castle Giovesse uses 63 models of Gideon's kit. Gideon's only export branch is `export/gideon-rooms`, which has none of
  the 63. Reading the walking mesh alone gave 16 walking meshes, 9,951 triangles and 138,226 eye points.
- `python -m tools.kits.economy.blocks outpost-m6-m66` (Hist-Deek Fen, all 40 models from `export/teel-fen`) finishes in 1.4 s:

      a light kit, joined as it is made: 7 blocks, 264,350 triangles, 14 draws, 1s

  A light kit is joined whole and its walk is never read, so this run does not test the small file.
- To test the small file from end to end, I cut the same place the way Gideon's kit is cut. A trial script outside the
  repository set `blocks.light` to false. Nothing was written. It took 5.4 s with three workers:

      40 pieces, 216,755 triangles after the first cut, 1s
      walking mesh read from the small file /home/user/skyrim-argonia/tools/cloud_data/walk/outpost-m6-m66.npz, of the plugin built 2026-12-25T02:12
      4 tiles, 4 to be looked at again
      seen from 166,110 eyes, 4 tiles, 3s
      7 blocks, 145,426 triangles, 36 draws, 5s

- Not run whole: Thorn (2 of its 239 models, `ARGThoMooringPost` and `ARGThoDress_2_m3a`, are not on `export/thorn`) and
  the fort (15 of 20 are on neither `export/thorn` nor `export/fort-thornmoth` under the model names in its rows).
  Tsonac and outpost-m11-m63 (Highwater's kit) have no export of their streets.

## What a cloud session still needs from the build machine

1. **The models of Gideon's streets**, on a branch `export/gideon` of the kit repository. Gideon, Castle
   Giovesse and South Watch are cut by the walking mesh. Thorn, the fort and Hist-Deek Fen are not: every model of theirs that
   is here carries its shade, so they are joined whole. Tsonac is joined whole too, by the note in
   `tools/tests/test_kit_blocks.py`. Highwater's kit could not be checked, since none of its models is here. Until that branch is there, the cut of
   Gideon's streets stays on the build machine.
2. **The list of leaks of the last written cut**, `~/.argonia/state/kit-blocks/<first place>.json`. The command reads it
   if it exists and prints no warning if it does not. A cloud cut of Gideon without the list (`--mend`) would reopen
   holes that the last cut closed.
3. **The way back.** `--write` puts the game models under `~/.argonia/derived`, which is outside the repository, so a session cannot commit them. They
   would need an export branch too, with the `kit_blocks.json` of each place.

A program and a library were built in the session from their public sources: `nifdump` by `tools/places/assets/nifdump/build.sh`,
and `libmeshopt.so` from meshoptimizer at commit 67a14bf. The repository does not record the
build machine's version of meshoptimizer. Until it does, a cloud cut may differ from that machine's by some triangles.
