---
name: rulings-ledger
description: The owner's rulings a stretch of work is held to - the scout that reads every ruling source in full and writes the list for the work, what a brief passes on (his exact words whole, and the sections), and the ledger each planner and deliverer writes from it, reads again after every compaction and settles row by row before landing. Use when a stretch of work starts, when a brief is written or received, when the owner gives a ruling, after a compaction, and before a landing or a hand-over.
---

# The rulings the work is held to

This skill owns how the owner's rulings reach the agent whose work they bear on, and stay in front of it to the end.
`place-system`, `quest-system`, the tick and the lead's guidance pass here for it. It relies on `CLAUDE.md` for
where a new ruling is recorded; what a place's own rows are and how a check reads them is `place-system`'s
(The order of work).

Two readers, two jobs:

| | Reads | When | Gives |
|---|---|---|---|
| `rulings-scout` (Sonnet) | every ruling source in full, every line | a stretch of work starts, or moves on to what the list does not cover | the list, `docs/rulings-for-current-work.md`: everything that bears on the work, by kind of agent |
| `rulings-reader` (Haiku) | the rulings index | before one order or one change to how work is done | at most six rulings that order must heed |

## The list, once a stretch of work

1. The lead starts one `rulings-scout` with what the work is, each place, kit or quest in it, and the kinds of agent
   doing it. It writes `docs/rulings-for-current-work.md`: a section for each kind of agent ("Every agent" first), a
   row a ruling with his exact words, its source and what it holds the agent to, then "Likely being broken now" and
   "Read in full", the lines read of each source.
2. `python3 tooling/rulings_ledger.py form` says ok. The lead reads "Likely being broken now" whole and sends each row
   to the agent that owns that work.
3. A ruling he gives afterwards is added to its sections the hour he gives it, by whoever records it, and sent to the
   agents that hold those sections. A ruling a later one replaces is taken out.

## The brief

1. **His words go with the order.** Work that comes from something he wrote or said is sent with it whole: every comment and
   message on the subject, copied entire with its date into one file (`~/.argonia/state/<subject>-owner-words.md`), whose path
   opens the brief. A summary, a list of items or a quotation cut short never stands in for it. An agent that passes part
   of the work on passes the same file. Where the brief and his words differ, his words are the order.
2. **The sections of the list** that are the agent's are given by their headings. The brief does not retell them: the
   agent takes them word for word.
3. **Both ends read the work against his words.** The agent reads the file before its first change and again before it hands
   over, sentence by sentence, looking in the finished thing itself for what each asks; a sentence not met is work still to
   do. The lead does the same, once, with what landed before calling it done (`tooling/lead-guidance.md`, When it returns).
4. **The bar goes with the order**: what the bar is, how it is measured, and the order to iterate until it is met and to return
   only then (`tooling/lead-guidance.md`, The bar).

## The ledger, one for each agent

It is the section "Rulings I am held to" of the agent's own state file, `~/.argonia/state/<lane>.md`, the lane being
its worktree's name (a kit session's, `work/rulings-ledger.md` in its checkout, which is never committed; the lead's,
`~/.argonia/state/lead-rulings.md`). A place's committed STATE.md stays short and does not hold it.

1. **At the start**, before the first change:
   `python3 tooling/rulings_ledger.py take ~/.argonia/state/<lane>.md "<section>" "<section>"` copies the rows, his
   words as the list has them; "Every agent" comes with every take. A brief that names no section: read the list's
   headings and take each that fits the work. Read the ledger whole.
2. **As the work goes**, each row's `status` line says `met: <how it was checked>` or `short: <what is being
   changed>`. A row with nothing in this work to touch it is `met: nothing here touches it`. `owed` means nobody has
   looked.
3. **After every compaction**, before going on, read the ledger whole; `python3 tooling/rulings_ledger.py find <lane>`
   gives its path. A summary of a ruling is not the ruling.
4. **When he gives a new ruling**, take again (the statuses written stay) and settle the new rows.
5. **Before every landing and every hand-over**, take again, read each row against the work as it is, and run
   `python3 tooling/rulings_ledger.py check ~/.argonia/state/<lane>.md`: it says ok when every row has a status and
   his words are as the list has them. A row still `short` at a hand-over is said in the hand-back.

`make land` prints a warning for a lane that changes a place and has no ledger, or has rows with no status; it stops
nothing. The tick prints the same for every worktree.
