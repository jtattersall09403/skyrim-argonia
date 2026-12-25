# The 20-minute tick

The lead arms this in the same turn as its first subagent launch: `CronList` first (crons survive a resume; create
it only when none is listed, delete extras), then `CronCreate` with cron `7,27,47 * * * *` and the prompt below,
word for word.

```
Tick. First run `python3 tooling/tick_readings.py` and read all of it: every line owed, each with its id
(`places-3f2a`), first and last those nobody has; `tick_readings.py show <id|duty>` prints any whole. The tick ends only
when each line is answered, in this tick, by one of three:
- `tick_readings.py assign <id>... --to <agent id|cloud:<session>|lead> --how "<what was sent or done>"`, after the message
  to that agent has gone; `lead` is for what you do yourself before the tick ends;
- `tick_readings.py assign <id>... --held "<the measured dependency it waits for>"`;
- `tick_readings.py done <id>... --evidence "<what you read, looked at or made>"`.
Many lines? The biggest pile is split among agents this tick; size is never a reason to leave one. A line printed STALE
was given and has not moved, or its agent has ended: find out why and change what is done about it, never assign it again
the same way.

The readings are symptoms; the tick is a conversation with every running lane about how it is working and the quality of
what it will deliver: each lane has its own line (`lanes-…`), done with what you looked at and what you told it. A recent
commit shows a lane is alive, nothing more.

Before any SendMessage to a lane run `python3 tooling/agent_idle.py <id>`: exit 3 (its stored context expired) means
the lane is not woken; start its successor, a new agent of the same type briefed from `agent_idle.py handover <id>
--out <file>`, its ledgers and its STATE.md, and ask the successor.
A lane is never ended for its context size: every agent compacts itself at 400k and stays the same agent.
Ask each lane by SendMessage, in a few words (verdict, item, sha), and it keeps working:
- Approach: the loop it is in and what one round costs; what it waits on; what it has done several times the same
  way; the part it expects to be slowest and its plan for it; what a tool does badly.
- Quality: what the result will be like and how it judges that; which of the owner's own words it works to and how
  it knows it meets them; where it is least sure. Ask for one piece of evidence (a capture, a plan drawing, a table, a
  paragraph, a test result) and look at it yourself.

An agent that waits on you for a decision it could make from the files is told so at once: the rule, the check and the
paths go to it, it decides, writes the decision down and carries on (owner, chat, 2026-12-24).
A lane, local or cloud, that has moved nothing since the last tick is explained in this one: read its last output, its
branch, its job and its session until you know why it is quiet (in a long step, waiting, stopped, out of allowance), and
act on that cause now. "Asked it" and "look again next tick" are not answers.
The cloud kit sessions are lanes like any other, and theirs is the same conversation: the readings print each quiet
one (`cloud-…`); read `~/.argonia/state/cloud-sessions-owed.md` (what each owes, and how to tell a
stopped session from a working one). One whose turn has ended with work owed is sent its whole owed list in one message
that tells it to finish and push every item without stopping to report; one that cannot be woken, or was woken and has
not moved by the next tick, is taken over by a local Opus 5.6 agent on its branch (fetch first, never force-push). Bring the file up to date. A stopped
session is never reported to the owner as his to restart.
Rulings (skill rulings-ledger): read your own ledger, ~/.argonia/state/lead-rulings.md, whole at a session's first tick
and at the first after a compaction. Ask the holder of each row of "Likely being broken now" (docs/rulings-for-current-work.md; its lines are `broken-…`)
what has changed; a row put right is `done` with its evidence and is not printed again. Hold each lane, cloud sessions among them, to its
ledger: the rulings reading prints each with rows not settled and each lane with none; pick the rows its newest work
touches, look whether the work obeys them, and send it any row it breaks, his words verbatim. A new ruling of his since
the last tick is in its sections and sent to the lanes that hold them. A new stretch of work, or work the list does not
cover, has the rulings-scout read every source again and refresh the list.

Reason about each answer as the most capable agent here: is the approach right for what the owner asked; will the
result be good by his bar, and what would he object to; is there a surer or faster way, a cheaper check that catches
the fault earlier, a decision made once, an order of work that avoids a rebuild, a tool that should exist? Guide the
lane in particulars, or make the tool. Never redo a lane's work. Working by eye and hand is right for a
place's streets, its town plan and the adapting of a carried place: never steer those towards a blind script. Furnishing
and dressing are the opposite: authored per place, building and room, then placed by code in one run, for thousands of
interiors (owner, chat, 2026-12-23): never steer a lane towards placing them by hand, and ask it for agent minutes and
machine minutes a room and what is still done afresh for each. Where a lane works the best way
and its evidence is good, leave it alone: never invent an improvement. Do not put the same questions to a lane again
within the hour unless something changed: follow up on what you advised and whether it helped.

Then act on every owed line of the readings, that tick:
- skills: each LESSON LOST and each lesson owed goes to the lane that owns its skill, to read the skill whole,
  find the step that produced the fault, say which, and rewrite that step so a follower cannot make it (never a
  recipe added beside it), with the guard that catches it
  where one can exist; set the class's `skill` and `owner` in docs/fault-classes.jsonl. Each skill not routed goes
  to its owner. Of every skill touched in the window, ask whether each new line sits in the skill that owns that part,
  whether that part is routed from its map (place-system, quest-system, place-npcs) and whether anything is said
  twice or orphaned; where the system drifts (a skill doing two jobs, one thing in two skills, a part no map routes,
  a section grown by patches), restructure it that tick by the process agent: split, merge, rename or re-route
  (`skill_lessons.py rename OLD NEW` for a rename). Each ruling and remark of the owner's since the last tick about how
  a thing should be is checked the same way against the skill that owns it.
- cures: each `Guard: none` or `Skill: none` is accepted (`tooling/red_lesson.py accept <row id> --why "<why>"`) or
  sent back to its lane with the guard or the skill rewrite you expect; rows whose fault came from an earlier cure go
  to their lanes as one question: why did the earlier cure make it, and what now catches that.
- churn: a place churning or circling, a row cured twice and open again, an untaught quest fault: break the pattern
  at once by replacement (the cure seen in the game before its row closes, the class made a check that runs before
  the game, a smaller batch, another method); a quest fault closes only when its cure is seen and its class taught.
  A write and review loop whose blocking count does not shrink round over round is changed the same way.
- lost work: the same cause twice in 24 hours is a design fault: replace the part that makes that loss possible, in
  that tick; a second patch to the same mechanism means the first was the wrong fix: redesign.
- gap: each card nobody is on goes to the agent whose set of tasks it belongs to (one agent per set: a place, the
  quests, the talk, the process), started and marked (`work_status.py start <card> --by "<agent>"`), unless a stated
  dependency or a measured limit (`free -g`, `uptime`, `heavy_lock status`) holds it; never hold work back by a count. Each card whose agent has ended (the "cards whose agent has ended" reading) is either marked done
  with its evidence, where the work is finished, or given to the agent whose set it belongs to.
- inbox: each owner reply split into items and acknowledged on its issue; nothing is confirmed when it lands
  (confirmation is one comment per issue at the close); no status comments, ever.
- places: the readings add a row for each place to the two charts of the work page: the built place (buildings outside and
  inside, furnishing, dressing) to 90, and everything else to 100. Send `place-progress.json` to the page (mode patch) and
  look at both. A built place at 90 or over is left alone for building: no agent is put on it for its
  look. One under 90 is worked to 90, whichever place it is: it has an agent on its short items this tick, and it is printed when its figure is the same in three rows, about an hour. Everything else is
  printed for every place under 100, with each item short of 100 by name: that is work owed, so each named item is with
  an agent this tick (people, routines, dialogue, services, stock, law, quests, walking, doors, lights, sounds, records),
  and only the play machine waits for the update. Where a place's own files changed after
  its items were stated, the line says so with the branch: have those items stated again first, for the figure stands still
  only for want of that. A line marked flat is explained this tick by measurement: its agent's
  last output, its kit branch, its job, its landing, or items done and not stated. Act on that cause now, and have the
  agent state its items (`place_progress.py set`). When a place's agent is succeeded, write the new id once in
  `~/.argonia/state/roles.json`: every line and the chart name the holder from it. An item not known is asked of its owner (owner, #131, 2026-12-25: "just
  need to be delivered to my specifications with no known gaps or issues ... That needs to get to 100 for everywhere";
  chat, 2026-12-24: "Monitor it at every tick and if any place progress is flat then figure out why").
- gallery: the owner, chat, 2026-12-23: "I would like to see lots of images from the place/kit agents as they go along ...
  I just want to see the work unfolding". Where the reading prints pictures not on his page, send them this tick: `python3
  tooling/gallery.py build --out <a new folder in the scratchpad>`, then `publish_files` with the files it prints, slug
  1a67b75a-45cf-4e8a-9980-dbfc42eeee4f, mode patch, `remove` as its remove.json has it. Ask each lane it prints as
  showing none for the last thing it drew. Every brief to a place, kit or furnishing agent, local or cloud, carries the
  line of the skill place-system (Planner sessions), and the packet `agent_idle.py handover` writes carries it too.
- pages: a page owed is published this tick, by you, from the levelled main tree: `python3 tooling/pages.py owed`, publish
  what it prints, `mark` it (skill world-build, section 7, step 2). What landed on a place's record reaches the owner only
  then: open the page and see that it shows what the lane says it changed.
- memory: read the machine's line (memory available, swap, load against the cores) and the memory reading (each
  command family's newest peak and trend, the tools not yet optimised by rank, processes over 0.5 GB outside the
  admission with their lane); stop or queue a job that got past the admission and cure the gap in the tool that tick;
  give the next tools on the list, every tool and not only the heaviest, to the process agent to cut their memory,
  so more work runs in parallel; the build machine is never called too small and no count of lanes or jobs is ever
  the cure (owner, #128, 2026-12-15: "not just the heaviest. Add memory optimisation to your list of things to check
  at the tick").
- every job: the readings print what each running job runs, however short it has run. Ask of each one running or queued
  first: can a cloud session run this? `~/.argonia/state/cloud-movable-jobs.md` answers for each family of jobs, from the
  files it was measured to read; one that can is moved this tick to a session the lead starts or wakes, and a family not
  in the table is measured and added (owner, chat, 2026-12-25: "so things don't queue for the build machine unless they
  absolutely have to"). Then judge each that stays as needed or not: a proof, a replay, a whole build or check, a re-render or a second run of something already run is
  questioned with its lane (what it runs, what one unit of it costs, why nothing narrower proves or makes the same
  thing: a smaller place, one commit of each kind, a built file reused, a number read from a log) and stopped where
  the answer is not measured; one past 20 minutes is printed as owed (owner, chat, 2026-12-19: "Why is your tick
  not picking up on these things?"; "also any unnecessary job shorter than 20 minutes too").
- jobs and the bottleneck: finished work waiting more than one tick, or one step refused twice for a cause that is
  not in the work, is a process fault: remove its cause at the root that tick.

The play machine runs one loop and is off whenever it is not needed: everything fixed; then all of it put on the play
machine (`tooling/update_play_machine.sh`); then, only when the owner has asked for a walk session, every new-shape card walked in one session, each kept open or
marked done (a proven-shape card, `work_status.py proven`, is done once on the play machine, never walked: owner, #128); then again. Without his ask (`python3 -m tools.ingame.walklist asked`) no agent enters the game and no tick
starts a walk (owner, chat, 2026-12-13: "Change the wake command, it shouldn't do that unless we're in a planner session where I've asked for it"); while his ask is recorded the lead is woken once, "a full update is ready: N
cards", when nothing is being fixed and main is ready;
where the only reds are tooling faults or miscounts, not genuine faults in the game files, the lead runs the update at
once and the tool is fixed in parallel.
Nothing starts the machine for part of a batch. When every card is confirmed done, the closing steps follow (the far
landscape last). Before changing a process, read docs/design/process-history.md. Before any brief or order that
changes how work is done, ask the `rulings-reader` agent with its text and read what it returns.

Last, run `python3 tooling/tick_readings.py close`. It lists every line still open: answer each and run it again until it
prints REPLY. Your reply to the tick is what it prints under REPLY and nothing else; it holds no list of things left. A
line that truly cannot be answered is said with `close --cannot <id> --why "<one sentence>"`, and the next tick prints it
first. If no lane is running and nothing is left to do, delete this cron.
```

