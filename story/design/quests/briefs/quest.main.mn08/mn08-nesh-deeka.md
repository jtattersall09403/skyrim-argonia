# Dialogue brief: Nesh-Deeka (MN08 Bringing Home a Grave-Stake)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the Toh-Reel-Ka's handler at Helstrom (npc)
- Factions: none
- Wants: to know what the keystone opens before the Unbound do
- Fears: unknown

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
- Hums-the-Long-Note: elder of the Chime-Keepers
- Reeh-Tus: the elder's apprentice, who makes and tunes the town's chimes

## Things lines may name (and only these)
- `thing.mn08.chest`: container; Zul-Etha's drowned street; {'all': 'unlocked'}
- `thing.mn.grave-stake`: item; in thing.mn08.chest; {'after-40': 'with Hums-the-Long-Note'}
- `thing.mn.keystone`: item; carried by the player since MN07; {}

## Topics
### How do I reach the Chime-Keepers of Toklea? (`topic.mn08-way`; stages [0]; essential: no refusal band)
- Intent: Nesh-Deeka, in the Runners' Room, once the keystone has been read as Kothringi (MN07 at 90). Tells: Toklea is a town of Chime-Keepers west of Blackrose. Show the keystone to their elder, Hums-the-Long-Note, and find out what it opens. She will be in the old Kothringi greathouse in the middle of the town, with Reeh-Tus, an apprentice who is learning the songs from her. The Unbound want whatever is behind it as much as the order does. To get there, ride Cheeval-Xu's rootworm to Korydon for twenty-five gold, take a boat from Korydon to Blackrose for fifteen, then go west from Blackrose over three channels of black water, of which the second is the widest. The player will know the town by the round stone footings it stands on, where the river forks, and by the chimes hanging from every roof. Checks: nothing. Does: sets stage 10.
- May state:
  - `fact.mn07.chime-keepers`: fact.mn07.chime-keepers
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Korydon; then take the boat from Korydon to Blackrose; then go across country west from Blackrose: Blackrose Prison (prison) about 277 m off, on the north side of the way; not drafted yet: if named, promise it; then Broken Shell (abandoned-village) about 284 m off, on the south side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 16 m wide; then across a blackwater swamp about 62 m wide; then across a blackwater swamp about 17 m wide; then Bucalos (abandoned-village) about 283 m off, on the south side of the way; not drafted yet: if named, promise it, to Toklea (town, on the water) (628 m).
  - The way with most walking: take the rootworm from Helstrom to Korydon; then go across country south from Korydon: across a blackwater swamp about 62 m wide; then across a blackwater swamp about 20 m wide, to Three Caps (outpost) (419 m); then go across country south-west from Three Caps: across a blackwater swamp about 24 m wide; then across a blackwater swamp about 62 m wide; then Bucalos (abandoned-village) about 282 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Toklea (town, on the water) (665 m).
- Nesh-Deeka's knowledge at stage 0:
  - `fact.mn08.diggers`: knows
- The player already knows at stage 0 (anything else is explained when first named):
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

### What is Toklea? (`topic.mn08-toklea`; stages [10, 20, 30]; not essential)
- Intent: Nesh-Deeka. Tells: a small trading town at a river fork, orderly and quiet apart from the chimes. The Kothringi built its footings, and the Argonians who settled there after the flu left the name as it was. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Korydon; then take the boat from Korydon to Blackrose; then go across country west from Blackrose: Blackrose Prison (prison) about 277 m off, on the north side of the way; not drafted yet: if named, promise it; then Broken Shell (abandoned-village) about 284 m off, on the south side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 16 m wide; then across a blackwater swamp about 62 m wide; then across a blackwater swamp about 17 m wide; then Bucalos (abandoned-village) about 283 m off, on the south side of the way; not drafted yet: if named, promise it, to Toklea (town, on the water) (628 m).
  - The way with most walking: take the rootworm from Helstrom to Korydon; then go across country south from Korydon: across a blackwater swamp about 62 m wide; then across a blackwater swamp about 20 m wide, to Three Caps (outpost) (419 m); then go across country south-west from Three Caps: across a blackwater swamp about 24 m wide; then across a blackwater swamp about 62 m wide; then Bucalos (abandoned-village) about 282 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Toklea (town, on the water) (665 m).
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn08.diggers`: knows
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

### (greeting) (`topic.mn08-nesh-waiting`; stages [10, 20, 30]; not essential)
- Intent: Nesh-Deeka, while the keystone's meaning is not yet known. Tells: she asks whether the Chime-Keepers' elder has said what the keystone opens. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn08.diggers`: knows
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

