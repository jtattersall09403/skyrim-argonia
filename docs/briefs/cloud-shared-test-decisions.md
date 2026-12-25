# Decisions: the shared test, a small change costs a small test

## The rules that bind this work

Each was checked again before the end; the last column says how it stands.

| Rule | Source | At the end |
|---|---|---|
| "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible" | owner, #131, 2026-12-19 | met in the files given; three wide keys outside them handed back |
| "Obviously doesn't need to run everything when only something small changed" | owner, chat, 2026-12-18 | as above |
| Every change to how work is checked adds its row to process-history in the same commit; nothing under "do not go back to" returns (a map kept by hand of what each file reaches; a step keyed by a tool's source; judging against the last ready commit) | CLAUDE.md, process-history | met: the answer comes from the steps' own records |
| Two gates, nothing else | owner, 2026-12-04 | met: no new gate |
| No world rebuild, build or placing run; timing stays on the build machine | the brief | met: none run, no time claimed |
| Touch only the files the brief gives | the brief | met |
| Nothing is reported as finished that is not | owner, 2026-11-24 | the hand-back list says what is left |
| Text a person reads is plain English, with no figurative "keep" or "hold" and no thing doing a person's act | owner-bar | read again at the end |
| No scope beyond main quest 7, no work he did not ask for | owner, chat, 2026-12-25 and 2026-12-07 | met |

## What was read

Read whole by me: the brief, CLAUDE.md, consistency, gate, staleness, process-history, what-your-change-is-tested-on,
the skills README, shared-test, and of rulings-for-current-work sections 1 to 3, 10 and 11 (every agent, kit exteriors, kit
interiors, the world and play machine, the lead). Read whole by a reader of mine, who returned what bears on this work and
not by me: sections 4 to 9 and 12 of rulings-for-current-work and the skill place-system.

## Decisions

1. **The steps say what they read; no list is written by hand.** Every step already records its inputs for its key. The
   judge reads those records. A map kept by hand gave wrong answers before (process-history, "Checks").
2. **Only the sources and the tables made of them are asked about.** A place's files also reach steps through digests that
   name no file (the faces' people, the form ids a seed looked up), and `mods/`, `plugin/`, `papyrus/` and `mcm/` go into
   the game files. A change there is a pass, whose steps are then chosen by their keys.
3. **`newworld/sources/art` and `own` are always a pass.** The banners, signs, Eye and still copies are made every pass by
   commands that record nothing.
4. **What is not known is a pass**: a step with no record, a place question that fails, a red verdict (a seed that ended
   red leaves no record of its reads), a world file that has moved.
5. **The places are asked by the pass's own question** (`refresh --dry-run`), since a place's plan reads part of a shared
   source and its key names no file.
6. **The tests run the real scripts** over a small repository. Only the tools they call are stand-ins, each reading the
   files its original reads. So the tests prove the scripts' choice of steps; that a real tool reads no more than its
   stand-in is proven by its own tests (`tools/tests/test_stock_plan_key.py`, `test_step_keys.py`).
7. **A fault found on the way and cured**: a start that stopped a stale pass was refused as "already running", so no pass
   ran. It shows where jobs run without systemd, as here.
8. **Two tests of the quest check were red on main before this work** because `check_my_quests.sh` had been rewritten; they
   are in a file the brief gives, so they now say what the script does.

9. **My reader's findings.** It found no ordinary commit whose verdict stands wrongly. One contrived case (a pass stopped
   half-way leaves newer records, and then a revert) is closed: a record newer than the verdict means a pass. Three
   conditions had no test and now have one. Left as it is: a landing that only a place's plan reads does not stop a pass
   at work; the next pass judges it.

## Lane check here

`make land GATE_BASE=origin/main` stops at `tools/tests/test_places_variant.py`, which is red on main: it names
`tools/places/kit_lights.py:187`, `tools/places/placing/streets.py:82` and `tooling/rulings_ledger.py:54`, none of them
changed here. The other 457 tests of the files it picks were
run by hand and pass: 124 s of processor here, of which about 18 are the slowest new test, now marked for the deploy check,
so the set stays under the lane check's 120.

## Handed back

- Main's own red above, for the lanes that own those three files.
- `infra/gpu-box/places_deploy.sh` is not among the files given, and three of its keys are wider than what they read
  (docs/design/staleness.md, the last rows): the faces read the whole places plugin, so one piece of one place runs them;
  `quests-world` runs twice in a pass that makes a place again; the seeds read every people source whole. Until the first
  is cured, one place's change costs one step too many.
- `docs/design/shared-test.md`, "What runs, and when", step 2 needs the sentence gate.md now has.
- Timing on the build machine: a real commit of each of the three kinds.
