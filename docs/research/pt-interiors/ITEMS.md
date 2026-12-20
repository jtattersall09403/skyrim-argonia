# Project Tamriel's interior guides, item by item

Every rule, technique, standard, measure, checklist line and review criterion of the three pages the owner attached
(2026-11-29), one row each under the page's own heading, with what we do about it. Read whole from the text extracted
from the owner's .mht files; the pictures in those files arrived damaged and do not open (see
[PAGES-FOR-THE-OWNER](PAGES-FOR-THE-OWNER.md), which also lists the linked pages the wiki would not serve).

## For the owner: what our drafters now do in a room that they did not before

- They check that a room fits the building outside it before furnishing: the same shape, a little larger at most,
  more room only where a cellar or a bank gives it, its door on the side the outside door is on, stairs rather than
  trapdoors.
- They set each room's light, its private or public flag and its water as Skyrim does: the lighting of a comparable
  room, homes and shops private, a flooded room's water level matching the water outside.
- They place small things the way Project Tamriel teaches: choose a flat spot first, tilt in small steps until the
  thing sits flat, then look from close by on two sides.
- Soft things (sacks, pillows, clothes, rugs) may sag; hard things never cut into each other. Furniture stands wholly
  on a rug or wholly off it.
- They never scale anything a player can pick up, nor crates, barrels or chests. Furniture, baskets and sacks have
  set limits. A rug is moved or swapped before it is resized, and resized only within Skyrim's own range.
- Tableware and soft goods follow the household's culture and wealth: one table for our eighteen cultures, each
  entry marked as lore, reasoned from lore, or simply the piece we hold. Floors in marsh houses get mats, reeds and
  woven rugs, never fur.
- Food is mostly local. A home holds one to three books, each chosen for whoever lives there, and never two copies
  of the same book. A skill book appears only where its owner has that skill.
- Rooms use many small lights rather than one bright one. A room never has more lights reaching one spot than any
  Skyrim room does (four shadow-casting lights, six in all).
- Rooms built from kit pieces stay on the kit's grid, use pieces only for what they are, and follow rules for caves
  (rock stays solid, size by number of chambers), tombs (they lead downward), and wrecks (nothing tidy, nothing
  floating).
- Every furnished room gets a nine-line look before you see it, and the room check now catches the new faults by
  itself.

Sources (Project Tamriel Wiki, read 2026-11-29):
- Interior Guidelines, https://wiki.project-tamriel.com/wiki/Interior_Guidelines (revision 17137)
- Item Placement Tutorial, https://wiki.project-tamriel.com/wiki/Item_Placement_Tutorial (revision 3109)
- Interior Modding Tutorial, by Thrignar Fraxix, https://wiki.project-tamriel.com/wiki/Interior_Modding_Tutorial (revision 4649)

**Rows:** Interior Guidelines 276 (G 146 general, A 40 asset-specific, T 68 tileset-specific, P/C/R/O 22 path grids, cleaning, refits and resources), Item Placement Tutorial 16, Interior Modding Tutorial 21: 313 in all. Every heading of each page has its rows.
**Verdicts:** HAVE (we already do it, cited), ADD (transfers and we lacked it: added, cited), CHANGED (transfers in a
Skyrim form, said and measured), NO (does not transfer, why).

