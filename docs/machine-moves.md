# Machine moves lose nothing

The owner, 2026-10-31: the xLODGen distant terrain made on the g4dn existed only in that machine's MO2 folder,
and went when the machine was terminated in the move to the g6. "We may have to move machines again in future.
We must lose nothing in such moves."

## The rule

Nothing lives only on a machine. What is built is never made again, so each built layer of the world goes to the bucket as it is recorded
(`tools/newworld/built.py store`, the last step of every writing; `edit.sh fetch <layer>` brings it back). Anything a machine makes that the repo cannot rebuild in minutes is written to the
private bucket by the job that makes it, when it is made. For the play machine that is: the saves (`saves-sync.ps1`
to the saves bucket every 5 minutes and on a spot notice) and the mod archives (`stack.py` caches every archive it
fetches in the bucket's `mods/`). Everything else on it (Steam's install, MO2's layout, Pandora's output, our
plugin) is remade by `create.sh`, `setup.ps1`, `stack.py install` and `deploy.sh`. On 2026-11-05 the play machine
was terminated with its disk and nothing the new goal needs was lost, for that reason.

## Built tools in ~/.argonia/bin

Each binary there is built from the repo, never ahead of it: `nifdump` (the NIF reader behind the studio's meshes)
from `tools/places/assets/nifdump/nifdump.cpp` by `tools/places/assets/nifdump/build.sh` (nifly at the commit
`infra/build-vm/toolchain.lock` pins; `NIFDUMP_OUT=<path>` builds a trial copy elsewhere). A change to the source
is committed before the shared copy is rebuilt from it; the header it writes only gains fields, so code that reads
fewer of them keeps working. After a change to how meshes are converted (`nifglb.VERSION`), the converted-mesh cache
is warmed for the drafted places from the main tree so no studio open pays for it:
`~/.argonia/bin/heavy ~/.argonia/venv/bin/python -m tools.places assets warm draft.helstrom draft.jal-veesa
draft.outpost-m11-m63 draft.outpost-m13-m65 draft.outpost-m6-m66 draft.proving-ground draft.tribal-camp-m2-m68`.

## The build VM's disk

The owner pays for the build VM's disk by its size (120 GB gp3, about $11 a month), so it must never need to grow.
`tooling/disk.sh report` shows what fills it, by kind. Where every gigabyte is (measured 2026-11-29, 116 GB disk;
unique bytes, a hard link counted once):

| What | GB | Needed because | Kept lean by |
|---|---|---|---|
| Staged mod packs (`~/.argonia/stack/MO2/mods`, 137 rows; 14.4 of their own, the rest shared with the asset folders by hard link; BM&V alone 18.6 before the cut) | 41 → 27 | the studio, the asset pool, the place sources, the checks and the world build read what the records reach; `stack.py push` sends them | `tooling/pack_cut.py`: a model or texture no record reaches goes (13.7 GB on 2026-11-29, 11.7 of it BM&V) |
| The owner's Skyrim SE install (`~/games/skyrimse/Data`) | 16 | vanilla records and the archives every texture, model and sound check resolves against | nothing to cut: the checks read every archive |
| The new world's asset-only folders (`~/games/skyrimse/newworld-assets`) | 2.6 unique (16 shared with the stack by hard link) | the asset pool's rows that are not staged | a proper stage moves a row into the stack; its copy here then goes |
| The main tree's `out/` | 20 → 9.4 | the current world file (2.3), place assets as models for the studio (2.4), landcover (0.6), the studio's search, shapes and caches (1.2), terrain references for the checks (0.4), the Atlas, each place's built check | navmesh input rasters (300 MB per build) go once the build ended; the art workshop (3.1) moved to the bucket |
| Lane worktrees | 6.1 | 18 live lanes; each goes when it lands | the worktree tidy |
| Studio compressed copies (`~/.argonia/cache/studio-z`) | 3.9 → 0 | none: 12 of 38,794 kept copies were read again | the studio compresses each full send afresh; tidy deletes old copies |
| Tools, venvs, models, dotnet, Claude, VS Code, caches | about 9 | running builds and sessions | the existing rules (pip, Claude versions, VS Code servers, transcripts) |
| The system (`/usr`, `/var`) | 5 | the OS | — |

The bucket `s3://argonia-private-050977237313` (2026-11-29): `mods/` 22.2 GB in 215 archives (the only copy of the
mod cache we fetch from: never pruned), `nw/` 4.9 GB (LOD 3.5, world files 0.6, terrain 0.3, music 0.15; pruned to
what is referenced or newest; `nw/farland/`, `nw/faces/kept/` and `nw/lodmodels/kept/`, the only stored copies of what is
made once, never pruned), `shadercache/` 0.1, `places/` 0.001; about $0.60 a month. No machine images and no
EBS snapshots exist. Incomplete multipart uploads and versioning cannot be listed by the build VM's role.

**The owed stage, run at the final deploy.** 72 rows of `mods/dependencies.json` (the armour and weapon packs adopted
on 2026-11-24, and five asset packs laid by hand in `~/games/skyrimse/newworld-assets`) have no stage record
(`stack.py plan` lists them). The deploy runs, from a tree level with `origin/main`:
`tooling/job_guard.sh run stage -- ~/.argonia/venv/bin/python infra/gpu-box/stack.py stage`, then
`stack.py push`, then `tools/newworld/edit.sh write` for the records the new mod list reaches. It
fetches each row from the bucket one at a time and unpacks it beside its staged copy: about 2.4 GB lands, with a
peak of about 1 GB more per row, and it refuses to start under 10 GB free (`--reserve-gb`, never under 3). After
the push the copies of those five rows under `newworld-assets` are duplicates and go, and the next tidy cuts the
new rows to what the records reach.

**Rows laid only to be pushed.** A row the build VM's tools never read (frameworks, animations, the HUD, shader
mods) need not stay here between deploys: `stack.py stage` lays any row whose folder is missing again from the
local archive or the bucket, and `push` sends only rows whose record changed. Measured 2026-11-29 these rows hold
under 1 GB together (the packs' 26 GB of their own bytes is 18.6 GB BM&V, a place source), so the cut works at the
grain of files, not rows.

### The disk's own limit

The volume (`vol-0bb0d876067d6de46`, gp3, 200 GB) is provisioned 3,000 operations and 125 MB a second; the machine
(m7i-flex.xlarge) sustains 3,600 and 78 MB, with bursts above. Operations are what runs out, and swap is what spends
them: over the ten-minute rows of 16 to 25 Dec with load, the 19 at 2,900 operations or more had 4,100 pages a second swapped, 27%
of the processors' time waiting on the disk and 71% busy (84 to 86% under 2,000 operations), and no row with under 1,000 swapped pages passed
2,000 operations.

So swap goes to memory first: zswap (zstd, a pool of at most 20% of memory) is on, set at every boot by
`/etc/tmpfiles.d/argonia-zswap.conf`, which `infra/build-vm/install.sh` writes. Measured 25 Dec, the same lanes running:

| | Before (00:40Z, 290 s) | With zswap (00:56Z, 180 s) |
|---|---|---|
| Swap read from the disk, pages/s | 1,540 | 50 |
| Swap written to the disk, pages/s | 2,119 | 139 |
| Ten-second samples at 2,900 operations or more | 4 of 28 | 0 of 18 |

4.1 GB of swapped pages stood in 1.5 GB. `grep -E '^(zswp|pswp)' /proc/vmstat` counts pages kept in memory against
pages that reached the disk. The volume's limit was not raised: with swap off the disk nothing measured reaches it. If
rows of `sar -d` stand at 3,000 again with `pswpin` low, `aws ec2 modify-volume --iops 4000` does it with no downtime, once
in six hours, for $5.80 a month ($0.0058 an operation; throughput $0.046 a MB/s; London).

## Tidying is automatic

`tooling/disk.sh tidy` is the one tidy of the disk, the lane worktrees and the bucket (the rules are
`tooling/tidy.py`). It deletes and never archives, is safe to interrupt and to run twice, and removes a thing only
when a named rule proves nothing needs it. `tidy --dry-run` prints exactly what would go and why, and what is kept
and by which reference. It never holds anyone: above the disk floor it returns at once (only week-old Claude
transcripts go; `TIDY_FULL=1` runs it all), one runs at a time (a second says "already running" and returns), a pass
ends at its 90 s budget, and `--quiet` prints one line.

A pass is a list of steps (`tidy_steps`), each finding and deleting its own rubbish inside its own share of the budget
(half of what is left), so no scan stands in front of another step's deletions. The steps that free the most go first
in every pass: ended lanes' worktrees, mod archives the bucket holds, finished kit checkouts, then navmesh rasters, game
file sets and packs, decoded kit pieces, the place tools' unread pieces, lane scratch, converted models. A step cut at its share leaves deleted what it had
found; what a pass did not reach or cut goes before the other small steps in the next one
(`~/.argonia/state/tidy-steps.json`), the worktrees go on after the last one judged, and verdicts on lane files are kept
(`tidy-verdicts.json`). The pass's line says which steps it did not finish. A new kind of large rubbish is a new step
with its place in that order. `tooling/disk.sh tidy --only "<step>,<step>"` runs the named steps alone, whatever is
free; `TIDY_BUDGET_S=600` before it gives a hand run longer. Nobody has to ask for the tidy; it runs:

| When | Where it is wired | What runs |
|---|---|---|
| Every session start | the SessionStart hook in `.claude/settings.json` | all of it under the floor, quietly; the bucket once a day |
| A deliberate stop | `tooling/agent_stop.sh`, before the marker | all of it |
| A lane lands | `tooling/land.sh <worktree>` (every lane, a place lane too) | that lane's worktree and branch |
| Free disk under a tenth of the disk (DISK_FLOOR_GB) | `tooling/job_guard.sh run`, before the job starts | worktrees and disk, never the bucket; at most every 20 minutes (`TIDY_AGAIN_MIN`), sooner once 1.5 GB more is gone or under 5 GB is free |

Git's own clean-up is off (`gc.auto 0`, set by `tooling/worktree.sh` and by every tidy, so a new clone has it): it could start
inside any git command of any worktree, which then waited on it. A tidy, above the disk floor or under it, that finds over
6,700 loose objects starts `tooling/tidy.py gc` through the machine's admission and does not wait for it (89 s and 0.5 GB,
2026-12-25). It lets an update of the play machine, a landing or a level end first, and prunes nothing younger than two
weeks, since another worktree may be mid-commit. Its result is a line in `tidy.log`.

