---
name: place-doors
description: Every door of a place, outside and inside - a building keeps the leaves that ship with it, in their own frames, moved and scaled only with its building; a leaf re-pointed to a new room, never replaced; a leaf swapped only for one made for the same frame shape; an added door fitted to its opening from the real triangles of both; its pair, arrivals, prompt name, lock and marker; what each kind of place change does to doors; the door check and how each finding is cured; what is looked at in the studio and what only the game shows. Use whenever a door, a doorway, an arch, a frame or a room's way in is carried, added, swapped, moved, scaled, re-pointed, judged or failing a check.
---

# Doors

Part of the place path ([place-system](../place-system/SKILL.md)), at every step that touches a building. Each
step's skill points here for its doors; this page owns every rule about a door.

## What a door is

A door is a **leaf** (a door ref: the part that opens, with its prompt) standing in an **opening**: a frame piece (an
arch, a doorway, an entrance, a door frame) or the opening the building's own mesh leaves. A load door has a
**pair**: its partner on the other side of the load, and an **arrival** on each side, where one stands after passing
through. Both ends of a pair are doors: the leaf seen in the street and the leaf seen in the room. Everything below holds for both ends.

## How a door is set: by hand, with instruments

A door is set by hand in the studio scene, door by door, and judged by eye from the street and from inside the room
(`look <place> at <door> --eye`, `look <place> in <room> at <door> --eye`). The measuring verbs are the drafter's
instruments, reached for as it works whenever the eye needs a number: `look <place> doors <door>` gives the gap at
each edge of the leaf, its sill against the floor or ground, how far it stands forward of or back from the wall's
plane, and its size and shape against its opening; `seatdoor` and `restoredoor` are hand tools, each used on one
door with a look after it, never a pass over a whole place. The door check behind them (below) is the net that
catches what the eye missed.

## How the sources pair leaves and frames

As Bethesda and the source mods build it, measured over every outside load door in the bundles (`pairs()` in
`tools/places/draft/doors.py` reads them):

