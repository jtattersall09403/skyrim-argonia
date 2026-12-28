---
name: play-machine-update
description: One update of the play machine - what must be done before it, what goes with it, the one command, and the fast update of named places the owner asks for with its dry run. Use when everything known is fixed and the game files are to go onto the play machine, and when the owner asks for a fast update.
---

# Updating the play machine

`tooling/update_play_machine.sh` is the one command that puts work on the play machine. Before it: every known item is fixed and every check
outside the game has run. After it: the walk, where the owner has asked for one ([place-walk](../place-walk/SKILL.md), The loop).

1. **Once, with everything.** A place goes with it as it stands once everything but the built place is delivered on main, whatever its furnishing or
   dressing figure; the next update carries its later furnishing and dressing.
2. **The world file** goes with it as the checks read it ([world-build](../world-build/SKILL.md), section 5); a place
   that is behind the world stops it, and the line it prints says which.
   See it first with `tooling/update_play_machine.sh --build-only`, which builds every game file of main's newest commit, leaves the play
   machine untouched, and commits to main the form ids its build gave to things new since the last one. It ends with "Built only"; a red it
   prints is cured on main and the command run again, until the update has nothing left to give an id to or to stop at.
3. **Nothing goes while a walk is open**: it waits until the walk is over and every known fix is in.
4. **A fast update**, only where the owner asks for one, carries the places he names: `tooling/update_play_machine.sh --fast --places=<a,b>`, run first
   with `--dry-run`. Each line "before anything is built" (the plans, the form ids, the mods against the free disk, the machine) must say
   `ok`, and what a line reports is put right before the update starts. The people it prints as unbaked have no face of their own until the
   faces are baked after the walk, so their faces are no fault of the walk.
5. **The owner's running save goes on**, with no new game. The update sends the script values of the very plugins it sends, and after each load
   `skse/ArgoniaCatchUp` gives them to his save (`docs/design/save-carry.md`). Read the update's lines "His playthrough": how many old values
   the load sets, and any record his save holds that is made no more. A person of ours a fault left in the wrong place gets a row in
   `newworld/sources/save_moves.json` with the fix, before the update: its ids are in hexadecimal (a place's ledger holds a room's id in
   decimal, so it is converted), and `pytest tools/tests/test_savecarry_catchup.py` fails a cell that is no room. A change to the plugin or a
   first row of a new kind is read back on a copy of his save under the machine's own saves: after the load `ArgoniaCatchUp.log` ends with
   as many values set as the update said and 0 failed, each `moved` line gives the room he was put in, and a second load sets 0.
6. **What the update copied** is read from its log before it is called done: a `step <folder>` line for each folder of game files the batch
   changed, and no `NOT IN THIS SET OF GAME FILES` line. A tool that makes a new folder of game files adds it in `places_deploy.sh` both to the
   list the set is made from (`ds`) and as a `lay_step`; `pytest tools/tests/test_places_deploy_every_step.py` reads one against the other.
7. **Every built place is on the world map and in the far landscape**: the update's step 6 puts there what was built or changed
   since the last one ([world-lod](../world-lod/SKILL.md), section 10). Its summary line says how many built places are on the
   map; an `OWED` line about the map is mended and `infra/gpu-box/lod.sh catch-up` run before the machine is stopped. A fast
   update that carries places does the same for them.
8. **The stream's display** is the update's last step (`vdd-install.ps1`: the virtual display with a size near every screen he plays on). Read its
   line in the log: `display: OK` with the size the unfolded phone gets, `display: SKIPPED` (nothing was installed, the next update tries), or
   `display: OFF` with the reason (the driver and its publisher's trust are off again, the stream is on the card's own output), cured as
   "A display that is off" below says. It never stops an update.
9. **The machine is off** before and after; nothing starts it for part of a batch.

## A display that is off

It is cured in the script (`vdd-install.ps1`), from the `display said:` and `driver said:` lines above the `OFF`. First settle from them which
step failed and whether the stream needs that step at all: a check that asks for more than the stream or its way back does is itself the fault. A
way back is proven by going it exactly as a fault would. Raise the script's `$Try` so that it is tried again, and run it by itself in about a
minute: `infra/gpu-box/stream_display.sh`, the machine up and nobody on the stream. `NOT ALL TAKEN OFF` names what to remove by hand.
