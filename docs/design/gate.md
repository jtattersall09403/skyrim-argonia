# The gates

There are two gates and nothing else: the lane check, before a lane lands, and the deploy check, before a deploy.
Each one guards against one kind of harm, has a time budget, and carries only the checks that have a real fault to
their name. Main itself is checked after landing, never before. Landing rebuilds nothing, rechecks nothing and waits
on nobody (owner, #117, 2026-12-05: "do absolutely whatever is necessary ... to clear this bottleneck").

The blackout trial is on by the owner's word (chat, 2026-12-15: skip "all of the automated, regular test runs") while
`~/.argonia/state/blackout` exists: the lane check keeps only the no-assets guard, the check that nothing of another lane's is undone, data parsing, every maker (below),
the whole draft check of a place's first landing or new cell, the build's own two stock rules at a place whose stock, people or things changed, the world's walking mesh made again in one block when code that makes it changed, the word a lane owes for each change to the code of a place's kept walking mesh, and the records plugin built and read back, the shared test does not start, a full update builds every game file from main's newest commit with the checks skipped (`tooling/update_play_machine.sh --build-only` for the build alone), and every skipped step is logged for `python3 tooling/blackout.py
audit`; `python3 tooling/blackout.py off` turns it off and every check here runs again (ruling F-blackout-trial).

## The lane check: `make land GATE_BASE=origin/main` (and `make check`)

This check runs in the lane's own worktree, beside other lanes, before the lane lands. It must finish in under two
minutes and prints each step's seconds. `tooling/land_gate.py` holds it. `tooling/lane_commit.sh` runs it for a
main-tree commit. When it is green on a clean tree, it stamps that tree as passed (`land-gate.json` in the lane's git
folder).

| Step | The fault it stops | Typical time |
|---|---|---|
| The no-assets guard | A game or mod file committed to our repository (decision 0003). This is the one fault that cannot be undone, because history keeps it. It reads what the branch adds to main (`no_assets.py --since origin/main`): every file each of its commits wrote, one a later commit deleted too, and every staged, changed or untracked file not ignored. The whole tree is read by the deploy check, and here when the branch changes the guard or its allowlist, or the base is not known. A file over 1 MB passes only by its line in `tooling/guards/allowlist.txt`, except a place's own row files (`refs.jsonl` and `ledger.jsonl` under `newworld/places`), which grow with the place and are judged row by row: each row parses, carries what a row of ours carries, and is too short, in bytes, in unbroken words and in numbers, to hold a model or a texture. A refusal says the file, the line and the reason. A new row file that outgrows 1 MB is added to `ROWS` in `tooling/guards/no_assets.py` with its limits measured, never to the allowlist. | 0.2 s of processor |
| Ruff on the changed Python files | A syntax error or an undefined name, which breaks every tool that imports the file. | under 1 s |
| The tests beside the changed code | A broken tool. For a changed module `y.py` under `tools/` or `tooling/`, it runs the test files named after `y`, plus any changed test file. It runs at most 12 files, never the studio's browser suites, never a test marked `deploy`, and never the whole suite. | 5 to 40 s |
| Our SKSE plugin's C++ tests, when `skse/` changed | A broken plugin. | 5 s |
| A changed place's files in canonical order | A place whose files the draft check's round trip refuses. The tool reorders them, and the lane commits them. | under 1 s |
| Each changed place's changed rows (`python -m tools.places.lanecheck <place>`) | A place row this branch changed that breaks a rule. It takes the rows changed since the merge base, runs only the draft check's rules those rows reach (seat, lights, signs, ways, doors of the changed spaces, life, glaze, promises, and stock: the owner's rules on goods, read from the stock and people sources and the place's refs), and runs any rule that found something once more on the merge base's own files (from git). A finding the merge base already has is main's: printed apart with the last commit that touched the place, written to `~/.argonia/state/mains-findings.jsonl` for the owner of that change, never blocking; each tick runs the one rule a row came from over the one row it cites on main (`lanecheck --mains`) and clears it when it is gone. | seconds to about a minute and a half for Helstrom (measured below) |
| The heaviest view of a changed place built from a kit (`lanecheck.heavy_view`, `python -m tools.kits.view_cost <place> --against <the merge base's files>`), when its outdoor things or street blocks changed. | A street dressed at more draws, triangles or textures than Skyrim's heaviest walled city has in its heaviest view (2,890, 920,295 and 364). A place already over one of them on main is held to its own figure there. | about 20 s a city |
| A place's first landing, and one that takes in a world cell the place did not carry: its whole `draft check` (`owes_whole_check` in `tooling/land_gate.py`), planned with only the places that write one of its cells or whose walking mesh or ground joins its own (`build.beside`, `navgroup.group`, `neighbour_land.ground_group`). When one of those fails to build, the lane did not change its files, and it fails the same on the merge base's files, the failure is main's: printed apart with its owner, written to `mains-findings.jsonl`, and the place is built and judged without it, never red for it (`tools/places/set_aside.py`). A neighbour that builds on main's files and not on the lane's is the lane's own red, by name. The place's own findings are attributed like a changed row's (`tools/places/draft/whole.py`): one the merge base has too, on a row the lane did not change, is main's and never blocks. It runs under the blackout trial too. | A cell two places both change, which stops every place's write from main, and the faults of the whole place no changed row shows (Nenria: 52 problems on main after a green lane check, every write stopped for six hours). A pass is kept for the place's files as they are. | the whole check's minutes, only for such a landing |
| Nothing of another lane's undone (`tooling/guards/undoes.py`), in the lane check and again in `land.sh` over the newest main. It runs under the blackout trial too. | A file the lane brings back to a version main left in the last two days, or deletes though main changed it in those days (27 files of two lanes under one commit, a6ccda761, 2026-12-24). What is meant is said by `Undoes: <path, or folder/> - <why>` in a commit message of the lane. Files a tool writes again (form ids, world tables, the digest) are not read. | under 1 s |
| The build's own two stock rules (`stock_stops`: `python -m tools.places.stock.rules --stops <base> <place>`), at each place whose stock source, people or things changed. It runs under the blackout trial too. | An owner the build does not know, or a stock row whose chest is gone or opens for nobody: either stops the place's plan, and the play machine's update an hour in (Helstrom's hide piles, Gideon's six tables, 2026-12-24; its two chests of a refurnished room, 2026-12-25). What the merge base already had never blocks. | about 1 s of processor a place |
| The word owed for changed mesh code (`mesh_stated`: `python3 -m tools.places.meshcode`), when the lane changed a file whose code makes a place's outside walking mesh (`made_by` in `tools/output_versions.json`). It runs under the blackout trial too. | A kept walking mesh that stands though its code now makes another: it is kept by a declared version, which only `meshcode bump` or `same` states anew. Another lane's unsaid file is printed as main's and stops nobody. Its refusal names each file, the function and the changed lines. | about 4 s |
| The world's walking mesh by the changed code (`walking_mesh`: `python -m tools.navmesh against`), when `tools/navmesh/` or what it reads the ground with changed. It runs under the blackout trial too. | A cell of the world that comes out unlike the world's own, in a block beside outpost m13: every place's mesh is joined to the world's, so one stops every place's plan (a collision reader, 2026-12-24). | about 20 s of processor, 1 GB |
| The world tables (`newworld/story/data/db`), when the lane changed one of their sources | A reader (a quest brief, a talk brief, the promises check, the explorer) reading tables older than their sources. The tool remakes them and the lane commits them. | about 1 s of processor for people, stock, needs, ties, building styles or block scores (their own loader alone); about 6 s for any other source |
| Every settlement has a way (`tools/newworld/roadnet.py check`), when the lane changed a place, road or travel source | A fort or settlement with people that no road, travel stop or marked way reaches, or two neighbours no road joins. It reads the remade tables. | 2 s |
| The story digest (`story/design/world`), when the lane changed the database, its schema or the generator, or the tables were just remade | A digest behind the tables. The tool remakes it and the lane commits it. | 2 to 6 s |
| The block-shape tally, when the lane changed a main-quest record, `planned.json` or the tally | A stale `tally.json`. The tool remakes it and the lane commits it. | 2 s |
| The stock rules at every place (`python -m tools.places.stock.rules`), when the lane changed a stock rule, `reach.json`, `items.json` or the materials | A rule or a retiered item that some other place's goods now break. | about 40 s, most of it waiting; 10 s of processor |
| Every changed JSON, JSONL and YAML file parses | A data file that every reader would choke on. | under 1 s |

One landing command runs at a time in a worktree: `make land` and `land.sh` hold the lock `land.lock` in the worktree's
git folder, and a second one ends at once, saying which holds it. A step that commits, and the stamp, first ask that HEAD
is the commit the check read and that no rebase is under way (`head_stands` in `tooling/land_gate.py`); else nothing is
committed and the check is red.

Each step is a check or a maker. A **check** judges and writes nothing that is committed; the blackout trial skips and
logs it. A **maker** writes committed files that other things are built from, and judges nothing: the place files in
canonical order, the world tables, the story digest, the block-shape tally. The makers stand in one function (`makers` in
`tooling/land_gate.py`), run the same whether checks are on or skipped, and each runs only when the branch changed or
deleted one of its sources. In a lane they commit what they made; in a main-tree commit they say once which files go in
with the sources. After `land.sh`'s rebase under the trial, a maker runs again only for a source main changed too. A new
step that writes committed files goes into `makers`, never among the checks; one that would judge as well is split.

A file made whole from others (the story digest, the block-shape tally) is `merge=remade` in `.gitattributes`: the
rebase keeps one side's copy without a conflict, and after it the maker writes it again from the merged sources when
both the lane and main had changed it. A new made file with a stamp, a count or a tally in it gets the same line.

The place step, measured (processor seconds and peak memory, through the admission):

| Branch | Rules run | Time | Peak | What a further cut would take |
|---|---|---|---|---|
| Helstrom, its seven states of 2026-12-19 | the rules each state's rows reach | 16 to 35 s | 0.9 GB | none needed |
| Gideon, a branch changing door rows in all 62 rooms (the kit intake), doors alone | doors | 80 s cold, 40 s warm | 3.1 GB | the memory is the run's model meshes (691) and their search trees, not posed clouds (4 MB); releasing models by area or keeping their points at half precision. Positioning only points near each door gave the same 71 findings at 61 to 65 s and 2.9 GB: not taken. Kit places no longer change door rows after intake. |
| Gideon, the kit ground (27 cells) and two beds moved (c26fb63d2's parent) | before: every rule over the whole place (place.json's seat stamp `ground` reached every rule); after: seat, signs, ways over the 1,768 refs near moved vertices, the two rooms' rules | before 1,792 s wall, 4.4 GB (signs 887 s, doors 126 s); after 16.6 CPU s, 0.66 GB, PASS | | the stamp is bookkeeping (QUIET_KEYS); a land row reaches only refs within 2,048 units of a vertex whose summed height moved; kit doors and signs at their intake pose are not judged |
| Gideon, all 88 sign pieces changed, signs alone | signs | 112 s | 0.65 GB | none taken |

When a sick-Hist register (`story/data/sick-hist-*.jsonl`) or a place's `states.jsonl` changed, it also runs `python -m tools.places.sick_hist` (under 1 s).

A place's promise row says a quest's text by its reference (`MN04 stage 40 journal`, `MN04 topic <id>`), never by a
quoted copy (`tools/places/promises.py`): a quest lane may reword its text and no other lane's place goes red; a quest
that stops speaking of the place drops the reference, and the row that said it fails.

A draft check's place rows are kept on disk (`tools/places/draft/rowcache.py`, under
`~/.argonia/state/draft-rows/`) beside the stamp of every file they opened, every directory they listed and every
module they ran: a repository file by its content, any other (the bundles, the player's files) by its size and time.
The people files are read only where a place row asks for them, so a people, promise, stock or talk change never
reruns the place rows. Every lane and every worktree share the one store: the first draft check of a changed place
makes its rows for every lane after it. The caches the place tools
keep by their own content keys (meshes, shapes, footprints) are not inputs.

Nothing in the lane check builds a place or a plugin, and no step before landing builds or checks a whole place. A
place agent runs the lane check's own place step after each hand change (`tooling/check_my_place.sh <place>`), so a
fault is seen the minute it is made; the place's game files and every built check run after landing, in the shared
test, and a red there is carded to the lane that made it. `tooling/check_my_place.sh <place> --whole` builds and
checks the place in the worktree for a lane that wants that first; it is never a condition of landing. Each built check is stamped with the content of the files it
read, and each of the eighteen checks with its own code, so an edit reruns only the checks that read what changed:
a promise row reruns the promises check, and nothing else. A file no build reads (a draft-check row's `*_owed` file,
the time log, rulings rows, form ids) never makes a place stale.

An edit of the world never touches a place, so no branch waits for one. `newworld/sources/built_world.json` and `world_edits.jsonl` are an edit's to write:
where a branch changes them, the lane check holds them to the world as it stands (about 5 seconds). Every red lane check is written to `~/.argonia/state/lane-reds.jsonl` with its
cause (own work found late, main moved, tool), and a lane's second red of a day is owed at the tick until the lead
accepts the change that stops that cause (`tooling/lane_reds.py`).

A test file the shared test recorded red on main (`state/tests-judged.json`) is not run by a lane that did not change
it: the lane check says so and goes on; main's red is the shared test's to report and its cure a lane of its own.

## What a commit names

The commit-msg hook (every worktree; `bash tooling/guards/install_hooks.sh` installs it) refuses a message with a cure
line missing, and prints the line to paste, including the verbatim `Caused-by:` quote.

Every card your change fixes is named in its commit message, `Cures: <card>` (for example `Cures: fault:<place>:<fault id>, ask:<slug>`); the landing marks it fixed when it reaches main. A card you started that this change does not fix is named `Open: <card> - <why it stays open>`: the board reads it fixed, unproven, waiting for the walk, from that landing on, so where more work of yours follows, mark it taken again (`python3 tooling/work_status.py start <card> --by "..."`) and it reads being fixed; where no change can come before the walk judges it, say so with `python3 tooling/work_status.py judge <card> --why "<what only the walk shows>"`; a change that works on no card of the board says `Cards: none - <why>`. `make land` refuses a change that names nothing. A walk row you add for what this change itself made (`faults add --unseen --origin new-scope --earlier <the card this change works on>`: a hatch, a door, a room for the walk to judge) is a check of that card, never a card of its own, and is fixed by the change that adds it: the landing marks it waiting for its walk, and nothing more is run for it. Name it `Open:` only when part of what it checks is still to be made.

## Landing: `tooling/land.sh <worktree>`

The lane's own agent lands it, in seconds. There is no queue and no runner.

1. It refuses unless the worktree is clean and its HEAD's tree carries the lane check's green stamp, or differs from the
   stamped tree only by files no check reads (`UNREAD` in `tooling/land_gate.py`: a place's stated figures, time log and
   notes). It commits the figures and the check's own output itself.
2. It fetches and rebases onto `origin/main`. Ledgers and append-only logs merge by their rows' ids (`.gitattributes`; the skill
   `place-lane`, Ledgers at a rebase), so two lanes' appended rows never conflict; their readers order rows by their own time stamps, never by line order.
   `walk-faults.jsonl` merges by fault id (`tooling/jsonl_id_merge.py`). It runs the no-assets guard on what the lane adds, and pushes.
   When another landing won the push, it fetches, rebases and pushes again. A true conflict is the only refusal, and
   it names the files.