Every deletion writes its line, with its time, to `~/.argonia/state/tidy.log`, however quietly the tidy ran.

**The main tree is kept level by itself.** The main tree is the one the studio serves; `tooling/level_main.sh`
brings it level with `origin/main`, clearing only provably stale leftovers (copies of committed work) and never the
owner's `edits/` folders, his autosave or real unlanded work, which it names and exits non-zero on. It runs at every
landing, after every push from the main tree, at the end of a job that ran from the main tree when a level waited
for it, and from the studio (start, every minute, before serving a place); session start prints its one line. It is
the only sanctioned way to level the main tree: `git restore`, `checkout <path>`, `stash` and `reset --hard` stay
refused (`tooling/shell_guard.py` names it). How the studio uses it: docs/design/place-studio.md, "The studio serves
the latest".

**Ended lanes.** A lane in `~/argonia-wt` goes half an hour after its last change (`TIDY_ENDED_H`), not three hours, once
no warm agent works in it (`lanes_worked`: ten of its tool calls name it; warm is a transcript written within the hour), it is over
three hours old and everything in it is on main. Its folder is renamed `.tidied-<name>` before it is deleted, so a pass cut half way leaves a name the next one deletes.
A worktree a running command names on its line is in use, as one a process stands in is.

**Lane worktrees.** A lane worktree goes, with its branch, when nothing works in it (its session's lock is dead, no
process stands in it, no job was started from it), nothing in it changed for 3 hours, and all its content is on
`origin/main`. A lane branch whose worktree is already gone goes by the same rule on its tip. Content is compared,
never commit ids: the worktree as it stands (commits, uncommitted edits, untracked files) is merged into main, and
what the merge would not change is landed. A file the merge would change is still landed when main's history since
the fork held the lane's version or took its change and then moved on, when every run of words the lane added
stood in the file on main at some point, or when it lies in a generated tree (`plugin/Argonia`, the records list,
the story database) that main regenerated after the lane last wrote in it. Place files are hand-edited and never
count as generated. A worktree or branch with anything else is kept and named with its age, at every session
start; idle for a day it is named as abandoned work, to land or to delete on the lead's decision.

