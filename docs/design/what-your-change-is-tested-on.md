# What your change will be tested on

Read this before you start a change, and design the change to pass these tests the first time. Every test here also
runs after your change reaches main, when the game files are made; a test that goes red there holds back the game
files for everyone, so run it yourself first. The test of every place check below is named in bold; the list is
checked against the checks themselves (tools/tests/test_what_your_change_is_tested_on.py), so it cannot fall behind.

## Every change

- The tests beside what you changed run twice: in `make land` and in the shared test, whose env holds
  `READY_IN_TREE=1`. They are a module's own tests (test_<name>.py, or a test that imports it), and for a tooling
  module or a script (.sh, .ps1) every test that names its file. A test whose outcome reads an env variable sets or
  removes it itself (`monkeypatch.delenv`); run them first as the shared test does:
  `READY_IN_TREE=1 ~/.argonia/venv/bin/python -m pytest -q <your test files>`.

- A path named in a comment, a docstring or a doc is in the tree: `python3 tooling/dead_paths.py --changed` (a second)
  before the commit. A file of the kit repository, or a folder another branch or a tool makes, gets its line in
  `tooling/dead_paths_allow.txt` in the commit that first names it.

- A line of a script (.ps1, .psc, .sh) that a test reads as text is found before the line is moved or reworded:
  `grep -rln <the file's name> tools/tests tooling/tests`, and those tests run in the same commit.

- Any script of yours that may hold over about 1 GB (a scratch audit over several places, a loop of builds) runs
  inside the machine's memory admission: `HEAVY_NEED_MB=<what its first run is expected to hold> ~/.argonia/bin/heavy
  <command>` (once measured, its own peaks are its charge). When
  the processors are full, a picture or a measuring run waits for the lanes the lead has put first (`python3
  ~/.argonia/lib/heavy_lock/heavy_lock.py first` lists them), ten minutes at most.
  Outside it, it can push the whole machine into swap.

- Two keys of one place on one form id (two lanes adding pieces to one place side by side) make the plugin's write fail
  on main. `make land` fails such a place (`python -m tools.places.formids clashes <place>` shows it), and `land.sh`
  gives a lane's new keys ids main has not taken after its rebase; `formids renumber <place> <the later key>` cures one.

- One landing command at a time in a worktree: `make land` and `tooling/land.sh` hold one lock, and a second one there is
  refused at once, saying which is at work. No `git rebase`, commit or checkout of yours runs in the worktree while either
  does: `make land` commits and stamps nothing once HEAD moved under it, and says which files to put back.
- Commit every file a check reads before `make land`: it refuses a changed one that is not committed in its first second,
  by its name. A place's stated figures, its time log and its notes (`UNREAD` in `tooling/land_gate.py`) are read by no
  check: changed, committed or not, they void neither the green stamp nor the place's kept whole draft check.

- What `make land`'s own steps write from your files (form ids, the time log, place files put in canonical order, the
  world tables, the story digest, the block-shape tally) it commits by path itself, the blackout trial on or off; it
  never refuses for its own rewrite. A main-tree commit is told which made files go in with their sources. Write place
  rows through `tools.places.hands.write_rows` so nothing needs reordering.

- The deploy check collects both test folders in one run, so no two test files share a name:
  `~/.argonia/venv/bin/python -m pytest -q tooling/tests/test_dead_paths.py`.

- A tool change that moves a step's output bumps that step's row in `tools/output_versions.json` in the same commit:
  `~/.argonia/venv/bin/python -m tools.output_versions --since-deploy` lists what is still owed.

- A place's name that changes is changed in every file that says it, its map marker's `Name` among them, and gets its row in
  `story/design/retired-names.json`: `~/.argonia/venv/bin/python -m tools.newworld.consistency --family names`.

- A place made from kits has no allocated source, and one the owner has made from a source has its row
  (`JUDGED` in `tools/places/sources_match.py`, then `python -m tools.places sources-match --pin <place>`):
  `~/.argonia/venv/bin/python -m tools.newworld.consistency --family source`.

- Every place's promise list must still agree with what the quests, stations and places say. `make land` runs it on
  every change (about 4 seconds), whatever kind of file you touched.

- Every ledger holds one row a key and no conflict marker (the red lessons, the work pile, the owner's items and asks,
  the rulings, each place's owed lists, time log, walk faults and form ids). `make land` runs it on every change in
  under a second: `python3 tooling/ledgers.py check`. A rebase merges them by row (`tooling/git_merge_setup.sh`
  registers how, and `make land` runs it); where one still stops on a ledger, `python3 tooling/ledgers.py single
  <file>`, never both sides' lines kept.

- The owner plays one character on through the updates, and his save finds our records by form id: in every form-id
  ledger (the places', the quests', the scenes', the world's, the markers', Argonia.esp's) a key main holds never
  moves, goes or gives its id to another key. `make land` runs `python -m tools.savecarry.compat --base origin/main`
  (1 s) on every ledger change; a rename that keeps its id passes; a record taken out on purpose keeps its id dead by a
  row in `tools/savecarry/gone.jsonl`. Never renumber a landed key.

- A lane that changes a place has its ledger of the owner's rulings, the section "Rulings I am held to" of
  `~/.argonia/state/<lane>.md` (skill `rulings-ledger`). `make land` prints a warning when it is not there or has rows with
  no status, and stops nothing; `python3 tooling/rulings_ledger.py check <ledger>` says the same first.

- A change to `docs/rulings-for-current-work.md` has the form its readers and the ledgers take it by: `python3
  tooling/rulings_ledger.py form` (every row his words, its source and what it holds the agent to; each heading's count),
  read by `tooling/tests/test_rulings_ledger.py`.

## A place's people, work stops, walks or outdoor pieces

The lane check judges the rows your branch changed: `tooling/check_my_place.sh <place>` (the same command `make land`
runs, `python -m tools.places.lanecheck`). It takes every row changed since your branch left main, runs the draft
check's rules those rows reach (seat, lights, signs, ways, doors of the changed rooms, rooms (every thing of
ours in a changed room on a real surface and cut into nothing, by its triangles; cured by the room's `settle`), life, glaze,
promises, serves, stock (below), blocks (a kit city's street blocks as its pieces now stand and are modelled; cured by its last intake step,
`python -m tools.kits.economy.blocks <the kit's places> --write`)) and prints each finding of your branch as `FAIL`; a finding main already has is printed apart as main's
and never blocks. Run it after each hand change, not once at the end: a fault is cheapest the minute it is made.
Helstrom with a change to its outdoor pieces: measured below. `make land` also asks that what the files say is what is built: `python -m tools.places built check`
(seconds, every place, under the blackout trial too) fails on a place file changed with no edit made of it and on a built part altered with no edit; the cure is
the command it prints (`built edit <place> <part> ... --why "..."`, skill `place-change`, Making the change into what is built). The place's game files
and every built check (footing, streets, navmesh, people on the walking mesh) run after landing in the shared test,
and a red there comes back to you as a card. To see them first, `tooling/job_guard.sh run <name> --
tooling/check_my_place.sh <place> --whole` (minutes; never a condition of landing).

