# Dialogue brief: Nesh-Deeka (MN07 The Pale Harvest)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the Toh-Reel-Ka's handler at Helstrom (npc)
- Factions: none
- Wants: the next step before the Unbound (plot §4)
- Fears: a second Umbriel

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: by day she keeps the city's runners in the Runners' Room behind the Xanmeer's throne, handing out loads and taking back word from the towns; under that cover she is the Toh-Reel-Ka's handler, and the order's people bring their reports to the same table
- attitude to a stranger: civil
- knows and cares about: that word gets through to the towns and back; that her runners come home alive; that the order stays unseen. Before the player joins the order she gives a stranger what a stranger asks and nothing more; once the player is one of the order she speaks plainly to them, with some dry humour, and tells them what to do
- register: brisk; replies sit at the short end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- tie: Never-Writes-Twice: the order's officer over her, who lodges in her house and stands at the back of the Runners' Room when the order has work there
- tie: Raxeela-Hut: the Xanmeer's door-warden, who holds the other key to the Runners' Room
- why: the main quest's handler at Helstrom, whose cover is the city's runners (owner, 2026-12-05)

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Cheeval-Xu: the root-tender at the root landing
- Meesh-Ralai: the raft-master at Tsonac's quay, who poles the raft between Tsonac and Thorn (the place record's raft and its operator)
- Faldren Othril: the boatman on Thorn's quay, who sails to Archon and Seafalls and up the river to Tsonac (the place record's Dunmer boatman)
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
### How do I reach the wreck of the Pale Harvest? (`topic.mn07-way`; stages [0]; essential: no refusal band)
- Intent: Nesh-Deeka, in the Runners' Room, once the setting has been read (MN06 at 90). Tells: the Pale Harvest sank off Ysan, a stone-cutters' landing on the coast south of Thorn, the walled city on the north-east coast. The Unbound drain the trees to reach the Eye of Argonia at the Root, so the player should be first to whatever the ship can tell them about it. The dealer may have shipped something better than silver, and a captain locks the best of a cargo in his own strongbox: open it and bring her what is inside. Nesh-Deeka has never been to Ysan, so ask the boatman on Thorn's quay how to reach the wreck. If he is not there, the road to Ysan leaves Thorn by its southern gate, and a signpost shows where to turn off. Ride Cheeval-Xu's rootworm for twenty-five gold to Tsonac, the stone-cutters' city in the jungle to the north-east. The worm comes up in a ring of stone on the quay there, and a raft at the same quay takes passengers down to Thorn for fifteen gold. There is also a road from Tsonac to Thorn for a player who would sooner walk, and she will tell it when asked (topic.mn07-on-foot). Come home the same way. Checks: nothing. Does: sets stage 10.
- May state:
  - `fact.mn07.off-ysan`: The Pale Harvest lies on the bottom of Hatandros Bight, off the far shore of the low island across the water from Ysan, a stone-cutters' landing on the coast south of Thorn. One of her spars stands out of the water.
  - `fact.mn07.strongbox`: A captain locks the best of his cargo in his own strongbox, so whatever the dealer shipped that was worth more than silver should be there.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn.
  - The way with most walking: take the rootworm from Helstrom to Tsonac; then follow the road east from Tsonac: Kaochalit (velothi-ruin) about 293 m off, on the south-east side of the way; not drafted yet: if named, promise it; then a bridge over a blackwater swamp about 41 m wide; then Thornway Watch (outpost) about 7 m off, on the south side of the way; not drafted yet: if named, promise it; then Ovezza (velothi-ruin) about 226 m off, on the south side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 189 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Cutbank Camp (logging-camp) about 34 m off, on the west side of the way; not drafted yet: if named, promise it; then a fork in the road; then Kharraluhl (velothi-ruin) about 139 m off, on the north side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 263 m off, on the south side of the way; not drafted yet: if named, promise it; then a bridge over a shallow coast about 72 m wide; then Thorn (city) about 161 m off, on the east side of the way; not drafted yet: if named, promise it, to Fort Thornmoth (fort, on the water) (1284 m); then go across country east from Fort Thornmoth, to Thorn (city, on the water) (159 m).
