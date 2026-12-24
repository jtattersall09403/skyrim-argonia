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
| The market | the market square with Ervyn Cardruhn's stall, the hall of the public balance, the Hearing, the Claims Stair |
| The grain yards | the Grain Yard with the midday cook, the Weigh Yard, the old Mages Guild hall that is now a saltrice store |
| The palace steps | Thorn Palace, the Vicecanons' rooms, Crown Lane, the Blue Arcade |
| The shrine court | the shrine of Saint Roris, the priests' house, the Conclave of the One, the Conclave of Riana, the votive seller |
| The west side | the smith's yard, the Old Keep where the watch sleeps, the two lanterns, the chapel of the Nine |
| Outside the walls | the paddies, the great Hist by the toll road, the shelter where an Owing is worked |

## Decisions

- Faldren Othril keeps the ferry bench by day and by night. He runs the boats to Archon, Seafalls and Tsonac.
- Thorn's law is the Argonian one and it has no cell. An Owing is worked in the paddies and its bedroll is at the
  Coldbrine gate. The chest of stolen goods is in the Evidence Room.
- The city's one Hist is the held Hist model. It stands outside the walls by the toll road.
- The number of people, 88, is the number of the designed cast.

**What each building gives the player:** `python -m tools.places serves thorn --table` (the rooms of `newworld/sources/programmes/thorn.json`, which follow the kit session's `cities/thorn/USES.md`).
