# How our work gets from a change to the game: what we have tried

This is the record of every way we have tried to land work, check it, build it, ship it to the play machine and
walk it, with why each was changed. Read it before changing any of these, and add a row in the same commit as the
change, so we never go back to something already found slow.

## The words used here

- **A lane** is one agent's piece of work, done on its own copy of the code (a worktree) and its own branch.
- **Landing** is putting a lane's finished commits onto main, the shared line of work everyone builds from.
- **The lane check** (`make land`) is the quick check a lane runs before it lands: no game files, code style, the
  tests beside the code it changed, the draft check of each place it changed. It must take under two minutes.
- **The main check** runs on main after each landing, in the background; it never stops a landing.
- **The deploy check** (`make check-all`) is the longer check, under ten minutes, run once before a deploy and at
  the close of a phase.
- **A build** turns our records into the game's files: the plugins (the .esp files the game loads), the people's
  faces, the place files.
- **A preflight** (`places_deploy.sh --preflight`) builds everything from main on the build machine and checks it,
  without sending anything to the play machine.
- **A seal** is the saved result of a green preflight: a folder holding every built file with its fingerprint (a
  hash), the main commit it was built from and the checks it passed. It exists so the play machine is sent exactly
  what was checked, even if main moves on meanwhile.
- **A lay** sends a build (today, a seal) to the play machine and sets it up there.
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
| 2026-11-29 to 12-05 | A lane borrowed main's built outputs, then built its own, and a landing moved built places into main (publish.py). | Landings failed under load; checks judged stale builds. | nothing of a lane's build is carried; main is built by the preflight |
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

### Building

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-10-28, stands (04d5f77ad; decision 0037) | **Long jobs run under job_guard**: named, logged, resumed after an interruption. | | |
| 2026-11-19 to 11-29 (e14849832) | One machine-wide lock for heavy place builds. | Heavy jobs side by side ran the machine out of memory. | counted slots |
| 2026-11-29 to 12-05 (9f0b8375c) | A queue with a fixed number of slots for heavy jobs. | Fixed slots either wasted memory or ran out of it. | admission by measured memory |
| 2026-12-05, stands (3f8e83fce) | **A heavy job starts when its measured memory need fits** (heavy_lock). | | |
| 2026-11-11, stands (307d94974) | **The world rebuild runs only the stages a change made stale**; the ground is never regenerated. | | |
| until 2026-12-05 | The far view (LOD) rebuilt with changes. | Owner: "super slow ... keep redoing it". | LOD built once, at the very end |

| 2026-12-06, stands | Jobs marked progress in docs/work-status.jsonl in the main tree and left it uncommitted for hours; a lane's chained command (a change of folder into a removed worktree, then a hard reset to main) ran in the main tree and threw away two marks. The marking tool now commits each mark at once, and the shell guard refuses a hard reset, a checkout of everything and a forced clean in the main tree. | | |

