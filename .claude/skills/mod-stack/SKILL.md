---
name: mod-stack
description: The installed mods of the new world as rows of mods/dependencies.json - a mod added, taken out or changed, its credit, its laying on the build machine, a magic mod's own needs, and a Community Shaders feature with every file its shaders include. Use when a mod joins, leaves or moves to another release, when a laid mod lacks a file, or when a shader fails to compile.
---

# The mod stack

Every mod is a row of `mods/dependencies.json` with its credit in `mods/sourcing-register.json`, both written at its first use. What a change
of the stack reaches in the world file is the stack's row of world-build's [changes.md](../world-build/changes.md) (What dresses the ground);
how the mods reach the play machine is [play-machine-update](../play-machine-update/SKILL.md).

## Laying the mods

    tooling/job_guard.sh run stage -- ~/.argonia/venv/bin/python infra/gpu-box/stack.py stage

lays every row on the build machine; `stage --again <mods>` lays a mod with a file missing whole again. It waits its turn by itself
([machine-moves](../../../docs/machine-moves.md), How a lane runs a heavy job). The laid mods are never thinned.

## A mod that covers the game's own models

A world mod often lays its own copy of a model that Skyrim's records name, and that copy may name a texture nobody ships.
`python3 -m tools.newworld.assets_audit` reads every kind of record of the game's five files and fails on two things: such a copy with
a texture missing, and any mod's copy of one of the game's water models (`docs/research/skyrim/water-models.jsonl`), which our places
stand in. The cure is the game's own file above the mod: a `vanilla_files` line on a row that loads later (`argonia-skse`), never a
change to the big mod's row, which would unpack it whole again. A texture that the mod does ship at another path is an alias in
`mods/texture-aliases.json`. Run the audit after every mod that joins, before its row lands.

## A magic mod

It is a change like any other: its row, its shutdown quests in `mods/allowed-quests.json`, the stack's checks. Its spells reach the game by the
magic patch in `plugin/`, never by the world file; who sells, teaches or holds them is `place-stock`, Magic in stock.

## A shader mod

Community Shaders compiles each shader from the files in the game's `Data\Shaders`, on the machine that plays. A
shader whose include is not there fails, and is tried again at every frame on the game's main thread, so one missing
file costs a quarter of the frame rate with nothing to see. A feature's release archive holds its own files alone:
what it includes from another feature comes in that feature's archive.

1. **The row.** The feature's asset of the same Community Shaders release as the `community-shaders` row, its sha256,
   licence and reading of the AI clause, and its credit in `mods/sourcing-register.json`. When Community Shaders moves
   to another release, every row of its features moves with it.
2. **The includes, before it lands.** Stage the row alone into a scratch folder and read it over the staged mods:

       python3 infra/gpu-box/stack.py fetch --only <id>
       python3 infra/gpu-box/stack.py stage --into <scratch> --only <id>
       python3 infra/gpu-box/stack.py includes --with <scratch>

   It ends at 0 missing. Each line it prints is a shader and the file it asks for whatever the settings. Find the
   feature that ships that file and give it a row of its own whose `pick` is that file alone, never its
   `Shaders/Features/*.ini`: that ini is what switches the feature on. `--all` prints too the includes that stand
   under a condition: read them for a feature being switched on.
3. **The log, at its first start.** The start check (`stack.py menu`, run by a full update and by every
   `walk_ready.sh`) reads Community Shaders' own log of that start and fails with each shader that did not compile. A
   shader is compiled when it is first drawn, so stand where the feature draws (for a fog, outdoors in a weather that
   switches it on) and read `Documents\My Games\Skyrim Special Edition\SKSE\CommunityShaders.log` there: no line
   "Shader compilation failed". The row is right when that log is clean and the frame rate at that spot is no lower
   than before by more than the feature is worth.
