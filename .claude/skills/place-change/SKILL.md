---
name: place-change
description: Change a drafted place one thing at a time - the thing that was asked about moved, added or taken away with all that belongs to it (tools.places thing), what it leaves made good, what is in its new spot making way, and every other thing of the place left byte for byte as it was, a hand's placement above all; cure a fault as our other places already do the thing; hold other drafts for the owner to compare; and make the change into what is built of the place, its parts alone (tools.places built edit). Use for every change to a place after its first draft; the owner's notes are place-notes'.
---

# Change a drafted place

Step 12 of the place path ([place-system](../place-system/SKILL.md)). The agent that drafted the place makes its
changes (the lead continues it); a change is as narrow as it can be correct. The owner's notes and his studio edits are read,
answered and closed by [place-notes](../place-notes/SKILL.md).

What is built of a place stays as it is built: its rooms, streets, people, stock, street blocks, walking meshes and models. A change is
of the thing that was asked about: that house, that table, that lane, that person. What belongs to it goes with it, the space it leaves is
made good, and what is in its new spot makes way. Its neighbours stay exactly as they are, in the same room and the same street too,
whatever has changed since in a tool, a table or the world.

## One thing changed

| What is asked | The command |
|---|---|
| A thing moved or turned: a house, a stall, a lamp, a table | `python -m tools.places thing <place> move <thing> --to x,y` or `--by dx,dy`, `--turn degrees`; a thing of a room with `--in <Room>` |
| A thing taken away | `... thing <place> remove <thing>`; `--rooms` takes out the rooms only its doors led to |
| Another of a thing that stands there, or a piece by its form | `... thing <place> add --like <thing> --to x,y` or `--base <plugin:form>` |
| A lane or path moved, laid or taken up | `... thing <place> move way:<id> --line "x,y x,y ..."`, `add way:<new id> --line "..."`, `remove way:<id>` |
| Somebody's spot moved, or somebody gone | `... thing <place> move person:<id> --to x,y`, `remove person:<id>`; somebody new is `place-npcs`' |
| Some things of a room's or a street's furnishing changed, added or dropped | their rows in its list, then `python -m tools.places furnish <place> --rooms <Room> --things a,b --write "<why>"` (`--spaces <space>` for a street): those rows are placed among all that stands (`place-interiors`) |

Each takes `--why "<who asked, and what for>"`. The order of work:

1. `thing <place> what <thing>` lists what goes with it and what only touches it. Read the list: `--with a,b` and `--without a,b` put it
   right. A house takes its doors with both sides of each pair, its lamps, signs and what leans on its walls, the paint under it and
   the spots of the people who stand at its doors; a table takes what lies on it and the seats drawn up to it; a lane takes what stands along
   its verge and the walkers' stops on it, for the stretch whose line changes and no more.
2. The same command with `--dry` says what would change. A wall, a lane or a doorway in the new spot, and the edge of a terrace or a floor on the way there, stops the
   move and is told: choose another spot. A loose thing there goes to the nearest free spot, and a thing of a room that has no
   room where it was asked goes to the nearest free place, each told with how far.
3. Without `--dry` it writes the files and makes the change into what is built. It prints each part that moved: a part that you cannot
   explain by the change is a fault of the tool, to be cured before you go on. `--files` leaves the files alone changed, for several
   changes that are to be built together.
4. Look at the thing in its new spot and at the space it left (`place-look`), then commit.

Every other command over a built place writes only of what its call says: anything else it would have changed is put back and told, and
the call fails. A whole room, street or place is laid anew only where the owner asked for that very thing: his words are quoted in
the call (`--why '... "<his words>" ...'`, `--write` for `furnish`, `--asked` for any other command). A better tool, a new rule or a changed table is
no such ask.

## How a fault of a place is cured

1. **Find where a place of ours already has the thing right**, Helstrom first, then the others. Read its rows, its built records and the stage or
   code that made them. Reading Helstrom changes nothing in it.
2. **Do the same here**, by the same rows or the same stage. Where the same code served both, what it was given here and not there is the
   cause.
3. **Only where no place of ours has it working**, measure how Skyrim does it and do that
   ([decision 0034](../../../docs/decisions/0034-ask-how-bethesda-did-it-and-do-the-same.md)). Ours is then the place the next one copies.
