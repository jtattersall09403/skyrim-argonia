# The shared test: how main is judged

After every landing one job judges main: are the game files the update would copy whole and checked, and is every
unit test the changes reach green. It never blocks a landing. This page is how it works and how to add to it; the two
gates round it are in [gate](gate.md).

## What runs, and when

`tooling/land.sh` starts the job `ready-build` (`tooling/ready_build.sh --start`). The job works only in its own tree,
`~/.argonia/wt/ready`, and starts from the state folder, so the main tree is levelled while it runs.

1. **One pass at a time.** A pass takes the lock `~/.argonia/state/ready-build.lock`. A landing that finds it taken
   leaves a mark and ends; the running job, at the end of its pass, judges the newest main once more. So there are
   never two passes, and a queued landing is always judged as the newest commit, never one by one.
   A landing that moves something a pass reads stops the job's pass at work and starts one of the newest main; the
   steps the stopped pass finished stand by their keys. The update's own pass is never stopped.
2. **Nothing a pass reads moved: no pass.** `python3 tooling/judged.py digest` is the content of every tracked file a
   pass can read, with the world file's size and time. Left out: documents, skills, tests, walk ledgers, and every
   tool's source. A tool's source is left out because no step is keyed by it: a tool change that bumps no version in
   `tools/output_versions.json` remakes nothing, so it takes the verdict of the commit before it and costs only its
   unit tests; the bump moves the versions file, which is content, and the pass then runs the steps of that version.
   The judge's own scripts (`judged.py` `JUDGE`) stay in. When the digest equals that of the commit last judged
   (`state/judged.json`), that commit's verdict stands for the new one, green or red, and the line says which commit
   was judged. A green verdict is carried only while its checked game files are whole (a file not rewritten since it
   was last read is not read again). This takes no memory admission.
   When the digest has moved by sources alone (`newworld/sources/`, the tables made of them), the steps' own records
   are asked which of them read what changed (`judged.py selects`): none, with every place current, and a green verdict
   stands in the same way.
   Each step's record is its key's listing. Two keys hold a part of a file or a sum in place of a path, and say so
   there: the quests' check against the built places, the places plugin by its content wherever it
   stands (`places-plugin.sum`); the scenes' and quests' seeds, the names of the people their own lines say
   (`scenes-people.txt`, `quests-people.txt`), with the folder `newworld/sources/people/` in the listing, so that a
   change to any person is still a pass and the keys then choose its steps.
3. **Otherwise the pass**: `infra/gpu-box/places_deploy.sh --preflight`, every step whatever an earlier one found,
   each red in one table. The unit tests the changes reach run beside it, from the commit the tests were last judged
   at, with the tests still red then (`state/tests-judged.json`). A test still red is not run again while nothing
   that could cure it has moved (nothing a pass reads, nothing that reaches it, not the test itself): its red is said
   again.
4. **The verdict.** Game files green: `state/copyable.json`. All green and nothing owed: `state/ready.json`. Red: one
   notice and one wake with the red rows, and a row in `docs/red-lessons.jsonl`.

The job is a job like a lane's: its heavy steps queue for memory in the ordinary class and it runs at an ordinary
job's processor priority. For the update of the play machine (`READY_FINAL=1`) it is first in both.

## Every step has a key

A step runs only when the content of what it reads has moved. A key holds content, never code: a tool's code enters
only as its step's declared output version in `tools/output_versions.json`.

- A step of the places, the scenes, the quests and the made files is keyed in `infra/gpu-box/deploy_keys.sh`
  (`input_key`, `key_fresh`, `key_mark`).
- Every other command of the pass goes through `keyed <name> --version <step> ... -- <command>` (the same file),
  which is `tooling/steps.py run`. Its inputs are what you declare (`--in` a file, `--tree` tracked files under a
  path, `--dir` every file of a folder outside the repository, `--env` a variable) and, with `--reads`, every file its
  Python processes opened the last time it ran green.
- A new file is never hidden by "what it read last time": the key also holds every folder listing the step made (a
  new place in a listed folder moves it), every file it looked for and did not find, and, with `--names <path>`, the
  set of file names under that path (for a step that only tests whether a file is there).
