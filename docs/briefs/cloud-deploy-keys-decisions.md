# Decisions: three steps of the shared test read only what they use

## The rules that bind this work

| Rule | Source | At the end |
|---|---|---|
| "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible" | owner, #131, 2026-12-19 | met for the three keys |
| Only what a step is keyed on changes, never how it runs; nothing it reads is left out; where the code cannot settle it, the wide key stays and is said | the brief | met: "What each step opens" below |
| No step is keyed by a tool's source; the key that judges a step is the key that marks it | process-history, "do not go back to"; shared-test | met: one function each, as before |
| Two gates, nothing else | owner, 2026-12-04 | met: no new gate |
| A change to how work is checked adds its row to process-history in the same commit | CLAUDE.md | met |
| No duration is guessed | owner, 2026-12-08 | met: no time claimed; three real commits are the build machine's to time |
| Touch only the files the brief gives | the brief | met |

Read whole by me: the brief, CLAUDE.md, rulings-for-current-work, staleness, what-your-change-is-tested-on, shared-test,
cloud-shared-test-decisions, the docstring of `tools/cloud_inputs.py`, and the code named below. Of process-history I read
the head, the last rows and the headings, not every row.

## Decisions

1. **The faces hold the plugin's records of people and faces, by type.** `faces.face_records` reads the plugin's bytes as
   `plugin_parts` does for the borders, the scripts and the quests. A type is in when the dump's list of people or the
   bake's copy takes it. A person's record is held without the fields that the bake's copy clears and the dump's face
   columns do not use. A field the list does not know stays in, so an unknown one errs wide.
2. **A person's row in the plan is held by the six fields that `faces.py` reads.** Their packages and hours were in it.
3. **Form lists and texture sets stay whole.** The bake's dry check copies each one and follows its links, so a new form
   list at a place can truly change its verdict. A place change that adds one still runs the step.
4. **The quests' check holds the sum of the plugin's bytes.** It reads the plugin's walking mesh and every placed thing,
   so nothing narrower than its content was tried. The path was the only fault.
5. **A seed holds the people whom its own texts name.** The C# asks of each line whether it says a person's name, and
   takes the name for a topic about that person. The digest takes a person when each word of the name is anywhere in the
   seed's texts, which is wider than the C#'s whole-word test, so a name running over two rows is not missed.
6. **The scenes' texts are their forms and the places' talk, the quests' their forms.** `HeardRows` runs over the forms of
   the plugin being built. The rumours' forms go through `Talk.Rumours`, which looks up no name.
7. **The judge still learns that the seeds read the people sources.** `judged.py` finds a step's files in its key's
   listing. With the folder gone from it, a name changed at a place not yet drafted would have started no pass, though a
   quest says it. The listing holds the folder; the key does not. My first form listed the files, and a test showed that a
   file added while a seed was kept was missed.
8. **A deploy of named quests (`DEPLOY_QUESTS`) keeps the people sources whole.** It compiles its own forms inside the
   step, after the key is made.
9. **The digest of the people is written in `places_deploy.sh`.** A module of its own is not among the files given.
10. **Three tables that the seeds read and no key held are now in it.** My reader found them. They are small, and one
    commit has touched them.
11. **My reader's findings.** Given the three keys and no reasons, it found no real input lost. Two things it named are
    cured: the tables above, and a name that is no text, on which the C# stops and which the digest passed over. One
    consequence stands: a red of the quests' check in the early run is said again in turn and not tried again, which is
    the rule of `steps.py` for every step (a red is cured by a change).

## Lane check here

`make land GATE_BASE=origin/main` stops at `tools/tests/test_places_variant.py`, red on main: it names
`tools/places/check.py:2814`, `kit_ground.py:75`, `kit_lights.py:187`, `placing/streets.py:82` and
`tooling/rulings_ledger.py:54`, none changed here. `test_dead_paths.py` is red on main too, for files that other briefs name and that are not written yet. The other tests the change reaches (29 files) were run by hand. Every
test of `test_ready_build.py` passes. 24 in other files fail, and the same 24 fail on the commit this branch began from,
most for want of the build machine's Python packages and tools.

## Handed back

- The timing of three real commits: a piece at a place, a pass that makes a place again, a person's backstory.
- Main's own red above, for the lanes that own those files.
- The faces hold no input for the player's own files (the source faces in the mods, the base plugins), nor the seeds for
  the mods' plugins and models. A mod update that changes one of them runs neither. It was so before. The cure needs the
  mods' install record read by path, which only the build machine holds.
