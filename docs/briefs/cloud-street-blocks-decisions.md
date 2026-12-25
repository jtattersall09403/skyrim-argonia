# Decisions: the street blocks read the walking mesh from a small file

The brief is [cloud-street-blocks](cloud-street-blocks.md). All runs were made in a cloud session on 25 December 2026.

## What was decided, and why

1. **The order is `--navmesh`, then the built plugin, then the small file.** One function, `walked`, settles it for `ways`
   and for `eyes`. The eyes had asked the plugin for its age before `ways` was called, so a change to `ways` alone would
   have stopped there. The key of the eyes the build machine has already stored is worked out as before.
2. **One place of several with no file stops the run.** The message gives the missing plugin, each missing file and the
   command that writes it. Streets cut from the walk of half the places would lose faces that people can see.
3. **The eyes from a small file are not stored.** They take under a second to work out, and reading the file each time
   means that every run prints how old its walk is.
4. **A walking mesh that two neighbours both have is counted once.** The files of Gideon, Castle Giovesse and South Watch
   overlap, and so do those of Thorn and the fort. Gideon with its two neighbours gives the same 87 meshes and 720,272
   eyes as Gideon alone.
5. **The unit test writes its file with `tools.cloud_inputs walk` itself**, so a change to the form of the file on either
   side turns the test red.

## What was run

- `python -m tools.kits.economy.blocks giovesse` does not finish here. It stops after 0.6 s, before the walk is read:

      FileNotFoundError: [Errno 2] No such file or directory: '/root/.argonia/derived/argonia-gideon/meshes/Argonia/Gideon/ARGGidKeepWard.nif'

  Castle Giovesse stands on 63 models of Gideon's kit, and no branch of the kit repository has any of them: the only export
  of Gideon's is `export/gideon-rooms`, which has none of the 63. Its walk was read by itself: 16 walking meshes, 9,951 triangles, 138,226 eyes.
- `python -m tools.kits.economy.blocks outpost-m6-m66` (Teel-Fen, all 40 models from `export/teel-fen`) finishes in 1.4 s:

      a light kit, joined as it is made: 7 blocks, 264,350 triangles, 14 draws, 1s

  A light kit is joined whole and its walk is never read, so this run says nothing of the small file.
- To see the small file used from end to end, the same place was cut as Gideon's kit is, by a trial outside the
  repository that sets `blocks.light` to false. Nothing was written. It took 5.4 s with three workers:

      40 pieces, 216,755 triangles after the first cut, 1s
      walking mesh read from the small file /home/user/skyrim-argonia/tools/cloud_data/walk/outpost-m6-m66.npz, of the plugin built 2026-12-25T02:12
      4 tiles, 4 to be looked at again
      seen from 166,110 eyes, 4 tiles, 3s
      7 blocks, 145,426 triangles, 36 draws, 5s

- Not run whole: Thorn (2 of its 239 models, `ARGThoMooringPost` and `ARGThoDress_2_m3a`, are not on `export/thorn`) and
  the fort (15 of 20 are on neither `export/thorn` nor `export/fort-thornmoth` under the names its rows ask for).

## What a cloud session still needs from the build machine

1. **The models of Gideon's streets**, on a branch `export/gideon` of the kit repository. Of the places with a small file, only
   Gideon, Castle Giovesse and South Watch can be of the kit that is cut by the walk: the models of Thorn, the fort and
   Teel-Fen that are here all carry their shade, so those are joined whole. Until that branch is there, the cut of
   Gideon's streets stays on the build machine.
2. **The list of leaks of the last written cut**, `~/.argonia/state/kit-blocks/<first place>.json`. The command reads it
   when it is there and says nothing when it is not, so a cloud cut of Gideon without it (`--mend`) would open again the
   holes the last one closed.
3. **The way back.** `--write` puts the game models under `~/.argonia/derived`, which no session can commit here. They
   would need an export branch too, with the `kit_blocks.json` of each place.

Two programs were built in the session from their public sources: `nifdump` by `tools/places/assets/nifdump/build.sh`,
and `libmeshopt.so` from meshoptimizer at commit 67a14bf. The build machine's version of meshoptimizer is written
nowhere in the repository, so a cloud cut may differ from its cut by some triangles until it is.
