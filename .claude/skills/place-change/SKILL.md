---
name: place-change
description: Change a drafted place narrowly - by hand in the studio scene or by the one stage that owns the change, on the place files as they stand, never moving what a hand placed; cure a fault as our other places already do the thing; hold other drafts for the owner to compare; and bring a place level after a world rebuild. Use for every change to a place after its first draft; the owner's notes are place-notes'.
---

# Change a drafted place

Step 12 of the place path ([place-system](../place-system/SKILL.md)). The agent that drafted the place makes its
changes (the lead continues it); a change is as narrow as it can be correct. The owner's notes and his studio edits are read,
answered and closed by [place-notes](../place-notes/SKILL.md).

## How a fault of a place is cured

1. **Find where a place of ours already has the thing right**, Helstrom first, then the others. Read its rows, its built records and the stage or
   code that made them. Reading Helstrom changes nothing in it.
2. **Do the same here**, by the same rows or the same stage. Where the same code served both, what it was given here and not there is the
   cause.
3. **Only where no place of ours has it working**, measure how Skyrim does it and do that
   ([decision 0034](../../../docs/decisions/0034-ask-how-bethesda-did-it-and-do-the-same.md)). Ours is then the place the next one copies.
4. **A fault from a walk** is worked with its walker from its trials file (`place-walk`, Trials of a fault's cause).

## By hand, or by the stage that owns it

A door or a way is moved for reach only as `place-walk`, Reaching a thing, says.

- A thing to move, turn, sink, prune, add or relabel is done by hand in the studio scene and `look commit`
  (`place-look`), by the recipe of the step that owns it (`place-site`, `place-adapt`, `place-story`).
- A thing that a room's or a space's list placed is moved, swapped or taken out in that list, and `python -m tools.places furnish <place> --rooms <Room>` run
  (`place-interiors`): a hand's change to such a row goes back at the next run.
- A raise or lower of a seated thing (a door on its house, a box on a deck) is the seat's own `dz`: the studio's lift
  handle and Up and Down buttons write it in every seat mode, so `python3 -m tools.places seat <place_id>` keeps it.
- A piece that must lean (a boarding plank from a dock to a deck, a fallen beam) is tilted, not sunk: select the piece
  (the Pieces switch on, or a second tap inside its unit), then Tilt forward or back and Roll in Move a little, or type
  Tilt°, Roll° and Turn° (the record's own X, Y, Z angles); the agent's hands are `look tilt|roll <piece> deg`. Set the
  turn first so its length points from one end's landing to the other's, then the tilt as asin(height difference /
  length), then the height so both ends rest on their surfaces; a section through it shows each end on its deck.
- A structure (a house with its porch and door, a ship with its masts, a tent with its bedding) is moved, turned or
  raised whole as its unit, one `unit.move` that carries its doors' arrivals, its people's spots and its quest spots
  (`docs/design/place-studio.md`, Units). A piece the unit rule leaves out or takes in wrongly is put right with the
  piece's `unit` (Add to this unit, Take out of this unit), never by moving the pieces one by one.
- A carried building's doors stay its maker's leaves at the maker's pose through every change: a move, turn, sink or
  scale takes them with the unit, a new room only re-points the pair (both ways), and no swap or prune removes one;
  what each change does to doors is [place-doors](../place-doors/SKILL.md), What a place change does to doors.
- A person's spot is moved by dragging the person in the studio (or the stop's Put on map): a stop naming a bed or a
  station moves that thing and every routine naming it follows; a routine is never edited to chase a moved bed. A
  person dropped on a raised platform, deck or stair stands at its height on the walking mesh there, not on the
  ground under it.
- A world tree that stands wrong (too high, sunk too deep, in the way) is moved by Move this tree, which makes it the
  place's row (the world's one cleared there); its note names its type and measured sink, and `notes` lists tree
  notes by tree type against the placement rule's sink. A depth the owner corrects on several trees of one type is a
  change to how that type is seated (`world-plants`, How deep a tree stands: the placer's trunk-base seat for
  a trunk tree, the sink window only for a kind without a trunk), never a hand fix tree by tree.
- In the studio a thing slides along the ground by its middle handle, along one axis by E–W or N–S, up or down by
  Height alone; a nudge of 1, 10 or 50 units is the panel's Move a little.
- A rule's output is changed by its stage alone: `python3 -m tools.places draft <stage> <place_id>` changes only the
  rows the stage owns, leaves every other row byte for byte and prints the rows changed per file.
- On a place hands have worked on (any file in `agent-edits/` or `edits/`) a stage is narrow: it adds what is new
  and leaves every standing row as it stands, naming in one line per file the rows it would have changed. Give
  `--only <id,id>` to have those rows derived afresh, hand-set or not (a door named: its pair both ways), or `--whole` for the first-draft pass over every row (a row a hand
  placed still stands as the hand left it). `add` and `quests` prove their own rows and are always narrow (`streets` is gated like the rest); `refresh`
  runs `clearance` whole, as the world moved under the place. A second run changes nothing.