- Skyrim's towns set the leaf in the building's own opening, at the building's scale (42 of 57 load doors; 45 of
  57 leaves at 1.0). A house kit takes one leaf base, at one offset in the house's own axes, the same to within
  half a unit across and along the wall everywhere that kit is used (Dawnstar's Farmhouse05 and Farmhouse06).
- The source mods set a separate frame and put one or two leaf bases in it, at one offset and turn in the frame's
  axes: MudHutDoorway02B holds MudHutLDoor02 (43) or ThatchHutDoor01 (11), the leaf 43 units out from the frame's
  origin with a spread of 1.3; Black Marsh's 01arghousedoormud holds 01loaddoorArg in all nine; Baan Malur's and
  Cormaris's SOMR doorways and frames hold DLC2RRDoorLoad01 in all 33.
- The leaf's scale moves with its frame's, at a fixed ratio for each pair: MudHutDoorway02B at 0.92 holds its leaf at
  1.0, and at 1.06 at 1.1.

So a leaf belongs to its frame. It is placed from the frame (offset, turn, ratio), never by eye, and the two are
never apart.

## A building keeps the doors that ship with it

1. **Carry the source's own leaf in its own frame**, at the source's offset, turn and scale ratio. It is the door
   that fits the opening, because the source made them together.
2. **A door to a new room is re-pointed, never replaced.** When a building is given a room (its own copy of a
   shared cell, a household's room from another plan, a kit room: `place-rooms`), the source's leaf stays where it is
   and only its pair changes: the door row that carries `room` takes the source leaf's base, pose and scale
   (`look <place> restoredoor <door> --why "<why>"` sets them from the frame by the sources' pairing, then look at
   it from the street and from inside). A source leaf
   that "leads nowhere" is a leaf waiting for its room, never a leaf to delete.
3. **A building moves, turns, sinks and scales as one unit with its frames and leaves** (`look unit.move`,
   `sink` and `scale` take a structure's doors with it; `place-site`, `place-change`). Scaling a frame without its
   leaf, or a leaf without its frame, is never done. A building too big for a person is cured at the building's scale,
   frame and leaf together (`place-adapt`, The door arithmetic), or by the source's smaller kit, never by scaling the
   leaf alone.
4. **A building that comes without a leaf** (the source left the opening shut, or open as a doorway) takes the leaf
   its sources set in that frame (`restoredoor` again), or stays a doorway where the record wants it open.

## Swapping a leaf

A leaf is swapped only when it is plainly of another culture (decision 0006 as amended: an easy swap, never a
laborious one), as the Nordic review judges it (`newworld/places/nordic_review.jsonl`): a Solitude house door, or the
Nordic ruin door (01loaddoorArg) Black Marsh set in its own Argonian mud houses. Such a leaf is never put back. The new leaf is one made for the **same frame
shape**: a round-topped leaf for a round arch, a square one for a square opening, a cave mouth's black door for a
cave mouth. Find it by the piece index (`python -m tools.places swap <place> candidates <door>`) and keep only
candidates whose outline matches the opening's (`look <place> doors <door>` reads both). When no held leaf fits the
frame, swap the frame and leaf together for a held pair the sources use (`pairs()`), placed by `restoredoor`. A
leaf of another shape is never forced into a frame: a square leaf in a round arch shows its corners through the
arch, and a round leaf in a square opening leaves its corners open.

A held leaf goes into an opening its sources leave without a native one by `look <place> fitleaf <door> <leaf base>
--scale s --why "<why>"` (the leaf at the table's scale, seated on the floor, the wall face and the opening's
middle, one door at a time, looked at from its arrival after). The held leaves that fit each opening kind, measured
as the door check reads them (the opening's outline, square on, against each of the 85 held non-Nordic leaves 120 to
330 units tall, at its best uniform scale; a leaf fits when nothing of the frame crosses it more than 10 units in and
no gap round it reaches 10 units out, and it stands 160 or more tall):

| Opening kind | Its opening | Leaf, scale, seat | Fit (outline overlap; crossing; gap) |
|---|---|---|---|
| Black Marsh's dome tower entrance (ArgoniaMudDomeTowerEntrance, round arch) | 144 by 186 at 1.02 | King of the Murkmire's round-topped double door OldImpDoorL01 at 0.96, by `fitleaf` | 0.95; 6; 8 to 12 |
| King of the Murkmire's mud hut doorway (MudHutDoorway02B) | its pair | MudHutLDoor02 at the pair's offset and ratio, by `restoredoor` | a shipped pair |
| A Cipactli mud hut room's own doorway (120 by 168) | 120 by 168 | Curse of Cipactli's village hut door CIPHTBMVillageHutDoorLoad at 0.90, by `fitleaf` | 0.98; 0; 6 |
| Black Marsh's dwelling entrance (ArgoniaMudDwellingEntrance: a square timber doorway at the front of a mud vestibule) | 108 by 144 at 0.83; 130 by 174 at 1.0 | none held at a person's size at 0.83; at 1.0 the house unit whole (`place-site`) | see below |
| An opening the sources fill with their own leaf (a cave mouth, a ship's hatch, a Xanmeer's door) | its own | the source's own leaf, as its source carries it | as shipped |

The dwelling entrance's front doorway is 144 tall at 0.83, under every person-sized leaf (Skyrim's house doors stand
176 in openings of about 180); at the house's scale 1.0 it is 130 by 174, the size of Skyrim's own. There no
Argonian leaf held fits its square outline within the limits: Curse of Cipactli's hut door at 0.94 leaves its
corners 16 open (a round leaf in a square opening), King of the Murkmire's square OldImpDoorInt01 at 0.92 leaves 14;
the one held leaf that fits (Hearthfire's HHDoor02 at 0.87: overlap 0.99, crossing 6, gap 6) is a homestead plank
door of Skyrim's. Which of these, or a new leaf, is the owner's call.

A leaf that fills the frame its house ships is held to that frame, not to the town door's height: it stands at least a
person's height and 8 (136); a leaf in no frame of its own is held to Skyrim's own range (its smallest upright load
leaf is Windhelm's, 168 tall). `fitleaf` keeps the leaf in the plane its door stood in (the frame's), and moves it
only along the wall to the opening's middle and down or up to the floor.

## An added door

A door added where no source leaf can serve (a building from a second source, a kit room's way in, a back door, an
inner door, a strongroom):

- **It comes with its frame.** A building from a second source brings the frame and leaf its source sets, at that
  source's offsets (`place-adapt`, An added building). A kit room's way in is the kit's own door in the kit's own
  frame or doorway piece (`place-kit-rooms`). A back door or an inner door takes a leaf and frame of the building's
  own kit.
- **It is fitted from the real triangles of the opening and the leaf, never their boxes.** It stands in the wall's
  plane; it fills its frame with no gap round its edge and does not cross the frame anywhere; its threshold rests on
  the floor on both sides; it clears its swing (an inner door opening into its room). `look <place> doors <door>`
  reads every number below; `look <place> seatdoor <door> --why` moves the leaf and its frame together onto the
  floor, the wall face and the opening's middle.

## The pair, the arrival, the name, the lock

- **The pair leads back.** Each door's partner leads to it; `draft add` pairs added doors both ways, a carried room's
  pair comes from the source. A load door is persistent.
- **An arrival on each side**, a step out from the door on the walking mesh, facing away from the door
  (`place-streets`, Ways and arrivals), clear of every other piece.
- **The name it shows.** A door into a room shows the room's name (`place-rooms`, Room names). A door out of a room
  shows the name of where it leads: the city's own for a city's rooms, "Argonia" for every other place on the
  mainland, an isle's own on an isle.
- **Its lock and key** are the room's (`place-rooms`, A room inside another, a back door), its map marker the
  building's.

## What a place change does to doors

| Change | What it does to the doors | What to do |
|---|---|---|
| A unit moved, turned, sunk or raised | its frames and leaves go with it; arrivals move with it | move the unit whole (`unit.move`, `sink`), never a building without its door |
| A building scaled | the frame and leaf must take the same factor | scale the unit whole; read `doors` after |
| A room given or changed (a copy, a rehouse, a kit room) | the leaf's pair changes | re-point the source leaf (`restoredoor` on the row with `room`); never a new leaf |
| A Nordic swap | the leaf's shape may change | a leaf made for the same frame shape, or frame and leaf together |
| A building added from a second source | its door comes from that source | carry the source's frame and leaf at its offsets |
| Ground raised or lowered near a door | the threshold may float or the opening may be buried | the land brush clear of the door's opening and its standing room |

## The door check

`draft check` (and so `make land` and `tooling/check_my_place.sh`) runs the one door check,
`python3 -m tools.places.draft.doors <place>`, and the built check reads its other half from the game files
(`check <place> --only doors`); `look <place> doors [<door>]` reads one door with every number and
the move that cures it. Every door of every space is read, outside and in, from the leaf's and the surround's
triangles, square on to the door:

| Finding | What it is | Cure |
|---|---|---|
| `crosses its frame` (with where: head corner, head middle, side, foot) | the leaf's outline passes through its frame, arch or wall where nothing hides it | restore the frame's own leaf (`restoredoor`); else a leaf made for this frame's shape; a leaf scaled apart from its frame takes the frame's ratio |
| `smaller than its opening` (gap, where) | open space round the leaf inside its opening: a round leaf in a square hole, a leaf narrower or shorter than its arch | the same |
| `in thin air` | no frame or wall round the leaf at all | seat it in its building's opening with its frame (`seatdoor`), or move it with its unit |
| `proud of its wall` | the leaf's face stands out from the wall round its opening more than Skyrim's do | `seatdoor` |
| `sill` / `sunk` | its threshold above or below the floor it is entered from | `seatdoor`; ground crossing the opening is cured by the land brush or by seating the building |
| `no standing room` | ground or a piece fills the space a person stands in before the door | clear it, or seat the building |
| `frame empty` | a frame its sources fill with a leaf stands without one, on a building with a room | `restoredoor` |
| `scale` (draft check 14e, every piece at its source's scale) | a leaf or frame off its source's scale | scale the unit whole, frame and leaf together, never the leaf alone |
| the built `doors` check | a partner that does not lead back, a load door not persistent, no navmesh door link, an arrival off the walking mesh or inside a body | `draft add`, `place-rooms`; the arrival by `place-streets` |

A finding the source's own door shows the same, carried as shipped (same leaf, same frame, same offset and ratio),
is the source's arrangement and is not ours to cure. A door that reads right from the street though the check
names it (a second source's own leaf in its own frame, at that source's offsets) is accepted after looking, with
the still it was judged from: `python -m tools.places accept <place> --check doorfit --ids <door> --why "<what was
seen>" --still <png>`; the draft check reads those rows itself and fails one that names no finding. A door that an open fault row of the place's walk, or an open
item of the owner's (`#118.22`), holds is listed as owed to it in `doors_owed.jsonl` with its cure, and cured by
it; nothing else is owed, and a closed row owes nothing. The limits are Skyrim's own towns' doors read
the same way (`python3 -m tools.places.draft.doors --norm`).

## Looked at in the studio

From the street, square on, at 45 degrees and along the wall, at eye height (`look <place> at <door> --eye`), and
from inside the room the same (`look <place> in <room> at <door> --eye`): the leaf in its frame with nothing of the
frame crossing it and no gap round it, its foot on the floor, the frame no prouder than its neighbours'. The leaf
seen going in is the leaf seen coming out. A door that passes the check and reads wrong is a fault of the check:
mend the check.

## What only the game shows

Seen on the walk (`place-walk`), never judged from a studio still: the prompt's words under the crosshair, the
door's animation as it opens, the load and the arrival facing, the lock, light through gaps beside a leaf.
