# Dialogue brief: Never-Writes-Twice (MN16 At the Dead Lord's Feet)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the order's officer (npc)
- Factions: none
- Wants: the stones in the order's hands
- Fears: unknown

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she passes for a raft-pilot of the northern rivers and stands at the back whenever the order has work in Nesh-Deeka's house
- attitude to a stranger: curt
- knows and cares about: her order's work, kept unspoken; the river as a raft-pilot would speak of it
- register: careful; replies sit at the middle to long end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- tie: Nesh-Deeka: the keeper of the city's runners, whose house she lodges in and whose Runners' Room the order uses for its work
- why: an officer long in the Toh-Reel-Ka, who gives little away

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Leaves-Two-Tracks: a hunter of Noota Nara who sells bronze arrowheads out of Vorannuhl
- Hesh-Var: leader of the four Sarpa raiders in the yard; hostile, never speaks to the player
- Plague-Dead of Vorannuhl: one of the household that the flu killed
- Lord of Vorannuhl: the household's dead lord; hostile, never speaks to the player

## Things lines may name (and only these)
- `thing.mn.seal-stone-thief`: item; from Blackrose Prison (MN14); the player may already have it; {}
- `thing.mn.seal-stone-vault`: item; from Orestheia (MN15); the player may already have it; {}
- `thing.mn.seal-stone-deep`: item; in thing.mn16.vault-chest; {'before-take': "in the chest at the lord's feet", 'after-take': 'in the pack until the gate (MN18)'}
- `thing.mn16.bronze-key`: item; at Hesh-Var's belt; {}
- `thing.mn16.burial-book`: item; open on a stand beside the bronze door; {'all': 'lies there; anyone may read it'}
- `thing.mn16.shrine`: activator; against a wall of the yard; {}
- `thing.mn16.vault-door`: door; at the end of the deep halls; {}
- `thing.mn16.vault-chest`: container; at the foot of the lord's tomb in the vault; {}

## Topics
### How do I get to Vorannuhl? (`topic.mn16-way`; stages [10]; not essential)
- Intent: Never-Writes-Twice, asked for the way. Tells: Vorannuhl was built by Velothi, Dunmer who came down out of Morrowind and brought their old gods, and the Knahaten Flu killed every one of them. None of the order has been inside it. Go to Noota Nara first, because the people there hunt round it. The boats go from Thorn by Archon and Inoja, a hundred and thirty gold in all with the rootworm to Tsonac. It is cheaper to walk from Tsonac, and she can say how. Does: sets stage 12.
- May state:
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn16.road`: knows
- The player already knows at stage 10 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist and its scar`: Jal-Veesa's sick Hist and its scar
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there`: Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there
  - `the knight-captain's bronze disc with the mark of Vicrium`: the knight-captain's bronze disc with the mark of Vicrium
  - `the grey paste is a paralysis poison`: the grey paste is a paralysis poison
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priest before the gate`: Sul-Xeeth, the ghost of a priest before the gate
  - `the Diver's Necklace, which lets its wearer breathe water`: the Diver's Necklace, which lets its wearer breathe water
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice

### How do I walk to Noota Nara from Tsonac? (`topic.mn16-on-foot`; stages [12, 15, 17, 20]; not essential)
- Intent: Never-Writes-Twice, asked how to walk it. Tells: the rootworm to Tsonac for twenty-five gold, and then on foot: up from the quay to the market and out by the Thorn Gate, beside the Low Watch, along the road, south once over the river bridge, across a black swamp and up on to the chalk mesa. There is a ruined Dunmer town on the left after the swamp, Kaochalit. It isn't the one they want, and the people in it kill visitors. Go over the top between the smoking jawbone and the white walls of Fort Chalkmoth. Noota Nara is on the lake at the bottom of the far side, inside a fence of burned spears. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn16.sarpa-2)
  - Sneak: sneak-past (npc.mn16.sarpa-2)
  - Sneak: sneak-past (npc.mn16.sarpa-1)
  - Pickpocket: lift-a-key (npc.mn16.hesh-var)
  - One-Handed: fight (npc.mn16.hesh-var)
  - Archery: kill-from-range (npc.mn16.hesh-var)
  - Sneak: sneak-past (npc.mn16.sarpa-1)
  - Pickpocket: lift-a-key (npc.mn16.hesh-var)
  - One-Handed: fight (npc.mn16.hesh-var)
  - Archery: kill-from-range (npc.mn16.hesh-var)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three great towers lie on the slope of the mesa, all fallen the same way, and a fourth still stands beside them.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three great towers lie on the slope of the mesa, all fallen the same way, and a fourth still stands beside them.
