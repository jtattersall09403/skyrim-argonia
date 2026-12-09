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

The one rule: every door of a carried building is the leaf its maker set in it (the source mod's leaf for that very
building, or the leaf the building is designed for), in the place its maker put it, at the maker's turn and scale,
whatever its culture. No swap pass, no Nordic review and no taste removes a door a building's maker gave it.

Which maker: where a piece is used by a held mod other than Black Marsh & Valenwood (found in the asset catalogue by
its model path as well as its form, since mods copy pieces under their own ids), that mod's door, seat and porch are
the model; Black Marsh & Valenwood's own use is the model only where no other held mod uses the piece. Helstrom's
mud pieces (the dwelling, its entrance, the dome and the dome tower entrance: `architecture/phitt/...`) are used by
no other held mod, so Black Marsh's own use stands for them (its dwelling entrance, 34 uses: 19 with its Nordic ruin
door, 9 with Solitude's house door, 6 empty; its tower entrance, 16 uses: 14 empty, 2 with Solitude's house door);
King of the Murkmire's mud hut doorways are King of the Murkmire's.

**A wrong door is cured first from its building's known-good copy, exactly.** A building model (a dwelling
entrance, a dome tower entrance) holds its door the same way in every copy: the same leaf at the same place, turn
and scale ratio in the building's own axes. Before any other cure of a door that reads wrong in the game, find the
copies of its building model in the place (`python3 -m tools.places.draft.doors` lists each door's seat in its
building), pick one a game still shows right, and set this door to that copy's leaf, place, turn and ratio, nothing
else: no other leaf, no added frame, no ground moved for it. Where ours already matches the good copies and still
reads wrong, measure what differs (the building's scale or turn, its piece, the ground) and cure that. A tool's
number is not the game: a reading the game stills of the model do not show is a fault of the tool, and the tool is
mended, never the door. The check fails a door held unlike its building's other copies (`odd seat`), reads the
outline findings most copies share as the model's own shape, and counts a door held as its copies hold it as at its
maker's seat.

1. **Carry the maker's leaf in its own frame**, at the maker's offset, turn and scale ratio: for a frame carried from a
   source, that very source's offset, turn and scale, never the kind's usual one. It is the door that fits
   the opening, because the maker made them together: in Black Marsh's mud dwelling entrance that is the leaf on the
   vestibule's back wall, about 220 behind the timber doorway, not in the doorway.
   A door is its maker's in the surround it stands in now: where a room's shell or doorway was swapped or added round
   a carried door (a mud hut doorway of King of the Murkmire's round a Cipactli door), its maker is that frame's
   maker, and `restoredoor` sets that frame's leaf where its maker sets it (the sources' rooms are read for it too);
   the door's own source leaf at its source pose is right only while its source surround is still carried round it.
   The tools that change a surround (`look commit` of a swap, add, move or whole-unit raise, `rehouse`) seat its
   doors again in the same step and name any door no maker's pair decides; the draft check never holds a
   maker's-leaf finding on a surround changed in the change, and fails a door row written back from an older copy.
2. **Putting back the maker's leaf changes the door's look only.** `restoredoor` sets the leaf's base, place, turn and
   scale; the door keeps its pair both ways (it leads to our room, and our room's door leads back out to it), its room,
   lock, owner, name and marker as our place files have them, and it still stands on its building. Nothing points at
   the source's interior. A door whose room was not carried keeps its maker's non-load twin
   (place-rooms, Carried rooms). A door with no frame
   its maker fills takes its own source row's leaf at its source's scale where it stands (a room's inner door, a ship's
   hatch, a Xanmeer's great door, a cave mouth).
   - **Its step-out point stays on the street.** The arrival stays where it was while that still stands out in front
     of the leaf (a leaf put back deeper in its arch, as a ruin door on a vestibule's back wall); a leaf brought out
     past its arrival takes it along the floor. A step-out point inside a frame's arch stands on an island of walking
     mesh: the rooms behind the door and their people are cut off with it. Set it a body clear of the frame's front,
     and the room's door's landing with it. The draft check fails such a point, and no owed row holds it.
   - **Its scale is its maker's.** A door its maker sets at its own scale is in scale, however far from a town door's;
     the plugin's parity check reads it so, and it takes no accept row.
   - **The ground at its sill.** A maker's door set back into its arch can stand with the land over its sill. The
     floor it opens onto is the built floor where one covers the land (a tower's plinth), and the land hidden under
     that floor is no ground over the sill; land standing over a sill in the open is lowered with the land brush,
     clear of the opening and its standing room, in the same change. Read the maker's ground before moving any:
     in Black Marsh's mud dwelling entrance the maker's house door stands with its foot 50 to 90 under the
     entrance's bottom edge and the ground 0 to 30 over that edge, round the door and along the wall; its ruin door
     stands with its foot on the ground. Our ground is brought to that: where the entrance's front edge stands over
     the ground (`foot over the ground`) or a leaf hangs over it (`sill`), the leaf stays where its maker sets it and
     the ground comes up, `look <place> land <x,y> <r> --level <the entrance's foot + a few, or the leaf's foot>` on
     the middle of the entrance's front foot, its radius reaching both ends of the wall, then the door's arrival set
     on the new ground. The check reads the ground over a leaf at that seat (`ground in its opening`, `no standing
     room`, `sunk`) as the maker's and drops it, and the built footing check does the same. Look from the path and
     from each side at eye height, as the game will.
   - **Read against the inner arch.** A maker's leaf on an entrance's back wall (the dwelling and the dome tower
     entrances) is read against the inner arch it fills, never the outer arch or eave in front: the check finds the
     entrance whose maker sets this leaf at this pose (`entrance_seat`) and drops the head-over-eave reading. Look
     from the path straight through both arches: the leaf fills the inner one.
   - Before it lands, the place's built check runs (`check_my_place.sh`, below): the walking mesh's link at the door,
     the people's reach to their rooms, the plugin's parity and the footing at the sill show only there.
3. **A frame we added** (a building of the maker's kind laid by us, whose frame was carried with no leaf) takes the
   leaf its maker sets in that kind of frame; where the maker set more than one, the one chosen for the kind
   (`MAKER_CHOICE` in `tools/places/draft/doors.py`: Black Marsh's dwelling entrance takes Solitude's house door).
   `restoredoor` sets it.
4. **A building moves, turns, sinks and scales as one unit with its frames and leaves** (`look unit.move`, `sink`
   and `scale` take a structure's doors with it; `place-site`, `place-change`). Scaling a frame without its leaf, or a
   leaf without its frame, is never done.
5. **A frame its maker left open stays open**: an arch into the same outdoor space (as Black Marsh leaves 14 of its
   16 tower entrances) keeps no leaf; a frame that is a room's way in takes its maker's leaf (`restoredoor`).
   Inside a room, a frame its maker fills that stands empty between two floors of the room is an open doorway and
   stays as it is. One set against a wall or opening onto nothing (King of the Murkmire's hut doorways on a
   partition wall, a doorway whose room beyond was not carried) takes its maker's leaf where its maker sets it, shut:
   `look <place> in <room> place <leaf base> <x,y,z> --rot <deg> --scale <s> --kind door --why ...` at the pose
   `source_leaf` gives for the frame, its lock `RequiresKey`, as Skyrim shuts a door that leads nowhere; where the
   maker ships a static of that leaf (Journey to Baan Malur's `DLC2RRDoorSTATIC`), the static, and where its leaf is a
   load door, its non-load twin. Such a shut leaf is no doorway: a wall facing laid over the wall round it stays a
   facing (`tools/places/facing.py`). A partition wall can be drawn one-sided, so the empty frame reads as open from one
   side: the check reads the wall's own triangles, and the look is taken from both sides.
6. **A maker's leaf with open panes** (a window in the door, the cave porch door of Black Marsh's Tree-Minders' Hall)
   shows dark through them, as a closed door does: Skyrim's own black plane (`BlackPlane01`, Skyrim.esm:0F13C4, 512
   square, stood upright) is set just behind the leaf, turned with it, facing out, no wider than the leaves so it is
   never seen from the side, and clear of the walking mesh. Nothing is set behind a door to fill its panes (a rock
   behind a door reads as a door onto rock), and no mesh is edited. Look from 3 m at eye height and from each flank:
   the panes read dark and nothing shows at their edges.

## A door with no maker's leaf

Where no maker's leaf exists (a building from another source whose own door is lost, a room's doorway its source
leaves bare, a kit room's way in), a held leaf is fitted by hand with `look <place> fitleaf <door> <leaf base>
--scale s --why "<why>"`: squared to its frame's way through, seated on the floor, the wall face and the opening's
middle, one door at a time, looked at from its arrival after. Choose a leaf of the same frame shape (a round-topped
leaf for a round arch, a square one for a square opening), found by the piece index and read against the opening's
outline with `look <place> doors <door>`; a leaf of another shape is never forced into a frame. A Cipactli mud hut
room's own doorway (120 by 168) takes Curse of Cipactli's village hut door at the room's own scale.

A leaf that fills the frame its house ships is held to that frame, not to the town door's height: it stands at least a
person's height and 8 (136); a leaf in no frame of its own is held to Skyrim's own range (its smallest upright load
leaf is Windhelm's, 168 tall).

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
  (`place-streets`, Ways and arrivals), clear of every other piece, and a body's width inside the room's shell: an
  arrival on the door wall's own plane stands half in the wall, where the room shows its back faces and the fog.
  Rooms of one plan take one known-good arrival, copied from the sister whose arrival is walked. The door check fails
  an arrival over no floor of its room (an upward face within 48 of its feet, from the pieces' triangles) or with a
  wall within a body's half-width at chest height; a still taken anywhere but at a door's own arrival judges nothing
  of that door's room.
- **The arrival stays on the floor the door opens onto.** A door raised onto its threshold step keeps its arrival,
  and its link to the walking mesh, on the floor that holds the room's beds: an arrival rides down with its door,
  never up. The draft check fails a room door whose foot stands more than 16 above its room's floor; `reach` starts a
  door at the triangle the build links it to.
- **The name it shows.** A door into a room shows the room's name (`place-rooms`, Room names). A door out of a room
  shows the name of where it leads: the city's own for a city's rooms, "Argonia" for every other place on the
  mainland, an isle's own on an isle.
- **Its lock and key** are the room's (`place-rooms`, A room inside another, a back door), its map marker the
  building's. A shop's room is opened at its hour by its keeper's work package and shut by its Lock List when the last
  of the list leaves, as Skyrim's are: the keeper's hours in the place's design are the package's, the keeper is on
  the list, the room's inner load door is owned by the room's owner, and the work package carries Unlock doors at
  package start (as Lucan's trading does), since its arrival step runs only for a keeper the engine is processing:
  a keeper who lives elsewhere is moved into an unloaded shop without arriving. The build sets the flag on every
  service-giver's work in a room, and the doors check fails one without it.
- **A hatch** is a door we place in a floor, at the turn Skyrim gives that leaf in its own floors (`ShipTrapdoor01`
  at x 1.57, as in Dushnikh Yal and Cracked Tusk), so it lies flat with its face up. Use Black Marsh North's pair
  (`place-rooms`, A room below a hatch); the door check fails a trapdoor we place that stands on edge by its own
  bounds, or whose top lies under the floor at its spot, and the built check fails a planned door the built plugin
  lacks.

## What a place change does to doors

| Change | What it does to the doors | What to do |
|---|---|---|
| A unit moved, turned, sunk or raised | its frames and leaves go with it; arrivals and the room's walking mesh link move with it, and `python -m tools.places reach` proves each stop is still reachable (never judged by eye) | move the unit whole (`unit.move`, `sink`), never a building without its door |
| A building scaled | the frame and leaf must take the same factor | scale the unit whole; read `doors` after |
| A room given or changed (a copy, a rehouse, a kit room) | the leaf's pair changes | re-point the source leaf (`restoredoor` on the row with `room`); never a new leaf |
| A leaf swapped (not the building's own, or a ruling asks) | a door its maker set is never swapped | the maker's leaf stays (`restoredoor` puts it back) |
| A building added from a second source | its door comes from that source | carry the source's frame and leaf at its offsets |
| Ground raised or lowered near a door | the threshold may float or the opening may be buried | the land brush clear of the door's opening and its standing room |

## The door check

`draft check` (and so `make land` and `tooling/check_my_place.sh`) runs the one door check,
`python3 -m tools.places.draft.doors <place>`, and the built check reads its other half from the game files
(`check <place> --only doors`); `look <place> doors [<door>]` reads one door with every number and
the move that cures it. A change that moves, swaps or restores a door runs the built check on its place before it
lands (`tooling/job_guard.sh run <name> -- tooling/check_my_place.sh <place>`): where a door links to the walking
mesh, and whether its rooms' people can reach it, show only there. Every door of every space is read, outside and in, from the leaf's and the surround's
triangles, square on to the door. A door mesh that carries its own porch or cave mouth (taller than any leaf, more
than 160 deep front to back, at its maker's scale, as Black Marsh's mossy cave door) is its own frame, eave and
opening: its size, outline and head are never findings. A building owner's sign or banner, with its rod and ties,
hung on the front beside the opening is never part of the doorway: the door is not read against it, and it is never
moved for a door.

Before the walk, door work is a leaf not as wide as its opening, a leaf sunk too deep in its wall or standing proud
of it, a leaf overlapping its frame, a leaf or an entrance standing over the ground, and a frame on a wall or onto
nothing that stands empty. What a player sees from the street (`narrower`, `foot over the ground`, a `sill` over our
ground) is ours however the maker set it: the source's own reading never excuses it, since our ground is not the
source's. Headroom and a
Xanmeer's or keep's larger door are no work: the check drops headroom alone on a leaf at its maker's seat, and the
walk judges it there. A doorway blocked by something is judged by the walk, and only a badly blocked one is work. A
door or hatch, carried or added, may be Nordic: never a Nordic finding.

| Finding | What it is | Cure |
|---|---|---|
| `not its maker's leaf` | a frame whose maker set a leaf in it holds another, or the maker's leaf elsewhere | `restoredoor` |
| `crosses its frame` (with where: head corner, head middle, side, foot) | the leaf's outline passes through its frame, arch or wall where nothing hides it; a crossing at the head is never the source's to excuse | its building's known-good copy, exactly (above); else restore the frame's own leaf (`restoredoor`); a leaf scaled apart from its frame takes the frame's ratio |
| `smaller than its opening` (gap, where) | open space round the leaf inside its opening: a round leaf in a square hole, a leaf narrower or shorter than its arch | the same; first look from the side a player stands on (a room's door from inside the room, at eye height): a leaf that fills its arch to the lip, the gap being the arch's round head over the leaf's square bounds, is accepted with that still |
| `narrower than its opening` | outside, the leaf narrower than its opening wall to wall at its middle height by more than 20, whoever set it so | its building's known-good copy, exactly (above); a leaf the still shows filling its doorway between the frame's posts is accepted with that still |
| `odd seat` | a leaf held unlike its building model's other copies (more than 24 in the building's units, 8% of scale, or 0.3 of a turn off their median) | its building's known-good copy, exactly (above) |
| `foot over the ground` | outside, the front foot of the entrance or frame a door stands in over the floor under it (our ground, or a built floor over it) by more than 16; an entrance carrying its own plinth floor by more than 64 (a step up); over 120 it stands on a deck or stilts | look from where a player comes to it first: the door shape the game shows broken (the wall's edge over the ground, the frame's posts or the leaf's foot showing under it) is cured by the ground brought to the entrance's foot (rule 2, The ground at its sill), or the building sunk whole where the ground may not rise (the waterline); a door the still shows standing on its deck or step is accepted with that still |
| `in thin air` | no frame or wall round the leaf at all | seat it in its building's opening with its frame (`seatdoor`), or move it with its unit |
| `proud of its wall` | the leaf's face stands out from the wall round its opening more than Skyrim's do | `seatdoor` |
| `sill` / `sunk` | its threshold above or below the floor it is entered from (a built floor over the land is the floor) | `seatdoor`; ground crossing the opening is cured by the land brush clear of the opening, or by seating the building |
| `no standing room` | ground or a piece fills the space a person stands in before the door | judged by the walk: work only when the doorway is badly blocked |
| `stands empty` | a frame its sources fill with a leaf stands without one: outside on a building with a room, or inside a room against a wall or onto nothing (an empty inner frame between two floors of its room is an open doorway, no finding) | a door's frame: `restoredoor`; a frame with no door: its maker's leaf placed shut (rule 5) |
| `headroom` | the lowest thing over the way in under a person's height | a leaf at its maker's seat: no finding, the walk judges it; any other leaf: its maker's leaf (`restoredoor`) |
| `scale` (draft check 14e, every piece at its source's scale) | a leaf or frame off its source's scale | scale the unit whole, frame and leaf together, never the leaf alone; a door at its frame's maker's scale is in scale and takes no accept row; a scale chosen on purpose (the owner's, or a piece put to another use than its source's, as a dock piling made a tall sign post) is accepted after looking: `accept <place> --check scales --ids <piece> --why ... --still <png>`; an accept row the change leaves naming no finding is deleted in the same change |
| the built `doors` check | a partner that does not lead back, a load door not persistent, no navmesh door link, an arrival off the walking mesh or inside a body | `draft add`, `place-rooms`; the arrival by `place-streets` |

A leaf at the one scale its sources set it at (a Xanmeer's or a keep's great door) is held to its sources' size,
not to a town door's. A leaf standing on a wall (a door at the back of a porch or a vestibule, its back on the wall over much of its
face) is judged against that wall: the wall behind it, however it slopes away, is no gap; only a hole through is.
A finding the source's own door shows the same, carried as shipped (same leaf, same frame, same offset and ratio),
is the source's arrangement and is not ours to cure. The check knows a carried door by its row's `src` (the
source ref's id); a carried door whose row lost it (a room's door re-added, a unit moved whole) gets it back by
hand, from the source bundle's ref at the same offset from its building, and the check reads the source from the
side ours is read from. A door that reads right from the street though the check
names it (a second source's own leaf in its own frame, at that source's offsets) is accepted after looking, with
the still it was judged from: `python -m tools.places accept <place> --check doorfit --ids <door> --why "<what was
seen>" --still <png>`; the draft check reads those rows itself and fails one that names no finding. A door that an open fault row of the place's walk, or an open
item of the owner's (`#118.22`), holds is listed as owed to it in `doors_owed.jsonl` with its cure, and cured by
it; nothing else is owed, and a closed row owes nothing. A change that cures an owed door deletes its row in the same commit as the cure (`python -m tools.places.owedlist drop <place> doors_owed.jsonl <door id>`; a row no finding names fails the check with that command; a row is judged stale once, over every finding on doors, the arrivals' too, never over one check's findings alone). The limits are Skyrim's own towns' doors read
the same way (`python3 -m tools.places.draft.doors --norm`).

## Looked at in the studio

From the street, square on, at 45 degrees and along the wall, at eye height (`look <place> at <door> --eye`), and
from inside the room the same (`look <place> in <room> at <door> --eye`): the leaf in its frame with nothing of the
frame crossing it and no gap round it, its foot on the floor, the frame no prouder than its neighbours'. The leaf
seen going in is the leaf seen coming out. A door that passes the check and reads wrong is a fault of the check:
mend the check. The studio draws each model as the game does, without its root node's own turn (the game sets the root to the
reference's place and turn). Where the studio's pose of a piece and the game's ever differ (a still, or the record's
own bounds, OBND, against the mesh as the studio stands it), the game's own placements of that base win: set our row
to the turn Skyrim's refs give it, and mend the studio's reader; never turn a row to suit the studio.

## What only the game shows

Seen on the walk (`place-walk`), never judged from a studio still: the prompt's words under the crosshair, the
door's animation as it opens, the load and the arrival facing, the lock, light through gaps beside a leaf.