- The way, as a walker meets it (the journal of stage 25 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn; then follow the road south from Thorn: Fort Thornmoth (fort) about 143 m off, on the west side of the way; not drafted yet: if named, promise it; then Bala Karag (velothi-ruin) about 250 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 269 m off, on the south side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it, to Marshgate Watch (outpost) (449 m); then follow the road south-east from Marshgate Watch: Coldbrine Mine (mine) about 71 m off, on the west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Ayiin, Ysan, Marshgate Watch); then a bridge over a shallow coast about 72 m wide; then Bala Karag (velothi-ruin) about 249 m off, on the north side of the way; not drafted yet: if named, promise it; then Wreck of the Pale Harvest (shipwreck) about 252 m off, on the south side of the way; not drafted yet: if named, promise it, to Ysan (hamlet) (390 m).
  - The way with most walking: take the rootworm from Helstrom to Tsonac; then follow the road east from Tsonac: Kaochalit (velothi-ruin) about 293 m off, on the south-east side of the way; not drafted yet: if named, promise it; then a bridge over a blackwater swamp about 41 m wide; then Thornway Watch (outpost) about 7 m off, on the south side of the way; not drafted yet: if named, promise it; then Ovezza (velothi-ruin) about 226 m off, on the south side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 189 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Cutbank Camp (logging-camp) about 34 m off, on the west side of the way; not drafted yet: if named, promise it; then a fork in the road; then Kharraluhl (velothi-ruin) about 139 m off, on the north side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 263 m off, on the south side of the way; not drafted yet: if named, promise it; then a bridge over a shallow coast about 72 m wide; then Thorn (city) about 161 m off, on the east side of the way; not drafted yet: if named, promise it, to Fort Thornmoth (fort, on the water) (1284 m); then go across country south from Fort Thornmoth: Thorn (city) about 158 m off, on the east side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 50 m off, on the west side of the way; not drafted yet: if named, promise it; then Bala Karag (velothi-ruin) about 265 m off, on the east side of the way; not drafted yet: if named, promise it, to Marshgate Watch (outpost) (349 m); then follow the road south-east from Marshgate Watch: Coldbrine Mine (mine) about 71 m off, on the west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Ayiin, Ysan, Marshgate Watch); then a bridge over a shallow coast about 72 m wide; then Bala Karag (velothi-ruin) about 249 m off, on the north side of the way; not drafted yet: if named, promise it; then Wreck of the Pale Harvest (shipwreck) about 252 m off, on the south side of the way; not drafted yet: if named, promise it, to Ysan (hamlet) (390 m).
