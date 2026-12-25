# Quest forms in a clone: decisions and results

The brief is [cloud-quest-ids](cloud-quest-ids.md). Measured in a clone with no game files, 25 December 2026.

## Decisions

1. **A machine has the game when `Data/Skyrim.esm` is in its game folder.** `new_world()` asks the load order first,
   as before. Only when that fails and Skyrim.esm is absent does it read `tools/cloud_data/ids.jsonl`. A build machine
   whose load order cannot be read (a mod's plugin missing, say) therefore stops with the same error as before, and
   an old table never answers in its place.
2. **A key the table lacks is a row of `Kept.left`, not an entry in the list `form_faults` returns.**
   `provingground/stations.py` counts every entry of that list as a fault, and it is not a file of this brief. The row
   says what asked for the key, and "is not in the kept table: judged on the build machine".
3. **Every look-up is counted, not only the ones `form_faults` makes.** `compile.py` and `proven.py` ask the index for
   names and kinds with `.get`. A miss there is written to the same rows, so a form compiled without a name says so.
4. **Our own plugins' keys** (ArgoniaNWPlaces.esp, ArgoniaNewWorld.esm): one the table lacks is said like any other.
   One the table has is not judged by `form_faults`, which passes over it on the build machine too; the seed judges it.
5. **`gate` looks the index up before anything else.** The stations' check passes over a machine with no records, which
   would be an empty pass where the table is missing too. `check` stops in the same case.
6. **`gate`, `check`, `compile` and `proven` end on the count** when the table was read, whether they pass or fail. With the game
   present their output is the same as before.
7. **A key written wrongly** (`Skyrim.esm:034CDF`, reversed) is said as left too. Only the load order can call it a
   fault, and the build machine does.

## The quest tests (`pytest tools/tests -k quest`)

Before: 17 failed, 371 passed, 10 skipped. After: 4 failed, 384 passed, 10 skipped. These 13 now pass:

- `test_questform.py`: `test_compiles_a_record_once_its_people_are_placed`
- `test_questform_records.py`: `test_a_held_person_is_built_held_and_is_a_shape_of_its_own`,
  `test_who_took_the_player_on_greets_a_friend` (Vosh-Leera in mn02 and Nesh-Deeka in mn05),
  `test_a_promised_caught_fight_is_built_by_a_band_and_refused_without_one`
- `test_questform_views.py`: `test_every_main_quest_view_refuses_nothing`, `test_a_door_is_only_locked_or_unlocked`,
  `test_standing_in_a_place_is_refused_and_arriving_is_built`, `test_the_blocks_once_owed_now_fit`,
  `test_a_negated_flag_is_refused_and_a_counter_below_a_number_is_not`, `test_a_view_is_the_quest_its_id_names`,
  `test_a_speaks_first_line_opens_at_every_stage_its_topic_holds`,
  `test_a_general_topic_during_a_core_exchange_is_refused`

The four that still fail ask for no missing file. The committed files disagree with the tests:

| Test | What it meets |
|---|---|
| `test_questform_rumours.py`: `test_rumours_compile_with_their_tellers`, `test_a_rumour_of_no_place_person_is_refused` | both read the rumours of `newworld/story/quests/main/mn19.yaml`, which has none; mn02 and mn09 have some |
| `test_questform_sketch.py`: `test_buildable_examples_pass`, `test_the_power_words_are_stage_results` | the rule `_placement` in `tools/questform/rules.py` refuses the sketch's own door name (`storedoor` in the first), which is not a form key |

## The gate in a clone

`python -m tools.questform gate` runs over every form in 16 seconds and leaves 0 keys to the build machine: the table
has every record the forms name today. It ends red on 65 findings, all of them the stations' coverage (48 shapes no
station covers, the rest shapes a station covers and no quest uses). These are counted from the committed forms and
records.

`compile --world` runs to its end in 10 seconds with 0 keys left. The quests it says do not fit wait on places not yet
drafted, apart from `quest.local.gg01`, whose stage 100 ends the quest and does not show in the journal.

## Handed back

- The four tests above: their files are not this brief's.
- `python -m tools.cloud_inputs ids` in a clone would now rewrite the table from itself, and so drop rows and add none.
  It should refuse when `new_world()` returns a `baseindex.Kept`; `tools/cloud_inputs.py` is not this brief's.
- `python -m tools.questform.provingground.stations check`, run on its own in a clone, does not print the keys left to
  the build machine. `gate` prints them for the same forms. The cure is a line in `stations.py`, not this brief's file.
- The table is written by hand on the build machine, so a record first named after that is counted as left until `ids`
  is run there again.