### (greeting) (`topic.mn08-nesh-back`; stages [40]; not essential)
- Intent: Nesh-Deeka, when the player comes back from Toklea with the answer. She leads: she asks what the elder said about the keystone (its answer is topic.mn08-report). Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 40:
  - `fact.mn08.diggers`: knows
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

### (greeting) (`topic.mn08-nesh-back-dead`; stages [45]; not essential)
- Intent: Nesh-Deeka, when the player comes back and the elder is dead. She leads: she can see that something went wrong in Toklea and asks what (its answer is topic.mn08-report-dead). Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 45:
  - `fact.mn08.diggers`: knows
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

### (greeting) (`topic.mn08-nesh-after`; stages [90]; not essential)
- Intent: Nesh-Deeka, once the player has reported. Tells: Eurydike will not stay quiet for long with the Unbound asking after it. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn08.diggers`: knows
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

### The keystone opens a knight-captain's tomb at Eurydike. (`topic.mn08-report`; stages [40]; essential: no refusal band)
- Intent: Nesh-Deeka, told that the keystone opens the knight-captain's tomb. Tells: good, and the player must be quick, because the Unbound have been asking Gideon's diggers about Eurydike. She says it as a thing she simply knows. She pays a hundred gold and marks Eurydike on the player's map. Checks: nothing. Does: gives a hundred gold, sets stage 90.
- May state:
  - `fact.mn08.tomb`: The keystone opens the tomb of the knight-captain at Eurydike. The Kothringi knights of Gideon were the last to guard the kings' road to the Root.
  - `fact.mn08.diggers`: The Unbound have been asking Gideon's diggers about Eurydike.
- Saying the line does: giveGold 100
- Nesh-Deeka's knowledge at stage 40:
  - `fact.mn08.diggers`: knows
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

### The elder of the Chime-Keepers is dead. (`topic.mn08-report-dead`; stages [45]; essential: no refusal band)
- Intent: Nesh-Deeka, told that the elder is dead. Tells: that is a loss to more than the order. She can fill in a part of it herself: the Unbound have been asking Gideon's diggers about Eurydike, a ruin where the Kothringi knights of Gideon are buried, and a Kothringi keystone must be for a door in there. She says it as a thing she simply knows. She marks it on the player's map and tells them to be quick. There is no pay, because the order was to bring back what the elder knew. Checks: nothing. Does: sets stage 90.
- May state:
  - `fact.mn08.diggers`: The Unbound have been asking Gideon's diggers about Eurydike.
- Nesh-Deeka's knowledge at stage 45:
  - `fact.mn08.diggers`: knows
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

### How did you know that? (`topic.mn-how-she-knows`; stages [90]; not essential)
- Intent: Nesh-Deeka, asked how she knew where the Unbound have or have not been. Tells: "We listen." She says no more and asks about the player's road. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn08.diggers`: knows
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

### Remind me what we are hunting, and why. (`topic.mn-the-hunt`; stages [10, 20, 30]; not essential)
- Intent: Nesh-Deeka, her row on the shared topic. Tells: the hunt is for the Eye of Argonia, the jewel cut by the old priest-kings from Hist amber (the trees no longer make solid sap); it lies at the Root, the place under the sea where the roots of every Hist meet, behind a gate the last king sealed; used where it sits it can heal every sick tree. The Unbound drain sap for a draught strong enough to kill the beast that guards the Root, so they mean to reach it first; the order's aim is to find the Root before them and have the player use the Eye there. So far: the wreck of the Pale Harvest gave up a Kothringi keystone, and whatever it opens is the next step. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (npc.mn08.crocodiles-1)
  - One-Handed: fight (npc.mn08.bull)
  - Illusion: calm (npc.mn08.crocodiles-1)
  - Sneak: sneak-past (npc.mn08.crocodiles-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: Toklea is a town of round stone footings where a river forks, with tin and copper chimes hanging from every eave. The greathouse is the old Kothringi hall in the middle.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: three roof peaks and one leaning platform stand out of green water, in line with the posts of a lane. The chest lies on the bed of the street below them.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn08.diggers`: knows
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


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