| Stage | Run it when | Skill |
|---|---|---|
| `clearance` | buildings or doors moved; the world's plants were placed again | `place-site` |
| `add` | `draft.add` changed | `place-adapt`, `place-rooms` |
| `names` | who lives or works in a room changed; `draft.room_names` changed | `place-rooms` |
| `people` | the people source or the promises changed; a person has no fit base | `place-npcs` |
| `jail` | the law, the jail room or its door changed | `place-law` |
| `lights` | a station was added; a room's lights changed | `place-light` |
| `stations` | the record promises a station the files lack | `place-grounds` |
| `hang` | trees round a Hist moved, turned or were swapped | `place-light` |
| `sap` | a Hist was added, moved, swapped or died | `place-grounds` |
| `bare` | a deck, stair, fire set, bedroll or sap pool was added, moved or swapped on the ground | `place-grounds` |
| `primitives` | kept or pruned pieces changed what a collision box touches | `place-site` |
| `quests` | a quest placement at the place was added or changed | `place-story` |

Then verify what the change reaches (`place-check`): a hand change to a structure, a door or the ground is followed
by the build and its checks; a stage's counts are the whole change.
After each hand cure of one class of fault, `python3 -m tools.places check <place_id> --only <check>` (a streets, sight-line, parity or
overlap cure: the one check, not the whole) shows whether it is cured; the full check runs once at the end.

## A hand's placement is authoritative

- A row a committed agent edit (`agent-edits/`, place.json `agent_saves_applied`) or an owner's finalised save
  moved, turned, sank, dropped, added or edited stands as the hand left it after every stage. A stage that would
  write it otherwise logs one line per row (`<row> (<file>) is placed by hand (<whose edit>): kept as the hand left
  it; the stage would have ...`): look at the row and decide which is right.
- A stroke on an added thing rewrites its `draft.add` row, so the `add` stage places it there.
- The `add` stage places a new row and copies its room; over what stands it changes only what its row now says. A
  room it copied keeps every row as the hands left it (a row that newly drops or strips a piece takes that piece out;
  a row naming another cell or cut copies the room again; a row that newly leads into a room a hand added takes it on as it stands, only pairing its doors); a door's landing, heading and arrival set by
  hand stay (what a carried arrival must be is [place-doors](../place-doors/SKILL.md)'s, The arrival), and a spur path that stands stays (a line says where the stage would differ). It takes out only a row,
  room or spur whose id proves it made it from a `draft.add` row that is gone, by name. A rerun with nothing new
  changes no byte.
- `look <place> release <row id> [--space <space>] -m "<why>"` gives a row back to the stages. An owner's row is
  never released by an agent.
- An owner's row is changed by an agent only to answer him: his note asks for it ("you should fix ..."), or the lead
  decides it. Commit those strokes with `look commit --answers <note id>` (or `--lead "<decision>"`); the studio shows
  him each as changed in answer to that note. Any other stroke on his rows is refused.
- An edit made straight in a refs file is no hand: every placement goes through `look commit`.
- A whole draft on a place holding the owner's finalised saves is refused; it needs `--force "<why no stage can be
  correct>"`, once, with the reason in the commit. A whole redraft only when a narrow change cannot be correct.

## Variants: drafts the owner compares

A place may hold other drafts beside it, `newworld/places/<place_id>@<variant>/`, which the owner opens, edits and
saves in the studio as places and chooses with "Use this version". `python -m tools.places variant list [<place>]`,
`variant use <place> <variant>` (the current draft becomes `previous`), `variant drop <place> <variant>`. A variant
never reaches the built plugin, a gate count or a page: any tool that goes over the places (their people, stock,
records, cells or groups: a navmesh group finding its neighbours too) lists them with
`tools.places.variant.game_places` or `place_folders`, never a glob of `*/place.json` or a listing of the folder
(`pytest tools/tests/test_places_variant.py` fails one). A second way of drafting a place for him to compare is made as a
variant, never over the place.

## After a world rebuild or single-thing edits

The ground under a place never moves (`world-build`, section 6, Ground moved under a place); the place's own ground changes only by its own patch
(`land.jsonl`, `paint.jsonl`, its carried ground), made here and laid by its build. A place is brought level only for what an ordered
change of the world moved under it: plants placed again by a patch, a road's pieces, a navmesh rule, or ground whose move was ordered.

A green world run in the main tree levels every such place itself (`rebuild.level_places`) and commits the place files that changed
(`world run: places brought level with it`). A place it prints under `NOT ALL`, and every such place after a run outside the main
tree, is brought level at once by the run's owner. A place lane never inherits this work: its lane check prints anything left as main's,
and the run's owner cures it. By hand, only the main tree and a lane level a place, in this order:

1. **See what moved.** `python3 -m tools.places worldparts <place_id>` prints the world records that moved under the place. Where it prints
   none there is nothing to do.
2. **Ask whether it was ordered.** Ground that moved with no order is put back (`world-build`, as above). Where the two world files show that neither the ground nor the
   things under the place moved, the place's copy of the ground was old: its rows stay, and a lane takes main's
   level copy (`refresh.take_main_ground`).
3. **Take main first.** A branch older than the world run that wrote the world file is refused before any build with "rebase on main":
   rebase, then go on.
4. **Level it.** `python3 -m tools.places refresh <place_id> ...`, under the job guard, extracts the ground bundle again, runs the
   `clearance` stage, then builds and checks. Of the rows it meets:
   - the stage's own clear rows are made again;
   - an agent's hand clear row keeps its own spot clear and nothing further: while a plant of its base stands within 64 units it clears that
     one; when none does, the row stays as the record of the spot, and what now stands inside the old plant's footprint (3.7 m at most) gets a
     row naming it, which goes again with its plant. For a sightline, every world thing now standing in the lines of an approach landmark
     finding is cleared with the same reason. Each is printed. The owner's rows are kept as they are;
   - each world thing is cleared by one row;
   - no row of the place is moved. Each of the place's own free rows, up off the ground, inside a world thing now placed elsewhere (a rope
     or lantern in a tree, a fern on a rock) is printed as OWED: look at it, and where it hangs in the air give it something to stand on or
     hang from, or take it out by hand;
   - the place's own carried copy of a moved plant stays where the hand put it.
