# Gideon: state

**What it is.** The walled Imperial-Lukiul port city, built whole by the owner's city kit: 61 rooms, seven quarters, a
harbour with a water district of nine reed lodges. 74 people live here in 50 households, 22 of them guards of the
council's watch (its captain, nineteen on the gates and rounds, two warders at the jail). The design is `design.md`.

**Done.**
- Built things: doors, signs and banners stand as the kit made them; ground, paint and the walking mesh are laid. The
  buildings need no further work.
- People: every person has a name, a household, a trade and a whole day. The council, the Topal Bay Company, the Ruction
  Ring and the temple are staffed.
- Services: 47, each matched to the record; 31 of them sell from a fixed list. Ties to other places are rows of
  `newworld/sources/ties/`.
- Law: the council's written law, with the jail in the custody house.
- Promises: all 139 rows pass, the quests' among them.
- Stock: all 262 containers have what their keeper puts in them, or say why they are empty. Every lock has its key with a
  named person but two, whose words say why: the crate in the coaster's hold and the old chest in the net loft.
- The best stores are fifth level, behind Master locks: the bank's, the Company's, Drusus Faleria's own, and his shop store
  behind the counter of the Ruction Hall, which has goods and coin of the city's top tier.

**Last checks, 2026-12-25, on a machine with no game files.** `services_match` 0; `promises --check` PASS;
`stock.spread` best store S5, T5; `serves --owed` one line (Lodge6, below). `stock.rules` shows 38 breaks, all of the two
kinds it can judge only with the game's files (useful 30, food 8).

**Decisions.**
- The kit's pieces stay where the kit built them. A built thing is staffed first; nobody is added to reach a count.
- No Xeech-Leel inside the walls. Heem-Tolu is the Toh-Reel-Ka's eyes at the rootworm stop.
- The ground is never raised at the four causeway road pieces whose walls hang (9GEC1, TZ35X, XJSGS, FHV3F): every point
  that would rise is under water, and 25 of 48 would turn to dry land. The roads lane cures them by spans or piers.

**Owed.**
1. Stock: the database tables made again from the stock source (`python3 -m tools.newworld.refresh`), and `stock.rules` run
   where the game's files are.
2. Spare keys: seven, written in `docs/briefs/cloud-gideon-spares.jsonl`, to go on their containers' rows in `spaces/`;
   an eighth stands already.
3. Lodge6: the roper's locked chest of finished cord and money (the furnishing owner's).
4. Ovinius Calo stands in a closed shell and not at his stall (F010).
5. Three shops are locked in hours when their keepers are out of them: Earanwe's, Cassius Nerva's, Ovinius Calo's.
6. Idle markers (0 of 78) and point sounds (at least three wanted): none is placed. The last count found none of the 62
   sleepers tied to a bed in the build, though each has one on their row.
7. The Governor's Mansion hall: yellow light at night and dark chandeliers (F021, F026).
8. Furnishing: 28 of 60 rooms measure nine tenths of Skyrim's middle room or over; the rest are placed once the shelf
   models have solid boards. The Salt Lighter's Hold stays short, because its hull leaves no more floor.
9. Outdoors: 688 bare seams where wall and paving meet the ground, and the faults still open in `walk-faults.jsonl`.
10. The build: not made since the rooms were filled.

**Waits on the world lane.** Two frogs, two marsh turtles, two marsh birds and four insect and mudskipper spawners were
counted on the city's 27 land cells on 2026-12-23. The city now has its row in `terrain_held.json`. A `replace` row over those cells in the `ecology-patch` stage clears
them and lays the day insects that the arrival and the way in at -236850,-3515 lack.
