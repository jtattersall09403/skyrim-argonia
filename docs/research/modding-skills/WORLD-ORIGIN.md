# Where our world sits on the game's map, and why it may matter (for the owner's call)

**The limit.** Skyrim measures every place in a worldspace from one point, the worldspace's origin. A worldspace is
cut into cells of 4,096 units (about 58 metres) a side. The team building Beyond Skyrim found two faults when play
happens more than 64 cells from the origin. They wrote these up in "A Technical History of Beyond Skyrim"
(wiki.beyondskyrim.org), and three notes in another modding toolkit (14manj01/creationkit-mcp: `AGENTS.md:86-87`,
`docs/claude/PROJECT_WHITEPAPER.md:552`, `research/handoffs/CONTINENT_ROADMAP.md:119-124`) repeat their account:

1. **Beyond 64 cells east or west of the origin**, people, creatures and ridden horses sink into the ground and pop
   back out of it. Cells further north or south are not affected by this one. A setting in the game's ini file is
   reported to cure it (`bUseCharacterRB=0`). That report comes from a forum post we could not read whole, so it is
   not confirmed.
2. **Beyond 64 cells in any direction, while the player faces away from the origin**, the player's actions stop
   working: picking plants, opening doors, searching bodies, blows landing. No cure is known. This fault is why
   Beyond Skyrim gave up a single worldspace for the whole of Tamriel and split it into several.

In the Beyond Skyrim team's words (https://wiki.beyondskyrim.org/wiki/A_Technical_History_of_Beyond_Skyrim): beyond
the limit on the east-west axis, people and horses "sink into and pop out of the ground"; with the player beyond it on
either axis and facing away from the origin, harvesting, doors and attacks stop working, and that second fault
"definitively killed the idea of a large Tamriel worldspace". Nobody has published a measurement of either fault, and
nobody knows its cause. It is not the precision of the game's numbers: at our distance a position is still stored to
about a sixteenth of a unit. What everyone else does, measured with our record reader (`auditstudy`) on the
cells that hold a walking mesh or a person, which is where a world is played:
- Bethesda's worldspaces, all 50 of them, keep play inside the limit. Skyrim's Tamriel runs from column -48 to 52 and
  row -34 to 45. Solstheim's land records reach column 127, but beyond 64 it is sea floor only, with no walking mesh
  and nobody on it.
- King of the Murkmire's Black Marsh is built exactly to the edge: land from -63 to 63 on both axes.
- Black Marsh & Valenwood splits its Black Marsh into three worldspaces, each within 36 cells of its origin.
- Nothing we hold, Bethesda's or a mod's, puts play beyond 64 cells.

**Where our world is.** Black Marsh sits where Project Tamriel's map puts it, south of Skyrim's origin. Every one of
our 38,520 cells is more than 64 cells south of the origin (rows -79 to -258). 2,818 of our land cells are also more
than 64 cells east or west (columns -100 to 82).

**What it would explain.**
- In your second walk of the new world, the bandit on the Aphon Isle coast "kept clipping in and out of" the land
  (line 22). That is the first fault, word for word. The Aphon spot is at column -69, and it is one of only three of
  our walk spots beyond 64 cells east or west.
- The creatures at the D1 spot (column -43) moved and fought normally.
- The bandits' bodies you could not search (line 25) fit the second fault. That fault applies everywhere in our
  world whenever you face south. We cannot prove it from the walk, because nobody noted which way you were facing.
- It does not explain FreeClimb (line 18). That was a key setting, found and fixed separately.

**The options.**
- **(a) Move the origin into the province**, by 6 cells east and 143 cells north. After the move, 86% of our land is
  inside 64 cells in every direction. What stays outside is the west of Blackwood (1,549 land cells), parts of the
  Tulmek Washes and Cape Percar on the edges, and the southern tip (1,183 cells), much of it coast and sea.
  - The ground does not change: every cell keeps its heights, textures and contents and only takes a new number.
  - The cost is a new tool that renumbers the whole world and moves everything we store in world units by the same
    amount: placed things, every drafted place's files, roads and travel landings, the walk spots, quest spots, the
    Atlas and the map. Then the world rebuild already planned for the end of this work, the places rebuilt, and the
    distant land (LOD) rebuilt on the play machine.
  - Roughly one day of tool work, then the rebuild time we are spending anyway.
  - Your saves made in the new world would no longer load into the right places; a new game is needed (it already is
    after this work).
- **(b) Split Black Marsh into several worldspaces** joined at their borders, as Beyond Skyrim does. This puts
  everything inside the limit, but each part needs its own map, distant land and travel between parts. Weeks of
  work.
- **(c) Leave it** and try the ini setting for the first fault only. The second fault would remain wherever you face
  south.

**Recommendation.** First the short test below, on the world already on the play machine: no rebuild is needed for
it. If the faults show as described, take option (a) in the final rebuild already planned. It fixes most of the
province at the cost of one renumbering tool. Option (b) can come later for the edges if they still misbehave.

