# Dialogue brief: Hums-the-Long-Note (MN08 Bringing Home a Grave-Stake)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: elder of the Chime-Keepers (npc)
- Factions: none
- Wants: her family's stake raised before the eels have it (place card abandoned-village-m4-m109, hooks)
- Fears: that the songs will die with her before Reeh-Tus has learnt them
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she has the only full memory of the Kothringi songs and one slow pupil to leave them to
- attitude to a stranger: dry
- knows and cares about: the songs; her family; being paid fairly for what she knows
- register: plain; replies sit at the middle of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: she bargains because people have taken songs from Toklea for nothing before

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
- Reeh-Tus: the elder's apprentice, who makes and tunes the town's chimes

## Things lines may name (and only these)
- `thing.mn08.chest`: container; Zul-Etha's drowned street; {'all': 'unlocked'}
- `thing.mn.grave-stake`: item; in thing.mn08.chest; {'after-40': 'with Hums-the-Long-Note'}
- `thing.mn.keystone`: item; carried by the player since MN07; {}

## Topics
### (greeting) (`topic.mn08-elder-meets`; stages [10]; not essential)
- Intent: Hums-the-Long-Note, in the greathouse, to a stranger with a Kothringi keystone on a chain. She leads: she has seen what is hanging on that chain and she knows the carving; she asks where the player got it (more on it is topic.mn08-keystone). Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Hums-the-Long-Note's knowledge at stage 10:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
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

