# The work dashboard

`tooling/projection.py` counts the work every two hours, with no hand input: each card's one column, the done and
fixed lines, this session's tab and last week's. It appends one row to `docs/projection-history.jsonl` and writes the
dashboard page. This page says what it counts and how.

## What is being finished

Everything on issue #118 delivered, and every walk fault of the drafted places seen cured in the game, then the final
steps: one world rebuild, LOD, the SKSE build, the quest build, the full gate, the deploy and one whole walk.

## Scope and done over time

The unit is one piece of work: an item on #118, a fault row in a place ledger (not counting rows ruled not a fault),
or one final step. Pieces are counted, not weighted; the chart shows how much is known, done, and fixed and waiting. Scope at a time is every
piece that existed then, so it climbs when a walk opens new rows. Done is an item marked done (its first done state in
the ledger's git history, or its confirmation time) plus a fault row seen cured in the game. The chart counts only
what agents do and check: the owner's own confirmations are no pieces of work (a step marked `owner` in
tooling/work_pile.json is never an item).

Each thing is one card, counted once: an owner item, a fault row, an ask, a quest, a place's dialogue, a station, a
last step; a card's steps (an ask's landed, deployed and seen; a quest's record, dialogue, game files, update and
walk) are its progress. The board under the chart puts every card in one column, from the ledgers alone:
- Done: seen right in the game (a fault row seen, a card whose every step is done; its line gives the stills or the
  film), or ruled not a fault, or set aside by a void walk. An issue item recorded done in docs/owner-items.jsonl
  closes the `landed` step of its ask card (`ask:iN-K`), never its update or its look in the game, read from that ledger and never copied into docs/work-status.jsonl
  (`projection.item_marks`); a later reopening of a step still opens it. A card written `fault:<slug>` with no F number
  is the ask `ask:fault:<slug>`.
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
history row) in `~/.argonia/scratch/board`. It wakes nobody: the tick clerk publishes the board at each run, from a
folder of its own session (tooling/tick-clerk.md), and the page reads board.json at load and every minute while open,
so only the data moves. The board
says when it was made and what the play machine is doing ("as of 20:51 UTC: MN05 is being walked since 20:55";
"nobody is on the play machine. Next: ..."), and between walks the next walk's cards show as about to be checked.

`python3 tooling/projection.py --gap` prints the Not started cards (reopened first, the last steps last), the cards
being checked now with the walk on the machine (or what is next), and the Doing cards with who has them; the
headline reads "N not started, M being worked on, K waiting for their check in the game, C being checked in the game
now".

A walk whose judgements are void (`kind: void` in
`docs/projection-events.jsonl`, with its still range) gives no evidence: its seen and reopen events and the rows it
opened are left out.

## No time left

No time left, finish or estimate is calculated or shown (owner, #128, 2026-12-15: "Stop calculating time left. Get rid
of the bit at the top of the dashboard with "no finish," etc and the whole "is the estimate coming down as it should"
section."). The history row holds counts only.

## The two tabs

The current session, its start, issue and card prefixes live in `docs/projection-sessions.json` (default: #128). Every count the tick prints and reads is of that session's cards; the history rows carry `session_id` and the session's counts, and two and four hours back read only rows of the same session. `projection.py new-session "<name>"`, run only on the owner's word, freezes the current tab (`docs/projection-session-<id>.json`, shown as a frozen tab) and starts the next at zero.

This session's tab (from `SESSION_START`, issue `SESSION_ISSUE`, its cards those whose id starts with
`SESSION_CARDS`): four tiles (done; fixed and waiting, for the play machine or its check there; being fixed; not
started), the done and fixed-and-waiting lines from the history rows' `session` counts since the session started,
and its cards in those four columns, read live from `board.json`. A card marked a proven shape
(`work_status.py proven <card> --by <block or skill>`) is done once its fix is on the play machine
(`projection.proven_done`; `work_status.py deployed` marks an ask's `seen` step).

Last week's work: the page as it stood on 2026-12-15 (progress chart, every card, the closing steps, the films and
stills), drawn from `docs/projection-last-week.json`, frozen; the next session's start freezes this session the same
way and moves `SESSION_*` on.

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

    tooling/projection_run.sh

which runs `tooling/projection.py` from origin/main as it is, in a detached checkout of its own, so it never waits
on the main tree levelling; in `~/.argonia/scratch/board` (or the folder `--out` names) it writes
`index.html` and the places' stills under `stills/`; publish every file of that folder to the dashboard artifact
(slug in `SLUG`, mode replace; the command prints the call)
and commit `docs/projection-history.jsonl`. `--dry-run` prints the counts and writes nothing.

## Each place's progress: the built place to 90, everything else to 100

The first two charts of the page, each one line a place, time across, per cent up. The first is the built place alone
(buildings outside and inside, furnishing and dressing), with its line at 90. The second is everything else a place needs, from
people and dialogue to the play machine, with its line at 100. A tap on a line, a point or a place's button pins its figures in
a panel under the chart: the place, both figures, each item with its number, its reason and the hour it was given, and what is not
known. Each place's button carries the hour of its newest figure. A count of the files' own (rooms as full as Skyrim's) stands there only
while it is as new as the figure it goes with; stating `furnishing` reads again the rooms that changed. Nothing needs
a hover, and the charts fit a screen 360 pixels wide.

`tooling/place_progress.py` makes both; its head says what is read, the items of each figure, how a figure is worked out and
what "not known" means, and the page says the same in plain words. The places are the rows of
`docs/place-progress/places.json` (a new place is one row at the end; every place under 90 is worked to 90, none is marked
finished by hand), each agent's own figures are `docs/place-progress/<place>.json`, and the history is
`docs/place-progress-history.jsonl`, only ever added to: `collect` adds a row at a tick for each place whose reading is not already
in its last three rows, with its items and both figures. A row from before 2026-12-25 holds one figure of all its items, and both figures are worked out from those items when
it is read. A row with `stated` is one figure for a whole place from a dated note; it has no items, so no chart draws it. The
page reads `place-progress.json` beside `board.json`, again every minute while open.

## Categories and the work pile

Every piece of work carries one category, set in data: `tooling/work_pile.json` names the categories (the filter's
buttons, in order), the category of the fault rows and of the final steps, each owner item's category, and the work
the ledgers do not list (each main quest's steps, the block proof's stations, each place's people's dialogue) as
groups expanded item by item. A new category is a new row there. An owner item the pile breaks down is counted by
its breakdown, not again on its own. A pile item is done when `docs/work-status.jsonl` holds a done row for it
(`tooling/work_status.py`, written by the quest and talk skills as each step finishes), when its station is recorded
in `proven.json`, or when its named path is first committed. The curve and each history row keep counts by
category (`by`, `by_cat`).
