---
name: place-kit-structures
description: Build an outdoor structure by hand from a modular stone kit we own - a raised plaza, a terrace wall with its stairs, a shrine platform, a quay edge, a stone house with its owned door - measured from the pieces' real triangles, laid piece by piece in the studio scene so every finished face looks out and every open back is hidden, dressed with the kit's mossy variants and the maker's own plants, and looked at from far, near and eye height. Use when a place's design or adaptation adds a stone structure that no source holds whole.
---

# Structures built from a kit

A structure is carried from a source wherever one holds it (`place-source`, `place-adapt`). Where none does, and a
held kit has the pieces, it is built here by hand: the agent chooses each piece, sets it and looks. This skill owns
the stone outside and the growth on it. It passes on:
- rooms inside a kit: `place-kit-rooms`; a house built here needs a room behind its door, made there;
- the door of a stone building, and its pair into the room: `place-doors`;
- the open ground beyond the structure's feet (paths, stations, sap pools): `place-grounds`;
- moving, sinking, probing and the cold look: `place-look`.

## 1. The kit and its measures

The kits we own for Argonian stone are tabled in [reference.md](reference.md): each piece's size, its origin, its
level tops, which sides are finished and which are open backs, collision, scale the maker used, and the maker's
dressing palette. Measure any piece not in the table before using it:

    python3 -m tools.places.kit faces <mesh path>...

It reads the real triangles: size, origin (`lo`, `hi`), each level top's height (where the next piece or a person
stands), each side seen from outside as `finished`, `back` (an open back: the game draws nothing from that side) or a
miss, and collision. Find the mesh by `edid` in `out/places/catalogue/bases.jsonl`; place by the form key.

Rules the measures give:
- A piece with an open back is used only with that side against earth, a floor or another piece. The outer set's
  wall `XanmeerExtWall01` is finished on its `-X` face only and open on top: it is a retaining face, always capped
  by `XanmeerExteriorFloor` at its top (z 256).
- The second set's walls (`XanmeerNewSet02Wall...`) are finished both sides: the walls of a free-standing building.
- A piece's name is not its shape: the second set's `Wall06` (mesh `..._open_...`) is a closed panel. Use a wall as
  an opening only when its measure lets rays pass through the face (`miss` on `+Y`/`-Y` of four in ten or more:
  `XanmeerNewSet02WallOpen03`, the wall's own height, 266 wide).
- A piece with no collision (Cipactli's `1mjyaztecbuilding...`) is never walked on: use King of the Murkmire's copy.
- A scale is taken from how the maker scaled the piece (reference.md, "maker's scales"), or to meet a measured top:
  a flight is scaled so its top meets the course it climbs (`XanmeerExtStairs01` at 256/333 = 0.77 for one course).

## 2. The plan

Before placing anything write the plan on the kit's module (256 units, 3.66 m): the footprint in modules, each
level's height in courses, which face of each wall looks out, where the flights climb, where a person walks, and for
a house the door's wall. Size against a person (128 units). A house is at least 3 by 2 modules; less reads as a tomb.

## 3. Choose the site

Build on open ground that falls by less than half a course under the footprint: probe the corners and the middle
(`look <place> probe x,y`, ground at `box[0][2]`) and set the structure's base 16 units below the lowest. Where no spot in the area falls less than that, take the
least-falling one and bury the high side, or step the structure down the fall by courses. A terrace
goes into a slope that rises behind it, so its open backs sit in the earth. Keep trees out of the footprint and of the
camera's line: a still through a canopy is useless.

## 4. Lay it by hand

1. Pick one origin and heading; place each piece in that frame:
   `look <place> place <form key> <x,y,z> --rot <deg> --why "<what it is in the plan>"`. `--rot` turns clockwise
   from above; a piece's `-X` side faces west at 0, north at 90, east at 180, south at 270. Form keys, origins and
   the placing offsets of corners, flights and busts are in reference.md. Plants and loose things go on the
   ground with `--above 0` and no z. Keep the ids of every
   piece you place in a file as you go: a group subject (`id+id+...`) is how you look at the structure, and the
   only way to take it back out.
2. Order: the ground course, then each level's floor on the top the measure gives, then flights, then the crown
   (obelisk, bust, braziers), then the roof.
3. Ends and corners: a wall end never shows. Close a free-standing building's corners with a buttress wider than
   both wall ends together (`XanmeerNewSet02Pedestal03` at 1.25 for the tall wall); close a platform's or terrace's
   ends with the same retaining wall turned to face out.
4. A roof covers the frieze and reaches past it: the second set's `Roof02` corner and straight pieces make a hip
   roof; scale them so the eaves stand most of a metre past the wall's top (0.945 over `Wall05` on a 3 by 2 plan).
   A roof too small reads as a cap hidden behind the frieze.
   Where a buttress, wall end and cornice meet, black holes show (the pieces' open tops and ends): look at every
   such join near and close it by moving the buttress a few units out or up until the near still shows none.
5. A house's door is an owned door group set exactly as its maker set it (`place-doors`): King of the Murkmire's
   `XanmeerLDoor01` with its two pillars and two carved heads at the offsets in reference.md, the slab's back on
   the wall face. Never a door made up from pieces.
6. A hole in paving (round a tree) is lined with walls turned finished face in, so it reads as a well, not a pit.
7. After each course, take a still (section 6). Move, turn or swap what reads wrong before the next.

## 5. Dress it

Every structure stands dressed, inside every round, never at the end. Dress from the maker's own palette, counted
round King of the Murkmire's ruins (reference.md): reach and sword ferns, undergrowth, swamp cypress, death bell,
hanging moss, marshmerrow, date palms, mossy rocks, moss clusters. Use a piece's mossy variant where one exists
(`...Moss`).
- Ferns in clumps of three at every wall foot and on every ledge; nothing taller than a fern within 2 m of a
  doorway or a flight's foot, and no rock on a step.
- A tree or palm stands on earth, never on paving: on a terrace or plaza only in a lined well.
- Bigger growth near the stone, or nothing reads from afar: a shrub at a corner, undergrowth, a cypress or palm
  behind; never one in front of the face the structure is seen by.
- Moss clusters on the paving's back corners and on cornices; hanging moss on a face.
- No vine sheets from other kits and no giant vine clusters: from a distance they read as pale reeds or glowing pods.
- A house gets no clutter: the effort is its stone and the growth on and round it.

## 6. Look

Take a still after each course from one fixed three-quarter camera (`look <place> at <x,y,z> --stand <x,y,z>`,
the stand clear of any canopy and above any foliage). Then the review set: far and high (`at <group> --from se
--high --noon`, `--no-canopy` if a tree fills the lens), at eye height by `--stand x,y,z` on the path a person walks
up, 1.6 m above its ground (the automatic `--eye` camera lands in tall grass), and near on one joint.

Read each still cold (`place-look`, The cold look): a seam, two faces fighting, an open back, a black hole at a
join, a piece floating or buried, scale against the figure, growth hiding the face, dirt between a flight and the
face it climbs (move the flight onto the face until `look <place> section A B` across the join shows them
touching). A fault the recipe made is cured by rewriting the step that made it.

## Where to build: the scratch session

A structure built to learn or to show is built in a scratch session of the proving ground (`look proving-ground
...`) on its open ground, and never committed: `look proving-ground reset` discards it. A structure for a real place
is built in that place's session and committed by `place-look`; it is an addition of the place's design
(`place-design`, `place-adapt`), and a house among them gets its room by `place-kit-rooms` before it is handed over.
