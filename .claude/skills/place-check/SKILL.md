---
name: place-check
description: Verify a drafted place once at the end - draft check, the seat check, the game files with the carried walking mesh, the build's checks (footing among them) with their accepted findings, truth, units and joints, probe --all and --mesh, the playwalk tour, the survey, then the walk in the game (a block forced past by console, place-walk) - each heavy step run under job_guard and the machine-wide lock. Use before hand-over and when a check fails, to find which skill owns the failure.
---

# Verify once

Step 11 of the place path ([place-system](../place-system/SKILL.md)). The inner loop is the look tool
(`place-look`); these steps run once, when the adaptation is done, and again only for what a mend touched.

## Finishing a place: one command

Once steps 1 to 3 below are done, and again after the last edit (step 13), one command makes the world tables, runs the
whole `draft check`, makes the game files and runs `check`, in that order. It skips a step that has passed when nothing
the step reads has changed since. It waits once for the machine-wide admission by measured memory
(`tools/places/heavy_lock.py`), so it is never put behind `heavy`. It is for one place: several places, or every place
after a change of code, go through `refresh` (step 4), never `finish` one after another.

1. Commit the place files by path, in the lane's own worktree.
2. Run it in the background, then `tooling/job_guard.sh wait fin-<place_id>` (exit 3: still running, wait again):

   ```
   tooling/job_guard.sh run fin-<place_id> -- python3 -m tools.places finish <place_id>
       [--rooms-from <folder of room folders> --write "<why>" [--rooms A,B]]    rooms a builder handed over, furnished first (`place-interiors`)
       [--stills <target> ...]    what `look <place_id> stills` is to take, last (`place-look`, Many stills and one sheet)
   ```
   The stills' sheet is `out/places/stills/<place_id>/finish.jpg`.
3. Touch nothing of the place until it ends. When a file changes while a step that reads it runs, the table says
   `ran, not kept`: give the command again.
4. Read the table it ends with: what ran, what was skipped (`kept`), the seconds of each. Commit by path the files the `tables`
   step says it changed.
5. A step that fails stops it, its last lines printed above the table and its whole log beside the results in
   `out/places/finish/<place_id>/`. Mend the cause (A failure, below), commit, and give the same command: it goes on
   from that step, and runs an earlier one again only where the mend changed what that one reads.

The steps are `furnish`, `tables`, `draft`, `build`, `check` and `stills`. `--only <step>` runs that step alone, even one
that would be skipped. `--from <step>` runs that step so, then the later ones as usual; the earlier ones are neither run
nor looked at, so the place is finished only by a call with neither. `furnish` needs `--rooms-from` and `--write`,
`stills` needs `--stills`. Never write a chain of these commands in a script of your own.

Any other heavy command of this page: commit first, start it in the background with `tooling/job_guard.sh run <name> --
<cmd>` (behind `heavy` only where its step shows it), wait with `tooling/job_guard.sh wait <name>`, and touch nothing of
the place until it ends.

A verb of `tools.places` that opens a place's scene (`Scene(`) or runs our dotnet tools takes the same admission: its
module calls `heavy_lock` or its name is in `HEAVY_VERBS` (tools/places/__main__.py), as
`test_every_heavy_entry_point_takes_the_lock` asks.

## The steps, in order

