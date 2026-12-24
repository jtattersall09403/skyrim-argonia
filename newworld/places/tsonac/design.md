# Tsonac: the city's design

**How it is made.** Custom from the city kit, outside and in, to the pictures the owner chose for it. The kit's
plan decides the shape of the ground, the streets, the buildings and their doors. No source place is carried.

**What it is for.** The city's programme, `newworld/sources/programmes/tsonac.json`
(`python -m tools.places programme show tsonac` prints it as a page), says who lives here, who rules, what the law
needs, and what every building, room and street must have for the stories, the services and the people. The kit's
buildings and rooms carry the ids of the needs they serve.

## What Tsonac is to a player

Tsonac is the one city of the Stone-Sleepers, the Argonians of the Arnesian jungle who still build in stone. The
Xanmeer stands on the hilltop. At its foot, on a paved square, stands the city's Hist, which its people say is
asleep. The council of elders sits in the Xanmeer and the tree-minder watches over the Hist from the hall beside it.
Masons, quarrymen, a smith and hunters live on the terraces below. At the water are the market, the raft to Thorn
and the ring of mud where the rootworm comes up. The main quest brings the player in by the rootworm and out by the
raft, so the two stand in sight of each other.

## Where things are, as the kit has them

| Quarter | Buildings and spaces |
|---|---|
| The hilltop | the Xanmeer, Hist Square, the Tree-Minders' Hall, the Listening Room, the Dream Lodgings, Council Walk, Petition Court |
| The elders and the west way | the two elders' houses, Fountain Court, the High Watch, the Tselan West Way |
| The masons' terraces | the two mason houses, the quarrymen's house and bunks, Masons' Lane, Breakers' Court, the forge and Hearth Court, Gam-Meesh's house, Cook Row |
| Cart Pass | the hunters' house, the smokehouse, the wheelwright, the cart store |
| The water | the Quay House, the Caravan House, the raft store, the carvers' yard and homes, the lower and upper market, the sap-seller, the Low Watch, the Thorn Gate |

## What each door gives

Each room's use and what it gives the player are the `rooms` of `newworld/sources/programmes/tsonac.json` (`python -m
tools.places serves tsonac --table`). Of the 27 rooms, six are homes and nothing more (22%).

## Decisions

- One person calls the rootworm at every hour and another, the tree-minder's pupil, sells spells at the hall door.
- The number of people is the number of the designed cast, counted once the rooms are taken in.
- The road to Thorn leaves by the kit's Thorn Gate, on the south-east. The world's road comes down on the north-east,
  across the river, so a painted road and a rope bridge join the two. Moving the gate would break the market behind it.
- The west road meets the Tselan gate dry.
- Both Hists are the held model. Neither has a sap pool: the city's own Hist is asleep, and the market's stands in a
  walled bed. Torchbugs fly round each.
- The trade discs hang two back to back on their arms, so a walker reads them from either way up the street.
