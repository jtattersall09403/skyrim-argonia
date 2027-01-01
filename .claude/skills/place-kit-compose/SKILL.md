---
name: place-kit-compose
description: Compose a small site (a ruin, a camp, a post) from kit pieces the game already has - listed piece by piece in the kit repository, staged, taken in, its corners levelled and furnished. Use when a small place needs no new models, or only a piece or two of its own; place-source settles that it is made so.
---

# A small site from pieces already exported

A way of step 2a of the place path ([place-system](../place-system/SKILL.md)): a ruin, a camp or a post made only of kit pieces the
game has already is composed, not rebuilt. In a worktree of the kit repository on the place's own branch,
`cities/<place>/ruin.py` lists each piece with its spot in metres from the site's middle and its turn, and writes
`draft/refs.jsonl` in the staged pose (Calvian's is the pattern). Then:

1. **One street level.** Read the ground under the site first and choose one level; the kit's walls are tall, so a low wall is a tall
   piece standing deep. Set the level by the gate: measure the clear height under its arch.
2. **Square to the world** where you can. An outdoor space drawn about axes of its own (`turn` in its room.json) is squared by the
   placing itself; in it, each thing stands by a spot or by another thing, never against a wall by the compass.
3. **A piece made only for what no held piece does**, and then for its general case, in the kit it belongs to: no kit is made for one
   place alone ([place-kit-session](../place-kit-session/SKILL.md), "Use, extend or make new"). Its maker script stands beside the composition, its base is one row of the
   place's file under `newworld/sources/own/kit_statics/`, and its docstring says what was tried.
4. **Taken in** by `place-kit-intake`, Placements, with `--sections` as the composition's own name.
5. **A level pad of ground** (`land.jsonl`) under each corner that will be furnished, before it is furnished.
6. **The corners furnished by relation** ([from its builder's furniture](../place-interiors/references/from-its-builders-furniture.md)).
   `draft/outdoors/<space>/` needs its room, furnish and solids files, and the draft needs `spots.json`, `land.npz` (the ground with
   the pads in it) and the pieces' models under `draft/Data`.
   - A tent, a head with a room in it or any space its people enter and leave by one way says `one_way_in: true` in
     `draft/spaces.json`, so its counter and chests are judged by who uses them.
   - A room the kit holds open to the outdoors (`rooms/<Room>` with `world` in its room.json) is furnished as an outdoor space: its
     folder under `draft/outdoors/`, its row in `draft/spaces.json` (outline from its zones, its way in, `one_way_in`).
   - A spot that names a thing to be placed (a mat, a chest) leaves `spots.json` before the run, or its own thing is refused there.
   - Each such home has its row in the programme's `rooms`, its built beds from `built_first beds`.
7. **Commit the place's files before the map, the seams check or the build's checks**: each reads the place from the commit.
