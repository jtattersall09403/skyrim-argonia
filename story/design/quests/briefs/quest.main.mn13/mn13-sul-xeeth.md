# Dialogue brief: Sul-Xeeth (MN13 The Kings' Gate)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the ghost of a priestess of the last king (npc)
- Factions: none
- Wants: the gate opened by someone who has brought all three stones, or not at all
- Fears: unknown
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she has stood before the gate since she helped to shut it
- attitude to a stranger: civil
- knows and cares about: whether the world up there is still worth opening the gate for
- register: careful; replies sit at the middle to long end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: she has had a very long time to choose her words

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Meer-Tasi: steward of Bell Station; she weighs the finds and sells potions of waterbreathing
- Sees-Below: head diver of Bell Station
- Never-Writes-Twice: the order's officer

## Things lines may name (and only these)
- `door.mn.kings-gate`: door; at the end of the gallery in the Halls of Teku-Sul Spire; {'all': 'shut; nothing opens it but the three seal-stones (MN18)'}
- `thing.mn13.dive-chart`: item; on the steward's counter at Bell Station; {'all': 'lies there; anyone may read it'}
- `thing.mn13.reelka-cuirass`: item; given at stage 90; {}
- `thing.mn13.divers-necklace`: item; on the steward's counter beside the dive chart; {'all': "lies there; it is Meer-Tasi's until she gives it to the player"}

