# How long is left: the projection and its calibration

`tooling/projection.py` measures how long the #118 delivery has taken and how long it has left, every two hours, with
no hand input. It appends one row to `docs/projection-history.jsonl` and writes the dashboard page. This page says what
it computes, why, and what would make it wrong.

## What is being finished

Everything on issue #118 delivered, and every walk fault of the drafted places seen cured in the game, then the final
steps: one world rebuild, LOD, the SKSE build, the quest build, the full gate, the deploy and one whole walk.

## Scope and done over time

The unit is one piece of work: an item on #118, a fault row in a place ledger (not counting rows ruled not a fault),
or one final step. Pieces are counted, not weighted, because only fault rows have a measured cost each; the hours come
from the estimate below, and the chart shows only how much is known and how much is done. Scope at a time is every
piece that existed then, so it climbs when a walk opens new rows. Done is an item marked done (its first done state in
the ledger's git history, or its confirmation time) plus a fault row seen cured in the game. The chart counts only
what agents do and check: the owner's own confirmations are no pieces of work (a step marked `owner` in
tooling/work_pile.json is never an item).

Each thing is one card, counted once: an owner item, a fault row, an ask, a quest, a place's dialogue, a station, a
last step; a card's steps (an ask's landed, deployed and seen; a quest's record, dialogue, game files, update and
walk) are its progress. The board under the chart puts every card in one column, from the ledgers alone:
- Done: seen right in the game (a fault row seen, a card whose every step is done; its line gives the stills or the
  film), or ruled not a fault, or set aside by a void walk.
