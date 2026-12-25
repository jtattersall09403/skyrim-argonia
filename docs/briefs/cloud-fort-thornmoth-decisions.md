# Fort Thornmoth, cloud session: the rules that bind it and what it decided (2026-12-25)

## Rules I am held to

| # | Rule, in the owner's words or the file's | Where it is from | Checked at the end |
|---|---|---|---|
| 1 | "People's routines are sometimes perfectly synchronised (e.g. getting in and out of bed) which is creepy." | `docs/rulings-for-current-work.md` 5, routines-not-synchronised | owed |
| 2 | "they're all just standing around doing nothing": every person has things to do | same, people-active-in-every-place | owed |
| 3 | "The named quest person wasn't in the boatman's lodge when I went ... I wasn't told that I needed to go at a particular time." | same, Q-quest-person-found-at-any-hour | owed |
| 4 | People do not stand on one spot | same, nobody-bunched-or-alike | owed |
| 5 | A place is changed narrowly; every untouched row stays as it is | CLAUDE.md; F-no-whole-redraft | owed |
| 6 | Every data record ends 100% consistent with every other; the cheapest gives way, prose before what is built | A-every-record-consistent; `docs/design/consistency.md` | owed |
| 7 | "never make a claim about Skyrim without measuring" | P-measure-every-skyrim-claim | owed |
| 8 | "most things anybody sells should have a use to the player. The stuff they sell should make sense for them and who they are" | rulings 12, sellers-stock-useful | owed |
| 9 | Each good carries the words of the note that says so | skill `place-stock`, 1.3 | owed |
| 10 | Keep and hold only literally; no thing or place acts; no noun butting on a noun; "but" for a contrast; no "nobody", "someone" or "rather than" in a record | `story/design/owner-bar.md`, `style-core.md` | owed |
| 11 | "90 percent bar doesn't apply to the minor places *authoring* ... The authoring must be perfect." | P-places-to-ninety-percent | owed |
| 12 | Dialogue is written once; the talk files are not touched here | the brief; owner, 2026-12-20 | owed |
| 13 | Decide from the files, write the reason down, carry on | L-agents-decide-from-the-files | owed |
| 14 | Hand over nothing partially finished; what cannot be done is said with why | A-hand-over-nothing-partial | owed |
| 15 | Never commit a game or mod file | CLAUDE.md, Never | owed |
| 16 | Only the files the brief gives; only the checks it asks for; never force-push, never merge | the brief, the order | owed |

## Decisions

### 1. Days

- **Whole hours.** A routine row starts on a whole hour, and a length of part of an hour stops two tools: `people_mesh.py` and
  `questform/scenes.py` both count `range(hours)`. So the ten people are set apart by hours. No two of them get up, lie down or
  start a meal in the same hour.
- **The captain's row is as it was.** A row may carry `days` and `tools/places/people.py` passes it on, but the C# build
  (`tools/ArgoniaPlaces/Build/People.cs`, where a package is made) writes only the hour and the minutes. A day of the week written
  on his row would be lost without a word, so his dinners with the Vicecanons are not in it.
- **Three posts, 24 hours each.** The toll gate, the west gate and the jetty. Where the talk says who has a post, that person has it:
  Gaius-Tee the toll by day, Senka-Vor the toll from seven in the evening, Ulu-Meesh the jetty at night, Ozrik-Jei the west gate in
  the morning. Nothing is said of the other hours, so they are shared out in turns of one to five hours.
- **Pip-Tzar goes to the jetty from nine until two.** He is at the shrine from five to nine and in the yard with his shield, inside
  the west gate, from two to seven. The talk gives him the shrine "in the morning" and the yard "then"; it says nothing of a turn at
  the jetty between them. Every other soldier who is awake in those hours is said by the talk to be at one certain spot.
- **Every stop uses a spot that was already in the file.** No person has more stops than before, so no new form id is needed.
- **Two walks take half an hour.** At two in the afternoon Ozrik-Jei and Pip-Tzar change places between the west gate and the jetty,
  31 and 33 game minutes by the life check's measure. It is a note of that check, not a fault.
- **The `patrol` rows are as they were.** No routine has a patrol stop, so the build does not read them.

### 2. Goods

- **Trades: salvage.** The leftover Legion steel of the fort's own economy note. The good "ironwork" is bog iron forged by one of our
  smiths, so it is not what the quartermaster's trade rests on.
- **Needs: saltrice, and timber and stone.** The fort's own economy note says nothing of what it needs. Two neighbours' economy notes do:
  the fort sends rice to Marshgate Watch and grows none, and Cutbank Camp sends it boards. Each row carries that note's words and cites it.
- **Makes: no row.** No note says that the fort makes a thing to sell. Moon sugar has no row either: it is not one of the 18 goods.
- **`stock.rules` reads 1 here, before the change and after it, and it is this machine's fault.** The break is the rule `useful`,
  which looks up each item's type in the catalogue of the game's files. There are none here, so almost every seller of Thorn, Gideon
  and Helstrom reads as useless too. The other rules read 0, and the rows that `useful` reads were not changed.
