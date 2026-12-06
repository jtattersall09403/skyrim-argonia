---
name: quest-build
description: Take Argonia's quest records into the game - compile every form, check them as a set, seed the plugin with the one generic builder, round-trip it, read the built quests back and compare them with the designed forms to zero, run the quest and placement checks, recompile the generic scripts only when they changed, play the built quests on paper, post the owner's walk check and deploy when no stream is live. Use once a quest's dialogue has passed its paper playtest, and whenever a record that is already built changes.
---

# Building quests into the game

Before this: the written lines checked against their intents ([dialogue-write](../dialogue-write/SKILL.md) section 6). After this: quest-playtest on the built
plugin, then the owner's walk. The path is in [quest-system](../quest-system/SKILL.md); how a form becomes records is
[quest-form](../../../docs/design/quest-form.md) "How a form becomes records". No quest has a builder or a script of
its own: what goes wrong in a build is fixed in the record, or reported to the builder's lane, never worked round in
one quest. Every step runs on the build VM, the machine the agents work on, where the game data and the staged
load order are; the seed and the deploy run under `tooling/job_guard.sh`.

## 1. The forms, as one game

1. `python3 -m tools.questform compile --all --world --out out/<lane>/questform` (`--all` is the story database's
   staged quests, `--world` the new world's, MN01 onwards, by their YAML views; a world quest that does not fit yet is
   named and not written), then
   `python3 -m tools.questform check --set out/<lane>/questform`: each quest's own rules and the set's (each quest
   started one way, every stage another form names exists).
2. `python3 -m tools.questform.scenes check`: every place's scenes keep their rules, and each one's two speakers
   share an hour outdoors and awake (a scene that never could is named and left out of the game files; its cure is in
   place-routines).
3. `python3 -m tools.questform.directions check`: every sending stage has its `sends`, journal entry and written
   lines, and every teller topic its line (bookkeeping; the ways themselves were followed by the reviewer).
4. `make questform reach`: the gate's form check against `story/data/questform_owed.json` and every compiled quest
   walked to a completed ending. A quest that now fits leaves the owed list with `python3 -m tools.questform owed
   --write`.
5. Read each form's enemies (a creature, or a person the player fights) before it is built, against quest-write rule
   11: off until the stage or the arrival that needs it, out of reach of anything friendly, and among friendly people
   unhostile until his own line turns him (`speaker_hostile`). The read-back's `away`, `switch-cause` and
   `death-hostile` rules refuse the rest.

## 2. Seed the plugin

`tooling/job_guard.sh run seed -- bash tools/ArgoniaPlugin/plugin.sh seed`, then `tooling/job_guard.sh wait seed`.
The seed compiles every record that fits, builds every form into `plugin/Argonia` (Spriggit YAML, our source), and
makes every person of our places killable. The proving ground's stations are not in it: they
are seeded alone into `ArgoniaProvingGround.esp` by `plugin.sh pg-test` and deployed only for a walk
([block-test](../../../docs/design/block-test.md)). The seed runs `python3 -m tools.questform proven` on every form:
a shape no walk has proven is named with the station to walk, and once the proven set is strict the seed refuses it.

