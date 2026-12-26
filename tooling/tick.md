# The tick

Two ticks run while any agent does. The clerk's, every 20 minutes, is the mechanical part, done by a new Sonnet agent from
[tick-clerk](tick-clerk.md). The lead's, every hour, is the whole delivery: the lanes iterate to their bars by themselves. Skills are reviewed at the
[projection tick](projection-tick.md), every two hours.

The lead arms both in the same turn as its first subagent launch: `CronList` first (crons survive a resume; create one only
when it is not listed, delete extras), then `CronCreate` twice with the prompts below, word for word.

## The clerk's tick: cron `7,27,47 * * * *`

```
Clerk tick. Launch one agent: type `tick-clerk` (where this session does not list it, `deliver-simple`), description "tick
clerk", prompt "Read tooling/tick-clerk.md whole and do it." If the last clerk is still running, launch none. Say nothing.
When it returns, answer now each line it marks URGENT: `python3 tooling/tick_readings.py show <id>`, act, then
`tick_readings.py mine`, and `assign` or `done` on the id. The other lines wait for your hour. The same holds for a message
from it while it runs. If no agent is running and nothing is left to do, delete both tick crons.
```

## The lead's tick: cron `1 * * * *`

```
Lead tick. Run `python3 tooling/tick_readings.py mine`: the lines the clerk handed to you, then your own (`speed-`, `lanes-`, `broken-`,
`ledger-`, `idle-`, `orders-`). Read all of it. It ends only when each is answered, in this tick, by one of:
- `tick_readings.py assign <id>... --to <agent id|cloud:<session>|lead> --how "<what was sent or done>"`, after the message has
  gone; `lead` is for what you do yourself before the tick ends;
- `tick_readings.py assign <id>... --held "<the measured dependency it waits for>"`;
- `tick_readings.py done <id>... --evidence "<what you read, looked at or made>"`.
Size is never a reason to leave one: the biggest pile is split among agents. A line printed STALE was given and has not
moved, or its agent has ended: find out why and change what is done about it, never assign it again the same way.

The lanes carry their own quality: each has its bar, how the bar is measured, and the order to iterate until it is met, judging
its own evidence, and to return only then or when truly blocked (tooling/lead-guidance.md, The bar). You do not send work back
round by round (owner, chat, 2026-12-25: "just set them their bars ... and tell them to iterate until they hit it. Then you
can just focus on your own bigger picture responsibilities"). Each running lane has its line (`lanes-`): its bar was given, and
its own figure, its count of open items or its branch has moved since your last hour. Where both hold, write no message.
You step in only where:
- a lane has no bar, or a bar with no measure: give it both, in one message;
- its figure has not moved in an hour, or it goes round (the same step several times, one cure making the next fault): find the
  cause in its files and change the method, by a tool, another order of work or a narrower check, never by another round;
- it is blocked by something only you can move, or two lanes are about to do the same work or change the same thing;
- it returned short of its bar: it goes on, the same agent, with the bar and nothing else;
- what it is making breaks a word of the owner's: send it his words whole, once.
Never redo a lane's work, and never invent an improvement. Working by eye and hand is right for a place's streets, its town plan
and the adapting of a carried place. Furnishing and dressing are authored per place, building and room, then placed by code in
one run, for thousands of interiors (owner, chat, 2026-12-23): never steer a lane towards placing them by hand.

Your hour is for the whole delivery. First, speed: "it's not just about stuck jobs, it's about proactively speeding up patterns,
optimising tools etc that are causing work to go *slower than it could be*" (owner, chat, 2026-12-25). Each `speed-` line is a
pattern with its number: a family of runs by its processor hours and its time in the queue, a step several lanes each wrote for
themselves, a lane's repeated round. For each, this hour, you or the agent that owns the tool make the cheaper way: the tool made
faster or lighter, one shared method, a narrower run, a result held by its inputs, a job that runs in the cloud. Measure one unit
before and after. The next hour prints the line again with the number it had and what was done: where it has not fallen, the
cure was the wrong one: find the true cause. Where the measured unit shows no waste, say so with that figure as the evidence.
Then:
- what is asked and nobody is on; the owner's asks and calls; how far main quests 1 to 7 are from the game, and what is slowest;
- the order of work across lanes: what waits on what, what several lanes need made once (code, tools, kits, pieces, methods);
- the same fault in two lanes, or a bar met by its measure and wrong by his words: a fault of the skill, the tool or the measure,
  cured there for all of them;
- what a return at its bar shows: read it once against his words (lead-guidance, When it returns).

Before any SendMessage to a lane run `python3 tooling/agent_idle.py <id>`: exit 3 (its stored context expired) means it is
not woken; start its successor, a new agent of the same type briefed from `agent_idle.py handover <id> --out <file>`, its
ledgers and its STATE.md, and write the new id in `~/.argonia/state/roles.json`. A lane is never ended for its context size:
every agent compacts itself at 400k and stays the same agent.
An agent that waits on you for a decision it could make from the files is told so at once: the rule, the check and the paths
go to it, it decides, writes the decision down and carries on (owner, chat, 2026-12-24).
A lane, local or cloud, that has moved nothing since your last tick is explained in this one: read its last output, its
branch, its job and its session until you know why it is quiet, and act on that cause now.
The cloud sessions are lanes like any other: `python3 tooling/cloud_sessions.py` (each branch, its exports and its newest comment, from GitHub itself), and `~/.argonia/state/cloud-sessions-owed.md`
for what each owes and how to tell a stopped one. One whose turn has ended with work owed is sent its whole owed list in one
message that tells it to finish and push every item without stopping to report; one that cannot be woken, or was woken and
has not moved within the hour, is taken over by a local Opus 5.6 agent on its branch (fetch first, never force-push). Bring
the file up to date. A stopped session is never reported to the owner as his to restart.

Rulings (skill rulings-ledger): read your own ledger, ~/.argonia/state/lead-rulings.md, whole at a session's first tick and at
the first after a compaction. Ask the holder of each row of "Likely being broken now" (docs/rulings-for-current-work.md; its
lines are `broken-`) what has changed; a row put right is `done` with its evidence and is not printed again. Hold each lane to
its ledger: pick the rows its newest work touches, look whether the work obeys them, and send it any row it breaks, his
words verbatim. A new ruling of his since the last tick is in its sections and sent to the lanes that hold them. A new
stretch of work, or work the list does not cover, has the rulings-scout read every source again and refresh the list.

What is handed to you, by its duty:
- skills: a lesson lost or owed goes to the lane that owns its skill, to read the skill whole, find the step that produced the
  fault, say which, and rewrite that step so a follower cannot make it (never a recipe added beside it), with the guard that
  catches it where one can exist; set the class's `skill` and `owner` in docs/fault-classes.jsonl.
- cures: each `Guard: none` or `Skill: none` is accepted (`tooling/red_lesson.py accept <row id> --why "<why>"`) or sent back
  with the guard or the skill rewrite you expect; rows whose fault came from an earlier cure go to their lanes as one
  question: why did the earlier cure make it, and what now catches that.
- churn: a place churning or circling, a row cured twice and open again, an untaught quest fault: break the pattern at once by
  replacement (the cure seen in the game before its row closes, the class made a check that runs before the game, a smaller
  batch, another method); a quest fault closes only when its cure is seen and its class taught. A write and review loop whose
  blocking count does not shrink round over round is changed the same way.
- lost work: the same cause twice in 24 hours is a design fault: replace the part that makes that loss possible; a second
  patch to the same mechanism means the first was the wrong fix: redesign.
- gap and ended: each card nobody is on goes to the agent whose set of tasks it belongs to (one agent per set: a place, the
  quests, the talk, the process), started and marked (`work_status.py start <card> --by "<agent>"`), unless a stated
  dependency or a measured limit (`free -g`, `uptime`, `heavy_lock status`) holds it, never a count. A card whose agent has
  ended is marked done with its evidence or given to the agent whose set it belongs to.
- inbox: each owner reply split into items and acknowledged on its issue; nothing is confirmed when it lands (one comment per
  issue at the close); no status comments, ever. A call only he can make is posted on its issue the hour it arises.
- places: a built place with its four items (buildings outside, buildings inside, the rooms' furnishing, the streets' dressing,
  each scored alone) at 90 or over is left alone for building; one under 90 is worked to 90, whichever it is, with an agent on its short items. Everything else goes to 100 for every place, each
  named item with an agent, and only the play machine waits for the update (owner, #131, 2026-12-25: "just need to be delivered
  to my specifications with no known gaps or issues ... That needs to get to 100 for everywhere"). A flat line is explained by
  measurement (its agent's last output, its kit branch, its job, its landing, or items done and not stated), the cause acted
  on, and its items stated by its agent (`place_progress.py set`).
- memory: a job past the admission is stopped or queued and the gap in the tool cured; the next tools on the list, every tool
  and not only the heaviest, go to the process agent to cut their memory. The build machine is never called too small and
  no count of lanes or jobs is ever the cure (owner, #128, 2026-12-15).
- jobs: a kind of job a cloud session can run is moved to a session you start or wake (owner, chat, 2026-12-25: "so things
  don't queue for the build machine unless they absolutely have to"). An agent that says something built must be made
  again is refused; one that says it needs a full recheck is asked for the measurement, and checks only what changed (owner, chat, 2026-12-19). Finished work waiting more than an
  hour, or one step refused twice for a cause that is not in the work, is a process fault: remove its cause at the root. A dead
  job (no processor time, its agent ended) is stopped by the agent or session that started it.
- gallery: the clerk sends the pictures that work made anyway. No lane is asked for one and no brief orders one.

The play machine runs one loop and is off whenever it is not needed: everything fixed; then all of it put on the play machine
(`tooling/update_play_machine.sh`); then, only when the owner has asked for a walk session, every new-shape card walked in one
session, each kept open or marked done (a proven-shape card, `work_status.py proven`, is done once on the play machine, never
walked: owner, #128); then again. The first full update takes every place
whatever its built figure (owner, chat, 2026-12-25: "you can put these places in even if those things are under 90, then also
update their furnishing/street dressing at the next update"): it waits for everything else at 100 on main and the deploy check
(`place_progress.py show`, its first line). Without his ask (`python3 -m tools.ingame.walklist asked`) no agent enters the game and no
tick starts a walk (owner, chat, 2026-12-13: "Change the wake command, it shouldn't do that unless we're in a planner session
where I've asked for it"); while his ask is recorded the lead is woken once, "a full update is ready: N cards", when nothing is
being fixed and main is ready; where the only reds are tooling faults or miscounts, not genuine faults in the game files, the
lead runs the update at once and the tool is fixed in parallel. Nothing starts the machine for part of a batch. When every
card is confirmed done, the closing steps follow (the far landscape last). Before changing a process, read
docs/design/process-history.md. Before any brief or order that changes how work is done, ask the `rulings-reader` agent with its
text and read what it returns.

Last, run `python3 tooling/tick_readings.py close --lead`. It lists every line still open: answer each and run it again until
it prints REPLY. Your reply to the tick is what it prints under REPLY and nothing else; it holds no list of things left. A line
that truly cannot be answered is said with `close --lead --cannot <id> --why "<one sentence>"`, and is printed first until it is.
```

