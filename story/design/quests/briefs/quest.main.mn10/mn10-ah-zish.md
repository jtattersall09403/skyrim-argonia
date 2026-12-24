# Dialogue brief: Ah-Zish (MN10 Down into Vicrium)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, male; Outfit: unknown

## What the player cannot see
- Role: gallery-boss of Vicrium (npc)
- Factions: none
- Wants: no one else killed in the lower galleries
- Fears: another roof fall
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: he buried two of his men when the roof fell and still goes over the timbers every night
- attitude to a stranger: curt
- knows and cares about: his miners; sound timbers; not being hurried
- register: brisk; replies sit at the short end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: he refuses before he is asked because the last man he said yes to died

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
- Never-Writes-Twice: the order's officer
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
### (greeting) (`topic.mn10-boss-meets`; stages [10]; not essential)
- Intent: Ah-Zish, beside the timber door. He leads: the galleries behind this door are shut and nobody goes in. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Ah-Zish's knowledge at stage 10:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### I'm looking for the knights' old strongbox. (`topic.mn10-door`; stages [10]; essential: no refusal band)
- Intent: Ah-Zish. Tells: there is an old strongbox at the deepest end of the lower galleries, or there was, but the player can't go in. A roof fall killed two men down there and he put this timber door across it himself. No pick opens it, and the only key is on his belt. Lately he hears voices behind it. Smugglers, he thinks, come in by the old adit on the creek bank below the headframe, and he wishes them joy of it, because it is flooded and the crocodiles nest there. If the player means to go in regardless, he wants a hundred gold for the key, for the two widows. Checks: nothing. Does: sets stage 15.
- May state:
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Ah-Zish's knowledge at stage 10:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### (greeting) (`topic.mn10-boss-waiting`; stages [15]; not essential)
- Intent: Ah-Zish, with the price of the key still open. Tells: he asks if the player still wants to go in there. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Ah-Zish's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### I want the key to the lower galleries. (`topic.mn10-key`; stages [15]; not essential)
- Intent: Ah-Zish, asked for the key. Tells: a hundred gold, or a good reason why he should risk burying a third. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Ah-Zish's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### (Persuade) If smugglers are under your feet, better I clear them than your miners. (`topic.mn10-persuade`; stages [15]; not essential)
- Intent: Ah-Zish, talked round. Tells: better the player than one of his; he gives the key. Checks: Speech 40. Does: gives thing.mn10.door-key.
- May state:
- Saying the line does: giveItem ['thing.mn10.door-key', 1]; setFlag ['flag.mn10.key-given', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Ah-Zish's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### Here is a hundred gold for the key. (100 gold) (`topic.mn10-pay`; stages [15]; not essential)
- Intent: Ah-Zish. Tells: he takes the hundred gold for the widows and gives the key. Checks: 100 gold. Does: takes 100 gold, gives thing.mn10.door-key.
- May state:
- Saying the line does: takeGold 100; giveItem ['thing.mn10.door-key', 1]; setFlag ['flag.mn10.key-given', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Ah-Zish's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### Who are you? (`topic.mn10-ah-zish-who`; stages [15]; not essential)
- Intent: Ah-Zish, gallery-boss of Vicrium. Tells: he has worked these galleries since he could carry a basket. His miners are clay-diggers of the hills and families from Seafalls. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Ah-Zish's knowledge at stage 15:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### (greeting) (`topic.mn10-boss-end`; stages [20, 30, 40, 41]; not essential)
- Intent: Ah-Zish, to a player who has been here before. Tells: he is busy with the timbers. Does: nothing.
- May state:
- Ah-Zish's knowledge at stage 20:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

### (greeting) (`topic.mn10-boss-late`; stages [90, 95, 96]; not essential)
- Intent: Ah-Zish, to a player who has been here before. Tells: he asks them to mind their head. Does: nothing.
- May state:
- Ah-Zish's knowledge at stage 90:
  - `fact.mn10.door`: knows
  - `fact.mn10.adit`: suspects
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

