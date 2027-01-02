---
name: place-lane
description: How a place's agent works in its own worktree and lands - what its out folder is, how the place's files are written and committed, the time log of each pass, checking its own place, landing it, two lanes on one place and their form ids, ledgers merged at a rebase, and heavy jobs beside other lanes'. Use when a place lane starts, commits, logs its time, lands, meets a conflict or a clash of ids, or waits on the machine.
---

# A place's lane: its worktree, its time log, its landing

Every place agent works by this page, beside whichever step of the place path ([place-system](../place-system/SKILL.md)) it is at. What the
lane check and the landing do, step by step, is [the gates](../../../docs/design/gate.md); which tests a change faces is
[what your change is tested on](../../../docs/design/what-your-change-is-tested-on.md).

## The worktree

- **Every place agent works in its own worktree**, never in the main tree: the main tree is the tree the studio serves, and it only
  ever holds what has landed plus the owner's own saves and session. Each worktree has its own look daemon, session and port and builds its
  own copy of the C# place builder.
- **What is built of a place is every tree's**: its record is a file of the branch (`newworld/built/places/<place>.json`), and the parts it
  names lie in the one store `~/.argonia/built`, sent to the bucket as they are made. A lane changes a place by an edit
  (`place-change`, Making the change into what is built), whose record lands with the place's files.
- **Its `out/` is its own**: its game file, checks, maps and navmesh land there and never in the main tree's, at landing
  neither. A place it has not changed is judged by the main tree's check. A green check that
  stands for the files that land is kept for every tree (`~/.argonia/state/built-checks`): `tooling/land.sh` keeps it
  before the worktree goes, so check a place after its last edit and before landing, and no one checks it again. Only the heavy caches no tree's files change (converted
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

## Check your own place

After each hand change, `tooling/check_my_place.sh <place_id>`: the lane check's own step over the rows you changed
(`place-change`, Finishing a change). With `--whole`, under `tooling/job_guard.sh`, it writes the game file from what is built in your own tree
and runs every built check on it, the tool choosing the places (those whose files changed, plus Helstrom and outpost m6
when the checks' own code changed) and printing the table the game files are judged on. It is a condition of the
hand-over (`place-check`, step 13), never of landing: the checks of the game file run after landing, in the
shared test, which cards a red back to the lane that made it.

- When the game file cannot be written (two records with one form id) it checks nothing and stamps nothing: cure that, run it again.
- A built check is judged by content against the tree that asks: one another tree ran on the same built place counts. A check owed only
  because the checks' code or the world changed is owed, not failed: the consistency stage lists it with its command.

## Land it

Two commands, one after the other, with nothing else of git's running in the worktree. First rebase, and commit every file a check
reads by path (the check refuses a changed file not yet committed, by its name):

    make land GATE_BASE=origin/main
    tooling/land.sh <worktree>

- **A rule, a table or a field changed brings its tests in the same commit**: grep `tools/tests` and `tooling/tests` for its name, and run each that reads it.
- **A path that a page or a docstring names is in the tree**, or stands in `tooling/dead_paths_allow.txt` in the commit that names it (a file of the kit's as
  `<our file>::<kit path>`): `python3 tooling/dead_paths.py --changed`.
- What the check's own steps write from your files (the form ids, the time log, canonical order, the world tables, the story digest,
  the tally) it commits itself.
- The place's stated figures (`docs/place-progress/<place>.json`), its time log and its notes are read by no
  check: write them while it runs or after it, and the green stands. `land.sh` commits the figures and the time log; commit the notes by
  path before it runs.
- `make land` judges what the branch changed (Check your own place; `python -m tools.places.draft.whole
  <place_id>` asks the same): every `FAIL` is mended, a finding marked main's is left to the change that made it. A line
  that starts `main's:` is a finding main has too: leave it to its owner and land. A broken link written
  by a neighbour's own record is printed as `written by another place's records` and never counts against this place.
- `make land` runs `python -m tools.places built check` over every place: a place whose files say what is not built, and a built part
  changed with no edit, are refused with the command that settles each.
- A place's first landing, and one that takes in a world cell it did not carry, runs the whole `draft check`
  (`place-check`, step 1) in `make land`: have it PASS on the committed files first.
- Where main changed what is built of the same place, or took a form id of yours, `land.sh` makes your edits again over main's after its rebase, each with the
  reason you gave it, and commits the record.
- `make land` also asks the build's own questions of a changed place's stock (`python -m tools.places.stock.rules
  --stops origin/main <place_id>`, seconds): each row's owner is one the build knows, and its chest stands there and
  opens. Ask it before landing whenever a chest, a table laid with goods, a person or a stock row changed.
- `land.sh` refuses with the cause named (a conflict, an uncommitted file, no green check for this tree, another lane's work undone, a clash of form
  ids) and then lands nothing. Else it removes the worktree once the change is on main, and main is judged
  after, by the shared test's table.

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

Every rebase merges the ledgers by their rows (the red lessons, the work pile, the owner's items and asks, the rulings, each place's built record, owed
lists, time log, walk faults and form ids): the merge drivers `.gitattributes` names are registered for every worktree by
`tooling/git_merge_setup.sh`, which `make land` and `land.sh` run, so a rebase you run yourself merges the same way and a row another
lane moved on (a red closed, a card marked) stands once.

A ledger is never settled by keeping both sides' lines: where a rebase stops on one, `python3 tooling/ledgers.py single <file>` keeps each
key's settled copy; read what it kept, commit it by path. The lane check fails on a ledger holding one key twice, a conflict marker or
two form id keys on one id (`python3 tooling/ledgers.py check`, under a second).

## Heavy jobs beside other lanes'

The heavy steps, and the look daemon that opens a place's scene, are admitted machine-wide by measured memory
(`tools/places/heavy_lock.py`); the processors are shared, never waited for. Each starts when the memory free covers
what its kind was measured to take, so as many places are worked at once as the machine holds, never a fixed count of agents. `~/.argonia/bin/heavy --list` shows what runs, what waits and each kind's need.

- Send every other job that may pass 0.5 GB (a script, a render, a browser) as `~/.argonia/bin/heavy <command>`, and the first run of a
  new one with the memory you expect of it in front, `HEAVY_NEED_MB=2000 ~/.argonia/bin/heavy <command>`: until it is measured it is
  charged like the lane's other scripts, most of them small edits.
- `draft check`, `built edit` and `verify` take from half a minute to minutes each: run them at the end, under `tooling/job_guard.sh`, after committing the
  place files by path. Touch nothing in the place while one runs.
