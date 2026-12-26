# Fort Thornmoth: state

**What it is.** The Archwardens' toll fort on the road to Thorn, built by the city kit as a kit of its own and taken in from
`build/fort-thornmoth` at 53dcf1d5 (namespace `thornmoth`, keys 0F6000 on; staged by `kit_stage` from the kit's own draft).

**Done.** The outside (209 pieces, 548 plants on our ground, fires, night windows, 14 occlusion planes, street squares) and its ground;
four rooms (barracks, bond house, arms store, captain's house with the room over the east gate), each with its lit hearth, their nine
doors paired, about 460 things placed from the builder's lists with goods on solid shelves; five outdoor spaces (yard, toll, west gate,
wall walk, jetty) dressed from `outdoors.json` by one run of `furnish --part streets`, each at or over Skyrim's figure for its kind; beds
for all ten people; the gaol (sentence in the dry cell, three gates hung shut under Adept locks); the lent bed; the locked store with
the taken moon sugar; the workbench and the grindstone in the smith's shelter.

**Its ground.** The fort holds cells 46,40 to 50,43. Its paving is said in `kit_land.OF_KIT`; no land stands over it.

The kit's ground is cut on the world's finished land, road beds in it, so the
court is flat; the toll road's open end at 200448,167296 meets the land (`kit_ends`, three rows of Thorn's cells with it).

**Its people.** Ten, each with a day of their own; both gates and the jetty have somebody at every hour. The captain dines in Thorn
from seven until ten and waits by the palace door there, since a person's day cannot enter another place's room.

**Decisions.**
- A day of the week is not used for the captain's dinners: `People.cs` does not write one, and teaching it would build every place again.
- The guest's bed has no owner: nothing in the game yet earns the captain's trust, so an owner would shut it for good.
- One fern in a joint of the paving was asked too big for any held plant and is planted smaller (plant 872).
- Heshka sleeps in the barracks, where the kit made her bed.
- The setts of the west road end above the world's road from Tsonac; a painted mud track (steepest 35 degrees, nothing standing in it) joins the two.
- The Archwardens' banner hangs either side of the west gate and behind the captain's desk; the kit's plain pennants stay.
- The held weapon rack (Valenwood) comes with a green glass axe on it, so it stands nowhere here.
- Raw fish is laid at the jetty and in the stores, never on a table where people eat.

- The bond house's loft has the narrow hearth: the wide one shut the way round the stair head.
- The captain's map case and scroll rack gave way to the shield stands the builder drew for his lessons.
- The jail's two evidence chests stand in the guard's half on open floor, where their lids open.

**Left at 90.** The ends of some rails meet the arch stones; one rope lashing on a stair post reads flat; fine slits in the gatehouse
masonry; flames drawn as hard teardrops. Settled by one seeded cold read of three rooms and three spaces, 26 December: its plain
faults are out (plants at the jetty stair and under the quay, flowers through the carters' bench, papers on a rail).

**Checks (26 December).** Whole draft check ok; 27 of 27 built checks at 07:47Z, before the last change (the wall walk's
stems and crate): on that one the draft check and the walk's mesh (one part, joined to the yard) are checked, the 27 are owed at the next build. `reach` from the west road to the gate: yes. Our own walked check
found the west road and the five root pieces without collision: given it by `walked --write` (a new export of the kit takes it away again:
run it after every intake), and the four towers' rooms on the wall walk solid half a metre behind their drawn walls: cured in the kit.
Both are proven by the built files. The root pieces' stems, solid now, left 0.4 m of the 1.2 m wall walk: set out over the parapet in the
kit, and a crate and a barrel taken off the walk; at least 0.8 m is free all round. Left, measured: two pockets under the north shore's rock (88 and 126 units high, no
body fits), 0.38 m2 of the north-west crag solid 29 units over its drawn face, the west wall's foot (70 degrees, half in the ground).
