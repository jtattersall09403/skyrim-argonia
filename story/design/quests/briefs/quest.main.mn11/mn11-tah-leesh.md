# Dialogue brief: Tah-Leesh (MN11 The Grey Tooth)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, male; Outfit: unknown

## What the player cannot see
- Role: a young scout of the Unbound, tribeless (npc)
- Factions: none
- Wants: to live, and to be carried off the beach
- Fears: the order's people, who he has been told keep people in a cellar
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: he has lain here with a broken leg since the others left him, and he can hear them inside
- attitude to a stranger: civil
- knows and cares about: getting off this beach; being told that he did well
- register: careful; replies sit at the middle to long end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: he answers quickly because he thinks that silence will get him killed

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Never-Writes-Twice: the order's officer
- Collector's Hireling: one of the Collector's three hired men

## Things lines may name (and only these)
- `thing.mn.collector-rubbing`: item; on a crate beside the empty niche in the Grey Tooth Cave; {'all': 'in the cave until taken; reading it moves the quest'}
- `thing.mn.marker-stone`: item; in thing.mn.ballast-crate; {'before-90': 'in the crate or carried', 'after-90': 'with Never-Writes-Twice'}
- `thing.mn.ballast-crate`: container; in the Stormwidow's hold, among the other ballast crates, past the scouts' fire; {}
- `thing.mn.seal-recipe`: item; in thing.mn11.scout-pack; {}
- `thing.mn11.scout-scrap`: item; carried by Tah-Leesh; {}
- `thing.mn11.scout-pack`: container; beside the scouts' fire in the Stormwidow's hold; {'all': 'unlocked; three bottles of paralysis poison, imp stool and canis root in it with the recipe'}