### Do you know this keystone? (`topic.mn08-keystone`; stages [10]; essential: no refusal band)
- Intent: Hums-the-Long-Note. Tells: she knows it. There is a song about that keystone, and the song says what it opens. She will sing it for something in return. Her family's carved grave-stake was on its way home by cart when the carts stopped running, and the carters left it in a chest in their own village, Zul-Etha. The water came up over the street, and the chest is still down there. Go back to Blackrose, take a boat to Mir-Xal for twenty-five gold and walk south-east, over a stream and a green marsh, until three roof peaks stand out of the water. The street is below them. Crocodiles lie on the roofs, and an old bull has the highest. They come for whatever they see. A fisherman from Natai, a village near there, once swam along the bottom in the shade of the houses, and they never came down to him. Bring her the stake and she will tell the player about the keystone. Checks: nothing. Does: sets stage 20.
- May state:
  - `fact.mn08.price`: Hums-the-Long-Note will say what the keystone opens once her family's grave-stake is raised from the chest in the drowned street of Zul-Etha.
  - `fact.mn08.crocodiles`: Crocodiles lie on the roofs over the drowned street, and an old bull lies on the highest. A fisherman once swam along the bottom, in the shade of the houses, and they never came down to him.
  - `fact.mn08.zul-etha-road`: A boat runs from Blackrose to Mir-Xal, and Zul-Etha lies south-east of Mir-Xal, over a stream and a green marsh.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- The way, as a walker meets it (the journal of stage 20 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country east from Toklea: Bucalos (abandoned-village) about 282 m off, on the south side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 62 m wide; then across a blackwater swamp about 17 m wide; then across a blackwater swamp about 16 m wide; then Broken Shell (abandoned-village) about 284 m off, on the south side of the way; not drafted yet: if named, promise it; then Blackrose Prison (prison) about 281 m off, on the north side of the way; not drafted yet: if named, promise it, to Blackrose (city) (628 m); then take the boat from Blackrose to Mir-Xal.
  - The way with most walking: go across country south from Toklea: Bucalos (abandoned-village) about 217 m off, on the west side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 18 m wide; then Lujei Ferry (ferry) about 161 m off, on the west side of the way; not drafted yet: if named, promise it, to Lujei (village) (487 m); then go across country south-west from Lujei: across a blackwater swamp about 62 m wide; then Lujei Ferry (ferry) about 70 m off, on the north-west side of the way; not drafted yet: if named, promise it; then across a green marsh about 25 m wide; then across a blackwater swamp about 17 m wide; then across a stream about 17 m wide, running west, to Mir-Xal (town) (750 m).
  - From Mir-Xal, what its people tell: go across country south-east from Mir-Xal: across a stream about 17 m wide, running west; then across a green marsh about 18 m wide, to Zul-Etha (abandoned-village) (340 m).
- The way, as a walker meets it (the journal of stage 30 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country north-east from Zul-Etha: across a blackwater swamp about 62 m wide; then Natai (village) about 265 m off, on the south-east side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 151 m wide; then Lujei Ferry (ferry) about 130 m off, on the north-west side of the way; not drafted yet: if named, promise it, to Lujei (village) (721 m); then go across country north from Lujei: Lujei Ferry (ferry) about 161 m off, on the west side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 18 m wide; then across a blackwater swamp about 62 m wide; then Bucalos (abandoned-village) about 217 m off, on the west side of the way; not drafted yet: if named, promise it, to Toklea (town, on the water) (487 m).
- Hums-the-Long-Note's knowledge at stage 10:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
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

### (greeting) (`topic.mn08-elder-stranger`; stages [10]; not essential)
- Intent: Hums-the-Long-Note, to a stranger who has come without the keystone. Tells: she asks if the player has come to hear the chimes. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Hums-the-Long-Note's knowledge at stage 10:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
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

### (greeting) (`topic.mn08-elder-waiting`; stages [20]; not essential)
- Intent: Hums-the-Long-Note, while the stake is still in the water. Tells: she asks if the player has been to Zul-Etha yet. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Hums-the-Long-Note's knowledge at stage 20:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 20 (anything else is explained when first named):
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

### (greeting) (`topic.mn08-elder-stake`; stages [30]; not essential)
- Intent: Hums-the-Long-Note, when the player comes in with the grave-stake. She leads: is that what she thinks it is? (its answer is topic.mn08-give-stake). Does: nothing.
- May state:
- Hums-the-Long-Note's knowledge at stage 30:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 30 (anything else is explained when first named):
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

### (greeting) (`topic.mn08-elder-after`; stages [40]; not essential)
- Intent: Hums-the-Long-Note, after the hand-in. Tells: the stake is home, and she will sleep through the next flood. Does: nothing.
- May state:
- Hums-the-Long-Note's knowledge at stage 40:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### (greeting) (`topic.mn08-elder-after-end`; stages [90, 95]; not essential)
- Intent: Hums-the-Long-Note, to a player who has been here before. Tells: she asks if the player has come for another song. Does: nothing.
- May state:
- Hums-the-Long-Note's knowledge at stage 90:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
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

### What is Zul-Etha? (`topic.mn08-zul-etha`; stages [20]; not essential)
- Intent: Hums-the-Long-Note. Tells: carters lived there and hauled the gold trade out of Soulrest. When the trade ended the carts stopped, the people left, and the water came up over the street behind them. Her grandmother's people sent for the stake too late. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- The way, as a walker meets it (the journal of stage 20 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country east from Toklea: Bucalos (abandoned-village) about 282 m off, on the south side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 62 m wide; then across a blackwater swamp about 17 m wide; then across a blackwater swamp about 16 m wide; then Broken Shell (abandoned-village) about 284 m off, on the south side of the way; not drafted yet: if named, promise it; then Blackrose Prison (prison) about 281 m off, on the north side of the way; not drafted yet: if named, promise it, to Blackrose (city) (628 m); then take the boat from Blackrose to Mir-Xal.
  - The way with most walking: go across country south from Toklea: Bucalos (abandoned-village) about 217 m off, on the west side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 18 m wide; then Lujei Ferry (ferry) about 161 m off, on the west side of the way; not drafted yet: if named, promise it, to Lujei (village) (487 m); then go across country south-west from Lujei: across a blackwater swamp about 62 m wide; then Lujei Ferry (ferry) about 70 m off, on the north-west side of the way; not drafted yet: if named, promise it; then across a green marsh about 25 m wide; then across a blackwater swamp about 17 m wide; then across a stream about 17 m wide, running west, to Mir-Xal (town) (750 m).
  - From Mir-Xal, what its people tell: go across country south-east from Mir-Xal: across a stream about 17 m wide, running west; then across a green marsh about 18 m wide, to Zul-Etha (abandoned-village) (340 m).
- Hums-the-Long-Note's knowledge at stage 20:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 20 (anything else is explained when first named):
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

### How do I get past the crocodiles? (`topic.mn08-crocodiles`; stages [20]; not essential)
- Intent: Hums-the-Long-Note, asked how to get past the crocodiles. Tells: she is no hunter, but she has heard how others managed. An archer can stand off and shoot at them on the roofs. A mage of Blackrose once walked in among them with a calming spell and they shut their eyes, all but the old bull. The fisherman went in quietly at the far end of the street and swam along the bottom. The bull is much the oldest of them and he does not give up. Does: nothing.
- May state:
  - `fact.mn08.crocodiles`: Crocodiles lie on the roofs over the drowned street, and an old bull lies on the highest. A fisherman once swam along the bottom, in the shade of the houses, and they never came down to him.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Hums-the-Long-Note's knowledge at stage 20:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 20 (anything else is explained when first named):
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

### What is a grave-stake? (`topic.mn08-grave-stake`; stages [20, 40]; not essential)
- Intent: Hums-the-Long-Note. Tells: an Argonian's body is pinned down in the mud with a stake, so that a flood can't lift it, and the dead one's whole story is carved on it. If a stake comes loose the body gets up, as a bog blight. Hers is for the first of her family to settle in Toklea after the flu. All her life they have piled stones on that grave instead, and every flood she lies awake. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Hums-the-Long-Note's knowledge at stage 20:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 20 (anything else is explained when first named):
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

### Here is your family's grave-stake. (`topic.mn08-give-stake`; stages [30]; essential: no refusal band)
- Intent: Hums-the-Long-Note, given the stake. Tells: she thanks the player. The water has worn the carving nearly smooth, but her fingers can still read it. She pays what she owes. The keystone opens the tomb of the knight-captain at Eurydike, a ruined Kothringi hall a short walk north-east of Gideon. His knights were the last to guard the old kings' road to the Root. In the song he is buried with the thing that marked the way. Checks: the player has the grave-stake. Does: sets stage 40, whose start takes the stake.
- May state:
  - `fact.mn08.tomb`: The keystone opens the tomb of the knight-captain at Eurydike. The Kothringi knights of Gideon were the last to guard the kings' road to the Root.
- The way, as a walker meets it (the journal of stage 40 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country east from Toklea: Bucalos (abandoned-village) about 282 m off, on the south side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 62 m wide; then across a blackwater swamp about 17 m wide; then across a blackwater swamp about 16 m wide; then Broken Shell (abandoned-village) about 284 m off, on the south side of the way; not drafted yet: if named, promise it; then Blackrose Prison (prison) about 281 m off, on the north side of the way; not drafted yet: if named, promise it, to Blackrose (city) (628 m); then take the boat from Blackrose to Korydon; then take the rootworm from Korydon to Helstrom.
  - The way with most walking: go across country north-east from Toklea: Bucalos (abandoned-village) about 282 m off, on the south-east side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 62 m wide; then across a blackwater swamp about 24 m wide, to Three Caps (outpost) (665 m); then go across country north from Three Caps: across a blackwater swamp about 62 m wide; then across a blackwater swamp about 20 m wide, to Korydon (town) (419 m); then take the rootworm from Korydon to Helstrom.
- Hums-the-Long-Note's knowledge at stage 30:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 30 (anything else is explained when first named):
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

### Who were the knights of Gideon? (`topic.mn08-knights`; stages [40]; not essential)
- Intent: Hums-the-Long-Note. Tells: Kothringi who served in Gideon's garrison in the Second Era. Under that duty they had an older one, to guard the priest-kings' road to the Root. The flu killed them in their own hall along with everyone else, and people say that they still walk it. Does: nothing.
- May state:
- Hums-the-Long-Note's knowledge at stage 40:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 40 (anything else is explained when first named):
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

### Who were the knights of Gideon? (`topic.mn08-knights-end`; stages [90]; not essential)
- Intent: Hums-the-Long-Note. Tells: Kothringi who served in Gideon's garrison in the Second Era. Under that duty they had an older one, to guard the priest-kings' road to the Root. The flu killed them in their own hall along with everyone else, and people say that they still walk it. Does: nothing.
- May state:
- Hums-the-Long-Note's knowledge at stage 90:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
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

### Who are you? (`topic.mn08-elder-who`; stages [20, 40]; not essential)
- Intent: Hums-the-Long-Note, elder of the Chime-Keepers. Tells: the Kothringi wrote little down and put what they knew into songs and into the notes of their chimes. She learnt all the songs that are left. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Hums-the-Long-Note's knowledge at stage 20:
  - `fact.mn08.price`: knows
  - `fact.mn08.tomb`: knows
  - `fact.mn08.crocodiles`: knows
  - `fact.mn08.zul-etha-road`: knows
  - `fact.mn08.knights-near-gideon`: knows
- The player already knows at stage 20 (anything else is explained when first named):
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


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