- The scenes and the quests read the two plugins they stand on as views, never bytes: `tools/questform/places_view.py`
  for the places plugin and `tools/questform/argonia_view.py` for Argonia.esp (its records and masters; never its
  header or its loading screens).

- The scenes and the quests are compiled to their forms first, alone (`scenes-forms`, `quests-forms`: seconds, no
  load order), and each seed with its read-back and checks is keyed on those forms' content, the two views, the world
  file, the talk, the form ids, the scripts and what its Python checks opened last time (`with_reads`, `reads_of`).
  A change of the story's records or a place's files that compiles to the same forms seeds nothing. The quests'
  checks against the built places are their own step (`quests-world`), keyed on what they read.
- The key that judges a step is the key that marks it: one function computes both (`scenes_in`,
  `quests_in`). Two spellings of one key never match, and the step then runs every pass.
- The faces have no key: a face is made once, with its person, and every pass checks each made face against its record
  (`tools/places/faces.py`, about a second; docs/design/appearances.md, section 5).
- A file over a megabyte is read once: its sum is kept by its path, size, time and inode (`file_sum`,
  `tooling/sums.py`), for the world file, the plugins and the made files' folders.
- Whether a step is due is asked by content, never by a file's time: a checkout sets every file's time to now.

- A step that failed is red as it was, its lines said again with no run, until one of its inputs moves: a red is
  cured by a change, and the change moves an input.
- A file under `~/.argonia/state` or a scratch folder is never an input: results and ledgers there change with every
  run. The one exception is a digest the key function itself writes from the step's real inputs just before keying
  (`plugin_sum`, `people_of`). A file a step reads from two places in one pass (built,
  then its staged copy) is keyed by such a sum: `--in` of the file holds its path, and the step would run twice.

The C# tool is built once per content of its sources and found by `tools/ArgoniaPlugin/bin.sh`; no step builds it.

## Adding a step

1. Give it a row in `tools/output_versions.json` (version, why, the code that makes its output).
2. Call it through `keyed` with its declared inputs; add `--reads` when it is Python and `--names` for each folder
   whose new files it must see. Declare the narrowest input that reaches the output: never a whole folder of places
   or a whole table when the step reads a part. Where it reads a part of a file (a place's people in its plan), give
   the tool an `inputs` command that prints a digest of that part and key on its output, as `faces inputs` does;
   docs/design/staleness.md says what is ever written or checked again.
3. Give it a test that changes one input and sees the step run, and changes nothing and sees it kept
   (`tooling/tests/test_steps.py` is the pattern).
4. Replay it on a scratch tree, never on main's stamps: `python3 tooling/shared_test_replay.py setup <dir>`, then
   `pass <dir> <label>` twice with nothing changed. The second pass must run no step (its line says `ran: nothing`)
   and cost about what `tooling/shared_test_expected.json` gives for "a pass, nothing remade". A step that ran with no
   input moved has a volatile input (a cache, a log, a lock, a time): take it out of the step's inputs. Then commit
   one change of the kind the step reads in the scratch tree and pass again: only that step runs.

## Reading a run

- `~/.argonia/state/shared-test-runs.jsonl`: one line a run (commit, start, seconds, seconds waiting for memory,
  processor seconds, the kind of change, each part's wall, wait and processor seconds, each step remade and why, each
  step that ran with no input moved, verdict).
- `~/.argonia/state/ready-build.steps.jsonl`: one line a step (ran or kept, the inputs that moved, seconds, peak).
- The tick's `shared_test` reading (`python3 tooling/run_summary.py --over`) lists each run over its kind's expected
  processor seconds with the part that cost most, and each step that ran unmoved. The expected figures are measured
  runs in `tooling/shared_test_expected.json`; a kind with no measured row is not judged.
- `~/.argonia/jobs/ready-build-runs/ready-build-<commit>.trace`: every shell command of the pass with its start
  time. `python3 tooling/step_trace.py <trace>` lists the script lines that took the most wall time; the run's row
  holds the worst six (`slowest`).
- Processor seconds say what a step costs; wall seconds say how loaded the machine was. Judge a step by the first.
  A step whose wall time is many times its processor time is waiting on the disk or on memory: read
  `/proc/pressure/memory` and `/proc/pressure/io` at that moment before changing the step.
