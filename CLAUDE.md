# CLAUDE.md

Binding rules, one line each; the why lives in the linked record.

## Goal

Elder Souls: Argonia is vanilla Skyrim SE + our own world of the whole of Black Marsh ("the new world", generated
from Project Tamriel's map, its places carried from source places in the mods we depend on) + the soulslike
collection xyf1u3 + FreeClimb, with our storyline, quests and factions built in it ([PLAN](docs/PLAN.md),
[0042](docs/decisions/0042-the-new-world-is-the-project.md)). The Black Marsh & Valenwood version is retired
([archive](docs/archive/README.md)); never work on it.

## Session start

- Read the handover (`~/.argonia/state/handover.md`): open lanes with their worktree, branch and brief, jobs, and the last lead's notes; restart each unfinished lane from it (owner, #117, 2026-12-01).
- Read [PLAN](docs/PLAN.md), [PROGRESS](docs/PROGRESS.md) and the current phase's file in `docs/phases/`; that file is the work and is edited as it goes.
- Read the owner inbox (`tooling/owner_inbox.py --unread`) and his items (`--items`); an owner reply is split into items and acknowledged on its issue before anything else.
- Read [skill-fixes](docs/skill-fixes.md): lessons owed to the skills once the owner verifies a fix.
- Read the owner's studio notes (`python -m tools.places notes`); each is answered with a change and closed with `notes done`.
- Read the story explorer's submitted note batches and answer them by the skill `story-feedback`.

## Never

- Never commit a game or mod file, converted or not, decompiles, or secrets ([0003](docs/decisions/0003-nothing-shipped-that-players-do-not-own.md)); never bypass the no-assets guard.
- Never make art, except music, which we make with Fal (owner, 2026-11-17), and the new art the owner approved, made only as [nw-art](docs/phases/nw-art.md) schedules it (owner, #94, 2026-11-30); Nordic pieces in places are judged case by case: keep what is nearly fine, prefer the Tropical Skyrim version, take an easy swap, never laboriously replace (owner, 2026-11-20; [0006](docs/decisions/0006-black-marsh-immersion-nothing-we-add-is-nordic.md) as amended).
- Never level anything against the player ([0035](docs/decisions/0035-nothing-is-levelled-against-the-player.md)).
- Never update the pinned runtime outside a decision ([0002](docs/decisions/0002-one-pinned-skyrim-runtime.md)); never bypass DRM or ownership checks.
- Never test in game yourself when the owner can: the lead posts an owner check on the issue it belongs to instead ([PLAN §2](docs/PLAN.md)).
- Never tell the owner that something was not checked in game: that is by design, not news (owner, #108, 2026-11-29).
- Never a scripted or bulk still-taking run in any in-game check; walks and re-checks are hand-driven by an agent throughout (owner, 2026-12-04).
- Never leave the build VM (on demand, 8 to 10 hours a day) running idle; the play machine is the g4dn.xlarge on demand and stops itself when idle ([0039](docs/decisions/0039-the-play-machine-is-a-g4dn-on-demand.md)).

## How we build

- Reuse first: a mod or a record before a script; a quest is data in the one quest form, built by the one generic builder and its generic scripts, never code of its own (owner, walk 6, 2026-11-12); Papyrus only for those scripts or where a record cannot do it; our own SKSE plugin where no mod, record or script does the job (owner, #51, 2026-11-06).
- Prove each kind of change once as a building block, then copy the block; a quest's blocks are the quest form's vocabulary ([blocks](docs/design/blocks.md)), proven once by the block test; a new kind of change is a new block.
- Records are Spriggit YAML in `plugin/`, built to the ESP on the build VM; xEdit and houseCARL on the play machine are the checkers; the Creation Kit only for the Papyrus compiler and FaceGen ([0018](docs/decisions/0018-the-creation-kit-is-a-tool-not-the-workflow.md)).
- Story, people and quest calls cite the lore (`story/lore/`) or the extrapolation ([0032](docs/decisions/0032-every-world-call-is-grounded-in-the-lore.md)); story lines, quests and dialogue are made through the quest skills, entered at `quest-system`, inside the Morrowind-level ceiling ([quest-form](docs/design/quest-form.md)) and to the owner's bar ([owner-bar](story/design/owner-bar.md), read whole before any quest, story or dialogue work) ([0024](docs/decisions/0024-content-is-written-from-one-source-of-truth.md)).
- One world, told the same everywhere: place records, lore, story, quests, people and drafted places agree at all times; where two disagree, the least important and cheapest gives way (cosmetic prose first; deliverability above it; the main quest's structure and the lore last), settled as you go and everywhere it is said, never at the end ([consistency](docs/design/consistency.md), read before any work on a place, quest, person or record; owner, 2026-11-21).
- Before a proposal, a brief, or a claim that something is missing, find what the plan already says: `tooling/plan_find.py <the topic's words and synonyms>`, read the fullest files it points to, and say "as planned" or "as built" of anything called absent.
- Before inventing a rule, ask how Bethesda did it and do the same ([0034](docs/decisions/0034-ask-how-bethesda-did-it-and-do-the-same.md)).
- Every mod is a row in `mods/dependencies.json` and a credit in `mods/sourcing-register.json` at first use.
- A place is its source place carried whole and adapted by hand, by the skill `place-system` ([0041](docs/decisions/0041-a-place-is-its-source-carried-whole-and-adapted-by-hand.md)).
- A place is changed narrowly: apply the step that needs changing to the committed place files and keep every other row as it is; never redraft a whole place to change one part, and never regenerate over the owner's studio edits; a whole redraft only when a narrow change cannot be correct, said why, once (owner, 2026-11-10).
- The new world is changed and rebuilt by the skill `world-build`: the province's ground is a fixed base, never regenerated unless the owner asks, and every ground change is a local patch; `tools/newworld/rebuild.sh` runs only the stages a change made stale, each check straight after its stage, and a world rebuild runs only when the owner asks; no stage tool is run by hand to move the game files on (owner, 2026-11-11, 2026-11-22).
- The Atlas and the story explorer are published only by the lead, on the levelled main tree after landings: a landing records what main owes (`~/.argonia/state/pages-owed.json`); `python3 tooling/pages.py owed` builds each owed page and gives the url and the changed files, then `python3 tooling/pages.py mark atlas|explorer`; a lane never publishes a page and the landing gate never checks one; the deploy check fails while one is owed.
- A change to how quests are put onto the world updates [quests-on-a-world](docs/design/quests-on-a-world.md) and the quest skill it touches in the same commit, written as the clean recipe, never as history.
- A ruling of the owner's on what quests, story or writing should be like is added to [owner-bar](story/design/owner-bar.md) the day it is made, as well as to owner-rulings.

## Agents

- Plan every piece of work, and every tool used, to be interrupt-proof: nothing lost but the downtime, resumed from exactly where it got to ([0037](docs/decisions/0037-work-is-interrupt-proof.md)); long jobs run under `tooling/job_guard.sh`; no `sleep` or polling; stop the build VM when done (`tooling/agent_stop.sh`).
- In the main tree commit with `tooling/lane_commit.sh -m msg -- paths` (never stash, checkout or pull on a dirty tree; the main tree, which the studio serves, is levelled only by `tooling/level_main.sh`, which runs by itself); status moves in the same commit. A lane in a worktree commits on its own branch by path and leaves the worktree clean, and lands itself when its lane check is green: `make land GATE_BASE=origin/main` in the worktree (the lane check), then `tooling/land.sh <worktree>` (seconds: rebase, push, nothing rebuilt; no queue); the lead reads landed work critically after it lands and sends shortfalls back as a new lane; place agents never work in the main tree (owner, #117, 2026-12-05).
- Before changing how work is landed, checked, built, checked for the play machine, copied onto it or walked, read [process-history](docs/design/process-history.md) and add its row in the same commit; never return to an entry under "do not go back to" (owner, 2026-12-06).
- Two gates, nothing else ([gate](docs/design/gate.md); owner, 2026-12-04, 2026-12-05): `make land` (also `make check`) is the lane check, under two minutes (the no-assets guard, ruff and the tests beside the changed code, each changed place's draft check, changed data parses), run in the lane before it lands and by every main-tree commit; main is checked after landing by `tooling/main_check.sh`, which never blocks a landing; `make check-all WHY=deploy|phase-close` is the deploy check, under ten minutes, run once before a deploy and at a phase's close, never for a landing.
- Before any change, read [what your change is tested on](docs/design/what-your-change-is-tested-on.md) and design it to pass first time; run its one command for your kind of change before it joins main; a red found only after a change reaches main becomes, the same day, a sentence on that page and a check an agent can run first (owner, 2026-12-06).
- Tidying is automatic (`tooling/disk.sh tidy`, at session start, at `agent_stop.sh`, when a lane lands and under the disk floor: [machine-moves](docs/machine-moves.md)); delete, never archive. Still owed: a lane deletes its own scratch and leaves its worktree clean and committed before it returns; each lane lands itself with `tooling/land.sh <worktree>`.
- The lead arms the 20-minute tick in the same turn as its first subagent launch, unasked, exactly as [tick](tooling/tick.md) words it: a conversation with every running lane about how it is working and about the quality of what it will deliver, one piece of its evidence looked at, then reasoning and guidance or a tool; commit times and job tables are symptoms, never the check; hand work is never waste in itself; no improvement invented where there is none (owner, 2026-10-30, 2026-11-29).
- The lead arms the two-hourly projection tick at session start, exactly as [projection-tick](tooling/projection-tick.md) words it: after recomputing, it reads the done line against two and four hours back and, where it is flat or slow, finds the bottleneck by measurement and replaces the process at its root in that tick, with full authority over tests, gates, deploy and landing (owner, 2026-12-05).
- At every tick, and before any brief or order that changes how work is done, the lead asks the `rulings-reader` agent (Haiku, reads the whole rulings index) with the order's text and reads what it returns before sending; an agent that can launch agents does the same on its brief.
- The lead guides its complicated lanes throughout, unasked, as [lead-guidance](tooling/lead-guidance.md) words it: a short design note before the long work, further check-ins at each costly or uncertain point, rulings the same hour, a critical read before landing; never redoing a lane's work (owner, 2026-11-29).
- Model and effort live only in `.claude/agents/` frontmatter; one deliverable per agent, continued through compaction, never handed off for context; return ≤ 25 lines.
- One agent (`place-drafter`) owns a place and is continued, not replaced (owner, 2026-11-21).
- Skills learn from feedback through [skill-fixes](docs/skill-fixes.md): record owner feedback on a skill's (or recipe's) output there at once; fix the root cause; when the owner verifies the fix, generalise the fault's shape into the recipe and delete the row; read the list at session start and before closing any walk reply. Updating a skill when the owner asks needs no row.
- Skills: Agent Skills should not read as a patchwork or a history referencing feedback and decisions. They must always read simply as a clean recipe for how to do the thing correctly. If you ever touch a Skill (to read or edit it), leave it like this.

## The owner

- The owner's studio work never waits on a build, a check, a gate or a landing he does not need: a place is his to open and edit as soon as its files are committed; before making him wait on a step, say what the step is for and why he needs it (owner, 2026-11-21).
- Finished work never waits silently on the owner: no agent holds a change for an action of his (a Save, a finalise, a reply, a reload) unless a tool truly cannot proceed without it, proven by reading the tool, not assumed; submitted studio notes are actioned at once over his open autosaved session, and Save and finalise is his alone and never done for him. Where something truly needs him, the first line of the next message says exactly what to press and why, the same hour it is posted on the issue it belongs to (below), and every other piece of work carries on; a hold older than one check-in is a fault to fix, by a tool change if need be (owner, 2026-11-23).
- The owner's issues, through `tooling/owner_inbox.py` only, and only by the lead; a sub-agent never posts to the owner, it returns the text and the issue number it belongs on (owner, #108, 2026-11-30):
  - Work that comes from something he wrote on an issue is acknowledged, reported and confirmed on that same issue, item by item of what he wrote: at the acknowledgement his comment is split into items in the ledger (`--item-add`, then `--ack`).
  - An item that lands on main is confirmed on its issue the same hour, unasked (`--confirm N --item K`): what was done, where he can see it, what is still open; while items are long in work, `--status N` says where each stands; at every check-in `--items` is read.
  - A check or a call goes on the open issue it comes from (`--post check|call --on N`); a new issue only for a topic no open issue covers (`--new-topic`). Plain English, one check per bullet, the places by name, how to reply, costs; `--close` when answered; act only on his own GitHub text.
- Every text a person reads (in-game text, artefacts, plans, research documents, issue posts) is written to the owner's writing rules ([owner-bar](story/design/owner-bar.md), "Writing"), by the lead and every sub-agent, while writing; documents get no separate review pass (owner, #108, 2026-11-30).
- A ruling of his about a place, or about every place, gets its row the same day in that place's `rulings.jsonl` or in `newworld/places/rulings.jsonl` (his words, its source, a machine rule where one can test it), beside its entry in owner-rulings and the ledger; `python -m tools.places rulings --audit` fails until it does; a fault with one fix is marked `--one-off` in the ledger instead, never given a row.
- Every ruling is indexed the day it is made in `docs/rulings-index.jsonl` (his words, the rule, trigger words; `tooling/rulings_recall.py --audit`, run by the rulings audit, fails until it is); `tooling/rulings_recall.py "<order>"` lists the matching rulings by keyword, and the `rulings-reader` agent reads them all.
- Every ask of the owner's is added to the work pile when it is acknowledged (`python3 tooling/work_status.py add ask:<slug> --title ... --steps landed,deployed,seen --evidence ...`; `owner_inbox.py --item-add` does it), and its steps are marked done as they happen, so the done line counts his requests (owner, 2026-12-06).
- Hand over nothing partially finished; ask the owner only on hard-to-reverse calls; record every ruling in [owner-rulings](docs/owner-rulings.md) the same day.
- Each check-in reports AWS month-to-date and Claude usage as a percentage of the weekly allowance (1% ≈ $19); AWS under $150 a month, $200 for November 2026 (owner, 2026-11-10, 2026-11-18; [0008](docs/decisions/0008-infrastructure-aws-under-150-a-month.md)); stop machines when idle.
