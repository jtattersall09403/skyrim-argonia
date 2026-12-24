# Dialogue brief: Tar-Weska (MN10 Down into Vicrium)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: a miner of Vicrium who works the headframe (npc)
- Factions: none
- Wants: the smugglers out from under the mine
- Fears: unknown
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she hauls clay up all day and hears everything that is said at the shaft
- attitude to a stranger: warm
- knows and cares about: her mates below; her pay; gossip
- register: plain; replies sit at the middle of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: she talks because the headframe is dull work

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
- Never-Writes-Twice: the order's officer
- Ah-Zish: gallery-boss of Vicrium

## Things lines may name (and only these)
- `thing.mn10.timber-door`: door; the upper galleries' far end; {}
- `thing.mn10.door-key`: item; on Ah-Zish; {}
- `thing.mn10.adit`: door; the creek bank below the headframe; {}
- `thing.mn10.strongbox`: container; past the smugglers in the lower galleries; {}
- `thing.mn.parchment-map`: item; in thing.mn10.strongbox; {}
- `thing.mn10.rapier`: item; new: a copy of New Armoury's Copper-edged Rapier (021294:ArgoniaNewWorld.esm) under our name; {}
- `thing.mn10.staff`: item; new: a copy of New Armoury's Copper-edged Quarterstaff (0212AD:ArgoniaNewWorld.esm) under our name; {}

## Topics
### (greeting) (`topic.mn10-miner-meets`; stages [10, 15]; not essential)
- Intent: Tar-Weska, at the headframe. She leads: visitors want Ah-Zish; he is inside, at the far end of the galleries, beside the timber door. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Tar-Weska's knowledge at stage 10:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: knows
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

### (greeting) (`topic.mn10-miner-alone`; stages [15, 16]; not essential)
- Intent: Tar-Weska, after Ah-Zish's death. She leads: Ah-Zish is dead, and she does not know who gives the orders now. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Tar-Weska's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: knows
- The player already knows at stage 15 (anything else is explained when first named):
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

### What is behind the timber door? (`topic.mn10-miner-below`; stages [15, 16]; not essential)
- Intent: Tar-Weska. Tells: two of them died back there in a roof fall, so Ah-Zish put in the timber door, and he always had its key on his belt. She has heard voices behind it since. They must be smugglers, who got in by the old adit on the creek bank below the headframe; it is flooded, and crocodiles nest in it. The knights' old strongbox is at the deepest end. Does: nothing.
- May state:
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Tar-Weska's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: knows
- The player already knows at stage 15 (anything else is explained when first named):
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

### (greeting) (`topic.mn10-miner-end`; stages [20, 30, 40, 41]; not essential)
- Intent: Tar-Weska, to a player who has been here before. Tells: she grumbles about the weight of wet clay. Does: nothing.
- May state:
- Tar-Weska's knowledge at stage 20:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: knows
- The player already knows at stage 20 (anything else is explained when first named):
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

### Who are you? (`topic.mn10-miner-who`; stages [10, 15, 16]; not essential)
- Intent: Tar-Weska. Tells: she hauls ochre and alum up the headframe, from first light until her arms give out. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Tar-Weska's knowledge at stage 10:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: knows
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

### (greeting) (`topic.mn10-miner-late`; stages [90, 95, 96]; not essential)
- Intent: Tar-Weska, to a player who has been here before. Tells: she asks if the player has come to do some of the hauling. Does: nothing.
- May state:
- Tar-Weska's knowledge at stage 90:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: knows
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


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

