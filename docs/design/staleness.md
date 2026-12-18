# What decides "this must be redone"

Every mechanism outside the world rebuild's own stages that judges a step stale, what its key reads, how much it redoes,
and the measured evidence. The world rebuild's stages (tools/newworld/rebuild.*) are in world-build and
`~/.argonia/state/rewards-128b.md`. A new key is designed by [shared-test](shared-test.md), "Adding a step".

Classes: **A** stale for an input that cannot change its output; **B** stale rightly but redoes all where part changed;
**C** narrow.

| mechanism | redoes | key reads | granularity | evidence | class |
|---|---|---|---|---|---|
| faces (`places_deploy.sh faces_in`) | every face's files, with a dump of the plugin (181 to 657 s, its own comment) | was: the plugin, the world file and every file under `newworld/places`; now: the plugin, the world file, `faces inputs` (each place's people in its plan, its people rows) | whole | 44 main commits from 15 Dec 23:12 to 18 Dec moved the old key; 16 of them touched no people, refs or place.json (owed lists, form ids, sources); the old key also missed `newworld/sources/people`, which faces read | A, cured |
| place refresh (`tools.places refresh`, build `key_stands`, check `rechecks`) | a place's plan and checks; or one check alone | each place's built files by content, its world cells, each check's own code key, `CHECK_READS` | per place, per check | dry run 18 Dec: helstrom, outpost-m13-m65, tribal-camp-m2-m68 to build (their files changed); four others "parity alone" (parity's version 3, 74df04044) | C |
| place plan by output version (`places-plan` in `tools/output_versions.json`) | every place's plan and checks | the declared version | whole (every place) | 2 passes on 15 Dec, kind "every place", 3,245 s and 3,861 s, refresh part 2,372 s and 3,455 s | B, remaining |
| scenes, quests (`scenes_in`, `quests_in`, `*-forms`) | a seed with its read-back and checks (70 to 817 s) | forms' content, the two plugin views, the talk, form ids, scripts, what their Python opened | whole per plugin | 14 Dec: three passes remade quests for `newworld/places/rulings.jsonl` or `sources.jsonl` alone (875, 1,445, 1,621 s); since 15 Dec the shared test's quests reads are 27 files, none of a place's ledgers | C (cured 15 Dec) |
| borders, vmad, seq | their checks over the places plugin | the staged places plugin's bytes | whole | 8 passes with parts: borders 202 s in all | B, cheap, left |
| doors-cache (`keyed doors-cache --reads`) | the doors cache's verify | what it opened, among them `~/.argonia/state/draft-rows/doors-built-index` | whole | 7 runs, 435 s; moved by state files | A, remaining |
| markers-check, packs-present, scenes-forms, skse-fetch | their step | declared inputs | whole | ran only on "never here" (first run in a tree) | C |
| Argonia.esp (`argonia_key`) | the seed of Argonia.esp | `plugin/Argonia`, `tools/ArgoniaPlugin`, version | whole | 22 runs, each a change of its records or tool | C |
| SKSE stage on the build VM (`places_deploy.sh stage_key`) | `stack.py stage` | the whole `mods/dependencies.json`, the SKSE pack, stack.py | gate whole; stage per row (`stack.stage_key`) | a row's documentary edit leaves each row's stage key as it was | C |
| play machine mods (`update_play_machine.sh mods_key`) | fetch, stage, push of the mods | the whole `mods/dependencies.json` | gate whole; per mod inside | `stack.py fetch` takes an archive it has as `have` (no download) but hashes every archive: 2.8 GB, 32.8 s measured; stage keys each row; push sends a mod only when its digest moved (`sent.json`) | C (a 33 s re-hash) |
| world file to the play machine (`map_moved`) | the world file sent whole (472 MB) | the world file's sha | whole file | one file; nothing smaller exists to send | C |
| LOD (`lodkeys.py` grass, dyndolod) | DynDOLOD and the grass cache | world records by part; the places plugin's whole bytes | whole | an interior, a person or a line of talk in the places plugin moves dyndolod's key; LOD runs once at the end | A, remaining |
| Papyrus (`pap_key`) | the compile session on the play machine | every script under `papyrus/` | gate whole, compile per script newer than its copy | rare | C |
| pages (`tooling/pages.py owed`) | a page's build and publish | each served file's sha | per page | | C |
| lane check (`make land`) | tests beside changed code, each changed place's draft check | the changed paths | per file, per place | | C |

## What remains, and why

- **Every place replanned for a plan version.** A version bump must replan each place (its code changed); the waste is
  in what follows. Cure: cut off by content after the plan (a place whose new plan equals its old one keeps its checks).
  Owned by the place build (tools/places/build.py); not done here.
- **doors-cache keyed on a state file.** Its key holds a cache index under `~/.argonia/state`, which shared-test
  forbids as an input. Cure: key on the doors' rows it indexes.
- **LOD keyed on the places plugin's bytes.** Cure: hash only the places plugin's worldspace groups and the bases they
  place, as `esm_parts` does for the world file; prove by the LOD's output on the small world.
