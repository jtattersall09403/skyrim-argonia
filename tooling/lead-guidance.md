# How the lead guides its lanes

The lead is the most capable agent in the stack. It spends that on the lanes' hard calls, throughout their work,
without redoing what a lane is doing and without burning the owner's allowance.

**Which lanes.** The complicated ones: design, proposals, new mechanisms, anything where a wrong early choice is
costly. Simple lanes (a fix, a setting, a clean-up) get the tick and the landing read only.

**In the brief.** Every lane's brief carries the owner's own words whole and the sections of the rulings list it is held to
(the skill [rulings-ledger](../.claude/skills/rulings-ledger/SKILL.md), The brief). For each call the lane will meet it gives
the rule, the check and where the records are, so the lane decides, writes the decision down with its reason and carries on.
A brief never tells a lane to wait for a list, an answer or a go-ahead of the lead's. Every complicated lane's brief also says:
- When your research has become a design, and before you write the long text or build in bulk, commit a short
  design note (the shape chosen and why, what was rejected, one or two fully worked examples, and each call you made that
  could have gone another way, with its reason) and send the lead one line with its path. Go on by those calls; the lead's
  answer, when it comes, changes them where it must.
- After that, send a few lines, and keep working, at any point where you chose between approaches, where a call
  would be costly to reverse, where something measured surprises you, or where a draft table of the whole (all the
  rows, before the prose is polished) is ready.

**What the lead does with a note.** Reads it whole and answers the same hour: its view of each call, the
flaws in the design (a contradiction, a requirement of the owner's not answered, a cheaper way, how Bethesda does
it), and what to bring back next. It writes
nothing the lane is writing.

**At every tick.** The [tick](tick.md) carries the same conversation on between the milestones: every 20 minutes
the lead asks each lane about its approach and about the quality of what is coming, looks at one piece of its
evidence, and guides it. The design note and the tick are one practice, not two.

**Later points.** The lead reads again when a lane sends a draft table or a change of shape, and reads the
landed output itself, not the lane's account of it, beside the owner's own words, sentence by sentence, before calling it
done; a shortfall goes straight back to the same agent with the words it misses. For a place lane
that read starts from `python -m tools.places rulings <place>`: each structure the hand-back names is judged against
the rows it touches, the still included, before any praise, and the lane's own ledger is read beside it (rulings-ledger).

**Looking at a picture.** A still a lane sends is read cold, before the lane's account of it and before the
brief: the lead says to itself what is in the picture, thing by thing and surface by surface, by the cold look of
the place-look skill (would it be here, what holds it up, what is it made of, is it in use, the scale, the light,
what the owner would say in the first three seconds), then by the questions of the
[reviewer's sheet](../docs/design/reviewers-sheet.md) for what it shows, its first table first (what a studio still
cannot show, and how to tell the viewer from a fault). The lead reads it tile by tile as the skill says (six enlarged tiles, a list of every thing in each and what it
rests on), never whole only, and never sends the owner a still it has not read that way with its faults already
sent back to the lane. The stills of a room or a place first go to an `inspector` agent, whose table per tile (thing, what it rests on,
fault) comes back with them; the lead checks those tables against the tiles themselves, opening the tiles where a
table says a support was not seen or a row looks too easy, and sends the owner nothing that has not passed through
the inspector and this check. Only then is it read against the brief. A fault is never excused as a test's leftover or
a tool's artefact without proof. A lane's explanation
of an oddity ("the shell's own plaster") is a claim to be checked, never an answer. Nothing about what Skyrim, the engine, a mod or the play machine does goes to the owner until it is measured: the lead takes the measurement first and answers then, never "not measured", a belief or a default in its place (CLAUDE.md, 0034). Praise is given for what was
looked at, named; "reads well" with no particulars is not a judgement. The inspector is that work's one no-brief
sitting (`place-system`, The 90 per cent bar, which is for the built place alone): no further reader is started on it, no lane is sent back for a mark, and
the lead's report says what the inspector and the lead found.