3. When the rebase brought in a change to something the lane check read, it runs the lane check again; otherwise
   nothing.
4. It records the pages main now owes (`tooling/pages.py owe`), levels the main tree the studio serves
   (`tooling/level_main.sh`: a fast-forward, so the studio never sees a half-landed state), removes the worktree and
   branch, and starts the shared test (`tooling/ready_build.sh --start`) if none runs.

Nothing of the lane's `out/` is copied into the main tree's. Main's built outputs are made where they are needed: by
the deploy's game files check, which builds only stale places and keeps the green build as the checked game files that the
update of the play machine copies over unchanged (`infra/gpu-box/places_deploy.sh`), and by the studio. The one
command that puts work on the play machine is `tooling/update_play_machine.sh`; on the owner's ask for a fast update, `tooling/update_play_machine.sh --fast` copies only our SKSE plugins, their inis and the settings page (and the checked game files when a ready version of that commit exists), with no shared test and no proof; `--fast --places=a,b` also builds those places from main's newest commit and carries them over the newer of the set the play machine holds and the last checked one, with the kits' models they draw and the world file as it stands when the machine holds another, after only the door check, the plugin's links, the studio-to-game check and the draft check (`tooling/fast_places.sh`), and `--quests` the quests plugin after only the set check, the round trip and the read-back against each design; its dry run is run first: it reads what can stop the update before anything is built (`tooling/update_preflight.py`: the plans to make first, those of the walking mesh group among them; the form ids level with main; the mods to unpack against the free disk; the play machine), and each of those lines must say `ok`; a new place's people with no baked face are printed by name and baked after the walk with `PLACES_NO_PROOF=1 PLACES_BAKE=1 infra/gpu-box/places_deploy.sh --seal=<set>`; the next full update runs every proof.