4. **A fault from a walk** is worked with its walker from its trials file (`place-walk`, Trials of a fault's cause).

## By hand in the scene, or by the stage that owns it

A door or a way is moved for reach only as `place-walk`, Reaching a thing, says.

- A pose that only the eye can judge (a piece sunk, leaned, tilted, set flush or swapped) is done by hand in the studio scene and `look commit`
  (`place-look`), by the recipe of the step that owns it (`place-site`, `place-adapt`, `place-story`). After a structure was moved that way,
  `thing <place> follow --why "..."` brings the world's plants back where it stood and clears them where it stands; the owner's own
  saves have it done for them.
- A thing that a room's or a space's list placed is moved or taken out in that list too, so that both say the same.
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
  `--only <id,id>` for the rows you mean to change by the rule, hand-set or not (a door named: its pair both ways). `--whole`, the pass over every
  row, is the first draft's. `add` and `quests` prove their own rows and are always narrow (`streets` is gated like the rest). A second run changes nothing.

| Stage | Run it when | Skill |
|---|---|---|
| `clearance` | a building or a door moved or came | `place-site` |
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

A stage's counts are the whole change. Then the change is made into what is built, as below.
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
- A whole draft of a built place, or of one holding the owner's finalised saves, is refused. It is made only when he asked for that very
  thing: `--force '... "<his words>" ...'`.

## Variants: drafts the owner compares

A place may hold other drafts beside it, `newworld/places/<place_id>@<variant>/`, which the owner opens, edits and
saves in the studio as places and chooses with "Use this version". `python -m tools.places variant list [<place>]`,
`variant use <place> <variant>` (the current draft becomes `previous`), `variant drop <place> <variant>`. A variant
never reaches the built plugin, a gate count or a page: any tool that goes over the places (their people, stock,
records, cells or groups: a navmesh group finding its neighbours too) lists them with
`tools.places.variant.game_places` or `place_folders`, never a glob of `*/place.json` or a listing of the folder
(`pytest tools/tests/test_places_variant.py` fails one). A second way of drafting a place for him to compare is made as a
variant, never over the place.

## Making the change into what is built

`thing` does this by itself. After a change made in the scene, in a list or by a stage it is a command of its own.

A place's record, `newworld/built/places/<place>.json`, says of each part what is built: `room:<Room>`, `street:<space>`, `outside:<x>,<y>` (a cell),
`ground:<x>,<y>`, `mesh:<...>` (walking meshes), `block:<square>`, `joined:<square>`, `person:<id>`, `stock`, `boats`, `place`. The parts themselves lie in
one store every tree and the play machine's update read. Changing the files changes nothing that is built until the edit is made:

1. `python -m tools.places built changed <place>` prints what the files say that is not built, thing by thing, and the command that builds it.
   Read the list: a thing on it that you did not mean to change is put back in the files first.
2. `python -m tools.places built edit <place> <part> ... --why "<what it is for>"` makes those parts. `--changed` in place of the parts takes all
   the files say. The edit is refused while the files say more than the parts asked for. It makes the parts, the walking mesh of the
   rooms and cells the change touches with the edges beside them, the street block of a changed kit piece and the joined square a changed
   thing stood in; a neighbour that carries a cell it reached has that cell in its own record. It prints every part that moved: a part
   you cannot explain by the change is a fault of the tool, to be cured before you go on.
3. An edit that brings a problem builds nothing and prints it: mend the files and give the command again. `--keep-going` accepts a problem you have
   judged, each printed.
4. A walking mesh, a street block or a joined square that is itself at fault is made again by name: `built edit <place> <part> --again --why "<the fault>"`. Any
   other part is made again with none of its files changed only on the owner's ask, quoted in `--why`. A better tool serves what is made from
   then on.
5. Commit the place's files with its record and its edits (`newworld/built/places/<place>.json`, `newworld/built/edits/<place>.jsonl`), all in one commit. The next
   write of the game files reads the record; nothing is made at an update.

`python -m tools.places built check [<place>]` (seconds) fails on a part that differs from its record with no edit, and on files that say what is not built.
A stored part this machine lacks comes with `built fetch <place>`. A rebase in which main changed the same place: `tooling/land.sh` makes your edits over
main's (`built over`); by hand, take main's record and give your edit again.

An edit of the world never changes a place. Where a world edit was ordered at a place and a plant of it now stands in a walk or a doorway, the place's
`clear`, `streets` or `doors` check says so; it gets its clear row by hand, and that is an edit of the place like any other. A clear row takes the one plant or rock it is written for
and nothing further, and each world thing is cleared by one row. The ground under a place never moves
(`world-build`); the place's own ground is its own patch (`land.jsonl`, `paint.jsonl`), and `built edit <place> ground` makes the cells it covers.

## Finishing a change

`look <place> commit` seats again every door whose surround the session changed (a shell or doorway swapped, added,
moved or raised whole), each the leaf of the frame it now stands in at that frame's maker's pose, and fails naming
any door no maker's pair decides. A batch or a rebase never writes a door row from its own older copy: the draft
check fails a door row set back to what main had before it changed it; take main's row and make the change on it.

The order of a change's checks:
1. Before starting, take main: `git rebase origin/main`.
2. After each hand change, its edit made (above) and then the lane check's own place step: `tooling/check_my_place.sh <place>` (the rows your branch
   changed since main and the rules they reach: seat, lights, signs, ways, doors of the rooms whose doors
   changed, rooms (each thing of ours in a changed room on a real surface and cut into nothing, by its
   triangles: cured by the room's `settle`, `place-look`, Settling a room), life, glaze, promises). Each `FAIL` line is yours: mend it before the next change. A line marked main's
   is not yours and never blocks; it is carded to the change that made it. Run it whether or not the blackout trial is
   on: it is your look at your own work, not a gate. `--only <rules>` runs rules over the
   whole place when you want a wider look.
3. `make land GATE_BASE=origin/main` (it runs step 2 again, with the other quick steps) and `tooling/land.sh
   <worktree>`. The lane check runs `built check`: a place whose files say what is not built does not land. The checks of the
   written game file run after landing, and a red there comes back to you as a card. `tooling/check_my_place.sh <place> --whole` (under job_guard)
   writes the game file in your worktree and runs them there when you want them first; it is never a step of landing. The tests are
   listed by kind of change in docs/design/what-your-change-is-tested-on.md.

A place check on tooling behind main's is refused with `git rebase origin/main` before it queues. The commit message
names the cards the change fixes and, for a cure, its lines ([the gates](../../../docs/design/gate.md), What a commit names).
