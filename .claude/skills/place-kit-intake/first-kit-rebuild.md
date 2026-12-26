# The first kit made whole for a place's first intake

Only the first kit (`kits/blackwood`: Gideon and its forts) is ever made whole on our machine, and only for a place's first intake: it reads
held things of the game's. Every later change is taken by [the intake](SKILL.md), After the kit changes.

1. Clone the kit's branch beside the main checkout (`/home/ubuntu/codex-city-kit-builder`, never inside the repo) and read its
   `docs/handover.md` (the commit, the commands, the expected counts), `docs/argonia.md`, `docs/terrain-delta.md`,
   `docs/performance.md` and the site's own docs. A file of the kit's named in our tree (a skill, a design, a docstring) is listed as
   `<our file>::<kit path>` in `tooling/dead_paths_allow.txt` in the same change, or the repo's dead-paths test reads it as a missing
   file of ours.
2. Tools: Python 3.12 in the kit's `.venv` (`pip install -r requirements.txt`), Blender 4.3 (the release tarball under `~/.local/opt`,
   linked as `~/.local/bin/blender`), ImageMagick 6 and g++. Install everything before the first long step, never during one: a system
   package upgrade under a running Python breaks its standard library mid-run.
3. Link `work/project` to the worktree whose records the kit reads.
4. Run the steps by the commands of the kit's `docs/handover.md`, one at a time under `tooling/job_guard.sh`, each through the admission with no world (`python3
   ~/.argonia/lib/heavy_lock/heavy_lock.py run --world none --declare <GB> -- ...`); touch a done file of your own after each, so after an interruption you go on from the first step not done. On a fresh work folder the interiors step comes before review: review reads
   `survey/interiors.json`, which the interiors step writes. Measured on the build machine (4 cores):

   | Step | Minutes | Memory |
   |---|---|---|
   | `assets` | not timed | |
   | `build` | 73 | 2.5 GB |
   | `interiors` | 29 | 4.7 GB |
   | `review` | 64 | 8.9 GB |
   | the pack budget | 3.5 | 1.7 GB |
   | `transfer` | 29 | 3.4 GB |
5. Compare `work/<City>/Review/transfer.json`'s `project` counts with the hand-over's "Expected counts" (placements, NIFs, DDS,
   journeys on both streams, door slots). A failure or a count that differs stops the intake: report it to the lead with the file and
   the numbers. Report any change, since the kit's checked commit, of our place anchors (`world_x`, `world_y` in
   `newworld/story/data/db/place.jsonl`).
6. Carry on with [the intake](SKILL.md), section 2.
