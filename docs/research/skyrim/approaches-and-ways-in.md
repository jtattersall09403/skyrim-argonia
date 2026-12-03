# How Bethesda designs the way into a settlement (decision 0034)

Studied on 2 and 3 December 2026 for the owner's words on #118: the ways into Helstrom "really didn't feel
intentionally designed ... nothing like the quality of Bethesda's. Do more study on that ... really properly think it
through like you're a designer." This study is the evidence for [town-approaches](../../design/town-approaches.md),
which holds the rules and the method, and for [Helstrom's design](../../design/places/helstrom-approaches.md).

It is in five parts: how it was measured; each of seven settlements told as the sequence its designer intended; what
differs between them and why; marsh and water towns in the real world; and the rules, each a design intention with its
reason. The tables come after the reasoning, as its evidence.

## How it was measured

- **Skyrim from its own records.** `python -m tools.places approach-study extract` reads Skyrim.esm, Update.esm and the
  three DLC masters (no mod) with the project's extractor. For each settlement it takes the location's cells, every
  cell within 370 m of them (placed references in 3D, the land's heights and texture layers, and the navigation mesh
  the game's people walk on), and a walled city's own world round its gate.
- **The ways are walked on the navigation mesh.** `approach-study measure` walks out from the threshold over the
  settlement's own navigation mesh for 400 m, preferring painted road and raised walkways (bridges, boardwalks,
  stairs, Solitude's arch), and keeps each way that leaves in a distinct direction, with the height of the surface
  walked (so a bridge's deck is a bridge's deck). The threshold is a walled city's door into its world, and a town's
  first building fronting each road, walking in.
- **Sight is measured through the real meshes.** Whether a thing is in sight at eye height (1.7 m) is tested through
  every piece's real triangles and the trees' crowns (`tools/places/sightfield.py`), from 300, 150, 60 and 20 m out
  and at the threshold, and the furthest point out it is first seen from.
- **What a town gives the walker** was chosen per town as a designer would (its mill, inn, bridge, graveyard,
  burned house, mine or fields, and its chimney smoke) and each was then measured for where it is first seen.
- **The approach's own life**: every person placed within 25 m of the way, 0 to 400 m out, by role (guard, carriage
  driver, stable hand, farmer, other), counted only when present in an ordinary game: not initially disabled and not
  waiting on a quest to enable it. The civil war's siege soldiers, which stand disabled round several cities, are
  left out.
- **Sound**: the music and sound of each region the way crosses (Skyrim.esm's region records), the city world's own
  music, and the sound markers within 60 m of each threshold, read from Skyrim.esm's bytes.
- **The eye-height strips** (`look --source study-<settlement> strip`) stand where the navigation mesh says a person
  stands, at 300, 150, 60 and 20 m out, at the threshold and at the first view inside, each looking 40 m on along the
  way. A walled city's inside is its own world, so it has a second sheet from its arrival point.
- **Morrowind** is not held on this machine as data; it is not cited.
- **Published sources** were read where they could be fetched (listed at the end with what each gave).
- **No one walked in game** (the owner's ruling): the strips stand in for the walk.

Outputs: `out/places/approach-study/<settlement>.json`; the strips are listed under the tables.

## Seven approaches, as their designers meant them

### Whiterun: the city on the hill, promised from the plain and given at the top

The walker on the plain sees Whiterun long before reaching it: Dragonsreach and the castle's towers stand over the
walls from 343 to 359 m out on the roads from the south and east. The goal is set at once, and the plain gives nothing
else to look at, so the eye goes back to it. Then the designer takes it away. The road climbs a hill past the farms
(their families working the fields), the stables and the carriage, which stand 165 to 197 m out; from 150 m in, the
walls and the barbican hide the castle at every station. What the walker sees instead is the city's defence: a wall,
a ramp switching back up the hill (the last straight is only 40 m on every road), a drawbridge over a ditch and a
gate. The walk teaches what Whiterun is before the gate: a farming town's market under a lord's hall, guarded because
it is rich and open. The gate is where it is because the hill puts it there: the only way up the rock is the ramp,
and the ramp ends at the barbican. Through the gate the walker is given the city at once: a brazier and doors 14 m
in, a lamp at 15 m, twelve lamps within 60 m, and the Plains District's street running up to the market, the
Gildergreen and, above it, the hall they saw from the plain.

### Riften: the city behind its wall, found by walking along it

Riften is closed. From the roads through the autumn forest the walker sees its wall and towers through the trees
and across the lake, but the Temple of Mara, the highest roof inside, is in sight from one road only, at 156 m, and
never again. The designer withholds the city: the roads arrive alongside the wall, not at it, and the walker follows
the wall to the gate, past the stables (the stable hands and the carriage driver 308 to 340 m out on the main road),
and the fish hatchery and the farm. The map marker stands at the stables, 24 m from the gate. By the gate the walker
has learned that this is a walled, inward city, and the guard at the gate then asks for a "visitor's tax": the first
speech of the city is a small extortion, and that is the city's idea told in one line. Inside, a lamp stands a metre
from the arrival, doors at 18 m, a banner at 55 m and twenty-six lamps within 60 m: the closed city is warm and busy
once entered, and its canal opens under the street as a second, lower city.

### Markarth: the city cut into the rock, its works seen above the cliff

Markarth's approach is a valley closing in. The walker sees the Dwemer towers over the cliff from 308 m out and keeps
them in sight at 300, 150, 60 and 20 m: of all the cities, Markarth alone never hides its landmark on the approach,
because the landmark is the cliff itself and the ancient works on it, and the city's idea is that it was taken, not
built. The way runs past the Salvius farm and the stables under the cliffs (the carriage 61 m from the gate, the
stable hand at 290 m) and ends at a gate cut into the rock: the threshold is a cleft. What is withheld is the city:
nothing of the houses shows until the gate. Inside, a lamp stands at the arrival, doors at 10 m, a brazier at 18 m
and a sign at 19 m, with twenty-six lamps within 60 m, and the street becomes a stair up the rock toward the keep.

### Solitude: the capital, entered from below and from the sea

Solitude is reached from below. The way the navigation mesh finds from the gate runs down past the farm and the
stables at the foot of the rock (the stable hands and the carriage driver 180 to 208 m out; the map marker at the
stables, 165 m from the gate and facing it within 15 degrees) and the docks beyond, where the East Empire Company's
ships lie. From there the city sits on its arch over the water. The designer's withholding here is height: the
road climbs the rock in a long, straight ramp (the last straight is 135 m) toward a gate high above, and the city
above the gate is hidden from the road. The walker has learned on the way up that this is a capital of trade and
empire, built above its harbour and approached by a climb. Inside, doors at 18 m, a lamp at 19 m and a banner at
52 m, then the avenue runs on toward the Blue Palace.

### Windhelm: the old city across the bridge

Windhelm is approached over a bridge. Every way the navigation mesh finds from the gate runs out over the long stone
bridge across the river (154 to 196 m of each way is raised over the land or water) and past the stables and the
carriage on the far bank (169 to 195 m out). The Palace of the Kings is seen from 313 to 345 m out on the far bank,
and from the bridge itself the city's wall fills the view: the palace is hidden at every station from 150 m in. The
bridge is the designer's threshold before the threshold: long, narrow, exposed, with the gate at its far end, so the
walker crosses into the city's power before reaching its door. By the gate the walker has learned that this is an
old, cold, defended city that keeps outsiders at a distance (the Dunmer and the Argonians live by the gate and on the
docks, outside the city's heart). Inside, a brazier at 12 m, a lamp at 20 m, doors at 24 m and sixty-one lamps
within 60 m: the densest lighting of any city, against its snow.

### Riverwood: the village on the river, met all at once

Riverwood is a village, so its designer works at a smaller scale and with what a village has. On the main road from
the south the walker sees the bridge over the White River from 340 m out, then the chimney smoke at 160 m, then the
mill and its wheel at 70 m and the Sleeping Giant inn at 35 m: the village is given in order of what a traveller
needs, the crossing, then the people, then work, then a bed. There is no wall and no gate; the threshold is where the
first house fronts the road, and the map marker stands on the main road in the middle of the village. The sound at
the threshold is the mill's wheel 27 m away and the rapids at 60 m: the village is heard before it is entered. By the
first house the walker has learned that Riverwood lives by its mill and its river.

### Morthal: the marsh town on its boardwalks

Morthal is the nearest of Skyrim's settlements to a marsh city. Its ways in are roads that end in the marsh and
boardwalks over it (110 m of one way is raised walkway); its edge is the water, not a wall. On the road from the
south the walker sees the bridge from 112 m out and the mill from 147 m, and the town's own landmark at the middle,
the bridge by the map marker, stays in sight at 60 m, 20 m and the threshold. The burned house, which the town's
story begins from, is never in sight from outside: the designer keeps it for the first view inside. The sound at the
threshold is the water: boats lapping at 26, 30 and 39 m and the mill's wheel at 47 m. By the first house the walker
has learned that Morthal is a damp, quiet, inward town on the water's edge.

## What differs between them, and what each difference is for

- **Open or closed.** Whiterun and Markarth show their landmark far out (Whiterun to 359 m, Markarth throughout);
  Riften shows its own once, briefly; Solitude hides it above the climb. An open city reads as a crossroads or a
  conquest; a closed one as a secret or a fortress. The landmark's visibility is how the designer says which.
- **Where the walker is made to wait.** Whiterun's switchback ramp, Riften's walk along the wall, Windhelm's bridge
  and Solitude's climb each lengthen the last stretch in a different way. The wait is where the walker looks at the
  city's defence or its harbour or its wall, which is what the designer wants them to learn about it.
- **The threshold's form.** A gate in a wall for the cities that fear attack; a cleft for the city taken from the
  rock; a bridge for the river city and for Morthal; a first house for the villages. The threshold is the city's
  relation to the outside world, made into a door.
- **What the outskirts hold.** Farms and stables for the cities on roads (every city's stables and carriage stand 14
  to 208 m out, on its main road); the harbour for Solitude; the mill and the river for the villages. The outskirts
  are the city's economy, shown before the city.
- **Who stands there.** A carriage driver and stable hands at every city, on its main way; a guard at Riften's gate
  (one placed within 40 m); villagers at their work in the villages. Skyrim's other guards walk patrols that start
  inside the walls, so the placed records do not show them; the first speech of a city is still its guard's, at
  the gate.
- **Music and sound.** Skyrim's walled cities play their town music inside their own world (each city world names
  MUSTownTest) and nothing changes outside the gate: the land's own music and wind play up to the door. The change
  of music is the gate. The villages have no music of their own; their threshold is marked by placed sounds instead:
  Riverwood's wheel and rapids, Falkreath's tavern at 34 m, Ivarstead's tavern and waterfalls, Morthal's boats and
  wheel.

## Marsh and water towns in the real world: what stands for wall, gate, road and landmark

- **Kampong Ayer, Brunei** (the water village, read in the sources below). It is first seen "standing in midstream"
  on a bend of the river. Its wall is the river: nothing reaches it except by water or by the walkways on stilts. Its
  gates are the covered landings of the water taxis, each a small roofed jetty with steps down to the water. Its
  roads are the walkways, plank streets on piles between the houses. Its landmark, the mosque, "overlooks Kampong
  Ayer from across the river": it is seen from the water and from the village, across the open water, not down a
  street.
- **What that means for a marsh city.** The open water is where a marsh city can be seen from afar, as the plain is
  for Whiterun: a reveal happens across water and in clearings, never down a road under canopy. The landing is the
  gate, so it is built as one: a roof or an arch, a light, a guard or a ferryman, and steps up. The walkway is the
  street, so it is lit and leads to the heart.

## The rules, as design intentions with their reasons

1. **Every way in is designed.** Bethesda gives every way into a settlement, by road, bridge, harbour or stair, a
   threshold and a reason to cross it. A way not designed is where a player's first impression is made by accident.
2. **Arrive outside, facing in.** Skyrim lands a traveller at the stables, 24 to 165 m short of the gate and facing it,
   so fast travel still gives the threshold. The first frame is the city's face.
3. **Promise, withhold, reveal.** The landmark is seen far out (240 to 386 m), lost under the walls, and given back
   inside; the exception (Markarth) is a city whose landmark is the cliff itself. Seeing the goal tells the walker
   where they are going; losing it gives the walk tension; the reveal is the reward.
4. **The road is made to the threshold.** Painted road, a bridge, a ramp or a stair runs unbroken to every gate.
5. **The outskirts announce the town.** The stables, the carriage, the farms, the mill and the harbour stand on the
   main way 14 to 340 m out: the town's economy shown before the town.
6. **The threshold is a pause, with someone at it.** A gate, a cleft, a bridge or a first house narrows the way and
   has a guard, a carriage driver or a villager at it.
7. **The first view inside is composed.** A lamp or brazier within 1 to 19 m, doors within 10 to 24 m, a sign or
   banner within 19 to 55 m, a street running to something worth walking to.
8. **Light marks the way.** 12 to 61 lamps within 60 m of a city's gate.
9. **Sound marks the threshold.** The city's music begins at its gate, not before; a village's threshold has its own
   placed sound (a mill wheel, a tavern, water).
10. **Water is a road and the landing is a gate.** Where a place is reached by water, its landing is designed as a
    threshold and its landmark is seen across the water.

## The tables (the evidence)

### Walled cities (threshold: the gate)

| City | Ways walked (raised metres on each) | Fast-travel arrival to gate | Carriage to gate | Landmark | Landmark in sight at 300 / 150 / 60 / 20 m / gate | First seen (m out) | Inside: first lamp, door, sign or banner | Lamps within 60 m |
|---|---|---|---|---|---|---|---|---|
| Whiterun | 4 (35 to 112) | 49 m, facing within 17 degrees | 75 m | a castle tower | Y / . / . / . / . on two roads; never on two | 343 to 359 | brazier 14, door 14, lamp 15 | 12 |
| Riften | 5 (5 to 94) | 24 m | 16 m | the Temple of Mara | never at a station | 156 on one road | lamp 1, door 18, banner 55 | 26 |
| Solitude | 1 (35) | 165 m, facing within 15 degrees | 126 m | above the climb | never | - | door 18, lamp 19, banner 52 | 14 |
| Markarth | 1 (70) | (Salvius farm's marker, 127 m) | 61 m | a Dwemer tower | Y / Y / Y / Y / . | 308 | lamp 1, door 10, brazier 18, sign 19 | 26 |
| Windhelm | 3 (154 to 196) | (Brandy-Mug farm's marker, 148 m) | 149 m | the Palace of the Kings | Y / . / . / . / . on one road | 313 to 345 | brazier 12, lamp 20, door 24 | 61 |

### The approach's own life (live people within 25 m of the main way)

| City | Carriage driver | Stable hands | Guards | Others |
|---|---|---|---|---|
| Whiterun | 184 m out | 165 m | none placed on the way (they patrol from inside) | 6 to 7 (farmers by name) |
| Riften | 314 to 323 m | 308 to 340 m | 1 at the gate, 1 to 2 on the roads (156, 326 to 336 m) | 1 to 6 |
| Solitude | 208 m | 180 m | none placed | 2 |
| Markarth | 275 m | 290 m | none placed | 3 |
| Windhelm | 169 to 179 m | 170 to 195 m | none placed | 4 to 7 |

### Towns and villages (threshold: the first building on each road)

| Town | Ways | What it gives the walker, and how far out each is first seen (per way) | Sound within 60 m of the threshold |
|---|---|---|---|
| Riverwood | 3 | the bridge 340 m, chimney smoke 160 m, the mill 70 m, the Sleeping Giant 35 m (south road) | the mill wheel 27 m, rapids 60 m |
| Falkreath | 4 | the graveyard 153 and 213 m, the lumber mill 63 to 318 m, the Jarl's longhouse 28 to 218 m | the tavern 34 m |
| Morthal | 3 | the bridge 112 m, the mill 147 to 169 m, the burned house never from outside | boats lapping 26, 30, 39 m; the mill wheel 47 m |
| Ivarstead | 2 | the mill wheel 79 to 91 m, the inn and the bridge 86 to 139 m, the ruined house 29 to 71 m | the tavern 22 m; the falls 33 to 57 m |
| Dawnstar | 3 | the mine 108 to 286 m, the ships and the wreck 233 to 286 m, the inn 79 to 281 m, smoke 149 to 271 m | none |
| Rorikstead | 6 | the inn 176 to 342 m, its sign 61 to 342 m, the fields 159 to 341 m | none |

A town's map marker stands on its main road in the middle of the town, so fast travel lands a traveller in the
street.

### Music at the threshold

| Settlement | Music outside the gate | Music inside | Placed sounds within 60 m |
|---|---|---|---|
| Whiterun, Riften, Solitude, Markarth, Windhelm | the land's region music and wind (no town region outside) | the city world's MUSTownTest | Whiterun: water and drains 32 to 43 m; Markarth: a waterfall 32 m |
| Riverwood, Falkreath, Morthal, Ivarstead | the land's | none of its own | as in the table above |

### The strips

Each sheet holds the stills at 300, 150, 60 and 20 m out and at the threshold, standing on the navigation mesh, with
the grass the land grows drawn as tufts at its real height and a legend of what is not drawn. Pieces an ordinary game starts disabled (a civil war siege's barricades, a quest's
later stage) are not drawn.

Each sheet is a render made on the build machine from the game's own files, so it stays there and is not committed
(decision 0003); `look --source study-<settlement> strip` makes it again. On the build machine:

- whiterun, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-whiterun/021728315-0001-strip-28053--13205--4319.png`
- riften, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-riften/022119922-0001-strip-164916--104637-10941.png`
- riften, inside the gate: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-riften-city/022146487-0001-strip-174305--92389-11115.png`
- solitude, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-solitude/022330150-0001-strip--78026-91108--13857.png`
- solitude, inside the gate: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-solitude-city/022421701-0001-strip--65497-104524--8429.png`
- markarth, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-markarth/022632069-0001-strip--157205-6144--4588.png`
- markarth, inside the gate: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-markarth-city/022707927-0001-strip--173260-5417--3348.png`
- windhelm, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-windhelm/022859631-0001-strip-134528-15403--11954.png`
- windhelm, inside the gate: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-windhelm-city/022933420-0001-strip-135010-34873--12451.png`
- riverwood, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-riverwood/023228069-0001-strip-9621--47232-1019.png`
- morthal, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-morthal/023530039-0001-strip--29930-59538--12631.png`
- falkreath, the way in: `/home/ubuntu/skyrim-argonia/out/places/look/6246aa31s/source.study-falkreath/023920723-0001-strip--29184--93355--109.png`
- Helstrom's South Gate, before main's road rule (the road buried in reeds): `/home/ubuntu/wt-approaches/out/places/look/6246aa31/helstrom/013258114-0001-strip--86571-51972.png`
- Helstrom's South Gate, with the rule (the road bare, the reeds to its verges): `/home/ubuntu/wt-approaches/out/places/look/6246aa31/helstrom/024548979-0001-strip--86571-51972.png`

Whiterun's inside sheet is left out: its camera stood above the roofs (the gate door's arrival height in the city
world is not the street's), so its inside is told from the measures alone.

### Limits

- The navigation mesh walk finds the ways a person can walk; where a settlement has more ways than roads (Rorikstead's
  open fields give six), some are field paths.
- Placed people are where the game puts them at load; patrols and schedules move them. The counts are of placed
  people, live in an ordinary game.
- Guards' speech is in localised strings the tools never read (decision 0003): what guards say is cited from the
  game, not measured.
- The strips draw no daylight, weather, fog or people.

## Sources read

- Joel Burgess, "Skyrim's Modular Approach to Level Design", Game Developer:
  https://gamedeveloper.com/design/skyrim-s-modular-approach-to-level-design ("Think of your kits as the
  architectural identity of the space"; art must not break planned sightlines). It says nothing of towns or
  landmarks.
- Christopher Totten, excerpts from An Architectural Approach to Level Design:
  https://gamedeveloper.com/design/excerpts-from-an-architectural-approach-to-level-design ("Much of how we will
  communicate with the player is through arrivals in space"; the Parthenon seen from a corner, "more theatrical than a
  head-on approach") and https://gamedeveloper.com/design/designing-better-levels-through-human-survival-instincts
  (prospect and refuge, and "the alternations of Prospects and Refuges" as a route's rhythm).
- Kevin Lynch, The Image of the City, by its summary: https://en.wikipedia.org/wiki/The_Image_of_the_City (paths,
  edges, districts, nodes, landmarks).
- Gordon Cullen, Townscape, serial vision: the abstract at https://oars.uos.ac.uk/4769/ only (a place experienced as
  a moving sequence, designed from the walker's viewpoint).
- Kampong Ayer: https://archive.aramcoworld.com/issue/199503/the.water.village.of.brunei.htm and
  https://en.wikipedia.org/wiki/Kampong_Ayer.
- Not fetched, so not cited for any claim: Burgess's GDC 2013 slides, UESP's design excerpts on Skyrim's cities,
  Nate Purkeypile's writing, Totten's chapter 4, Cullen's text, sources on Venice, Iban longhouses, Bajau and Kerala
  jetties.