**Kit checkouts.** A lane's worktree of the city kit's repository (`~/codex-city-kit-builder`, 40 MB to 1.2 GB each)
goes when it has been idle three hours with nothing working in it, its commit is on a branch of origin and it holds
nothing but that commit's files; one with a build output, a ledger or an environment stays, for its lane to clear.

**Disk.** The spool of every job that ended over two days ago (`~/.argonia/jobs`; a queued, running or cut-off job
is never touched), tool scratch under `/tmp` untouched for two days, a session's scratch folder once the session
has ended (no process of it runs, its transcript has not been written for three days) and nothing in the folder
changed for two days, and the cached mod archives the
bucket's `mods/` holds once they pass 1 GB or the disk is under its floor (`stack.py evict` checks each against the
manifest's hash first; `stack.py fetch` takes it back in minutes); sets of game files no mark names, downloads cut
off, packs of ours under a name no row gives them that the bucket holds, and parsed source bundles unread for two days.
Under the floor alone: the place tools' cached pieces and the C# tool's builds unread for a day (the finest the file
system tells: it marks a read once a day), and, last of the large ones, the studio's converted models and textures of
the main tree (`out/places/assets/mesh` and `tex`), the longest unused first and only as many as the floor needs, none
used in the last three hours. A converted model is made again from the mods on the next ask, 0.11 s each (3,362 models
in 381 s, the warm report), so the first opening of a place whose models went takes up to a minute more. The rest of
the main tree's `out/places` (shards, bundles, plugin, search, catalogue) is what lanes and the studio read as built
and stays. Also: subagent transcripts
(`~/.claude/projects/<project>/<session>/subagents/`) unwritten for 7 days, of a session that has ended by the
same test (top-level session transcripts are never touched); VS Code CLI servers (`~/.vscode/cli/servers/Stable-*`)
but the newest and any a running process uses; Claude CLI versions (`~/.local/share/claude/versions`) but the one
`claude` resolves to, the newest other and any a process runs; and the pip cache (`~/.cache/pip`) once it passes
200 MB. `disk.sh report` shows how much of the transcripts is subagent transcripts. Also: the navmesh tool's input
rasters (`in/*.f32`, `in/*.u8` of every place, draft-check and sample navmesh build, never the world's own) once their
build has ended: they hold the whole province, 340 MB whatever the place's size, and every build writes them whole. A
place's build deletes its own (`tools/navmesh` `drop_inputs`); the tidy takes what a stopped build left; the studio's compressed copies cut to their newest 1.5 GB
(`TIDY_ZCACHE_GB`). Installed mods are never thinned: a place drafted later carries from them, so every file a mod installs is kept whether anything uses it yet or not. The staged mod packs (`~/.argonia/stack`) are never the tidy's: only stack.py's own commands (stage, prune, evict) change them, and the tidy refuses any path under them; `tooling/pack_cut.py --dry-run` only lists. `python3 tooling/stack_record.py check` reads the installed record against the disk (0 missing is the rule; the update of the play machine says any miss loudly and the deploy check is red on it); `python3 infra/gpu-box/stack.py stage --again $(python3 tooling/stack_record.py rows)` lays a mod with a file missing whole again.

**Bucket** (`s3://argonia-private-050977237313`). Things are deleted only under `nw/terrain/`, `nw/plugin/` and
`nw/lod/`, and there only a build that no reference names, that is not the newest, and that is over a day old.
The references: the current terrain build (`out/newworld/terrain/build.json`); every terrain build a built place's
held ground names (`newworld/sources/terrain_held.json`); the current world file (`out/newworld/plugin`); the world
file on the play machine (the newest uploaded up to the time `lod.sh send` recorded in
`out/newworld/verify/play-esm.sha256`); the LOD on the play machine (the key whose `dyndolod` step marker under
`~/.argonia/lod-steps` is newest); any build id a tracked `.json` file names. The first three are read from the
main tree and from every lane worktree. `mods/` (the mod cache) and every other prefix are listed and never touched.

### Why worktrees were orphaned, and what prevents each

| Mechanism | What prevents it now |
|---|---|
| Nothing removed a lane's worktree when the lane ended: the Agent tool keeps a worktree that has changes, and landing was a hand rebase and push that stopped there. | `land.sh` lands and removes in one command; the tidy removes any that is missed. |
| A landed branch looked unlanded: the rebase gave its commits new ids, so `git cherry`, `git branch -d` and an ancestry test all said "not on main", and nobody dared delete it. | The tidy and `land.sh` compare content, never ids (`disk.sh landed <worktree>`). |
| Lanes ended with uncommitted generated files (the record YAML and the records list a build rewrites: up to 339 changed and 259 untracked files in one worktree), so every old worktree looked like unfinished work. | Generated trees count as landed once main regenerated them; a lane leaves its worktree clean and committed before it returns (CLAUDE.md, the delivery agents' rules). |
| The tidy ran only when someone asked, and archived to the bucket, which the owner's rule "delete, never archive" had since ruled out; so it was not run. | It deletes, and runs from the four triggers above. |
| A session that died left its worktree locked. | A lock counts only while the process it names is alive. |

## Waking the build machine: a fresh session reads the handover

The build machine starts at boot, from the owner's GitHub words (the wake workflow), from the studio's address, or
from the console. `infra/build-vm/resume.sh` (run by `argonia-resume.service` at boot and by the watchdog when Claude
died without a reboot) picks a mode from the clean-stop marker and the inbox: `resume` (work was part-way), `wake`
(the owner wrote, or a job ended, after a clean stop) or `idle` (nothing to do; Claude waits at its prompt, reading
nothing). A studio start never resumes. While Claude is alive, `owner-wake.sh` types the wake prompt into the live
session instead (`tmux argonia:0`), and the end of a chain that asked for a wake reaches it through `state/agent-wake-pending` (`agent-wake.sh <job>`); other notices go to `state/notices.jsonl`, read by the tick.

A resume or a wake then starts a **fresh** session with its prompt (`infra/build-vm/prompts/resume.md` or `wake.md`):
read `~/.argonia/state/handover.md`, the wake-pending file and CLAUDE.md's session start. It continues the last
conversation (`claude --continue`) only while the prompt cache is still warm: the lead's transcript written within
`WAKE_RESUME_WARM_MIN` minutes (default 50; the cache here lives an hour; set it in the environment or in
`state/wake-resume-warm-min`). Continuing a cold conversation reads its whole context back at cache-write price: the
lead's resumes cost 340,000 to 800,000 tokens each, a fresh start about 30,000 before it reads the session-start
files. Parallel lane sessions are reopened only with a continued resume. The rule is `tooling/handover.py decide`;
`resume.sh --dry` prints the mode, the session kind and the command without starting anything.

A fresh session knows nothing of the last conversation, so what matters is in files: `tooling/handover.py write`
puts the last lead's open lanes (each agent whose worktree still exists: worktree, branch, brief's first line and the
whole brief under `state/handover-briefs/`, last commit, uncommitted files, whether it handed back), the jobs, the stop's
reason and the lead's notes (`handover.py note "<line>"`: promises to the owner, what is next) into
`state/handover.md`. It is written at a clean stop (`tooling/agent_stop.sh`), every 10 minutes while Claude runs (the
watchdog) and at every boot before Claude starts. A fresh session cannot message an old session's agents: a lane not
handed back gets a new agent of its type on its worktree with its whole brief, told to continue from its branch; one
handed back is landed. Permissions are the same either way: both run
`claude --permission-mode auto --model claude-fable-5-2 --effort medium` with the project's `.claude/settings.json`.

Every start carries `--remote-control "argonia <UTC date and time> <mode>"` (with the owner issue that woke it on a
wake), so the owner can open it from the Claude app or the browser by that name. One lead session runs at a time, in
tmux session `argonia`: a window closes when its Claude exits (no shell is kept behind), and `tooling/session_tidy.sh`
(the watchdog every 2 minutes, and `resume.sh` before a start) closes any window with no Claude process under its pane
and no client attached. A window with a live Claude is never closed. The idle stop powers the machine off, which ends
the session with it; after a clean stop the session waits at its prompt until then.

## Interrupts: the job queue survives a reboot

The build VM is a spot instance (reclaimed twelve times on 2026-11-02) and comes back within minutes. Every
`job_guard.sh run` spools what a relaunch needs under `~/.argonia/jobs` (on the root EBS volume, so it survives the
reboot): `<name>.cmd` (argv, NUL-separated), `.cwd`, `.env` (ARGONIA_* and PATH), `.seq` (launch order), `.gpu`
(the game machine whose lock it takes) and `.state` (queued, running, done, stopped). At boot the systemd --user unit
`argonia-job-resume.service` (lingering is on for ubuntu, so it starts without a login; laid once by
`tooling/job_resume.sh --install`) runs `tooling/job_resume.sh`, which relaunches in `.seq` order, through the
normal `job_guard.sh run` path (same locks and queue, same cwd, env and argv, same seq), every job whose state is
queued or running, whose `.rc` is absent or a signal's (>= 128; `stop` marks a job stopped, so it stays stopped) and
whose unit is not alive. It writes `RESUMED-<boot-id>` with what it relaunched; the planner reads that instead of
re-queueing. A job finished before the interrupt is not rerun; the interrupted run's log is kept as `<name>.log.interrupted`.
Jobs on one machine take its lock in `.seq` order, so the queue's order holds.

**What a job must be.** A relaunched job starts again from its first line, so every job must be idempotent: a rerun
skips the steps that finished (step markers, checkpoints) and only waits where the wait is already satisfied.
Already so: `infra/gpu-box/lod.sh run` and `edit` (each step marked with the id of the one make or the edit), the terrain build (resumes from an
interrupted `land.tmp-*` with equal inputs, 3a36981), `~/.argonia/scripts/up_until.sh` (bringing a machine up twice
is harmless), the chains in `~/.argonia/scripts/` built on it. A job that is not (one that appends, pushes or sends
on every run) must check for its own output first, or not be run under job_guard.

## What the heavy tools need

The plugin tools (tools/ArgoniaPlugin, tools/ArgoniaPlaces) read the new world's load order (1.56 million placed
refs) through Mutagen's overlays. Walking every ref once and keeping nothing costs about 1.3 GB and 7 s; keeping
the record objects is what costs (a winners table of every ref 2.6 GB of heap, every other record 2.2 GB, an
untyped link cache everything at once). So the tools keep the world as plain values and read a record only when a
step asks for it (tools/ArgoniaPlugin/WorldTables.cs: PlacedTable, RecordTable, NavTable, Groups; PlaceCheck's
LeanRefs; ForeignCopy's FileIndex), and a cell is read through its kept block, because each read of a group copies
its bytes and every record read from it keeps that copy. `ARGONIA_MEMLOG=1` (or `gc`, the live heap after a
collection) prints each step's time, heap and peak to stderr.

Measured on the 15.7 GB build machine (peak resident memory by `/usr/bin/time`, wall time), 2026-11-29, over a
frozen load order, the seven drafted places' shards and the proving ground's stations; every output identical by
sha256 before and after (the plugins, form ids, read-back forms, questcheck output, dump.json, world.json), and
`tools.places check` of jal-veesa and the proving ground identical line for line:

| Command | Before | After |
|---|---|---|
| `tools.places check jal-veesa` (end to end) | 9.6 GB, 134 s | 1.6 GB, 45 s |
| `tools.places build outpost-m11-m63` (end to end, with its navmesh steps) | not measured (its writer 5.6 GB) | 3.4 GB, 136 s (48 s of it waiting on the place lock) |
| places `dump` (the check's world read) | 11.4 GB, 47 s | 1.5 GB, 18-25 s |
| places `write` (the build's plugin, seven shards) | 5.6 GB, 42-47 s | 3.4 GB, 36-56 s |
| places `world` (a build's cell facts) | 0.5 GB, 2 s | 0.5 GB, 2 s |
| `seed-forms`, one station (pg05) | 7.7 GB, 70 s | 3.5 GB, 60-79 s |
| `seed-forms`, all fifteen stations | 10.1 GB, 373 s (killed beside other work) | 6.5-7.4 GB, 57-63 s |
| `questform-read`, one station | 9.5 GB, 51 s | 2.0-2.6 GB, 23-28 s |
| `questform-read`, all fifteen | 12.1 GB, killed | 2.6 GB, 23-43 s |
| `questcheck` | 3.8 GB, 13 s | 3.8 GB, 13-19 s |

The world file's steps and the origin's move over the whole province, measured the same way (2026-11-29, in a
scratch copy of the build, the origin moved by (-10, 164) cells; the same steps unmoved within a few seconds):

| Command | Peak, wall time |
|---|---|
| `world.sh write` (the world file from the shards) | 6.0 GB, 2 min 35 s to 3 min 50 s |
| `world.sh map` (the map data applied, read back) | 5.2 GB, 1 min 48 s |
| `world.sh check` (the file read back) | 1.6 GB, 1 min 49 s |
| `tools.newworld.origin apply` (every store relabelled: 2,371 files, 6.4 million numbers) | 0.12 GB, 4 min 23 s |
| `tools.newworld.origin compare` of two world files (647,599 records) | 3.5 GB, 60 s |
| `tools.places extract --ground` of two outposts, their `build` and `check` | 5.9 GB, 6 to 7 min |
| `tools.navmesh build` over the whole province (remade after a move) | 1.6 GB, 32 min under load (about 17 alone) |
| `edit.sh small` after a move | 4 min |

`tools.places interiors helstrom check --all`, 2026-12-15: 7.53 GB, 24 min (952 s of processor) before; 1.41 GB,
40 min under heavier load (1,004 s of processor) after; each room's output identical. One step held all of it: a
bed's distance to the walls computed every sampled point against every near wall at once (8.47 GB in one room).

These are history: what a command is charged now is its own kind's measured peaks, kept by the admission.

### How a lane runs a heavy job

One admission decides for the whole machine, `tools/places/heavy_lock.py` (installed at
`~/.argonia/lib/heavy_lock/` by `tooling/heavy_install.sh` after each landing). Every place tool takes it for itself;
anything else a lane runs that may pass 0.5 GB (a scratch script, a render, a capture, a gate, a lane's studio) runs as
`~/.argonia/bin/heavy <command>`, under `tooling/job_guard.sh` when it is long. Nothing else is owed:

1. The kind is the command's own words (`heavy_lock.command_kind`: a scratch script as `script <lane> <name>`,
   switches included); its charge is its own measured peaks, its processor use its own measured cores. A kind never
   measured starts on the typical peak of its family (the lane's scripts, then every script, then every kind) and is
   charged more as soon as it holds more. `HEAVY_NEED_MB` says what a new kind expects until it is measured.
2. A job starts when its charge fits what is truly free now: MemAvailable, less what the running jobs have in swap
   (they read it back, into the very memory that was freed by pushing it out), less the growth each is still owed to
   its charge, less a 1 GB reserve. What a job holds, its peak and its charge all count its pages in swap, each shared
   page once over its tree; a job that outgrows its charge is charged what it holds and 15% more, and nothing new fits
   until there is room again. A wrapper whose work runs in its own admitted children is owed nothing. Beside that sum
   stands a brake: nothing new starts while memory pressure (`/proc/pressure/memory`) stands at full 10% or more over
   ten seconds or over sixty, or at some 50%; past some 10% for a minute the youngest measurement or background job is
   paused (SIGSTOP) until pressure is under half (SIGCONT); never a kill, never work. A light job (a measured
   core-minute and 0.5 GB at most) waits for neither. No job
   waits for the processors: they are shared by work. Each running job's share of a busy core falls with the square root
   of the processor time its kind takes, or of what it has had already (`heavy_lock.ease`: the weight of its job_guard
   unit, else a nice level), so a short job is hardly slowed and a long one takes what the short leave. Of the growth
   owed to a running job, a waiter whose runs are timed counts only the part that comes while it runs itself. A job's process pools open as many
   workers as cores were free when it started, one at the least, whatever its code asks for
   (`tooling/worker_cap.py`). A head short of memory past
   its pass time drains the machine (no new start above 1.5 GB) only when every job that must end has a measured
   duration due within that time, and never for a smaller job that will have ended before they do
   (`heavy_lock.ends_first`); a look daemon at the head never drains. A job alone always starts.
   What the play machine waits on (every step an `update-play*` job starts) keeps the memory it lacks from its first
   second: only light jobs and steps of running jobs start until it has. A lane check or a push of 1.5 GB at most has
   the same over ordinary work.
3. A lane's studio and a look daemon are admitted, charged what they hold, and leave after five minutes with no
   request; the owner's studio (port 8765) is never queued or closed.
4. What escapes it is charged and seen: every running and waiting job looks for programs over 0.5 GB that never asked,
   each with its whole tree and whatever it is written in (a python, a browser, Blender), and books each at what it
   holds, more as it grows (`heavy_lock.catch`, `regrow`; the log is `~/.argonia/state/heavy-bypass.log`). The tick lists every process over 0.5 GB outside the admission with its lane
   (`python3 tooling/machine_memory.py bypass`), and no script of a lane does: one in `~/.argonia/scratch`,
   `~/.argonia/state` or the session scratchpad is admitted in its own process before its first line runs, as is any
   script measured over 0.5 GB or a core-minute (`tooling/scratch_guard.py`, loaded by the venv; its `STEPS`, the light verbs a landing or a job's start waits on, never queue), and the same script on
   the same arguments never runs twice at once. The tick also ranks every command family by
   measured peak times runs (`machine_memory.py memory`); the family at the top not yet in
   `tools/places/memory_optimised.json` is the next to be made lighter, its before and after measured.
5. The lane check's test budget is seconds of a machine of its own: wall time counts at the share of a core one task
   gets (`land_gate.fair_share`), so load never turns a landing red.

**How an edit of the world waits.** The writing of its files waits while another job writes the world in the main tree, and while a file its steps
read is not `origin/main`'s (the main tree levelled by `tooling/level_main.sh`; the rest of the tree, a ledger line or another
lane's work, is no concern of it); then its preflight; then the admission grants it its largest step's measured memory and the
world alone, together, in turn by age. Memory and the world are one decision for every heavy job: a place build or check, a
database build and the shared test's pass declare that they read the world, a studio's look daemon that it reads none, and none of
them is admitted while an edit writes; an edit is not admitted while any reads, and no reader is admitted after an older
edit that waits and fits for memory. The shared test's pass is admitted once for the world and its place builds and checks
then queue for memory alone under its grant: a step of the pass goes past a waiting edit as soon as its memory fits, so an edit
that waits for the pass waits only for the pass to end, and `heavy_lock status` says "queue cycle" only of a step that fits for
memory and still waits. Admitted, it checks once more that its files are `origin/main`'s and gives both back for another turn
if not. Laying the installed mods (`stack.py stage`) is a writer too: it takes the world for writing itself, so it never runs while
the shared test reads the laid plugins and models.

Lessons (2026-12-15, load 28 to 45 on 4 cores for an hour, 7.3 of 8 GB swap): two admissions that do not read each
other each see the other's jobs as nothing running; a charge guessed from keywords is not a measurement; a memory
gate alone lets processor-bound jobs pile up until every one of them misses its time; a never-measured job charged the
machine's largest peak, or a strict turn order, idles the machine with jobs waiting (stalled 30 minutes, 15 waiting,
8 GB free); the load average lags and counts disk waits; a command's switches change
its peak (`--all` 4.8 GB against 0.76); a rule asking lanes to use `heavy` is not enforcement without a reading that
shows who did not.

## For the owner: what "staging" is (#98, #108)

The mods we use arrive as downloaded archives (zip, 7z or rar files), which the game cannot read as they are.
Staging is the step that unpacks each archive into its own folder on the build machine, applies the install options
we chose for it, and writes the list of which mods load and in what order. The build machine's tools (the studio,
the asset pool, the checks and the world build) read those unpacked folders, and `stack.py push` copies them to
the play machine, so staging is how a downloaded mod becomes something we can build with and play. "A hand-merged
list, not a proper re-stage" meant that 72 packs adopted on 2026-11-24 were unpacked by hand beside the stack and
added to its file list by hand, instead of being staged by the tool that records exactly what each pack laid. The
proper stage needs about 13 GB free while the other work runs; it is owed, and until then the hand-laid copies work.

On 2026-11-29 the disk was 95% full, with 6.7 GB free; after the clear-out it has 27 GB free while 18 lanes
work, and more once they land. What was deleted: 13.7 GB of models and textures inside the mod packs that no
record in any plugin reaches (11.7 GB of it from Black Marsh & Valenwood; the play machine keeps every file, and a
restage lays a pack whole again), 7.5 GB of temporary navmesh files left by finished builds, 2.3 GB of the
studio's compressed copies, 0.5 GB of old renders and the npm cache. The art workshop's 3.1 GB of generations, the
only copy of paid work, moved to the bucket (`archive/newart-workshop/`), checked file by file. What the disk now
holds: the mod packs (27 GB, half of it shared with the asset folders), the owner's Skyrim install (16 GB), the
current build outputs (9.4 GB), the lanes' worktrees (6.1 GB), tools and environments (about 9 GB) and the system
(5 GB). The tidy now removes each class of rubbish by itself. This note is kept here, not as an issue comment,
because an agent's comment on an issue wakes the build machine as if the owner had replied.
