# Ways into a town: the rules and the method

Current truth for how every town, city and village of the new world is entered and crossed: what a visitor should
see, feel and learn from 300 metres out to the heart of the place, and how a place agent designs, builds and checks it
by hand. The evidence (Skyrim's settlements measured from the game's records and real meshes, published level-design
writing, real marsh and river towns) is in [approaches-and-ways-in](../research/skyrim/approaches-and-ways-in.md).
The recipe a place agent follows is the skill `place-streets` (A town's plan); this file holds the reasons.

## What a way in is

A way in is any way a player arrives: a world road that reaches the place, a landing where water is the road, a
travel stop (the rootworm's drop-off, a boat stop, a carriage), and the place's arrival, where the travel power and
fast travel from the map land. Each is designed, built and checked the same way. A way in has:

- a **route**: the last 300 metres before the place, as the player comes (the road's line, the boat's channel, the
  tunnel mouth's surroundings);
- a **threshold**: the made thing where outside becomes inside (a gate, an arch, carved posts, a bridge's landing, a
  jetty's head, the lip of a root pool);
- a **first street**: from the threshold toward the heart, unbroken, with the streets after it to the heart;
- a **landmark** the walker steers by, and the **stations** it is seen from;
- a **storyboard**: what is seen, hidden, revealed, heard and met at 300, 150, 60 and 20 m out, at the threshold and
  at the first view inside.

## The rules, each with its reason

1. **Every way in is designed, not left over.** Bethesda gives every way into a settlement a made threshold and a
   reason to cross it; nothing in Skyrim arrives at a town's back fence. A way that is not designed is where a
   player's first impression is made by accident. (Checked: A1.)
2. **Arrive outside the threshold, facing in.** Fast travel in Skyrim lands a player at the stables or the road just
   outside the gate (Whiterun 49 m, Riften 24 m from the gate), facing the city, so the first frame is the city's
   face and the first act is to walk through its gate. The arrival is a threshold experience, never the middle of the
   place and never its edge. Ours stand on the way, at most 170 m outside its threshold and in sight of it, facing it;
   a travel stop that lands inside (the rootworm under the Hist) faces along its first street. (A2.)
3. **The landmark is seen from far out, then hidden, then revealed.** Whiterun's castle is first seen 343 to 359 m
   out and lost behind the walls from 150 m in; Windhelm's palace is seen 313 to 345 m out and lost on the bridge;
   Riften shows its temple once, at 156 m; Markarth alone keeps its Dwemer towers in sight to 20 m, because its
   landmark is the cliff the city was taken from; no measured city shows its landmark at its own gate. A village gives
   its own marks in the order a traveller needs them (Riverwood: the bridge at 340 m, smoke at 160 m, the mill at
   70 m, the inn at 35 m). Seeing the goal tells the walker where
   they are going; losing it builds the wish to arrive; the first view inside gives it back. Under a canopy the far
   view is short, so ours keep the landmark in sight from at least one station a way names (300, 150 or 60 m out: a
   cleared sightline, not a clearing; at least a fifth of its upper part, since a glimpse through a gap is not a reveal) and from the first view inside, 15 m along the first street. (A4.)
4. **The road is a made thing all the way to the threshold.** Skyrim's road texture runs to the gate; its last
   stretch is stone, a bridge, a causeway or a drawbridge, never grass. A street is painted, wide enough to read as
   the main way (256 units, about 3.7 m, for a road's way into a town or city; over a marsh the way may be a raised walk, whose deck is that wide as Morthal's boardwalks are), unbroken from threshold to heart.
   A street left `trodden` paints nothing and the world's grass covers it. (A3.)
5. **The outskirts announce the town before it is reached.** Farms, a stable, a mill, a shrine, fences and people at
   work line the last 150 to 300 m of every Skyrim city's road; the first building fronts the road 0 to 70 m from the
   gate. The town begins before its gate, so the threshold confirms what the outskirts promised.
6. **The threshold is a pause.** A gate, a bridge or a pair of posts narrows the way, carries the banner of the faction whose place it
   is, where one holds it (never a mark of the town's own: discs are for trades, banners for factions), and a light, and has someone standing there. A gate is a way through a wall: it is built only where a real barrier
   runs from one natural barrier to the next (deep water, a steep bank, a building) so that nobody can walk round it,
   and the gate is its one way through. A place with no wall gets no gate and no stretch of stockade standing for
   one; its way in may be marked by a ceremonial arch, or posts and a lintel, whose piece fits the people who raised
   it, its footing off the road's bed and its opening the full width of the road. (A9.) Who stands there: a guard at a city's gate (Riften places one within 40 m; the other cities'
   guards patrol out from inside), the carriage driver and stable hands on every city's main way (14 to 208 m out),
   villagers at their work in a village. The pause is where a player looks up and takes the
   place in. (Guards: A7.)
7. **The first view inside is composed.** Inside Skyrim's gates the first lamp stands within 1 to 15 m, the first
   doors within 15 to 20 m, a banner or a sign within 60 m, and the street runs on to something worth walking to. The
   camera faces the main street, not a wall.
8. **Light marks the way.** Inside Skyrim's gates lamps and braziers stand a few metres apart near the gate (12 to 61
   within 60 m; the first within 1 to 19 m). Ours put a lamp post, a brazier or a lantern at least every 30 m along a main street
   (A5), denser at the threshold and at junctions, so the way reads at night and from far off.
9. **Services say what they are from the street.** A trader's, smith's, inn's or healer's door near a way's street
   has its trade's sign (a disc, a trade banner or a board) within 10 m, facing the street, so a stranger can find them without asking. (A6.)
10. **Sound marks the threshold.** Skyrim's walled cities play their town music inside their own world and nothing
    changes outside: the land's music and wind play up to the gate, so the change of music is the gate. A village's
    threshold has its own placed sound within 60 m (Riverwood's mill wheel at 27 m, Falkreath's tavern at 34 m,
    Morthal's boats lapping at 26 to 39 m). Ours: a town's music region begins within one cell (58 m) of every
    threshold, never hundreds of metres out on the road, and plays in every cell that holds the town's own buildings
    or doors (its cells drawn by `python -m tools.places music-cells`; check A8), and each threshold has a placed sound of the town's own (water
    at a landing, a brazier, a market, a smithy).
11. **Water is a road.** Where a place is reached by water, its landing is a way in with its own threshold (a jetty's
    head, a covered landing, a stair up from the water), its route the channel the boat comes up, and its landmark
    seen over the water, as Riften's docks and Kampong Ayer's landings are.

## The method, in order (who decides, what each step makes)

1. **The idea** (the place agent, from the place record and the lore, decision 0032): one sentence of what a visitor
   should feel and understand on the way in. Output: `idea` in `approaches.json`.
2. **The image** (the place agent): the place's paths, edges, districts, nodes and landmarks (Lynch), drawn on the
   plan (`python -m tools.places planview <place> [--working]`). Output: `heart` and `landmarks` in `approaches.json`.
3. **The ways** (the place agent): one row per world road, landing, travel stop and the arrival, each with its route,
   threshold, streets and landmark. Output: `ways` in `approaches.json`, and `arrival.json` just outside the main
   way's threshold, facing it.
4. **The storyboards** (the place agent): station by station for each way, what is seen, hidden, revealed, heard and
   met. Output: the place's notes (for Helstrom, `docs/design/places/helstrom-approaches.md`).
5. **The threshold set, the streets, the landmarks' sightlines, signs, lights, guards and people** built by hand in the
   studio's scene from held pieces (read from the catalogue as [what goes in a room](room-programme.md), The plan,
   says, with the station's paragraph in place of the room's; nothing Nordic, decision 0006), a station at a time; a piece no held
   mod gives is made by a kit.
6. **Judged without anyone walking in game**: `look <place> strip <way id>` for each way (eye-height stills at every
   station, one sheet) read against the storyboard, then `python -m tools.places approach <place>`. The lead or the
   owner reads a way in from its strip.

## The approaches file

`newworld/places/<place>/approaches.json`, written by the place's agent:

```json
{
 "idea": "a sentence",
 "heart": [x, y],
 "landmarks": [{"id": "hist", "name": "the Hist", "refs": ["<ref id>"]}],
 "ways": [
  {"id": "south-gate", "name": "the South Gate", "kind": "road | water | rootworm | boat-travel | travel-power",
   "road": "<world road id, for a road>", "threshold": [x, y], "facing_deg": 0,
   "route": [[x, y], "... from 300 m out to the threshold, outside first"],
   "streets": ["<path id from the threshold>", "<the next>", "... to the heart"],
   "landmark": "hist", "seen_from": [150, 60]}
 ]
}
```

`arrival.json` (`{x, y, face: [x, y], why}`) stands on the main way just outside its threshold, facing it: the travel power lands there and the
world's map marker is placed there (`tools/newworld/world/mapdata.py`), so both kinds of fast travel arrive at the gate.

## The checks (`python -m tools.places approach <place>`, and the streets check)

| | What fails |
|---|---|
| A1 designed | a town with no `approaches.json`; a world road or travel stop that is no way's |
| A2 arrival | no `arrival.json`; the map marker, the arrival or a stop more than 170 m from every threshold; an arrival outside its threshold not facing it, or one at its threshold facing more than 45 degrees off its first street (an arrival within 30 m of the heart, more than 45 degrees off its landmark) |
| A3 street | a way with no streets, a break of more than 6 m between them, a first street starting away from the threshold or ending short of the heart, a road's first street narrower than 256 (a raised walk counts the deck it runs on, measured from the pieces' walked surfaces: Morthal's boardwalks walk 256 wide), a `trodden` street over unpainted ground |
| A4 landmark | the way's landmark hidden at eye height (less than a fifth of its upper part in sight), through the real meshes and the canopy, from every station the way names, or from the first view inside (15 m along the first street) |
| A5 lights | more than 30 m of a way's street with no light within 8 m |
| A6 signs | a trader, smith, inn or healer by a way's street with no sign or banner within 10 m of its door |
| A7 guards | a road's or water way's threshold into a city or town with no guard's post and no stop on a guard's patrol within 20 m |
| A9 gates | a way named a gate with no `wall` naming the natural barrier each side reaches; a stockade piece within 20 m of the threshold of a way that has no wall |

A finding that stays true after looking is accepted in `place.json` `draft.accepted_checks` as any check's is
(`{check: "streets", ids: ["A7", "<way id>"], why}`); the streets check takes acceptances for its approach rows
alone, never for a thing standing in a walk.

The study tool (`python -m tools.places approach-study extract|measure`) measures the same things on Skyrim's
settlements; every rule above is held by Bethesda's settlements in the study's tables, or the study says why the rule
differs for a marsh town.