- Never-Writes-Twice's knowledge at stage 12:
  - `fact.mn16.road`: knows
- The player already knows at stage 12 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist and its scar`: Jal-Veesa's sick Hist and its scar
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there`: Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there
  - `the knight-captain's bronze disc with the mark of Vicrium`: the knight-captain's bronze disc with the mark of Vicrium
  - `the grey paste is a paralysis poison`: the grey paste is a paralysis poison
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priest before the gate`: Sul-Xeeth, the ghost of a priest before the gate
  - `the Diver's Necklace, which lets its wearer breathe water`: the Diver's Necklace, which lets its wearer breathe water
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice

### (greeting) (`topic.mn16-nwt-between`; stages [12, 15, 17, 20, 30]; not essential)
- Intent: Never-Writes-Twice, to a player still out for the stones. Tells: she asks how many of them the player has now, and wants them brought to her together. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn16.sarpa-2)
  - Sneak: sneak-past (npc.mn16.sarpa-2)
  - Sneak: sneak-past (npc.mn16.sarpa-1)
  - Pickpocket: lift-a-key (npc.mn16.hesh-var)
  - One-Handed: fight (npc.mn16.hesh-var)
  - Archery: kill-from-range (npc.mn16.hesh-var)
  - Sneak: sneak-past (npc.mn16.sarpa-1)
  - Pickpocket: lift-a-key (npc.mn16.hesh-var)
  - One-Handed: fight (npc.mn16.hesh-var)
  - Archery: kill-from-range (npc.mn16.hesh-var)
  - Two-Handed: fight (npc.mn16.wraith-lord)
  - Sneak: sneak-past (npc.mn16.plague-dead-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three great towers lie on the slope of the mesa, all fallen the same way, and a fourth still stands beside them.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three great towers lie on the slope of the mesa, all fallen the same way, and a fourth still stands beside them.
- Never-Writes-Twice's knowledge at stage 12:
  - `fact.mn16.road`: knows
- The player already knows at stage 12 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist and its scar`: Jal-Veesa's sick Hist and its scar
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there`: Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there
  - `the knight-captain's bronze disc with the mark of Vicrium`: the knight-captain's bronze disc with the mark of Vicrium
  - `the grey paste is a paralysis poison`: the grey paste is a paralysis poison
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priest before the gate`: Sul-Xeeth, the ghost of a priest before the gate
  - `the Diver's Necklace, which lets its wearer breathe water`: the Diver's Necklace, which lets its wearer breathe water
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice

### (greeting) (`topic.mn16-nwt-end`; stages [90]; not essential)
- Intent: Never-Writes-Twice, to a player still out for the stones. Tells: she asks how many of them the player has now, and wants them brought to her together. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn16.road`: knows
- The player already knows at stage 90 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist and its scar`: Jal-Veesa's sick Hist and its scar
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there`: Eurydike, a ruined Kothringi hall north-east of Gideon, and the knight-captain's tomb there
  - `the knight-captain's bronze disc with the mark of Vicrium`: the knight-captain's bronze disc with the mark of Vicrium
  - `the grey paste is a paralysis poison`: the grey paste is a paralysis poison
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priest before the gate`: Sul-Xeeth, the ghost of a priest before the gate
  - `the Diver's Necklace, which lets its wearer breathe water`: the Diver's Necklace, which lets its wearer breathe water
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice
  - `fact.mn16.key-at-shrine`: The household hung the key at Mephala's shrine in the yard.
  - `fact.mn16.stone-by-lord`: The seal-stone was laid beside the dead lord of Vorannuhl, behind the bronze door.
  - `fact.mn16.key-on-raider`: The key to Vorannuhl's bronze door is at the belt of Hesh-Var, the leader of four Sarpa raiders camped in the outer yard.
  - `fact.mn16.hollow-tower`: The longest of the fallen towers is hollow. Its broken top lies out on the slope below the yard, and a person can walk in there and come out beside the raiders' fire.
  - `fact.mn16.dead-below`: The household that the flu killed still walks the deep halls, and its lord is behind the bronze door. They attack anyone they see.
  - `fact.mn16.bronze-door`: The deepest hall is shut by a bronze door that opens to one key and that no pick will open.
  - `fact.mn16.road`: Vorannuhl is on the south slope of the mesa, east of Noota Nara, with one tower standing and three lying on the ground.


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

