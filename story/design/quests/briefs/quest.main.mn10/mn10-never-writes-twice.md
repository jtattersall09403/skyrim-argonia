# Dialogue brief: Never-Writes-Twice (MN10 Down into Vicrium)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the order's officer (npc)
- Factions: none
- Wants: that no tree or anyone allied with one can make another Umbriel (plot §4)
- Fears: Cuts-the-Old-Knot, because she knows what the cellar holds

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
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
- Ah-Zish: gallery-boss of Vicrium
- Tar-Weska: a miner of Vicrium who works the headframe

## Things lines may name (and only these)
- `thing.mn10.timber-door`: door; the upper galleries' far end; {}
- `thing.mn10.door-key`: item; on Ah-Zish; {}
- `thing.mn10.adit`: door; the creek bank below the headframe; {}
- `thing.mn10.strongbox`: container; past the smugglers in the lower galleries; {}
- `thing.mn.parchment-map`: item; in thing.mn10.strongbox; {}
- `thing.mn10.rapier`: item; new: a copy of New Armoury's Copper-edged Rapier (021294:ArgoniaNewWorld.esm) under our name; {}
- `thing.mn10.staff`: item; new: a copy of New Armoury's Copper-edged Quarterstaff (0212AD:ArgoniaNewWorld.esm) under our name; {}

## Topics
### (greeting) (`topic.mn10-nwt-first`; stages [40, 41]; not essential)
- Intent: Never-Writes-Twice, at the back desk of the Runners' Room. She leads: so this is the one who found the map; she holds out her hand for it. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 40:
  - `fact.mn10.grey-tooth`: knows
  - `fact.mn10.lie`: hides: the truth is t4
- The player already knows at stage 40 (anything else is explained when first named):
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### Nesh-Deeka says that I report to you now. Here is the map. (`topic.mn10-nwt-meet`; stages [40, 41]; essential: no refusal band)
- Intent: Never-Writes-Twice, shown the map. Tells: she looks at it once and gives it back. The crag is the Grey Tooth, a seamark on Skeith Isle off the east coast, and the player will be going there. Then, unasked, she gives a warning about the leader of the Unbound. Cuts-the-Old-Knot was once one of the order. She drank too much sap, went mad, and killed the people who were set to watch over her. If the player meets her, they should not listen to a word. Checks: nothing. Does: sets stage 90.
- May state:
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.grey-tooth`: The crag is the Grey Tooth, the seamark of Skeith Isle.
  - `fact.mn10.lie`: Never-Writes-Twice says that Cuts-the-Old-Knot was one of the Toh-Reel-Ka, who went mad on sap and killed the people set to watch over her.
- Never-Writes-Twice's knowledge at stage 40:
  - `fact.mn10.grey-tooth`: knows
  - `fact.mn10.lie`: hides: the truth is t4
- The player already knows at stage 40 (anything else is explained when first named):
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### (greeting) (`topic.mn10-nwt-after`; stages [90]; not essential)
- Intent: Never-Writes-Twice, once the map has been read. Tells: she asks if the player is ready to go to Skeith Isle. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn10.grey-tooth`: knows
  - `fact.mn10.lie`: hides: the truth is t4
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### Who are you? (`topic.mn10-nwt-who`; stages [90]; not essential)
- Intent: Never-Writes-Twice, an officer of the Toh-Reel-Ka. Tells: she says a thing once and does not write it down, which is where the name comes from. She served for many years at Fort Chalkmoth, a fort of the Archwardens, the soldiers who man the marsh's old forts. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn10.grey-tooth`: knows
  - `fact.mn10.lie`: hides: the truth is t4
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### Tell me about Cuts-the-Old-Knot. (`topic.mn-cuts-the-old-knot`; stages [90]; not essential)
- Intent: Never-Writes-Twice, her own row on the shared topic. Tells: the same account, a little shorter: she drank sap until she could not tell the tree's dreams from her own, she killed her minders and ran, and the Unbound have followed her ever since. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn10.grey-tooth`: knows
  - `fact.mn10.lie`: hides: the truth is t4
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### (greeting) (`topic.mn10-nwt-early`; stages [0, 10, 15, 16, 20, 30]; not essential)
- Intent: Never-Writes-Twice, at the back desk, to a player whom she has not been told to deal with. Tells: Nesh-Deeka gives the player's orders, over at the table. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Never-Writes-Twice's knowledge at stage 0:
  - `fact.mn10.grey-tooth`: knows
  - `fact.mn10.lie`: hides: the truth is t4
- The player already knows at stage 0 (anything else is explained when first named):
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


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

