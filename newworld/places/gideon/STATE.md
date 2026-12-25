# Gideon: state

**What it is.** The walled Imperial-Lukiul port city, built whole by the owner's city kit: 61 rooms, seven quarters,
a harbour with a water district of nine reed lodges. 55 people live in 48 households, one to each bed place the kit
built. The design is `design.md`.

**Done.**
- Taken in from the kit with its doors, signs and banners as built; ground, paint and the walking mesh laid.
- People: names, households, days, bedtimes and work spots; the Company, the council, the Ring and the temple staffed.
- Services: 18 the kit built, and seven sellers at its food, fish and herb pitches (gives 19 to 25), each with a short
  fixed stock list. Ri'shana's pots go to the city's own people only; Titus Faenius sells them to a traveller.
- Every tie of its people to another place is on a row of `newworld/sources/ties/`.
- LOD: each kit model placed here that has a LOD mesh is in `lod_models.json`; the three land gates and the moored
  coaster are marked to be seen from afar.

**Last checks, 2026-12-23.** ties PASS; services_match 0; identities 0; talk_check names 0, store 0; prose lint 0 hard.
Promises: 2 open (p006, p008). `life check` 19 faults, all placing work: 17 bedrolls, seats 2, idle markers 0; and no point
sounds.

**Decisions.**
- The kit's pieces stay where the kit built them. A built thing is staffed first; nobody is added to reach a count.
- No Xeech-Leel inside the walls. Heem-Tolu is the Toh-Reel-Ka's eyes at the rootworm stop.
- The ground is never raised at the four causeway road pieces whose walls hang (9GEC1, TZ35X, XJSGS, FHV3F): every
  point that would rise is under water, and 25 of 48 would turn to dry land. The roads lane cures them by spans or piers.

**Furnishing: 90 per cent.** Every room is furnished for its household and placed by the furnishing run. Twenty-eight more were
filled on 2026-12-25 to or near the middle of Skyrim's own rooms of their kind: the reed lodges 2 to 6, 8 and 9, the Plait Cabin, the
Retreat, the Vesting Room, Custody, the Smithy, the council's hall, the herbalist, dyer, weaver and eel seller, the Company, and Homes 14 to 19, 21, 23 to 25. What is left:
1. Of 60 rooms 28 stand at nine tenths of Skyrim's middle or over. Most of the rest are short on floor covered alone. Their furniture
   is written; they are placed once, when the city's shelf models have solid boards (`placing borne gideon`: 503 small
   things have nothing solid under them). The Salt Lighter's Hold stays short: its hull leaves no more floor.
2. What the containers hold (the baker's loft chest: 15 gold, first tier, owned, unlocked), one shop store of the fifth security level among them (`spread` reads short until then).
3. The sellers' pitches and goods: the fish court, the Castle Gate court, the Spice market, the arena.
4. Seams where wall and paving meet the ground (688 bare), the banks by the gates, the streets' own things.
5. Seats, idle markers, point sounds.
7. Midday meals in the Water District Cookhouse: its floor narrows to 16 units by the seats, under a body's 41, so its
   furnishing settles it first. Okeel-Wan's knives, tubs and baskets in the Fish Cutting Room.

**Waits on the world's rebuild (the world lane; measured 2026-12-23).** The city has no row in `terrain_held.json`, so
the `ecology-patch` stage does not know its ground. On its 27 land cells stand two frogs (one within the city, at
-243827,-552), two marsh turtles and two marsh birds, and four insect and mudskipper spawners. When the row is made, a
`replace` row over those cells clears them, and the stage lays the day insects the arrival and the way in at
-236850,-3515 lack.