- **The new world's quests are built apart**: `tooling/job_guard.sh run quests -- bash tools/ArgoniaPlugin/plugin.sh
  quests [ids]` compiles each record of `newworld/story/quests/`, names every quest's refusal in one dry pass (fix
  them all, then run again), seeds `out/ArgoniaQuests.esp` over the new world's load order, reads it back, compares
  it with the forms to zero and runs the quest and placement checks and the proven set. A place's own ref (a cast
  person, door, key, or a thing the place already holds, such as a Hist in a state) is named `<place>:<its formids
  key>` and never placed again. An item or a creature is named by its form key in the new world's load order, found
  in the base index (`tools/questform/baseindex.py`): a mod's weapon or creature is the copy `ArgoniaNewWorld.esm`
  carries (an asset-only mod's own plugin is never in the load order), a creature the ecology's base for that kind and
  level. A new person names as its template a base the load order holds (a Skyrim.esm or ArgoniaNewWorld.esm NPC whose
  race, sex and kit fit), held at the form's fixed `level` and given the form's name; it takes no packages from its
  template; a template described in words is refused by the dry seed. Where the template's kit is wrong for the person,
  the placement names its own `outfit` (an outfit the load order holds; a place's people wear `<place>:otft:stock:<person
  id>`, so a hired blade of Helstrom can wear what Helstrom's people wear) and `weapons`, set on the built NPC and read back. Where only the hands are wrong, `weapons` alone keeps the template's outfit and inventory and adds the named weapons (and a bow's arrows, named as ammunition) beside them. A key is written `ID:Plugin` or `Plugin:ID`; the compiler reads both. The quest that opens the game names its
  start ref as `opening`. A cast person stands where the built places plugin holds them, indoors or out.
- **The places' scenes are built apart**: `bash tools/ArgoniaPlugin/plugin.sh scenes` seeds every place's town and
  arrival scenes into `out/ArgoniaScenes.esp` over the new world's load order (their speakers are
  `ArgoniaNWPlaces.esp`'s people, which loads after `Argonia.esp`), reads them back, compares them with their forms to
  zero and checks them; their form ids stay in `newworld/story/scenes/formids.json`.
- **The seed builds the whole tree**, so a lane seeds in its own worktree (main's quests and its own) and a lead
  seeds once more on the merged tree before deploy. Quests the lead has named as being rewritten whole (`rewriting`
  in `plugin.sh`) are left out when refused; every other quest's refusal fails the seed.
- **A refusal** is one line, `questform <quest>: <rule>: <what>`, and fails the seed (the
  [quest-form](../../../docs/design/quest-form.md) "refusals" list says what each rule means). Fix it in the record:
  a spot with no navmesh within 300 units is moved to a measured one (`bash tools/ArgoniaPlugin/plugin.sh inspect
  navnear:<x>:<y>:<z>`, `cellgrid:<cell>:<x>:<y>:<z>:<step>`), a `not-placed` thing at a new-world place gets its spot in the place studio's Quests layer (finalise writes it to
  the place's `quests.jsonl`, which the compiler reads as its `at`; an exterior spot on Aphon or Skeith Isle is
  written in the isle's worldspace at its numbers, by `tools/newworld/worldspaces.py`), a word that resolves to no record is corrected, then
  compile and seed again. `seed --refused-ok` only shows what else would build; nothing seeded that way ships.
- **The game files log** says where each person who speaks first stands and how far from the door, and names each person
  who stands with no navmesh near and will not walk. Read both.

## 3. Read the game files back

1. `bash tools/ArgoniaPlugin/plugin.sh check`: the plugin serialised back with no difference from `plugin/Argonia`
   (the Spriggit round trip), and every override read back.
2. `bash tools/ArgoniaPlugin/plugin.sh questform-read out/<lane>/built`: every form-built quest turned back into its
   form from the plugin alone.
3. `python3 -m tools.questform diff out/<lane>/questform/<quest>.json out/<lane>/built/<quest>.json` for each quest,
   to zero differences. A difference means the game files or the design is wrong: fix the one that is, never both.
4. `bash tools/ArgoniaPlugin/plugin.sh questcheck` and `bash tools/ArgoniaPlugin/plugin.sh placecheck`, and `plugin.sh quests`' start check (`queststarts`: every alias that is not
   Optional fills from the plugins the quest loads with, so the game can start the quest): 0 failures
   (every quest's stages, starts, endings, offers and doors; every person's alias filling alive or dead; every spell
   a quest teaches free of conditions tied to its own quest; every person on navmesh and not inside a static, every
   thing resting on its surface).
5. `bash tools/ArgoniaPlugin/plugin.sh inspect silent`: every person the plugin places has a line.

## 4. The generic scripts

The scripts in `papyrus/` (`ARG_QuestStages`, `ARG_Effects`, `ARG_LineEffects`, `ARG_AliasEffects`) serve every
quest; a quest's results are rows in their properties, so a new or changed quest needs no recompile. Recompile only
when a `.psc` changed (a new operation, a fix). First `python3 tooling/papyrus_compile.py check` on the build VM: it
compiles every script under `papyrus/` against the game's script sources in seconds and fails with the file, line
and error, so a mistake is found before the play machine is used (the gate runs it as `tooling/tests/test_papyrus_compile.py`
whenever `papyrus/` changes). Then `tooling/job_guard.sh run papyrus -- bash
infra/gpu-box/records_jobs.sh papyrus`, which compiles on the play machine with the Creation Kit's compiler and skips
an unchanged set; the compiler can exit 0 having written nothing, so the step fails unless every `.psc` has its own
non-empty `.pex`. A changed script reaches the game only in a new game: an instance already in a save keeps its old
code and property values. A changed script drops out of the proven set the shapes of every station whose built records
attach it, and a builder change those whose built records it changed; `plugin.sh pg-test` rekeys the stations on the
new game files, and the stations it names are walked again (below). A new operation gets its station in
`tools/questform/provingground/stations.py` (`stations write`, `stations check`, `plugin.sh pg-test`), and no quest
uses it before the owner has walked that station. Never compile or deploy while the owner streams.

### Proving a block

A block is proved at the proving ground ([block-test](../../../docs/design/block-test.md)), never by a real quest's
walk.

1. **Before building a quest**, run `python3 -m tools.questform proven out/questform`. Each line names a shape the
   quest uses that is not proven and the station that proves it. Ask for those stations' walk before the quest's
   own walk.
2. **When the owner has walked**, fetch the `ArgoniaProof-*.log` files from the saves pool and run
   `python3 -m tools.questform proven --record <logs>`. Commit `proven.json` with the logs' names.
3. **For each FAIL**, read its first mismatch and every check of that step in the log, and fix the block at its
   source: the builder, a generic script or the form's rules. Never fix it in the station. Then run
   `plugin.sh pg-test`, and the seed if quests use the block. Never run a world rebuild for this. Post the one
   station to walk again on a new game.
4. Repeat until it passes. Then the quests built on that block are walked as usual (sections 6 and 7).

## 5. Play the built quest

[quest-playtest](../quest-playtest/SKILL.md) moment 2: a fresh player on the read-back forms (`--source built`), graded milestone by milestone.
Commit `plugin/Argonia`, the records and the runs together, by path.

## 6. The agent's walk

Before the owner sees a quest, an agent walks it in the deployed game by hand, as
[agent-walks](../../../docs/design/agent-walks.md) "A quest's walk" sets out. The lane writes the walk plan from the
read-back form, one row per stage: the stage with its journal entry and objective text, the player's action, the
stand-in command that makes the game see that action (then the action itself done by hand), what must be seen on
screen, and what is read from the state. `setstage` is used only where no stand-in exists; that row says "untested:
setstage" and names the trigger it skips. Where the step is itself the test (a person speaking first, a door or
cage's prompt, a theft, finding a thing by looking, an exchange's order), the walker does it as a player would, by
hand, with no console line; the row says so. The plan also names the proving-ground stations that must be green first
(`python3 -m tools.questform proven`). The lead orders the deploy and the walk; the lane never walks. The walker films
the walk with `python3 -m tools.ingame.walkfilm start <walk id> --quest <quest code>` (a resumed walk with
`--continue`, its parts joined into one film); the film reaches the progress dashboard's "Quest walks" group and the
Atlas page of the place the quest starts in as the walk ends. The walk also takes the owed in-game checks of every place on its route
(each place's `STATE.md` in-game list and open fault rows), recorded against those places' rows, and its queue entry
lists those places (`walk_queue.py add ... --places`), as agent-walks "A quest's walk" sets out.

A fault the walk finds is a row of the in-game faults ledger, `python3 -m tools.ingame.faults add <place> ... --quest
<code>`. It is closed only when both are true:

1. its cure is seen in the game, from a still of a build that holds the cure (`faults state ... seen`);
2. its class can no longer reach the next quest: the skill that owns the step where it could first have been
   prevented states the right way, and a check catches it before the game (a `check_my_quests.sh` row, a form rule)
   or the block is proven at its proving-ground station. Record both with `python3 -m tools.ingame.faults teach
   <place> <id> --skill <the skill file> --check <the check>` (or `--block <station>`, or `--no-check "<why none can
   exist>"`).

