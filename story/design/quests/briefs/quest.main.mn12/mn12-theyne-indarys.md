# Dialogue brief: Theyne Indarys (MN12 Something in the Cellar)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Dunmer, male; Outfit: unknown

## What the player cannot see
- Role: quartermaster and smith of Fort Chalkmoth (npc)
- Factions: none
- Wants: his store left alone
- Fears: unknown
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: he stores what the order sends and has decided not to wonder about it
- attitude to a stranger: civil
- knows and cares about: a tidy store; coin; staying out of the order's business
- register: arch; replies sit at the middle to long end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: he can be bought because he thinks that everyone else in the fort already has been

## Voice
- Dunmer: 46% | 8.2 (longest) | I | "Outlander" for anyone not Dunmer, by far their commonest address; formal service phrasing. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Never-Writes-Twice: the order's officer
- Sakeeus-Wan: wall captain of Fort Chalkmoth, who trains archers
- Tsleel-Vaku: gaoler of the Toh-Reel-Ka

## Things lines may name (and only these)
- `thing.mn12.keep-key`: item; given by the captain at stage 20; {}
- `thing.mn12.store-key`: item; carried by the quartermaster; {}
- `thing.mn12.sap-jar`: item; on the stack of jars by the stair in the quartermaster's store; {}
- `thing.mn12.strongbox`: container; the quartermaster's store; {}

## Topics
### (greeting) (`topic.mn12-qm-meets`; stages [10, 15, 20]; not essential)
- Intent: Theyne Indarys, at his counter. Tells: he asks if the player wants iron, steel or arrows. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (the three Sarpa raiders)
  - Sneak: sneak-past (door.mn12.trapdoor)
  - One-Handed: fight (the three Sarpa raiders)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: chalk-white walls stand on the shoulder of the mesa just above the village of Noota Nara.
- Theyne Indarys's knowledge at stage 10:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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

### (greeting) (`topic.mn12-qm-after`; stages [30]; not essential)
- Intent: Theyne Indarys, once the player has been in the store. Tells: whatever the player has been doing, he did not see it. Does: nothing.
- May state:
- Theyne Indarys's knowledge at stage 30:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.
  - `fact.mn12.price`: The wall captain will open the keep to a Toh-Wo once the three Sarpa raiders on the western approach are dead; until then a Toh-Wo may only sleep in the barracks.
  - `fact.mn12.stair-in-store`: The stair down to the cellar starts in the quartermaster's store, behind an Adept lock; the quartermaster carries its key.

### (greeting) (`topic.mn12-qm-end`; stages [90]; not essential)
- Intent: Theyne Indarys, to someone who has been here before. Tells: he asks if they need arrows. Does: nothing.
- May state:
- Theyne Indarys's knowledge at stage 90:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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

### Who are you? (`topic.mn12-quartermaster-who`; stages [10, 15, 20, 25, 30]; not essential)
- Intent: Theyne Indarys. Tells: he is the fort's quartermaster and its smith, a Dunmer who came here with a caravan and found that the pay was regular. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Archery: kill-from-range (the three Sarpa raiders)
  - Sneak: sneak-past (door.mn12.trapdoor)
  - One-Handed: fight (the three Sarpa raiders)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: chalk-white walls stand on the shoulder of the mesa just above the village of Noota Nara.
- Theyne Indarys's knowledge at stage 10:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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

### I need to see what is in your store. (`topic.mn12-qm-store`; stages [20]; not essential)
- Intent: Theyne Indarys. Tells: the captain's leave doesn't cover his store. The stair in there goes down to the order's prison, which is no business of his. He could be paid a hundred and fifty gold to look the other way. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Theyne Indarys's knowledge at stage 20:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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

### (Persuade) The order's business is down that stair, and so is mine. (`topic.mn12-qm-persuade`; stages [20]; not essential)
- Intent: Theyne Indarys, talked round. Tells: if the order wants to look at its own jars, that is up to the order. He hands over the key and would rather not be told what is down there. Checks: Speech 40. Does: gives thing.mn12.store-key.
- May state:
- Saying the line does: giveItem ['thing.mn12.store-key', 1]; setFlag ['flag.mn12.store-key-given', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Theyne Indarys's knowledge at stage 20:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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

### Here is a hundred and fifty gold for your key. (150 gold) (`topic.mn12-qm-pay`; stages [20]; not essential)
- Intent: Theyne Indarys. Tells: he counts it, hands over the key, and has seen no one. Checks: 150 gold. Does: takes 150 gold, gives thing.mn12.store-key.
- May state:
- Saying the line does: takeGold 150; giveItem ['thing.mn12.store-key', 1]; setFlag ['flag.mn12.store-key-given', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Theyne Indarys's knowledge at stage 20:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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

### Why are there jars of Hist sap in your store? (`topic.mn12-jars`; stages [30]; not essential)
- Intent: Theyne Indarys. Tells: they came up the mesa road every season until this one, tagged as Jal-Veesa's. They go down that stair full and come back empty. The fort has no Hist; its people go to the tree at Noota Nara. He never asked, and he advises the player not to ask either. Does: nothing.
- May state:
  - `fact.mn12.jal-veesa-sap`: Jars of Hist sap tagged as Jal-Veesa's are stacked by the cellar stair, though the fort has no Hist and its people go to Noota Nara's tree.
- Theyne Indarys's knowledge at stage 30:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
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
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind
  - `fact.mn12.fort-road`: Fort Chalkmoth stands on the Chixathe Mesa, north-west of Noota Nara. Boats run from Archon to Inoja and from Inoja to Noota Nara.
  - `fact.mn12.price`: The wall captain will open the keep to a Toh-Wo once the three Sarpa raiders on the western approach are dead; until then a Toh-Wo may only sleep in the barracks.
  - `fact.mn12.stair-in-store`: The stair down to the cellar starts in the quartermaster's store, behind an Adept lock; the quartermaster carries its key.

### (greeting) (`topic.mn12-qm-intruder`; stages [25]; not essential)
- Intent: Theyne Indarys, to a player who is in the keep without leave. Tells: he says that they are not one of the garrison, and that he has not seen them. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Theyne Indarys's knowledge at stage 25:
  - `fact.mn12.stair-in-store`: knows
  - `fact.mn12.jal-veesa-sap`: knows
- The player already knows at stage 25 (anything else is explained when first named):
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


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

