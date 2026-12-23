# Outdoor spaces made to be dressed

For whoever builds the outside of a town from the city kit. The streets, courts, quays and gardens you build are
dressed afterwards with stalls, goods, carts, barrels, plants and signs of use. This page says what to leave room for
and what to write down. [Rooms made to be furnished](rooms-for-furnishing.md) does the same for insides.

The sizes come from dressing Gideon's forty outdoor spaces from one list in one run
(`newworld/places/gideon/outdoors.json`). Dressing finds its own places from your real triangles, so nothing here asks
you to say where a barrel goes. It asks you to leave room and to say what the ground is.

All sizes are metres. A person is 1.83 tall and 0.91 across.

## What a space offers

- **A way through, always open.** Every street, lane, bridge, stair and quay has a clear way: 1.2 for people, 3.0
  where a cart goes. Nothing stands in a cartway, on a stoop, on a stair or on a door's own ground. A house may keep
  its things on the pavement against its own wall where 1.2 stays clear past them, so a pavement in front of houses
  is at least 1.9 deep.
- **Pitches.** A market or a trading quay has at least four. A pitch is 2.6 wide by 1.8 deep and no steeper than
  6 in 100, on a court's or a quay's own paving, with 1.2 clear at its open side for the buyer and 0.9 at the back for
  the seller. Its open side looks at the way people come along. No two pitches stand back to back closer than 1.8.
- **Plain wall.** Beside each working door leave 1.5 of wall with no window, step or drain at its foot, for the
  goods of whoever works there. Beside a home's door leave 1.0. A drain, a gully and a fixed seat each keep about 1.2
  round them clear, so one set in the middle of a short wall takes the whole wall: put it at an end.
- **Room at doors and stairs.** Keep 1.5 clear before every door and at the foot and head of every stair.
- **Edges at water.** On a working quay leave an apron 2.5 deep between the way and the edge, for ropes, crates and
  nets.
- **Corners.** Give each court one or two corners that no way crosses. Stores stand there.
- **Somewhere to hang things.** Beams, brackets, arcades or posts between 2.6 and 3.5 over the ground, near pitches
  and working doors.
- **Paving that says it is paving.** Lay courts and lanes as pieces of their own. Paving merged into one model with its
  steps and kerbs is read by its shape alone, and only its wide level parts are used.
- **Open rooms.** An arcade, an open-sided hall, a porch or a market hall is one space with the ground before it: give
  it a row here, not in the rooms file, with its `cover` and its posts. Goods stand between the posts and hang from the
  beams, and the way under the cover stays as clear as any street.
- **The Hist's ground.** The ground round a Hist is a space of its own, use `shrine`: leave the earth round
  its roots bare, wide enough for its sap pool, with no paving, pitch or seat on it. The tree is always one of the Hist models we hold, never built.
- **Cover.** Part of each market is under an arcade, an awning or an eave, for goods the rain would spoil.
- **Bare ground at seams.** Where a wall, a stair or a paving's edge meets earth, leave the earth as it is and say
  where. Plants, stones and leaf litter cover the join afterwards.

## What belongs to the building of the town, what to the dressing

Build: walls, paving, steps, bridges, quays, mooring posts, wells, fonts, troughs, drains, statues, fixed seats,
planters, arcades, market stalls that are part of the place's look (marked `built`), awning frames fixed to a wall, sign brackets, and lamp posts and lamp brackets.

Leave to the dressing: every other stall, the goods on every stall, carts, crates, barrels, baskets, ropes, nets, tools, washing lines,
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
  "pitches": [{"role": "fish stall", "at": [x, y, z], "turn": 0, "size": [2.6, 1.8], "trade": "fish", "built": false}],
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
- `built` is true where you built the stall or the counter itself. Its goods are then laid on your counter and no stall
  of ours is put there. The counter's top is 0.8 to 1.0 over the ground with nothing fixed on it.
- `ways` is every line people walk through the space, with its clear width.
- `views` has an eye-height stand at each way in, looking across the space, and one from the farthest point in the
  town the space is seen from.
- Give every open space a row, a plain street included. A space with no row is not dressed.

## If you furnish and dress the space yourself

Write one folder a space, `cities/<city>/draft/outdoors/<space>/`, in the room's form (`docs/furnish-while-building.md`
in the kit's repository): `room.json`, `furnish.json` and `solids.json`. Four things are asked of a space that a room
does not need:

- `room.json` says `world`: the point in our world units where the folder's metres are zero, and `turn` if its axes are
  turned against ours.
- The folder's name is the space's `id` in `spaces.json`. Its outline, its ways and its neighbours are read there.
- `room.json` has `people`, a row for each person who works or waits there:
  `{"who": "the potter", "at": "bench", "side": "back", "does": "sells"}`. `at` is the `id` of one of your rows.
  The spot is kept clear and the person is stood on it.
- The city's `refs` and models are on the same commit. What a thing stands on and against is read from those.

Your small goods are rows by kind and amount. Say how full a space is by what people do there. In front of plain
houses, Skyrim's own cities have about 1.7 things a door at most, and more than half of the doors have none.

## Cost

Leave a third of each square's triangles and draws for the dressing. The budgets are in the kit repository's
`docs/skyrim-asset-methods.md` and `docs/light-kit.md`.

## Before a space is handed over

- Walk every line in `ways`, and from each to every door: nothing is in the way.
- Check that no pitch, wall row or cover lies on a way.
- Take one still from each eye in `views` and put them with the draft.
