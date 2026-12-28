# How the lead guides its lanes

The lead sets each lane its bar and leaves the lane to reach it. Its own time goes to the whole: what is asked and nobody is
on, the order of work across lanes, what several lanes share, the bottleneck, the owner's calls.

**The bar.** Every brief, simple or complicated, a place's, a kit's, a quest's or a tool's, local or cloud, says three things:
- the bar: 90 for a built place's buildings, rooms, furnishing and dressing (`place-system`, The 90 per cent bar), 100 for
  everything else, which means that what the owner asked for is delivered, his rules and the checks pass and no gap is known, never an
  agent's idea of perfection or a matter of taste (owner, chat, 2026-12-25: "just deliver what I asked for, basically, against my usual requirements for those things"), or the work's own end (a time, a size, a check green, the owner's words met one by one);
- how it is measured: the command, the count or the figure, and whose eyes: the lane's own `inspector` or `reader` for pictures
  and prose, never the lead's;
- the order: "Iterate until the bar is met, judging your own evidence. Return only when it is, or when you are truly blocked by
  something no agent can move, saying what you tried. Do not return a list of what is left."
The brief also asks for the lane's rounds: "In your state file keep one line for each step you repeat, brought up to date as you
go: `Round: <step>: <minutes> min, <n> times: <what is the same each time>`, the minutes from its job or time log, never a guess."
The tick's speed reading takes them from there, so nobody asks for them. A repeated step that a tool could do is made a tool.
At its bar the lane marks its card in the landing that reaches it: `Cures: <card>` in the commit, or for a place its figures
(`python3 tooling/place_progress.py set`, run from its worktree every 30 minutes while it works, moved or not, each item the
measured share done of its own count: the owner's chart reads it from there at once), which mark the cards of docs/place-cards.json by themselves, at a landing or the next tick, and open them again where one falls. A new ask that
places meet by reaching their bar gets its row there the day it is added, a check of its rooms in `checks` (`serves`, `whose`), and everything its words ask for beyond both (a
cold read, a kit's export) as a named item, which the lane states done with what shows it (`place_progress.py card`).
A loop that stops getting nearer is the lane's to break: it changes its method, not its pace. At a bar of 90 the lane stops at
90: one sitting, its cures, one check, never a second sitting for a higher mark.

**Which lanes send a note.** The complicated ones: design, proposals, new mechanisms, anything where a wrong early choice is
costly. These also send the notes below; a simple lane has its bar and needs none.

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
it). One answer, not a round: the lane takes it and goes on to its bar. The lead writes nothing the lane is writing.

**At every hour.** The [lead's tick](tick.md) asks of each lane only whether it has its bar and is getting nearer. The lead
steps in where it is not, by its method, a tool or a clash removed; it sends no round of remarks.

**When it returns.** A return short of the bar is not finished and is never passed on as finished: the same agent (its successor
once cold) goes on, with the bar and nothing else. A return at the bar is read once, what landed and not the lane's
account of it, beside the owner's own words, sentence by sentence. For a place that read starts from
`python -m tools.places rulings <place>`, the lane's own ledger beside it (rulings-ledger). What misses his words although the
measure says the bar is met is a fault of the bar, its measure, the skill or the tool: cure it there, so that every lane meets
it, and the same agent goes on to the bar as it now stands.

**Looking at a picture.** A still a lane sends is read cold, before the lane's account of it and before the
brief: the lead says to itself what is in the picture, thing by thing and surface by surface, by the cold look of
the place-look skill (would it be here, what holds it up, what is it made of, is it in use, the scale, the light,
what the owner would say in the first three seconds), then by the questions of the
[reviewer's sheet](../docs/design/reviewers-sheet.md) for what it shows, its first table first (what a studio still
cannot show, and how to tell the viewer from a fault). The lead reads it tile by tile as the skill says (six enlarged tiles, a list of every thing in each and what it
rests on), never whole only, and never sends the owner a still it has not read that way with its faults already
cured. The stills of a room or a place first go to an `inspector` agent, whose table per tile (thing, what it rests on,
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
- Refuse every claim that something built must be made again: a change is an edit of its own part (`world-build`, `place-change`). Challenge every claim that something must be checked whole, whoever makes it: ask what truly changed, and for the measurement; send the agent back to check only that. Never pass such a claim on unchallenged.
- Pictures are never asked for (owner, chat, 2026-12-25: "Creating pictures is not important for me, only give me pictures of they are created as a side effect of some of the work"): a lane adds a still its own work made anyway with `python3 tooling/gallery.py add <lane> <still> --title "..." --note "..."`, and the tick clerk sends what is there ([tick-clerk](tick-clerk.md)).

**While the owner is away.** The lead decides the calls that would otherwise be put to him: it chooses what takes the least work to
leave every important check passing and the game doing what he wants, and records the decision with his words that allow it. This never
reaches what his rules reserve to his own approval by name: a design he ordered going into the game (map markers, the main menu, the
interface's styling), spending beyond the credit he gave, a change to Helstrom beyond what he asked, a change to his live services, or
anything hard to reverse. Those wait for him. An agent never approves its own change for its own check: the lead, or an agent that did
not make the change, does.

## Place work

- **Start a stretch of place work with the scout** ([rulings-ledger](../.claude/skills/rulings-ledger/SKILL.md), The list): the list is fresh before the first brief goes out.
- **Every brief sets the bar and leaves the agent to reach it** (The bar, above), measured as the hand-over bar
  of `place-system` says.
- **Brief a `place-drafter`** with: the place id and its record; the source chosen, or the ask to choose it by `place-source`; the path of the place's STATE.md; what "done" is (the hand-over bar of `place-system`: every check, the read
  survey, the captures); the owner's own words and its sections of the rulings list (`rulings-ledger`, The brief); and the rule,
  the check and the paths for each call it will meet (In the brief, above). Never offer running short of room as a reason to stop.
- **A picture the work made anyway goes to the owner's gallery** (`python3 tooling/gallery.py add <place> <still> --title "<what it
  is>" --note "<what it shows>"`), a clean still of the real pieces, with no boxes or labels. No picture is made for it, and no brief asks for one.
- **Continue the drafter while it is warm, succeed it when cold.** Before more work on its place goes to it (the
  owner's notes, a walk's faults), `python3 tooling/agent_idle.py <id>`: exit 0, SendMessage to it; exit 3 (idle past
  the hour its stored context lasts), never wake it: start a new `place-drafter` briefed as above plus
  `agent_idle.py handover <id> --out <file>`. A drafter is never succeeded for its context size: it compacts itself at 400k and stays the same agent. Never two agents on one place at once.
- **Split only tool work** into separate lanes (`deliver`): a tool fault the drafter names becomes a tool lane while
  the drafter carries on.
- **A brief never asks for a full gate**: a lane runs the scoped gate its change reaches.
- **Hand the place to the owner's studio first**: as soon as its files are committed it is his to open and edit;
  builds and checks run beside his editing, never before it.
- **Read the final captures yourself** before telling the owner anything; a passing check is not a look.
- **Record your own calls** as "decided by the lead, for the owner to confirm" in `docs/owner-rulings.md`; never
  wait for him.
- **While the owner is away** the lead decides what would otherwise be put to him, as While the owner is away says.
