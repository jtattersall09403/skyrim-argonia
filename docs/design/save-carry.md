# One playthrough across the updates (save-carry)

The owner plays one character on while we build the game (#128 item 5): "being able to continue the game that I have
started so far and keep playing through the game from there as we build it, without losing anything and it more or
less feeling to me exactly like I'm just continuing a single playthrough." There are two layers, in this order of
preference: changes that never need a new game, and, for those that do, his playthrough carried onto a new game.

## What his save holds of ours (measured 2026-12-15)

The measurement used his newest save in the saves pool (`Autosave1 ... 20261213164328`, copied; read by
`tools/savecarry/ess.py`). It is Seeks-Far, an Argonian, level 5, in Argonia. Its plugin list names all six of our
plugins. The save keeps one change form for every record the game has changed, keyed by plugin and form id. Those
change forms were read to the end of their table with zero bytes left over, and they hold 7,691 records of ours:

| Plugin | Records his save has changed | Not made by today's game files (seal bb3e375a) |
|---|---|---|
| ArgoniaNWPlaces.esp | 5,504 | none |
| ArgoniaNewWorld.esm | 2,072 (6 in the counted range 0x740000+, 10 map markers 0xFF00xx, no teleports) | fixed base, not in the seal |
| ArgoniaScenes.esp | 67 | none |
| ArgoniaQuests.esp | 46 | 0x8001A1 (`ref:door.mn05.boatmens-lodge`, taken out by c4fd673b5) |
| Argonia.esp | 2 | none |

The places plugin also makes 1,199 records below its place blocks (0x800-0xFFFF: quests, statics, items and copies
of master records the places share), numbered as Mutagen counts them and held in no ledger. Every one kept its id
between the builds of 14 Dec 14:43 and 22:18. Fifteen of them are among those his save has changed. The update's check
below catches any of them that moves.

Where things stand: everything below is on main except two pieces held on the branch `save-128-plugin`:
ArgoniaCarry's Windows source (`skse/ArgoniaCarry/src`), and the update's call of `update_check`. The lane check lands
a plugin's source only once it has been compiled on the play machine. They land after
`SKSE_ALLOW_LIVE=1 SKSE_TARGET=ArgoniaCarry infra/gpu-box/skse_build.sh build` at the next time the machine is up.

## 1. Changes that never need a new game

| Rule | Check |
|---|---|
| A landed key keeps its form id for life. A record taken out keeps its id dead. | `python -m tools.savecarry.compat --base origin/main` runs in `make land` on every ledger change (1 s). It covers all six ledgers. A rename that keeps the id passes. A removal passes only with a row in `tools/savecarry/gone.jsonl`. Against a commit 1,000 back it found the one removal (the MN05 door) and two renames. |
| An alias of a quest keeps its id for life, as a record does: the game fills a running quest's aliases from the save by alias id. | The builder takes each id from the ledger's `aliases` (`FormIds.Alias`), and the same `compat` check fails one moved, gone or given twice. In the save of 27 December MN05's fills were one off after its first door was taken out: Keel-Raa stood in Nesh-Deeka's place in the Xanmeer (#131). |
| What goes onto the play machine still makes every record his save has changed. | `python -m tools.savecarry.update_check --seal <the set>` runs in every full update (`tooling/update_play_machine.sh`, after the ready table). It copies his newest save, never writing it, lists every record of ours his save holds that the new files no longer make, and says so loudly. It never stops the update. |
| A script of ours changes none of its own properties in play; what it changes is a variable, a global or a stage. | A save keeps every property of a script that has run, a quest not yet started among them, and gives it back over the plugin's: his save of 27 December held 97 values of ours older than the plugins. So after each load `skse/ArgoniaCatchUp` sets each property of our scripts to what the plugins hold, read from `ArgoniaCatchUp.txt`, which the update writes from the very plugins it sends (`tools/savecarry/catchup.py`). `update_check` counts the old values in his save at each update; `tools/tests/test_savecarry_catchup.py` fails a script that assigns a property. |
| A page of the travel menu whose buttons move is a new page. | Its form id's name carries a digest of every button (`NewWorldTravel.Buttons`): a record his save has never held takes the plugin's values, as nine new pages did in his save of 27 December. |
| A person a fault of ours left in the wrong place is put back. | A row of `newworld/sources/save_moves.json`: who, the cell he is wrongly in, and the quest stage before which he belongs in his own place. Every id is in hexadecimal, as the plugins' records are; a place's ledger holds the same id in decimal. `test_savecarry_catchup.py` fails a cell that is no room of a place, and the writing of the file leaves out, and says loudly, a move whose person, cell or quest the plugins do not make. ArgoniaCatchUp moves him there after a load, on that condition alone, into the room or world his plugin places him in. |
| Plugin names and the load order stay as they are; a new plugin goes after ours. | `infra/gpu-box/stack.ps1` |
| The world's counted ranges stay fixed: counted refs 0x740000+, teleports and map markers by index. | The world is rebuilt only when he asks. That rebuild runs trial 3 below before its world file goes anywhere. |

What a load does with the one record his save holds that is gone, and with a changed quest under a running quest, is
measured by trials 1 and 2. Each rule those trials write goes here with its check. Until then this note claims nothing
about either. Sources that state what to expect are quoted under the trials as predictions. They are other modders'
words, not measured here.

A lane whose change cannot hold to these rules writes **needs a new game** in its report, and that change goes to
layer 2.

## 2. A new game that continues his playthrough

**Copy**: at each full update, `update_check` copies his newest save and its co-save from the saves pool
(`s3://argonia-saves-050977237313/pool/`, read only) into `~/.argonia/carry/saves/`. The machine's own saves
(argoniabase, ArgoniaWalk, ArgoniaCarry) are left out.

**Capture** (`infra/gpu-box/carry_plugin.sh capture`, in a walk session he has asked for):
- The ArgoniaCarry SKSE plugin (`skse/ArgoniaCarry`) is compiled alone. It is never in the default build, so it can
  never hold an update up.
- It is staged in the agents' hand overlay, which his own cards take off. His game never holds it.
- A capture trigger is set.
- The save's copy goes into `ArgoniaMachineSaves`, never his `Saves`.

Loading that copy makes the plugin write `My Games/Skyrim Special Edition/ArgoniaCarry/ArgoniaCarry-<utc>.json`:
- the character: name, race, sex, level, 18 skills, 3 attributes, perks, spells;
- the quests: each with its stage, objectives shown and done, and whether it is completed;
- every item: count, what is worn, tempering, enchantment (a player-made one by its effects);
- the people dead and the map markers found;
- the day and hour;
- the face: head parts, morphs, parts, tints, hair colour, weight;
- where he stands.

`carry_plugin.sh fetch` brings the file back and checks it (`tools.savecarry.carry check`).

**Replay** (`carry_plugin.sh apply`): `tools.savecarry.carry replay` writes the apply file and stages it.
1. A new game starts. Once the player stands in the world, the plugin runs the file one line per tick, with waits
   between steps: quests, character, inventory, face, world, location.
2. Console lines run through the console's own compiler. Their forms are written `{XXXXXX:Plugin.esp}` and the plugin
   swaps in the running game's form id, so the load order is never guessed.
3. The plugin itself does tempering, enchantments, map markers and the face.
4. Every value is read back (PASS or FAIL) into `ArgoniaCarry-apply-<utc>.log`. The file's last line saves the game
   as `ArgoniaCarry-replayed`.
5. `carry_plugin.sh log` brings the log back and counts the results.

Not carried, because nothing on the console or in the plugin sets them: dialogue topics already said, emptied
containers, shouts and words of power. Each is a line of the trial 4 tally.

**Tested off the game**:
- `tools/tests/test_savecarry.py`: the ledger check; the state file the plugin's own writer makes
  (`skse/ArgoniaCarry/tests/sample_state.json`) checked and replayed; the replay equal to `sample_apply.txt`.
- `bash skse/check.sh`: the plugin's writer makes exactly `sample_state.json`, and its own reader takes every line of
  `sample_apply.txt` as the kind meant: the round trip between the plugin and tools/savecarry.
- `tools/tests/test_savecarry_files.py`: a save and a plugin made in the test and read back; the copy step on a fake
  folder, which it never writes.
- `tools/tests/test_carry_plugin.py`: the machine script, with the machine and the build stood in for.
- `skse/ArgoniaCarry/tests/test_carry.cpp`: the core, run by `bash skse/check.sh`.

## The walk that proves it (NEW-SHAPE)

On the play machine, after the full update, in a walk session he has asked for, on copies only.
`~/.argonia/carry/latest.json` (written by the update) holds the save's header and its gone list.

**Trial 1: his save loads on the new game files.**
1. `infra/gpu-box/carry_plugin.sh capture`, then start the game with the hand overlay and the machine's saves (the
   walk's own start, `-Hand -MachineSaves`).
2. At the main menu, Load, and pick the copy, whose name is the one `capture` printed.
3. Stand still for 10 seconds. Take one still. Read the HUD.
4. Read back by console: `player.getlevel`, and `player.getpos x`, `player.getpos y`, `player.getpos z`.

Prediction: it loads; the name, level and place match `latest.json`'s header. The HUD shows "Argonia: your
playthrough is written down."

Rules each outcome writes:
- It loads and matches: rule 1 stands as written, proven for this build.
- It does not load, or crashes: the crash log (`Documents/My Games/Skyrim Special Edition/SKSE/Crashlogs`) names the
  record. Rule 1 grows a check for that kind of record, added to `update_check` the same day.

**Trial 2: changed records under a running quest, and the gone record.**
1. In the loaded copy, for each quest in the fetched state (`carry_plugin.sh fetch`) with a stage above 0 and not
   completed, run `sqv <edid>` and record the stage and each script property's value.
2. Compare with the same quest in today's ArgoniaQuests.esp (`tools.questform.diff` of that quest).
3. Run `prid <the save's load index>8001A1` and record what the console answers.
4. Play one stage on by the quest's own act, or by `setstage` where the act is a fight. See its next objective shown.

Predictions, from the sources (not measured here):
- "existing properties won't get updated" when a script changes under a running quest
  (forums.nexusmods.com/topic/6293151-update-script-properties-mid-game).
- An update "CANNOT remove any properties or change what the properties are pointing to"
  (nexusmods.com/skyrim/articles/51935).

Rules each outcome writes:
- The save's old property values persist where the plugin changed them: rule "a running quest's script property is
  never changed or removed in place; a new value goes under a new property name". Its check is a property diff
  between the base and the tree in `tools.savecarry.compat`, landed the same day.
- The new values are seen: no rule.
- `prid` finds no reference and the quest goes on: removals are safe for his save; `gone.jsonl` stays a record only.
- The quest stops, or the console shows a leftover reference: rule "a record his save holds is disabled, never taken
  out". `update_check`'s gone list then stops counting as only a warning for that kind of record.

**Trial 3: the world's counted ids across a rebuild** (off the game, by the world-build lane, at the next
writing of the world file):
1. Keep the world file the play machine holds.
2. After the writing, run `python -m tools.savecarry.espids diff <old> <new>`.

Prediction: none moved outside the counted range 0x740000-0x7FFFFF.

Rules each outcome writes:
- "no record moved": the rule stands.
- Moved records: rule "the world's counted refs get registry ids". Its check is `espids diff` as a check of the `esm` step
  (`tools/newworld/worldfile.py`).

**Trial 4: the carry onto a new game.**
1. `carry_plugin.sh fetch`, then `carry_plugin.sh apply`.
2. Start a new game (`-Hand -MachineSaves`). Play the opening only as far as standing in the world.
3. Wait for the plugin's message box. Take one still where you then stand.
4. `carry_plugin.sh log`.
5. Open the inventory and take one still of the face. Compare it with a still of the face in the loaded copy from
   trial 1.
6. Open the map: see the same markers. Open the journal: see the same quests at the same stages.
7. Read one tempered item's name: the same quality word as in the copy, if he holds one.

Prediction: every PASS. The same place, face, journal and map.

Rules each outcome writes:
- All PASS: the carry is proven, and the update's report offers it.
- Each FAIL names its line. The cure goes in `carry.py` or the plugin, and trial 4 runs again.