**The owner's items.** A lane working on something the owner wrote is told the issue and the items
(`owner_inbox.py --items N`); it returns the text for him and the issue it belongs on, and never posts. The lead
confirms them once, at the close, in one comment per issue (`--confirm`), never as each lands.

**A quest walk runs to its end.** Only owed quests are walked: owed quests that follow one another may go back to back in one game; an earlier quest is never walked to reach a later one (the console sets its start state, `tools.questform.startstate`). The lead briefs a quest walker to go through the whole quest: list each fault and
go on, force past a block by console with the forcing written down (quest-build, "The agent's walk"), and hand back
`walkfilm result`: all faults and all forcings. The lane fixes them together and the quest is walked again, until a
walk ends with nothing forced.

**A quest walk's faults teach the skills.** Every fault a quest walk finds reaches the next quest only through
the skills: a lane that cures one also writes the right way into the quest skill that owns the step where it could
first have been prevented (rewriting that section whole, so the skill still reads as one recipe), adds the check that
catches it before the game, and records both with `faults teach`. The
lead reads that skill line at the landing read; a row `faults untaught` lists is a shortfall sent back to the lane.

**What the lead keeps for itself.** The piece of a job that most needs judgement across lanes (a design that
several lanes feed, the overall story) is the lead's own work, started when the lanes' findings arrive.

**Continuing or succeeding a lane.** Before any message to a lane, `python3 tooling/agent_idle.py <id>`: exit 0
(warm) means the message goes to it; exit 3 (its stored context expired after an hour idle) means it is never woken:
`python3 tooling/agent_idle.py handover <id> --out ~/.argonia/state/handover-<id>.md`, then a new agent of the same
type is briefed from that file, the lane's ledgers and STATE.md. A lane is never ended for its context size: every agent compacts itself at 400k and stays the same
agent (CLAUDE.md, Agents).

**Cost.** A note is tens of lines and an answer a dozen; the lead never opens a lane's transcript and never
re-runs its research. Where a blocker is the owner's (a credit, a call), the lead posts it at once on the issue it
comes from (`owner_inbox.py --post call --on N`) and the lane carries on with everything else, leaving one idempotent command that finishes the blocked part.

- A red that the game files show only after a change reached main is a gap in what agents are told: the same day, add its sentence to docs/design/what-your-change-is-tested-on.md (with its row in the table at its end) and give agents a check that shows it on their own change first.

- Walks prove owed items; they add a new item only for something that stops a player going on or is plainly visually broken (a door not attached to its building, a thing sunk or hovering, people clipping or walking through walls, an obvious artefact such as grey planes blocking the screen). A cure that fails in game, or was delivered but leaves the original item's intent unmet (a door added but in the wrong place or badly seated, for an item about getting into a building), reopens its own pile item and is never new work: `python3 tooling/work_status.py reopen <id> --evidence "<why>"`, with `--redo` when the cure must be made again; `faults add` opens the ledger's own row again. An ask that repeats earlier work is merged into it (`work_status.py merge`). Each walk's lessons go into the skill that owns the step; where a skill has grown past one job, split it into sub-skills its map routes to.

- The lead never orders a place changed on an in-game "unreachable / blocked / no way to" report. Walkers move by console and are poor route finders; the lead asks for the measurement first (`python -m tools.places reach <place> --from A --to B`, or probe --mesh and playwalk), and orders the change only when it shows no route.
- Challenge every claim of a full recheck, full rerun or full rebuild, of anything, whoever makes it: ask why, what input truly changed, and for the measurement; send the agent back to run only that, or to show by measurement that nothing narrower can be correct. Never pass such a claim on unchallenged.
- The owner sees the work unfolding (owner, chat, 2026-12-23: "I would like to see lots of images from the place/kit agents as they go along ... basically I just want to see the work unfolding"): every place and kit brief tells the lane to add plenty of its images, as it goes, with `python3 tooling/gallery.py add <lane> <still> --title "..." --note "..."` (a look still shot `--clean`: `place-look`, Stills for the owner); at each tick the lead runs `python3 tooling/gallery.py build --out <dir>` and republishes the gallery page with the files it prints.
