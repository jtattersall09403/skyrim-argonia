# Facing a carried room's glazed walls

Opened from [rooms](SKILL.md), Walls of one colour, when a carried plan has walls of plain glazed plaster.

A carried plan whose shell has glazed plaster (`interiors <place> surfaces --space <room> --planes`
lists every glazed wall plane: which way it faces, where it stands, its extent and area) has each field faced so
that no open glaze wider than a hand shows from anywhere a player stands, and faced as a builder frames a wall:

- **The frame.** A post at each corner and at each panel's end, and a horizontal rail along every join between
  rows of facing (Murkmire's cypress beams and platform pillars), the rows meeting or overlapping behind it so no
  seam of plaster shows above or below the rail. The rail and posts make a wall read as built and are where things
  hang.
- **Below the rail**, boards as a dado.
- **Above the rail**, by the household's trade, and no two walls of a room alike: woven reed and mat panels for a
  healer; hides and feather strings for a hide or feather trader; carved and half-finished boards, hides stretched to
  dry, tool racks and a woven mat for carvers; cloth and loom hangings for weavers; nets for a net loft; a wall left
  as reed or daub. A side room or alcove takes a facing other than its hall's. The plain board is used least where
  the eye lands first from the door.
- **Breaks.** Inside one wall, break a long run where the household would: shelves with bowls and jars, hung strings
  of fish, peppers and herbs, a net, a hide, a banner, each hung from a peg, the rail or a post.

A woven reed or mat facing shows the glaze through its weave, so it hangs over boards, never straight on the glaze.
Murkmire's plank walls are one flat face a few units off their origin: measure the face against the wall's plane,
so it stands in front of the glaze, never in it or behind it. Each facing piece stands upright 3 off the wall on its
glazed side.

**The door surround first.** A door is the first thing a player sees of a room, and the wall round it is boarded
before any other: boards on both sides up to the frame's outer edge, from the floor, and a board over the frame's
head, all behind the frame's face so the door still sits in its wall as it sat in the bare one, never across the
leaf. Where furniture stands too near a jamb for a board, a post (a platform pillar) closes the strip between the
frame and the furniture.

**Then every field, and every seam.** `interiors <place> surfaces --space <room> --open [--session]` lists every
patch of glaze still seen from straight on and from a slant: its side, where it stands, its extent and area, and
`door` on a patch in a door's surround. Cover each one: a field with boards; a seam between rows of facing, or a
strip at the floor or under a ceiling, with a thin board flat over it (a rail in front of a seam frames it, but the
seam still shows above and below the rail from a slant); a door's reveal with a frame. A facing piece never stands
inside furniture: set the board behind it 3 off the wall and move the furniture forward against the facing, or use
a post.

**Then the doors and the look.** `python -m tools.places.draft.doors <place>` reads every door again. A door it
now reads proud of its wall or sunk in it is judged against a facing piece near it (a board on the next wall can be
taken for the wall round the door): take the pieces near it out one at a time until the reading clears, and set
that one back or leave it out. A room is faced when `surfaces` lists no patch in a door's surround and none over 1.5 m2, and every door reads flush.

The draft check holds every room of ours to this: a patch of open glaze over 1.5 m2 fails it (a faced wall leaves
only edge patches under that), and so does any open glaze in a door's surround, however small. A glazed room
carried before it is faced is listed in the place's `glaze_owed.jsonl` with its open area, held there and never
worse, and its row goes the day it is faced; a room a player can see is never left owed once its facing is begun.
