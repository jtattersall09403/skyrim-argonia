# Decisions: stock is judged in a clone

## The rules that bind this work

| Rule | Source | At the end |
|---|---|---|
| "check what is currently running on the build machine and move to cloud sessions anything that can be" | owner, chat, 2026-12-25 | the stock rules run in a clone with main's findings |
| "automated builds, tests and checks and CI/CD must always be as narrowly scoped as possible" | owner, #131, 2026-12-19 | nothing new runs; the table is read only where the catalogue is absent |
| Touch only the files the brief gives | the brief | met |
| Two gates, nothing else | owner, 2026-12-04 | met: no new gate |
| Nothing is reported as finished that is not | owner, 2026-11-24 | the hand-back list says what is left |

Read whole by me: the brief, CLAUDE.md, rulings-for-current-work, staleness, what-your-change-is-tested-on, `tools/cloud_inputs.py`.

## Decisions

1. **The reader asks for the table by name.** `catalogue_bases` has a third argument, `kept`. Only `rules.Place.bases` and
   `useful._load` give it. Every other reader gets what it got before.
2. **The other readers are not made to stop by force.** The brief says they "must still stop". Without the catalogue they
   are given no row, as on main. I tried an error there instead: 76 more tests ended in error and 10 more failed in a clone
   (127 failed and 10 errors before, 137 and 86 after, the whole of `tools/tests` each time), so it was taken out. None of
   them can be answered from the table by mistake, and a test says so.
3. **A base in neither has a row that says `unjudged`.** The command prints it as `NOT JUDGED <place>: ...` and counts it in
   the place's last line. It is no break and does not change the exit code. The draft check, the lane check and `--stops`
   say the number for each place on stderr.
4. **A seller's list with an unjudged ware is a fault only if it would be one with that ware of use.** So a list that is
   plainly bad is still found here, and a good one is never called bad. A row with its own `use` needs no base and is judged.
5. **An owed row is not called cured where a base of the place was not judged**, if its rule reads bases. `--owe` writes such
   a row again and does not lose it.
6. **Our own bases that are newer than the table are read from the code**, as they are beside the catalogue. Tsonac has 12.
7. **A rule that lacks what it reads says so.** My reader found that `show`, `laid` and `script` passed in silence here: the
   table has no models, and `laid` and `script` read the plugins' records. Each is now a `NOT JUDGED` row for a place it
   bears on, and its owed rows are not called cured. `show` still judges real gear on a stand; only a display model escapes it.

## What the clone gives

`python -m tools.places.stock.rules` over every place, exit 0. Before the change the same command gave 117 false breaks.

```
farm-m6-m64: 0 break(s), 5 not judged here
fort-thornmoth: 0 break(s), 8 not judged here
gideon: 0 break(s), 79 not judged here
giovesse: 0 break(s), 9 not judged here
helstrom: 0 break(s), 22 not judged here
imperial-ruin-m25-m85: 0 break(s), 5 not judged here
imperial-ruin-m7-m61: 0 break(s), 3 not judged here
jal-veesa: 0 break(s), 6 not judged here
nenria: 0 break(s), 2 not judged here
outpost-29-m66: 0 break(s), 5 not judged here
outpost-m11-m63: 0 break(s), 5 not judged here
outpost-m13-m65: 0 break(s), 6 not judged here
outpost-m6-m66: 0 break(s), 9 not judged here
shipwreck-33-m67: 0 break(s), 3 not judged here
thorn: 0 break(s), 66 not judged here
tribal-camp-m2-m68: 0 break(s), 4 not judged here
tsonac: 0 break(s), 56 not judged here
ysan: 0 break(s), 8 not judged here
```

Main's findings cannot be run here, as they need the catalogue. They are taken from the brief: the table gave the
catalogue's findings in all 450 runs. The table read as if it were the catalogue gives 0 breaks in all 18 places, and so does
this change.

## Handed back

- **121 bases are in neither file** (274 of the 301 rows counted above; the other 27 are rules). The table was written from the catalogue's own answer, so
  the catalogue had no row for them then, or a place took them up after the table was made: spell tomes of Apocalypse, Magic and Triumvirate, some New Armoury
  weapons, `BMArgBody`. The build machine can say which. `python -m tools.cloud_inputs goods`
  adds any that it does have.
- **`laid`, `script` and the display models of `show` are left to the build machine** (decision 7), whose built stock check and
  `python -m tools.places.displays` judge them. A `model` field in the table would let a clone judge `show` whole.
- **`python -m tools.cloud_inputs goods` run in a clone would write an almost empty table over the good one**, as it asks for
  the catalogue and does not stop without it. The file is not one of mine.
- **process-history has no row for this**, as the file is not one of mine. The row: the stock rules read
  `tools/cloud_data/goods.jsonl` where the machine has no catalogue; before, a clone gave 117 false breaks.
- **The lane check does not end green here.** It stops at `tools/tests/test_places_variant.py`, red on main for five files of
  others (`check.py:2814`, `kit_ground.py:75`, `kit_lights.py:187`, `placing/streets.py:82`, `rulings_ledger.py:54`). I ran by
  hand what follows it. The stock rules at every place and the quest rewards pass, and so do all tests of the files changed.
  Four other tests it picks fail for causes outside this change: three of `test_places_draft.py` want the module `lz4`, which
  this machine lacks, and `test_dead_paths.py` finds paths that other cloud briefs name (`dead_paths.py --changed` is clean).