The after-each-change command is the place agent's own look at its work, not a gate: run it whether or not the blackout trial is on. The trial's terms cover the gates and the shared test, and under it `make land` skips this step (measured on Helstrom's seven states of 2026-12-19: 16 to 35 s, 0.9 GB). It runs inside the machine's memory admission, each place charged its own measured peak (else the nearest measured place's, scaled by size). A branch that rewrites every room's doors (a kit intake: Gideon, 62 rooms) is judged in all of them: measured 2026-12-20, doors 423 s and 3.2 GB, the other rules 1 to 96 s and under 0.5 GB each. A finding of main's from a rule changed after the place last was is owed by that rule's lane, as a levelling.

A test of a place rule writes its case whole into its own copy of the place (the row's base and position as the fault had them), never the live row: a place lane curing the fault on main otherwise reddens the test.

A world edit on main asks nothing of a place's lane: what is built of the place stands. Where main changed the same place since your branch began, `tooling/land.sh`
makes your branch's edits over main's (`built over`); a part both edited stops it by its name.

## A person, a household or a work stop

- Every person's schedule stop (**people**) must stand on the walking mesh, in a room that exists, at an hour the
  person is not elsewhere. The command above shows it. In a kit-built place every spot is judged a body close: on the
  mesh the place's arrival reaches, in no wall or piece, with no shut island in its ring. After a build,
  `python -m tools.places people_mesh <place>` names each one that is not, in seconds.
- The number of people (**population**) stays within the place's kind, at most four to a room.
- A person works in a public room or one whose lock list holds them: a home's or a shop's household, or a public
  hall, inn, temple or barracks; anyone else sent to work there makes a player who follows them trespass. The draft
  check in `make land` runs it.
- Every person has a face and clothes the player's files hold, and no two people of a place share one (**faces**).
- A made face stands: `python -m tools.places.faces check` (about a second) fails, by person and file, on a face whose
  files are not the ones made, and on a person whose record or look moved with no edit of their people row. A change of
  looks.py, the look profiles or People.cs therefore leaves every made face and look as it is and reaches new people.
- What a person sells, wears, stores or leaves lying keeps the owner's 34 rules on stock (**stock**): `python -m
  tools.places.stock.rules <place>` judges the stock source's own rows in seconds, with no built place, and names the rule, the
  holder, the item and the cure (`--table`: what judges each of the 34, and why four cannot be judged by a tool). Its rule `owned` is the build's
  own rule of ownership (`tools/places/stock/owners.py`), so an owner the build would stop on fails here first, and its
  rule `stands` finds a row whose chest is gone or opens for nobody, which stops it too: `make land` asks these two of each
  place whose stock, people or things changed, under the blackout trial as well (`stock.rules --stops origin/main <place>`). The lane check
  runs it for a change to the place's stock source, people source, people or refs, `make land` runs it at every place for a change to
  a rule or a scale, and the built stock check runs it after landing. A new break fails; one main already has is main's; one that waits
  on another step is a row of the place's `stock_owed.jsonl`, and a row whose break is gone fails until it is deleted.
- A trader, smith or innkeeper has their service, stock and hours (**services**, **stock**). A person's service
  and a promise row refer to the record's give by its seq, never copying its words, so a reworded give changes no
  place file and owes no place check; `make land` runs `python -m tools.places.services_match` (seconds) on every
  change to a record, a people file or the gives table, and a row it finds behind is re-derived in every place by
  `python -m tools.places.services_match --fix`. A person's day, a trainer's skill or a stop's destinations
  are judged by the life rule at the lane check and by the built checks after landing.
- A seller's give in a place record names goods the player can use, a general trader two beyond food and plain
  wares (**sellers' goods**): `python3 -m tools.newworld.seller_lint` (seconds), run by `make land` on every record change.
- What a place lives on and what it gives agree (**economy and gives**): `~/.argonia/venv/bin/python -m tools.newworld.economy_gives
  --base origin/main` (seconds), run by `make land` on a change to a record. It fails a place whose `economy` note offers a thing that
  no give speaks of, teaches with no trainer or sells with no seller, and prints as owed what a built or signed off place still says.
- Every place's record is in the one form (**the one form**): `~/.argonia/venv/bin/python -m tools.newworld.place_record check --base
  origin/main` (seconds), run by `make land` on a change to a record. It fails a field the form lacks, a missing one, a fact stored beside
  the one it follows from, a sentence said twice, a key that points at nothing, and, in a record written again, a section over its limit,
  a minor place without exactly one extrapolation, and any change to the text of a place the owner has signed off
  ([place-record](place-record.md)).
- A record's new and changed sentences obey the owner's writing rules (**record prose**): `~/.argonia/venv/bin/python -m
  tools.newworld.prose_lint --base origin/main` (seconds). A sentence that only moved to another field is not judged again.
- Every place that is not a city or a town is a discovery of its own (**discoveries**): `python3 -m
  tools.newworld.discovery check --base origin/main` (seconds), run by `make land` on a change to a record. It
  fails a changed place whose summary is half like another's or opens "X is a ...", whose name ends in a type word that
  six others of ours share, whose `what` is missing or said elsewhere, whose `look` is half like another's, that newly speaks of tolls, tallies, records or dues or promises a thing that moves, or whose marked give is missing, scenery, a
  bare "boss chest" or the same as a neighbour's. Its cure is the one thing found only there (place-research, "A minor
  place is a discovery"), never a synonym.
- Every name we give a minor place is grounded (**place names**): `~/.argonia/venv/bin/python -m tools.newworld.place_names check --base
  origin/main` (seconds), run by `make land` on a change to a record. It fails a changed name with no `name_from`, a Jel or Ayleid
  word that docs/research/place-names.md does not list with a meaning, a word that the derivation leaves out, and a name used
  twice. Its cure is a name from attested words (docs/design/places-of-wonder.md, "Names"), never a gloss for a sound we liked.
- Every place has a design whose outline is no other place's: at most 0.80 alike in the province and 0.70 among its eight
  nearest, no mass in the air, every field written (**place designs**): `python3 -m tools.newworld.place_designs check`
  (about half a minute), run by `make land` on a change to the place records. A pair too alike is cured by the mass, height
  or roof line of one, never by ornament ([province-silhouettes](province-silhouettes.md)).
- Every kit a place stands on, a rock or cliff kit among them, has its row in the register of kits (**kits**): `python3 -m
  tools.newworld.place_designs register` prints them; the place's check fails on a piece whose model no row's `models`
  covers. The cure is the kit's row (place-kit-session, The kit's row and its brief), then `... place_designs kits`.
- Every source a drafted place is made from, or copies a room of, has its row in `newworld/places/sources.jsonl` or
  `sources_mined.jsonl` (**sources in use**): `python3 -m tools.places.sources_in_use` (under a second), run by `make land`
  on any change under `newworld/places/`; without the row the place's plan fails and stops an update of the play machine.
  `sources-match` never drops such a row; one it names is put back.
- A building style is stored only in `newworld/sources/styles/building_styles.jsonl` (a designed place's is read from its record), and every city, town, village,
  fort and keep's record look agrees with the style it resolves to (**building style**): `python3 -m
  tools.newworld.stylesdb check` (seconds), run by `make land` on a change to a record, the styles or the WFC table;
  a look that disagrees is cured by correcting its culture's row, or by the place's own row from its record's words.
- Every spell a player can cast is sold, found or taught (**spell ways**): `python -m tools.newworld.spell_ways check` (seconds), run by `make land` on a change to `magic.json`, `sellers.json`, `distribution.json` or a stock source; a new seller is a row in `sellers.json`, then `python -m tools.newworld.spell_ways run`.
- A place's people are cast by race to its record's `demographics`: a place whose people are cast has the entry in its
  record, and each race is cast within a whole person of its count, or the entry says why not (`strays`). The place's
  draft check, in `make land`, runs it; `python -m tools.places demographics <place>` shows it.

- A place's cast is made from its built rooms, in the owner's order (**built_first**): each person has their class
  (`cast`), nobody sleeps in an added bed while a built one is free or a later class's, no building sleeps more people
  at once than it has beds, a city has the guards Skyrim's cities of its size have for their people, and the people source is marked with the rooms it was made from. `python -m tools.places
  built_first <place>` (a second), run by the draft check and by the lane check on a change to the people, the rooms or
  the programme; a room's changed use or beds asks for the cast to be gone through and `built_first settle <place>`.
- Every building gives the player something (**serves**): each room behind an outside door has its row in the `rooms`
  of the place's programme (`newworld/sources/programmes/`), and a city's or town's shares hold: homes at most a quarter
  (a town two fifths), at least half the doors open by day, at most a fifth of the homes empty for the player.
  `python -m tools.places serves <place>` (a second), run by the draft check and by the lane check on a change to the
  programme, the people or a room's `space.json`; `--owed` lists each chest, book or service designed and not yet
  there, which is never a fault. A person moved or taken away can break it: a shop with nobody selling, a home nobody
  lives in, a door shut by day. The same check reads whose each room is ([whose room it is](whose-room-it-is.md)): a
  faction's hall says so in its row (`whose`), a furnished room has at least one of its owner's signature things, and a
  `front` shows none of the inner ones. `python -m tools.places.whose <place>` lists what shows each owner; a change to
  the looks themselves is followed by `python -m tools.places.whose --write`.

## A walk, a street, an outdoor piece or the ground

- Every street, path and patrol point (**streets**) lies on the walkable network at its own level, never along water.
  The command above shows it.
- Every outdoor piece sits on the built ground (**seat**, **land**), is cleared of world plants where it stands
  (**clear**), and does not sink into another piece (**overlap**).
- Each place's paint is in the plugin's own ground, and nothing grows under what it paints bare or under a kit city's
  paving (**land**): after a build, `python -m tools.places ground-paint <place>` reads the plugin in ten seconds.
  Places whose ground meets are planned together, and the build refuses plans that disagree on a cell.
- Every leg of every structure, carried or ours, stands on the game's land or on a standing piece, never more than
  Skyrim's own 56 units over it, and no outside door has the ground over its sill by more than Skyrim's 8 units
  unless its source sinks it so (**footing**), but for the findings each place's `footing_owed.jsonl` lists (each owed to that place's agent, no worse
  than its row, the row deleted when cured). A lean-to resting on a house still needs its front poles in the ground.
  The command above shows it;
  `python -m tools.places footing <place>` lists it from the place files in about a minute.
- The walking mesh joins across the place, and in a kit-built place no shut shell has any inside it (**navmesh**); every door leads somewhere and back (**doors**).

## Accepting a check's finding

- A finding of a built check is accepted with `python -m tools.places accept <place> --check <check> --ids <ref ids>
  --why "<what was seen>"`, and for a check judged from a still (footing) `--still <the still looked at>`: the
  tool copies the still under ~/.argonia/state/accepted-stills/ and writes that path, so the entry holds in every
  tree. `make land` fails an accepted entry whose still is not there.

## A room, a source piece or a sign

- Every door, outside and in, is the leaf its building was designed with, kept exactly in its maker's sitting
  relative to the building (an opening no source building owns: its kit's or source's pairing), no building closed
  that was designed with a door, a door judged only where it departs from that sitting (the draft check, in `make
  land` for a changed place; the skill place-doors):
  `python3 -m tools.places.draft.doors <place>`.
- A change to a door check's rule (`tools/places/draft/doors.py`, `arrivals.py`) is judged on every place, not only
  the changed ones: `python3 -m tools.places.draft.doors` (no place: all of them) is green before it lands, each
  new finding cured or given its owed row in `doors_owed.jsonl` with its cure in the same change. Every finding about
  a door that row holds is owed, whichever check made it.
- A change to what a trader shows (`tools/places/displays.py`) or to a trader's list (`newworld/sources/stock/places/`)
  is judged at every drafted place's stands: `python3 -m tools.places.displays` (no place: all of them, about 7 s;
  `make land` runs it), each piece it names taken out or laid from the list (place-stock, Goods on show).
- Every sign and banner hangs on what its owner runs, by the records (**owners**), and every row of the place's
  `owners_owed.jsonl` names one that still fails: a cure that takes a sign down or moves it leaves its owed row with nothing to answer,
  and that row fails until it is deleted in the same change. The draft check, in `make land`, runs it;
  `python3 -m tools.places.owners <place>` shows it.
- A kit-built place's signs and banners stand exactly as its kit placed them, with none of ours added (**kitsigns**), less
  the place's `kitsigns_owed.jsonl`: `python -m tools.places.kit_services <place>` shows it.
- Each travel operator's fare-short line (`newworld/sources/travel/fare_short.json`) says the fare, is like no other's and
  never joins two clauses by a comma and "and", and every operator in a people file has one:
  `python -m tools.places.services_match <place>` shows 0 problems.
- Each carried room is built whole (**rooms**), with its collision boxes (**primitives**); nothing Nordic is added
  (**nordic**); no piece breaks the place's standing rulings (**rulings**).
- What the studio shows is what the game shows (**parity**); every link in the place's records resolves (**plugin**).
- Every loose thing to take or open shows its name and prompt, and nothing laid as clutter rolls when nudged yet can
  never be taken (**takeable**), less the place's owed list.
- The place's law and jail follow its kind (**jail**); nothing is levelled against the player (**levelled**).
- Every banner and sign hangs only for what it was made for, on what its owner runs (the faction that runs the place
  at its ways in, seat and civic buildings, another faction on its own hall, a trade's sign at that trade), and shows
  its name alone under the crosshair (**owners**): `python -m tools.places owners <place>` shows it in seconds, before
  any build; a finding the check met the day it landed is in the place's `owners_owed.jsonl` until it is cured.
- Every critter spawner the place set stands as the world's copy that spawns in rain (**wildlife**; the place's build takes it by
  itself once the world file holds it). No place fails for want of an insect, a bird or a calm animal;
  each foe of the place's `foes.jsonl` built at its row's fixed level, on no template, hostile, of the place's own faction and
  where its row puts it (**foes**; `python3 -m tools.places check <place> --only foes`).

- A piece placed as its still copy is made from its held model on every update; the model must stay staged. The mod
  pack's cut keeps every model `newworld/sources/own/still_models.json` names; `python -m tools.newart.still build`
  names `restage <row>` for one the disk lacks, cured by restaging that row (`stack.py stage` after its staged record
  is removed).

## A quest, a quest form, a line, a proving-ground station or the quest builder

A change to any of these is finished only when you have made the quest files in your own tree and run the quest
checks on them: `tooling/check_my_quests.sh` (under tooling/job_guard.sh). A shape no station has walked never fails
them: the quest walk in the game is the proof (`python3 -m tools.questform proven` reports such shapes). It prints one row a quest (read back from
the built files, matching its design) and one for the whole set (seed, talk, quest records, placements, every quest
starts, core holds, speaks first, hostiles at switch-on, reach, start states), the same rows as the table the game files are judged on. Every row must read ok.
- A quest whose places are not made yet is judged on its form alone, in the same command's first step (its row says what
  it waits on), and the run ends there when nothing else the game files read is changed. The command's own test:
  `pytest tools/tests/test_quest_places.py tooling/tests/test_quest_check.py`.
- After main has moved, `tooling/check_my_quests.sh --owed` says which quests must be read back again (their own compiled
  form moved), and `tooling/check_my_quests.sh <quest id> ...` reads back those alone.
- A quest's title is in its record and in its line's page alike, and a line's titles are not all built one way:
  `python3 -m tools.questform.titles` (the lane check runs it when either changes).
- Every price a quest asks (a line that needs the player to hold some gold) is within the gold the quests before it
  and its own earlier stages give, which is also what its walk's start state hands the player (**start states**):
  `python3 -m tools.questform.startstate --check`.
- A change that adds a quest's topic, line, branch, package or ref needs new form ids. `check_my_quests.sh` gives them
  in your tree's newworld/story/quests/formids.json and ends red until that file is committed with your change. The same file
  holds each quest's alias ids (`aliases`), which a save fills people and things by: `python3 -m tools.savecarry.compat` fails one moved or gone. The shared test never gives
  ids; a missing one is a red "form ids" row that says which change owes it.
- A tool of the quest build that reads a places plugin reads the one the quests are built over (`ARGONIA_PLACES_DIR`,
  else the main tree's), never a path of its own: a design read from another plugin than its build differs from it
  (**diff**: "designed null, built <name>"). `pytest tools/tests/test_baseindex_places_dir.py`.


- Every placement of a quest or station has the words its promise row quotes: a placement whose name is left empty
  makes the promise read "None" and fails (**promises**). `make land` shows this; then
  `python -m tools.places check <place> --only promises`.
- A new or changed journal entry or objective of a stage at a drafted place is said by that place's promise rows: a
  sentence no row says is red (**promises**, "unsaid"). `python -m tools.places promises --check <place>`.
- A stage that sends the player somewhere needs its `sends`, a journal entry and every teller's line written; a teller
  topic (ask around, ask for a person) is open only while a stage sends the player there (**directions
  bookkeeping**): `python3 -m tools.questform.directions check <record>`. Whether the way told is right is the quest
  reviewer's, never a test.

## A change to the tools that make places

- A change to the code that makes a place's parts (its rooms, streets, meshes, blocks, plan) makes no built part again and has no version to state: it serves
  what is made from then on. `tools/tests/test_built.py` holds this for every part (the code, a declared version and a record elsewhere change, and nothing is made; an
  edit makes its own part alone; a part altered on disk fails `built check`): a new kind of part gets its row in that file's list. To have a built part take the new code, ask for
  it: `built edit <place> <part> --again --why '... "<his words>" ...'` (a walking mesh, a block or a joined square at fault takes `--why "<the fault>"`).
- A command that changes a built place writes of the things its call says and of nothing else: `asked.guarded` puts back and tells every other row, and fails the
  call. A new command takes the things as arguments and makes the change of those alone; it is never put among the exempt ones (`ITS_OWN`) unless it writes by the thing.
  `tools/tests/test_place_thing.py` moves one table in a full room and one house in a street and lists every row that may change: a new kind of thing (a
  way, a person, a sign) gets its test there, with what goes with it, what it leaves and what it clears.
- A change to the code of a step the shared test keys, one that changes what the step writes or judges, bumps that step's version, with the reason,
  in `tools/output_versions.json` in the same commit. A change that changes no output says `Output: none - <why>` in
  its commit. The shared test keys every step by content and that version, never by the tool's source, so an unbumped
  change is judged on the old output: `make land` warns of it and `make check-all` fails on it
  (`python -m tools.output_versions --since-deploy`); `tools/tests/test_step_keys.py` fails a step key that reads a
  tool's source or a temporary path. A new command in the game files check goes through `keyed` with its row in that
  file ([shared-test](shared-test.md), "Adding a step"), then two replays on a scratch tree with nothing changed
  (`python3 tooling/shared_test_replay.py setup <dir>`, then `pass <dir> <label>` twice): the second says `ran: nothing`. A variable a shared-test step reads is set before the early scenes-and-quests run
  (`places_deploy.sh --early-quests`, started beside the place checks), and the lane check's own code
  imports nothing the small repos of `tooling/tests/test_land.py` lack without a guard (a step run as `-m tools...`
  through `step` is not asked there by itself): run that file whole when `tooling/land_gate.py` changes, above all
  while the blackout trial has the lane check run no tests.
- A tool that reads every place's folder takes the list from `variant.game_places()`, never a glob of its own, so a place's
  variants stay out of the game and the gate: `pytest tools/tests/test_places_variant.py`. A new place check is written on
  this page in the same commit, under the change it judges: `pytest tools/tests/test_what_your_change_is_tested_on.py`.
- A new or tightened place check lands with its owed list for the drafted places, never red on them: one row a
  finding it makes in each drafted place that day, by piece and measure, in `<place>/<check>_owed.jsonl` (no
  file where it finds nothing; `OWED_LISTS` in tools/places/check.py, or `NOTHING_OWED` with the reason when it judges only
  rows written for it), measured on the game files as the shared test
  measures them as well as on the place files, each reported and counted but not failing, also when a land stroke or
  a door cut beside it moves or shrinks it; a finding on a piece not listed fails, and so does a listed one grown
  worse by more than two land steps; a cured row is reported for deletion. `make land` holds a new check without its lists back (tools/tests/test_places_check.py).
  A machine rule on a ruling row lands the same way: a rule that measures whole rooms (`open_glaze`) owes by room in
  `<place>/glaze_owed.jsonl`, every room it fails on main and in each open place lane's tree that day listed in the
  same commit as the rule; an owed room passes whatever it measures until the commit that cures it deletes its row,
  and only a room not listed fails. Before landing such a rule, run `rulings.check_place` fresh on every drafted place.
- A module of tools/places with a `main` that opens a `Scene(` or runs dotnet takes the heavy lock
  (tools/tests/test_places_heavy_lock.py): put scene work in a module that already does (`interiors`), or its `main`
  under `heavy_main("<verb>")`. A light sub-command needs nothing of its own: the admission passes a job whose measured
  runs, or whose step's runs for other places, took a core-minute and 0.5 GB at most.

- A change to a shared source every place is made from (the stock tables and `scale.json`, the travel network, the people lookups, the world records) or to the
  code that makes a place changes no built place, so it asks nothing of the places. A change to the built checks' own code (`tools/places/check.py`, `footing.py`)
  is proved in the lane on one large place and one small (Helstrom and outpost m6, the
  proving places): `tooling/check_my_place.sh` checks exactly those two and the places whose own files
  changed, chosen from the change by `tooling/place_set.py` (a place named beyond them is dropped, said why);
  `make land` asks for exactly that set, by the same function (`every_place_stamp.owed_places`), and refuses the
  change until those checks stand; every other place's check is made current by
  the shared test after the landing, never asked of the lane. The lane's checks are judged against
  its own change, never main's movement.
- `check_my_place` (in its first second) and `make land` ask whether main changed a file the checks run
  (`tooling/gate_files.txt`) since the lane began: then they say "rebase first" and stop. A rebase over any other file
  no check reads keeps a check's kept result.
- A step kept by the row cache returns only what it makes: a timing or anything else that changes run to run in its
  result reads in the shared test as "a kept result differs from the one made afresh"; `rowcache.cached` refuses a
  result holding a `times` key (`tools/tests/test_rowcache_verify.py`).

- A change to `tools/ArgoniaPlugin/shutdown.json` or `plugin/Argonia` is judged only on an `Argonia.esp` built from it:
  `bash tools/ArgoniaPlugin/plugin.sh seed` in your tree before `check_my_quests.sh`; the quest checks otherwise read
  the ready game files' older `Argonia.esp`, and its quests show as not held off.
- A hand edit of a plugin's YAML header (`plugin/<plugin>/RecordData.yaml`: author, description, masters) is written
  as Spriggit writes it, plain unless the value needs quotes, and round-tripped before it lands:
  `bash tools/ArgoniaPlugin/plugin.sh build` (Argonia) or `plugin.sh markers --check` (the map markers);
  run `pytest tools/tests/test_plugin_yaml_headers.py` too, which fails a needless quote.
- A change to a scene's lines (`newworld/story/scenes/<place>.yaml`): `python3 -m tools.questform.scenes check <place>`
  fails a scene whose lines have not passed the listener read as they stand; the read is the writer's own, dialogue-write
  section 6 (`scenes listen <place> <id>`, read as a stranger, then `--pass`).
- A change to a place's talk (`newworld/story/talk/<place>`): `python -m tools.argonia_world.talk_check --place <place>`
  (in `make land`); its review off the game is talk-write's loop, step 6a. It also fails an answer the build
  would make into more than eight responses (offered in the game and never said: Services in Helstrom and Jal-Veesa
  at nine), and a walk row whose stand asks a kind of speaker a topic none of that kind is given. The lane check runs
  it when a place's walk rows change too.

- A change to code that reads a mesh's collision or makes the walking mesh (`tools/navmesh/`) leaves the world's own
  cells as they stand, or every place's update stops with "unlike the world's" at its rings:
  `~/.argonia/bin/heavy ~/.argonia/venv/bin/python -m tools.navmesh against` makes a block of the world beside an
  outpost and sets its middle cells beside the world's, about 20 s of processor; `make land` runs
  it for such a change, under the blackout trial too. What only our kits need is read for our kits alone (`meshes.own_kit`).

## A script

- A changed script lands compiled: `make land` refuses a change to `papyrus/*.psc` until
  `infra/gpu-box/records_jobs.sh papyrus` has compiled it (it starts the play machine when off and stops it after;
  refused while the owner streams). A script that does not compile fails the game files check. While a walk is live
  (its record has a step not judged and was written within 120 minutes, or the play machine is up) the
  compile is refused and `make land` lands the change with a banner, PAPYRUS COMPILE OWED: the shared test's papyrus
  row is red until the lead ends the walk (`python3 -m tools.ingame.walklist end`) and runs the compile.

- A tool the game files check runs imports only what the build VM's Python holds (`~/.argonia/venv`, its extra packages pinned in `infra/build-vm/studio-install.sh`): a new import adds its pin there in the same change, and is tried with `~/.argonia/venv/bin/python -m <tool>` before it joins main.

- A landing marks every ask it names anywhere in its message (`ask:<slug>`, `#131 item 41`, `#131 items 50, 52`). A
  change that does only part of one says so on a line of its own, `Open: <card> - <what remains>`, and it stays open.

- A change from a branch that started cards names each in a commit message: `Cures: <card>` when this change fixes it (the landing marks it), `Open: <card> - <why>` when it does not (the board then reads it fixed, unproven, until it is reopened or a lane marks it started again); `make land` refuses one that names neither; a change that works on no card says `Cards: none - <why>` (`python3 tooling/card_marks.py check origin/main` before it). The card a `Cures:` line names is one that exists (an ask, quest, talk or station card of the board, a fault row of the place's walk): `make land` refuses a card no ledger holds; never invent one for a commit.

- Only a job over about 0.5 GB is put through the admission (`~/.argonia/bin/heavy`, `heavy_lock`, `HEAVY_VERBS`): a read of ledgers or place files is run plainly. A new heavy step runs its first time on the typical peak of its family and is charged what it is measured to hold and use from then on. Never give a step a charge by hand.

- A lane whose lane check goes red twice in a day is written as owed at the lead's tick with each red's cause (own
  work found late, main moved, tool) (`tooling/lane_reds.py`): the cure is the change to a tool or skill that stops
  that cause, never another attempt.

- A commit that cures a card (`Cures: <card>`) carries `Guard: ...` and `Skill: <skill file> - read whole and rewritten so the recipe prevents this: <what a follower now does differently>` lines (or `none - <why>`; never `Skill: none` for a red of the shared test, whose `Skill:` file is changed in the same commit); a commit whose `Skill:` names a file also carries `Caused-by: <that skill file> - <the step that produced the fault, its words quoted or its heading>` (or `Caused-by: no skill step - <why>`), and that file's diff changes or removes text, so the step that caused the fault is rewritten where it stands, never only added to; `make land` refuses one without; a `Guard:` is `<what stops a repeat>; test <path to an existing test file>` (a `tests/test_*.py` or a `check*.sh`) or `none - <why>`, the same rule the ledger applies.

## The world's layers and its file

- A change of what a layer's tool or the world file's writer reads (a `tools/ArgoniaPlugin/NewWorld*.cs` file and what it calls, `newworld/sources/`,
  `tools/newworld/`) lands only after `tooling/job_guard.sh run small-<lane> -- ~/.argonia/bin/heavy env
  ARGONIA_NW_ROOT=/home/ubuntu/skyrim-argonia tools/newworld/edit.sh small` has ended green in the lane; until
  then `edit.sh write` refuses that step. It changes nothing built: an edit does that, after it lands (skill world-build). First, in a second: `pytest tools/tests/test_newworld_music.py -k
  master`, which fails a master (Skyrim.esm, Update.esm, a DLC) opened with no read parameters.

- `newworld/sources/built_world.json` and `world_edits.jsonl` are written by an edit alone: the lane check holds them to the world as it stands
  (`tools/newworld/edit.sh check`, about 5 seconds), and the update sends nothing while a layer is not as it was built.

- An import added to a module a stage's tool runs makes its file part of that stage: `pytest tools/tests/test_newworld_worldfile.py
  -k reads_the_code` (under a minute). The file joins the stage's `reads`, or, when nothing the stage writes comes through
  it, `NOT_READ` in that test with the reason.

- A settlement, a fort, a road or a travel stop, added or changed: `python -m tools.newworld.build_db`, then
  `python -m tools.newworld.roadnet check` (two seconds). Every one with people has a road, a travel stop or a marked
  way, and two neighbours within 300 m are joined or a row says why not; a road laid or cut also passes
  `python -m tools.newworld.roadpieces check` over a lay in a scratch folder (world-build, changes.md, Roads).

## The world's creatures

- A change to an ecology patch row, an op of `tools/newworld/ecology/` or a source the ecology reads (bindings,
  region rows) lands only after `tooling/job_guard.sh run eco-lane -- ~/.argonia/venv/bin/python -m
  tools.newworld.ecology.patch lane` prints all PASS: the ecology-patch stage and every check it runs (the patch,
  the placer's, the harvest's, the roster's) over the lane's rows into a scratch plugin folder. A trial that counts
  what was laid is no proof: the 2026-12-10 thickening went red in the stage on bands, caps and the roster after
  its counts were right. New `swap` and `remove` rows of single things are proved over what stands by `patch lane --over`.
- A foe is no longer than its danger band holds (5.0 m in D1, 8.3 m in D2, by its own mesh). A record bound to a kind is measured first:
  `~/.argonia/venv/bin/python -m tools.newworld.ecology.bodies --write`, then `pytest tools/tests/test_newworld_ecology_bodies.py`.

- A creature kind's shown name (`shown_name` in `bindings.json`) reaches the game as overrides in the places plugin.
  The face bake's copy of that plugin keeps only people (race with the FaceGen Head flag); while anyone is still to be
  baked, the shared test's faces step runs the copy dry (about 3 seconds) and fails on any kept actor pointing into the world file. Run it yourself first:
  `python3 -c 'from tools.places import build as B; B._build_tool(); B.tool("faces", "out/places/plugin/ArgoniaNWPlaces.esp", "-", str(B.WORLD_ESM))'`.

## The play machine's load order

- A change to the plugins the play machine lays (`$OursPlugins` in `infra/gpu-box/stack.ps1`, and its copy in
  `tools/newworld/start_check.py`) lands only after every test that reads `stack.ps1` has passed whole:
  `~/.argonia/venv/bin/python -m pytest -q $(grep -rl stack.ps1 tools/tests tooling/tests)`, about 5 seconds. The lane
  check may stop at its time budget before reaching them (2026-12-11: test_proof_lay's pinned list went red on main).

- A shader mod, or a move of Community Shaders to another release, lands only after `python3 infra/gpu-box/stack.py
  includes --with <scratch stage of its row>` ends at 0 missing (about a second; the skill mod-stack, A shader mod).
  The start check then reads Community Shaders' log and fails on a shader that did not compile.

- A scheduled task on the play machine runs beside the game: `pytest tooling/tests/test_saves_sync.py` holds the saves
  push to doing nothing when nothing changed. A change to such a script is timed there against folders of its own
  (`saves-sync.ps1 -SavesDir <dir> -StateDir <dir>`), seconds and processor seconds, before it lands.

## Our SKSE plugins

- A change to a plugin under `skse/` lands with its pure core tested (`bash skse/check.sh`, run by `make land`); the
  plugin itself is compiled at the next update of the play machine. A plugin that steers the opening's menus
  (`skse/ArgoniaNaming`) is proven at every update by the new-game proof (`tools/ingame/newgame_proof.sh`): a new
  game, Done by its key, and the plugin's log and the game's state read after it; its one line is in the update's
  summary ("A new game stays paused after Done" when it fails). The update is never refused for it.
- `skse/ArgoniaCarry` is never in the default build (EXCLUDE_FROM_ALL): `infra/gpu-box/carry_plugin.sh` compiles it
  alone in a walk session, so a fault in it never holds an update up. Its core runs in `bash skse/check.sh`, and the
  round trip of what it writes and reads with tools/savecarry runs in `tools/tests/test_savecarry.py`.

## The far landscape

- An edit's files are exactly those over its cells, nothing is made again for a new world file, version or setting, and a file
  changed outside an edit is refused by name: `pytest tools/tests/test_farland.py tools/tests/test_lod_edit_flow.py`
  (the second runs `infra/gpu-box/lod.sh` against a stand-in for the play machine, about 25 seconds).
- `lod.ps1` parses, and every step it accepts has code: `pytest tools/tests/test_lod_preflight.py`; the parse itself by
  `pscheck.ps1` (the skill `world-lod`, section 4).
- A derived far model once made is used as made: `pytest tools/tests/test_newworld_lodmodels.py`.
- On the play machine, code not proven on the small world makes nothing of the real far landscape (`lod.sh selftest`,
  `lod.sh trial`).

## The world map's markers

A marker's drawing (`newworld/art/map-markers/*.svg`, `tools/newart/mapmarkers.py`): `python -m tools.newart.mapmarkers
check` (the glyphs), then `build` and `built` (the game file read back as the map reads it, every type and state ours).

A change to which places have a map marker, or of what type (`tools/newworld/world/mapdata.py`), reaches the game by
the marker plugin laid after the world file (`plugin/ArgoniaMapMarkers`; the skill world-markers). Run
`bash tools/ArgoniaPlugin/plugin.sh markers` (`ARGONIA_NW_ROOT=<main tree>` in a worktree) and commit the plugin's
YAML and form ids with the change; then `bash tooling/map_check.sh <the lane's tree>` exits 0 with no `owed:` line. A
`FAIL` line left is a marker the world file already holds that the change moved or dropped, or a fault of the plugin
itself (another world file's key, a record that is not a marker, a marker in both files).

## A dungeon's design

- A dungeon's card: `python3 tools/newworld/dungeon_cards.py check <place id>`. Once the design has passed its reviews (`state` is
  `reviewed` or `built`), it fails if no page opens for the dungeon from the Atlas. It fails too
  when its rooms or puzzles are outside the guide's table for its band (`rooms`, `puzzles`, or `size` for the reason), and
  for a page that doesn't say how the dungeon ends, what the player gets and, in a major dungeon, each stage of its boss (`stages`).
- Its page, its maps, its 3D rooms or the code that draws them: `pytest tools/tests/test_paper_play.py
  tools/tests/test_dungeon_pages.py`. They fail when a numbered place, stair or label stands on no floor, a 3D room that the page
  names isn't in its files, or a page's files can't be read.
- Its plan: `~/.argonia/venv/bin/python -m tools.newworld.dungeon_plan check <plan file>` (in code: `tools/tests/test_dungeon_plan.py`). It
  fails for a water with no way out or no room to stand there (`waters`), an attack that the creature's record hasn't got or a hole too
  small for it (`creatures`), a puzzle that can be left out, can be answered before its question has been met, has its clue in the dark or doesn't say what stops somebody who walks at everything (`puzzles`), one that needs anything alive (`alive`) or doesn't say how somebody tried to get round it (`broken`), a spell or trick that leaves a puzzle out or somebody stuck (a link of the kind `break`), and a lock that can be picked round one (`locks`).
- A change to the page of a design that has passed leaves the Atlas owed (`python3 tooling/pages.py status`), which the lead
  publishes.

## Made item models

- A change to `tools/newart/eye.py`, `tools/newart/nifitem/` or `newworld/sources/art/eye-of-argonia.json` lands with
  `pytest tools/tests/test_newart_eye.py`; before it lands run `ARGONIA_DERIVED=<scratch> ~/.argonia/venv/bin/python -m
  tools.newart.eye build`, then `check` (each model present, inside its triangle and size bars, the donor's collision
  and inventory marker kept, the setting's textures drawn); `places_deploy.sh` runs both in its `eye` step. A quest
  thing's `base.model` is compiled only on a `template_item` and built only on a misc-item copy (the builder refuses
  otherwise); its `base.enchantment` likewise on a weapon's copy alone, a form key that a weapon of the load order
  already bears.

## The main menu and the loading screens

- A change to `tools/newart/menus.py`, `tools/newart/fonts.py`, `tools/newart/menu_cover.py` or `newworld/sources/art/menus.json`
  lands with `pytest tools/tests/test_newart_menus.py tools/tests/test_newart_fonts.py tools/tests/test_newart_menu_cover.py`. Before it lands, run
  `python -m tools.newart.menus build` into a scratch root, then `python -m tools.newart.menus shapes`: both menus
  are drawn by Ruffle at 4:3, near-square, 16:9, 21:9 and 9:16, with `Stage.visibleRect` set as showAll gives it. It
  fails on any screen pixel the picture leaves uncovered, and on a loading screen whose fact puts no text on the
  screen. A movie change is judged as the menu's class runs it (its `InitExtensions` and every `Lock`), never from
  the placements alone. `places_deploy.sh` runs both the check and the shapes in its `menus` step.

## Reds found only after a change reached main, 2026-12-06

Each became a sentence above the same day.

| Time | Red | Sentence above | Could you have seen it first? |
|---|---|---|---|
| 14:49 | Helstrom still out of date after remaking: its plan had problems | A place change | yes, `tooling/check_my_place.sh helstrom` |
| 14:56 | Helstrom **people** (2): work stops off the walking mesh | A person or work stop | yes, about 2 minutes |
| 15:20 | Helstrom **streets** (5): street points off the walkable network | A walk or street | yes, about 2 minutes |
| 15:35 | the game files' own form-id commit not pushed | (a tool fault, fixed) | no |
| 16:17 | proving-ground **promises** (2): a station placement with no name | A quest or station | yes, now in `make land` |
| 17:xx | quests: 4 of 5 quests read back, from a quest change that passed `make land` | A quest change | yes, `tooling/check_my_quests.sh` |
| 2026-12-08 | Helstrom's plan: three people working in a private room not on its lock list | A person or work stop | yes, now in `make land` |
| 2026-12-08 | Helstrom **owners** (28): owed rows a sign cure had made stale | A room, a source piece or a sign | yes, now in `make land` |
| 2026-12-08 | Jal-Veesa and Hist-Deek Fen **services** (1 each): a communion's reworded detail left behind in the people file | A person or work stop | yes, now in `make land` |
| 2026-12-09 | every place's check stale: a check-only table added to `scale.json`, a build input of every place | A change to tools/places or a shared source | yes, now in `make land` (`tooling/every_place_stamp.py`) |
| 2026-12-09 | **still copies**: the mod pack's cut (tooling/pack_cut.py, run by the tidy) took the held models our still copies are made from, which no plugin names | A room, a source piece or a sign | no: a machine step, now kept by the cut (`held_sources`) and named by `still build` as `restage <row>` |
| 2026-12-11 | **the world map** (143): every place given a marker type, so the map check failed on markers the fixed world file never held | The world map's markers | yes, `bash tooling/map_check.sh <main tree>`; such markers are now listed as owed, not failed |
| 2026-12-11 | **test_proof_lay** (1): the pinned list of the plugins the play machine lays, after the marker plugin joined it | The play machine's load order | yes, the stack.ps1 tests (5 s) |
| 2026-12-12 | **the story digest** (deploy check): Helstrom's Market Cave goods changed the database and story/design/world stayed behind | Every change | yes, `make land` now remakes and commits it for a change to `newworld/story/data/db/`, the schema or the generator |
| 2026-12-12 | **test_the_design_is_the_rules_output** (1): an ecology roster changed and the soundscape's generated design was not remade | The world's creatures | yes, a changed `newworld/sources/` file now picks the own tests of the modules that read its folder |
| 2026-12-12 | **test_the_six_act_i_places_read_exactly_as_before** (1): goods laid on Helstrom's stalls moved its pinned gear mix, and the stock check judged a trader's wares on show by his tribe's kit | A place's people, work stops, walks or outdoor pieces | yes, a changed place stock source now picks the tests that read a pin keyed by that place; wares on show are judged as the trader's list |
| 2026-12-12 | **three repo sweeps** (3): a bare units figure in a check's message, a people walk over every place folder, a dead path in process-history | Every change | yes, the sweeps (test_game_units, test_places_variant, test_dead_paths, 4 s) now run with any code or doc change |
| 2026-12-12 | **test_a_pieces_columns_are_kept_on_disk** (1): passed alone, failed in the whole suite after a test file set `shape.REAL = False` at import | A change to the tools that make places | no rule picks order; a test that depends on a module global sets it with `monkeypatch` itself |
| 2026-12-12 | **the records' retired names** (deploy check, 3): a retired short name of the Lampbearers in a lore topic; the rulings index's recall keys | Every change | yes, `make land` reads each changed file for a retired name; the index is exempt as the rulings' recall keys |
| 2026-12-12 | **papyrus** (1): not compiled, refused for a live walk: the walk record kept two steps todo nine hours after the walk ended | A script | yes, now: `walklist end` at the walk's end, the tick owes an unended record, `make land` prints PAPYRUS COMPILE OWED |
| 2026-12-12 | **test_papyrus_walk_live.py, test_places_deploy_every_step.py** (3): the live-walk rule changed in records_jobs.sh and its older test was not run: the lane check's twelve-test cap kept the first twelve in path order | A script | yes, now: under the cap the tests most changed paths reach go first; a test of a script reads `pytest tooling/tests tools/tests -k <its subject>` before landing |
| 2026-12-14 | **test_land.py** (3, red-8a4f73): land_gate.py imported tools/output_versions, absent in the test's small repo; the change had nineteen paths, the cap kept twelve and test_land.py was cut | The lane check's own code | yes, now: a change to a gate file or land.sh always runs test_land.py and its own tests, whatever the cap |
| 2026-12-15 | **rebuild.sh small, esm** (1): the interface stings' override deep-copied UISkillIncreaseSD out of a Skyrim.esm read with no read parameters, and Mutagen asked for the game's plugin listings; the music change landed on its unit tests alone; behind it the border stage handed its pan boxes bare (read as a plugin) and the read-back judged the province's 21 cities and towns on a block holding none | The world file's stages | yes, `rebuild.sh small` in the lane; `pytest tools/tests/test_newworld_music.py -k master` (1 s) |
| 2026-12-14 | **test_update_play_machine.py** (1, red-3098b8): the quests step of tools/ArgoniaPlugin/plugin.sh moved its read-only checks beside the read-back and the test read their text order; the change had many paths and the cap cut the test | A script | yes, now: a changed script's tests that read it by its path always run whatever the cap, and the test asserts the fast branch skips the checks, not their text positions; a change to the quests step or places_deploy.sh runs `pytest tooling/tests/test_update_play_machine.py` first |
| 2026-12-15 | **test_plugin_places.py** (1, red-2f953a): places_deploy.sh's check began to read `refresh.current`, `build.built_files` and `build.checked_files`, and the test's fake tree gave none of them | A script | yes, now: the fake tree gives every reader the check imports; a change to places_deploy.sh or to a module its check imports runs `pytest tools/tests/test_plugin_places.py tooling/tests/test_update_play_machine.py` first |
| 2026-12-15 | **test_newworld_rebuild.py** (1, red-c1c530): the blackout switch made rebuild.py skip each stage's check, and the unit test read the machine's own switch, so it passed or failed with the trial | The world file's stages | yes, now: `tools/tests/conftest.py` points `ARGONIA_BLACKOUT_SWITCH` at a file that never exists and drops the admission's variables; `pytest tools/tests/test_suite_isolation.py` fails if a test can see the machine's switch |
| 2026-12-24 | **the height fog's shader failed at every frame** from 11 November (walker; no test was red): it includes a file only the Skylighting add-on ships; the walks' logs held the line from 9 December and nothing judged it | The play machine's load order | yes, now: `stack.py includes` names it before landing, and the start check fails on it |

- A unit test finishes in a second or two on its own: it reaches no machine, never sleeps, and writes no real large file (a file whose size is read is made sparse with `truncate`, in `tmp_path`); before landing, run the change's tests whole and see their pass line, because a lane check that cuts a test run off is red.
- A unit test reads nothing of what the machine is doing now: the tooling tests run with `ARGONIA_STATE` set to an empty folder of the run's (`tooling/tests/conftest.py`), and a test that needs a state file writes it there itself; the tools tests read a blackout switch that never exists and no admission variable (`tools/tests/conftest.py`), so a new machine-wide switch or variable read by code under test is pointed away there in the same change.
- The tests beside a changed module are its own (named for it and importing it) and its package's own test (`test_<parent>_<package>.py`) when that test imports it or a module of the package that calls it, and the tests by name of each module beside it that calls it (a rule of the quest form is read by the sketch: `test_questform_sketch.py`); the lane check runs at most twelve of them, the tests most changed paths reach first, except that a change to the landing's own files (`tooling/gate_files.txt`, `tooling/land.sh`) always runs `test_land.py` and the file's own `test_<name>*.py` beside the twelve; the shared test after the landing runs every unit test the changes reach, uncapped, and a red there is a row of its table. A change of many paths has its further tests cut: before landing, run `python3 -c "import sys; sys.path.insert(0, 'tooling'); import land_gate as G; print(*G.tests_for(sys.argv[1:], cap=10**6))" $(git diff --name-only origin/main...)` and run with pytest the ones the lane check will not.

A changed skill or agent definition (`.claude/skills/`, `.claude/agents/`) runs every test that reads its path or folder (`make land GATE_BASE=origin/main` picks them); grep the tests for its path before rewriting it.
| 2026-12-14 | **outpost-m13-m65 draft check** (15g displays): farm clothes on Okeeh's stand off his list, red since the stand rule landed on 2026-12-11 without a sweep, found when the place was next touched | A place check's rule | yes, now: a change to tools/places/displays.py or a stock place source runs `python3 -m tools.places.displays` over every drafted place in `make land` |
| 2026-12-16 | **the loading screens showed no fact** (walk 128; owner #128, 2026-12-18): the recipe placed the field from its fader's placement, and `LoadingMenu.InitExtensions` then pinned the fader to the bottom right (`Lock("BR")`), which put the fact below the screen | The main menu and the loading screens | yes, now: `python -m tools.newart.menus shapes` draws it as the class runs it, and `menus check` fails while the fader is still pinned |
| 2026-12-19 | **the menus left bars on his near-square screen and the list was in Futura** (owner #131): the off-game render gave the movie a `Stage.visibleRect` of the whole screen and the list the menu face under every name; the picture was a JPEG tag, which the game's player does not draw, and the list asks for `$EverywhereFont` | The main menu and the loading screens | yes, now: `menus shapes` leaves out what the game does not draw, his inner and cover screens among the shapes; `menus check` fails on a JPEG tag and while any field of any menu asks for another face than `$StartMenuFont`; `loading_check` fails on a screen not ours with more than the never-true condition |
| 2026-12-24 | Helstrom's and three outposts' plans: the walking mesh unlike the world's six rings out | A change to the tools that make places | yes, now `python -m tools.navmesh against`, three minutes: the collision reader gave 17 carried trees faces the world's cells were made without |