## Topics
### (greeting) (`topic.mn11-scout-meets`; stages [10, 20, 30]; not essential)
- Intent: Tah-Leesh, on the sand below the bow. He leads: he can't stand and he hasn't got a weapon, so please don't. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn.vanin-hireling-1)
  - Sneak: sneak-past (npc.mn.vanin-hireling-1)
  - One-Handed: fight (npc.mn.unbound-scout-1)
  - Sneak: sneak-past (npc.mn.unbound-scout-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one tall grey crag, smooth-sided, leans over the whole isle like a bad tooth. The goat-path climbs its south face from a campfire. The cave is high in the north face, along a ledge from the goat-path.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a ship lies on the beach south of the landing with her hull half buried in grey sand. The door into her hold is in the side of the hull.
- Tah-Leesh's knowledge at stage 10:
  - `fact.mn11.scouts-search`: knows
  - `fact.mn11.cellar-words`: knows
  - `fact.mn11.recipe`: suspects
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

### Who are you? (`topic.mn11-scout-who`; stages [10, 20]; not essential)
- Intent: Tah-Leesh. Tells: he is a scout of the Unbound. Four of them were sent to search the ballast in this wreck for a stone. He went through a rotten deck and broke his leg, and the others put him out here because of the noise he was making. Does: nothing.
- May state:
  - `fact.mn11.scouts-search`: Unbound scouts camp in the Stormwidow's sand-filled hold and search its ballast crates.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn.vanin-hireling-1)
  - Sneak: sneak-past (npc.mn.vanin-hireling-1)
  - One-Handed: fight (npc.mn.unbound-scout-1)
  - Sneak: sneak-past (npc.mn.unbound-scout-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one tall grey crag, smooth-sided, leans over the whole isle like a bad tooth. The goat-path climbs its south face from a campfire. The cave is high in the north face, along a ledge from the goat-path.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a ship lies on the beach south of the landing with her hull half buried in grey sand. The door into her hold is in the side of the hull.
- Tah-Leesh's knowledge at stage 10:
  - `fact.mn11.scouts-search`: knows
  - `fact.mn11.cellar-words`: knows
  - `fact.mn11.recipe`: suspects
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

### Why did your people want this stone? (`topic.mn11-scout-words`; stages [30]; essential: no refusal band)
- Intent: Tah-Leesh, shown that the player has the stone. Tells: then he can stop hoping that the others find it. His name is Tah-Leesh. He was only told that it shows where the Root is. He guesses that the player serves the Toh-Reel-Ka, because the order is the only other one looking. There is a thing that Cuts-the-Old-Knot says about people like the player: whoever serves the Toh-Reel-Ka should ask what moans in the cellar of Fort Chalkmoth. She says it whenever the order comes up. He never dared ask her what it means. Checks: the player has the stone. Does: sets stage 40.
- May state:
  - `fact.mn11.cellar-words`: Cuts-the-Old-Knot says that whoever serves the Toh-Reel-Ka should ask what moans in the cellar of Fort Chalkmoth.
  - `fact.mn11.scouts-search`: Unbound scouts camp in the Stormwidow's sand-filled hold and search its ballast crates.
- Tah-Leesh's knowledge at stage 30:
  - `fact.mn11.scouts-search`: knows
  - `fact.mn11.cellar-words`: knows
  - `fact.mn11.recipe`: suspects
- The player already knows at stage 30 (anything else is explained when first named):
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
  - `fact.mn11.collector-men`: The Collector's hired men camp at the foot of the Grey Tooth's goat-path and dig in the small cave on its north face.
  - `fact.mn11.skeith-road`: Boats run from Thorn to Archon, from Archon to Arorha, and from Arorha to the south-west beach of Skeith Isle. The Grey Tooth stands inland to the east of that beach, and smugglers camp above it.
  - `fact.mn11.stone-to-ship`: The stone that stood in the cave's niche was carried off to the Stormwidow by her captain's order.
  - `fact.mn11.wreck-where`: The Stormwidow lies beached on the south-west shore of Skeith Isle.
  - `fact.mn11.collector-sold`: The Collector sold the wreck's name to people who would dig the sand for him.

### (greeting) (`topic.mn11-scout-after`; stages [40]; not essential)
- Intent: Tah-Leesh, once he has talked. Tells: the smugglers might take him across to Arorha if he pays them, so the player need not worry about him. Does: nothing.
- May state:
- Tah-Leesh's knowledge at stage 40:
  - `fact.mn11.scouts-search`: knows
  - `fact.mn11.cellar-words`: knows
  - `fact.mn11.recipe`: suspects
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `fact.mn11.collector-men`: The Collector's hired men camp at the foot of the Grey Tooth's goat-path and dig in the small cave on its north face.
  - `fact.mn11.skeith-road`: Boats run from Thorn to Archon, from Archon to Arorha, and from Arorha to the south-west beach of Skeith Isle. The Grey Tooth stands inland to the east of that beach, and smugglers camp above it.
  - `fact.mn11.stone-to-ship`: The stone that stood in the cave's niche was carried off to the Stormwidow by her captain's order.
  - `fact.mn11.wreck-where`: The Stormwidow lies beached on the south-west shore of Skeith Isle.
  - `fact.mn11.collector-sold`: The Collector sold the wreck's name to people who would dig the sand for him.
  - `fact.mn11.marker-stone`: The player can see on the kings' marker stone seven drowned towers, with one of them marked.
  - `fact.mn11.scouts-search`: Unbound scouts camp in the Stormwidow's sand-filled hold and search its ballast crates.

### What is Cuts-the-Old-Knot like? (`topic.mn11-scout-leader`; stages [40]; not essential)
- Intent: Tah-Leesh. Tells: she is the only one who ever told him what the trees go through. She is hard, but she eats last. She is not mad, whatever the player has heard. Does: nothing.
- May state:
- Tah-Leesh's knowledge at stage 40:
  - `fact.mn11.scouts-search`: knows
  - `fact.mn11.cellar-words`: knows
  - `fact.mn11.recipe`: suspects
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `fact.mn11.collector-men`: The Collector's hired men camp at the foot of the Grey Tooth's goat-path and dig in the small cave on its north face.
  - `fact.mn11.skeith-road`: Boats run from Thorn to Archon, from Archon to Arorha, and from Arorha to the south-west beach of Skeith Isle. The Grey Tooth stands inland to the east of that beach, and smugglers camp above it.
  - `fact.mn11.stone-to-ship`: The stone that stood in the cave's niche was carried off to the Stormwidow by her captain's order.
  - `fact.mn11.wreck-where`: The Stormwidow lies beached on the south-west shore of Skeith Isle.
  - `fact.mn11.collector-sold`: The Collector sold the wreck's name to people who would dig the sand for him.
  - `fact.mn11.marker-stone`: The player can see on the kings' marker stone seven drowned towers, with one of them marked.
  - `fact.mn11.scouts-search`: Unbound scouts camp in the Stormwidow's sand-filled hold and search its ballast crates.

### (greeting) (`topic.mn11-scout-end`; stages [90, 95]; not essential)
- Intent: Tah-Leesh, still on the sand. Tells: he is waiting for a boat that will take him. Does: nothing.
- May state:
- Tah-Leesh's knowledge at stage 90:
  - `fact.mn11.scouts-search`: knows
  - `fact.mn11.cellar-words`: knows
  - `fact.mn11.recipe`: suspects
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
  - `fact.mn11.collector-men`: The Collector's hired men camp at the foot of the Grey Tooth's goat-path and dig in the small cave on its north face.
  - `fact.mn11.skeith-road`: Boats run from Thorn to Archon, from Archon to Arorha, and from Arorha to the south-west beach of Skeith Isle. The Grey Tooth stands inland to the east of that beach, and smugglers camp above it.
  - `fact.mn11.stone-to-ship`: The stone that stood in the cave's niche was carried off to the Stormwidow by her captain's order.
  - `fact.mn11.wreck-where`: The Stormwidow lies beached on the south-west shore of Skeith Isle.
  - `fact.mn11.collector-sold`: The Collector sold the wreck's name to people who would dig the sand for him.
  - `fact.mn11.marker-stone`: The player can see on the kings' marker stone seven drowned towers, with one of them marked.
  - `fact.mn11.scouts-search`: Unbound scouts camp in the Stormwidow's sand-filled hold and search its ballast crates.
  - `fact.mn11.cellar-words`: Cuts-the-Old-Knot says that whoever serves the Toh-Reel-Ka should ask what moans in the cellar of Fort Chalkmoth.


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

