# Xal-Bok: which of the eleven models the kits already give

The design (`paper/xalbok/design.md`, "Can we build it?", and `owed-place.md`, section 2) asks for eleven models. Each was held against the three finished kits on the kit repository's branch `merge/three-kits` (commit `c6e2e3d8d`) on 2027-01-02. The kit's own code was run at the size that the design gives, and the triangles, sizes and openings below are read from the mesh that came out. The held pieces were read from their own model files.

**In short:** nothing serves untouched. Eight are kit parts to extend, and five of those already come out at the right size from the kit's own call. Three are to be made: the serpent, the clay and the maul's head.

| | Model | Verdict | Starts from |
|---|---|---|---|
| 1 | The serpent with his crest | **Make** | `carved.head`'s way of cutting a mouth, `hydraulics.ridge` for his back |
| 2 | The lining | **Extend** | `inside.wall` |
| 3 | The raft with the post | **Extend** | `afloat.raft` (floating kit) |
| 4 | The bowl | **Extend**, size ready | `hydraulics.collector` |
| 5 | The far door | **Extend**, size ready | `hydraulics.sluice`, `hydraulics.guide` |
| 6 | The nest | **Extend**, size ready | `hydraulics.collector` |
| 7 | The picture floor | **Extend**, size ready | `outside.flags` |
| 8 | The clay, whole and broken | **Make**; the egg is a held one | King of the Murkmire's egg and broken urns |
| 9 | The tablet slab, five faces | **Extend**, size ready | `pictures.tablet` |
| 10 | The nine warriors | **Extend** | `marks.figure` |
| 11 | The maul's head | **Make** | a held mace's handle |

The files are `kits/xanmeer-stone/` (`inside`, `outside`), `kits/xanmeer-ruin/` (`carved`, `engines`, `marks`, `pictures`, `relics`), `kits/drowned-xanmeer/hydraulics.py` and `kits/floating/afloat.py`.

## One thing that touches several

**Every kit model is written as fixed scenery.** Twenty-one of the xanmeer kit's exported models were read: nineteen have their solid on the game's layer 1 and two have none. `kits/core/lite/nif.cpp` sets no layer on the body (line 37). The lining has to be marked as moving scenery, which is layer 2, so the writer needs a layer for each model. It's one field, handed through `kits/core/lite/nif.py`, and it has to be there before trial 1. A held urn of Skyrim's (`ruinslargeurnnostand01.nif`) was read on layer 2 with the same reader, so the reader can check the result.

## The eleven

**1. The serpent with his crest: make.** He has to be 12 metres wide, 16 deep and 17 high, hollow over a shaft 7 by 14 that is open at the bottom, with a mouth 5 wide and 2.6 high, a room of 7 by 5 behind the eyes and a flat top with feathers 2 metres high.
- `carved.serpent_stack` stretched to 17 metres high comes out 4.5 by 5.8, in 10,336 triangles, and it's solid. Its collision is one box. It's a pillar of coils, and below about 1.45 metres it refuses to be made at all, so it isn't the woodcarver's little serpent either.
- `carved.head('crocodile', L=16, way=(5, 2.6))` gives a mouth that somebody can walk into: 4.7 metres clear between the teeth and 4.9 further in, with 2.8 to 3.1 metres from its floor to the roof. It's 8.4 wide, 16.6 long, 11.6 high and 30,262 triangles. It's a crocodile of stone, so what is reused is the way it cuts the opening and gives the jaw and cheeks their own solids.
- `hydraulics.ridge(L=10, w=1.2, rise=.33)` makes the line along his back: 670 triangles, and eleven boxes for its solid.
- Held pieces tried: King of the Murkmire's `XanmeerBustSnake01` (`argonia/xanmeer/detail/snakestatue01.nif`) is 5.1 by 5.1 by 10.8 metres and solid stone, no more than 3 metres across from its neck up. The mod's snake skull is 2.3 metres long. Neither has a way in, neither is wood.
- Make him in parts of one frame: the head with its chamber, the coils with the gap between them, the shaft's lining, the crest, and the two lines of leaves. Three placings share them. The little serpent is the same code without the hollow parts.

