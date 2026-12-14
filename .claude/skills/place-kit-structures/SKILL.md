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
a house the door's wall. Size against a person (128 units).

A house reads as a home, not a tomb or shrine, by four things, all kept: it stands on a low platform (1.4 m, so the
marsh grass does not swallow its foot) with steps up to the door; its walls are plain (the outer set's
`XanmeerExtWallSmall01` at 1.2, finished both sides) with square piers at the corners; its door is a small owned door
group (`XanmeerLDoor03` with its pillars); and its roof is steep thatch (section 4, step 4), never the second set's
stone hip roof, whose mass and frieze read as a temple. A footprint of 2 by 2 modules is enough; a bigger house is
two blocks joined (a hall and a lower room whose ridge turns the other way), a porch of two columns under a thatch
lean-to, or a row of houses stepping up a terrace with their doors on different faces and their roofs at different
pitches.

## 3. Choose the site

Build on open ground that falls by less than half a course under the footprint: probe the corners and the middle
(`look <place> probe x,y`, ground at `box[0][2]`) and set the structure's base 16 units below the lowest. Where no spot
in the area falls less than that, take the least-falling one and bury the high side, or step the structure down the
fall by courses. A terrace goes into a slope that rises behind it, so its open backs sit in the earth. A quay stands
at a real shore: its finished face in water (ground under 0), its deck level with the bank top behind it.

Before building, list the world's tall things within 25 m of the footprint (trees, boulders, stumps: the place's
ground bundle refs taller than 4 m) and move the site until none stands in the footprint or between it and the
cameras of section 6; they cannot be deleted from a scratch session, and a still through a canopy or past a boulder
is useless. Leave one or two farther off to frame it.

## 4. Lay it by hand

1. Pick one origin and heading; place each piece in that frame:
   `look <place> place <form key> <x,y,z> --rot <deg> --why "<what it is in the plan>"`. `--rot` turns clockwise
   from above; a piece's `-X` side faces west at 0, north at 90, east at 180, south at 270. Form keys, origins and
   the placing offsets of corners, flights and busts are in reference.md. Plants and loose things go on the
   ground with `--above 0` and no z. Keep the ids of every
   piece you place in a file as you go: a group subject (`id+id+...`) is how you look at the structure, and the
   only way to take it back out.
   After each stroke, probe one piece of each base it added: a base given by a wrong key places a ref with no
   model (`edid` null), and whatever was to stand on it floats.
2. Order: the ground course, then each level's floor on the top the measure gives, then flights, then the crown
   (obelisk, bust, braziers), then the roof.
3. Ends and corners: a wall end never shows. A house's corners are square piers (`XanmeerExtWallPillar04` at 1.2,
   their foot 76 units under the floor) set on the corner, covering both wall ends; a platform's or terrace's corners
   are `XanmeerExtWallCor`. After the walls, take a near still of each corner: a black hole at a join means a pier or
   corner is off its point.
