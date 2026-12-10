---
name: place-doors
description: Every door of a place, outside and inside - each door is its building's own source door, the same leaf at the same scale, place and turn against its building as its maker set it, kept with the building whatever is moved, swapped or sunk; a building made for a door never stands closed; a leaf re-pointed to a new room is the same door; its pair, arrivals, prompt name, lock and marker; what each kind of place change does to doors; the door check and how each finding is cured. Use whenever a door, a doorway, a frame or a room's way in is carried, added, moved, scaled, re-pointed, judged or failing a check.
---

# Doors

Part of the place path ([place-system](../place-system/SKILL.md)), at every step that touches a building. This page
owns every rule about a door.

## What a door is

A door is a **leaf** (a door ref: the part that opens, with its prompt) in a **building**: the piece whose opening it
stands in (an entrance, a doorway, a frame, a house, a ship, a room's shell). A load door has a **pair**, its partner on
the other side of the load, and an **arrival** on each side. Both ends of a pair are doors; everything below holds for
both.

## The rule: a door is part of its building, as its maker set it

Every door is its building's source door: the same base, at the same scale, place and turn relative to its building
as the source placement set it. It is treated as part of the building's mesh. Where the building is moved, turned,
sunk, raised, scaled or swapped, or its room is swapped, the door goes with it and takes the same relative seat; a
swapped-in building brings its own door. A door is never swapped for another leaf, for culture or for fit. Where the
building's seat on the ground leaves part of the door's foot underground, as its maker's did, that stands.

1. **Its own source placement first.** A carried door and its carried building take the pair their source space holds
   (both rows' `src`): the door's base, and its place, turn and scale ratio in the building's own axes, to the
   source's exact numbers.
2. **A building made for a door whose source placement left it closed** takes the door its maker hangs on that model
   elsewhere, exactly so (one of the maker's placements, named in the row's `why`); where the maker never hangs one on
   it, the building is swapped for one with a door, or left out. No building made for a door stands closed.
3. **An opening no source building owns** (a kit room's way in, a back door) follows its kit's or source's own pairing:
   the kit's door at the kit's offsets. A hatch lies in a floor as its maker lays it (Black Marsh North's pair,
   `place-rooms`, A room inside another, a back door).
4. **A leaf re-pointed to another room is the same door.** A room given to a carried building (a copy, a rehouse)
   changes the leaf's pair only; base, place, turn and scale stay.
5. **A door whose room was not carried stays, shut**: at its seat, its maker's non-load twin of the leaf (Skyrim's
   `ImpDoorExtHoleDoor01` for its load twin), or the maker's static of it where the maker ships one (Journey to Baan
   Malur's `DLC2RRDoorSTATIC`). It is never removed; a load door with no pair is refused by the build.

Which maker: a mod's own use of a piece is the model; Black Marsh & Valenwood's only where no other held mod uses it.

How to find a door's building and its maker's seat: the piece sharing the door's origin (a kit's snap: Skyrim's cages
and jail doors, Baan Malur's SOMR frames); else the piece whose real triangles stand on both sides of the leaf across
its width; else a building nearby on which a maker hangs this very door at this seat, with every built piece that
stands round the door in that placement (a pillar pair, a wall either side) standing round ours at the same place, so
a door is never set against one kit piece of an arrangement that is not the maker's. A door that carries its own
surround and stands in no building piece of ours (King of the Murkmire's Xanmeer door at a stair's foot) is accepted
where it stands, with a still. No record or mesh links a door to
its building in Skyrim or the mods (no linked ref, enable parent or door node does), so the check reads these. A door
none of them settles is listed and looked at by hand, never guessed.

## Setting a door

By hand, one door at a time, with a look after each (`look <place> at <door> --eye` from the street,
`look <place> in <room> at <door> --eye` from inside). `restoredoor` sets a door to its maker's seat against its
building; a door set by row edit takes the seat computed from the maker's placement (offset in the building's axes
times the building's scale, the building's turn plus the maker's turn, the building's scale times the maker's ratio).
Its pair, room, lock, owner, name and marker stay as our place files have them.

**Its arrival moves with it.** A door that moves takes its arrival along by the same offset, set on the ground or
floor there, a body clear of the frame's front. A step-out point inside an arch stands on an island of walking mesh
and cuts off the rooms behind it.

**The building's ground.** The building is seated on the ground by `place-site`'s rule and the door goes with it. For
an entrance whose foot must meet the ground (Helstrom's mud dwellings and dome towers), the ground is brought to the
entrance's foot across its whole width as a local land patch (vertices raised under the foot line until no point of the
foot stands over the ground; every vertex's copies in neighbouring cells given the same change, so no edge clashes),
and what stood on that ground (clutter, posts, arrivals) is lifted by the same rise. Where the ground may not rise (the
waterline), the building is lowered whole with its door.

**Open panes.** A maker's leaf with open panes shows dark through them: Skyrim's `BlackPlane01` (Skyrim.esm:0F13C4)
set just behind the leaf, turned with it, no wider than the leaves.

## The pair, the arrival, the name, the lock

- **The pair leads back.** Each door's partner leads to it; `draft add` pairs added doors both ways. A load door is
  persistent.
- **An arrival on each side**, a step out from the door on the walking mesh, facing away from it, clear of every
  piece, a body's width inside the room's shell, on the floor that holds the room's beds. Rooms of one plan take one
  known-good arrival, copied from the walked sister. The check fails an arrival over no floor or with a wall within a
  body's half-width at chest height.
- **The name it shows.** A door into a room shows the room's name (`place-rooms`, Room names). A door out shows where
  it leads: the city's name for a city's rooms, "Argonia" elsewhere on the mainland, an isle's own on an isle.
- **Its lock and key** are the room's, its map marker the building's. A shop's door is opened and shut by its
  keeper's day (`place-npcs`, A shop that works).

## What a place change does to doors

| Change | What to do |
|---|---|
| A building moved, turned, sunk, raised or scaled | move the unit whole (`unit.move`, `sink`, `scale`): the door keeps its seat against the building; `python -m tools.places reach` proves each stop still reachable |
| A building swapped | the new building's own door at its maker's seat |
| A room given or changed | re-point the door (rule 4) |
| A building added from a second source | its door at that source's seat |
| Ground changed near a door | the building's seat by `place-site`, the door with it |

## The door check

`draft check` (so `make land` and `tooling/check_my_place.sh`) runs `python3 -m tools.places.draft.doors <place>`;
the built check reads the rest from the game files (`check <place> --only doors`). A change that moves or restores a
door runs `tooling/check_my_place.sh <place>` under `job_guard` before it lands.

| Finding | What it is | Cure |
|---|---|---|
| `not as its building's source placement sets it` | the door's base, place (over 4 in the building's units), turn (over 0.02) or scale ratio (over 0.02) differs from its building's own source pair | the source pair's exact numbers (`restoredoor`) |
| `not as any of its maker's placements of this building sets it` | a door on a building whose source left it closed matches none of the maker's placements of that model | one placement's exact numbers, named in `why` |
| `not its source door` | a carried door with no building of the maker's holds another leaf than its source row (the same model made shut counts as its own) | its source row's leaf and scale |
| `a door of ours in no building of its maker's` | a door we added with no building round it | carry the building it was made for, or hang it as a maker hangs it |
| `closed` | a carried building whose source placement hangs a door in it has nothing at that door's seat | that door at its source seat; shut where its room is not carried (rule 5) |
| `stands empty` | a frame its sources fill stands without a leaf | its maker's leaf (rule 2 or 5) |
| arrivals (`wedged`, `over no floor`, `step-out point`, `lands on an island`) | the door's arrival | set it a step into open floor, a body clear of the frame |
| `its way out climbs` | the land in the first 3 m out from an outside door's arrival climbs more than a step (32) in a metre or two steps (64) in all | the building seated at the height its approach gives, or the way graded (place-site, A house seated as its maker seats it) |
| the built `doors` check | a partner that does not lead back, a load door not persistent, no navmesh link | `draft add`, `place-rooms`, `place-streets` |

No fit of a leaf against its opening (outline, gaps, proud or sunk, width, head, foot over the ground at the leaf) is a
finding: the maker's pairing is the fit. A door a walk fault row holds is listed in `doors_owed.jsonl` with its cure;
the cure deletes the row in the same commit (`python -m tools.places.owedlist drop <place> doors_owed.jsonl <door>`).
An owner's studio edit that moved or swapped a door is listed for the lead, never undone.

## The faults walks find, and what catches each first

| Fault in the game | Recipe that prevents it | Caught by |
|---|---|---|
| a leaf wrong for its opening (crossing its arch, a gap round it, a round leaf in a square hole) | the building's own source door at its source seat (the rule); never a leaf chosen or fitted by us | `not as ... sets it`, `not its source door` |
| a door or its arrival wrong (facing the door on landing, wedged at a wall, standing in the arch) | the arrival moves with its door; facing away; a body clear of walls and the frame | the arrivals findings; `python -m tools.places.draft.arrivals <place>` |
| the shared test red on doors after a landing | a change to this check is run on every place before it lands, each new finding cured in the same change | `python3 -m tools.places.draft.doors` (no place: all of them) |
| a prompt naming the wrong place | each door's name from the room it leads to (place-rooms, Room names) | the built `doors` check's names |

## Looked at

From the street at eye height, square on and at 45 degrees, and from inside the room: the leaf in its building as the
maker's other copies show it. The prompt's words, the opening animation, the load and arrival facing and the lock are
seen on the walk (`place-walk`).
