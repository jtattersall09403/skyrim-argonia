# Outdoor spaces made to be dressed

For whoever builds the outside of a town from the city kit. The streets, courts, quays and gardens you build are
dressed afterwards with stalls, goods, carts, barrels, plants and signs of use. This page says what to leave room for
and what to write down. [Rooms made to be furnished](rooms-for-furnishing.md) does the same for insides.

This is the first version. No outdoor space has been dressed by the new method yet, so the sizes here are the pieces'
own sizes with room for a person beside them, and they will be corrected after the first one, Gideon's fish court.

All sizes are metres. A person is 1.83 tall and 0.91 across.

## What a space offers

- **A way through, always open.** Every street, lane, bridge, stair and quay has a clear way: 1.2 for people, 3.0
  where a cart goes. Nothing is ever dressed on a cartway or on a pavement. Build courts, yards and aprons beside
  the way for that.
- **Pitches.** A market or a trading quay has at least four. A pitch is 2.6 wide by 1.8 deep and level to 0.03, on a
  court's or a quay's own paving, with 1.2 clear at its open side for the buyer and 0.9 at the back for the seller.
- **Plain wall.** Beside each working door leave 1.5 of wall with no window, step or drain at its foot, for the
  goods of whoever works there. Beside a home's door leave 1.0.
- **Room at doors and stairs.** Keep 1.5 clear before every door and at the foot and head of every stair.
- **Edges at water.** On a working quay leave an apron 2.5 deep between the way and the edge, for ropes, crates and
  nets.
- **Corners.** Give each court one or two corners that no way crosses. Stores stand there.
- **Somewhere to hang things.** Beams, brackets, arcades or posts between 2.6 and 3.5 over the ground, near pitches
  and working doors.
- **Cover.** Part of each market is under an arcade, an awning or an eave, for goods the rain would spoil.
- **Bare ground at seams.** Where a wall, a stair or a paving's edge meets earth, leave the earth as it is and say
  where. Plants, stones and leaf litter cover the join afterwards.

## What belongs to the building of the town, what to the dressing

Build: walls, paving, steps, bridges, quays, mooring posts, wells, fonts, troughs, drains, statues, fixed seats,
planters, arcades, awning frames fixed to a wall, sign brackets, and lamp posts and lamp brackets.

Leave to the dressing: stalls and their goods, carts, crates, barrels, baskets, ropes, nets, tools, washing lines,
loose seats, pots, small plants, banners, signs, and lamps that stand loose.

## What to write down: `cities/<city>/draft/spaces.json`

Positions are in our world units, the same as `refs.jsonl`. Sizes are metres. Turns are in the same form as in
`refs.jsonl`.

```json
{"spaces": [{
  "id": "fish-court", "name": "The fish court", "use": "market", "for": "the river's catch, sold each morning",
  "holder": "the fishers", "outline": [[x, y], [x, y], [x, y], [x, y]], "ground": z,
  "ways_in": [{"at": [x, y, z], "from": "the quay stair", "main": true}],
  "ways": [{"line": [[x, y, z], [x, y, z]], "wide": 3.0, "for": "carts"}],
  "pitches": [{"role": "fish stall", "at": [x, y, z], "turn": 0, "size": [2.6, 1.8], "trade": "fish"}],
  "walls": [{"a": [x, y], "b": [x, y], "ground": z, "door": "slot id", "belongs": "the chandler"}],
  "edges": [{"kind": "water", "line": [[x, y, z], [x, y, z]]}],
  "cover": [{"outline": [[x, y], [x, y], [x, y]], "under": z}],
  "seams": [{"kind": "wall on earth", "line": [[x, y, z], [x, y, z]]}],
  "views": [{"eye": [x, y, z], "target": [x, y, z]}]
}]}
```

- `use` is one of `market`, `quay`, `yard`, `court`, `garden`, `street`, `gate`, `shrine`, `arena`, `burial`, or the
  trade's own word.
- A pitch's `turn` points its open side, where the buyer stands.
- `ways` is every line people walk through the space, with its clear width.
- `views` has an eye-height stand at each way in, looking across the space, and one from the farthest point in the
  town the space is seen from.
- Give every open space a row, a plain street included. A space with no row is not dressed.

## Cost

Leave a third of each square's triangles and draws for the dressing. The budgets are in the kit repository's
`docs/skyrim-asset-methods.md` and `docs/light-kit.md`.

## Before a space is handed over

- Walk every line in `ways`, and from each to every door: nothing is in the way.
- Check that no pitch, wall row or cover lies on a way.
- Take one still from each eye in `views` and put them with the draft.