5. **Read the rows before they are committed.** Levelling changes `clear.jsonl` alone: any other row it changed is a fault of the
   tool, and is put back. Count the clear rows by their reason against the rows before it: one hand's reason on many new rows, or a row
   beyond the place's own cells, is a fault too, for it takes the world's plants and rocks from ground the place does not stand on and its
   walking mesh no longer meets the world's. Then build each place it changed with `python3 -m tools.places build <place_id> --no-write`,
   and commit only when every plan ends with no problem.
6. **Commit the rows it changed.** The draft clear rows committed are the stage's own, as
   `python -m tools.places draft clearance <place> --whole` writes them on this tree's files (a second run changes nothing), even where many
   drop. A `clear.jsonl` that another run or tree left uncommitted is made again by the stage, never committed.
7. **Read the checks.** A plant the world now puts in a building, a walk or a doorway that the stage does not catch shows in the `clear`,
   `streets`, `doors` or `navmesh` check, and gets its clear row by hand. The draft check fails a row that says "inside a placed
   footprint" while its plant stands farther than any rule of the stage reaches from every placed thing and street. A built plan
   that the refresh did not take in is left out of the plugin's write and printed, until that place is refreshed.
8. **The streets and the ground.** `python3 -m tools.places draft streets <place_id>` and the refresh again where pieces or doors moved or the
   `streets` check lists a point off the network; `python3 -m tools.places ground-check <place_id>` passes once the world file is on the
   play machine (`world-build`, section 7, step 3).

A place still behind stops the play machine's update (`world-build`, section 7, step 3).

After edits of single placed things, `tools/newworld/rebuild.sh plan` prints each place they reach.

What a change makes again is narrow by itself; never force more. A build or check that redoes more than the change reaches is a fault of
its key, cured at the key ([staleness](../../../docs/design/staleness.md)), never by `--force`.

## Finishing a change

`look <place> commit` seats again every door whose surround the session changed (a shell or doorway swapped, added,
moved or raised whole), each the leaf of the frame it now stands in at that frame's maker's pose, and fails naming
any door no maker's pair decides. A batch or a rebase never writes a door row from its own older copy: the draft
check fails a door row set back to what main had before it changed it; take main's row and make the change on it.

The order of a change's checks:
1. Before starting, take main: `git rebase origin/main`. When main holds a world run your branch lacks, the lane
   check says so in its first second; after the rebase run `tooling/job_guard.sh run <name> -- ~/.argonia/bin/heavy python3 -m tools.places refresh
   <place>` and commit what
   it changed, so your rows stand on the world they will land on.
2. After each hand change, the lane check's own place step: `tooling/check_my_place.sh <place>` (the rows your branch
   changed since main and the rules they reach: seat, lights, signs, ways, doors of the rooms whose doors
   changed, rooms (each thing of ours in a changed room on a real surface and cut into nothing, by its
   triangles: cured by the room's `settle`, `place-look`, Settling a room), life, glaze, promises). Each `FAIL` line is yours: mend it before the next change. A line marked main's
   is not yours and never blocks; it is carded to the change that made it. Run it whether or not the blackout trial is
   on: it is your look at your own work, not a gate. `--only <rules>` runs rules over the
   whole place when you want a wider look.
3. After an edit of code that makes a place's outside walking mesh, say `meshcode bump` or `same`
   ([what a stage reads](../world-build/keys.md), The keys of tools, checks and binaries).
4. `make land GATE_BASE=origin/main` (it runs step 2 again, with the other quick steps) and `tooling/land.sh
   <worktree>`. Nothing is built before landing: the place's game files and every built check run after it, and a red
   there comes back to you as a card. `tooling/check_my_place.sh <place> --whole` (under job_guard) builds and checks
   the place in your worktree when you want the built checks first; it is never a step of landing. The tests are
   listed by kind of change in docs/design/what-your-change-is-tested-on.md.

A place check on tooling behind main's is refused with `git rebase origin/main` before it queues. The commit message
names the cards the change fixes and, for a cure, its lines ([the gates](../../../docs/design/gate.md), What a commit names).