**2. The lining: extend `inside.wall`.** At 16 by 8 metres the `old` wall is 358 triangles and one box, and its face is flat: the stones are in its picture and not in its shape. With `band=None, plinth=False` a 4 by 4 panel is 6 triangles. To add: a smooth dark sheet of its own (`xanlook.quarry('black')` is the dark stone, and the highest shine a sheet has now is `XanSmall`'s 90), a turned corner, a pierced panel for the slots and the spout, and layer 2. `wells.lining` has the right name but it's a round well's collar, 3.6 metres across, with no solid. It's for every dungeon, so it goes into `kits/xanmeer-stone`.

**3. The raft with the bronze post: extend `afloat.raft`.** `raft(P, l=8.6, w=5.3)` comes out 9.5 by 5.7 over the ends of its trunks, 7,130 triangles, with its deck at 0.46 and one solid under the whole of it. Give it `l=7.7, w=5.0` if 5.3 by 8.6 has to include the trunk ends, because the room is fitted to it. To add: the upper step, the two ropes (taut and slack, as thick as an arm) with the knot as a piece of its own that can be pressed, and the post in its groove, which `engines.spindle` and `hydraulics.guide` already make in bronze (the guide is 4.1 metres, 220 triangles). The raft is in the floating kit's own wood and fibre, so the house takes those two sheets along. No held raft was found: the nearest is a fish dock.

**4. The bowl: extend `hydraulics.collector`.** `collector(r=1.5, h=.95, throat=.01)` is exactly 3 metres across in 2,880 triangles, and its solid is sixteen pieces round the side, so somebody can stand in it. The kit's own bowl has a hole in the middle, and `throat=.01` closes it to a centimetre, which the water covers in the full one. To add: three short chains to a ring (`engines.chain_run(3)` is 1,248 triangles, so use flat chain for the long one), a small cap under the throat, the water, and the three poses: level, leaning west and tipped. A pose has to turn the solid with the model.

**5. The far door: extend `hydraulics.sluice`.** `sluice(w=4, h=4, d=.5)` is a slab of four stones banded in bronze, 4.02 by 0.67 by 4.0, in 1,636 triangles with one box. That's the great door's width. The narrow ones are the same call. `guide` is the groove that it runs in. To add: the wooden arm as thick as a leg, standing out 0.33 metres or drawn in, a sill half a metre deep and the wooden bar at chest height on the inside. The arm belongs to the slab's model in both its states, and it needs its own solid so that he can be seen to push on it. The dry store's slab is the same call without the arm. The great door's clay is number 8's, as a strip along each edge.

**6. The nest: extend `hydraulics.collector`, not `hydraulics.nest`.** The kit's `nest` is a ring of reed 0.5 metres across for one egg. Asked for at 2.6 metres it's still only 0.17 high, and it has no solid. `collector(r=1.3, h=1.25, throat=.01)` is 2.6 across with its rim at 1.25, in 2,880 triangles and sixteen solids, so somebody can hide behind it and climb over it. To add: the water, the glowing moss on the rim and eggs. The eggs are held ones (King of the Murkmire's, 0.36 by 0.45). Seven stand in one room, so cut the sides from 48 to 24. `fittings.basin` at the same size is square and 130 triangles, if one wants to be plainer.

**7. The picture floor: extend `outside.flags`.** `flags(w=14, d=6.2, size=.66)` covers the gallery with separate stones, each with its own joint and edge, in 11,168 triangles over one flat solid. To add: a list that says which stone is pale and which is dark, drawn from a picture of his face from the front with one eye, a slit in each stone as part of the sheet, and one stone that's left out of the floor and is a piece of its own. `outside.paving` has a `lay` argument that already takes an order of stones, at 24 triangles for 7 by 6.2, but its stones are only painted. Use it for the plainer version or for the far view.

**8. The clay, whole and broken: make, apart from the egg.** No kit has clay that seals or breaks. `stones.broken` breaks stone. The kits' jars (`lite.wares`) are whole.
- **The egg is held:** King of the Murkmire's `ArgonianEggRed01` (`1655EE`, `argonia/argonianeggs/dragoneggs5.nif`) is 0.36 by 0.45, which is the size of a head. It gets our own sheet of red clay with the painted flames.
- **Broken clay, held pieces tried:** the mod's four broken urns (`XanmeerClutterUrnBroken01` to `04`, the two that were read 430 and 258 triangles, half a metre to a metre across) do for the heap in the burning place. They're plainly pots, so they don't do for a door. Hearthfire's clay pile is 4 by 4.5 metres of wet mud, and it suits the foot of the plug.
- **To make:** a sheet of hand-pressed red clay; a door's fill of 2.4 metres wide and the plug of the yard's mouth, each whole, cracked and weeping, and as a broken edge that stays in the frame; the strip for the great door's and the chest's edges; three or four thick shards; the egg's two halves.

**9. The tablet slab: extend `pictures.tablet`.** At 4 by 4.5 metres and 0.4 thick with the serpent cut in it, it's 3,431 triangles and one box, and it fills its frame from edge to edge. The width and the height are free, so one call fits every one of the five doorways. `engines.gate_leaf` is the same slab with its hinge at zero and bronze at the top and the foot (4,095 triangles at 4 by 4), which is the one that swings. To add: five drawings (Jewel, Trees, Knot, Coils, Warriors) as lists of lines beside the six that `pictures.py` has, and bands of glyphs for the words. `gate_leaf` takes its ring off with a small argument: these doors have no handle.

**10. The nine warriors: extend `marks.figure`.** Its four states fit the room: standing (843 triangles), fallen (846), carrying (1,011) and an empty bay (220), each a slab 1.4 by 2.1 metres. `w=1.1` puts nine of them in the ten metres of the south wall. Looked at as meshes, the person in them is a stick figure a hand deep, who walks with both arms raised, and the fallen one is the same drawing turned over. That's enough for a puzzle's sign and too little for the carving that the whole house leads up to. To add: a drawing `warrior` with a tail, a weapon and the bowl, three or four of them so that the nine differ, each standing and lying down, cut deeper (`tablet(carving=.1)` works: 4,108 triangles at 2.4 by 3.6).

**11. The maul's head: make.** No kit has a weapon, and the mauls that hang on the xanmeer racks are 132 triangles of a mason's tool.
- Held pieces tried, all read: Skyrim's steel mace (0.89 metres long, 1,032 triangles) has the right handle and the wrong head, with flanges. The silver maul of Heavy Armory (0.74 metres, 1,724 triangles) is a hammer block. The Argonian long mace is 1.15 metres and for two hands. A search by look for a mace like a fist found none.
- Take the steel mace's handle, length, grip and reach, and make one bronze head like a closed fist, 0.16 to 0.2 metres, in the kit's own `XanMetal`. Its figures are those of one held mace.

## Useful beside them

The lever rooms, the traps and the gates are King of the Murkmire's in the design. The kit has its own of most of them, in the same stone as the rest of the house and at the size that's asked for: `engines.lever` and `socket` (488 and 134 triangles), `hydraulics.grille(w=2.2, h=2.6, n=11)` with one solid sheet (1,760), `engines.plate`, `spikes` and `port`, `engines.wheel`, `pulley` and `tackle`, and `engines.gauge` for the marks of the water's height. Sixty-nine spare models for moving states are already in the export, listed in `cities/show-xanmeer/draft/alternates.json`. The design's own choice stands where the mod's piece brings its working script with it (the darts, the blade, the spiked wall).
