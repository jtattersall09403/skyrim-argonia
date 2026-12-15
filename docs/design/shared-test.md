# The shared test: how main is judged (design note, 2026-12-15)

The owner, chat, 2026-12-15: "we are PLAGUED by this shared test slowing us down. Sort it out once and for all."
The full diagnosis with its tables is the lane's report, `~/.argonia/state/shared-test-128.md`.

## What made it slow, each measured


1. Two passes at once in one tree. Runs started 10:41:07 and 10:42:07 (pids 20350, 24852) both ran in
   ~/.argonia/wt/ready over one out/, each building the same files; the start's guard reads a pid file
   (job_guard) and missed the first. Every step ran twice against itself. Both verdicts are of a tree two
   writers shared.
2. The admission queue. The pass (needs 0 GB) waited 711 and 726 s "in turn behind" a research script; its
   scenes seed waited 802 and 165 s, and both quests seeds had waited 640 s with 10 GB available and load 3.4:
   the shared test is the background class and waits behind every never-measured lane script, which is charged
   9.6 GB. (The admission lane a1254b1c18be116a5 owns the tool; numbers passed to the lead.)
3. Lowest CPU class under load. The job runs at nice 19, CPUWeight 1, idle disk class. At load 28 to 45 the
   Argonia.esp build took 1,199 s against 113 s (and 9 s when kept); every second of CPU the pass needs is
   stretched by the load, so the cure is to need few CPU seconds.
4. A red main reruns everything on every landing. The pass compares main with the last READY commit; while main
   is red or owes anything, each landing (60 in two hours, most of them ledger rows) is "changed", the ledger
   skip never fires (it needs a ready mark on the commit before), a red step is never kept so it reruns, and the
   unit tests run for every change since the last ready commit, a set that grows.
5. Steps with no key at all run every pass: the table above, about 110 CPU s when nothing changed. Under
   cause 3 that is the 233 to 494 s "nothing changed" pass.
6. Keys wider than what the step reads. Scenes and quests are keyed on whole folders (newworld/story, story,
   newworld/places) and on Argonia.esp's bytes: a loading-screen fact, a rulings row, a plugin header line
   (RecordData.yaml) each remade 74 scenes and every quest (scenes 163 s and quests 153 s alone, measured
   yesterday; 2,891 s today).
7. Work done twice. The map data is made and the world map checked in the pass (markers --check) and again
   after it (map_check.sh). `dotnet build` runs before every tool call. The lane check already ran the unit
   tests the pass runs again.
8. One binary folder for every tree. out/tools is a link to the main tree's in every worktree and in the test's
   tree: each tree's `dotnet build` copies its own build over the one ArgoniaPlugin.dll (my first build here
   took 19 s and replaced main's), so trees with different C# rebuild in turn and a tool can start on another
   tree's binary between its build and its run.
9. Each quest tool is its own process and loads the whole load order again: seed, read-back, questcheck,
   queststarts for the scenes; seed, read-back and four checks for the quests; each waits its own turn in the
   admission queue (cause 2).
10. Serial where independent: the unit tests and the map check wait for the whole pass though they read none
    of its outputs.


## The design


- One pass per tree, by a lock on the tree itself (flock), never a pid file. A start that finds it held leaves
  a mark; the pass, when it ends, judges the newest main. A count of runs is not capped: one build folder has
  one writer.
- The judge is keyed by content at two levels.
  - Pass level: a digest of every tracked file the pass can read (game sources, tools, their declared output
    versions), with ledgers, tests and prose left out. Same digest as the last judged commit: the verdict, green
    or red, is carried to the new commit in seconds, before any lock or admission. Unit tests are judged from
    the last commit they were judged at (not the last ready one), plus the tests still red.
  - Step level: every command goes through one runner (tooling/steps.py) that keeps the step when the content
    of its declared inputs, and of every file its Python processes read last time, is unchanged; it records
    each step's wall seconds, CPU seconds, peak and why it ran. A step that ran though no input moved is a
    fault the runner reports, and a test fails on it.
- Scenes and quests cut off early: their forms are compiled first (seconds) and the seed, read-back and checks
  run only when the compiled forms, the talk, the form ids, the scripts or the views of the plugins under them
  moved. Argonia.esp enters as a view of its records (never its header).
- The C# tool is built once per content of its source and never before each call.
- The map is checked once.
- The unit tests and the map check run beside the pass.
- A red is pinned to its commit from the step's own record: the inputs that moved since the step was last
  green, and the commits that moved them.
- Readings: each run's row carries its kind, every step's wall and CPU, and the tick flags a run whose CPU is
  over its kind's measured figure, with the step.

