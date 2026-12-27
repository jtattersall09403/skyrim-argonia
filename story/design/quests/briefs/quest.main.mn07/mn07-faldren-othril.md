# Dialogue brief: Faldren Othril (MN07 Last Voyage of the Pale Harvest)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Dunmer, male; Outfit: unknown

## What the player cannot see
- Role: the boatman on Thorn's quay, who sails to Archon and Seafalls and up the river to Tsonac (the place record's Dunmer boatman) (npc)
- Factions: none
- Wants: someone to put the mate of the Pale Harvest to rest, since he has never dared go down himself
- Fears: the hold, where he would have to look for his own family's face
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: he takes passengers to Archon, Seafalls and Tsonac and wants his father's boat found, which went down by the old quay at Ovezza
- attitude to a stranger: civil
- knows and cares about: his boat; his father's boat; the weather
- register: plain; replies sit at the middle of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: he is a working boatman who says what he thinks about the weather and little else

## Voice
- Dunmer: 46% | 8.2 (longest) | I | "Outlander" for anyone not Dunmer, by far their commonest address; formal service phrasing. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
- Cheeval-Xu: the root-tender at the root landing
- Meesh-Ralai: the raft-master at Tsonac's quay, who poles the raft between Tsonac and Thorn (the place record's raft and its operator)
- Tsatva-Ru: a diver of Ysan who brings up salvage between stone loads (the place record's salvagers of Ysan)
- Drowned Captain: the Pale Harvest's dead captain
- Drowned Sailor: one of the ship's four dead hands
- Drowned Sailor: one of the ship's four dead hands
- Drowned Mate: the ship's mate, an Othril of Thorn
- Drowned Sailor: one of the ship's four dead hands

## Things lines may name (and only these)
- `thing.mn07.strongbox`: container; the far end of the hold, behind the captain; {'all': 'locked (Adept), key on the captain'}
- `thing.mn07.strongbox-key`: item; on the Drowned Captain; {}
- `thing.mn.keystone`: item; in thing.mn07.strongbox; {'before-50': 'in the strongbox', 'after-50': 'carried from here to MN09'}

## Topics
### How do I reach the wreck of the Pale Harvest? (`topic.mn07-wreck`; stages [10]; essential: no refusal band)
- Intent: Faldren Othril, boatman of Thorn, by the ferry bench on its quay. Tells: he gives his name; he knows that ship better than he would like. She carried saltrice for the East Empire Company, the Empire's merchants, before the marsh threw the Empire out. The mate was an Othril, and his family has worked this quay ever since. She lies on the bottom off Ysan. The divers there told him of a door in her hull with air behind it, and of feet walking about inside. He thinks that her drowned crew are up and will go for anyone they see. The mate used to tell his family how her captain slept with the key to his strongbox round his neck, so he will have drowned with it. The stone boats to Ysan take no passengers, and it is near enough to walk. Cross the bridge, go in at the gate and on past the grain scales to the market with the tall carved stone in it. Turn left there for the southern gate, then follow the road through the saltrice, past Coldbrine Mine and the toll bar at Marshgate Watch. Where the signpost stands, take the arm marked Ysan and cross the long bridge to a stone jetty. Swim from there to the low green island in the east and walk across it. The wreck lies off its far shore, where one of her spars still sticks up out of the water. Slaughterfish hunt round her. If the player meets the mate down there, Faldren asks them to make it quick. Checks: nothing. Does: sets stage 30.
- May state:
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.key`: The captain of the Pale Harvest wore the key to his strongbox round his neck and drowned with it.
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.mate`: The mate of the Pale Harvest was an Othril, forefather of the boatman on Thorn's quay.
  - `fact.mn07.ysan-road`: The road to Ysan leaves Thorn by the southern gate, crosses the saltrice fields, passes Coldbrine Mine and Marshgate Watch, and forks at a signpost with an arm for Ysan.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Tsonac is a stepped stone temple with a stair down each side of its face, one spreading tree in front of it and flat stone roofs coming down the hill to the quay. Thorn is a pale wall round a hill, with two tall towers at the top that carry gilded wings, and blue domes and a gold one beside them. A player who rides the worm first sees Tsonac from inside it: the stairs climb from the quay to the tree and the temple, and the raft lies at the steps of the same quay.
- The way, as a walker meets it (the journal of stage 30 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape); told as a travel route alone because the stone boats to Ysan take no passengers and it is near enough to walk:
  - The usual way: follow the road south from Thorn: Fort Thornmoth (fort) about 143 m off, on the west side of the way; not drafted yet: if named, promise it; then Bala Karag (velothi-ruin) about 250 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 269 m off, on the south side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it, to Marshgate Watch (outpost) (449 m); then follow the road south-east from Marshgate Watch: Coldbrine Mine (mine) about 71 m off, on the west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Ayiin, Ysan, Marshgate Watch); then a bridge over a shallow coast about 72 m wide; then Bala Karag (velothi-ruin) about 249 m off, on the north side of the way; not drafted yet: if named, promise it; then Wreck of the Pale Harvest (shipwreck) about 252 m off, on the south side of the way; not drafted yet: if named, promise it, to Ysan (hamlet) (390 m).