- Queued for its check in the game: its fix is made and in the shared copy, and only the look is left: a fault row
  cured; a card whose open steps are all marked `check` in tooling/work_pile.json (a quest's walk, a place's
  dialogue seen, an ask's steps after `landed`) with no fault row it names in `faults` open or reopened; an owner
  item whose fault rows are all cured or seen, or, with no rows, whose fix is recorded (its commit). The chart's
  "waiting for their check" line counts the same cards.
- Doing: an agent has it now: a `start` mark (`python3 tooling/work_status.py start <card> --by "<who>"`, for an ask,
  quest, owner item `item:118.31`, fault row `fault:<place>:<Fid>` or step) newer than the card's last change. A fix
  recorded or a reopening after the mark spends it.
- Being worked on also holds a card the walk judged not right (a reopening, or an open fault row of its walk) until a fix made after that verdict is in the shared copy.
- Being checked in the game: a queued card whose fix is in the game files the play machine holds (a fault row by its
  cure's commit, an owner item by its fix's commit, a pile card by its `deployed` step; the machine's commit is the
  update's own record ~/.argonia/state/play-machine.json, else the game files its latest still was stamped with, else
  places-deploys.jsonl; a pile card only by an update after its newest fix). These are the session's one list
  (`python3 -m tools.ingame.walklist`): "being looked at in the game now" while the session's film records, else
  "about to be checked". A card leaves when marked seen or reopened. A queued card whose fix is not on the machine
  waits for the next full update.
- Not started: everything else. A card whose fix did not hold carries a "reopened" mark and sits here until an agent
  takes it again.

The board keeps itself current between projections. Every event that moves a card or the play machine (walkfilm
start, mark and stop; every fault ledger write; every work-status mark; the
play machine's update starting and ending) calls `tooling/board_refresh.py poke`, which returns at once; one detached
runner, once the marks have stopped for ten seconds, makes the board's data again by origin/main's own code from
origin/main's ledgers (`projection.py --board-only`: board.json and its one-file publish list pp-board.json, no
history row) in the folder named in ~/.argonia/state/board-publish-dir (else ~/.argonia/projection) and, when the
board changed, wakes the lead ("job board: board changed: republish board.json ... made from origin/main at <commit>",
with "stale by N commit(s)" when the main tree holds marks not yet on origin); a burst makes one wake a minute. On that wake the lead publishes the one file
(`mcp__claude-artifacts__publish_files` with the slug, base_version from get_artifact, mode patch, the files in
pp-board.json); the page reads board.json at load and every minute while open, so only the data moves. The board
says when it was made and what the play machine is doing ("as of 20:51 UTC: MN05 is being walked since 20:55";
"nobody is on the play machine. Next: ..."), and between walks the next walk's cards show as about to be checked.

`python3 tooling/projection.py --gap` prints the Not started cards (reopened first, the last steps last), the cards
being checked now with the walk on the machine (or what is next), and the Doing cards with who has them; the
headline reads "N not started, M being worked on, K waiting for their check in the game, C being checked in the game
now".

A walk whose judgements are void (`kind: void` in
`docs/projection-events.jsonl`, with its still range) gives no evidence: its seen and reopen events and the rows it
opened are left out.

## The bottom-up estimate (B)

As of any time t, using only data that existed at t:

- m, hours per fault: the place agents' working time (place-tool commands, plus gaps under 15 minutes) from each place's
  first ledger row to t, over the cures made. The 25th and 75th percentiles across places give the range.
- r, the share of cures that come back at the retake: Beta(reopened + 2, held + 2), its mean and 5th and 95th
  percentiles. The prior Beta(2, 2) has its mean of 0.5 in the middle of the first measured shares (0.32 to 0.75).
- Each place loops: fix the open rows (rows x m), land it, deploy its bench, retake one still per row, then expect
  r x (rows checked) back; stop when under one row is expected. Landing and bench are median green job times; the
  still cost is the median seconds per still of the walk sessions. The place chains are dealt to as many places at once as
  the machine's memory holds side by side: total memory less the heavy admission's reserve, over the measured peak of
  a place build (`python3 -m tools.places.heavy_lock status`), never a fixed count.
- Items: the items not done, divided by the rate at which items have been done since the start.
- Tail: rebuild + max(LOD + SKSE, gate + quest build) + deploy + the whole walk. Each step is its longest run to green
  with red tries counted; LOD from docs/phases/nw-02 (5,208 s); a step with no timed run counts as the longest step.

B = max(place loop, items) + tail. B leaves out brand-new faults found at each walk, so it runs short. That is what
the next part corrects.

## The calibration (what the headline shows)

Each past estimate i, made at t_i with remaining E_i, projects a finish F_i = t_i + E_i. The sequence has one point
per two-hour slot of a grid anchored at the start, never at now: the estimate really made in that slot if there is
one, else a backcast of B at the slot's grid time (weight one half). A run between grid points therefore reuses the
same fit and moves only with B; the items' pace is likewise taken over whole slots. Fit

    F_i = a + k (t_i - now) + noise

by weighted least squares with a normal prior on k. An honest estimator has k = 0 (the finish stays put); a stuck one,
saying the same hours left every time, has k = 1; a slipping one has k > 1. The burn ratio b = 1 - k is how many hours
the estimate of time left comes down per hour that passes. If the drift continues, the finish T solves T = F(T), so

    remaining = E_now / (1 - k)

The prior on k is N(0.33, 1.0²): the reference class of project forecasts (the planning fallacy: Buehler, Griffin and
Ross 1994; Flyvbjerg 2006) finishes in about one and a half times the forecast, and 1 - 1/1.5 = 0.33. It is weak on
purpose: with one estimate the prior rules, but a few hours of estimates outweigh it, so a record whose estimate rises
is read as rising, never pulled back to "slipping". The headline range draws 20,000 pairs
of k from its posterior and E_now from a log-normal fitted to B's low and high (as its 5% and 95%), and reports the 5th,
25th, 50th, 75th and 95th percentiles of E/(1 - k); draws with k at 0.95 or above have no finite end and are reported
as that chance. Confidence in words: high when b is 0.75 or more, medium from 0.4, low below. When k is 1 or more
there is no finish at the rate so far: the headline says so in those words ("work is being found faster than it is
done") with the chance of no end, and shows no finish date.

The estimates chart is labelled from its dots alone, never from the fit: the change from the first estimate made or
worked out later to the last, against the hours between them ("The estimate has risen 16 h in 15.5 h; on track it
would have fallen 15.5 h"). Each step from one estimate to the next is split into three parts that add up to its
change: the hours that passed (an honest estimate falls by them), new work found (the pieces of work added since,
owner items and fault rows by how they arose, each costed at the earlier estimate's hours per piece left) and slip
(the rest: the same work costing more than it was estimated to). The chart draws the new work and the slip of each
step as bars, and a line under it totals them; each history row records the pieces of work it saw (`units`).

The tests (`tooling/tests/test_projection.py`) check that an honest sequence keeps its estimate with high confidence,
that a stuck one gets low confidence and a large chance of no end, that a slipping one is worse than a stuck one, and
that a sequence coming down at half the rate about doubles the estimate, that a rising record of ten estimates has no
finish whatever the prior says, that the chart's words agree in sign and size with its first and last dot, and that the
three parts of a step add up to its change.

## How the progress chart draws it

The progress chart shows the stretch as what it is: work found while work is finished. With L = known minus done
(pieces left now), B the bottom-up hours and T the calibrated hours left, the done line runs forward at d = L / B
pieces an hour (the pace B assumes), and the known line rises at g = d - L / T pieces an hour. The two meet after T
hours, at the calibrated finish; with g = 0 they would meet after B hours, which the chart marks as "if no new work
turned up". Since T = B / (1 - k), g = k x d: work is found at k times the finishing pace.

## What would make it wrong

- A change of method: when the work changes (place agents seeing each cure in the game, a void walk), past drift
  says less about the future. The fit weights all points alike in time, so it is slow to forget; the events file marks
  such changes on the page.
- A straight-line drift: if the faults per walk start falling, k falls and the estimate comes down faster than the
  fit expects; if they grow, the reverse.
- Working time from the time logs counts place-tool commands only, so m is short of an agent's whole time; the drift
  fit absorbs a steady bias of this kind, but not one that changes.
- Items are counted by their past pace and run beside the places, so an item that waits on the owner, or that is the
  same work as a fault row, distorts that chain.
- Steps never timed (the SKSE build, the quest build) count as the longest timed final step until a run is recorded.

## Recent stills

Under the charts, one section per drafted place: its view from the air, then its latest bad stills and latest good
stills from the game (side by side on a wide screen when it has both), each with a caption, enlarged on a tap.
`tools/newworld/stills.py build` picks and writes them; the same pick pins them on the Atlas's place maps.

- Only stills somebody judged. Bad: a walk-ledger row (`newworld/places/<place>/walk-faults.jsonl`) that is open or
  reopened, shown by the still of its last event that has one. Good: a row seen fixed from its spot in the game, on a
  proven walk (a `walks.jsonl` record with the plugin and tree hashes), shown by the still of that sighting, and only
  if no open fault shows in it: an open row that names the same still, or was seen from a stand within 15 m facing
  within 45 degrees, puts it under still to fix with that row's words. Up to three of each, newest first; a still
  showing several rows is shown once. A good still's caption is short: "Fixed, no longer seen here:" and the first
  clause of the fault, in at most fourteen words.
- The caption is the row's text in plain words (still numbers, tile names and the inspector's tag taken out), whether
  it is still to fix or fixed, the day and "in the game".
- Every still is from the game; none is from the studio. The view from the air is taken by `tools/ingame/hand.sh
  aerial <place>... [--from side]` (tools/ingame/aerial.py). With collision off, the player hangs 35 degrees up from the place's buildings, on the side its main way in faces, no
  more than 5,000 units across and 3,500 over the roofs (the game loads full detail only round the player), faced at the
  buildings' median; a place too wide for one frame is taken in two or three parts. It is taken in
  first person at midday, in the region's fair weather (by form id), with the HUD hidden, once the cells have settled.
  The still is then read cold by a `reader` agent (the place whole as the main subject, readable, nothing broken).
  Only then does `stills.py approve <place> [--fault "<a real fault of the place it shows>"] --note "<what the reader
  said>"` record it in `newworld/stills/aerials.json` with its sha256 and `kind: in game`. An image that no longer
  matches its
  hash is not shown, and a place with none says "no still yet". A view whose only objection is a real fault of the place is kept,
  its caption saying the fault plainly, and the fault goes to the place's agent. On the phone each place folds to one
  row (its name, the view from the air small, how many to fix and seen fixed), opened by a tap.
- Images are web size (at most 1280 px wide, jpg under 200 KB), read from `~/.argonia/state/ingame-check` and
  `~/.argonia/state/stills/aerial`, written beside the page under `stills/`, and published only as files of the two
  private artifacts; never committed (decision 0003). Only `aerials.json` is committed.

## Running it

    tooling/projection_run.sh --out ~/.argonia/projection

which runs `tooling/projection.py` from origin/main as it is, in a detached checkout of its own, so it never waits
on the main tree levelling; with `--out` a folder the session may attach files from (its scratchpad), it writes
`index.html` and the places' stills under `stills/`; publish every file of that folder to the dashboard artifact
(slug in `SLUG`, mode replace; the command prints the call)
and commit `docs/projection-history.jsonl`. `--dry-run` prints the estimate and writes nothing.

## Categories and the work pile

Every piece of work carries one category, set in data: `tooling/work_pile.json` names the categories (the filter's
buttons, in order), the category of the fault rows and of the final steps, each owner item's category, and the work
the ledgers do not list (each main quest's steps, the block proof's stations, each place's people's dialogue) as
groups expanded item by item. A new category is a new row there. An owner item the pile breaks down is counted by
its breakdown, not again on its own. A pile item is done when `docs/work-status.jsonl` holds a done row for it
(`tooling/work_status.py`, written by the quest and talk skills as each step finishes), when its station is recorded
in `proven.json`, or when its named path is first committed. Its hours come from its `like` kind, measured as the pile's
`kinds` say: the kind's own finished items (work-status `start` to `done`) first, then job records, finished agent
runs by type and description (their transcripts' first and last timestamps), place time-log passes, and walks read
from the stills; the median of all, times the item's scale (a place's people written in batches of at most 20
writers). Under three samples it is marked thin (n=...). A kind with no like work is "not yet estimated", listed by
name and counted apart with no hours. The page shows each kind's sample: n, median and where from. The curve and each
history row keep totals by category (`by`, `by_cat`); rows made before them count only under "all". The page's
filter (`#cat=<id>`) redraws the burn-up, the tiles and the tables for one category, its finish stretched by the
same slip as the whole.
