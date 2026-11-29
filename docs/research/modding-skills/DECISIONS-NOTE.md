# D2 decisions note (for the lead's rulings)

Per toolkit:
- WingedGuardian/skyrim-ai-assistant-toolkit (MIT): adapt. KNOWLEDGEBASE.md engine facts (sound SOUN/SNDR, MUSC flags, .pex loads only at startup, Spriggit drops unknown fields, CrashLogger .log) folded where they act; its tools are Windows/MO2/VR-bound and AutoMod-wrapped; reject the tooling.
- "Skyrim--Claude Code Modding Toolkit" (Nexus): the same project's Nexus page (same VR text, links the GitHub repo); covered above.
- Ciltress skyrim-modding-tools-core/-mcp (GPL-3.0): adopt the crash-log parser and Phostwood rules (vendored); its interior navmesh-from-collision and newCell method: as built here (tools/navmesh, places build finish_navmesh), reject code, keep method notes.
- tel-0s/SehtMCP (GPL-3.0, C# Mutagen+DotRecast): reject, duplicates our navmesh/NIF readers; method facts (seeds at door arrivals, render vs collision) noted.
- dickeyf/SkyrimDungeonPlanner (GPL-3.0): adopt its kit-catalogue method (openings, grid phase, cells, pivot), ported.
- alandtse/devbench (GPL-3.0 SKSE): adapt as the shape for block-test automation (scenario waitUntil, inspect quests); not installed (no in-game work in this lane).
- SkyrimForge (MIT), Pra-Moon, oculory, servaltullius, zsliwoski, SkyrimCK-MCP, SkyrimPatcherMCP, FacundoSu1986, world-observer, InputBench, creationkit-mcp, Dungeonform (scaffold), DDW (a mod's sources): reject; overlap our Spriggit/Mutagen build or Windows-only.
- houseCARL: as built (play machine checker).

Integrations (all proven by tests):
1. tools/crashlog/ (report.ts over vendored rules, python wrapper, --play fetch) + tools/tests/test_crashlog.py.
2. tools/audio.py (WAV/XWM/FUZ info and checks, mono-for-positional, FUZ pack/unpack, ffmpeg WAV) + test_audio.py. Measured: ffmpeg wmav2 wrapped as xWMA does not decode; we ship WAV.
3. tools/places/kit.py (piece openings, phase, cells, pivot; placed positions) + test_kit.py on Skyrim's Imperial halls.
4. New skill .claude/skills/place-kit-rooms, routed from place-system and place-rooms.
5. Study docs/research/modding-skills/README.md; credits in mods/sourcing-register.json.
Not adopted: missing-texture NIF check (as built: tools/newworld/assets_audit.py); Linux Papyrus compiler (none mature; CK compiler stays).

Interiors/dungeons method: measure a kit with tools.places.kit, lay pieces on one grid at corner + Rz(-heading)·pivot with quarter-turn headings, join opening to opening, close every side with the kit's own piece, then the room machinery as built (door pairs, copied lighting, the build's room navmesh, probe/look).

Block test verdict (draft): not redundant. Papyrus validation and our compile/read-back prove a block is built as designed; only a run in the engine proves it behaves. Combine: each block-test stage carries machine-readable expected state (stage done, objective shown, alias filled, item counts); a DevBench-style bridge read (inspect quests/state, waitUntil) records that state during the owner's one walk on a new game, so the proof is evidence, not memory; a quest later built only from proven blocks is checked statically (questcheck: only proven blocks, same builder shapes) and its own state probes reuse the block's assertions. Recompiled scripts load only at game start and bake into saves: every proof runs on a fresh game.
