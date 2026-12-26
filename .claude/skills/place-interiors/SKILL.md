---
name: place-interiors
description: Furnish and dress a place, the whole recipe - its rooms, of every kind the game holds (a home, a shop, a court, a temple, a ship, a wreck, a ruin, a Xanmeer, a mine, a lair, a cavern nobody built), and its streets, squares, yards, stalls and arcades - the whole place planned first, every room's list written to Skyrim's amounts and kinds before the first is placed, all of them placed by one resumable command (tools.places furnish) that checks, counts and states the figure, and a random sample read cold at the end. Routes to one reference per family of kinds and per starting point. Use when any place, room or space is to be furnished, refurnished or dressed, a wall reads as one colour, a seat or idle spot is wanted, or an invisible wall is judged.
---

# Furnishing and dressing a place

What each room and each space of a place holds, for its use and its people, is written down for the whole place; one command places all
of it by code, and a room is right at its first placing. Nothing is placed by hand, thing by thing.

    python -m tools.places furnish <place> [--from <the builder's folder of room folders>] [--write "<why>"]

The command goes through its steps in order and keeps each under what it read. Where a step wants something of its author it stops, and its last
line, `NEXT:`, is the one thing to do; do it and give the same command again. (`python` in these skills is `~/.argonia/venv/bin/python`, in the kit's checkout too.) It ends at a place whose rooms and streets are at Skyrim's figure.

Step 9b of the place path ([place-system](../place-system/SKILL.md)). This skill owns the rooms, the
[streets and spaces](references/streets-and-spaces.md) and the command. It relies on, and never repeats:

- [what goes in a room](../../../docs/design/room-programme.md): the questions a whole place answers, whose culture a room is, the plan's form;
- `place-design` for what each room is for and gives the player; `place-people` and `place-npcs` for who uses it;
- `place-rooms`, `place-kit-rooms` and `place-kit-interiors`: the shells, their doors, and which cells make one place;
- `place-grounds` for bare ground and seams, sap, small life and stations; `place-light` for light and fire, `place-stock` for what containers and traders hold, `place-signs` for banners and signs,
  `place-story` for quest things.

## Furnish a place

**Who writes.** The builder of a room or a space writes its list while building it, since what stands there and what is built decide each other.
Whoever is told to furnish a place writes the lists that are not there, all of them, in one sitting. Work in a worktree of your own, one run in it at a time
(a second agent's rooms go in a second worktree); the [ledger](../rulings-ledger/SKILL.md) has the list's sections on kit interiors, on kit exteriors and on furnishing and dressing.

**Where.** Writing needs none of the game's files: steps 1 to 3 may be done in a cloud session, from the place's
`newworld/sources/furnish/<place>/targets.json` and the kit's shape table, with `--only lists`. Placing runs where the game's files are, under
`tooling/job_guard.sh run furnish-<place> -- ...`; its heavy parts ask the machine for room themselves.

1. **Before.** The rooms are in the place's files, with their light and fires (`place-light`, The fittings already there), each has its row in the
   programme (`python -m tools.places programme room <place> <room>`: who lives, works and visits there, its services, quest spots, law,
   what it gives the player, and `whose` it is), and its people have their households. A room with no row goes to `place-design` first.
2. **The whole place, planned.** In the place's `design.md`, before any room of it: a few lines to each building by
   [what goes in a room](../../../docs/design/room-programme.md) (The whole place first) and by its family's reference below. Say whose each room is and
   what is done there, which part each activity has, what a visitor sees first, what the player finds and where (the counter with room in front of
   it, the teacher's floor, the locked chest in its corner, the book on its shelf), what tells the owner's story in each room, and how two like
   households differ. A room a faction, an office or a faith runs shows two or three of
   [its owner's signature things](../../../docs/design/whose-room-it-is.md) where the eye goes first; a front shows the front alone. A present user
   the record does not say is taken from its creatures and its owner, and written down with the source. The key overall views of a new place have a
   [study](references/studies.md) each, made once; every room and space is brought to their detail.
3. **Every list, before the first is placed.** The command measures each room (`targets`) and writes a brief for each that is short, in
   `out/places/furnish/<place>/briefs/<Room>.md`: whose room it is, what stands there already, and how much of what such a room of Skyrim's holds: square
   metres of floor under furniture, metres of wall used, pieces, hung and small things, the kinds it must have, and what lies beside each.
   Write each list from its brief by its starting point's reference (below) and to its counts, with the room's plan drawing open (the kit's `check.py --plan`): a counter
   or a plinth its builder made in the shell is in no record, and no second one is listed over it.
   - the defining pieces first (the bed, the hearth's table, the counter, the bench), then what stands with each, then the walls, then the stores; what
     the player is given is among the first;
   - in groups, as the brief's "beside" says: a table with its seats and what is laid on it, a chest at a bed's foot, a bench with its tools and its
     half-done work; one arrangement in each room that a stranger could read;
   - a kind the room truly does without is said with its reason, in `without`. No room is passed as bare by its use: a pit, a hold, a cellar and a
     cave have Skyrim's figures too;
   - small things to the count and not past it: too many read as litter and cost draws;
   - what the room is known by (a sluice's grate, an altar, a founder's chair) in `left_free`, so that nothing hides it;
   - no two rooms with the same list. What a neighbour of the same trade has differs by who he is.
   A thing that wants a spot on an open floor or a crowded wall is asked for with `--spot`, never guessed at; before a list is
   added to, `--spot free` tells all the floor and wall the room still has, in one go.
   Write what the room is known by, all its groups and what the player is given; `--fill` then brings a list that is still short to its count, with what its trade
   and its kind of house have more of, on free wall. Read what it wrote and give each row this household's own `why`, or another thing.
   A bed, a seat, a chest and a work place each have 0.91 m of free floor before them, and a way to it, in the list itself.
   `lists` then refuses a list where one has not, a thin list, a word nothing answers to and a near copy, each with what to write, all in one reading. Cure all of it, in
   every room, and give the command again: a list you have not touched is not read again.
4. **Placed in one run** (`place`). The run finds each thing's place in the room's free space from the real triangles, by the relation its row says, sets
   out its goods, proves the ways and writes the rooms that are clear. It never writes a room emptier than it stands. What it says is answered once, all of it, in the lists:
   - a row left out says why, and beside it how much the room is still short (`--why` says it again): `--fill` takes the refused rows out and writes as much
     of other things on wall that is free where the run stood everything;
   - `to mend` is a bed or a work place with no spot: give it another wall, or take away what the list itself put in its way;
   - the same refusal in a second room is the tool's fault. It is cured in `tools/places/placing`, with a test, and proved in another
     room (agent `placing-tool`), never written round in room after room.
   A room short of an amount, or without a thing that `must` stand because one that need not is in its place, is put right and placed once more by the run
   itself: so `must` is for the bed, the work place and what the player is given, and for nothing else. Before a room is written its walking mesh is cut, and what
   shuts a bed or a seat off from the way in (a desk at a stair's head) is left out, or steps aside to the nearest free place where it must stand. A second placing by you is for the rooms to mend: `--why` and
   `--spot free` first, then every row told of changed at once, and no other. A third means the list asks for more by name than the room can hold: what
   its people can do without comes off it.
   Then the game's own rules are asked of the rooms as they stand (`move`): a chest nobody can open, a bed with no side to get in by, a thing in a doorway or
   cut into another goes to the nearest free place, with all that lies on it and the seats drawn up to it. It is never looked for by hand: after any change to
   a room, a door or a rule, `furnish <place> --rooms A --only move` finds and moves what is in the wrong. What it says has no free place wants another wall in its list.
5. **What follows** (`follow`): stock rows for each chest and loose thing, lamps to Skyrim's number, what would fall or hangs on nothing taken up (what a record or the stock speaks of is told, never taken), shelves with
   nothing on them, beds over a flame, a new bed given to whoever slept in one that is gone, things under water, the programme's gifts, and anything through a wall of its room
   (`placing walled`), whoever or whatever stood it there: its room alone is placed again by the next `furnish <place>`. Each fault is cured in the list, the record or the piece. A thing moved by hand in `refs.jsonl` goes back at the next run: a move is a change to its row.
6. **The count** (`count`) measures the rooms again and states the place's `furnishing`: the share of its rooms at nine tenths of Skyrim's middle. A room under
   it is told what to add. A room at it is finished and is left alone.
7. **The streets and spaces** (`ground`, `streets`, `view`): one list for the whole place, one run, one measure
   ([streets and spaces](references/streets-and-spaces.md)); the place's `dressing` is stated. A place no kit built says its spaces first, in its `yards.json`.
8. **Check and commit** (`check`): `check_my_place` on what changed, and each builder's list pushed, as it was placed, to its city's branch of the kit's
   repository, so that the next run starts from it. Commit by path the place's files, its stock, `newworld/sources/furnish/<place>` and its figures, together; land.
9. **The sample, once, at the end** (`sample`, `read`): one room in eight and one street or space in eight, at least three of each, drawn by the place's name, a room
   from three views. One `inspector`, told only what kind of place it is, reads them tile by tile and writes each fault as a row. A fault seen there
   stands in rooms nobody looked at too: it becomes a check in code that runs over every room of every place, with its test, and is cured where it was
   made. Matters of taste are `left`, with the reason. There is no second sample and no round for taste.

No still is taken before step 9, and none decides whether a room is done. While a run goes, no list, word table, goods table or code it reads is edited and the
worktree is not rebased: the step then says `changed while it ran` and is run again.

| Wanted | The call |
|---|---|
| some rooms alone | `furnish <place> --rooms A,B` (no sample) |
| the rooms or the streets alone | `--part rooms`, `--part streets` |
| the lists read, and nothing placed yet | `--only targets`, then `--only lists` till it passes |
| to see what would come out, nothing written | `--dry` |
| one step again | `--step <step>` and what follows it; `--only <step>` that one |
| a thing nobody can use, or that blocks a door or cuts into another, moved to the nearest free place | `--rooms A --only move` |
| why a room is short: what it wants, each row left out and the reason | `--why --rooms A,B` |
| where a piece can stand with the whole list in the room, as `put`s to write | `--spot "<piece>" --rooms A`; for anything at all, `--spot free` |
| a short list, or a room under its figure, filled to its count | `--fill --rooms A,B` (a builder's rooms; a carried room's run fills itself) |
| what a kind of room of Skyrim's holds, and beside what | `python -m tools.places.placing contents "<kind>"` |
| the place finished: rooms and streets, tables, game files, checks | `python -m tools.places finish <place> --rooms-from <folder> --write "<why>"` (`place-check`), which calls this |

**What it may cost.** At most 1.3 placings a room, the place through. Rooms waiting for a third placing, or the same words written into many lists by hand,
are a fault of this recipe or of the tool. It is cured the same day, as a refusal of the command with its test or by rewriting the step above that owns it; a
lesson is learnt when the next place cannot meet the fault, never when it is written down.

## How full a room is

The brief says it. Its figures are the middle of Skyrim's own rooms of the kind (`newworld/sources/life/skyrim_rooms.json`, read by `placing/density.py`), and every
kind has them: a ship's hold, a fighting pit, a gaol, a mine and a cave among them. A room whose use is over is dressed with what was left behind, what fell apart and
whoever came after, as Skyrim's abandoned prison is with chairs, crates, straw and bedrolls. The open middle of a pit, a court or a passage is a way and stays one; the
room round it is filled till the whole reaches the figure. Where Skyrim's own rooms of the kind are as bare, `without` says so (`"floor"` or `"walls"`, with the reason and both figures).

The author writes what the room is known by; the run and `--fill` add what a household or a trade has more of (`fuller.json`: `trades`, `stand`, `hang`), never more than two of a word,
three of a barrel, crate or sack, and more of each in a great room. A store or a hold gets its goods before its clerk's shelves. What stands on a way, in a doorway or at a
stair's foot counts for nothing: the proof leaves it out. Several rooms of one kind short together are the run's fault, cured there and never room by room.

A kind the table lacks is measured before its room is written: every cell of that kind the game has goes into `SKYRIM` in `density.py`, then
`~/.argonia/bin/heavy python -m tools.places.placing.density skyrim --only "<kind>"`, and its row in `fuller.json` says what stands and hangs in such a room, from what those cells hold.
Each room's kind and figures, with `Under` for what is short, are in `~/.argonia/state/furnish-density-<place>.md`, which `count` writes. A room's kind is its list's; where it misleads, the list is mended.

## The families

Every kind of interior the records hold is in [interior kinds](../../../docs/design/interior-kinds.md)
(`python -m tools.places.interior_kinds --write` keeps it true), each in one family. Read the family's reference
before the whole-place plan; it says only what differs for that family. Nothing in this page assumes a hearth, a
bed, a table or a household.

| Family | Reference |
|---|---|
| Lived in: homes from a hovel to a great house, shelters | [lived-in](references/lived-in.md) |
| Trade and service: shops, inns, smithies, works, offices, sick houses, bath houses, stations | [trade-and-service](references/trade-and-service.md) |
| Rule, law and faith: halls of rule, courts, jails, guild and faction houses, temples, Hist sanctums, forts held and posts | [rule-law-and-faith](references/rule-law-and-faith.md) |
| Ships and wrecks | [ships-and-wrecks](references/ships-and-wrecks.md) |
| Ruins and delves: Xanmeer, Ayleid, Kothringi, Imperial forts, plantations, tombs, mines, sunken villages | [ruins-and-delves](references/ruins-and-delves.md) |
| Hostile lairs: dens, pirates' nests, raiders' and cult hideouts | [hostile-lairs](references/hostile-lairs.md) |
| Natural caverns: root caverns, flooded caves, warrens, beast lairs | [natural-caverns](references/natural-caverns.md) |

How each thing is set once it is chosen (one set and band, things by something, gravity, soft and hard, scale,
walkable, the check), walls of one colour, where people spend the day, point sounds and collision boxes:
[setting things](references/setting-things.md).

A kind that fits no family is added to `interior_kinds.py` with its family, or a new family is made with its own
reference and a row here, in the same commit; it is never furnished by the nearest family's recipe unread.

## The starting points

Every room has one, and its reference says how its list is written:

- [from its builder's furniture](references/from-its-builders-furniture.md): a room or a space the city kit built, with its `furnish.json`;
- [from a carried room](references/from-a-carried-room.md): a source's room carried furnished, or any other room no kit of ours built;
- [from a bare shell](references/from-a-bare-shell.md): a kit's shell whose builder left no list.

Read with any of them, before the first list: [what the run settles](references/what-the-run-settles.md), so that nobody writes it, how it composes a wall, and what its words mean.

## Pieces

Each room is written from its own profile, never a neighbour's: its kind, whose it is, its users' culture, their wealth. The words a list may use are
the kit's shape table (`kits/core/furnish/table.json`) with the pieces made for the city itself (`made/<city>.json` beside it) and ours (`tools/places/placing/words.json`, `words_dressing.json`): each is a held or a made
piece with its measured size, in the make of whose house it stands in. Held or made is settled piece by piece by
[when a piece is worth making](../../../docs/design/skyrim-asset-methods.md): loose things are always held ones, the mods' Argonian pieces come first for
Argonian people, and a held piece that looks right is used. Nothing we add looks Nordic, whatever its name
(four of the Saxhleel amulets are ancient Nord ones): the command refuses it in a list, by word or by id. A carried building keeps the pieces its maker
gave it, and a loose Nordic piece in a carried place stays when nearly fine or gets an easy swap. Look at what it refuses: a thing with nothing Nordic about it is
marked by its letters alone, so the word rule (`tools/places/assets/catalogue.py`, with its test) or the piece's verdict (`nordic_review.jsonl`) is
mended, and no seller's list is cut for it. For a thing with no word, read the catalogue
([the plan](../../../docs/design/room-programme.md)) and add its word for every place at once. A loose thing nobody holds stands as
the nearest held one. A fixed thing nobody holds, or that looks plainly wrong as held, is made new where it sets the place's character, with one line saying
what was tried; it is never built out of other pieces (chairs bled through a wall for a shelf, small rocks heaped for a stair).
