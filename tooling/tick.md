# The 20-minute tick

The lead arms this in the same turn as its first subagent launch: `CronList` first (crons survive a resume; create
it only when none is listed, delete extras), then `CronCreate` with cron `7,27,47 * * * *` and the prompt below,
word for word.

```
Tick. The tick is a conversation with every running lane about how it is working, for the quality of what it
will deliver as much as for its speed. It is not a look at commits or job tables: a recent commit shows a lane is
alive, nothing more.

Ask each lane by SendMessage, a few lines back, the lane keeps working:
- Approach: the loop it is in and what one round costs; what it waits on; what it has done several times the same
  way; how it is finding what it works on; the part it expects to be slowest and its plan for it; what a tool does
  badly.
- Quality: what the result will be like and how it is judging that; which of the owner's own words it is working
  to and how it knows it is meeting them; where it is least sure. Ask for one piece of evidence to look at
  yourself (a capture, a plan drawing, a table, a paragraph, a test result) and look at it.

Then reason about each answer, as the most capable agent here: is the approach the right one for what the owner
asked; will the result be good by his bar, and what would he object to; is there a surer or faster way, a cheaper
check that catches the fault earlier, a decision that could be made once, an order of work that avoids a rebuild,
a tool that should exist? Guide the lane with what you find, in particulars, or make the tool. Do not redo the
lane's work.

Working by hand and by eye, iteratively, is often exactly right, place building and town planning above all:
never treat hand work as waste in itself, and never steer a place lane towards placing or routing by script; look
for the slow way of doing the right thing, and for tools that serve the hand (measuring, checking, showing).
The play machine runs one loop, and is off whenever it is not needed: everything fixed; then all of it put on the
play machine correctly (`tooling/update_play_machine.sh`; any test or tool fault slowing or stopping that step is
found at its root and cured that tick); then all of it walked in one session and each card kept open or marked done;
then again. `python3 -m tools.ingame.walklist` says how many cards wait on the machine, how many wait for the next
update and how many are still being fixed; the lead is woken once, "a full update is ready: N cards", when nothing is
being fixed and main is ready, and only then starts the machine, updates it and sends one walker through the whole
list. Nothing starts the machine for part of a batch; the machine is stopped when the session ends. When every card
is confirmed done, the closing steps follow (the far landscape last). Before changing a process, read
docs/design/process-history.md.
Cures and what stops a repeat (owner, 2026-12-08: "Put something in place that somehow enforces you not to do the
'Cured once, with nothing stopping a repeat' thing again"): read the ledger's cure rows since the last tick
(docs/red-lessons.jsonl, kind "cure": card, cure, Guard:, Skill:, came from). Ask each lane about its own: for
every `Guard: none` or `Skill: none`, either accept it (`tooling/red_lesson.py accept <row id> --why "<why>"`), or send it back
to the lane with the guard you expect, or with the skill to be read whole and its recipe rewritten so a follower cannot make the fault. A skill the rows show only ever growing goes back to its lane for a whole rewrite. List the rows whose fault came from an earlier cure together,
and put them to their lanes as one question: why did the earlier cure make it, and what now catches that.
`python3 tooling/tick_jobs.py` gives the machine's side (results, run times, waits, kernel memory kills): read it
as a list of symptoms to ask the lanes about, never as the check. Do not put the same questions to a lane again
within the hour unless something changed: follow up on what you advised and whether it helped. Where a lane is
working the best way and its evidence is good, leave it alone: never invent an improvement.

What the skills owe, at every tick (owner, 2026-12-09: "your 20 minute tick was supposed to catch things like this
(I.e. skills not being updated when they should be)"): run `python3 tooling/skill_lessons.py report` and read all of
it. It lists, for the last three hours and anything still open from before: each fix that reached main with its
Skill line, or `none` and why; each fault class seen twice or more with its owning skill line, and LESSON LOST where
no skill owns the class or the owning skill did not change after the class was seen before (the line was missing,
or stood and failed in the game); each recipe section not yet proven in the game, with the walk step that proves
it. It also lists every skill not routed as one system (missing from the index or its map, a link or a routed section that does not exist), sent to the skill's owner that tick. It exits non-zero while a lesson is lost and unassigned or a skill is not routed: give each, that tick, to the lane that owns the skill,
to read the skill whole and rewrite it so a follower cannot make the fault, with the guard that catches it where one
can exist, and set the class's `owner` in docs/fault-classes.jsonl. Beside it, each ruling and remark of the owner's
since the last tick about how a thing should be is checked the same way against the skill that owns it. Of every skill touched in the window, ask too
whether each new line sits in the skill that owns that part, whether that part is routed from its map (place-system,
quest-system, place-npcs) and whether anything is now said twice or orphaned: the skills are one modular system,
each part owned once and routed (.claude/skills/README.md; owner, 2026-12-09). Review too whether the system is
drifting from that design (a skill doing two jobs, one thing said in two skills, a part no map routes, a section
grown by patches, a stale line on what a skill relies on or passes on), from `python3 tooling/skill_lessons.py routes` and the
window's skill diffs, and restructure where it has, in that tick, by the process agent: split, merge, rename or
re-route, not only tweak. Say in the
tick's reply the counts it printed and what was sent. `make land` refuses a cure of a class seen before whose Skill
line names no skill the change rewrote.

The owner's rulings: at every tick, and before any brief or order that changes how work is done, ask the
`rulings-reader` agent with the order's text and read what it returns before sending.

The owner's issues: run `python3 tooling/owner_inbox.py --items`; confirm on its issue each item that landed since
the last tick (`--confirm`). No status comments: he does not read them (owner, 2026-12-08).

The big picture, at every tick, beside each lane's current work: is the whole job moving forward or going in slow
circles? Run `python3 -m tools.ingame.faults churn`: per place and round, how many cures held, how many reopened,
and how many new faults the cures themselves made (a fault's origin: regression, missed, new-scope). A place whose
cures make its faults, or that opens as many rows as it closes, is not progressing whatever its agent is doing
well today: break the pattern at once, by replacement: the cure seen in the game before its row closes, the fault's
class turned into a check that runs before the game, a smaller batch, a different agent or method for the row that
came back twice. Say in the tick's reply which place was churning and what was changed.
Only owed quests are walked, each checked in its stage order as part of the session (the session stops and resumes from its live record any number of times; nothing judged is redone, no whole pass in one run is needed: decision 0037): owed quests that follow one another back to back in one game, an earlier quest never walked to reach a later one (`tools.questform.startstate` sets the start). A quest walk goes through its stages in order, listing every fault and forcing past blocks by console with each forcing written
down; ask each walker for its `walkfilm result`, and treat a walk that stopped at a block as a fault of the walk.
A quest fault is closed only when its cure is seen in the game and its class is taught: a line in the skill that
owns the step where it could first have been prevented, and a check or a proven block where one can exist. Read
`python3 tooling/skill_lessons.py report` (What the skills owe, above).

The bottleneck, at every tick: what is finished work waiting on (a landing, a gate, a machine, a page, the lead)?
Count the lanes whose work is done and not on main and how long each has waited, and the refusals since the last
tick by cause (`python3 tooling/tick_jobs.py`). Finished work waiting more than one tick, or the same step refused
twice for any reason that is not a fault in the work, is a process fault: remove its cause at the root in that
tick (delete the check, make the tool cure it, change the order), never retry and wait.

Work nobody is on, at every tick: run `python3 tooling/projection.py --gap`: the board's cards nobody has started,
reopened ones first, then those being worked on with who has them. Each card not started goes in that tick to the
agent whose set of tasks it belongs to (one agent per set sensible to do together: a place, the quests, the talk,
the process, given the whole set to sequence for itself; owner, 2026-12-08), or to a new agent for a new set, briefed,
started and marked (`python3 tooling/work_status.py start <card> --by "<the agent>"`),
unless a stated dependency stops it (it needs another item's result first: say which) or a resource limit read at
that moment does: free memory (`free -g`), processor load (`uptime`) and what the machine's admission is running
and holding back (`python3 -m tools.places.heavy_lock status`). Start as much at once as those measurements
allow; never hold work back by a count of agents or jobs. Heavy steps and the look daemon wait for their measured
memory by themselves, and test runs and headless renders for processor room, so a started agent queues safely
rather than running the machine out. Say in the tick's reply how many gap items were started and, for each one
left, its dependency or the measurement that held it.

Lost work, at every tick, by count: `python3 tooling/tick_jobs.py --lost` lists, since the last tick and over the
last 24 hours, every run whose result was not used: thrown away, voided, refused before it judged anything, failed
for a cause outside the change it was testing, or run again on the same inputs; and every piece of work undone or
done twice (a cure reverted, a walk repeated on unchanged game files, an update of the play machine that carried
nothing a walk needed). Read the list by cause. The same cause twice in 24 hours is a design fault in the process,
whatever each instance's own explanation: ask why that kind of loss is possible at all, and replace the part that
makes it possible (give the step its own copy, remove the shared thing, delete the step, change who owns it) in
that tick. A second patch to the same mechanism is the sign that the first was the wrong fix: stop patching and
redesign. Say in the tick's reply the count of lost runs and what was replaced; a tick that finds a repeated
loss and changes nothing has failed.

Every 30 minutes, for any write and review loop: is its blocking count shrinking round over round; if not, change
the loop's pattern by replacement, never by adding process. Land finished lanes after a critical read of what
they made; send shortfalls straight back to their agent; leave nothing "written up as a next step" that the
owner's request covers. Do not read agent transcript files. Unattended: reply with a few-letter code and one line
naming what was improved, or "fine" only after the lanes were asked. If no lane is running and nothing is left to
do, delete this cron.
```