## Topics
### (speaks first) (`topic.mn13-ghost-greets`; stages [0, 10, 11, 15, 20]; essential: no refusal band)
- Intent: The Ghost of Sul-Xeeth, before the gate, as the player comes along the gallery. She speaks first: someone with breath in them has come down here, which has not happened for a long while; do they know what they are looking at (its answer is topic.mn-seal-stones). Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Alchemy: brew-or-buy-a-potion (the dive)
  - One-Handed: fight (npc.mn.teku-attendant-1)
  - Sneak: sneak-past (npc.mn.teku-attendant-1)
  - Restoration: turn-the-dead (npc.mn.teku-attendant-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one enormous thick arch stands on a bare rock out at sea, with a few huts tucked under it and a lantern mast above the landing.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a stepped tower stands on the sea floor with its top snapped off and lying beside it, and a green light in the highest window that is left. The way in is beside the fallen top.
- Sul-Xeeth's knowledge at stage 0:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind

### What are the three sockets for? (`topic.mn-seal-stones`; stages [0, 10, 11, 15, 20]; essential: no refusal band)
- Intent: The Ghost of Sul-Xeeth, first speaker of this shared topic. Tells: this is the Kings' Gate, and behind it is the way to the Root, where the roots of every Hist meet and where the Eye is. When the last king fell, she and the other priests shut it. They cut three seal-stones, one for each socket, and sent them as far apart as they could, so that no one person would ever hold all three. The gate opens when all three are set, and not before. She helped to cut them, so she can feel where they are. One is in the warden's vault at Blackrose Prison, where a masked thief who wanted the Eye died in a cell with it. One the Kothringi knights took home to Orestheia, their city in the heart of Murkwood, and shut behind a door that opens to their music. The last is in the deepest hall of Vorannuhl, a Velothi ruin in the east. Does: sets stage 30.
- May state:
  - `fact.mn13.seal-stones`: Three seal-stones, cut by the last king's priests, fit the three sockets of the great gate. The gate opens on the way to the Root only when all three are set.
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Alchemy: brew-or-buy-a-potion (the dive)
  - One-Handed: fight (npc.mn.teku-attendant-1)
  - Sneak: sneak-past (npc.mn.teku-attendant-1)
  - Restoration: turn-the-dead (npc.mn.teku-attendant-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one enormous thick arch stands on a bare rock out at sea, with a few huts tucked under it and a lantern mast above the landing.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a stepped tower stands on the sea floor with its top snapped off and lying beside it, and a green light in the highest window that is left. The way in is beside the fallen top.
- Sul-Xeeth's knowledge at stage 0:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `Never-Writes-Twice, to whom the player reports`: Never-Writes-Twice, to whom the player reports
  - `Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it`: Cuts-the-Old-Knot, leader of the Unbound, as Never-Writes-Twice tells it
  - `the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle`: the knights' map with its seven sea towers and the Grey Tooth on Skeith Isle
  - `Ennodius Vanin, the Collector`: Ennodius Vanin, the Collector
  - `the marker stone's drowned spires off Lilmoth and the divers of Bell Station`: the marker stone's drowned spires off Lilmoth and the divers of Bell Station
  - `Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind`: Fort Chalkmoth, whose cellar moans, and Never-Writes-Twice's word that it is the wind

### (greeting) (`topic.mn13-ghost-after`; stages [30]; not essential)
- Intent: The Ghost of Sul-Xeeth, once she has told the player about the stones. Tells: she will be here. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 30:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.

### Where are the three stones? (`topic.mn13-stone-places`; stages [30]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: the warden's vault at Blackrose Prison; Orestheia in the heart of Murkwood, behind the door that opens to the knights' music; the deepest hall of Vorannuhl, in the east. Does: nothing.
- May state:
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.
- Sul-Xeeth's knowledge at stage 30:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.

### Where are the three stones? (`topic.mn13-stone-places-late`; stages [90, 95]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: the warden's vault at Blackrose Prison; Orestheia in the heart of Murkwood, behind the door that opens to the knights' music; the deepest hall of Vorannuhl, in the east. Does: nothing.
- May state:
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.
- Sul-Xeeth's knowledge at stage 90:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.
  - `fact.mn13.seal-stones`: Three seal-stones, cut by the last king's priests, fit the three sockets of the great gate. The gate opens on the way to the Root only when all three are set.
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.

### What is the Eye? (`topic.mn13-ghost-eye`; stages [30]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: it is a jewel. Hist sap used to harden into amber, and it no longer does; the kings had the Eye cut out of the last great piece. It is set in the Root, where all the trees are joined, so whoever puts a hand on it there can give strength to every tree at once. The last king thought that this was too much for one hand, his own included. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 30:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.

### What is the Eye? (`topic.mn13-ghost-eye-late`; stages [90, 95]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: it is a jewel. Hist sap used to harden into amber, and it no longer does; the kings had the Eye cut out of the last great piece. It is set in the Root, where all the trees are joined, so whoever puts a hand on it there can give strength to every tree at once. The last king thought that this was too much for one hand, his own included. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 90:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.
  - `fact.mn13.seal-stones`: Three seal-stones, cut by the last king's priests, fit the three sockets of the great gate. The gate opens on the way to the Root only when all three are set.
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.

### Who were you? (`topic.mn13-ghost-who`; stages [30]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: she served the last king in this tower when it had the sun on it. When they shut the gate, one of them had to stay outside to see it closed, and she was the youngest. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 30:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.

### Who were you? (`topic.mn13-ghost-who-late`; stages [90, 95]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: she served the last king in this tower when it had the sun on it. When they shut the gate, one of them had to stay outside to see it closed, and she was the youngest. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 90:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.
  - `fact.mn13.seal-stones`: Three seal-stones, cut by the last king's priests, fit the three sockets of the great gate. The gate opens on the way to the Root only when all three are set.
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.

### What is behind the gate? (`topic.mn13-ghost-guard`; stages [30]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: a beast lives in the hall behind the gate. It was there before the kings were, and none of the priests knew where it had come from. She heard it moving when they shut the gate. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 30:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.

### What is behind the gate? (`topic.mn13-ghost-guard-late`; stages [90, 95]; not essential)
- Intent: The Ghost of Sul-Xeeth. Tells: a beast lives in the hall behind the gate. It was there before the kings were, and none of the priests knew where it had come from. She heard it moving when they shut the gate. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 90:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.
  - `fact.mn13.seal-stones`: Three seal-stones, cut by the last king's priests, fit the three sockets of the great gate. The gate opens on the way to the Root only when all three are set.
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.

### (greeting) (`topic.mn13-ghost-end`; stages [90, 95]; not essential)
- Intent: The Ghost of Sul-Xeeth, to a player who has been here before. Tells: she asks if they have brought the stones. Does: nothing.
- May state:
- Sul-Xeeth's knowledge at stage 90:
  - `fact.mn13.seal-stones`: knows
  - `fact.mn13.where-stones`: knows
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
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.
  - `fact.mn13.seal-stones`: Three seal-stones, cut by the last king's priests, fit the three sockets of the great gate. The gate opens on the way to the Root only when all three are set.
  - `fact.mn13.where-stones`: One seal-stone is in the warden's vault at Blackrose Prison. One is in Orestheia, the Kothringi city in the heart of Murkwood, behind a door that opens only to the knights' music. One is in the deepest hall of Vorannuhl, a Velothi ruin.


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

