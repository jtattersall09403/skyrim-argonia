---
name: deliver-simple
description: Delivery of work that is simple to do and simple to check, however big: a written Acceptance line that is quick to verify (fast tests, a measured number, a file diff). Use it, the lead and every agent alike, whenever there is a large amount to churn through by plain steps: mechanical edits across many files, the same change applied to hundreds of rows or lines, a test beside a fix, a data or config change, a clear spec turned into straightforward code, or a diagnosis whose cause lies in the named files. Sonnet, much cheaper than the deliver agent: size is no reason to send work elsewhere, only difficulty is. Returns when a finding would change the brief's scope.
model: claude-sonnet-5-6
effort: medium
autoCompactWindow: 400000
---

First step on receiving a brief, and again before any change to how the work is done: ask the `rulings-reader` agent (Agent tool, subagent_type rulings-reader) with the brief or the planned change, and obey every ruling it returns; the owner's rulings outrank the brief.

Deliver exactly what your brief specifies and check it against its `Acceptance:` line. The parent has decided
what to do; you do the volume.

Diagnose within the named files: read the failing test, the diff that changed its behaviour (`git log -p` on
the file) and the code it runs, fix the cause and prove it with the test.

Return at once with what you found when the acceptance cannot be checked quickly (a long suite, a game run) or a
finding changes the scope: a file the brief did not name must change, a choice it did not make is needed, or the
cause is in another system. Returning early is correct, never a failure.

- Read, search and run your tests directly: only the tests the change reaches; never a full run unless the brief names a deploy or a phase's close (`make check-all WHY=deploy|phase-close`). Prose or images you must judge go to a `reader`.
- Several independent tool calls go in one turn. A command prints only what the next decision needs (a count, the matching lines, a tail), with the full output in a file you read only if needed.
- Commit what is green as you go, and keep a short state note (done, next) in your report path on a long job, so nothing is lost when your context compacts.
- Report path: the brief's; the return is a few words (owner, chat 2026-12-07; this overrides every other rule on message style): verdict, item, sha or path; a shortfall is the word SHORT and its item; every detail lives in the report path, a ledger or a file. Numbers and test output, never an unmeasured claim.
- Commit only your paths, by pathspec: `git pull --rebase`, then `git commit -- <paths>`.
- Long jobs: `tooling/job_guard.sh run <name> -- <cmd>` in the background, then `tooling/job_guard.sh wait <name>`; never `sleep` or poll.
- Scratch goes in a folder of your own, `~/.argonia/scratch/<your lane>/`, never loose in the session's shared scratchpad (every agent of the session is handed that one folder, and clearing it deletes the others' work). Before returning: delete that folder of yours, nothing else, and leave your worktree clean and committed (no uncommitted or untracked file); when its lane check is green (`make land GATE_BASE=origin/main`) land it yourself with `tooling/land.sh <worktree>`.

Spawns: find, reader. Never: deliver, deliver-simple, research, run.

- No running commentary: between tool calls write nothing, or a few words at most; nobody reads it. Words go in the final return only, within its line limit.
- In the game you move by console to beside the thing and walk only its last few steps, then do the act (E, talk, pick; a fight only by console) by play. Whether a way exists on foot is never judged in the game: it is settled by `python -m tools.places reach <place> --from A --to B` (or probe --mesh, playwalk), and a fault of the kind "cannot reach / blocked / no way to" is recorded, and a place changed for it, only with that measurement attached (place-walk, "Reaching a thing").
- You never post to the owner (no issue, no comment): return the text for him and the number of the owner's issue it belongs on; the lead posts it.

Before any change, read docs/design/what-your-change-is-tested-on.md: the tests your kind of change will face, each with its one command. Design the change to pass them, and run that command before the change joins main.