## After landing: the shared test is main's one judge

Main has one verdict after landing: the shared test's table (`tooling/ready_build.sh`, started by `land.sh`; one
pass at a time, the newest main judged at each pass's end; a commit that moves nothing a pass reads takes the last
verdict with no pass; [shared-test](shared-test.md) is its recipe). A commit to the world's or the data's sources, or to
the tables made of them, takes the last green verdict too when no step reads the files it changed: the steps' own
records of what they read say so (`python3 tooling/judged.py selects <old> <new> --keys <the pass's step keys>
--places` prints each step with the files it reads), and every place must answer that it is current. The run's log names
the steps a change selects before the pass starts. A world source costs nothing until the world file is made of it. It makes the game files for what changed and runs every step whatever an earlier
step found: every place's checks, the scenes, the quests and the made files, each red in one table
(`infra/gpu-box/places_deploy.sh --preflight`). Green on every row, main is marked ready for the play machine; red,
one notice and one wake name the red rows and the commits since the last ready version. It also writes main's own
promise faults (`state/main-promise-faults.json`), so a lane's check holds back only the faults the lane brings, and
it records every red in `docs/red-lessons.jsonl`. It never blocks a landing; the fix goes forward as a new small lane.

Each step of it runs only when its inputs changed, and its inputs are content, never code: a place's plan and checks
by the place's own files, the world records under it, its stock and travel; the scenes and the quests by what they
read of the places plugin (`tools/questform/places_view.py`: every form, every actor, each placed thing's base, and
all that is placed round their own placements), the story and their data; a file staged in a temporary folder by its
bytes, never its path; every other command of the pass by what it declares and what it read last time
(`tooling/steps.py`). A tool's code enters a key only as its step's declared output version in
`tools/output_versions.json`, which the author bumps, with the reason, in the commit that changes what the step writes
or judges; an edit that changes no output bumps nothing and remakes nothing (owner, chat, 2026-12-14: a change to the
place builder remade all seven places, 53 min: "this should never have happened, or anything that shape"). A green
place check stands on a newer plugin while its own inputs are unchanged; a red one is judged again on the plugin in
hand. The lane check warns when a change touches a step's tool code (`code` in that file) with no bump and no
`Output: none - <why>` line in a commit, and the deploy check fails on any such change since the last deploy
(`python -m tools.output_versions --since-deploy`). `tools/tests/test_step_keys.py` fails a step key that holds a
tool's source or a traced import list.

