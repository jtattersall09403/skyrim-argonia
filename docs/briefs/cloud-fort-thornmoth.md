# Fort Thornmoth: what a cloud session does (2026-12-25)

Start from branch `fort-thornmoth` on origin (NOT origin/main: the rebuilt fort is not on main yet). Push `cloud/fort-thornmoth`.
Already done on that branch, never again: the ten people, their dress, talk and beds; the law (`draft jail`: cell, both chests,
release, guard and crime factions); the seller's list; every chest and barrel's contents (`stock.rules` 0); the store's key and its spare.
So main's figures (routines 33, stock 60, law 75) are behind the branch.

Read first: CLAUDE.md; the fort's place.json, people.jsonl, promises.jsonl, STATE.md; `newworld/sources/people/fort-thornmoth.json`;
`docs/rulings-for-current-work.md` (people, stock); `story/design/owner-bar.md` (Writing).

## Items
1. **Days** (skill `place-npcs`, the day). Files: `newworld/places/fort-thornmoth/people.jsonl` (only `routine`, `patrol`).
   - No two people get up, eat or lie down at the same minute, as far as the routine row can say it ("sometimes perfectly
     synchronised ... which is creepy"); both gates and the jetty are manned day and night by somebody, as the talk says who.
   - The captain is away some evenings to dine with Thorn's Vicecanons (tie `fort-thornmoth.captain-dines`), if the routine row
     can say a day of the week; if it cannot, say so in the hand-back and leave his row.
   - Each day agrees with that person's talk (`newworld/story/talk/fort-thornmoth/*.tsv`: hours, where they stand). The talk is not rewritten.
   - Kaz-Deeh's work spot by the store's street door, and every `pos`, `bed`, `work` and `id`, stay as they are.
   Check there: `python3 -m tools.places identities check fort-thornmoth`; the JSON parses. Done: a table of the 24 hours
   by person with no post empty, in the commit message. `draft check --only people,life` is mine to run.
2. **Goods** (skill `place-stock`, step 1.3). File: `newworld/sources/stock/places/fort-thornmoth.json`, the `goods` list only
   (what the fort makes, trades and needs, each with the words of its economy note). Check: `python3 -m tools.places.stock.rules fort-thornmoth` = 0.
3. **Records** (skill `place-research`, `docs/design/consistency.md`). Files: the fort's own record in `newworld/sources/research/places/northeast.json`
   and its row in `newworld/sources/programmes/thorn.json` (`fort-*` needs and the four `Moth*` rooms): make them say what is built
   (armour workbench and grindstone in the smith's shelter in the yard, a shrine in the yard, ten people). `newworld/places/fort-thornmoth/design.md`
   still says "on one plan with Thorn": the fort is a kit of its own. Check: the record form's check and the writing lint. Done: every sentence true of the branch.
4. **Ties**: read each tie row of the fort in `newworld/sources/ties/ties.jsonl` against its people and talk; list any with nobody at the fort who shows it. A list, no new quest.

## Never touch (mine meanwhile)
Everything under `newworld/places/fort-thornmoth/` but the two files named above; `newworld/places/thorn/`; `tools/`; `.claude/`; talk files; formids.

## My queue
One whole draft check before the landing (the ground of 948 points changed under the whole place, so rows-only would not judge it). No other whole check.
Idle markers (0 of 2) need the game's files: mine.