- Faldren Othril's knowledge at stage 10:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 10 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard

### Who are you? (`topic.mn07-boatman-who`; stages [30, 40, 50]; not essential)
- Intent: Faldren Othril, a Dunmer boatman born in Thorn. Tells: he sails to Archon and Seafalls and up the river to Tsonac, from the quay where his father and his father's father did the same. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Faldren Othril's knowledge at stage 30:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 30 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.

### What is Thorn? (`topic.mn07-thorn`; stages [30, 40, 50]; not essential)
- Intent: Faldren. Tells: Thorn is the one large city in the north-east, on the road to Tear. The Vicecanons, whom the citizens choose, govern it with the families that own the saltrice fields. Those families have quarrelled over the fields since House Dres lost them. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Faldren Othril's knowledge at stage 30:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 30 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.

### What should I expect in the hold? (`topic.mn07-hold`; stages [30, 40]; not essential)
- Intent: Faldren. Tells: he has only what the divers and his father told him. There were four hands aboard besides the captain when she went down, and the divers heard feet in there. The captain had the key to his strongbox round his neck. The mate was an Othril like Faldren. A diver who made no noise got as far as the door in the hull and out again. Ask at Ysan's jetty for Tsatva-Ru, who was that diver. Does: nothing.
- May state:
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Faldren Othril's knowledge at stage 30:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 30 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.

### What was the East Empire Company? (`topic.mn07-company`; stages [30, 40, 50]; not essential)
- Intent: Faldren. Tells: merchants with the Emperor's licence, who shipped Thorn's saltrice south to Archon and beyond. They left when Black Marsh broke with the Empire, nearly two hundred years ago, and did not come back for their wrecks. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Faldren Othril's knowledge at stage 30:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 30 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.

### (greeting) (`topic.mn07-boatman-waiting`; stages [30, 40, 50]; not essential)
- Intent: Faldren, to the player he has told about the wreck. Tells: he knows them again and asks if they want a boat. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Faldren Othril's knowledge at stage 30:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 30 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.

### (greeting) (`topic.mn07-boatman-waiting-end`; stages [90, 95]; not essential)
- Intent: Faldren, to the player he has told about the wreck. Tells: he knows them again and asks if they want a boat. Does: nothing.
- May state:
- Faldren Othril's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 90 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.key`: The captain of the Pale Harvest wore the key to his strongbox round his neck and drowned with it.
  - `fact.mn07.mate`: The mate of the Pale Harvest was an Othril, forefather of the boatman on Thorn's quay.
  - `fact.mn07.ysan-road`: The road to Ysan leaves Thorn by the southern gate, crosses the saltrice fields, passes Coldbrine Mine and Marshgate Watch, and forks at a signpost with an arm for Ysan.
  - `fact.mn07.keystone`: The captain's strongbox held a keystone on a chain, of Kothringi make.