`python3 -m tools.ingame.faults untaught` lists every seen quest fault not yet taught, and `faults churn` counts them.

## 7. The owner's walk check

Add the check to the phase's walk file in [phases](../../../docs/phases/README.md) and hand its text to the lead, who
posts it on the owner's issue it comes from (`tooling/owner_inbox.py --post check --on N`). In plain English, assuming no context: whether a new game is needed, where to
go (the place by the name the game shows), whom to talk to and what to do, what passing looks like (the line, the
journal entry, the marker on the compass and the map, every quoted word copied from the read-back forms), and how to
reply. The walk is real quests only, the fewest that prove what was built: compute from the compiled forms which of
the generic scripts' operations, triggers and conditions each step makes run, choose the shortest walk that runs
every operation any quest uses at least once (a console `coc` to a cell or `setstage` to reach a far step), and end
the section with a two-column table, operation and the step that proves it, naming the operations no quest uses.
The rest rests on the read-back, the comparison and the paper runs.

## 8. Deploy

`tooling/job_guard.sh run deploy -- make deploy`, then `tooling/job_guard.sh wait deploy`. It sends the plugin, its
ini, its SEQ file (the start-game quests, which a new game starts only when a SEQ names them) and the compiled scripts to the play machine, and refuses while a stream is live: wait for
the stream to end and deploy then. Stop the machines when done (`tooling/agent_stop.sh`).

The new world's scenes and quests go with the places layer in two runs. The one command that puts work on the play machine is `tooling/update_play_machine.sh`. Its first run,
`infra/gpu-box/places_deploy.sh --preflight`, is the game files check: it builds and checks everything on the build VM and
keeps the green build as the checked game files (its files copied with their hashes, the main commit and the checks'
results, under `~/.argonia/state/seals/<key>/`). `infra/gpu-box/places_deploy.sh` then copies the newest checked game files
onto the play machine as it is (`--seal=<key>` names another), whatever main has done since, checking only the hashes.
To update the play machine with newer work, run new game files check first.

## Finishing a change

A change to a quest, a quest form, a line, a proving-ground station or the quest builder is finished only when `tooling/job_guard.sh run <name> -- tooling/check_my_quests.sh`, run in your own worktree, shows every row ok: each quest read back and matching its design, and every check of the set green. The run gives any new form ids in `newworld/story/quests/formids.json`:
commit them with the change, since main's test never gives ids. The tests by kind of change are in docs/design/what-your-change-is-tested-on.md.
