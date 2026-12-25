# Fort Thornmoth, cloud session: the rules that bind it and what it decided (2026-12-25)

## Rules I am held to

| # | Rule, in the owner's words or the file's | Where it is from | Checked at the end |
|---|---|---|---|
| 1 | "People's routines are sometimes perfectly synchronised (e.g. getting in and out of bed) which is creepy." | `docs/rulings-for-current-work.md` 5, routines-not-synchronised | met: ten different hours for getting up, ten for lying down, 14 for the 14 meals |
| 2 | "they're all just standing around doing nothing": every person has things to do | same, people-active-in-every-place | met in the routines: work, a post, drill, a shrine, a bench. Idle markers are the lead's |
| 3 | "The named quest person wasn't in the boatman's lodge when I went ... I wasn't told that I needed to go at a particular time." | same, Q-quest-person-found-at-any-hour | met as far as this work reaches: no quest sends a player to any of the ten yet |
| 4 | People do not stand on one spot | same, nobody-bunched-or-alike | met: one person a post in every hour; R41 of the life check 0 |
| 5 | A place is changed narrowly; every untouched row stays as it is | CLAUDE.md; F-no-whole-redraft | met: only `routine` changed in nine rows of `people.jsonl`; the captain's row is identical |
| 6 | Every data record ends 100% consistent with every other; the cheapest gives way, prose before what is built | A-every-record-consistent; `docs/design/consistency.md` | met in the files given; what is left is in the hand-back |
| 7 | "never make a claim about Skyrim without measuring" | P-measure-every-skyrim-claim | met: the engine is not spoken of; what the build writes was read in its code |
| 8 | "most things anybody sells should have a use to the player. The stuff they sell should make sense for them and who they are" | rulings 12, sellers-stock-useful | short here: the rule cannot be judged without the catalogue; the list was not changed |
| 9 | Each good carries the words of the note that says so | skill `place-stock`, 1.3 | met |
| 10 | Keep and hold only literally; no thing or place acts; no noun butting on a noun; "but" for a contrast; no "nobody", "someone" or "rather than" in a record | `story/design/owner-bar.md`, `style-core.md` | met: prose_lint 0 hard hits, and a fresh reader's hits cured |
| 11 | "90 percent bar doesn't apply to the minor places *authoring* ... The authoring must be perfect." | P-places-to-ninety-percent | met in the text given; what is left is in the hand-back |
| 12 | Dialogue is written once; the talk files are not touched here | the brief; owner, 2026-12-20 | met: no talk file changed |
| 13 | Decide from the files, write the reason down, carry on | L-agents-decide-from-the-files | met |
| 14 | Hand over nothing partially finished; what cannot be done is said with why | A-hand-over-nothing-partial | met: the hand-back below |
| 15 | Never commit a game or mod file | CLAUDE.md, Never | met: text only |
| 16 | Only the files the brief gives; only the checks it asks for; never force-push, never merge | the brief, the order | met |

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
  the garrison sends rice to Marshgate Watch, and Cutbank Camp sends it boards. Each row carries that note's words and cites it.
- **Makes: no row.** No note says that the fort makes a thing to sell. Moon sugar has no row either: it is not one of the 18 goods.
- **`stock.rules` reads 1 here, before the change and after it, and it is this machine's fault.** The break is the rule `useful`,
  which looks up each item's type in the catalogue of the game's files. There are none here, so almost every seller of Thorn, Gideon
  and Helstrom reads as useless too. The other rules read 0, and the rows that `useful` reads were not changed.

### 3. Records

- **A sentence that was already true stays word for word.** The notes say that the court has a shrine, a grindstone and an armour
  workbench and that "a dozen at most" man the fort. Both are true of ten people and of the shelter in the yard. The promise list
  quotes these notes by their words, and it is not mine to change. The two gives now say where the grindstone and the workbench
  stand (a give may be reworded without a promise going stale), and the ten people are the record's `demographics`.
- **What was false and is changed.** The kits (it is a kit of its own, not the Imperial frontier's fort set). The towers (four unlike
  ones). Ducks in the yard at the arrival (the only ones stand in a cell). A toll at both gates (it is taken on Thorn's side).
  Ozrik-Jei's toll (on salt, not on saltrice).
- **The programme.** The road, the toll, the jetty and the services are met. The garrison is "part", for the captain's evenings.
  The grindstone in the arms store is a second one, so it no longer stands for the one in the yard. The guest's bed is for a guest whom
  the captain trusts, as the record and his talk say. The captain's errand is the word that he wants taken to Thorn; no paper
  in his rooms tells who signs for moon sugar.
- **`made.outline` is unchanged.** It draws two equal pairs of towers. By the kit's bounds the eastern pair stands 20 to 21 m above the
  court and the western pair 14 to 16 m. The tool that judges an outline against the finished place needs its mesh.

### 4. Ties

| Tie | Who shows it at the fort | Gap |
|---|---|---|
| `fort-thornmoth.captain-dines` | The captain and Dulvas Raviel say it | **Nobody shows it**: the captain is never away in the evening |
| `fort-thornmoth.toll-gate` | Gaius-Tee and Senka-Vor at the toll; the captain and Heshka speak of the share | none |
| `fort-thornmoth.word-past-gate` | The captain asks; Ulu-Meesh tells of it | Who receives the word in Thorn is still open in the tie |
| `outpost-23-m64.thornway-guards-from-fort` | Marcella Neeth served her season there and speaks of the next list | The flour that the fort sends is not spoken of |
| `outpost-29-m66.wardens-rotate-from-fort-thornmoth` | Pip-Tzar goes there next week | The tie's `people` is empty; it could carry his id |
| `thorn.thorn-ring-thornmoth-gate` | Senka-Vor lets the covered cart through; the night cart stands at the toll | Its `people` has only the Thorn smuggler; it could carry her id |

Two ties speak of the fort's business without having it as an end. `logging-camp-25-m63.timber-and-crew-to-thorn` says that the
garrison gets boards, and none of the ten speaks of it. `mine-28-m65.salt-blocks-to-thorn` is the salt on which Ozrik-Jei takes
the toll, and it does not mention the fort.

## Hand-back

1. **The captain's evenings away.** `People.cs` has to write a package's day of the week from `days`, and the life check's `clock_faults`
   has to allow two stops in one hour when one of them has a day. Both are in `tools/`.
2. **Tables to make again.** `python3 -m tools.newworld.refresh` for the record and the goods, then `place_designs` for the kit
   register: `kits.jsonl` still lists the fort under the Imperial frontier and the Imperial workings, and calls its own kit "planned".
3. **`place.json`** still says "on one plan with Thorn" (`kit.why`) and gives Thorn's branches as its source (`draft.plan.source`).
4. **Talk that the built fort does not bear out** (talk is not rewritten here):
   - Dulvas Raviel sends the player to the north side, by the barracks, for the grindstone and the workbench, and says that the shrine is
     next to them. They stand on the south side, between the armoury and the jail. The shrine is on the north wall.
   - Heshka takes her ducks into the yard in the evening. No duck is placed there.
   - Ozrik-Jei says that he rides to Coldbrine and eats there. His day has no stop at Coldbrine, and had none before.
5. **The guest's bed** has no owner, so nothing stops a player from using it before the captain trusts them.
6. **Pip-Tzar at the jetty from nine to two** (Days, above) is the one stop that a player could find at odds with the talk.
7. **`stock.rules`** has to be run where the catalogue is; the brief's 0 could not be shown here.