### I put the mate of the Pale Harvest to rest. (`topic.mn07-mate-at-rest`; stages [50]; not essential)
- Intent: Faldren, told that the mate is at rest. Tells: he thanks the player for his whole family, and he will tie a cord for the mate at Ysan. Does: nothing.
- May state:
- Faldren Othril's knowledge at stage 50:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 50 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.key`: The captain of the Pale Harvest wore the key to his strongbox round his neck and drowned with it.
  - `fact.mn07.mate`: The mate of the Pale Harvest was an Othril, forefather of the boatman on Thorn's quay.
  - `fact.mn07.ysan-road`: The road to Ysan leaves Thorn by the southern gate, crosses the saltrice fields, passes Coldbrine Mine and Marshgate Watch, and forks at a signpost with an arm for Ysan.

### I put the mate of the Pale Harvest to rest. (`topic.mn07-mate-at-rest-end`; stages [90]; not essential)
- Intent: Faldren, told that the mate is at rest. Tells: he thanks the player for his whole family, and he will tie a cord for the mate at Ysan. Does: nothing.
- May state:
- Faldren Othril's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 90 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.key`: The captain of the Pale Harvest wore the key to his strongbox round his neck and drowned with it.
  - `fact.mn07.mate`: The mate of the Pale Harvest was an Othril, forefather of the boatman on Thorn's quay.
  - `fact.mn07.ysan-road`: The road to Ysan leaves Thorn by the southern gate, crosses the saltrice fields, passes Coldbrine Mine and Marshgate Watch, and forks at a signpost with an arm for Ysan.
  - `fact.mn07.keystone`: The captain's strongbox held a keystone on a chain, of Kothringi make.

### The mate of the Pale Harvest is still walking. (`topic.mn07-mate-walks`; stages [50]; not essential)
- Intent: Faldren, told that the mate still walks. Tells: he does not blame the player for keeping quiet down there. The mate has waited this long. Does: nothing.
- May state:
- Faldren Othril's knowledge at stage 50:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 50 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.key`: The captain of the Pale Harvest wore the key to his strongbox round his neck and drowned with it.
  - `fact.mn07.mate`: The mate of the Pale Harvest was an Othril, forefather of the boatman on Thorn's quay.
  - `fact.mn07.ysan-road`: The road to Ysan leaves Thorn by the southern gate, crosses the saltrice fields, passes Coldbrine Mine and Marshgate Watch, and forks at a signpost with an arm for Ysan.

### The mate of the Pale Harvest is still walking. (`topic.mn07-mate-walks-end`; stages [90]; not essential)
- Intent: Faldren, told that the mate still walks. Tells: he does not blame the player for keeping quiet down there. The mate has waited this long. Does: nothing.
- May state:
- Faldren Othril's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.crew`: believes
  - `fact.mn07.key`: believes
  - `fact.mn07.air`: knows
  - `fact.mn07.mate`: knows
  - `fact.mn07.ysan-road`: knows
- The player already knows at stage 90 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Voh-Vastei`: Voh-Vastei
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard`: the Pale Harvest, an East Empire Company freighter that sank in Hatandros Bight with a Gideon dealer's whole stock aboard
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.key`: The captain of the Pale Harvest wore the key to his strongbox round his neck and drowned with it.
  - `fact.mn07.mate`: The mate of the Pale Harvest was an Othril, forefather of the boatman on Thorn's quay.
  - `fact.mn07.ysan-road`: The road to Ysan leaves Thorn by the southern gate, crosses the saltrice fields, passes Coldbrine Mine and Marshgate Watch, and forks at a signpost with an arm for Ysan.
  - `fact.mn07.keystone`: The captain's strongbox held a keystone on a chain, of Kothringi make.


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