4. A house's roof is thatch: King of the Murkmire's stable roof slab (`ImpStableRoofPiece01Morr`, from Journey to
   Baan Malur, reference.md) set as a tilted piece. Two long slabs meet at the ridge (pitch 56, scale 1.8 over a
   2-module wall), and two steeper slabs (66, 1.35) close the ends, tucked under the long ones. The eave stands on
   two courses of cornice (`XanmeerExtWallMantle01` at 1.25) so the thatch fringe clears the door's top. The pose
   maths and the slab's top-edge anchor are in reference.md, "Tilted pieces"; a tilted piece is placed by `look
   <place> op <file>` with a `ref.add` row whose `rot` holds all three angles, never by `place`, which turns about
   the vertical only. A porch roof is one slab at 22 degrees from just under the eave to the column tops.
5. A house's door is an owned door group set exactly as its maker set it (`place-doors`): King of the Murkmire's
   `XanmeerLDoor03` (3.6 m) with its two pillars at the offsets in reference.md, the slab's back on the wall face and
   the wall left whole behind it. Never a door made up from pieces.
6. A hole in paving (round a tree) is lined with walls turned finished face in, so it reads as a well, not a pit.
7. After each course, take a still (section 6). Move, turn or swap what reads wrong before the next. `look <place>
   undo` takes back the session's last stroke, whatever structure it belonged to: build one structure at a time and
   undo only while it is the last one built.

## 5. Dress it

Every structure stands dressed in every round, so it looks grown into the marsh. Dress in this order, because a ray
or a plant laid first stops the next:

1. Growth on the stone, by `look <place> flush <base> <wall id> <heading> --height h`: `--height` counts from the
   wall's own floor (a retaining wall's floor is a course under its top: about 210 to 230 for a moss cluster under the
   cornice). Creepers (`DA13VineWall01` at 0.55, `WTIvyWall01`), moss clusters and hanging moss on some faces, never
   all; on a house the roof stops a ray at the wall's top, so hang growth on its walls below 160.
2. Ruins only: fallen mossy rubble of the same stone (`XanmeerRubblePile08Moss`, `XanmeerRubbleBlocks05Moss` and
   `06Moss`) at the wall feet and corners, sunk 12 units, never on a flight or a path; never a world boulder.
3. Clumps at the wall feet: three to six ferns and broad-leaved plants (sword and forest ferns, Cipactli jungle
   shrubs, swamp plants) in a clump at each corner, heavier at the back corners, lighter or none on the front; on a
   terrace's or plaza's decks a few in the corners against the next face. Vary kinds and scales (1.1 to 1.7) so no
   two clumps match and no wall foot is an even carpet.
4. Bigger growth behind and beside: a date palm, a tree fern or a swamp cypress framing it (palms 0.5 to 0.6,
   cypress 0.4), never in front of the face it is seen by; a tree stands on earth, never on paving.
5. Bare trodden earth where people walk, painted (`look <place> paint ArgoniaNewWorld.esm:010039 --stroke ...`, size
   150 to 200) from each flight's or step's foot out along the way in, so grass stops at the path.

Mix the mossy and clean variants of a piece where both exist. A house gets no clutter. No piece flagged Nordic in
the bases (`TreeReachFern`, the farmhouse ivy, Windhelm's loose blocks).

## 6. Look

Take a still after each course from one fixed three-quarter camera (`look <place> at <x,y,z> --stand <x,y,z> --plain
--noon`). Then the review set, clean (`--plain`, no box, ruler or label drawn over it): far (15 to 25 m out and
10 m up, the whole structure and its framing), near (8 to 12 m, the stone and its joins), and eye height on the
path a person walks up, its stand 112 units above the ground at that spot (the ground probed there, not the
structure's base). Move any camera whose line passes through a canopy, trunk or boulder. Crop the studio's commit
stamp (the bottom 48 pixels) before a still goes to anyone; the marsh's overcast noon renders near-black, so
stretch its levels (auto-contrast at 0.5%, then gamma 0.7) for daylight, and say so beside it.

Read each still cold (`place-look`, The cold look): a seam, two faces fighting, an open back, a black hole at a
join, a piece floating or buried, scale against a person, growth hiding the face, dirt between a flight and the face
it climbs (move the flight onto the face until `look <place> section A B` across the join shows them touching).
Anything floating in the sky is picked (`look <place> pick <still> px py`) before it is judged: if it is ours, fix
it; if it is a world plant of the ground (some world trees draw only their leaf clusters in the studio), turn the
camera so it is out of frame and say so with the pick. A fault the recipe made is cured by rewriting the step that
made it.

The film of a build is its per-course stills in order, crossfaded, each with a short plain caption of what that
course did and what is still wrong, ending on the eye still.

## Where to build: the scratch session

A structure built to learn or to show is built in a scratch session of the proving ground (`look proving-ground
...`) on its open ground, and never committed: `look proving-ground reset` discards it. A structure for a real place
is built in that place's session and committed by `place-look`; it is an addition of the place's design
(`place-design`, `place-adapt`), and a house among them gets its room by `place-kit-rooms` before it is handed over.
