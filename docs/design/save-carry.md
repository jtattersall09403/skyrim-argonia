# One playthrough across the updates (save-carry)

The owner plays one character on while we build the game (#128 item 5): "being able to continue the game that I have
started so far and keep playing through the game from there as we build it, without losing anything and it more or
less feeling to me exactly like I'm just continuing a single playthrough." Two layers, in this order of preference.

## 1. Changes that never need a new game

A save names each record it changed by plugin and form id. So the build holds to these rules, each one checked:

| Rule | Held by | Check |
|---|---|---|
| A landed key keeps its form id for life; a removed key's id is never given to another key | the six ledgers (Argonia.esp `plugin/questform-formids.json`, ArgoniaNewWorld.esm `newworld/sources/world_formids.json`, ArgoniaMapMarkers.esp `plugin/ArgoniaMapMarkers.formids.json`, ArgoniaNWPlaces.esp `newworld/places/*/formids*.json`, ArgoniaScenes.esp and ArgoniaQuests.esp `newworld/story/*/formids.json`) | `python -m tools.savecarry.compat --base origin/main`, in `make land` on every ledger change (1 s). A rename that keeps the id passes; a removal passes only with its row in `tools/savecarry/gone.jsonl` |
| The plugins' names and the load order stay as they are | `infra/gpu-box/stack.ps1` (Argonia.esp, ArgoniaNewWorld.esm, ArgoniaMapMarkers.esp, ArgoniaNWPlaces.esp, ArgoniaScenes.esp, ArgoniaQuests.esp) | a plugin added goes after these, never renamed |
| The world's formula ranges stay fixed (cells, navmesh, teleports, markers by grid index; placed refs by identity digest) | `tools/newworld/idspace.py` | the counted range 0x740000-0x7FFFFF and the marker and teleport ranges are measured by the walk's trial 3 below before any world rebuild |

Measured over our own history: against a commit 1000 back, the check finds one key gone
(`ref:door.mn05.boatmens-lodge` in ArgoniaQuests.esp, taken out by c4fd673b5) and two renames that kept their ids;
the removal is recorded in `gone.jsonl`. Against origin/main today: none.

What a save survives beyond the form ids (a quest's stages or script properties changed under a running quest, a
script's variables, an alias filled at the quest's start) is measured in the walk (trials 1 and 2 below) and written
here as rules with their checks once measured; until then this note says nothing on it.

A change that cannot hold to these rules (a world rebuild that moves counted refs, a quest whose running state cannot
be carried) is marked by its lane as **needs a new game** in its report, and goes to layer 2.

## 2. A new game that continues his playthrough

Capture the state of a copy of his save into one file, then put it onto a new game.

**What is carried** (`tools/savecarry/carry.py`, schema 1): name, race, sex, face (head parts, morphs, tints), level,
skills, attributes, perks, spells, shouts and words; every item with its count, tempering, enchantment and what is
equipped, gold among them; every quest's stage, objectives shown and done, completed; dialogue topics said; the
time; where he stands (cell or worldspace and position); map markers found; people dead; containers emptied; his mod
settings (already spared by the update, which never touches his saves).

**Capture**: never his saves themselves. At the next update (or in a walk session he has asked for) the update copies
his newest save to a work folder; the game loads the copy; our SKSE plugin ArgoniaCarry, on its console command,
writes `Saves/ArgoniaCarry-<utc>.json` from the live game (every form as `XXXXXX:Plugin.esp`, so a reordered load
order still lands). Its native block holds what the console cannot set (face, tempering, enchantments, markers,
containers).

**Replay**: a new game with the changes in; `python -m tools.savecarry.carry replay STATE --plugins ORDER` writes the
console lines in five steps (quests by `setstage`, which runs each stage's own results as play does, the proven
block of `tools.questform.startstate --apply`; then the character; then the inventory, emptied first, equipped last;
then the dead and the time; then the move to where he stood); ArgoniaCarry runs them, puts the native block back,
reads each value back and saves under a new name. He loads that save and plays on.

## Built off the game, and owed

Built and tested: the save-safe check (`tools/savecarry/compat.py`, in `make land`), the state file's check and the
replay (`tools/savecarry/carry.py`); `tools/tests/test_savecarry.py`.

Owed: the ArgoniaCarry SKSE plugin (capture to the state file, native block apply, read-back), built at the deploy
like our other plugins; the update's copy step for his newest save.

## The walk that proves it (NEW-SHAPE)

On the play machine, after the full update, in a walk session he has asked for, on copies only:

1. Load a copy of his newest save in the new build. Stand where the save stands; read back by console his level,
   one skill, gold, one equipped item and the stage of each running ArgoniaQuests quest (`getstage`): all as the
   copy's state file says. That proves layer 1 for this build.
2. In the same copy, run each running quest one stage on by play (or by `setstage` where it needs a fight) and see
   its next objective shown: what a changed quest record does to a quest already running, measured.
3. Diff the form ids of two world builds' counted range (off the game, `tools.newworld` read-back of both plugins):
   moved ids, if any, listed.
4. Capture: ArgoniaCarry's command on the loaded copy writes the state file; `carry check` passes it.
5. Replay: new game, ArgoniaCarry applies it; stand where he stood, look at the face in the inventory view against
   the copy's, read back the same values as in 1, open the map and see the same markers, open the journal and see
   the same quests at the same stages. Save as `ArgoniaCarry-replayed`; never over his saves.