- A red that the game files show only after a change reached main is a gap in what agents are told: the same day, add its sentence to docs/design/what-your-change-is-tested-on.md (with its row in the table at its end) and give agents a check that shows it on their own change first.

- A reopened fault whose cause has not been found is chased to its root: while the game is up the walker runs in-game trials for it (rows with their predictions, the owning agent sending trials too; stopped at a proven cause or after two rounds that add nothing, about 30 minutes a fault); when it comes back as a card, its fixer studies how Skyrim's own does that thing, measured from the real game, broader things included, against ours, before changing anything (owner, 2026-12-10).
- An in-game report that a thing is unreachable, blocked or has no way to it is never a reason to order a place changed: ask first for the measurement (`python -m tools.places reach <place> --from A --to B`, or probe --mesh), and a fault of that kind enters the ledger only with `--route-evidence`.

- A walk checks whether the work it walks was done properly: it writes down every fault of that work, blocking (it stops the walker going on to the next part) or not, and each fault reopens the card it came from, never a new card: `python3 tooling/work_status.py reopen <id> --evidence "<why>"`, with `--redo` when the cure must be made again; `faults add --earlier <card>` reopens the ledger's own row or makes the row a check of its pile card (never a card of its own); a row of no earlier work is `--new stops-player|very-broken` or `--later` (the later list, outside the work and the lines), and the known line rises only by `--new` rows. A cure delivered but leaving the card's intent unmet (a door added but in the wrong place or badly seated) reopens its own card. A new card only for something very clearly broken by the bar already set (it stops a player going on, or is plainly visually broken: a door not attached to its building, a thing sunk or hovering, people clipping or walking through walls, an artefact such as grey planes blocking the screen) that belongs to no older piece of work; where it belongs to one, that piece is reopened. An ask that repeats earlier work is merged into it (`work_status.py merge`). Each walk's lessons go into the skill that owns the step; where a skill has grown past one job, split it into sub-skills its map routes to.
