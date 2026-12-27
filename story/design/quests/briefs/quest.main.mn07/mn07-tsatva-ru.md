# Dialogue brief: Tsatva-Ru (MN07 Last Voyage of the Pale Harvest)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: a diver of Ysan who brings up salvage between stone loads (the place record's salvagers of Ysan) (npc)
- Factions: none
- Wants: to hear that the feet she heard have stopped, so that Ysan's divers can work the hold
- Fears: the hold
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she heard feet in the hold of the wreck and swam out again, and now no diver of Ysan will go back in
- attitude to a stranger: civil
- knows and cares about: good salvage; the divers she works with; a job done safely
- register: careful; replies sit at the middle to long end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: she tells a stranger what is down there because she would sooner not see one drown

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
- Cheeval-Xu: the root-tender at the root landing
- Meesh-Ralai: the raft-master at Tsonac's quay, who poles the raft between Tsonac and Thorn (the place record's raft and its operator)
- Faldren Othril: the boatman on Thorn's quay, who sails to Archon and Seafalls and up the river to Tsonac (the place record's Dunmer boatman)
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
### (greeting) (`topic.mn07-diver-meets`; stages [40]; not essential)
- Intent: Tsatva-Ru, on the jetty at Ysan. She leads: a stranger who comes here and is not after stone wants the Pale Harvest. She lies off the far shore of that low green island, where the spar sticks up out of the water. There is a door in her hull and air behind it, but watch for the slaughterfish. Tsatva-Ru opened that door once, heard dead feet on the planks and went no further (more on it is topic.mn07-dived). Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Tsatva-Ru's knowledge at stage 40:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### What did you find when you dived to the wreck? (`topic.mn07-dived`; stages [40]; not essential)
- Intent: Tsatva-Ru. Tells: she and some divers from Arorha emptied the cabins on the deck last year and sold an old silver setting to Gideon. The air behind the door is bad but good enough to breathe. The feet were a good many, so she shut the door again and swam home. The captain's strongbox must still be in there, for nobody has brought it up. The boatmen of Ysan have put seventy-five gold together for whoever clears the dead out of that hold, because the divers would bring up the rest of the cargo if they dared. Does: nothing.
- May state:
  - `fact.mn07.air`: There is air in the wreck's hold, behind the door in her hull.
  - `fact.mn07.crew`: The drowned crew and captain walk the hold and attack whoever they see.
  - `fact.mn07.share`: Ysan's boatmen pay seventy-five gold to whoever clears the drowned dead out of the hold, so that their divers can bring up the rest of the cargo.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Tsatva-Ru's knowledge at stage 40:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### The dead in the Pale Harvest's hold are at rest. (`topic.mn07-share`; stages [50]; not essential)
- Intent: Tsatva-Ru, on the jetty, told that the drowned captain and his whole crew are at rest. Tells: then there are no more feet, and she can dive to that hold again. The boatmen gave her seventy-five gold to look after for whoever did it, and she hands it over. She will go down herself for the rest of the cargo. Checks: the captain and all four of the crew are dead; not paid yet. Does: gives seventy-five gold once.
- May state:
  - `fact.mn07.share`: Ysan's boatmen pay seventy-five gold to whoever clears the drowned dead out of the hold, so that their divers can bring up the rest of the cargo.
- Saying the line does: giveGold 75; setFlag ['flag.mn07.share-paid', True]
- Tsatva-Ru's knowledge at stage 50:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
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

### The dead in the Pale Harvest's hold are at rest. (`topic.mn07-share-end`; stages [90]; not essential)
- Intent: Tsatva-Ru, on the jetty, told that the drowned captain and his whole crew are at rest. Tells: then there are no more feet, and she can dive to that hold again. The boatmen gave her seventy-five gold to look after for whoever did it, and she hands it over. She will go down herself for the rest of the cargo. Checks: the captain and all four of the crew are dead; not paid yet. Does: gives seventy-five gold once.
- May state:
  - `fact.mn07.share`: Ysan's boatmen pay seventy-five gold to whoever clears the drowned dead out of the hold, so that their divers can bring up the rest of the cargo.
- Saying the line does: giveGold 75; setFlag ['flag.mn07.share-paid', True]
- Tsatva-Ru's knowledge at stage 90:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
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

### What do the boatmen want for their gold? (`topic.mn07-share-not-yet`; stages [40, 50]; not essential)
- Intent: Tsatva-Ru. Tells: there were five aboard when the ship went down, the captain and four hands. Ysan's divers will not work that hold until all five are at rest. She has the boatmen's seventy-five gold and will pay it to the player on this jetty once none of the dead are walking. Checks: not paid yet. Does: nothing.
- May state:
  - `fact.mn07.share`: Ysan's boatmen pay seventy-five gold to whoever clears the drowned dead out of the hold, so that their divers can bring up the rest of the cargo.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Tsatva-Ru's knowledge at stage 40:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### What are the knotted cords for? (`topic.mn07-cords`; stages [40, 50]; not essential)
- Intent: Tsatva-Ru. Tells: the people here tie a knot for a sailor lost at sea and leave the cord on the shore. The oldest ones here are for the Pale Harvest. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Tsatva-Ru's knowledge at stage 40:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### Who are you? (`topic.mn07-diver-who`; stages [40, 50]; not essential)
- Intent: Tsatva-Ru, of Ysan. Tells: she loads stone for Thorn's boats, and between loads she dives for whatever the bight has taken. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Two-Handed: fight (the drowned crew and captain)
  - Destruction: fight-with-magic (the drowned crew)
  - Restoration: turn-the-dead (the drowned crew)
  - Sneak: sneak-past (the drowned crew)
  - Lockpicking: pick-a-lock (the strongbox)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one cross-yard stands out of the water with gulls on it. Under water the ship is a round-bellied hull, upright and tilted on grey silt, on the seaward side of the low island.
- Tsatva-Ru's knowledge at stage 40:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### (greeting) (`topic.mn07-diver-after`; stages [50]; not essential)
- Intent: Tsatva-Ru, on the jetty, when the player comes back from the wreck side of the island. She leads: she asks whether there are still feet walking in that hold, because the boatmen have seventy-five gold for whoever stops them. Does: nothing.
- May state:
- Tsatva-Ru's knowledge at stage 50:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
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

### (greeting) (`topic.mn07-diver-paid`; stages [50]; not essential)
- Intent: Tsatva-Ru, on the jetty, to the player she has paid. Tells: the hold is quiet now, and the divers have begun to bring up what is left of the cargo. Does: nothing.
- May state:
- Tsatva-Ru's knowledge at stage 50:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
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

### (greeting) (`topic.mn07-diver-after-end`; stages [90, 95]; not essential)
- Intent: Tsatva-Ru, on the jetty, to someone she has met. Tells: she asks whether the player has come about stone or salvage today. Does: nothing.
- May state:
- Tsatva-Ru's knowledge at stage 90:
  - `fact.mn07.share`: knows
  - `fact.mn07.air`: knows
  - `fact.mn07.crew`: suspects
  - `fact.mn07.off-ysan`: knows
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

