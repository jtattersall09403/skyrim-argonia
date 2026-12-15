# Water kinds and flow

The recipe for classing the new world's water bodies (`tools/newworld/water_kinds.py`, run by the world build's
water stage; its docstring lists the thresholds). The owner's atlas edits are applied last and always win.

## The rule

A body's kind is decided from the body itself: its pixels, its width, its area and its region's ecology. Its
flow is decided from the channel graph: each pixel's distance to the sea along the water. Never decide a kind from the
graph's shape, and never decide a flow from a body's kind.

## Kinds

1. Sea water is cut pixel by pixel (`bay`, `shallow-coast`, `ocean`), so kinds follow the shore and not the region cells.
2. Whole water first: pieces joined across map gaps of about 18 m are one body. A connected piece with no sea in it
   and no long through channel is one still body of one kind throughout, never split into marsh here and stream there.
3. A channel is a `river` from 40 m mean width, else a `stream`; its last stretch before the sea is `estuary`. Other
   still water is a `lake` (0.5 km2), a `pond` (120 m across), else its region's wet character: `blackwater-swamp`
   where trees stand over the water, `green-marsh` where reeds do.
4. A stream or river with no continuous water surface to the sea is still water. A fringe of stream or river
   (under 2 ha) whose only water neighbours are marsh or swamp takes that marsh or swamp's kind.

## Flow

Every running pixel runs to the neighbour nearer its outlet, so water follows the channel's centreline, joins
tributaries into the channel they meet and never reverses mid-channel. Still bodies have no flow; a channel
leaving one starts again. The map's edge is never an outlet. Speed is `still`, `slow`, `moderate` or `fast` from
estuary, width, wetness and roughness (the script's constants).

## Checks

`python3 -m tools.newworld.water_kinds` classifies and checks against `newworld/sources/water_accepted.json`;
`--chunks` writes the 4 x 4 look (source map beside kinds and flow arrows) to read before accepting. `--accept` is
run only on the owner's word. Read the arrows of every channel against the sea, and every small closed body against
its neighbours, before any change joins.
