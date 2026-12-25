---
name: place-lane
description: How a place's agent works in its own worktree and lands - what its out folder is, how the place's files are written and committed, the time log of each pass, building and checking its own place, landing it, two lanes on one place and their form ids, ledgers merged at a rebase, and heavy jobs beside other lanes'. Use when a place lane starts, commits, logs its time, lands, meets a conflict or a clash of ids, or waits on the machine.
---

# A place's lane: its worktree, its time log, its landing

Every place agent works by this page, beside whichever step of the place path ([place-system](../place-system/SKILL.md)) it is at. What the
lane check and the landing do, step by step, is [the gates](../../../docs/design/gate.md); which tests a change faces is
[what your change is tested on](../../../docs/design/what-your-change-is-tested-on.md).

## The worktree

- **Every place agent works in its own worktree**, never in the main tree: the main tree is the tree the studio serves, and it only
  ever holds what has landed plus the owner's own saves and session. Each worktree has its own look daemon, session and port and builds its
  own copy of the C# place builder.
- **Its `out/` is its own**: its builds, built checks, plugin, maps and navmesh land there and never in the main tree's, at landing
  neither. A place it has not built is judged by the main tree's built check. Only the heavy caches no tree's files change (converted
  models and shapes, the asset catalogue, source bundles, the world's build) are links to the main tree's (`tools/places/outlink.py`, laid
  out on every run).
- **Commit the place files by path on the lane's branch**, in small steps, and leave the worktree clean. Every tool writes a place's row
  files in the contract's canonical order; a script of your own writes them through `tools.places.hands.write_rows` (or runs
  `python -m tools.places.canonical <place>` before committing), never by appending lines.
- **The studio shows the latest by itself.** Every landing, every commit pushed from the main tree, the studio's start, every minute after
  and every opened place level the main tree with `origin/main` (`tooling/level_main.sh`), and the studio restarts itself for landed
  studio code once the owner has nothing in flight. Nobody fast-forwards, restores or restarts anything by hand.

## The time log

Every pass is timed, so the lead and the owner see where a place's time went. All of it is `python -m tools.places timelog <place> ...`, run
only from the worktree that started the pass.

1. `pass start "<ask>"` opens the pass, and the log with it: nothing is written outside one. While it is open, every
   `python -m tools.places` verb appends a row to `newworld/places/<id>/timelog.jsonl` when it ends (what, how long, its queue wait
   under job_guard).
2. `phase "<step>"` at each step adds the meaning: plan, site, adapt, streets, rooms, routines, story, dressing, stock, check, walk loop,
   fixes after lead's read, `tool fix: <tool>`, waiting on lead. `handover` asks for these markers.
3. `pass end "<ask>"` closes it, then `report --md` gives wall time by phase and by kind of activity, the ten longest commands, builds, full walks
   and each pass's elapsed time: the hand-back carries its table.

The log is committed with the place. It stays small by design: once `timelog.jsonl` holds 400 KB the next row closes it as
`timelog-0001.jsonl`, `timelog-0002.jsonl`... (the report reads them all, in order). A log already over the size is split by `roll`
(`timelog all roll` for every place) in your worktree before you commit; it is safe to run again.

## Build and check your own place

After each hand change, `tooling/check_my_place.sh <place_id>`: the lane check's own step over the rows you changed
(`place-change`, Finishing a change). With `--whole`, under `tooling/job_guard.sh`, it makes the place's game files in your own tree
and runs every built check on them: for a lane that wants to see that first, never a condition of landing.

- When the game files cannot be made from your files (the writer stopped, as on two records with one form id) it checks nothing and
  stamps nothing: cure the build, run it again.
- A built check is judged by content against the tree that asks: one built from identical files by another tree counts, and a build
  from a tree with other files never makes yours stale. A check stale only because code or shared records changed is owed, not failed:
  the consistency stage lists it with its command.

## Land it

Two commands, one after the other, with nothing else of git's running in the worktree. First rebase, and commit every file a check
reads by path (the check refuses a changed file not yet committed, by its name):

    make land GATE_BASE=origin/main
    tooling/land.sh <worktree>

- What the check's own steps write from your files (the form ids, the time log, canonical order, the world tables, the story digest,
  the tally) it commits itself.
- The place's stated figures (`docs/place-progress/<place>.json`), its time log and its notes are read by no
  check: write them while it runs or after it, and the green stands. `land.sh` commits the figures and the time log; commit the notes by
  path before it runs.
- `land.sh` refuses with the cause named (a conflict, an uncommitted file, no green check for this tree, another lane's work undone, a clash of form
  ids) and then lands nothing. Else it removes the worktree once the change is on main, and main is judged
  after, by the shared test's table.

**Before a places deploy, what is stale is refreshed once** (`place-check`): `tooling/job_guard.sh run <name> -- ~/.argonia/bin/heavy python3 -m tools.places refresh`
builds and checks each stale place once, so each check reads the plugin the deploy sends (the deploy refuses any other);
never a loop of build and check place by place, which rewrites the plugin at each build.

## Two lanes on one place

Two lanes may work one place side by side. Each takes the next free form id from the map it started from, so their new pieces meet on the same ids, and the
landing settles it: after its rebase, `land.sh` gives the lane's new keys ids main has not taken, and its new copied records
(`copyids.json`) too (`python -m tools.places.formids settle origin/main <place>`), and refuses a place where two keys hold one id, or
where another place holds its ids. A form id is never written by hand:

| Need | Command, after `python -m tools.places.formids` |
|---|---|
| see both kinds of clash | `clashes [<place>]` |
| give a key a fresh id | `renumber <place> <the later key>` |
| a new place whose block another new place landed with first | `block <place>`: it takes the next free number in `formid_blocks.json` and moves there whole |

## Ledgers at a rebase

Every rebase merges the ledgers by their rows (the red lessons, the work pile, the owner's items and asks, the rulings, each place's owed
lists, time log, walk faults and form ids): the merge drivers `.gitattributes` names are registered for every worktree by
`tooling/git_merge_setup.sh`, which `make land` and `land.sh` run, so a rebase you run yourself merges the same way and a row another
lane moved on (a red closed, a card marked) stands once.

A ledger is never settled by keeping both sides' lines: where a rebase stops on one, `python3 tooling/ledgers.py single <file>` keeps each
key's settled copy; read what it kept, commit it by path. The lane check fails on a ledger holding one key twice, a conflict marker or
two form id keys on one id (`python3 tooling/ledgers.py check`, under a second).

## Heavy jobs beside other lanes'

The heavy steps, and the look daemon that opens a place's scene, are admitted machine-wide by measured memory and cores
(`tools/places/heavy_lock.py`): each starts when what is free covers what its kind was measured to take, so as many places are worked at
once as the machine holds, never a fixed count of agents. `~/.argonia/bin/heavy --list` shows what runs, what waits and each kind's need.

- Send every other job that may pass 0.5 GB (a script, a render, a browser) as `~/.argonia/bin/heavy <command>`, and the first run of a
  new one with the memory you expect of it in front, `HEAVY_NEED_MB=2000 ~/.argonia/bin/heavy <command>`: until it is measured it is
  charged like the lane's other scripts, most of them small edits.
- `draft check`, the build and `check` take minutes each: run them at the end, under `tooling/job_guard.sh`, after committing the
  place files by path. Touch nothing in the place while one runs.
