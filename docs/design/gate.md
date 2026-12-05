# The gates

There are two gates and nothing else. Each one guards against one kind of harm, has a time budget, and carries
only the checks that have a real fault to their name. Neither gate holds work back for anything else. A check that
only says the process is behind (a page not yet published, a file not yet regenerated) is never a refusal. The
tool cures it, or the lead does after the landing.

## The landing gate: `make land` (and `make check`)

This gate protects main from harm that is costly to undo. It must finish in under two minutes, every time.
`tooling/land_gate.py` holds it, and `tooling/lane_land.sh`, `tooling/place_land.sh` and `tooling/lane_commit.sh`
run it. It has six steps:

| Step | The fault it stops | Typical time |
|---|---|---|
| The no-assets guard | A game or mod file committed to our repository (decision 0003). This is the one fault that cannot be undone, because history keeps it. | 2 s |
| Ruff on the changed Python files | A syntax error or an undefined name, which breaks every tool that imports the file. | under 1 s |
| The tests beside the changed code | A broken tool. For a changed module `y.py` under `tools/` or `tooling/`, it runs the test files named after `y`, plus any changed test file. It runs at most 12 files, never the studio's browser suites, and never the whole suite. | 5 to 40 s |
| Our SKSE plugin's C++ tests, when `skse/` changed | A broken plugin. | 5 s |
| Each changed place's draft check (`--no-build`) | A place whose own files break its rules. | about 40 s a place |
| Every changed JSON, JSONL and YAML file parses | A data file that every reader would choke on. | under 1 s |

When a sick-Hist register (`story/data/sick-hist-*.jsonl`) or a place's `states.jsonl` changed, it also runs `python -m tools.places.sick_hist` (under 1 s); the deploy check runs it as the `sickhist` stage.

It never checks the following. Each belongs to the deploy check, or is not a fault at all:
- whether a page is published;
- cross-place consistency;
- the story stages;
- the built checks of places the change did not touch;
- whether a file generated elsewhere is current.

No configuration file forces a full run, because a full run does not exist.

Before landing, a lane runs `tooling/land_ready.sh <worktree>`. In seconds, without any gate, it:
- refuses a dirty tree;
- squashes merge commits;
- does a trial merge with main and names any conflicting files;
- runs ruff;
- refreshes generated files and commits them in the lane;
- builds any stale built check of a place the branch changed.

The lead lands lanes with `tooling/land_queue.sh add [--place] <worktree>`. The queue lands one lane at a time, in
order, so main never moves under a landing. Every refusal says, in one line, what to run.

## The deploy check: `make check-all WHY=deploy|phase-close`

This check guards a deploy from harm a player or the owner would meet. It runs once, before a deploy and at a
phase's close. Its budget is ten minutes on the build VM; measured on 2026-12-04, the stages total about five minutes (301 s). `tooling/deploy_check.py` holds it. A stage that passed
for this very tree is not run again, so a rerun after a fix runs only what failed or had not yet run (`--fresh` runs
every stage). A failing stage names the fault it guards against and the one line that cures it.

| Stage | The fault it exists for | Time measured | Evidence that it catches faults |
|---|---|---|---|
| assets | A game or mod file in our repository | 6 s | decision 0003; the guard refused commits twice in 60 days |
| skse | Our SKSE plugin's tested C++ broken | 5 s | the plugin's tests |
| refresh | Tables, wealth or the story digest behind their sources. This stage cures it: it rewrites the files, and the deploy commits them. | 44 s (under 1 s when current) | the "committed digest is current" and "wealth is current" tests failed 5 times in landings; they are now this cure |
| records | Two world records that contradict each other | 94 s | 45 commits in 60 days, among them the 54 findings of #80 |
| adaptation | A protected person killable; a quest's prerequisite or capacity broken | 7 s | 11 commits fixing what it named (MQ04 Pays-Late, BC02 stage 20) |
| questform | A quest record that does not compile to the quest form | 19 s | the quest build reads only what compiles |
| questtext | Player-visible quest text missing or broken | 70 s | 4 commits |
| reach | A quest no player can finish from a new game | 55 s | the paper game's strictness fixes (C1f) |
| pages | The owner's Atlas or story explorer not showing what is deployed | under 1 s | decision 0042's pages |

The deploy builds the plugin and reads it back itself (`infra/gpu-box/deploy.sh`). It also refuses any place
whose built check did not read the exact plugin it sends. Neither job is repeated here.

### What was removed, and why

- **The whole test suite (about 3,500 tests) is no longer a stage.** A test protects the code beside it, so it runs
  at landing whenever that code changes. Running every test before a deploy found nothing that landing had not
  already found, and cost 25 minutes.
- **Ruff over the whole tree** is gone: the landing gate lints every changed file.
- **`editsvalid`** is gone. No fault has been recorded against it, and the landing gate parses every changed data
  file.
- **The scoped gate's machinery** is gone: `gate.py`, its map `gate_map.toml`, its green stamps,
  and the browser suites' reach file. That machinery is what made a configuration change force a full run.
- **Tests that checked whether committed generated files were current** are gone: the digest, the place wealth and
  the proven stations. They failed a landing whenever main moved, not when code broke. The deploy's refresh stage
  now cures the same condition.
