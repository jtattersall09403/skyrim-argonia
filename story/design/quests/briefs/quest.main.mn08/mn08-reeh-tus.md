# Dialogue brief: Reeh-Tus (MN08 Bringing Home a Grave-Stake)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, male; Outfit: unknown

## What the player cannot see
- Role: the elder's apprentice, who makes and tunes the town's chimes (npc)
- Factions: none
- Wants: to learn the last songs while the elder can still sing them
- Fears: unknown
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: he is good with metal and slow with songs, and he knows it
- attitude to a stranger: friendly
- knows and cares about: his chimes; the elder
- register: brisk; replies sit at the short end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: he talks to strangers gladly because the elder rarely lets him finish

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Hums-the-Long-Note: elder of the Chime-Keepers
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom

## Things lines may name (and only these)
- `thing.mn08.chest`: container; Zul-Etha's drowned street; {'all': 'unlocked'}
- `thing.mn.grave-stake`: item; in thing.mn08.chest; {'after-40': 'with Hums-the-Long-Note'}
- `thing.mn.keystone`: item; carried by the player since MN07; {}

## Topics
### (greeting) (`topic.mn08-apprentice-meets`; stages [10, 20, 30, 40]; not essential)
- Intent: Reeh-Tus, at his bench in the greathouse. Tells: if the player has come about songs, Hums-the-Long-Note is the one to ask; if it is about chimes, he is. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Reeh-Tus's knowledge at stage 10:
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 10 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars`: Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest

### (greeting) (`topic.mn08-apprentice-alone`; stages [45]; not essential)
- Intent: Reeh-Tus, after the elder's death. He leads: she is dead, and half her songs were never sung to him; if the player has brought her family's stake he will see that it goes on the grave; he asks what they want here. Does: nothing.
- May state:
- Reeh-Tus's knowledge at stage 45:
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 45 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars`: Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `fact.mn07.chime-keepers`: fact.mn07.chime-keepers
  - `fact.mn08.price`: Hums-the-Long-Note will say what the keystone opens once her family's grave-stake is raised from the chest in the drowned street of Zul-Etha.
  - `fact.mn08.crocodiles`: Crocodiles lie on the roofs over the drowned street, and an old bull lies on the highest. A fisherman once swam along the bottom, in the shade of the houses, and they never came down to him.
  - `fact.mn08.zul-etha-road`: A boat runs from Blackrose to Mir-Xal, and Zul-Etha lies south-east of Mir-Xal, over a stream and a green marsh.
  - `fact.mn08.tomb`: The keystone opens the tomb of the knight-captain at Eurydike. The Kothringi knights of Gideon were the last to guard the kings' road to the Root.

### (greeting) (`topic.mn08-apprentice-end`; stages [90, 95]; not essential)
- Intent: Reeh-Tus, to a player who has been here before. Tells: he is busy with a chime that will not come true to its note. Does: nothing.
- May state:
- Reeh-Tus's knowledge at stage 90:
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 90 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars`: Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `fact.mn07.chime-keepers`: fact.mn07.chime-keepers
  - `fact.mn08.price`: Hums-the-Long-Note will say what the keystone opens once her family's grave-stake is raised from the chest in the drowned street of Zul-Etha.
  - `fact.mn08.crocodiles`: Crocodiles lie on the roofs over the drowned street, and an old bull lies on the highest. A fisherman once swam along the bottom, in the shade of the houses, and they never came down to him.
  - `fact.mn08.zul-etha-road`: A boat runs from Blackrose to Mir-Xal, and Zul-Etha lies south-east of Mir-Xal, over a stream and a green marsh.
  - `fact.mn08.tomb`: The keystone opens the tomb of the knight-captain at Eurydike. The Kothringi knights of Gideon were the last to guard the kings' road to the Root.

### Who are you? (`topic.mn08-apprentice-who`; stages [10, 20, 30, 40, 45]; not essential)
- Intent: Reeh-Tus, a chime-maker. Tells: he makes and mends the town's chimes in tin and copper, and he was taken on to learn the songs as well, which is harder. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Reeh-Tus's knowledge at stage 10:
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 10 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars`: Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest

### Do you know this keystone? (`topic.mn08-apprentice-door`; stages [45]; not essential)
- Intent: Reeh-Tus, shown the keystone after the elder's death. Tells: he never learnt that song through. He remembers one line of it: the stone was carved for a door near Gideon, where the knights lie. Does: nothing.
- May state:
  - `fact.mn08.knights-near-gideon`: The keystone was carved for a door near Gideon, where the knights lie.
- Reeh-Tus's knowledge at stage 45:
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 45 (anything else is explained when first named):
  - `the Hist`: the Hist
  - `the Toh-Reel-Ka`: the Toh-Reel-Ka
  - `the Xeech-Leel`: the Xeech-Leel
  - `the Unbound`: the Unbound
  - `the Eye of Argonia`: the Eye of Argonia
  - `the Root`: the Root
  - `Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer`: Nesh-Deeka in the Runners' Room of Helstrom's Xanmeer
  - `the rootworm and Cheeval-Xu`: the rootworm and Cheeval-Xu
  - `Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars`: Jal-Veesa's sick Hist, its scar and Weeltul's knotted jars
  - `the grey paste in the scars`: the grey paste in the scars
  - `the Kothringi keystone from the Pale Harvest`: the Kothringi keystone from the Pale Harvest
  - `fact.mn07.chime-keepers`: fact.mn07.chime-keepers
  - `fact.mn08.price`: Hums-the-Long-Note will say what the keystone opens once her family's grave-stake is raised from the chest in the drowned street of Zul-Etha.
  - `fact.mn08.crocodiles`: Crocodiles lie on the roofs over the drowned street, and an old bull lies on the highest. A fisherman once swam along the bottom, in the shade of the houses, and they never came down to him.
  - `fact.mn08.zul-etha-road`: A boat runs from Blackrose to Mir-Xal, and Zul-Etha lies south-east of Mir-Xal, over a stream and a green marsh.
  - `fact.mn08.tomb`: The keystone opens the tomb of the knight-captain at Eurydike. The Kothringi knights of Gideon were the last to guard the kings' road to the Root.


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

