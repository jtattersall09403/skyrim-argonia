# How our work gets from a change to the game: what we have tried

This is the record of every way we have tried to land work, check it, build it, ship it to the play machine and
walk it, with why each was changed. Read it before changing any of these, and add a row in the same commit as the
change, so we never go back to something already found slow.


## How a change gets from an agent to a walk in the game

1. **An agent finishes a change.** It runs the quick check on what it changed (under two minutes: data that will
   not load, the place's own drafting rules, the promises a quest's words make to its places) and puts the change on
   the shared copy of the project (main) itself, in seconds.
2. **Main makes itself ready, in the background.** Every change that arrives starts one background job, which nobody
   starts or waits on. It runs in a copy of the project of its own (`~/.argonia/wt/ready`), set to main's newest
   commit at its start, which nothing else writes, so every run ends in a verdict on the commit it names. It makes
   the game files for only what changed and runs every check of the places and quests. If they pass, that version
   of main is marked ready for the play machine and nobody is woken. If they fail, one line wakes the lead with the
   commit, the failing rows and the log, and the last ready version stays. Changes arriving while it runs are
   covered by its next run, so it keeps up: on 2026-12-06 there were 56 changes to game files in a day, at most 13
   in an hour, and a run takes 3 to 15 minutes.
3. **A full update, once everything is fixed.** When nothing is being fixed and main is ready, the lead is woken
   once ("a full update is ready: N cards", `tools/ingame/walklist.py`). Only then is the play machine started and
   updated, by one command, `tooling/update_play_machine.sh`: it copies the newest ready version onto it (only the
   files that differ; the mods first when the mod list changed), starts the game, and says in plain words what went
   on and which changes are not in it yet.
4. **One session.** One walker checks every card whose fix is on the play machine, from one list
   (`python3 -m tools.ingame.walklist`): the new-game cards first, then place by place, then each quest whole, in an
   order it may change as it goes. Each card is marked seen or reopened as it is judged. The session is filmed whole
   and cut by place and quest afterwards. The machine is stopped; the reopened cards are fixed; the loop goes round.
5. **The far landscape** (the distant view) is made once at the very end, never on the way.

The owner, 2026-12-06: "I don't care how you do it, what I care is that you deliver work and get it walked by
agents on the play machine. I don't want that held up by any bad patterns or processes. Sort it out. It still looks
like a weird patchwork to me. Don't be afraid to design again from the ground up." And: "I never know what build,
land, lay, stage, deploy etc any of that I don't know what it means, use plain English for everything." Earlier the
same day: "Can't you just plan and sequence properly so that when the play machine is ready for a new lot of stuff
to be put on it, you then just...put everything on it? Whatever's ready at that point."

Why this is not the "build after every change" that was dropped before: that was started by hand, people waited for
it, and its result was often out of date by the time anyone used it. This job starts itself, nobody waits for it,
several changes are folded into one run, and it rebuilds only the parts that changed.

## The words used here

- **A lane** is one agent's piece of work, done on its own copy of the code (a worktree) and its own branch.
- **Landing** is putting a lane's finished commits onto main, the shared line of work everyone builds from.
- **The lane check** (`make land`) is the quick check a lane runs before it lands: no game files, code style, the
  tests beside the code it changed, the draft check of each place it changed. It must take under two minutes.
- **The main check** runs on main after each landing, in the background; it never stops a landing.
- **The deploy check** (`make check-all`) is the longer check, under ten minutes, run once before a deploy and at
  the close of a phase.
- **Making the game files** turns our records into the game's files: the plugins (the .esp files the game loads), the people's
  faces, the place files.
- **The game files check** (`places_deploy.sh --preflight`) builds everything from main on the game files machine and checks it,
  without sending anything to the play machine.
- **The checked game files** is the saved result of a game files check that passed: a folder holding every built file with its fingerprint (a
  hash), the main commit it was built from and the checks it passed. It exists so the play machine is sent exactly
  what was checked, even if main moves on meanwhile.
- **Updating the play machine** copies the checked game files onto the play machine and sets it up there; one command does it all (`tooling/update_play_machine.sh`).
- **The play machine** is the one Windows computer with a graphics card that runs the game. It is started when
  needed and stops itself when idle.
- **A walk** is an agent playing the game by hand on the play machine, looking at what was built and judging it by
  eye. **The proving ground** is a test place where each kind of quest step (a station) is proven by such a walk.
- **A tick** is a timed prompt to the lead: every 20 minutes to talk with each lane, every two hours to measure
  progress and fix the slowest step.

## What was tried, in order

