# Dialogue brief: Meer-Tasi (MN13 The Kings' Gate)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian (Archein), female; Outfit: unknown

## What the player cannot see
- Role: steward of Bell Station; she weighs the finds and sells potions of waterbreathing (npc)
- Factions: none
- Wants: the merchants' share weighed and her divers alive
- Fears: unknown
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she has run a station of four people on a bare rock for nine years
- attitude to a stranger: civil
- knows and cares about: who has come back up
- register: brisk; replies sit at the short end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: she has had to write to two families and does not want to do it again

## Voice
- Argonian (Archein): no voice card for 'Argonian (Archein)' (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Sees-Below: head diver of Bell Station
- Sul-Xeeth: the ghost of a priestess of the last king
- Never-Writes-Twice: the order's officer

## Things lines may name (and only these)
- `door.mn.kings-gate`: door; at the end of the gallery in the Halls of Teku-Sul Spire; {'all': 'shut; nothing opens it but the three seal-stones (MN18)'}
- `thing.mn13.dive-chart`: item; on the steward's counter at Bell Station; {'all': 'lies there; anyone may read it'}
- `thing.mn13.reelka-cuirass`: item; given at stage 90; {}
- `thing.mn13.divers-necklace`: item; on the steward's counter beside the dive chart; {'all': "lies there; it is Meer-Tasi's until she gives it to the player"}

## Topics
### (greeting) (`topic.mn13-steward-meets`; stages [0, 10]; not essential)
- Intent: Meer-Tasi, at her counter. She leads: she asks whether the player is buying or diving. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one enormous thick arch stands on a bare rock out at sea, with a few huts tucked under it and a lantern mast above the landing.
- Meer-Tasi's knowledge at stage 0:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### Which of the drowned towers has its top cut off? (`topic.mn13-which-tower`; stages [0, 10]; essential: no refusal band)
- Intent: Meer-Tasi, told of a carving of seven towers with one cut short. Tells: that's Teku-Sul Spire, and it isn't the carver's mistake, because its top has broken off. Go down through the hole behind the cook's stove and follow the weighted rope to the ledge. Swim south-west from the ledge. There is a long black trench to cross, with dreugh along its edge, so stay high above it. Past it is a stone giant with a ship in his fist. Teku-Sul is the next thing standing, the farthest spire of the seven, with its broken top lying beside it, and the way in is next to that. Her divers have cleared the upper floors. At the bottom is a great gate that they have never got open. There is air in the halls, but it is the longest dive they have. Anyone who can't breathe water can take the necklace that is lying beside the chart on her counter. It belonged to a diver who went down without it. The dead who served the priests walk the east halls, and they attack whoever they see. She won't send a diver down with the player. Does: gives the player the Diver's Necklace on the counter as their own, sets stage 20.
- May state:
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
  - `fact.mn13.dive`: The divers go down through the hole behind the cook's stove and follow a weighted rope to a ledge. Teku-Sul is the farthest spire, south-west past a trench and a wreck. Anyone who can't breathe water needs the necklace on the steward's counter, a potion or a spell. There is air inside the tower.
  - `fact.mn13.attendants`: The dead who served the tower's priests still walk its east halls and attack whoever they see.
- Saying the line does: giveOwnership thing.mn13.divers-necklace
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one enormous thick arch stands on a bare rock out at sea, with a few huts tucked under it and a lantern mast above the landing.
- The way, as a walker meets it (the journal of stage 20 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the boat from Bell Station to Lilmoth.
  - From Lilmoth, what its people tell: go out over the water east from Lilmoth: Dunhallow (estate) about 291 m off, on the north side of the way; not drafted yet: if named, promise it; then The Singing Farm (farm) about 286 m off, on the north side of the way; not drafted yet: if named, promise it; then Guar Ring (farm) about 204 m off, on the north side of the way; not drafted yet: if named, promise it; then Eight Vents (lilmothiit-ruin) about 272 m off, on the south side of the way; not drafted yet: if named, promise it; then The Toppled Tower (imperial-ruin) about 16 m off, on the north side of the way; not drafted yet: if named, promise it; then Honeytree (farm) about 216 m off, on the north side of the way; not drafted yet: if named, promise it; then across a shallow coast about 60 m wide; then The Sleeping Fox (lilmothiit-ruin) about 266 m off, on the north side of the way; not drafted yet: if named, promise it, to Teku-Sul Spire (sunken-ruin, on the water) (767 m).
- Meer-Tasi's knowledge at stage 0:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### (greeting) (`topic.mn13-steward-after`; stages [20, 30]; not essential)
- Intent: Meer-Tasi, once the player knows the tower. Tells: she asks if they have what they need to breathe down there. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Alchemy: brew-or-buy-a-potion (the dive)
  - One-Handed: fight (npc.mn.teku-attendant-1)
  - Sneak: sneak-past (npc.mn.teku-attendant-1)
  - Restoration: turn-the-dead (npc.mn.teku-attendant-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a stepped tower stands on the sea floor with its top snapped off and lying beside it, and a green light in the highest window that is left. The way in is beside the fallen top.
- Meer-Tasi's knowledge at stage 20:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### (greeting) (`topic.mn13-steward-end`; stages [90, 95]; not essential)
- Intent: Meer-Tasi, to a player who has been here before. Tells: she is glad to see that they came back up. Does: nothing.
- May state:
- Meer-Tasi's knowledge at stage 90:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### Who are you? (`topic.mn13-steward-who`; stages [20, 30]; not essential)
- Intent: Meer-Tasi. Tells: she is the steward here. The merchants of Lilmoth own the boat and pay for the huts, so she weighs what the divers bring up and puts the merchants' share aside, and the crew sell the rest. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Alchemy: brew-or-buy-a-potion (the dive)
  - One-Handed: fight (npc.mn.teku-attendant-1)
  - Sneak: sneak-past (npc.mn.teku-attendant-1)
  - Restoration: turn-the-dead (npc.mn.teku-attendant-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a stepped tower stands on the sea floor with its top snapped off and lying beside it, and a green light in the highest window that is left. The way in is beside the fallen top.
- Meer-Tasi's knowledge at stage 20:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### Where is the bell? (`topic.mn13-bell`; stages [20, 30]; not essential)
- Intent: Meer-Tasi. Tells: the player is standing on it. The islet is the top of a bronze bell as big as a hill. The cook found it when the floor of his first kitchen fell in, and the divers go down through that hole, behind his stove. Iron must not be dropped here: the bell hums for hours, and dreugh come up to look. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Alchemy: brew-or-buy-a-potion (the dive)
  - One-Handed: fight (npc.mn.teku-attendant-1)
  - Sneak: sneak-past (npc.mn.teku-attendant-1)
  - Restoration: turn-the-dead (npc.mn.teku-attendant-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a stepped tower stands on the sea floor with its top snapped off and lying beside it, and a green light in the highest window that is left. The way in is beside the fallen top.
- Meer-Tasi's knowledge at stage 20:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### What is Teku-Sul? (`topic.mn13-teku-sul`; stages [20, 30]; not essential)
- Intent: Meer-Tasi. Tells: it stood on dry land once, with streets round it, before this whole coast went under the sea. Her divers say a prayer before they go in. Some of them have seen a woman standing in front of the gate, a ghost, and swum straight home. Does: nothing.
- May state:
  - `fact.mn13.teku-sul`: The cut tower on the marker stone is Teku-Sul Spire, the one with its top broken off, south-west of Bell Station on the Lilmoth side. Its great gate has never been forced.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Alchemy: brew-or-buy-a-potion (the dive)
  - One-Handed: fight (npc.mn.teku-attendant-1)
  - Sneak: sneak-past (npc.mn.teku-attendant-1)
  - Restoration: turn-the-dead (npc.mn.teku-attendant-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a stepped tower stands on the sea floor with its top snapped off and lying beside it, and a green light in the highest window that is left. The way in is beside the fallen top.
- Meer-Tasi's knowledge at stage 20:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

### Who are you? (`topic.mn13-steward-who-late`; stages [90, 95]; not essential)
- Intent: Meer-Tasi. Tells: she is the steward here. The merchants of Lilmoth own the boat and pay for the huts, so she weighs what the divers bring up and puts the merchants' share aside, and the crew sell the rest. Does: nothing.
- May state:
- Meer-Tasi's knowledge at stage 90:
  - `fact.mn13.teku-sul`: knows
  - `fact.mn13.dive`: knows
  - `fact.mn13.attendants`: knows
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

