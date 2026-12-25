# Thorn: the city's design

**How it is made.** Custom from the city kit, outside and in, to the picture the owner chose for it. The kit's plan
decides the shape of the ground, the streets, the buildings and their doors. No source place is carried. Fort
Thornmoth stands on the same plan and is a place of its own (`newworld/places/fort-thornmoth`).

**What it is for.** The city's programme, `newworld/sources/programmes/thorn.json`
(`python -m tools.places programme show thorn` prints it as a page), says who lives here, who rules, what the law
needs, and what every building, room and street must have for the stories, the services and the people. The kit's
buildings, rooms and spots carry the ids of the needs they serve.

## What Thorn is to a player

Thorn is the one large city of the north-east, rich on saltrice, tolls and smuggling. It has no king. The Vicecanons
settle its disputes with the families who own the fields, and its watch can be bought. Most people come by boat: the
raft from Tsonac sets them down on the island quay beside Faldren Othril's bench, and the bridge takes them in at the
water gate. On foot the road from Tsonac goes through Fort Thornmoth and down to the Great Gate.

## Ways in

| Way | Meets | The world's road |
|---|---|---|
| The toll road from Fort Thornmoth | the Great Gate, on the west | 344, 345 and 346 from Tsonac |
| The south road between the paddies | the Coldbrine gate | 335 from Marshgate, Coldbrine Mine and Ysan |
| The boat | the public landing on the island quay, then the bridge and the water gate | none |

## Where things are, as the kit has them

| Quarter | Buildings and spaces |
|---|---|
| The island quay | the ferry landing, the Saltrice Queen, the Ulvarys counting-house, the dock tavern, the hide store, the boat sheds of Punt Lane |
| The market | the market square with Ervyn Cardruhn's stall, the Brokers' Hall, the Claims Stair |
| The grain yards | the Grain Yard with the midday cook, the Weigh Yard, the old Mages Guild hall that is now a saltrice store |
| The palace steps | Thorn Palace, the Vicecanons' office (its door reads "The Evidence Room"), the Hearing above it, Crown Lane, the Blue Arcade |
| The shrine court | the shrine of Saint Roris, the priests' house, the Conclave of the One, the Conclave of Riana, the votive seller |
| The west side | the smith's yard, the Old Keep where the watch sleeps, the two lanterns, the chapel of the Nine |
| Outside the walls | the paddies, the great Hist by the toll road, the shelter where an Owing is worked |

## Decisions

- Faldren Othril keeps the ferry bench by day and by night. He runs the boats to Archon, Seafalls and Tsonac. The boats to
  Archon and Seafalls sail one way until those two cities are built with boatmen of their own, and he says that he cannot
  promise a boat home. The raft from Tsonac lands beside his bench, and the road and his own boat go back there.
- Thorn's law is the Argonian one and it has no cell (The law and the watch, below).
- The city's one Hist is the held Hist model. It stands outside the walls by the toll road.
- The people are the designed cast in `people.jsonl`: 155, of whom 38 are the watch.
- No canal runs through the city. "Canal" in a room's id is the kit's own word, and nobody in Thorn says it.

## The law and the watch

| Part | What stands |
|---|---|
| Who judges | The two Vicecanons, Cuts-Her-Own-Row and Nevena Xal-Tuun. Cuts-Her-Own-Row hears cases at the open recess on the steps from nine until one and is in the Vicecanons' office from two until six. Nevena is in the office from nine until one. |
| Their officers | Quen-Sulei, the Vicecanons' factor, works in the office until four. Cassia Voren keeps the public papers at the Clerk of Papers. Arvyn Telothri runs Thorn Palace, where the Vicecanons and the field-owners dine. |
| Who the watch answers to | Captain Hresh-Vaan answers to both Vicecanons and the watch answers to her. Her desk is in the Old Keep and she is at it from seven until noon. The guards sleep in the Old Keep's barracks and the houses that lodge them. |
| The sentence | A fine or the Owing. Whoever draws a blade is fought to the death. There is no cell in the city: the one at Fort Thornmoth is the fort's, under its own law. |
| Where an Owing is worked | The edge of the paddies by the south road, among the field gangs, with a mat beside the work. The player is let go on the south road, a few steps from it. |
| Stolen goods | One locked chest in the Evidence Room, owned by the city's crime faction. The owners ask for their things there. |

**Members' doors.** The player cannot join any body that has a hall in Thorn, so no hall gives a bed, a chest or a key. The
front door of every hall is open to everyone. The rooms below are private to their own people.

| Hall | Open to all | Kept for its own people |
|---|---|---|
| The Vicecanons | the office and the Hearing | the stolen goods chest |
| Thorn Palace | the hall | the bedrooms of the people who live there |
| The Old Keep | the captain's room | the barracks beds |
| The Chainbreakers | The Two Lanterns | the back house behind it |
| The smugglers' ring | Beads and Buttons | the room over it |
| House Cardruhn and House Ulvarys | the counters | the rooms behind and above them |
| The Temple and the Nine | the shrine and the chapel | the priests' house and the priest's room |

**What each building gives the player:** `python -m tools.places serves thorn --table` (the rooms of `newworld/sources/programmes/thorn.json`, which follow the kit session's `cities/thorn/USES.md`).
