# What decides "this must be redone"

Every mechanism outside the world rebuild's own stages that judges a step stale, what its key reads, how much it redoes,
and the trial that measured it. The world rebuild's stages (tools/newworld/rebuild.*) are in world-build and
`~/.argonia/state/rewards-128b.md`. A new key is designed by [shared-test](shared-test.md), "Adding a step".

The rule (owner, #131, 2026-12-19): every build, test, check and CI/CD step reruns only what the specific bits that changed make stale; class A and B rows are faults to cure.

Classes: **A** stale for an input that cannot change its output; **B** stale rightly but redoes all where part changed;
**C** narrow.

| mechanism | redoes | key reads | granularity | trial (2026-12-18 unless dated) | class |
|---|---|---|---|---|---|
| faces (`places_deploy.sh faces_in`) | every face's files, with a dump of the plugin | the plugin, the world file, `faces inputs` (each place's people in its plan, its people rows) | whole | before: 44 main commits (15 Dec 23:12 to 18 Dec) moved the old key (every file under `newworld/places`), 16 touching no people, refs or place.json. Proof: `faces build` run twice on main's out with a read log: 0 files under `newworld/places` opened, folder hash 98f5827cc1fa1d54 before, after run 1 and after run 2 (131 bakes kept); one person taken out of Helstrom's plan moved the key (db6748fe1d7f to af4aaafb63ed) and the build removed that person's 2 files | A, cured 3d6dcd910 |
| place refresh (`tools.places refresh`, `key_stands`, `check.rechecks`) | a place's plan and checks, or one check alone | each place's built files by content, its world cells, each check's code key, `CHECK_READS` | per place, per check | `refresh --dry-run` on main: helstrom, outpost-m13-m65 and tribal-camp-m2-m68 to build (their own files changed); the other four "parity alone" (parity's version 3, 74df04044), nothing else | C |
| place plan by output version (`places-plan`) | every place's plan; checks only where the plan came out different | the declared version, then each plan's content (`check.stamp_stale`, `plan_sha`) | per place after the plan | on copies of two real shards with the held plan key replaced (a version bump): jal-veesa, plan unchanged, "check stands (reused)"; outpost-m6-m66, plan changed, stale. The two 15 Dec passes of 3,245 s and 3,861 s ran before or beside this cut-off (5eba38478, 15 Dec 18:22) and their logs are gone | C (the plan itself reruns: its code changed) |
| scenes, quests (`scenes_in`, `quests_in`, `*-forms`) | a seed with its read-back and checks | forms' content, the two plugin views, the talk, form ids, scripts, what their Python opened | whole per plugin | the shared test's kept reads for the quests: 27 files, none a place ledger (on 14 Dec three passes remade the quests for `rulings.jsonl` or `sources.jsonl` alone: 875, 1,445, 1,621 s; cured 15 Dec) | C |
| doors-cache (`keyed doors-cache --reads`) | the doors cache's verify | what it opened | whole | kept reads: 1,540 files, all under `out/places/bundles` (the source door rows), 0 under `~/.argonia/state`; `steps.py` leaves state files out of every read list since a7c92c36d (15 Dec 20:59). The 7 runs of 435 s on 15 Dec were before it | C |
| borders, vmad, seq | their checks over the places plugin | the staged places plugin's bytes | whole | 8 passes with parts: borders 202 s in all | B, cheap, left |
| markers-check, packs-present, scenes-forms, skse-fetch | their step | declared inputs | whole | the run log: each ran only as "never here" (first run in a tree) | C |
| Argonia.esp (`argonia_key`) | the seed of Argonia.esp | `plugin/Argonia`, `tools/ArgoniaPlugin`, version | whole | the run log: 22 remakes, each naming a changed record file or tool file | C |
| SKSE stage on the build VM (`stage_key`) | `stack.py stage` | the whole `mods/dependencies.json`, the pack, stack.py | gate whole; stage per row | `stack.py plan`: `{"restage": [], "need_bytes": 0}`, each row keyed by `stack.stage_key` | C |
| play machine mods (`update_play_machine.sh mods_key`) | fetch, stage, push | the whole `mods/dependencies.json` | gate whole; per mod inside | `stack.fetch_one` returns `have` for an archive it holds (no download), then hashes every archive: 2.8 GB, 32.8 s measured; stage per row (above); push sends a mod only when its digest moved (`sent.json`) | C (a 33 s re-hash) |
| world file to the play machine (`map_moved`) | the world file sent | the world file's sha | one file | one file; nothing smaller to send | C |
| LOD (`lodkeys.py` grass, dyndolod) | DynDOLOD and the grass cache | the places plugin's whole bytes; to be `placeskey.world_part` | whole | `placeskey.world_part` on main's places plugin, one byte flipped per record kind: an interior reference and a talk record left the key, an outdoor reference and a static base moved it (0.23 s) | A, key function landed e5f8a800a; wired by the lod lane |
| Papyrus (`pap_key`, `records_jobs.sh papyrus`) | every script compiled on the play machine | every script under `papyrus/` | whole | the deploy calls the compile with no names, so one changed script compiles all (about 55 s, the script's comment) | B, left: the compile runs only on the play machine |
| pages (`tooling/pages.py owed`) | a page's build and publish | each served file's sha | per page | `pages-published-files.json` holds one sha a served file | C |
| lane check (`make land`) | the tests beside changed code, each changed place's draft check | the changed paths | per file, per place | this lane's landing: "6 changed files" | C |