## The deploy check: `make check-all WHY=deploy|phase-close`

This check guards a deploy from harm a player or the owner would meet. It runs once, before a deploy and at a
phase's close. Its budget is ten minutes on the build VM; measured on 2026-12-04, the stages totalled about five
minutes (301 s). `tooling/deploy_check.py` holds it. A stage that passed for this very tree does not run again, so a
rerun after a fix runs only what failed (`--fresh` runs every stage). Every stage runs whether an earlier one failed or
not, and the run ends with every failing stage, the fault each guards against and the one line that cures it, so one
red never hides another.

| Stage | The fault it exists for | Time measured |
|---|---|---|
| assets | A game or mod file in our repository | 6 s |
| output versions | A tool change since the last deploy that changes a step's output with its version not bumped after it, so the update carries that step's old output. One later bump of the step covers every change before it, and a change to how a place is planned is owed only where a kept plan older than it still stands (`python -m tools.output_versions --since-deploy --plan-again` has exactly those places planned again) | under 1 s |
| slow tests | A tool whose tests are too slow for the lane check is broken (tests marked `deploy`, such as the job-resume tests) | about 7 min, run beside the other stages |
| skse | Our SKSE plugin's tested C++ is broken | 5 s |
| refresh | Tables, wealth or the story digest are behind their sources. This stage cures it: it rewrites the files, and the deploy commits them. Only the files it writes count: a log another job appends to is not its red. | 44 s (under 1 s when current) |
| records | Two world records contradict each other, or a place's current built check is red. A built check that is stale or was never made is printed as owed: the update builds every place of main's newest commit itself and reads it back. It fails for the places being delivered (`docs/place-progress/places.json`) and for what is of no one place; a finding on any other place, and an Atlas or story explorer not yet republished (the `pages` stage fails for that), is printed as owed | 94 s |
| adaptation | A protected person can be killed, or a quest's prerequisite or capacity is broken | 7 s |
| questform | A quest record does not compile to the quest form, or a station is wrong as built. A shape no station holds is said, never failed: the quest walk proves it | 19 s |
| questtext | Player-visible quest text is missing or broken | 70 s |
| reach | No player can finish a quest from a new game | 55 s |
| pages | The owner's Atlas or story explorer does not show what is deployed | under 1 s |

The deploy builds the plugin and reads it back itself (`infra/gpu-box/deploy.sh`). It also refuses any place whose
built check did not read the exact plugin it sends.