### Building for the play machine: preflight and seal

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-11-10 to 12-05 (22ad46c66) | The lay read whatever the build folder held when it ran. | The record named one build while another was laid (dcf21d6de); a stale build failed 28 seconds after the machine started (61b87306f); three lays re-ran the whole build because main had moved. | preflight and seal |
| 2026-12-05, stands (5648f779e, a877b2d0c) | **The preflight**: every build step on the build machine, nothing sent; resumable, keyed by its inputs. | | |
| 2026-12-06, stands (9fc421eae) | **The seal**: a green preflight's files kept with fingerprints; the lay checks fingerprints only (0.9 s on 401 MB) and never rebuilds. | | |
| 2026-12-06, the same day | Fixes as each failed: a seal is only of a commit (a lane's half-edited files had blocked it, 9b8915c9b); it carries Argonia.esp (0ade7dced); it holds every face (one held none for 132 people, and its lay failed half-way, 98f1e3fd4). | Six seals were made that day and none was laid whole: a new seal followed each landing. | sealing when a walk needs it (below) |

### Laying on the play machine

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-10-30 to 11-07 | A full lay to spot machines, with two standby machines. | Spot machines were taken back mid-job (91e5eb233). | the one on-demand machine (decision 0039) |
| 2026-11-10, stands (22ad46c66) | **places_deploy.sh** lays the places plugin, scenes, quests, scripts and faces; since 12-05 in resumable steps that skip what the machine already has. | | |
| 2026-12-05 to 12-06 (ea39cf259) | `--quests-only`: quests rebuilt and laid over the places the machine held, with no seal. The first one took 8 tries and about 115 minutes (5 failed). | It laid a build no seal held, the pattern that laid wrong builds before. | a preflight (only stale stages rerun) and a lay of its seal |
| 2026-12-06, stands | **A dry run of a lay** (`--seal=<key> --dry-run`) says which machine steps would run and how many files each folder would send and delete, from this machine's record of its last send; each lay step logs its seconds. | | |
| 2026-12-06, stands | **The game's start fails within 90 seconds** when the game never appears, instead of waiting ten minutes; **a walker may keep the running game** (`walk_ready.sh --keep`) when it holds the same build and the walk needs no save. | Two starts waited ten minutes each on a bare desktop; 16 new games were started on an unchanged build (55 minutes). | |
| 2026-12-02 (59be59e28) | A scripted walk started by the deploy. | Its one run never reached the main menu. | walks by hand |

### The proving ground

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-11-06 to 11-29 | One block test, read back in 13 steps. | Grew into the proving ground (owner, #108). | the proving ground |
| 2026-12-05 (026308b93) | A station's proof was keyed by the builder's source, so any builder change sent every station back to a walk. | A builder change that leaves a station's records the same changes nothing. | keyed by the built records and scripts |
| 2026-12-06, stands (3ebf88d16) | **Re-keying by difference**: a proof carries to a new build when the records differ only in fields a walk exercised (11 stations carried at once, ac524eca0). | | |

| 2026-12-06 | A proving-ground build of named stations failed on "no station covers" a shape, which only a build of every station can judge (3 runs). Now named, not failed, on a partial run. | | |

| 2026-12-06, stands | Recording a hand walk with the fields it exercised now re-keys every other station by difference at once, so nobody has to remember to run it. | | |

### Walks and the play machine's time

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-12-02 to 12-04 (e1714653e) | Scripted batches of stills. | Owner: "the blind script checks have almost always been useless." | walks driven by hand |
| 2026-12-03 to 12-04 | One whole walk of everything at the end. | Walk 3 judged an old plugin. Owner: "unacceptable waste". | a walk loop per place |
| 2026-11-21 to 11-22 | A whole place re-walked after each fix. | 40 minutes a time on Helstrom. | re-look only at what a fix could reach |
| 2026-12-03, stands (5f9e6059f) | **Hand-driven agent walks** (walk_ready.sh gets the game to a start point). | | |
| 2026-12-06, stands (a6ff4e782) | **The walk queue** (`tooling/walk_queue.py`): who walks next, what, which build, about how long (measured from the places' time logs). A walker finishing runs `done`, which names who is next. | Walks queued behind lays and behind each other with nobody saying who was next. | |

### Ticks

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-10-31 to 11-29 | Speed ticks: status reports from lanes. | They read commit times, not how the work was done. | the 20-minute tick |
| 2026-11-29, stands (f31e22863) | **The 20-minute tick**: a conversation with each lane about approach and quality. It reads the walk queue. | | |
| 2026-12-04, stands (850f90097, c47eb12b7) | **The two-hourly projection tick**: find the bottleneck by measurement and fix it in that tick. | | |

### Proving a rule in the game

| When | What we did | Why it changed | What replaced it |
|---|---|---|---|
| 2026-12-05 to 12-06 | The order in which a quest's dialogue is offered was "fixed" three times by changing the records and testing our source with unit tests; each time it failed in the game (stations pg02 and pg28, quest MN01). | A unit test on our source says what we meant to build, not what the game reads. | a rule about what the game does is checked on the built plugin, read back from the .esp, and counts as proven only when walked |

## Measured: the 48 hours to 2026-12-06 13:00

From the job logs (`~/.argonia/jobs`): runs, minutes, runs that failed.

| Step | Runs | Minutes | Failed |
|---|---|---|---|
| Preflight and seal | 14 | 153 | 3 (6 seals made, none laid whole; both seal lays stopped at faces) |
| Lays | 32 | 268 | 8 |
| Getting the game to a walk's start point | 46 | 205 | 2 (most runs were repeats) |
| World rebuilds | 22 | 157 | 16 |
| Proving-ground builds | 51 | 171 | 22 |
| Lane checks | 64 | 134 | 21 (4 stopped at the test budget) |

Why the failed builds failed. Proving ground: 14 were real faults in the work (32 minutes), 1 was a stale input,
and 7 were the process (13 minutes: three ran out of memory, and partial runs failed a check meant for whole runs).
World rebuilds: 8 were real faults (79 minutes), 2 were stale inputs, and 6 were the process (23 minutes: three
refusals for memory or a tree behind main, three ended red with no check failed).

Why the game was got ready again: 16 times a fresh new game on a build that had not changed (55 minutes); 12 times
because a new build was laid (51 minutes); 7 times the start failed (63 minutes: four loaded the wrong world, two
never reached the menu).

The play machine was up for 953 minutes from 2026-12-05 21:00 to 2026-12-06 12:52. Stills taken in the game (6,335
of them) show it in use for all but 186 of those minutes: nine gaps of more than ten minutes. In eight of the gaps a
lay or a proving-ground build was running, so the machine waited on a build being sent; only one gap, 25 minutes
(03:11 to 03:36), had nothing running. The longest: 44 minutes (23:27 to 00:11) while the quests were laid again
(mn01-qo), 24 minutes (08:58 to 09:22) during a lay (mn01-lay2), 23 minutes (21:48 to 22:11) during two lay tries.
From now each walk's start and end is logged by the walk queue (walk-queue-log.jsonl).

Why the game failed to start, 7 times (63 minutes): four (on 12-04) were judged "the wrong world" because the check
read the save's place name, which in Helstrom is the region's; the game was in fact in Helstrom. The check was fixed
on 12-05 (852e76ba6). Two (12-05 16:17 and 16:36) never reached the menu: the still shows the desktop with no game
and the start script wrote nothing back, so each waited out its ten-minute limit. One went to the wrong spot.

Three world rebuilds were marked failed with no check failed: a small-world run refuses if it finds the real world
build written while it ran, and the lane check's world-tables refresh, run beside it, had written its own stamp
there. That stamp is no longer counted (2026-12-06).

The preflight's build rose from 219 seconds to 626 and 789 seconds on 2026-12-06. Its parts, preflights 2 to 10:
checking and rebuilding the changed places took 1 to 1,292 seconds (Helstrom's plan alone 216 seconds, rerun when
any of its rows changed); scenes 0 to 320 seconds; quests 0 to 227 seconds. Between preflights 9 and 10 only
proving-ground files changed, yet scenes (320 s) and quests (227 s) were rebuilt: their keys read the whole of
tools/questform and newworld/places, which hold the proving ground's stations. Tested: the scenes and quests were compiled before and after
a real station-only change (2a4d45e11: two new stations, the ledger, stations.py): all 68 scene forms and 5 quest
forms came out byte for byte the same, and neither build imports the proving ground except its load-order reader.
The proof ledger only decides whether a quest is "from proven blocks", a check. So the scenes' and quests' keys no
longer read the proving ground (its load-order reader is keyed as a file), and the proven check is its own step
(under one second) that reruns alone when the ledger or the stations move. Under these keys preflight 10 would have
kept both builds: 547 seconds saved on every station-only change.

Helstrom's plan ran in preflights 7 to 10 (370, 237, 151 and 216 seconds). In 8, 9 and 10 none of Helstrom's files
had changed: its plan had failed on two problems in its people rows (a trainer with no skill; possessions for
someone who is not a person of the place), and a place whose plan fails is planned again by every preflight, which
then goes on with the old plugin. That is 604 seconds spent on a plan that could only fail the same way. Worse, those preflights then sealed the previous
Helstrom plugin under a commit whose Helstrom rows it did not hold: the "laid the wrong build" pattern again (seal
e6724341e99a79f7 is kept, marked bad with its reason, and the lay refuses it). Since 2026-12-06 a changed place whose
plan fails makes the preflight red, naming the place and its rows; nothing is sealed. The failure is remembered by
the place's inputs and reported red again, without planning, until they move.

The three biggest costs: building and laying again and again without a lay that succeeded (421 minutes); getting
the game ready for a walk, mostly repeated (205 minutes); failed rebuilds and proving-ground builds (38 failed runs).

## What stands today, and why

- Lanes land themselves in seconds; main is checked afterwards. Landing was the bottleneck every time it did more.
- Two checks only: the lane check under two minutes, the deploy check under ten. Every finer-grained gate went
  wrong.
- Heavy jobs start when their measured memory fits. Fixed locks and slots ran out of memory or wasted it.
- The play machine gets a sealed build, never one made at lay time. Laying from a moving build folder laid the
  wrong build.
- A seal is made when a walk at the head of the walk queue needs a new build, not after every landing.
- Walks are by hand, place by place; a station's proof carries over when its built records did not change.

## Tried and found slow: do not go back to

- The whole test suite on every commit.
- A hand-kept map of which tests each file reaches (the scoped gate).
- The lead landing lanes, a landing queue, or any build inside a landing.
- Checking the web pages at landing.
- A single lock, or a fixed number of slots, for heavy jobs.
- Laying from the live build folder at lay time.
- Making a new seal after every landing.
- Spot play machines and standby machines.
- Scripted walks and batches of stills.
- One whole walk of everything at the end; a whole place re-walked after each fix.
- Rebuilding the far view (LOD) with every change.
- Keying a station's proof by the builder's source.
- Laying a build that no seal holds (`--quests-only`).
- Proving a rule about what the game does with unit tests on our source alone.
- Keying a build on what only its checks read.
- A preflight that goes on past a failed place plan with the previous plugin.