**The test, on the world deployed today (no rebuild, no deploy; about 20 minutes).** Start the game on the
"Argonia: New World" card and load any save; do not keep the save afterwards (the test moves a Skyrim townsman,
Nazeem, into our world). Open the console with the ~ key for each line, type it, press Enter, close the console. The
two spots are both dry Blackwood land on the same row: one inside the east-west limit (column -45), one beyond it
(column -84).
- `cow ArgoniaBlackMarsh -45 -120`, then wait ten seconds.
- `prid 0001A6A4`, then `moveto player`. Nazeem appears beside you. Watch his feet for a minute: does he sink into
  the ground and pop back out?
- `cow ArgoniaBlackMarsh -84 -120`, wait ten seconds, then `prid 0001A6A4` and `moveto player` again. Watch his feet
  for a minute.
- Still at column -84: `prid 0001A6A4`, then `kill`. Turn to face north (the compass shows N ahead) and try to search
  his body. Then face south and try again. Then pick a plant or open a door, once facing north and once facing south.
- `cow ArgoniaBlackMarsh -45 -120`, bring him with `prid 0001A6A4` and `moveto player`, and search his body facing
  north, then south.
- Quit the game. In `Documents\My Games\Skyrim Special Edition\Skyrim.ini`, under `[HAVOK]`, add the line
  `bUseCharacterRB=0` (the setting is read at start, so it needs the restart). Start again, load the same save, and
  repeat the third step (column -84, watch his feet).
- Afterwards remove that line again unless it cured the sinking.

How to reply: one line per step, "fine" or "broken", and for the search and plant steps the way you were facing.
What it tells us:
- Sinking at -84 but not at -45 confirms the first fault. Sinking at both points to something else, such as our land
  or the combat mods.
- Searching, picking or opening failing at -84 only when facing south, and working at -45 or when facing north,
  confirms the second fault. Working everywhere rules it out for the bodies of your walk.
- Sinking gone with the setting means the setting cures the first fault.

**The renumbering tool for option (a), if you confirm.** It would move the origin by a whole number of cells (6
east, 143 north), so every stored position changes by exactly (24,576, 585,728) units and every cell number by
(6, 143). What it must rewrite:
- the ground's base (its origin fields in the terrain and landcover builds; the height and texture arrays untouched);
- the cell list (`cells.json` keys) and every cell-keyed output of the world build: land, navmesh, placed things,
  ecology, dressing, critters, harvest, map;
- every drafted place's files (the list `tools/places/shift.py` moves) and the owner's studio saves and edits;
- the travel network and landings, the walk and travel spots (`tools/newworld/teleports.py`), the Atlas, the census
  places' positions in the story database, and the quest spots and anchors.

It proves itself by dumping every position and cell before and after: each difference must equal the offset exactly,
and every height, texture and record other than positions must be byte-identical. LOD is made again from the moved
world. About two days to build with its tests. Then the world rebuild already planned (several hours on this
machine), the places rebuilt, and the LOD on the play machine (a few hours). It can be built while you decide.

**What I need from you.** A reply on the owner call: run the test first (recommended), go straight to moving the
origin, or leave the world where it is.

## Other ways to fit the playable area inside the limit (explored 2026-11-30, nothing built)

Measured on the province's own dry land (11,568 cells; the scenery past the border left out) and the 259 places.

- **The province nearly fits one box.** Its land is 127 cells north to south (rows -229 to -103), which fits, and
  156 east to west (columns -72 to 83), which is 28 too many. With the origin at map cell (10, -166), a shift of
  (-10, 166), 98% of the land and 250 places are inside. Outside: all of Aphon Isle in the west (109 land cells; Bramman's Watch,
  Kelp-Mouth Cave, Aphon Signal Tower, the Sallow Anne), the Grey Heron wreck in Topal Bay, and Skeith Isle east of
  column 73 (111 of its 127 land cells; Marque Landing, the Grey Tooth, Rainbreaker Keep) with the Resolute Crest
  wreck. No city, town or drafted place. The main quest goes to Skeith Isle in MN11 (the Grey Tooth, the
  Stormwidow).
- **No origin holds both isles**: an origin far enough east for Skeith (20 or more) puts Gideon and Soulrest outside.
- **Moving the isles inward as ground**: Aphon would have to come 18 cells east and Skeith 10 west; each meets other
  land after 10 and 6 cells. Not possible in a straight line without redrawing coast.
- **Two worldspaces over the mainland** (origins (-16,-173) and (24,-165)) hold everything, but the seam crosses the
  mainland and 174 places lie where the two overlap. Not needed for 2% of the land.
- **An isle as its own small worldspace**, reached by boat with a loading screen: no place moves. Aphon's only way
  in is already the ferry from Olvani.
- **As built the world has no border**: nothing stops the player walking into the scenery past the province. A
  border is one region polygon in Skyrim ("You cannot go that way").