### Landing

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-11-05 (36e0b2177) | Lanes committed by path into the main tree; chains of jobs moved main and rebuilt what was stale. | Four chains died in one night; five landings had to be done by hand (3e0955a90). | lane_land.sh |
| 2026-11-11 to 12-05 (999436198, removed 7d1d4800b) | The lead landed each lane: a check in a worktree, then main moved on. | Landings refused again and again (five times in one day, owner 12-04); built outputs re-made inside a landing; one landing's table refresh ran 11 minutes under swap (50bf4d2a1); two landings clashed in the shared output folder (fd31adb7f). | lanes land themselves |
| 2026-11-29 to 12-05 | A lane borrowed main's built outputs, then built its own, and a landing moved built places into main (publish.py). | Landings failed under load; checks judged stale builds. | nothing of a lane's build is carried; main is built by the game files check |
| 2026-12-04 to 12-05 (4cb130cb8, a96edafa2; removed 7d1d4800b) | A pre-landing script built every stale place, and a landing queue landed lanes one by one. | The owner called landing the bottleneck again (#117): serial landings, each with a build and a check. | land.sh |
| 2026-12-05, stands (7d1d4800b) | **A lane lands itself** (`tooling/land.sh`): needs its green lane check, rebases, pushes; seconds, nothing rebuilt. Main is checked afterwards. | | |

Owner, #117, 2026-12-05: "'Landing' has been the bottleneck before ... You have my clearance to do absolutely
whatever is necessary, including overturning earlier rules."

### Checks (gates)

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| October to 2026-11-02 (509b2fa2e) | The whole test suite for every commit. | Nine at once on the four-processor build machine took over 8 minutes each and timed out. | a check by reach |
| 2026-11-02 to 11-16 | Check only what the changed files reach (check_reach.py). | Its map of what reaches what went stale. | the scoped gate |
| 2026-11-16 to 12-04 (61f26fdd0, removed 4d3ab1720) | The scoped gate: a hand-kept map chose stages and tests. | The map needed constant patching and gave wrong answers: one edit picked 105 test files (e019d6cee); three lanes were called green while red (23537a389). | the lane check plus the deploy check |
| 2026-11-17 to 12-04 (af789d7d0, 1300b71eb) | The landing checked that the web pages (the Atlas, the story explorer) were fresh. | Landings were blocked by pages. | the lead publishes pages after landings |
| 2026-12-04, stands (9f672c4e3) | **The lane check**: tests beside the changed code, a hard two-minute test budget; **the deploy check** (301 seconds measured). | | |
| 2026-12-06 (a6ff4e782) | The place check's test file took 111 seconds alone, because every check re-read every quest record (10 of every 13 seconds); four landings that day stopped at the 120-second budget. Each record is now read once: 8 seconds. | | |
| 2026-12-07, stands | A walk's fault ledger committed alone ran each of its places' draft checks: the walker's commit of four places' fault rows (lc-wf2) sat 38 minutes in the lane check (jal-veesa's draft check 540 s) and ended on Helstrom's check, which reads no fault row. | No draft check reads walk-faults.jsonl (the place's build leaves it out): the lane check passes it by as it does the time log. | |
| 2026-12-06, stands | Faults that only the game files check (the preflight) found: on 2026-12-06 preflight 11 went red because quest lanes had reworded quest text and left place promise lists stale, and because Helstrom had 2 work stops off the walking mesh and 48 street points off the network. Both showed minutes after a landing, on the game files machine. | | **After a landing, main's check also runs each drafted place's promise list (3 seconds for six places) and, for a place whose people or streets files changed, the people and streets check on the place as last built (134 seconds); one notice per failing place, naming the commits; it never blocks a landing.** |
| 2026-12-07, stands | Seating was judged piece by piece as a whole: the probe called a piece held when any part of it rested on or touched another (a lean-to's roof on a house), the build's footing of `free` rows passed anything within 8 units of a neighbour, the draft check read only carried rows by their box, and a house counted as buried only when most of it was under the ground. A lean-to floated 0.9 m and a hut's door stood 0.8 m into a bank in the Helstrom walk film; no check flagged either. | | **The `footing` check** (tools/places/footing.py), one of the build's checks and so in `tooling/check_my_place.sh`: every leg of every structure against the game's land under it, every outside door's sill against the ground touching it, tolerances measured over Skyrim's villages; an accepted footing finding names the still it was judged from. |
| 2026-12-07, stands | A new place check landed red on the drafted places ahead of their cures, twice in one day (the wildlife check, then footing with 36 findings in five places): the shared test went red and stopped every update of the play machine until the places' agents had cured them. | | **A new or tightened place check lands with its owed list** in every drafted place (one row a finding, by ref and measure; reported, not failing; a new, worse or stale one fails), declared in `OWED_LISTS` and held by a test in the lane check; such a list is read by its built check alone, so the lane check runs no place's draft check for it. |
| 2026-12-07, stands | The owners check (banners and signs only for what they were made for, named under the crosshair) landed as a built check with its owed list: 28 findings in Helstrom and 3 in Jal-Veesa, each a row of the place's `owners_owed.jsonl` for its agent; its quick form `python -m tools.places owners <place>` runs before any build. | | |
| 2026-12-07, stands | The lane check also runs the prose linter's mechanical bans on the place, region and culture record fields a change wrote (`tools/newworld/prose_lint.py --base`, about 5 s), never on rows it did not touch | The owner found personification and a figurative "holds" in Jal-Veesa's record (chat, 2026-12-07); judging prose stays with cheap reader agents (text-review), the linter only catches the very basic things | |
| 2026-12-07, stands | The lane check reads a changed place's talk (`talk_check --place`, about a second a place): its names, each talk file's person, and a shared answer that names one of the people who say it. At Jal-Veesa and the tribal camp the town's one Directions answer made people speak of themselves by name, and nothing read the talk store before the game. | | |

### Building

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-10-28, stands (04d5f77ad; decision 0037) | **Long jobs run under job_guard**: named, logged, resumed after an interruption. | | |
| 2026-11-19 to 11-29 (e14849832) | One machine-wide lock for heavy place builds. | Heavy jobs side by side ran the machine out of memory. | counted slots |
| 2026-11-29 to 12-05 (9f0b8375c) | A queue with a fixed number of slots for heavy jobs. | Fixed slots either wasted memory or ran out of it. | admission by measured memory |
| 2026-12-08, 04:10 | Each tree loaded the admission from the main tree, or its own copy when ARGONIA_HEAVY_OWN was set (and the rule loader set it for every child, so the shared test's children ran its tree's older copy); a writer waited outside the queue for older versions. | Mixed versions of one lock on one machine: the writer waited 20 minutes for lanes running older copies. | **one installed admission**: every process, from any tree, runs ~/.argonia/lib/heavy_lock/heavy_lock.py, installed atomically from origin/main by land.sh and level_main.sh; a waiter reads it again at each poll; a checkout's own copy runs only under its tests (ARGONIA_HEAVY_TEST); the version wait is retired |
| 2026-12-08, 03:10 | A fix to the admission rule landed while jobs were waiting under the old code. | A waiter keeps the code it loaded: the shared test's child waited behind a rebuild by the old rule. | every waiter's entry carries its admission's version; a writer of the world joins the queue only when every waiter runs its own version, waiting outside it, holding nothing |
| 2026-12-08, 02:49 | Under one admission, a head of the queue passed for two minutes kept freed memory for itself whatever it waited for. | A rebuild at the head waited for the shared test's world; memory was kept for it, so the shared test's own extract (rightly covered by its grant) could not pass it, and the reader never finished. | memory is kept only for a head short of memory; a head that waits for the world keeps none; status names a waiter's own reason, never "behind itself"; the cycle is a test |
| 2026-12-08, 01:50 | A separate world lock beside the heavy lock (tools/newworld/worldlock.py), the two taken in some order by each job. | The fifth cycle in a day: the shared test held the world while its child waited for memory charged to admitted jobs asleep on the world, which the waiting rebuild barred. Patching the order failed four times. | **one admission**: the heavy lock grants memory and the world together (none, read, write) or neither; a waiter holds nothing; a writer runs alone, by age; a parent's world grant covers its children, who wait for memory alone; tests build the five cycles |
| 2026-12-08, 00:52 | The rebuild held its memory admission while it waited for the world's readers; readers started under the older admission held the world while queued for memory the rebuild held. | The fourth cycle of one shape: two locks taken in opposite orders. | the rebuild waits for memory holding nothing, takes the world, then asks the heavy lock once without waiting and gives the world back if refused |
| 2026-12-08, 00:10 | The rebuild waited by process for every running place check, and a place check queued for memory held the world lock while it waited. | A stream of place checks kept the rebuild from its turn; a queued check could wait on memory the rebuild held. | a place job takes the world lock only once admitted for memory; the rebuild waits for place jobs only at the world lock, never by process; a studio's look daemon reads no world |
| 2026-12-07, 23:29 to 00:07 | The world rebuild took the world lock first, then waited, holding it, for the main tree to be levelled (20 commits behind; an uncommitted ledger line kept it from levelling). | The third deadlock of one shape: holding the lock, waiting on something else; every lane's draft check stood. | **nothing waits while the world is held**: every wait (other jobs, the files the run reads at `origin/main`'s, the preflight, memory) comes first; the lock is taken only when its readers end within two minutes, else given back; held, a moved file gives it back. The main tree need only hold `origin/main`'s version of the files the run reads, not be level whole (the rebuild still runs in the main tree: it is the one writer of its `out/`, which the studio and the places read) |
| 2026-12-07, 20:58 to 21:29 | The world rebuild, holding the world lock alone, also waited for every running place job to end. | The place jobs were waiting on that lock: the machine's place checks, lands and the shared test stood still half an hour. | while the run holds the world lock, no job is waited for (every heavy job reads the world only under the lock; the database's build at 21:51 was the second case) |
| 2026-12-07 | A script property naming a form by load order (the old script layout a record copied from Skyrim.esm keeps) was found first by the play machine's start proof. | The shared test read no script property. | every script property of the world file, the place layer and our plugin read back (layout, form held, type) by the world rebuild's read-back straight after the world file, and by the shared test before anything is copied |
| 2026-12-07 | A world stage wrote the world's outputs in place while the shared test and the places read them. | The shared test on 6efd392cc ended red: the world changed under every place mid-run. | **the world lock** (tools/newworld/worldlock.py): a rebuild holds it alone from its first stage to its end; the shared test's pass and every place build or check hold it shared |
| 2026-12-05 to 12-07 | The world rebuild's preflight refused while a place build or check ran, or the main tree was behind. | The shared test and the main check run back to back, so a refused run never found a gap. | the run waits for its turn (wait_turn: those jobs end, the main tree levelled by level_main.sh), then its preflight |
| 2026-12-05 to 12-07 | The world rebuild's preflight refused when memory was short of its largest stale stage's peak plus 2 GB. | A fixed limit that refuses instead of waiting: the run never got its turn while place agents' look daemons held memory. | the rebuild admitted by the heavy lock |
| 2026-12-05 to 12-07 | Tests that run a place check took the machine's heavy lock like a real build. | They waited minutes behind place builds and the shared test, on tmp data that needs no admission (the lane check's 120 s budget cut them off). | tests never take the machine's heavy lock (conftest); the lock's own tests use a lock of their own |
| 2026-11-26 to 12-07 (doorfit) | The draft check's door fit (tools/places/draft/doorfit.py) read only outside load doors, skipped a leaf's overrun of its opening whenever the leaf stood in the wall's plane, knew no `*Entrance` arch as a frame, had no narrower or shape test, and listed today's findings as owed on a baseline. | It passed 36 Helstrom leaves too tall for their arches and 11 too narrow (52 of 53 doors in the wall's plane, 47 with no frame found); the owner saw doors of the wrong shape in their arches on the walk film (2026-12-07). | One door check, `tools/places/draft/doors.py` (skill place-doors): every door of every space, the leaf's outline against its opening's from both meshes' triangles; a finding owed only to an open fault row (doors_owed.jsonl), never to a baseline. |
| 2026-12-05, stands (3f8e83fce) | **A heavy job starts when its measured memory need fits** (heavy_lock); since 2026-12-07 the world rebuild too ("world rebuild", its largest stale stage's peak), waiting in turn, never refused. | | |
| 2026-11-11, stands (307d94974) | **The world rebuild runs only the stages a change made stale**; the ground is never regenerated. | | |
| until 2026-12-05 | The far view (LOD) rebuilt with changes. | Owner: "super slow ... keep redoing it". | LOD built once, at the very end |

| 2026-12-06, stands | Jobs marked progress in docs/work-status.jsonl in the main tree and left it uncommitted for hours; a lane's chained command (a change of folder into a removed worktree, then a hard reset to main) ran in the main tree and threw away two marks. The marking tool now commits each mark at once, and the shell guard refuses a hard reset, a checkout of everything and a forced clean in the main tree. | | |

| 2026-12-06, stands | **Main made ready in the background** (`tooling/ready_build.sh`, started with main's check after every change): the game files for what changed, every place and quest check, then "ready" or a wake to the agent whose change broke it. **The update of the play machine copies the newest ready version** (`tooling/update_play_machine.sh`) and never builds unless nothing was ever ready. | The game files check was run by hand before each update, the walker waited 10 to 15 minutes on it, and faults surfaced only then (six places red at 14:14 after green lane checks). | the game files check run by hand; the update's own build |

| 2026-12-06 | Main at 86d71008e was marked ready although Helstrom's place checks were red (people 2, streets 48): the last step before copying held back only a red faces check, and Helstrom was not remade in that run because its plan had already been written. | A version marked ready must have every place check green against these very game files. | every red place check, and any place checked against older game files, holds the game files back; the false ready version was withdrawn and its saved copy marked not to be used; a place checked against older game files is checked again once by itself |
| 2026-12-06 | Main at c750ef126 was marked ready although Helstrom's streets check was red (5) against those very game files: the plugin's record lists the places remade in a run and, separately, every place it holds, and the last step before copying read the first list; Helstrom was carried over, so it was never looked at. The same confusion had left faces empty that morning. The job's one log was overwritten by the next run, so nobody could tell. | A reader cannot mistake one list for the other, and "ready" can be checked in one look. | the record's lists are named "remade_this_run" and "all_places" and read through one accessor (tools/places/plugin_places.py) by every reader; the game files carry the table they were judged from (every place, each check, the game files each check read), ready.json copies it, and the update prints it and refuses any row not green or judged against other game files; each run keeps its own log |
| 2026-12-06 | The false ready at c750ef126 came back after it was withdrawn: the check's form-ids commit had stayed in the main tree, not on origin, so the main tree could not be levelled and the background job kept running its old script from the stale tree. | The job judges only origin's main with origin's own script. | the check fails unless its form ids are on origin by the end of the step; the background job levels a main tree that is not level with origin first and refuses (one notice) if it cannot, and runs origin's copy of itself when the one started is older |
| 2026-12-06 | Main was not ready from 09:19 on, each run red on a new small fault; the last was the proving ground's promises (2), brought by a station's form, which the landing check never looked at because it ran promises only for quest, line or database changes. | Any red the background job can show in under two minutes is shown at landing, for whatever kind of file the landing touches. | every landing runs every place's promise check (about 4 s) and is held only for faults main does not already have (main's are recorded by tooling/main_check.py) |
| 2026-12-06 | The run said it judged main at 5bb893adf while the tree it read already held a later change's files (pg42), so its red could not be reproduced at the commit it named; and a run that went red before its table step left no table at all. | A run judges exactly the commit it names, and every run shows its table. | the job notes main's commit at its start, writes it into the table, and fails loudly if the tree moves under it (only the game files' own form-ids commit may follow); a red run writes its table too (ready-build-last-table.json, and in the notice); a place change is finished by its agent with tooling/check_my_place.sh in its own tree, which prints the same table, as part of the work and not a step of joining main |
| 2026-12-06 | A quest change that passed the quick check broke the quests step (4 of 5 read back), shown only as "plugin.sh quests (above)"; and a 40-minute run at 46e667290 was thrown away because the main tree moved under it (quest changes levelled in, and ledger commits). | Quest changes are checked by their agent like place changes, quest reds show in the table, and no run is thrown away. | tooling/check_my_quests.sh makes the quest files in the agent's tree and prints one row a quest and one for the set, the same rows as the table; the run holds the main tree (ready-build.hold): the leveller waits for it and lane_commit refuses files the game files read while it holds; a ledger or document commit under a run no longer counts as a move |
| 2026-12-06 | Two more runs thrown away: the run on 12ffeeffa was started from a lane's worktree, deleted when the lane joined main, so it could not read its own table; and runs refused the main tree as "not its commit" because the places plugin's write gives world form ids (a sign's texture set) that were not counted as the check's own files. | A run uses only the main tree's tools, and the check commits every form id it gives. | the background run calls the main tree's own copies of its tools; newworld/sources/world_formids.json is one of the check's own files, committed with the others |
| 2026-12-06 | The play machine was updated with main at 325dce3d7, yet 31 items of the work pile kept their "on the play machine" step open: nothing marked it, so the done line stood still. | Work that reaches the play machine is counted when it gets there. | the update marks every item that reached main at or before the copied version as on the play machine (work_status.py deployed <commit>), committed at once; an item whose evidence holds no commit is listed, never guessed |
| 2026-12-06 | The main tree stuck "ahead 1, behind 4": a commit made in it reached origin under another hash through lane_commit's scratch worktree (the push from the tree was refused while a run held it), the local copy stayed, and the leveller refused to move; every run refused the tree. | A commit landed elsewhere never leaves the main tree stuck. | lane_commit moves the local branch back past its commit once the change is on origin; the leveller drops local commits whose change origin already holds (git cherry) and unstages a staged file identical to origin's |
| 2026-12-06 | Reed-Sill went red in the shared test (draft 17) while the agent's own command was green: the agent's command ran the full check, the shared test a partial recheck, and a red stored by that partial path stood as current after its cure, since no single check's key moved. | The agent's command and the shared test take one path, and a stored red never outlives a change to the checks. | tooling/check_my_place.sh runs the same refresh as the shared test; a stored red is judged again whenever check.py changes (a green keeps its per-check keys) |
| 2026-12-06 | 52 pile items arrived after 14:00, all owner asks entered from his chat and walk feedback, most of them further rules for the one piece of work already in the pile (the main quest's directions); the done line could not move. | Burn down the known work: a cure that fails in game, or a ruling refining work already in the pile, is the same work, never a new item. | work_status.py reopen (a failed cure opens its own item's steps again) and merge (an ask that is the same work counts once, as the earlier ask); faults add opens the ledger's own row again for a fault found again; 14 asks of 2026-12-06 merged into directions-in-quests |
| 2026-12-06 | The main tree could not be levelled: the shared test's quest step gave five form ids MN03's change owed and never committed, while origin gave other ids to the same names. | Form ids are given once, by the change that needs them, in its own tree. | the shared test runs the quests with the id registry frozen (FORMIDS_FROZEN): a missing id is a red "form ids" row with the commit that owes it, never written; the leveller sets back form ids a check gave and never committed |
| 2026-12-06 | A 10-minute run was thrown away for a walk's record (pg42 proven.json): a work-status commit in the main tree went to origin through lane_commit's scratch worktree, which then moved the held tree forward to origin. | Nothing moves the main tree while a run holds it, and a record nobody's game files read never counts as a move. | lane_commit, under a hold, moves its own commit back and never forward; the run judges a move by the makers' own list of what they do not read (deploy_keys.sh KEY_NOISE, KEY_BUILD_NOISE) |
| 2026-12-06 | A 559-second run was voided by a work-status commit made in the main tree: the game-files check had its own "the tree moved" test that counted any commit. | One rule for a move, in one place. | deploy_keys.sh inputs_moved: only a commit changing a file the makers read counts; the game-files check and the background run both ask it |
| 2026-12-07 | The shared test at 294dba13c built MN01 with Ashgate's hold door where an undone change had put it: the undo brought back files checked before, a check kept by content stood, and the place was not made again, so the plugin still held the undone plan. | A place is current only when the plan the plugin is written from is of its files. | the refresh makes a place again when its plan on disk is of other files than the check that stands |
| 2026-12-07 | A run was voided by a walker's raw `git pull -q --ff-only` in the main tree, past the run's hold. | Only the leveller moves the main tree, and it waits for the run. | the shell guard refuses a raw pull, merge, rebase or switch of the main tree while a run holds it |
| 2026-12-07, stands | **The shared test in its own tree.** Runs had been thrown away all day because the main tree, which the studio serves and agents commit in, moved under them; each cure (a hold on the tree, a refusal when it moved, guards on lane_commit and on a raw pull) added a special case. The owner: "it feels like an orchestration mistake ... to allow some process thing like this to cause issues or slow us down. Sort it out". | A run is always a verdict on its commit, and the main tree is the studio's alone. | ready_build.sh runs in ~/.argonia/wt/ready, set to origin/main at each run's start; its out/ and its stage keys are its own and made incrementally, the heavy caches linked (outlink); the hold, the moved-tree refusals and their special cases are gone; the main tree is levelled freely |
| 2026-12-07, stands | **Wakes cut to what needs a reader.** In the 24 hours to 11:00 there were 18 wakes, every one from the shared test (16 failures, 2 refusals about the main tree), each typing the 1.1 KB start-up block into the live session. | A wake costs a reader's turn: it carries only what to act on. | a pass wakes no one (a waiter blocks on `job_guard.sh wait ready-build`); a failure wakes with one line (commit, red rows, log); the start-up block goes only for an owner's comment on GitHub or when no lead session is live |
| 2026-12-07 | Of eight runs of the agents' quest command ending red that morning, five were the tool's own: four exited red with every row green (a table with no places rows read as not green), one built the quests over a places file the tree had made before an undo. Measured from the job logs over 24 hours: 17 runs failed for the tool's own state (4,859 s), 4 refused before judging (966 s), 6 run again on the same commit (1,403 s). | A check never fails for its own state, and the tick sees every kind of lost run. | `tick_jobs.py --lost` (tooling/lost_work.py) lists lost runs by cause each tick; the quests-only table is green when its quest rows are; check_my_quests builds over the ready version's checked game files, or over the places and scenes made from the tree's own files where the change touches them |
| 2026-12-07 | Every update of the play machine deleted the 8 faces the Creation Kit bakes (Helstrom people) and baked them again: 865 s and 906 s in the last two updates. The bake during an update went into the checked game files' copy and never back to the faces folder the next game-files check builds from. | A face is baked once while its person is unchanged. | after a bake, the update copies each baked face with its signature back to that folder (faces share), so the next checked game files carry it and the next update neither deletes nor bakes it |
| 2026-12-07 | The heavy-job lock's expected peaks were what held work back: peaks were kept per builder hash, and every lane's builder differs, so 173 of 336 admissions in a day went in at a guessed 5.5 GB (9,150 s of 15,473 s waited) for steps measured at 2.1 to 4.6 GB. Two shared-test runs went red for outside causes: a `ready_build.sh --help` started a run whose killed refresh was remembered as a failure, and a mod pack fetch failed. | The lock expects only measured peaks, and a killed step is never remembered as failed. | each kind expects the median of its last three peaks plus 15 %, capped by its largest of five; an unmeasured kind takes its family's largest peak; no builder hash, no hand figures; `--help` prints help; a refresh stopped by a signal is not remembered; `tick_jobs.py --lost` counts shared-test reds from causes outside their commit |
| 2026-12-07 | The shared test before an update ran 36 to 41 minutes beside five lane checks (404 s alone), 1,436 s of it waiting for the heavy lock, while the play machine sat idle with two walks owed; lane quest checks ran 48 to 110 minutes, 85 to 90 % of it waiting for the lock (topics-context-quests3 5,642 s of 6,628; cmq-naming 2,568 of 2,902), the steps themselves a few minutes. Fetching a lane's outputs instead of remaking them would save under 6 minutes of a run (its seed and read-back steps). | What the play machine waits on is never slowed by lane work. | the shared test and the update go first in the heavy lock's queue and run at normal priority; every other job runs niced (CPU and disk); the lock's waits were the guessed 5.5 GB expectations, now measured |
| 2026-12-07 | A quest change that also touched one place's file was checked over a places plugin made of that place alone: the agent's command built only the touched place, and the place talk failed on a Helstrom person it did not hold. | An agent's quest check builds over every place. | check_my_quests seeds every untouched place's plan from the shared test's own tree, then makes the touched ones over them |
| 2026-12-07 | No shared-test run green from 14:28 to 16:30, the play machine idle from 15:17: a Helstrom change (df3105819) moved MN05's pack behind a rock from its standing point, the quests' reach row failed, and the agent's place check had been green because it never ran that row. The red run's wake line also never reached the lead: a walker waiting on the run swallowed it. | A place change is checked for every quest thing and person placed in it, and a red shared test always wakes the lead. | check_my_place runs the quests' world checks (reach, hostiles at switch-on) for its places over the place as changed (about 3 minutes; on today's Helstrom it shows the pack's fault); the red line goes as the job ready-build-red, which nobody waits on |
| 2026-12-07 | The update's path, first in the lock's queue, still waited over 20 minutes for 4.7 GB that a lane's idle look daemon held between looks: first in the queue frees no memory. | What the play machine waits on gets memory held idle. | a first-class job short of memory asks idle look daemons (no call for 60 s) to quit at once (their session is on disk; the next call reopens one in about 35 s); a daemon in a call finishes it first; `tick_jobs.py --lost` also counts a shared-test run lost to the world file changing under it |
| 2026-12-07 | At 18:48 twelve jobs waited (the shared test's seed-forms 16 minutes) behind one look daemon holding 1.0 GB but charged its 4.9 GB peak: free memory read as -0.3 GB with 5.6 GB available, and the strict queue kept two 1 GB build_db behind a 4.6 GB head that could not fit. | The lock's admission is the throughput of a 15 GB machine the owner will not enlarge. | a settled look daemon is charged what it holds (its recent largest resident size and 15 %); when the head cannot fit, the smallest waiter behind it that fits runs, until the head has been passed two minutes (first class) or ten; a first-class waiter asks every look daemon to finish its call and quit; the reserve is 1.0 GB, the measured growth of what runs outside the lock. Under these rules the 18:48 queue would have had 4.45 GB free at once: both build_db and the smaller place jobs run, and seed-forms once the daemon quit |
| 2026-12-07 | At 19:40 the machine was deep in swap (7.9 of 8.2 GB, 1,500 to 1,900 pages a second in, 44 to 65 % of CPU waiting on disk, load 17 on 4 cores): admission went by "available" alone while jobs' pages sat in swap, and a 3.4 GB `draft check` and a 1.8 GB scratch door audit ran outside the lock. | Admission sees swap, and every big job of ours goes through it. | nothing new is admitted while pages come back in faster than 200 a second (a healthy run shows none); a running job is owed every page it has in swap; `tools.places draft` takes the lock; scratch scripts are told the one-line way (`heavy_lock run`); the tick prints swap in use, swap rate and load |
| 2026-12-07 | At 19:58 swap was full again: the after-landing check ran Helstrom's whole draft check (3.7 GB) outside the lock after every landing, a dozen lanes landing, to warm every place's rows; it also re-ran people and streets checks the shared test runs before every update. | The after-landing check finds early what nothing else finds, and never competes with what the play machine waits on. | it checks promises only (3 s); it warms the rows of the places changed since the last green check only, each through the lock at the lowest class, which never runs beside or ahead of a first-class job nor while the machine swaps; it runs one at a time and coalesced (a landing during a run asks for one more run of the newest main); a failed update of the play machine counts as lost work |
| 2026-12-07 | At 20:31, with 8.1 GB available and nothing swapping, three waiters (the shared test's questcheck among them) had waited 22 to 29 minutes: an idle look daemon's 3.5 GB of stale swap was charged as owed, and waiters started under an older rule never re-read it. | Only what is coming back in costs; every waiter follows the rule on disk. | swap a job is not faulting back costs nothing (the swap-in rate alone gates); each waiter's poll loads the admission rule as its file stands; `heavy_lock status` gives each waiter's reason in numbers |
| 2026-12-07 | Over 24 hours, 7 agent checks (4,019 s) ran again on inputs already judged: an agent's check kept no result of its own, so the only way to read a result again was to run it again. | A check on inputs already judged gives that result, never a second run. | check_my_place and check_my_quests keep each result by their inputs (the command, the commit, every change not committed, the ready version: tooling/same_inputs.sh) and print it again on the same inputs; `--again` runs anyway; the lost-work count reads the same key |
| 2026-12-07 | At 22:10 seven jobs needing 4.0 to 6.8 GB queued for memory. Measured over three hours: lanes ran a bare `tools.places refresh` (every place) for changes to one or two places or none (fare-voices three times, 4,812 s; topics-context 10,567 s), and landings tried again re-ran the draft checks of unchanged places (11 of 34 draft checks, about 1,270 s, each up to 4 GB for Helstrom), a red one loading the place a second time on main to compare. | Cut demand at its root: a lane makes only what its change touches, and nothing is judged twice on the same inputs. | a bare refresh in a lane's worktree makes only the places the lane's change touches (every other place is the shared test's); the landing's draft check keeps its result by what it reads (the place's files, tools/ and the shared rulings, committed and not), so a landing tried again, or main's result for comparison, never loads the place again; the projection's page goes to the board's one publish folder |
| 2026-12-07 | At 22:52, 10.2 GB available and seven jobs had waited 15 to 29 minutes on the swap-in guard: three refreshes reading their own pages back from swap with memory free, recovery read as pressure. It was the guard's third fault in a day (stale swap charged, waiters on an old rule, now recovery). The jobs behind the 19:40 thrash all go through the lock now and are charged. | Admission is memory alone. | the swap-in rate guard is deleted: a job runs when its measured peak fits in available memory less what running jobs are still owed less the reserve; `heavy_lock status` still says why each waits |
| 2026-12-07 | At 23:12, 0.3 GB available and swap full: the shared test's bundle extract (5.1 GB) and a footing check (1.3 GB) ran outside the lock, and running jobs were charged below what they held (Helstrom's draft 0.8 GB holding 2.5; a place build 1.1 GB whose writer child held 1.7 more), the charge being a median over every place's runs. | With admission by memory alone, the charge must be true. | every heavy `tools.places` verb (any that runs our dotnet tools or opens a scene) takes the lock in its own main, whoever calls it, and a test fails any that does not; each kind is its verb and the places it names, charged the largest peak ever measured for it (children included), never lowered; a new place takes its verb's largest |
| 2026-12-08 | The main tree would not level (20 behind): docs/work-status.jsonl sat staged with nine rows origin already held in another order. work_status.py's commit went to origin through lane_commit's scratch worktree, which moved the local branch back past its own commit but left the paths staged, and the leveller read a reordered ledger as unlanded work. | A ledger whose every row is on origin is a stale copy. | the leveller clears a copy of an append-only ledger (the files .gitattributes merges by line or row) whose every line a committed copy holds; lane_commit unstages its own paths when it moves the branch back |
| 2026-12-08 | No lane with a place change landed for hours; eight queued. A green lane check was voided after the rebase whenever other lanes' rows merged into a ledger (the lane's patch id covered the ledgers) or another lane changed tools/places (a place lane's stamp read all of it): 9 whole lane checks run again, each with draft checks of 11 to 36 minutes, mostly waiting on the heavy lock; the draft check's kept results were never reused (12 keys, 0 hits) because their key held all of tools/. | Landing is never held by other lanes' landings in other places. | the patch id and the stamp's inputs leave the ledgers out; a place lane's stamp reads its own place files, other lanes' tool changes being main_check's after landing; the kept draft result is keyed by the place's files and tools/places alone (details: ~/.argonia/state/lane-landing-speed.md) |
| 2026-12-08 | At 00:09 one generic kind per step was charged its largest peak ever for every place: the shared test's place check charged 8.9 GB holding 2.2, behind it three place builds charged 5.4 GB and two Helstrom draft checks 6.0 GB, so everything ran one at a time. | A job is charged its own place's and step's measured peak. | the C# tool's runs and place checks are kinds by step and place; a step not yet measured for a place takes that step's largest at any place until measured |
| 2026-12-08 | The shared test at d2cebeaca passed every place check (about an hour), then went red at its stage: a landing during the run touched skse_build.sh, and the stage's guard against a stale tree stopped it. | The shared test ends on the commit it proves, whatever lands meanwhile. | the stage's behind-main guard passes the shared test's own tree, which stands at the commit it judges and whose stage only that commit's update lays |
| 2026-12-08 | A red reached main that no lane could see first: an accepted footing finding named its still by a path inside one lane's own out/, valid only there; the lane check runs no built check, so it passed, and the shared test failed. | An accepted entry holds in every tree, and the lane check knows it in seconds. | `python -m tools.places accept` writes acceptances, copying a still into ~/.argonia/state/accepted-stills/ and writing that path; the lane check reads every accepted entry of a changed place statically by the same rule the built check uses; Reed-Sill's entry moved there |
| 2026-12-08 | Helstrom draft checks waited about 1,000 s each for 244 s of work, the wait being memory (5.4 GB each). Measured inside a check: the models' arrays 0.28 GB; 2,703 posed pieces each keeping its world cloud, 3.0 GB. A shared memory-mapped mesh cache would have saved at most the 0.28 GB, so it was not built. | Cut memory where it is held. | a posed piece's world cloud is made when asked and never kept (the same arithmetic): Helstrom's draft check 5.03 GB and 184 s before, 3.04 GB and 114 s after; an outpost 0.76 to 0.74 GB; findings identical on both; the draft checks' charges lowered this once to the new measured peaks |
| 2026-12-08 | The reset of the draft charges did not hold: a charge was the largest of the last five runs, so two runs of the program before the cloud change kept Helstrom at 6.0 GB, and an unmeasured outpost was charged Helstrom's 6.0 (outposts measure 0.74 to 0.84). | A charge is what the program running now holds, at that place or one of its class. | each measured run carries the place tools' memory program (tools/places MEMORY_VERSION, raised when a change moves what they hold); a charge counts only runs of the running program; an unmeasured place takes its own class's largest (outposts by outposts) before any other place's |
| 2026-12-08 | Every look daemon was charged 6.0 GB, the largest any daemon held, whatever place it opened. | A daemon is charged as its place. | a daemon takes the kind `look daemon <place>` when it opens a place: charged the larger of what it holds and that place's measured peak, and measured as that place |
| 2026-12-08 | At 05:30 the machine stalled: only the shared test ran, a holder charged 0.0 whose work runs in its children; the head, a place check of an outpost and a camp, was charged 9.1 GB (the largest place check, Helstrom's) and waited forever with six fitting jobs behind it, while five waiting refreshes held 0.8 to 1.3 GB each. | The queue always moves, and a charge is the named places' own. | when nothing charged is running the head runs whatever its charge; a step over several places is charged the sum of each place's own charge; what a waiter already holds counts toward its need |
| 2026-12-08 | Four tests of land.sh were red on main from 2218c1bfb (the lane check's place list imported the place tools, which the tests' own small repos lack) and 3baefb092 (the ledger-free patch id, against a test stamp made the old way); the lane check let both in because it picked tests by the module's name (test_land_gate_*) and test_land.py runs land_gate.py as a file. And main_check's draft warm (lowest class) waited 2.8 hours behind lanes' work. | A test that runs a module is beside it; main's own check is never starved. | the lane check also picks every tooling test that names the changed tooling module's file; the place list and the promises step pass a tree without the place tools; the test stamps the gate's own way; a lowest-class waiter older than 20 minutes is served as work in its arrival order |
| 2026-12-08 | The test picker mapped only Python modules to tests: a changed tooling/land.sh never picked test_land.py, which runs it. | A script's tests are beside it. | the lane check picks, for a changed .sh or .ps1, test_<its name>.py and every test that names its file |
| 2026-12-07, stands | The time-left chart counted as "fixed, waiting" only cured place fault rows: 49 of 394. Asks finished and waiting only for their look in the game, quests made and waiting for their walk, and the owner's own confirmations all counted as work not started, and about 20 real fixes sat with nobody on them unseen. | Owner: "this chart should only be for things agents are doing and checking for me"; a made fix is "fixed, ready to check". | an open item whose every step before the look is done counts as fixed, ready to check (work_pile.json `check` and `faults`, ask steps after `landed`, owner items by their fault rows or recorded fix); the owner's confirmations are no items; the rest is the gap, listed under the chart and by `projection.py --gap`: 389 known, 274 done, 70 fixed, 45 gap at the change |
| 2026-12-07, stands | **The board of cards.** The "no fix started" list read 29 and could not say which of them an agent already had: nothing recorded it; and an ask counted once per step. | Owner: "make it like a Trello board where things are cards and move from 'not started' to 'doing' to 'queued for in game check' (then back to 'doing' if reopened) then on to 'done'". | one card per thing, its steps its progress; four columns from the ledgers; Doing from `work_status.py start <card> --by`, spent by the next fix or reopening; the chart counts cards |
| 2026-12-07, stands | **Being checked in the game now**: a fifth column, the cards the walk on the play machine is looking at in its turn, named at `walkfilm start` (by itself from the ledgers, or `--cards`; `walkfilm checking` adds) and gone when seen, reopened or the film stops. | Owner: "Artifact should also have a column for what is being checked in the game right now." | |
| 2026-12-07, stands | **The board keeps itself current.** The column was empty because the page was made between two walks and published only at ticks. | Owner: "we should make it so it is always automatically correct." | every walk, queue, fault, mark and update event pokes `board_refresh.py`, which makes board.json alone (`projection.py --board-only`, no history row) and wakes the lead once a burst to publish that one file; the page reads board.json at load and every minute |

### Building for the play machine: game files check and checked game files

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-11-10 to 12-05 (22ad46c66) | The update read whatever the game files folder held when it ran. | The record named one build while another was copied onto the play machine (dcf21d6de); a stale build failed 28 seconds after the machine started (61b87306f); three updates of the play machine re-ran the whole build because main had moved. | game files check and checked game files |
| 2026-12-05, stands (5648f779e, a877b2d0c) | **The game files check**: every build step on the game files machine, nothing sent; resumable, keyed by its inputs. | | |
| 2026-12-06, stands (9fc421eae) | **The checked game files**: a green game files check's files kept with fingerprints; the update checks fingerprints only (0.9 s on 401 MB) and never rebuilds. | | |
| 2026-12-06, the same day | Fixes as each failed: a set of checked game files is only of a commit (a lane's half-edited files had blocked it, 9b8915c9b); it carries Argonia.esp (0ade7dced); it holds every face (one held none for 132 people, and its copy failed half-way, 98f1e3fd4). | Six checked game files were made that day and none was copied onto the play machine whole: a new checked game files followed each landing. | checking and saving a build when a walk needs it (below) |

### Copying onto the play machine on the play machine

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-10-30 to 11-07 | A full copy to spot machines, with two standby machines. | Spot machines were taken back mid-job (91e5eb233). | the one on-demand machine (decision 0039) |
| 2026-11-10, stands (22ad46c66) | **places_deploy.sh** updates of the play machine the places plugin, scenes, quests, scripts and faces; since 12-05 in resumable steps that skip what the machine already has. | | |
| 2026-12-05 to 12-06 (ea39cf259) | `--quests-only`: quests rebuilt and copied onto the play machine over the places the machine held, with no checked game files. The first one took 8 tries and about 115 minutes (5 failed). | It copied onto the play machine a build no checked game files held, the pattern that copied onto the play machine wrong builds before. | a game files check (only stale stages rerun) and an update of the play machine of its checked game files |
| 2026-12-06, stands | **A dry run of an update of the play machine** (`--seal=<key> --dry-run`) says which machine steps would run and how many files each folder would send and delete, from this machine's record of its last send; each copy step logs its seconds. | | |
| 2026-12-06, stands | **The game's start fails within 90 seconds** when the game never appears, instead of waiting ten minutes; **a walker may keep the running game** (`walk_ready.sh --keep`) when it holds the same build and the walk needs no save. | Two starts waited ten minutes each on a bare desktop; 16 new games were started on an unchanged build (55 minutes). | |
| 2026-12-06, stands | **The update carries the world file**: when the world file changed, `update_play_machine.sh` makes the map again on it, then sends it (`lod.sh send`, each file only when the machine's copy differs). Before, it made the map alone and sent nothing, so the places' copy read back a world file the machine did not hold. | | |
| 2026-12-07, stands | **The update compiles our SKSE plugins when their source moved**: the build writes the packed plugins' source key on the machine, the pack copies it beside the tar, and `update_play_machine.sh` compiles, packs, copies and records a new pack whenever the recorded one was made from other source (`infra/gpu-box/skse_source.py`); the start proof reads each plugin's loaded version from the SKSE log. | The banner lane left "rebuild ArgoniaSignNames on the play machine" to be remembered by hand, and the naming plugin's last change likewise: a change to a plugin's source reached the game only if someone recalled it. | |
| 2026-12-02 (59be59e28) | A scripted walk started by the deploy. | Its one run never reached the main menu. | walks by hand |

### The proving ground

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-11-06 to 11-29 | One block test, read back in 13 steps. | Grew into the proving ground (owner, #108). | the proving ground |
| 2026-12-05 (026308b93) | A station's proof was keyed by the builder's source, so any builder change sent every station back to a walk. | A builder change that leaves a station's records the same changes nothing. | keyed by the built records and scripts |
| 2026-12-06, stands (3ebf88d16) | **Re-keying by difference**: a proof carries to new game files when the records differ only in fields a walk exercised (11 stations carried at once, ac524eca0). | | |

| 2026-12-07 | A station for each block, walked before a quest used it, and a quest refused for a shape no station had walked. | The quest walk repeats the station (owner, chat 2026-12-07: "Why not just test it on the quest?"). | The quest walk is the proof (`proven --quest-walk`); a station is made only to narrow down a fault a quest walk could not explain; the check reports and never refuses; the open `station:*` items left the pile (`work_status.py drop`). |
| 2026-12-06 | A proving-ground build of named stations failed on "no station covers" a shape, which only a build of every station can judge (3 runs). Now named, not failed, on a partial run. | | |

| 2026-12-06, stands | Recording a hand walk with the fields it exercised now re-keys every other station by difference at once, so nobody has to remember to run it. | | |

### Walks and the play machine's time

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-12-02 to 12-04 (e1714653e) | Scripted batches of stills. | Owner: "the blind script checks have almost always been useless." | walks driven by hand |
| 2026-12-03 to 12-04 | One whole walk of everything at the end. | Walk 3 judged an old plugin. Owner: "unacceptable waste". | a walk loop per place |
| 2026-11-21 to 11-22 | A whole place re-walked after each fix. | 40 minutes a time on Helstrom. | re-look only at what a fix could reach |
| 2026-12-03, stands (5f9e6059f) | **Hand-driven agent walks** (walk_ready.sh gets the game to a start point). | | |
| 2026-12-06 to 12-07 (a6ff4e782) | **The walk queue** (`tooling/walk_queue.py`): who walks next, what, which game files, about how long (measured from the places' time logs). A walker finishing runs `done`, which names who is next. | Each walk its own start, game and film, a walker woken per walk. Owner, chat 2026-12-07: "can't a single walk generally check pretty much everything on the 'waiting to be checked' list all in one walk? ... rather than having to keep starting new sessions/walks?" | one session, one list |
| 2026-12-06, stands (e80ea633d) | **A quest walk's fault is closed only when its cure is seen in the game and its class is taught**: a line in the quest skill that owns the step, and a check or a proven block (`faults teach`; `faults untaught` and churn list the rest). | Owner: the walks of MN01 to MN05 went round fault, fix, try again; "for future quests I want us to be able to get it all right first time". | |
| 2026-12-07, stands (1bffef2cd) | **A quest walk goes through the whole quest**: faults listed, blocks forced past by console and written down (`walkfilm forced`), one list handed back, walked again until it ends with nothing forced (`walkfilm result`). | Owner: "go through the whole thing or as much of it as possible and write down all the faults, blocking and non-blocking". | |
| 2026-12-07, stands | **A place walk forces past its blocks**: a blocker is a fault row passed by console (`faults add --forced`), everything owed behind it checked the same turn, a forced look never `seen`, one batch of cures. | Owner: "doing as much of what is owed as is possible, using the console to overcome blockers". | |
| 2026-12-07, stands | **Each quest walked alone from a console-set start state** (`tools.questform.startstate`), to the seam where the next quest starts; never one walk through several quests. | Owner: "testing each quest one at a time, including that there's seams between them". | |
| 2026-12-07, stands | **True first person, read from the camera**: `hand.sh first` sends view=first until the still's camera reads true first person; a walk's still with the head in view, or in third person not asked for, is refused, and the fault ledger takes no refused still. | After a new game the view was set before the name box closed: the game said first person while the camera sat inside the player's head, which filled a third of the view (stills 10744, 10769, 10772: camera to head 1.6 to 3.8, true first person 4.8), and the still's label said "first person". | |
| 2026-12-07, stands | **One session checks everything**: one list (`tools/ingame/walklist.py`) of every card whose fix is on the play machine, new-game cards first, then place by place, then each quest whole; marked seen or reopened card by card; the board's "being checked" column reads the same list. | | |
| 2026-12-07, stands | **One film a session, cut by place and quest** (`walkfilm start --session`; a chapter at each `walklist begin` or `walkfilm mark`), each place's and quest's film made from its chapters. | Owner, chat 2026-12-07: "Film the whole thing and cut it by place for the purposes of the video files on the artifact." | |
| 2026-12-07, stands | **The machine on only for a full update and its session**: the lead is woken once, when nothing is being fixed and main is ready; no tool starts the machine for part of a batch. | Owner, chat 2026-12-07: "shut down the play machine until a full update is ready for it ... This saves me money on play machine uptime." | |
| 2026-12-08, stands | **A card judged not right is being worked on until a new fix**: a walk's reopening or open fault row puts a card in "being worked on" until a fix made after that verdict is in the shared copy, and "on the play machine" only once an update after that fix; what the machine holds is read from the update's own record (play-machine.json), else the game files its latest still was stamped with. | After the session of 23:55 the column "on the play machine waiting for their check" held cards that session had just reopened (the Market Cave door, MN04, MN05), because a card's old update still counted; and the machine's record was the 11:15 places copy, as later updates copied no changed place. | |

### Checking a quest's directions

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-12-06 | The directions check read each told heading, distance phrase and landmark in the prose against the world's tables, and capped distance phrases by count. | Owner: "We shouldn't have an automated tool checking against the world anyway, it won't be able to get the nuance, just have agents check against the world themselves." | agents follow the ways on the world's data |
| 2026-12-06, stands | **Agents check the ways**: the author walks each journey on `directions facts` (the route planner) and writes from it; the quest reviewer follows the written way leg by leg and says where a player would go wrong. The lane check keeps only bookkeeping (`sends`, a journal entry, every teller's line written). | | |

### Ticks

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-10-31 to 11-29 | Speed ticks: status reports from lanes. | They read commit times, not how the work was done. | the 20-minute tick |
| 2026-11-29, stands (f31e22863) | **The 20-minute tick**: a conversation with each lane about approach and quality. It reads the walk queue. | | |
| 2026-12-04, stands (850f90097, c47eb12b7) | **The two-hourly projection tick**: find the bottleneck by measurement and fix it in that tick. | | |
| 2026-12-07, stands | **Work nobody is on, every tick**: `projection.py --gap`, and an agent for every gap item nobody is on unless a stated dependency or a measurement read then (`free -g`, `uptime`, `heavy_lock status`) stops it. Fixed counts went: two place agents at a time (in the projection's estimate and the old briefs), two test runs at once (cpu_turn), three headless renders (browser_slots), one whole-world job at a time (tooling/heavy), twenty dialogue writers at once (talk-write); memory and processors are admitted by measurement (heavy_lock, which now also admits the look daemon that opens a place's scene; tools/cpu_room.py). | Owner: "About 20 were real fixes nobody was working on - don't allow this going forward ... Do not use arbitrary caps". | |

### Proving a rule in the game

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-12-05 to 12-06 | The order in which a quest's dialogue is offered was "fixed" three times by changing the records and testing our source with unit tests; each time it failed in the game (stations pg02 and pg28, quest MN01). | A unit test on our source says what we meant to build, not what the game reads. | a rule about what the game does is checked on the built plugin, read back from the .esp, and counts as proven only when walked |

### Faults found only by the game files check (2026-12-06)

The game files check of 2026-12-06 14:14 failed on six of seven places, all after green lane checks: five on promises
(quest text reworded by two quest lanes left the places' promise rows naming words no longer said) and Helstrom on
its people (two work stops off the walking mesh) and streets (48 points off the network). The cheapest check for each,
measured: the promises check of all six places takes 3 seconds and needs no build (a quest change now runs it in the
lane check, added by the dialogue lane); people and streets checked against Helstrom's last built place take 134
seconds and 3.1 GB, too much for the two-minute lane check, so main's check runs them for the places a landing
changed, minutes after it lands, and names the lane. Earlier reds in the 48 hours: a quest thing placed inside a
bridge and a tree (twice, the quests' placement check, which needs the built places); a quest record that did not
parse (once: the lane check's parse of changed data catches it); a world file built without its border regions
(the world rebuild stopped before that stage).
On 2026-12-08 Helstrom's plan failed on three people sent to work in a private room whose lock list left them
out (the stock plan's trespass rule), after a green lane check: the draft check now reads the same rule from the
people files in seconds (`stranger_faults`), so a lane meets it first.

| Update | Command run by hand before | Now |
|---|---|---|
| 2026-12-06 | the game files check, its key, then the copy, each by hand | `tooling/update_play_machine.sh`, once, when the machine is free and a walk is next |
| 2026-12-06 | (the update refused its own first run: the world file send asked for the places plugin to be on the machine already, and the update lays the places after it) | the same command; the send leaves the places check to the places step that follows it (PLACES_NEXT) |
| 2026-12-06 | (the mod fetch wrote a mod's hash into mods/dependencies.json and left it uncommitted in the main tree, which stopped the test job) | the update commits what its fetch writes in the same step |

## Measured: the 48 hours to 2026-12-06 13:00

From the job logs (`~/.argonia/jobs`): runs, minutes, runs that failed.

| Step | Runs | Minutes | Failed |
|---|---|---|---|
| Game files check and checked game files | 14 | 153 | 3 (6 checked game files made, none copied onto the play machine whole; both checked game files updates of the play machine stopped at faces) |
| Updates of the play machine | 32 | 268 | 8 |
| Getting the game to a walk's start point | 46 | 205 | 2 (most runs were repeats) |
| World rebuilds | 22 | 157 | 16 |
| Proving-ground builds | 51 | 171 | 22 |
| Lane checks | 64 | 134 | 21 (4 stopped at the test budget) |

Why the failed builds failed. Proving ground: 14 were real faults in the work (32 minutes), 1 was a stale input,
and 7 were the process (13 minutes: three ran out of memory, and partial runs failed a check meant for whole runs).
World rebuilds: 8 were real faults (79 minutes), 2 were stale inputs, and 6 were the process (23 minutes: three
refusals for memory or a tree behind main, three ended red with no check failed).

Why the game was got ready again: 16 times a fresh new game on a build that had not changed (55 minutes); 12 times
because new game files was copied onto the play machine (51 minutes); 7 times the start failed (63 minutes: four loaded the wrong world, two
never reached the menu).

The play machine was up for 953 minutes from 2026-12-05 21:00 to 2026-12-06 12:52. Stills taken in the game (6,335
of them) show it in use for all but 186 of those minutes: nine gaps of more than ten minutes. In eight of the gaps a
copy or a proving-ground build was running, so the machine waited on a build being sent; only one gap, 25 minutes
(03:11 to 03:36), had nothing running. The longest: 44 minutes (23:27 to 00:11) while the quests were copied onto the play machine again
(mn01-qo), 24 minutes (08:58 to 09:22) during an update of the play machine (mn01-lay2), 23 minutes (21:48 to 22:11) during two copy tries.
From 2026-12-06 to 12-07 each walk's start and end was logged by the walk queue (walk-queue-log.jsonl).

Why the game failed to start, 7 times (63 minutes): four (on 12-04) were judged "the wrong world" because the check
read the save's place name, which in Helstrom is the region's; the game was in fact in Helstrom. The check was fixed
on 12-05 (852e76ba6). Two (12-05 16:17 and 16:36) never reached the menu: the still shows the desktop with no game
and the start script wrote nothing back, so each waited out its ten-minute limit. One went to the wrong spot.

Three world rebuilds were marked failed with no check failed: a small-world run refuses if it finds the real world
build written while it ran, and the lane check's world-tables refresh, run beside it, had written its own stamp
there. That stamp is no longer counted (2026-12-06).

The game files check's build rose from 219 seconds to 626 and 789 seconds on 2026-12-06. Its parts, game files checks 2 to 10:
checking and rebuilding the changed places took 1 to 1,292 seconds (Helstrom's plan alone 216 seconds, rerun when
any of its rows changed); scenes 0 to 320 seconds; quests 0 to 227 seconds. Between game files checks 9 and 10 only
proving-ground files changed, yet scenes (320 s) and quests (227 s) were rebuilt: their keys read the whole of
tools/questform and newworld/places, which hold the proving ground's stations. Tested: the scenes and quests were compiled before and after
a real station-only change (2a4d45e11: two new stations, the ledger, stations.py): all 68 scene forms and 5 quest
forms came out byte for byte the same, and neither build imports the proving ground except its load-order reader.
The proof ledger only decides whether a quest is "from proven blocks", a check. So the scenes' and quests' keys no
longer read the proving ground (its load-order reader is keyed as a file), and the proven check is its own step
(under one second) that reruns alone when the ledger or the stations move. Under these keys game files check 10 would have
kept both builds: 547 seconds saved on every station-only change.

Helstrom's plan ran in game files checks 7 to 10 (370, 237, 151 and 216 seconds). In 8, 9 and 10 none of Helstrom's files
had changed: its plan had failed on two problems in its people rows (a trainer with no skill; possessions for
someone who is not a person of the place), and a place whose plan fails is planned again by every game files check, which
then goes on with the old plugin. That is 604 seconds spent on a plan that could only fail the same way. Worse, those game files checks then checked the previous
Helstrom plugin under a commit whose Helstrom rows it did not hold: the "copied onto the play machine the wrong game files" pattern again (checked game files
e6724341e99a79f7 is kept, marked bad with its reason, and the update refuses it). Since 2026-12-06 a changed place whose
plan fails makes the game files check red, naming the place and its rows; nothing is checked. The failure is remembered by
the place's inputs and reported red again, without planning, until they move.

The three biggest costs: building and copying onto the play machine again and again without an update of the play machine that succeeded (421 minutes); getting
the game ready for a walk, mostly repeated (205 minutes); failed rebuilds and proving-ground builds (38 failed runs).

## What stands today, and why

- Lanes land themselves in seconds; main is checked afterwards. Landing was the bottleneck every time it did more.
- Two checks only: the lane check under two minutes, the deploy check under ten. Every finer-grained gate went
  wrong.
- Heavy jobs start when their measured memory fits. Fixed locks and slots ran out of memory or wasted it.
- The play machine gets a checked game files, never one made at copy time. Copying onto the play machine from a moving build folder copied onto the play machine the
  wrong build.
- A set of checked game files is made when a walk at the head of the walk queue needs new game files, not after every landing.
- The shared test runs in its own tree, never the main tree: nothing can move under a run.
- A wake carries one line to act on; a pass wakes no one.
- Walks are by hand, place by place; a station's proof carries over when its built records did not change.
- `check_my_quests.sh` builds over the ready version's places only when its seal holds each place's built shard (the reach check reads them); a seal of the plugin alone falls back to main's places, as a seal without shards stopped every lane's reach check (2026-12-07).
- Our SKSE pack is stored under its content hash (`built-argonia-skse-<sha12>.tar`, local and the private cache), and a lane records its own with `stack.py record-built`; main's row moves only when the lane lands. A lane's pack written over the one name main records turned the shared test red (2026-12-07).
- The shared test refuses a version while any pack of ours the update copies (argonia-skse, argonia-soundtrack) is neither here nor cached by its recorded hash (`stack.py packs-present` in places_deploy's preflight): an update failed on a pack only the legacy name held (2026-12-07).
- The update copies the mods from a tree of its own at the ready commit (`stack.py stage --ready`), never the main working tree, which stopped it while main had moved on; every job but the shared test and the update stands first for the out-of-memory killer (OOMScoreAdjust 500), after the update was killed mid-copy (2026-12-07).
- A stream is a connected viewer that is being sent a picture (over 2000 kbps out), never a viewer alone: a connection left open in Sunshine's or DCV's record read as the owner streaming while agents walked and filmed, and stopped their work (owner, 2026-12-07).

## Tried and found slow: do not go back to

- The whole test suite on every commit.
- A hand-kept map of which tests each file reaches (the scoped gate).
- The lead landing lanes, a landing queue, or any build inside a landing.
- Checking the web pages at landing.
- A tool judging directions prose against the world (headings, landmark order, distance words, a phrase cap).
- A single lock, or a fixed number of slots, for heavy jobs.
- A fixed number of agents, test runs or renders at once; known work left with no agent on it.
- Copying onto the play machine from the live build folder at copy time.
- Making a new checked game files after every landing.
- Running the shared test in the main tree, and any hold, refusal or guard to keep that tree still under it.
- Gating heavy-job admission on a swap rate (it read recovery as pressure): admission is memory, charged.
- Spot play machines and standby machines; a second play machine (owner, 2026-12-07: "We will only ever have one play machine").
- Scripted walks and batches of stills.
- One whole walk of everything at the end; a whole place re-walked after each fix.
- Rebuilding the far view (LOD) with every change.
- Keying a station's proof by the builder's source.
- A station for every block before a quest may use it, and refusing a quest for an unwalked station.
- An agent walking the directions people give in the game (they are checked on paper against the world's data).
- Copying onto the play machine game files that no checked game files holds (`--quests-only`).
- Proving a rule about what the game does with unit tests on our source alone.
- Keying a build on what only its checks read.
- A game files check that goes on past a failed place plan with the previous plugin.
- Building a lane's quest builder into the shared out/tools folder for its own checks (another lane's build there
  between a build and its run checked a change with the other lane's builder; check_my_quests builds into a folder of
  the tree's own, ARGONIA_PLUGIN_BIN).