- The way, as a walker meets it (the journal of stage 50 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country west from Wreck of the Pale Harvest: Kornakim (velothi-ruin) about 278 m off, on the south side of the way; not drafted yet: if named, promise it; then Wreck of the Brindle Gull (shipwreck) about 202 m off, on the south side of the way; not drafted yet: if named, promise it; then across a shallow coast about 72 m wide; then Bala Karag (velothi-ruin) about 247 m off, on the north side of the way; not drafted yet: if named, promise it, to Ysan (hamlet) (238 m); then follow the road north from Ysan: Bala Karag (velothi-ruin) about 247 m off, on the north side of the way; not drafted yet: if named, promise it; then Wreck of the Pale Harvest (shipwreck) about 238 m off, on the south side of the way; not drafted yet: if named, promise it; then a bridge over a shallow coast about 72 m wide; then a fork with a signpost (arms: Ayiin, Ysan, Marshgate Watch); then Marshgate Watch (outpost) about 9 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 269 m off, on the south side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then Fort Thornmoth (fort) about 144 m off, on the west side of the way; not drafted yet: if named, promise it, to Thorn (city, on the water) (839 m); then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: go across country north-west from Wreck of the Pale Harvest: Kornakim (velothi-ruin) about 278 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Wreck of the Brindle Gull (shipwreck) about 202 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Ysan (hamlet) about 159 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Bala Karag (velothi-ruin) about 26 m off, on the north-east side of the way; not drafted yet: if named, promise it; then across a shallow coast about 72 m wide; then Marshgate Watch (outpost) about 206 m off, on the south-west side of the way; not drafted yet: if named, promise it; then across a stream about 12 m wide, running east; then Coldbrine Mine (mine) about 215 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Thorn (city) about 114 m off, on the north-east side of the way; not drafted yet: if named, promise it, to Fort Thornmoth (fort, on the water) (754 m); then follow the road west from Fort Thornmoth: Thorn (city) about 159 m off, on the east side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 266 m off, on the south side of the way; not drafted yet: if named, promise it; then Kharraluhl (velothi-ruin) about 139 m off, on the north-west side of the way; not drafted yet: if named, promise it; then a fork in the road; then Cutbank Camp (logging-camp) about 33 m off, on the west side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 189 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Ovezza (velothi-ruin) about 225 m off, on the south side of the way; not drafted yet: if named, promise it; then Thornway Watch (outpost) about 0 m off, on the north side of the way; not drafted yet: if named, promise it; then a bridge over a blackwater swamp about 41 m wide, to Tsonac (city) (1284 m); then take the rootworm from Tsonac to Helstrom.
- Nesh-Deeka's knowledge at stage 0:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
- The player already knows at stage 0 (anything else is explained when first named):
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

### How do I walk from Tsonac to Thorn? (`topic.mn07-on-foot`; stages [10]; not essential)
- Intent: Nesh-Deeka. Tells: climb from Tsonac's quay to the market, leave by the Thorn Gate on its far side, go east past Thornway Watch and Cutbank Camp and take the right-hand way at the fork, to the fort with the toll bar outside Thorn. The city's quay is on the far side from there, over a bridge. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Tsonac is a stepped stone temple with a stair down each side of its face, one spreading tree in front of it and flat stone roofs coming down the hill to the quay. Thorn is a pale wall round a hill, with two tall towers at the top that carry gilded wings, and blue domes and a gold one beside them. A player who rides the worm first sees Tsonac from inside it: the stairs climb from the quay to the tree and the temple, and the raft lies at the steps of the same quay.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn.
  - The way with most walking: take the rootworm from Helstrom to Tsonac; then follow the road east from Tsonac: Kaochalit (velothi-ruin) about 293 m off, on the south-east side of the way; not drafted yet: if named, promise it; then a bridge over a blackwater swamp about 41 m wide; then Thornway Watch (outpost) about 7 m off, on the south side of the way; not drafted yet: if named, promise it; then Ovezza (velothi-ruin) about 226 m off, on the south side of the way; not drafted yet: if named, promise it; then Guxal (hamlet) about 189 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Cutbank Camp (logging-camp) about 34 m off, on the west side of the way; not drafted yet: if named, promise it; then a fork in the road; then Kharraluhl (velothi-ruin) about 139 m off, on the north side of the way; not drafted yet: if named, promise it; then Coldbrine Mine (mine) about 263 m off, on the south side of the way; not drafted yet: if named, promise it; then a bridge over a shallow coast about 72 m wide; then Thorn (city) about 161 m off, on the east side of the way; not drafted yet: if named, promise it, to Fort Thornmoth (fort, on the water) (1284 m); then go across country east from Fort Thornmoth, to Thorn (city, on the water) (159 m).
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### (greeting) (`topic.mn07-nesh-waiting`; stages [10, 25, 30, 40]; not essential)
- Intent: Nesh-Deeka, while the wreck is still unsearched. Tells: the captain's strongbox is still at the bottom of the bight, and the Unbound are looking for the same trail. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Tsonac is a stepped stone temple with a stair down each side of its face, one spreading tree in front of it and flat stone roofs coming down the hill to the quay. Thorn is a pale wall round a hill, with two tall towers at the top that carry gilded wings, and blue domes and a gold one beside them. A player who rides the worm first sees Tsonac from inside it: the stairs climb from the quay to the tree and the temple, and the raft lies at the steps of the same quay.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### (greeting) (`topic.mn07-nesh-back`; stages [50]; not essential)
- Intent: Nesh-Deeka, when the player comes back from the bight. She leads: she asks to see what was in the captain's strongbox (its answer is topic.mn07-report). Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 50:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### (greeting) (`topic.mn07-nesh-after`; stages [90]; not essential)
- Intent: Nesh-Deeka, once the keystone has been read. Tells: the player should look after that keystone, for whatever it opens has been shut a long time. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### What is Ysan? (`topic.mn07-ysan`; stages [10, 25, 30, 40]; not essential)
- Intent: Nesh-Deeka. Tells: Ysan is a landing of half a dozen people from Tsonac, on the shore of Hatandros Bight. They bring cut stone and lime down there to sell to Thorn. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Tsonac is a stepped stone temple with a stair down each side of its face, one spreading tree in front of it and flat stone roofs coming down the hill to the quay. Thorn is a pale wall round a hill, with two tall towers at the top that carry gilded wings, and blue domes and a gold one beside them. A player who rides the worm first sees Tsonac from inside it: the stairs climb from the quay to the tree and the temple, and the raft lies at the steps of the same quay.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### I found this keystone in the captain's strongbox. (`topic.mn07-report`; stages [50]; essential: no refusal band)
- Intent: Nesh-Deeka. Tells: she does not know what it opens, but the carving is Kothringi. The Kothringi were the silver-skinned people of the marsh, who died of the Knahaten Flu. The Chime-Keepers of Toklea, a town on the river fork in the Tulmek Washes, look after the lore that survives; their elder will know. Then she says the Unbound have not been to the wreck: they lost the trail at Gideon. She says it as a thing she simply knows, and does not say how; only if the player asks how she knows does she answer "We listen" and change the subject. She gives the keystone back, turns to Toklea and pays a hundred gold. Does: sets stage 90.
- May state:
  - `fact.mn07.keystone`: The captain's strongbox held a keystone on a chain, of Kothringi make.
  - `fact.mn07.chime-keepers`: The Chime-Keepers of Toklea keep what is left of Kothringi lore.
  - `fact.mn07.not-there`: The Unbound have not found the wreck; they lost the trail at Gideon.
- Nesh-Deeka's knowledge at stage 50:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### How did you know that? (`topic.mn-how-she-knows`; stages [90]; not essential)
- Intent: Nesh-Deeka, asked how she knew where the Unbound have or have not been. Tells: "We listen." She says no more and asks about the player's road. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### Who were the Kothringi? (`topic.mn-kothringi`; stages [90]; not essential)
- Intent: Nesh-Deeka. Tells: a people of silver-skinned men and women who lived in the marsh beside the Argonians; the Knahaten Flu killed them in the Second Era; Argonians who lived through it settled their empty towns, and Toklea kept their name and their chimes. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### Who are the Chime-Keepers? (`topic.mn07-chime-keepers`; stages [90]; not essential)
- Intent: Nesh-Deeka. Tells: the people of Toklea, who hang tin and copper chimes from every eave as the Kothringi did and keep their stories; an elder speaks for them in the old Kothringi greathouse. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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

### Remind me what we are hunting, and why. (`topic.mn-the-hunt`; stages [10, 25, 30, 40, 90]; not essential)
- Intent: Nesh-Deeka, her row on the shared topic. Tells: the hunt is for the Eye of Argonia, the jewel cut by the old priest-kings from Hist amber (the trees no longer make solid sap); it lies at the Root, the place under the sea where the roots of every Hist meet, behind a gate the last king sealed; used where it sits it can heal every sick tree. The Unbound drain sap for a draught strong enough to kill the beast that guards the Root, so they mean to reach it first; the order's aim is to find the Root before them and have the player use the Eye in place to heal the trees. What MN07 finds is told by the report and the journal, not this row. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Tsonac is a stepped stone temple with a stair down each side of its face, one spreading tree in front of it and flat stone roofs coming down the hill to the quay. Thorn is a pale wall round a hill, with two tall towers at the top that carry gilded wings, and blue domes and a gold one beside them. A player who rides the worm first sees Tsonac from inside it: the stairs climb from the quay to the tree and the temple, and the raft lies at the steps of the same quay.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Ysan is a pale stone jetty below a smoking lime kiln, with blocks stacked by size along the shore and white dust on the reeds.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn07.off-ysan`: knows
  - `fact.mn07.strongbox`: believes
  - `fact.mn07.chime-keepers`: knows
  - `fact.mn07.not-there`: knows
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


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