- At the merge the copied face's stamp (`stamp_of`) lost the tool's whole source: it holds the source face, the person and
  the tool's `VERSION`, raised when a copy would come out different. The first pass after this makes every copy once; an
  edit of `faces.py` makes none after that.
- The three keys have a new form, so each step runs once more on the first pass.

## What each step opens, and the line that reads it

**Faces** (`faces build`, `faces check --before-bake`, `faces whole`, the C# `faces` verb):

| What | Read at | In the key |
|---|---|---|
| the places plugin, through the dump's people: form key, `face_from`, `face_sig`, race editor id, sex, outfit items | `tools/places/faces.py` `_dump`, `plan`, `_full_head`; `Dump.cs:111`, `:131`; `People.cs` `FaceSig`, `FaceFrom` | `face_records` |
| the same, by the bake's dry copy: head parts, texture sets, colours, form lists, classes, people, and the races, armour, addons and voices they lead to | `Faces.cs` `Copy` | `face_records` |
| the world file | `faces.py` `_dump`; `Faces.cs` `Run` | whole, as before |
| `build.json`, each place's `plan.json` | `faces.py` `gather`, `whole_said`; `foes.py` `faced` | `inputs`, by place and by the six fields |
| each place's people source: id, race, sex | `faces.py` `_rows`, `plan` | `inputs` |
| the faces folder with `stamps.json` and `bake.json` | `faces.py` `_stamps`, `build`, `built_findings` | its manifest, as before |
| `newworld/sources/looks/race_parts.json` | `faces.py` `place_findings` (`looks.load_parts`) | in no key, before or after: its findings are printed and judged by each place's own check, never by this step |
| the player's own files: the source faces, the mod order, the base plugins and `Argonia.esp` as masters | `faces.py` `build` (`resolver.read`); `assets/resolve.py`; `Dump.cs` `Run`; `Faces.cs` `Run` | in no key, before or after: handed back |

**The quests' check against the built places** (`plugin.sh quests_world`):

| What | Read at | In the key |
|---|---|---|
| the forms | `worldcheck.py` `reach_findings`; `startstate.py` `load` | `forms_of` |
| the places plugin, and its dump | `tools/places/check.py:416` to `:436` | `plugin_sum` |
| each place's plan, quest rows, people, rooms and arrival; the quests' records; the world's walking mesh and the database's tables | `check.py:415`, `:393`, `:445`; `worldcheck.py` `staged`, `reach_findings`; `quest_spots.py` `records`; `teleports.py` `arrival` | `--reads` (what its Python opened) and `--names newworld/places`, as before |
| the game's load order in `~/.argonia/state/loadorder.json` | `startstate.py:161` | in no key: `steps.py` leaves state files out by rule |

**The seeds** (`plugin.sh scenes`, `plugin.sh quests`):

| What | Read at | In the key |
|---|---|---|
| each people source: id and shown name | `Talk.cs` `PeopleNames`, called by `Talk.Place` (scenes) and `QuestForm.cs` `HeardRows` (both) | `people_of` |
| the talk: `topics.json`, `implies.json`, each `.tsv` | `Talk.cs` `Place`, `ReadBack` | whole, as before |
| the forms, the rumours' forms, the windows | `QuestForm.cs:125`; `SeedForms.cs` `Run`; `Talk.cs` `LoadWindows` | as before |
| the places' form ids and factions | `Talk.cs` `PlaceFormIds`, `Factions` | `ids_of`, as before |
| the service gates and `place_give.jsonl`; the magic patch; the scripts | `ServiceGate.cs` `Load`, `KindOf`; `QuestCheck.cs:742`, `:757`, `:801`; `QuestStarts.cs:110` | whole, as before |
| the story's tables `faction`, `item`, `item_asset_record` | `QuestForm.cs:740`, `:784`; `QuestFormRead.cs:1064`, `:1067`, by `QuestKit.cs` `Rows` | whole; in no key before (decision 10) |
| the game's and the mods' plugins of the load order, and their models | `SeedForms.cs` `Run`; `Surface.cs` | in no key, before or after: handed back |
| the two plugins under it, the world file | the load order | `view`, `argonia_view`, the file, as before |
| what the Python of the step opens | `tools/questform` `check`, `diff`, `proven` | `reads_of`, as before; a people source it opened would be there whole |