**Where things landed** (file and line, as of this commit):
PD = `.claude/skills/place-interiors/SKILL.md` (Furnishing a room, line 87; steps 1 to 9 at lines 95, 103, 111, 118,
126, 134, 142, 151, 154; no copying and no cobbling, line 164). PR = `.claude/skills/place-rooms/SKILL.md` (Fitting the
building outside, line 76; Cell settings, line 96; private rooms and locks, line 43). KR =
`.claude/skills/place-kit-rooms/SKILL.md` (Kit craft 43, Caves 58, Ruins and tombs 73, Wrecks and flooded rooms 81).
PS = `.claude/skills/place-stock/SKILL.md` (Food and drink 170, Books 177, Unique and quest things 185). PST =
`.claude/skills/place-streets/SKILL.md` (A room's walking mesh, line 75). PL = `.claude/skills/place-look/SKILL.md`
(The hand-over look: a room, line 104). PC = `.claude/skills/place-check/SKILL.md` (step 9, line 45; failure table, line
93). PSY = `.claude/skills/place-system/SKILL.md` (job table, lines 71 to 73). RG = `docs/design/room-goods.md` (tableware
and soft goods by culture and band). IC = `python -m tools.places interiors <place> check` (`tools/places/interiors.py`;
tests in `tools/tests/test_places_swap_interiors.py`).

**Measured in Skyrim** (rule 0034; `~/.argonia/scratch` script over the 383 interiors of our extracted source bundles,
63 of them Skyrim, Dawnguard and Dragonborn cells): references per room median 231, nine in ten under 991, largest 3,385;
lights per room median 6 (p10 2, p90 23), shadow-casting lights per room median 2 (p90 4, largest 8); at any light's
spot at most 4 shadow-casting lights and 6 lights in all reach (p90 2 and 5); 28 of 63 rooms use one lighting template
(`Skyrim.esm:0A1196`); ambient summed over its three colours median 141 of 765 (p10 93, p90 224), 30 of 55 grey
(channels within 4 of each other); directional light brightest channel median 80 of 255; 29 of 63 rooms have a north
marker; 11 have water; 393 of 6,282 pick-up things (6%) are scaled, almost all food (bread 1.14, potato 0.84, leek 0.7).
Earlier measures of furnishing (docs/research/new-art/interior-dressing.md, 112 houses) are cited where used.

## Interior Guidelines

### (introduction)

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G1 | Every somewhat intact building needs an interior | HAVE | place-rooms, Carried rooms: every laid source door gets its room |
| G2 | Interiors are made like exteriors but more detailed | HAVE | PD Furnishing a room: furnished by hand, inside, looking |
| G3 | Read the editor's tips page too | NO | the Construction Set page is about their editor; ours is the studio and `look` (page listed for the owner) |

### Tutorials

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G4 | Three tutorials: quickest interior, interior modding, manual item placement | HAVE | two read here whole (below); the quickest tutorial listed for the owner |

### Showcases

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G5 | A new interior maker passes a showcase before claiming interiors | CHANGED | our form: the hand-over look of a room (PL 104) and the scratch proof of this pass; every drafter is held to it per room |
| G6 | The showcase is teaching, not adversarial | HAVE | the lead's notes and answers (tooling/lead-guidance.md) |
| G7 | Build it with the base game only, no other mods | NO | we build from the mods we hold by design (decision 0041) |
| G8 | Allowed tools: code patch, editor extender, fixed collision meshes, door marker replacer | NO | editor tooling; our studio reads real meshes (geometry, not boxes) |
| G9 | Vanilla meshes with collision larger than the item make a drop land twice | CHANGED | our seat is from the rendered mesh's triangles (`look place --within`, `probe`), never a collision box: PD step 4 |

### Requirements

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G10 | A two-floor building, main floor and basement, 2 by 3 | NO | a test shape; our room sizes follow the building outside (PR 76) |
| G11 | Stairs between floors, never trap doors | ADD | PR 85 (Floors) |
| G12 | Choose a real exterior shell and build to it | HAVE | PR Each household its own room, step 1; PR 76 |
| G13 | Use the interior shell set of the style | HAVE | carried rooms keep their shell; KR Choose the kit |
| G14 | Poor Dunmer furniture only, flattened versions | NO | Morrowind's set; the principle (one set, one band) is PD 103 |
| G15 | Use at least ten of the shared asset library's items | NO | a test of their library; we take from all we hold |
| G16 | Prefer the shared library's container over vanilla's, for its contents | CHANGED | our contents come from the stock source, not the container's list (PS section 5) |
| G17 | Clutter enough: compare recent similar interiors | ADD | PD 164 ("judged by eye against Skyrim's comparable rooms"); PL 104 line 3 |
| G18 | Clutter fits a lower-class dwelling, by the tableware guide | ADD | RG; PD 103 |
| G19 | An axe resting head on floor, handle on wall, blade rotated to rest | ADD | PD 118 ("bones and skulls ... all three axes"; things leaning seated on two surfaces) |
| G20 | A spoon laid right in an empty bowl | ADD | PD 118 (seat on the real surface, look close on two sides) |
| G21 | A lesser soul gem and a flower placed where they make sense | HAVE | PS Loose things: each with its reason |
| G22 | A locked container or door with its own key, named by the id rules | HAVE | PS 5 Containers (key keeper, named key); PR 43 locks |
| G23 | Uniquely keyed locks are rare, for prominent places | HAVE | PS 5 ("a lock nobody keeps stays keyless") |
| G24 | A north marker set right | CHANGED | PR 87 (The door: north marker for added and kit rooms); IC reports `north_marker` |
| G25 | Set the cell's lighting, fog and illegal-to-sleep | CHANGED | PR 96 Cell settings |
| G26 | Clean the file: no dependencies beyond the base and library | HAVE | the build writes only our records; the no-assets guard |
| G27 | Include a path grid | CHANGED | navmesh: PST 75 |
| G28 | All original: inspiration yes, copying no | HAVE | PD 164; `interiors alike` (place-rooms) |
| G29 | A showcase not reviewed in days: ask a senior | NO | their forum process |

### Showcase Size

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G30 | Two storeys so the maker learns stairs and ramps without gaps | ADD | PR 85 (stairs laid without a gap) |
| G31 | Stairs within the footprint; upper floor above, basement below | ADD | PR 85 |
| G32 | Proper rotation of objects is vital | HAVE | PD 118 |
| G33 | Snap to surface does most rotation; know the manual way for edge cases | CHANGED | our `place --within` seats on the mesh; `tilt`/`roll` for the rest: PD 118 |
| G34 | Manual rotation needed for bled things, odd geometry, things resting oddly | ADD | PD 118, 124 |
| G35 | Flattened furniture allowed now | NO | Morrowind furniture variants |

### Interior Claim Workflow; Getting Started

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G36 | Ask for help and post progress images any time | HAVE | lane notes to the lead (lead-guidance.md) |
| G37 | Claim an interior through the claims browser | NO | their process; our places are owned by one agent (place-system) |
| G38 | Get the asset library release and its development version | NO | their files |
| G39 | Get the province master and its update | NO | their files |
| G40 | Get the section files with the exterior | NO | their files; our exterior is the place files |
| G41 | A work-in-progress file on the claim is the base to work from | HAVE | a place is changed narrowly on its committed files (CLAUDE.md; place-change) |
| G42 | Load order without the province master when editing the interior | NO | editor process |
| G43 | Check the exterior to learn the interior's size | ADD | PR 76 (Shape and size) |
| G44 | Read the claim's requirements: they avoid conflicts with neighbours | HAVE | the place record and promise list (place-plan) |
| G45 | Decide a character: who lives or works there and how it would look | HAVE | PD 95 (who lives here decides it), place-people |
| G46 | Visual storytelling | HAVE | PD 95 (a vignette or two) |

### Building the Interior

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G47 | Create the cell, named by convention | HAVE | carried and added rooms; names by the tools (PR Room names) |
| G48 | Build the shell in the claim's style, around the exterior shell copied in | CHANGED | we compare from real meshes outside and inside (PR 80) rather than copying the shell in |
| G49 | Add doors and windows | HAVE | carried shells; KR closes openings with door frames |
| G50 | Furniture by wealth and culture | HAVE | PD 103, RG |
| G51 | Clutter on the same basis, flush with its surface | HAVE | PD 103, 116 |
| G52 | Lights: many of modest strength rather than few bright | ADD | PD 142 |
| G53 | North marker | CHANGED | PR 87 |
| G54 | Path grid | CHANGED | PST 75 |
| G55 | Cell settings: lighting, sunlight, fog, water, illegal-to-sleep | CHANGED | PR 96 |
| G56 | Markers for people and creatures; leave people to the people-maker | HAVE | place-people and place-routines own people; place-story owns quest spots |
| G57 | The outside door is linked later by a merger | NO | our build pairs doors (PR Carried rooms) |

### Finishing the Claim

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G58 | Do not go overboard with references | CHANGED | PR 112 (How much: under about 1,000, Skyrim's p90 991); IC `over_refs` |
| G59 | Load it in game and walk it; move what blocks | CHANGED | `playwalk --rooms` and `walk door <thing>` (PD 151, PST 75); the game itself is the owner's check |
| G60 | In game shows errors the editor hides | HAVE | the owner's in-game check (PLAN section 2) |
| G61 | Clean the file | HAVE | build |
| G62 | Run the standards validator; not every warning must be fixed | HAVE | `draft check`, the build's seventeen checks, accepted findings (PC 84) |
| G63 | Upload; set progress, put up for review, comment, tell the team | HAVE | lane return, the lead lands it (place-system, Where place work is done) |
| G64 | A reviewer fixes and documents; read the changes to learn | HAVE | skill-fixes and place-lessons (the owner's edits taught to the skills) |
| G65 | A substantial fault goes back to the maker | HAVE | shortfalls go back to the same agent (CLAUDE.md) |

### General Guidelines: CSSE Features

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G66 | Alt places a thing snapped to the surface | HAVE | `look place --within` (PD 118) |
| G67 | Choose the plane a thing snaps to | HAVE | `--within <what it rests on>` |
| G68 | Align, randomise or reset several things' position, turn and scale | CHANGED | we turn by hand, never by random (Skyrim's turns measured, interior-dressing.md B5); IC `rows` catches arithmetic |

### NO Cookie Cutting

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G69 | Never copy an interior or part of one | CHANGED | our rooms are carried sources by decision 0041; what we never copy is a furnishing between our rooms: PD 164, `interiors alike` |
| G70 | Look at others for which items to use; drag single objects | HAVE | PD 164 (single pieces, never a set) |
| G71 | Most Bethesda interiors would fail review: do not copy them | CHANGED | we measure Bethesda (rule 0034) but judge the result by the look list (PL 104) |

### Naming

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G72 | Name cells by the project's scheme for reviewers and mergers | HAVE | the tools name rooms (PR Room names) |
| G73 | Scheme: project, exterior claim, type, number | NO | their ids |
| G74 | City scheme: project, city, number, description | NO | their ids |
| G75 | Several cells: a description each | HAVE | each space its own id and name |
| G76 | Renamed after people are added | HAVE | `draft names` after any change to who lives where |

### Cobbling

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G77 | Never use assets in vastly unintended ways (chairs as a shelf, rocks as a stair) | ADD | PD 164; KR 48 |
| G78 | Where a piece is lacking, ask for the asset instead | CHANGED | we make no art: take another held piece or name the gap to the lead (PD 164, KR 48) |

### Mixing Styles

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G79 | Two styles (Dunmer, Imperial) are never mixed, as Bethesda did not | HAVE | PD 103; KR 51 |
| G80 | Tell them apart by id | CHANGED | `swap.culture` and the piece index tell our cultures apart |
| G81 | Rich, middle, poor furniture never mixed | HAVE | PD 103 |
| G82 | Darker wood is richer; id says the band | CHANGED | our band comes from the household (place-people W1-W5), the pieces from RG |
| G83 | Each province's own assets not mixed across provinces | HAVE | RG never-list; decision 0006 (nothing Nordic) |
| G84 | Containers especially from the right province | HAVE | swap ranking keeps culture (place-adapt) |
| G85 | Exceptions: borders, traders, diplomats, given in the brief | HAVE | PD 103 (the household's reason) |

### Fitting the Exterior

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G86 | The interior fits its exterior shell; no star inside a square | ADD | PR 80 |
| G87 | Compare the shell's size and shape | ADD | PR 80 (from real meshes) |
| G88 | Look at the real exterior: a cliff gives room, a basement more | ADD | PR 80 |
| G89 | A cave into a hill: lay the interior over the exterior to compare | ADD | PR 80; KR 54 |
| G90 | Check the north marker while doing it | ADD | PR 87 |
| G91 | Do it early: after the shell, before clutter | ADD | PR 78 ("judged early"); PD 87 |
| G92 | Exceptions by tileset | HAVE | KR sections by kind |
| G93 | Interior tiles larger than exterior: a little larger inside is fine | ADD | PR 80 |

### Grid Snap

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G94 | Grid snap is essential when building from scratch | HAVE | KR Lay the pieces (on the kit's grid) |
| G95 | Set grid and angle snap | CHANGED | headings 0/90/180/270 (KR 33), positions from `kit.placed_at` |
| G96 | Typical grid 64 or 32; finer only when the set needs it | CHANGED | measured per kit (KR Measure: Imperial 128, Ayleid 512 with 16 fine step); KR 45 ("never finer") |
| G97 | Odd grid values make later edits hard | HAVE | KR 45 |
| G98 | A shell piece nudged off grid goes back with what stands on it | ADD | KR 45; IC `off_grid` |

### Floaters and Bleeders

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G99 | A floater hangs in the air unsupported | HAVE | IC `floaters`, `probe --all` |
| G100 | A bleeder cuts into another item | HAVE | IC `bleeders` (mesh depth, 8 units) |
| G101 | Strict: things rest flat on each other | HAVE | PD 118 |
| G102 | Exceptions: sacks and clothing bleed | HAVE | IC soft list; PD 126 |
| G103 | Read the selection box's lines: dashed is resting, solid floats, missing bleeds | CHANGED | our probe measures contact from geometry; the eye check close on two sides (PD 118) |
| G104 | A selection box that misfits the mesh: trust the eye | HAVE | geometry, not bounding boxes (memory; shape.py) |

### Reference Count

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G105 | Hard cap 999 references a cell | CHANGED | Skyrim has no such cap; Skyrim's own p90 is 991: PR 112, IC `over_refs` |
| G106 | A limit, not a target; split a cell above it | ADD | PR 112 |
| G107 | No target count; judge by how it looks | HAVE | PD 164 |

### Unique and Quest Items

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G108 | No unique or quest items in an interior unless made for it | ADD | PS 185; the split takes source uniques out (PS section 2) |
| G109 | Tell a unique by its id or its count of uses | HAVE | `stock classify` reads record data (PS section 2) |
| G110 | New items are fine, with the project's prefix | ADD | PS 185 (named for the place, with its reason) |

### Scaling Items

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G111 | Never scale what a player can pick up | ADD | PD 134; IC `scaled` (Skyrim also resets a dropped item to 1; Bethesda itself scaled 6%, almost all food, which we do not copy) |
| G112 | Statics and containers within reason | ADD | PD 134 |
| G113 | Crates, barrels, vases, chests: never | ADD | PD 134; IC `scaled` |
| G114 | Furniture: 0.9 at least | ADD | PD 134; IC |
| G115 | Baskets and urns: 0.9 to 1.1 | ADD | PD 134; IC |
| G116 | Tomb ash urns on altars 0.5 | NO | a Dunmer tomb convention; our tombs' urns stand at their source's scale |
| G117 | Sacks: 0.75 at least; small sacks exist | ADD | PD 134; IC |
| G118 | Flora freely | ADD | PD 134 |

### Northmarker

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G119 | A static that orients the map; just outside the main door | CHANGED | Skyrim's NorthMarker does the same (29 of 63 vanilla rooms have one): PR 87, IC `north_marker` |
| G120 | Its turn from the two doors' turns by a formula | CHANGED | PR 87: turned so the map's north is the world's; the build carries a source's own |
| G121 | Some doors break the formula by 90 | NO | Morrowind door meshes |
| G122 | Always check from above against the outside door | ADD | PR 87 (walking in, the player faces the way the outside door faced) |

### Interior Cell Settings: Lighting

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G123 | Set ambient, sunlight and fog; copy a similar interior | CHANGED | the lighting template of a source room of the same kind (PR 100) |
| G124 | Sunlight low, 10 to 25 | CHANGED | directional light low: Skyrim median 80 of 255 (PR 100) |
| G125 | Ambient 40 to 100 settled, 30 to 60 dungeons | CHANGED | the template carries it (Skyrim's summed ambient median 141, p10 93, p90 224): PR 100 |
| G126 | Never one grey ambient | CHANGED | Skyrim does use grey ambient (30 of 55) with coloured directional ambient; ours: never one colour for ambient and fog alike (PR 100) |
| G127 | Ambient neutral; strong colour from the lights | ADD | PD 142; PR 100 |
| G128 | Settled rooms warm, to go with fires and candles | ADD | PD 142 |
| G129 | Dungeons colder | ADD | PD 142 (a ruin or cave lit sparingly) |
| G130 | Windows let in more white; underground lower, red for fire-lit cellars | CHANGED | the template of a room of that kind (PR 100) |
| G131 | Fog never one grey, a little brighter than ambient, not the same | CHANGED | PR 100 |
| G132 | Fog useful even in small rooms | CHANGED | carried with the template |
| G133 | Underwater rooms: fog density down | CHANGED | KR 85 flooded room keeps its source's water and fog |
| G134 | Never fog 0 (infinite fog) | NO | a Morrowind engine quirk |
| G135 | Light sources do the work; settings complement | ADD | PD 142; PR 100 |
| G136 | Lantern radius 128-256, candles 64-77, lamps 77-177; every object lit by one | CHANGED | Skyrim's radii come with each light (light_pairs.json); every furniture piece lit by one: PD 142, PL 104 line 6 |
| G137 | At most 8 lights on an object, aim for 6 | CHANGED | measured: never more than 4 shadow-casting or 6 lights reach one spot in Skyrim: PD 142; IC `lights` |
| G138 | Dungeons go light on lights | ADD | PD 142 |
| G139 | Calibrate the monitor; check with default gamma | NO | light in game is the owner's call; we judge in the night view (PR 100) |

### Interior Cell Settings: "Illegal To Sleep Here" and Water Level

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G140 | "Illegal to sleep here" where privately owned | HAVE | the build sets a home or shop private and owned (PR 43, 107; Write.cs `public`) |
| G141 | Water level set in cell settings | ADD | PR 110 |

### Greenlight

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G142 | A green cast on things too near a light; move them | CHANGED | Morrowind's bug does not exist in Skyrim; its kin is a thing pressed to a flame reading as burning: PD 142 (a hand's breadth off), PL 104 line 6 |

### Difficulty

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| G143 | Tier 1: small or simple | NO | claim grading for volunteers; our place lanes are one agent per place, without a length limit |
| G144 | Tier 2: medium, minor refits, small rich rooms, ransacked wrecks | NO | as above |
| G145 | Tier 3: large, major refits, most wrecks, medium rich rooms | NO | as above |
| G146 | Tier 4: mega dungeons, capitals | NO | as above; a great room is split into cells (PR 112) |

## Asset-Specific Rules (in the Interior Guidelines)

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| A1 | Tableware shows culture and wealth | ADD | RG; PD 103 |
| A2 | Morrowind's ladder: permission, very rich, upper, middle, lower | CHANGED | translated to our eighteen cultures by band W1-W5 (RG) |
| A3 | A lower-class home may hold a piece or two better | ADD | PD 103; RG |
| A4 | Cyrodiil's ladder; the common Imperial set used across the province | CHANGED | RG: Imperial-touched towns (Gideon, Archon, Soulrest) |
| A5 | Skyrim's ladder | NO | Nordic pieces are not ours (decision 0006); RG never-list |
| A6 | High Rock's ladder | NO | not a culture of ours |
| A7 | Hammerfell's ladder | NO | not a culture of ours |
| A8 | Padomaic islands' ladders | NO | not cultures of ours |
| A9 | Sacks bleed into what they rest on; pillows too | HAVE | PD 126; IC soft list |
| A10 | Cushions never bleed nor take bleeding, but from sacks and pillows | ADD | PD 126 |
| A11 | Never sink a sack's sewn seam | HAVE | PD 126 |
| A12 | Clothing may bleed into what it lies on | HAVE | PD 126 |
| A13 | Clothing's untextured underside never shows | HAVE | PD 126 (look from below eye height) |
| A14 | A mesh patch fixing it cannot be assumed | HAVE | we judge the mesh as shipped |
| A15 | Rugs may sink into the floor; fringed ones until the fringe barely floats | ADD | PD 126 |
| A16 | Nothing on a rug sinks into it | HAVE | PD 126 |
| A17 | A piece part on a rug is tilted to rest on both | CHANGED | PD 126: wholly on or wholly off; IC `straddles` |
| A18 | Easier: furniture wholly on or off | ADD | PD 126; IC `straddles` |
| A19 | One tapestry design a room, or two alternating; manors more | ADD | PD 111; IC `hangings` |
| A20 | Hlaalu tapestries centred on the wall piece, pole into the plaster, ropes clear of the ceiling | CHANGED | PD 111 (centred on its wall section, pole and cords clear of beams and ceiling) |
| A21 | Pointy bowls: set flat by their box, sink the same depth throughout, no surface showing through | CHANGED | PD 126 (round-bottomed bowls and pots) |
| A22 | Food mostly native; it travels badly | ADD | PS 170 |
| A23 | Drink travels further, but few drinks are known everywhere | ADD | PS 170 |
| A24 | Too many foreign goods make the world small | ADD | PS 170 |
| A25 | Food and drink carry wealth (a labourer's drink, a noble's drink) | ADD | PS 170 |
| A26 | Use region food guides and food lists | HAVE | the region's goods and the trade kits' food (PS section 4) |
| A27 | Books: use the books guide for content and fit | CHANGED | PS 177 (chosen for its owner); the books guide is listed for the owner |
| A28 | Not every book fits every room | ADD | PS 177 |
| A29 | The overused history of the Empire only with a reason | ADD | PS 177 |
| A30 | Not every book of a theme in one place | ADD | PS 177 |
| A31 | A home: one to three common books | HAVE | PD 103 (before), now PS 177; IC `books` |
| A32 | No complete series outside bookshops and libraries | HAVE | PS 177 |
| A33 | Libraries and booksellers many books, but never copy-pasted to fill | ADD | PS 177; IC `books` (two copies) |
| A34 | Copies allowed for a widely kept work at its home, placed differently | ADD | PS 177 |
| A35 | Books never aligned on shelves: tilted, at depths, bookends, stacked | HAVE | PD 111 |
| A36 | Skill books: most rooms none, a few one | ADD | PS 177 |
| A37 | A skill book never also in a nearby place | ADD | PS 177 |
| A38 | A skill book's owner has the skill | ADD | PS 177 |
| A39 | Poison bloom plants need a hidden caster activator | NO | a Tamriel Rebuilt asset's script; we hold no such plant |
| A40 | Poison bloom dressing: mist, green light, glow bugs | NO | as above |

## Tileset-Specific Rules (in the Interior Guidelines)

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| T1 | Stick to each tileset's conventions | HAVE | KR (one kit, its own rules by kind) |
| T2 | Caves: surfaces are solid rock but mud, sand and snow | ADD | KR 60 |
| T3 | Loose things never bleed into rock; beams, ramps, platforms do | ADD | KR 60 |
| T4 | Boards into stone barely; stone stays solid | ADD | KR 60 |
| T5 | Cavern ramps and docks are not level: tilt what stands on them | ADD | KR 60 |
| T6 | Non-cave rooms may have cave parts, set in the brief | HAVE | KR 51 (a second kit where the story joins two) |
| T7 | Doorless cave mouths use the black door load pieces | ADD | KR 67 |
| T8 | Rocks add detail; the wall stays visible; vanilla density | ADD | KR 64 |
| T9 | Ceiling rocks turned over so they do not block the map | NO | Morrowind's map draws top faces; Skyrim's local map is drawn with the room's roof cut |
| T10 | No exterior rocks in caves | ADD | KR 64 |
| T11 | Mines use a chamber room for the dig | ADD | KR 69 |
| T12 | Cave size from the brief; judgement over pointers | HAVE | the place record and its promises |
| T13 | Small: 1-4 rooms between halls, one cell | ADD | KR 69 |
| T14 | Medium: 3-7, one cell unless water splits it | ADD | KR 69 |
| T15 | Large: 6+, one or two cells | ADD | KR 69 |
| T16 | Huge and massive: several cells | ADD | KR 69 |
| T17 | Between sizes: lean as works | HAVE | judgement by eye |
| T18 | Ice caves: their newer set, old set for rocks and icicles | NO | no ice caves in Black Marsh |
| T19 | Ice cave lights | NO | as above |
| T20 | Ancestral tombs descend from a stair at the entry | ADD | KR 75 |
| T21 | Tombs work downward | ADD | KR 75 |
| T22 | Few shrines, of St. Veloth or the Tribunal | NO | Dunmer faith; our tombs keep their source's |
| T23 | Ash urns on altars at 0.5 | CHANGED | KR 77 (urns on altars; scale as the source) |
| T24 | Haunted sound in rooms | ADD | KR 79 |
| T25 | Ash pits with mist and whispers | NO | Dunmer ash pits |
| T26 | Banners not tapestries; no rugs | ADD | KR 77 |
| T27 | No bookshelves, crates, barrels, planters in a standard tomb | ADD | KR 77 |
| T28 | Skulls on spears on the rim of ash pits | NO | Dunmer convention |
| T29 | The Ashlander burial piece reserved | NO | Morrowind asset |
| T30 | Large and medium tombs end in a large tomb room | ADD | KR 75 |
| T31 | Hlaalu, Redoran, Indoril buildings: see their articles | NO | Dunmer house styles; pages listed for the owner |
| T32 | Imperial houses are small outside: enlarge inside by set sizes | CHANGED | PR 80 (a little larger inside, as Skyrim's) |
| T33 | Tall houses 3 by 3; overhang 3 by 4 top | NO | Morrowind meshes |
| T34 | Common buildings scaled 1.25 and 2 by 3 / 2 by 4 | NO | Morrowind meshes |
| T35 | Building 02 standardised at 2 by 3 | NO | Morrowind meshes |
| T36 | Building 03 at 2 by 3 with stackable stairs | NO | Morrowind meshes |
| T37 | Tavern 4 by 4 with a notch for the door | NO | Morrowind meshes |
| T38 | Chimer strongholds, Daedric ruins, Velothi towers: see their articles | NO | pages listed for the owner |
| T39 | Temples keep their standard sacred layouts | CHANGED | a carried temple keeps its source layout (PR Each household, the shell stays as carried) |
| T40 | Three-floor temple: shrine top, priests and service ground, tomb below | NO | Tribunal temple layout |
| T41 | Two-floor temple: ash pit top, priests below | NO | as above |
| T42 | Ships: bulk goods on shelves, not loose on the deck | ADD | KR 87 |
| T43 | Shelves align with the hull's posts | ADD | KR 87 |
| T44 | Galleons have a bilge pump and a galley; anchor optional | CHANGED | a ship's fittings are its source's; added fittings are its own (place-adapt) |
| T45 | Ship cells have no water | ADD | PR 110 (a room with no water has none) |
| T46 | Boat creak sound in the hold | ADD | KR 87 |
| T47 | Wrecks: no tapestries or rugs | ADD | KR 83 |
| T48 | Only scripted floaters float underwater | ADD | KR 83 |
| T49 | Wreck shelves not tidy | ADD | KR 83 |
| T50 | Use a ship's wrecked variant where it exists | HAVE | swap like for like (place-adapt) |
| T51 | Back up before tilting; tilt last; playtest | ADD | KR 89 (a scratch session is the backup; tilt last; walk it) |
| T52 | Grotto water at the same height to the door as outside | ADD | KR 85; PR 110 |
| T53 | Grottos from prefab rooms, not halls | NO | Morrowind's grotto set |
| T54 | Cave plants: one breaks the surface, one may be under | ADD | KR 85 |
| T55 | Dreugh sacs only in citadels or hatcheries | NO | Morrowind creature |
| T56 | Karv pods above water near land dreugh | NO | as above |
| T57 | Skyrender hives: playtest flying creatures' paths | CHANGED | a room's mesh for what hunts the player (PST 75) |
| T58 | Hive assets and bones; limited repetition | NO | Tamriel Rebuilt creature set |
| T59 | Some enlargement inside is fine if the layout matches outside | HAVE | PR 80 |
| T60 | Honey meat with red light; bones in the empty ones | NO | creature set |
| T61 | Shacks: the flattened shack pieces | NO | Morrowind set |
| T62 | Shacks: no tapestries | ADD | PD 111 (hangings belong to richer rooms) via RG soft goods |
| T63 | Shacks sleep on hammocks or bedrolls; over water hammocks only | HAVE | PD 103 |
| T64 | Shacks over water creak | ADD | KR 87 (sound of a ship at sea; the stilt hut over water carries its source's sound) |
| T65 | Shacks use the Dunmer exterior set | NO | Morrowind set |
| T66 | Rihad, Redguard Reach, Redguard crypts: see their articles | NO | pages listed for the owner |
| T67 | Markarth side lighting baseline: ambient 90/72/64, sun 20, fog 30/48/55 | CHANGED | a regional baseline becomes the template of the source rooms of that kind (PR 100) |
| T68 | Nord barrows use their sets | NO | Nordic (decision 0006) |

## Path Grids, Cleaning, Refits and Redos, Other Resources (in the Interior Guidelines)

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| P1 | Every interior has a path grid | CHANGED | every room has a navmesh: PST 75 |
| P2 | Path Grids Explained gives the method | NO | page refused; listed for the owner |
| C1 | Changes you did not mean are dirt; clean before submitting | HAVE | the build writes only plan records; commits by path |
| C2 | Clean with the mod editor: keep only your records | NO | their tool |
| C3 | Clean with the editor's ignore list | NO | their tool |
| R1 | A minor refit: tweaks, brought up to standard | HAVE | place-change: a place changed narrowly |
| R2 | A major refit: keep clutter, people, use, layout | HAVE | place-change; never a whole redraft for a small change (CLAUDE.md) |
| R3 | A redo: a new cell, the old held aside | HAVE | a whole redraft only when a narrow change cannot be correct, said once (CLAUDE.md) |
| R4 | Name quests in the room in the brief | HAVE | promise list and quest spots (place-plan, place-story) |
| R5 | Track redone cells | NO | their tracker |
| R6 | Define the scope exactly: refit or redo, which cells | HAVE | lane briefs (place-system, how the lead briefs) |
| R7 | Name the new and replaced cells | HAVE | space ids |
| R8 | Work on the latest files | HAVE | level the tree with main (CLAUDE.md) |
| R9 | Leave unique project objects unchanged; list changes and consult | HAVE | PS 224 (a quest's thing never moved); place-story |
| R10 | Run the validator in extended mode | HAVE | the build's checks |
| R11 | A scaled master item must be replaced, not rescaled | NO | their master-file inheritance |
| R12 | A bugfix checks the redo tracker | NO | their tracker |
| R13 | Reviewers check bugfixes; quest review where people are | HAVE | quest and placement checks (quest-build) |
| R14 | Quest reviewers compare unique objects, quests, dialogue | HAVE | quest-build reads built quests back |
| R15 | Mergers never ignore errors | HAVE | `make check` red is fixed, never ignored |
| R16 | Delete or hold the old cell before merging a redo | NO | their merging |
| O1 | A visual index of vanilla assets | HAVE | our piece index and `look find` |

## Item Placement Tutorial

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| I1 | Rest a thing flat on an uneven surface by turning it | HAVE | PD 118 |
| I2 | The showcase uses rough furniture to test placement | CHANGED | the scratch proof seats on rough King of the Murkmire furniture |
| I3 | Auto-align does most; manual for the rest | HAVE | PD 118 |
| I4 | Small camera speeds for fine work | CHANGED | `at --eye` close-ups at chosen distances (PD 118) |
| I5 | Seat the table first, or redo what is on it | ADD | PD 92 (large pieces settled before anything goes on them) |
| I6 | Choose the spot: one face of the surface | ADD | PD 118 |
| I7 | See the faces in wireframe | CHANGED | `at <surface> --top` and `--mesh` (place-look views) |
| I8 | Drop, then read where it floats and where it cuts | HAVE | `probe` (PD 118) |
| I9 | Tilt the floating side down by small steps | ADD | PD 118 (a degree, then a tenth) |
| I10 | Edit the rotation numbers rather than drag | HAVE | `tilt`/`roll` take degrees |
| I11 | Never press Save on a placed object: it dirties the base | NO | editor pitfall; our hands write only refs |
| I12 | Raise and drop again whenever it floats | ADD | PD 118 (`sink` to contact) |
| I13 | Narrow down between two turns by tenths | ADD | PD 118 |
| I14 | Check the real mesh from very close: its edge meets the surface's edge | ADD | PD 118; PL 104 line 4 |
| I15 | Check from every side | ADD | PD 118 (two sides at least); PL 104 line 4 |
| I16 | Turn about the vertical last, freely; irregular things need it first; practise | ADD | PD 118 |

## Interior Modding Tutorial

| # | Rule | Verdict | Where / why |
|---|---|---|---|
| M1 | Name the new cell by convention | HAVE | PR Room names |
| M2 | New cell lighting is wrong: take a similar room's and adjust for mood | CHANGED | PR 100 (template of a room of the same kind) |
| M3 | Think of the region outside when lighting | ADD | PR 100 ("a room of the same kind and light") |
| M4 | A little lighting change goes a long way | HAVE | we keep the source's (PR 100) |
| M5 | Tick illegal-to-sleep for a building; nobody minds in a cave | HAVE | PR 107 (homes private, a cave nobody's) |
| M6 | Pick the shell from the style's pieces | HAVE | KR Choose the kit |
| M7 | Grid and angle snap on | HAVE | KR 33, 45 |
| M8 | Check the exterior shell and note the door's turn | ADD | PR 80, 87 |
| M9 | North marker from the two doors; check it from above | CHANGED | PR 87 |
| M10 | Place the exterior shell in and fit to it; a little larger inside | ADD | PR 80 |
| M11 | Look at recent good interiors of the same shell, not vanilla | CHANGED | compare a comparable source room (PD 164) |
| M12 | Some sets have special ceilings | HAVE | `probe --all` finds openings onto the void |
| M13 | Doors rest properly in their jambs | ADD | PR 91 |
| M14 | Decide the household first | HAVE | PD 95 |
| M15 | Large furniture first to set the layout | HAVE | PD 95 |
| M16 | Clothing in closets and chests tells who lives there | ADD | PD 95 |
| M17 | A double bed for parents, a floor mat for the grown child | ADD | PD 95 |
| M18 | Small things on rough surfaces turned to the surface, often by a degree | HAVE | PD 118 |
| M19 | Give the people personality through things (a drunk in debt) | ADD | PD 95 (a drinker's jugs and his tally of debts) |
| M20 | Look over the finished room in game: lights, the way through | CHANGED | `--own-light`, `playwalk --rooms`; the game is the owner's |
| M21 | Remove what is too much (three bottles on a poor shelf); hide map parts with black squares | CHANGED | PL 104 line 3 (enough and no more); map hiding does not transfer (Skyrim's map has no such need) |

## Scratch proof (2026-11-29)

Done in a scratch look session of Helstrom (`LOOK_OUT` in a scratch folder), never committed to the place. The
recipe was followed by hand in two rooms and each was judged against the guide's own review list (fits its building,
no floaters or bleeders, things flush with their surfaces, one style and band, enough clutter and no more, lit with
nothing pressed to a light, walkable).

**Poles-Upriver's House** (a carried Black Marsh & Valenwood root house, a Root-Folk household). Before: the eye view
from the door showed only the entry passage's rock and the ivy hung at the door (a fault of `look`, fixed: the eye
stands a step in, inside the furnished room); the plan showed fourteen floor pelts marked "buried" (a fault of
`probe`, which read "Floor" in `PeltFloor02` as a building's floor, fixed). The new checks found, in the source's own
pieces: six beds standing half on the great round rug (straddles 0.27 to 0.75), five books in a home (a Daedric
artifact's book and a book on Skyrim's hagravens among them), nine lights reaching the hearth (four casting shadows,
past Skyrim's six to a spot), and three floor pelts half under a bench and two workbenches. By hand: the rug drawn
in from scale 5 to 2.6 with the new `look scale` hand (the beds now stand wholly off it), the two books that fit no
one in a fishing household deleted, two duplicate fire lights of the hearth and one of its four large fire lights
deleted, the three pelts under furniture deleted. After: `interiors helstrom check --space 01ArgonianHouseinside
--session --all` reads 0 straddles, 0 books, 0 lights, 0 floaters; by eye, the beds ring a smaller rug in a clear
middle, the shelf holds a cookbook, a soldier's history and a thief's tale on it, the hearth reads lit. Judged: passes
the look list (PL 104) but for line 6, the light, which the studio cannot show truly (`--own-light` draws only the
hearth; the owner judges light in the game). Captures: before
`181455114-0001-overview-01ArgonianHouseinside.png`, the rug before and after `181904729-0002-scale-before-after.png`,
the shelf before and after `180805172-0010-delete-before-after.png`, after `182236190-0004-overview-01ArgonianHouseinside.png`
(scratch, deleted with the lane's scratch; retake with the same verbs).

**Helstrom Xanmeer** (a carried King of the Murkmire Ayleid ruin chamber, a kit room). Before: `probe --all` found 21
faults, all the tool's: eleven kit floor and wall pieces "buried" in the floor they are, and nine portcullis arches
with "unsupported ends" (the arch uses a bridge mesh; its ends sit on the walls). Fixed in `room.held_by_shell`:
after, 0. The new checks on the source's own pieces find no scale, rug, book, hanging, light or grid fault; its 47
bleeders are statues set into their niches and snake busts set into their plinths, which by eye read as carvings set
in stone, as the guide allows large structural pieces in rock (KR 60), and are the source's own arrangement. Judged:
the ruin passes the look list as carried: lit sparingly, scrolls on its shelves at varied turns, no domestic goods.

**Tool faults found and fixed by the proof** (each with a test): the room eye view (`verbs.first_step_in`,
`STEP_IN`), floor covers never building floors (`geom.is_part`), kit floors and shell-held arch ends in a room
(`room.held_by_shell`), things resting on a shelf's middle board no bleeders (`interiors._support`), and the new
hand `look scale`, refused for what the furnishing rule forbids (`verbs.scale_allowed`).