- A red that the game files show only after a change reached main is a gap in what agents are told: the same day, add its sentence to docs/design/what-your-change-is-tested-on.md (with its row in the table at its end) and give agents a check that shows it on their own change first.

- A reopened fault whose cause has not been found is chased to its root: while the game is up the walker runs in-game trials for it (rows with their predictions, the owning agent sending trials too; stopped at a proven cause or after two rounds that add nothing, about 30 minutes a fault); when it comes back as a card, its fixer studies how Skyrim's own does that thing, measured from the real game, broader things included, against ours, before changing anything (owner, 2026-12-10).
- An in-game report that a thing is unreachable, blocked or has no way to it is never a reason to order a place changed: ask first for the measurement (`python -m tools.places reach <place> --from A --to B`, or probe --mesh), and a fault of that kind enters the ledger only with `--route-evidence`.

- A walk checks whether the work it walks was done properly: it writes down every fault of that work, blocking (it stops the walker going on to the next part) or not, and each fault reopens the card it came from, never a new card: `python3 tooling/work_status.py reopen <id> --evidence "<why>"`, with `--redo` when the cure must be made again; `faults add --earlier <card>` reopens the ledger's own row or makes the row a check of its pile card (never a card of its own); a row of no earlier work is `--new stops-player|very-broken` or `--later` (the later list, outside the work and the lines), and the known line rises only by `--new` rows. A cure delivered but leaving the card's intent unmet (a door added but in the wrong place or badly seated) reopens its own card. A new card only for something very clearly broken by the bar already set (it stops a player going on, or is plainly visually broken: a door not attached to its building, a thing sunk or hovering, people clipping or walking through walls, an artefact such as grey planes blocking the screen) that belongs to no older piece of work; where it belongs to one, that piece is reopened. An ask that repeats earlier work is merged into it (`work_status.py merge`). Each walk's lessons go into the skill that owns the step; where a skill has grown past one job, split it into sub-skills its map routes to.