1. `python3 -m tools.places draft check <place_id> --no-build` after every group of edits: every rule that needs no
   build (ledger, promises, plan, seats, lights, sap, paths, people, the files' canonical text) in seconds. `finish` runs
   the whole `draft check <place_id>`: the same fast phase, and only when it is clean the draft built and every
   build check run; it must say PASS. A
   draft check that stops on a stale ground bundle is answered by running the `extract --ground` command its line
   gives, then the check again.
2. `python3 -m tools.places seat <place_id>`: 0 refs moved. `python -m tools.places character <place_id>`: ok (the
   record's idea, conflict and arrival, news tellers, services by size, ties across households; a failure goes to
   `place-plan` for the notes, `place-people` for news and ties). `python -m tools.places runner <place_id>`: ok (the
   design's call on who runs it is recorded and each thing it shows is there; a failure goes to `place-design` for
   the call, `place-research` for the influences, `place-people` for members, `talk-write` for lines), and the
   banners by `python -m tools.places owners <place_id>` (`place-signs`).
3. Rewrite the record to what was built, its number of people first (`python -m tools.places demographics recount
   <place_id>`), then its radius: `place.json` `radius_m` into the research record's
   `footprint_radius_m`. `finish` then makes the tables, the story digest and the story explorer again from it, in order
   (`python3 -m tools.newworld.refresh`); the story explorer and the Atlas are published after the landing (`owner-pages`), never here.
4. Build and check more than one place, or every place after a change of code, in one pass:
   `tooling/job_guard.sh run <name> -- ~/.argonia/bin/heavy python3 -m tools.places refresh [<place_id> ...]` (default
   every place; the admission `heavy` measures memory before it starts, as every job over 0.5 GB must) builds them
   all once (one write of the plugin) and then checks them all once, so every check reads the plugin the deploy sends;
   a rerun skips what is current. `refresh --dry-run` says for each place what a refresh would run (a build, its
   checks again, or one check alone) and why. A place is built again only when a file the game files reads changed, or
   its form ids did (a key renumbered by `python -m tools.places.formids renumber` plans the place again by itself;
   never clear a stored plan by hand). Each check runs again only when something it read moved: a full check
   records, check by check, every part of the plan and the read-back it read (`plan/refs`, `dump/npcs`) and every
   file it opened, with their digests, in the shard's check.json (`reads`), and the next check of the place runs
   only the checks whose reads or code version moved, the rest keeping their findings (before the accepted rows,
   `check_failures/<check>.raw.txt`, so the place's accepted rows are applied afresh to every check); it prints
   `n of 25 checks read what moved` and why. `check <place_id> --whole` runs every check and is the proof
   (`python -m tools.places.check_replay <place_id> --tree <worktree> --out <out>` replays the place's last changes
   from git and compares the two finding by finding). A value one check leaves in the context for another (a
   navmesh index) carries its maker's reads; a check that reads something through a cache of its own notes the files
   it stands on (`draft/rowcache.note`). A check edited to read a new file needs nothing listed: its next run
   records it. Straight after a
   refresh, `refresh --dry-run` reads every place it made as current. A place a refresh still calls out of date after
   checking it again is a fault of a tool, never of the place: find its own block in the run's log (each place's check
   prints whole, in the order named). A check that printed no `check <place>: n/24` row died before it ran: its
   traceback names the tool, which is cured with a test that fails on the fault, alone and in the whole suite (a
   module global it reads, such as `shape.REAL`, set in the test by `monkeypatch`, since other test files set it at
   import); a check that ran green but stays
   stale is a fault of the test of what stands, cured the same way. The costly steps of a build, the collision and the
   outside walking mesh, are kept by what they were given and what they read, so a people change re-plans the
   people and reuses them whole. Never build and check places one after another: each build rewrites the plugin, the
   earlier places' checks then read an older one, and the places deploy refuses them. A built check stale only
   because code or shared records changed (the place's own files as checked) is listed by the consistency stage as
   owed, not failed; `refresh` clears it before a deploy. For one place:
   `python3 -m tools.places build <place_id> --plan` (lists every problem), then `finish` makes the game files: the place layer plugin
   and its navmesh, the source's own mesh carried where `wholesale.navmesh` is `"source"`. It stamps the world records
   it stands on; a stale place is refused by the deploy's game files check (`infra/gpu-box/places_deploy.sh --preflight`), which keeps only a green build as the checked game files to copy onto the play machine with `tooling/update_play_machine.sh`. A `plugin` failure naming records of
   our own plugin means it was written by an older build: build again with this tree's tool. Then
   `python3 -m tools.places.faces plan <place_id>` lists every person's face (their own look, baked; a copy of an
   unchanged source face; or a template's). The place's check `faces` (step 5, and the draft check's build phase)
   holds them: no finding (`same_look`, `outside_race`, `twin`, `near_face`, `same_dress`, `hidden_face`,
   `row_mismatch`, `no_face`, `levelled`, `not_built`); the places deploy reads that result, refuses a place whose
   `faces` is red, and bakes the faces and copies them onto the play machine itself (`docs/design/appearances.md` section 5). A `row_mismatch` is fixed in the place's people row or its `base_from`.
   While curing one class of fault by hand, check it alone: `python3 -m tools.places check <place_id> --only streets[,doors...]`
   (`--list` prints the names) runs just those checks on the place's current build and prints the rows a full check prints;
   it stamps nothing, so the full check below is still the one that counts. A stale build is said so and built for that
   place only.
5. `check`, the step of `finish` after the build (by hand `python3 -m tools.places check <place_id> [<place_id> ...] [--keep-going]`: several places share one read of the plugin; exit 1 if any fails): the build's checks green (`plugin`, `seat`, `footing`, `overlap`,
   `doors`, `people`, `navmesh`, `streets`, `land`, `clear`, `services`, `nordic`, `rooms`, `levelled`, `jail`,
   `primitives`, `stock`, `promises`, `parity`). `doors` holds each carried building's leaf to its maker's leaf at the
   maker's pose in its own frame, and our pair both ways, in and back out ([place-doors](../place-doors/SKILL.md)). `footing` measures every structure leg by leg and every outside
   door's sill against the game's own land, by the one seating measure `place-site` owns. `parity` holds the game to the studio: every row the studio shows at the start
   is built and shown at the game's start, its model and every texture the model names are copied into the NewWorld
   profile, a load door has its teleport, a scale suits its kind (a door, seat or chest 0.75 to 1.35), a `free` row's
   mesh reaches the ground by its lowest feet or touches another piece, and an added door stands at a building. The
   other way round: every reference built in the place's cells and rooms is a row the studio draws, at the studio's
   position, rotation and scale, and no room marker, portal or multibound stands in the open world; an
   occlusion plane only wholly inside closed solid mass (`tools/places/occlusion.py`: upright, 45 at most in 25 cells).
   `draft check` reports overlaps by the game files' own overlap rule and the same `draft.accepted_checks` rows. Mend the row by the skill that owns
   it (`place-site` footing, `place-doors` doors, `place-interiors` textures and scale), or accept a finding after
   looking.
   Then `python3 -m tools.places spacing <place_id>` (from the place files, in seconds): `hostile` (a hostile or
   a hidden thing nearer a friendly stop than the rule, or in sight of one), `depth` (a thing, stop or marker more
   than 2 m under its ground or floor, an unreachable chest more than 15 m, or a thing over 2 m above the ground with
   nothing solid under it) fail; `indoors` reports the shares against the kind of place. Mend by `place-story` (Who
   sees what) and `place-npcs` (Indoors by kind of place).
   Then `python3 -m tools.places.life check <place_id>`: how its people live (town-life.md rules 28 to 34): the
   count for the kind, own days, shops open with their keepers in, no more than three on a spot, beds in houses,
   bedrolls by shelter, every idle marker with the thing it plays at, and the floors of idle markers and seats. Mend
   by `place-npcs` (A day of one's own) and `place-interiors` (Where people spend the day).
6. `python3 -m tools.places navexport <place_id>`: the walking mesh the studio draws. Then the place's map:
   `python3 -m tools.places placemap <place_id>` (it is made by itself with the draft bundle; this brings it level
   and prints what it holds). Open Map in the studio and read it: every house labelled with whose it is and its
   rooms, every service in the Services list with its spot, and the Ways in list. A town or city whose Ways in list
   says no street of the place meets a road has no designed way in: give it one (`place-streets`, A town's plan)
   before hand-over. Then `python3 -m tools.places approach <place_id>` (the streets check runs it too): every way in
   designed, seen, lit, signed and guarded (A1 to A7, town-approaches.md); and `look <place> strip <way id>` for each
   way, read against its storyboard.
7. `look truth <place_id> --sample 40`: the pictures hold against the numbers for this place.
8. `units <place_id>` and `units <place_id> --joints`: every flag mended or accepted.
9. `look <place> probe --all` and `probe --mesh`: nothing open; no door or street point off the main network.
   `interiors <place> check` and `interiors <place> alike`: every room's faults of the hands mended (floaters,
   bleeders, lone things, ruled rows, scale, rugs straddled, books, hangings, kit pieces off the grid) and no copies;
   a room `over_refs` thinned or its excess accepted with a reason.
10. The walk-through, required of every place, run as a loop that runs down:
    a. One FULL walk: `look <place> playwalk` (one tour past every door, stall, station, Hist and quest spot) and
       `playwalk --rooms` (entering views). Read the table's faults first, then every strip and the map; open a
       look at full size only where a strip or the table shows something doubtful, and at each door, stair, bridge
       end and quest spot. Write every issue down in `STATE.md`: what, where, the look that shows it; one about how the
       place is built, furnished or dressed that the 90 per cent bar (`place-system`) does not cure is written under "left at 90"; any other is fixed.
    b. Fix the issues the bar cures. Then recapture ONLY the views that showed them: `playwalk --changed` (the stations near what
       changed since the last walk), or `playwalk <from> <to>` for one leg, `at --stand` for one view, or `stills` for several on one sheet (`place-look`, Many stills and one sheet). Read
       those. A cure that did not take is fixed and its view recaptured.
    c. Close the loop the cheap way when every fix was local: each fix's own views recaptured and read clean,
       `look <place> probe --mesh` showing every door and street point on the main walking network, and the checks
       green. A second FULL walk is owed only when a fix since the last one could reach beyond its own views: a
       structure or ground moved, walks re-routed, or walk zones changed how the mesh joins. A new issue the bar cures: back to b.
    d. Done when the loop is closed that way. An issue that has not moved after several rounds is not chased
       further: it goes under "For the owner" in `STATE.md` in plain English, with where it stands and the look
       that shows it.
    Then `look <place> survey` and
    `look <place> survey --all` (every unit, one call), each tile read. No capture set is made for the owner: he looks in the studio.
11. The promises check is green: `python -m tools.places promises <place_id> --check` passes (the game files' `promises`
    check runs the same): every gathered sentence of the record, its people and its quests has a row, every built row
    its evidence in the place files, every quest state its `states.jsonl` row with its key refs. Look at each state
    once (`look <place> at <its key ref> --state <state>`). For each quest need at the place, write down in `STATE.md`
    how the player is told: the objective's text and target, a map marker, or the line that names it.
12. A place on a source an earlier place uses: `look <place> versus <other>`, the sheet read whole; say what tells
    the two apart.
13. Commit `newworld/places/<place_id>/` and the record change by path. The final build and check come after the
    LAST edit of any kind to the place's files, by `finish` once more: `check` ends with whether the built check is current against them,
    and `python3 -m tools.places handover <place_id>` says it again before returning (exit 1 when not, and the
    consistency stage would refuse the landing). For a stocked place, `handover` also needs `python -m tools.places
    stock reach <place_id>` to flag no row (material reach, region, place class, trade kit; `place-stock`, section 4).
    `handover` also needs the place's time log to have its phase markers (`place-lane`, The time log), no blocker
    owed in a road or walk without its reason (`place-streets`), and no note the owner submitted still open past its
    answer time (`place-change`). A check stands for the files it was built from, by content: one another tree
    built from identical files counts. Before landing, the lane check judges the rows the change made
    (`tooling/check_my_place.sh <place_id>`, the same command a place agent runs after each hand change; place-change,
    Finishing a change): every `FAIL` it prints is mended, a finding marked main's is left to the change that made it.
    A place's first landing, and one that takes in a world cell it did not carry, runs the whole `draft check` of step 1 in
    `make land`, written with the places that share its cells or whose walking mesh or ground joins its own: have it PASS on the
    committed files first, since a cell two places both change stops every place's write once on main. `make land` judges
    what the branch changed (`python -m tools.places.draft.whole <place_id>` asks the same): a line that starts `main's:` is
    a finding main has too, or a neighbour whose own build fails on main: leave it to its owner and land. `build failed: its
    neighbour <place>` is this branch's rows breaking that neighbour: mend them. A broken link written by a neighbour's own
    record is printed as `written by another place's records` and never counts against this place. `make land` also asks the build's own
    questions of a changed place's stock (`python -m tools.places.stock.rules --stops origin/main <place_id>`, seconds): each
    row's owner is one the build knows, and its chest stands there and opens. Ask it before landing whenever a chest, a table
    laid with goods, a person or a stock row changed.
    The place's game files and its built checks run after landing, in the shared test, which cards a red back to the
    lane that made it; `tooling/check_my_place.sh <place_id> --whole` (under job_guard) makes and checks them in the
    worktree, the tool choosing the places (those whose files changed, plus Helstrom and outpost m6 when shared build
    or check code changed) and printing the table the game files are judged on; every row must be ok before handover.
    The place goes to `place-people`.
14. The walk in the game (`place-walk`), the place's tree laid by the bench: its faults come back here and are
    mended by the table below, each re-checked by a still from each stand it was judged from, until a walk is clean of what the 90 per cent bar
    (`place-system`) cures in the built place, and of every fault of anything else; after the deploy, one whole walk.
    The place's talk is not part of the walk: it is reviewed off the game (talk-write's loop, step 6, and
    `python -m tools.argonia_world.talk_check --place <place_id>`, which the lane check runs on every talk change).

## Accepted findings

Before the walk, a check's number alone makes no work: a finding is cured only where it stops the player, is plainly
broken at a glance, or is a door that departs from its maker's sitting relative to its building (its depth in the
wall, its width, its proudness and its overlap are its maker's, and are faults only where ours differ). Headroom and
a great building's larger doors (the Xanmeer's) are no work; whether a doorway is blocked is judged by the walk, and only a badly blocked one is cured. Any other
finding is accepted after looking, as below.

A finding that is right as built after looking is accepted with what was seen (a reason of at least a sentence),
shown apart and never failing. An accepted entry or an owed row (`footing_owed.jsonl`, `doors_owed.jsonl`,
`glaze_owed.jsonl`) lives only as long as its finding: a change that moves, raises, seats or removes what one names
deletes that entry or row in the same commit, and `tooling/check_my_place.sh <place> --whole` is run on the change
before handover so every entry it calls stale is deleted then (`python -m tools.places.owedlist drop …` for an owed row):

- a game files check's (`overlap`, `doors`, `clear`, `nordic`): `place.json` `draft.accepted_checks` `[{check, ids, why}]`;
- a unit's flag: `draft.accepted` `[{unit, flag, why}]` (`place-site`);
- a probe fault (`draft check` reads the same rows): `draft.accepted_faults` `[{id, fault, why}]` (`place-look`).

Every accepted finding is recorded only through `python -m tools.places accept`, which stores its still in `~/.argonia/state/accepted-stills`; never write an accepted row by hand or keep a still anywhere else.

## A failure

Whether a reach failure is real is read from `python -m tools.places reach` and the island report, never from a walk in the game (`place-walk`, "Reaching a thing").

Each failure's full list is in `out/places/shards/<place_id>/check_failures/<check>.txt`; `check <place_id> --reach
[person]` says what is cut off from what. Its distances are game units, written down with their metres
([place-system](../place-system/SKILL.md), The working method). Mend it at its cause, by the skill that owns it:

| Failure | Skill |
|---|---|
| `plan` faults | `place-plan` |
| a building that holds nothing, a shut shell, a trade with no building, a door shut by day that should be open | `place-design` |
| a front, a yard, grass on a street, a way in that reads shut | `place-streets` (Doors and fronts) |
| a door's leaf, frame, fit, pair, arrival or the name it shows; the draft check's door findings (14d); the `doors` check | `place-doors` |
| a room unlike its outside, an arrival facing a wall, outside showing through | `place-rooms` |
| a sign or banner fallen or hung wrong | `place-signs` |
| a thing on its rim, in the air, in a row or a mirrored pair | `place-grounds` (Things outdoors) |
| `seat`, `footing`, `land`, `clear`, `nordic`, `levelled`, floating or buried pieces, unit flags | `place-site` (and `place-look`) |
| `overlap` with something added, moved or pruned | `place-adapt` |
| `streets`, `navmesh`, a door's navmesh link, reach | `place-streets` |
| `rooms`, room names | `place-rooms` |
| `people`, `services`, `spacing` indoors | `place-npcs` |
| `jail` | `place-law` |
| `spacing` hostile, depth of a quest thing | `place-story` |
| lights, lanterns | `place-light` |
| sap, stations | `place-grounds` |
| `primitives`; `interiors check` faults of furnishing | `place-interiors` |
| `interiors check` `off_grid`, a kit room's joints | `place-kit-rooms` |
| a room that does not fit its building, its cell's light, water or public flag | `place-rooms` |
| `promises`, needs | `place-story`, or `place-stock` for a promise of what the place holds |
| `stock`, `stock reach` | `place-stock` |

A finding beyond the checks is weighed by what the player would notice.
