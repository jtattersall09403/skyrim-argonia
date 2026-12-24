# Dialogue brief: Sakeeus-Wan (MN12 The Cellar Door)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, male; Outfit: unknown

## What the player cannot see
- Role: wall captain of Fort Chalkmoth, who trains archers (npc)
- Factions: none
- Wants: the raiders gone from the chalk road
- Fears: unknown
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: three raiders are making him look a fool on his own road
- attitude to a stranger: blunt
- knows and cares about: his walls; his archers; the chalk toll
- register: brisk; replies sit at the short end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: he offers a stranger the job because he cannot spare a man for it and is too proud to ask one

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Never-Writes-Twice: the order's officer
- Theyne Indarys: quartermaster and smith of Fort Chalkmoth
- Tsleel-Vaku: gaoler of the Toh-Reel-Ka

## Things lines may name (and only these)
- `thing.mn12.keep-key`: item; given by the captain at stage 20; {}
- `thing.mn12.store-key`: item; carried by the quartermaster; {}
- `thing.mn12.sap-jar`: item; on the stack of jars by the stair in the quartermaster's store; {}
- `thing.mn12.strongbox`: container; the quartermaster's store; {}

## Topics
### (greeting) (`topic.mn12-captain-meets`; stages [10]; not essential)
- Intent: Sakeeus-Wan, in the gate passage. He leads: strangers can sleep in the barracks if they serve the order, but the keep is shut. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (the three Sarpa raiders)
  - Sneak: sneak-past (door.mn12.trapdoor)
  - One-Handed: fight (the three Sarpa raiders)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: chalk-white walls stand on the shoulder of the mesa just above the village of Noota Nara.
- Sakeeus-Wan's knowledge at stage 10:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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

### I serve the Toh-Reel-Ka. I want to see the keep. (`topic.mn12-captain-price`; stages [10]; essential: no refusal band)
- Intent: Sakeeus-Wan. Tells: the Toh-Reel-Ka may sleep in his barracks and welcome. The keep is another matter. Three Sarpa raiders are robbing the chalk carts on the western approach, just outside the walls, and until that stops he opens the keep to no one he doesn't know, because he needs every man he has on the wall. If the player kills all three, he will hand over his key and a hundred gold. Nobody has ever picked that door. Then he grumbles that the order's gaoler comes and goes by a trapdoor of his own behind the barracks, and never asks him for a key. Checks: nothing. Does: sets stage 15.
- May state:
  - `fact.mn12.price`: The wall captain will open the keep to a Toh-Wo once the three Sarpa raiders on the western approach are dead; until then a Toh-Wo may only sleep in the barracks.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (the three Sarpa raiders)
  - Sneak: sneak-past (door.mn12.trapdoor)
  - One-Handed: fight (the three Sarpa raiders)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: chalk-white walls stand on the shoulder of the mesa just above the village of Noota Nara.
- Sakeeus-Wan's knowledge at stage 10:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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

### (greeting) (`topic.mn12-captain-waiting`; stages [15]; not essential)
- Intent: Sakeeus-Wan, while he waits to hear about the raiders. Tells: he asks what has happened on the western approach. Does: nothing.
- May state:
- Sakeeus-Wan's knowledge at stage 15:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.

### Who are the Sarpa? (`topic.mn12-sarpa`; stages [15]; not essential)
- Intent: Sakeeus-Wan. Tells: Argonians of the western mesa who live by robbing the road. These three sit beside a cart that they have already emptied, on the approach west of the walls. One of them has a bow. Does: nothing.
- May state:
  - `fact.mn12.price`: The wall captain will open the keep to a Toh-Wo once the three Sarpa raiders on the western approach are dead; until then a Toh-Wo may only sleep in the barracks.
- Sakeeus-Wan's knowledge at stage 15:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.

### The three raiders on the western approach are dead. (`topic.mn12-captain-paid`; stages [15]; essential: no refusal band)
- Intent: Sakeeus-Wan, told that the raiders are dead. Tells: he saw it from the wall, and it was well done. He gives the keep's key and a hundred gold. If the player means to poke about, the stair to the old prison, the cellar, goes down from the quartermaster's store, and the order has its own gaoler at the bottom. The captain's leave stops at the store door: anyone caught breaking in there is a thief. Theyne Indarys has that key, and he likes gold. Checks: all three raiders dead. Does: sets stage 20, whose start gives the key and the gold.
- May state:
  - `fact.mn12.stair-in-store`: The stair down to the cellar starts in the quartermaster's store, behind an Adept lock; the quartermaster carries its key.
- Sakeeus-Wan's knowledge at stage 15:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.

### (greeting) (`topic.mn12-captain-after`; stages [20, 25, 30]; not essential)
- Intent: Sakeeus-Wan, to a player he has dealt with. Tells: the carts are rolling again. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Sakeeus-Wan's knowledge at stage 20:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.
  - `fact.mn12.price`: The wall captain will open the keep to a Toh-Wo once the three Sarpa raiders on the western approach are dead; until then a Toh-Wo may only sleep in the barracks.

### (greeting) (`topic.mn12-captain-end`; stages [90, 95]; not essential)
- Intent: Sakeeus-Wan, to someone who has been here before. Tells: he asks if they have come to train on the wall. Does: nothing.
- May state:
- Sakeeus-Wan's knowledge at stage 90:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.
  - `fact.mn12.price`: The wall captain will open the keep to a Toh-Wo once the three Sarpa raiders on the western approach are dead; until then a Toh-Wo may only sleep in the barracks.
  - `fact.mn12.stair-in-store`: The stair down to the cellar starts in the quartermaster's store, behind an Adept lock; the quartermaster carries its key.
  - `fact.mn12.jal-veesa-sap`: Jars of Hist sap tagged as Jal-Veesa's are stacked by the cellar stair, though the fort has no Hist and its people go to Noota Nara's tree.

### What is Fort Chalkmoth? (`topic.mn-fort-chalkmoth`; stages [15, 20, 25, 30]; not essential)
- Intent: Sakeeus-Wan answering the shared topic in his own words. Tells: the Legion built it and left it, and the Archwardens have manned it since. They take a toll on the chalk carts and watch the Sarpa. The prison under the keep belongs to the order, and he does not go down there. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Sakeeus-Wan's knowledge at stage 15:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.

### Who are you? (`topic.mn12-captain-who`; stages [15, 20, 25, 30]; not essential)
- Intent: Sakeeus-Wan. Tells: he is wall captain here, as his father was. He trains archers up on the wall and will train the player too, for a fee. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Sakeeus-Wan's knowledge at stage 15:
  - `fact.mn12.price`: knows
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.closed`: believes: the cellar is the order's and none of his business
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