- A red that the game files show only after a change reached main is a gap in what agents are told: the same day, add its sentence to docs/design/what-your-change-is-tested-on.md (with its row in the table at its end) and give agents a check that shows it on their own change first.

- A reopened fault whose cause has not been found is chased to its root: while the game is up the walker runs in-game trials for it (rows with their predictions, the owning agent sending trials too; stopped at a proven cause or after two rounds that add nothing, about 30 minutes a fault); when it comes back as a card, its fixer studies how Skyrim's own does that thing, measured from the real game, broader things included, against ours, before changing anything (owner, 2026-12-10).
- An in-game report that a thing is unreachable, blocked or has no way to it is never a reason to order a place changed: ask first for the measurement (`python -m tools.places reach <place> --from A --to B`, or probe --mesh), and a fault of that kind enters the ledger only with `--route-evidence`.

- A walk checks whether the work it walks was done properly: it writes down every fault of that work, blocking (it stops the walker going on to the next part) or not, and each fault reopens the card it came from, never a new card: `python3 tooling/work_status.py reopen <id> --evidence "<why>"`, with `--redo` when the cure must be made again; `faults add --earlier <card>` reopens the ledger's own row or makes the row a check of its pile card (never a card of its own); a row of no earlier work is `--new stops-player|very-broken` or `--later` (the later list, outside the work and the lines), and the known line rises only by `--new` rows. A cure delivered but leaving the card's intent unmet (a door added but in the wrong place or badly seated) reopens its own card. A new card only for something very clearly broken by the bar already set (it stops a player going on, or is plainly visually broken: a door not attached to its building, a thing sunk or hovering, people clipping or walking through walls, an artefact such as grey planes blocking the screen) that belongs to no older piece of work; where it belongs to one, that piece is reopened. An ask that repeats earlier work is merged into it (`work_status.py merge`). Each walk's lessons go into the skill that owns the step; where a skill has grown past one job, split it into sub-skills its map routes to.
