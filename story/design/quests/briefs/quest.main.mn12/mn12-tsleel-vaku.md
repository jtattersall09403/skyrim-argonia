# Dialogue brief: Tsleel-Vaku (MN12 Something in the Cellar)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, male; Outfit: unknown

## What the player cannot see
- Role: gaoler of the Toh-Reel-Ka (npc)
- Factions: none
- Wants: his door kept shut and no trouble
- Fears: Never-Writes-Twice
- Invented, for 2.4 to write back to the registry: the whole persona

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: he has stood at this door for years and sleeps badly
- attitude to a stranger: civil
- knows and cares about: the door staying shut; the people behind it, though he would never say so
- register: plain; replies sit at the middle of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- why: what he lets slip is what he thinks about every night

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Never-Writes-Twice: the order's officer
- Sakeeus-Wan: wall captain of Fort Chalkmoth, who trains archers
- Theyne Indarys: quartermaster and smith of Fort Chalkmoth

## Things lines may name (and only these)
- `thing.mn12.keep-key`: item; given by the captain at stage 20; {}
- `thing.mn12.store-key`: item; carried by the quartermaster; {}
- `thing.mn12.sap-jar`: item; on the stack of jars by the stair in the quartermaster's store; {}
- `thing.mn12.strongbox`: container; the quartermaster's store; {}

## Topics
### (the gaoler speaks first) The cellar is closed. (`topic.mn12-gaoler-closed`; stages [20, 25, 30]; essential: no refusal band)
- Intent: Tsleel-Vaku, before the inner door. He speaks first. Tells: that is far enough, because the cellar is closed. It is closed to the player as well, whoever they serve. He has no key, so there is no use in trying to take it from him: Never-Writes-Twice has the only one. Anyone can come down here and say that they belong to the order. The ones he believed could work a calming spell on him, or one that puts heart in a man. Checks: nothing. Does: nothing (the objective completes).
- May state:
  - `fact.mn12.closed`: The gaoler, of the Toh-Reel-Ka, turns away everyone from the inner door, Toh-Wo or not, and carries no key; Never-Writes-Twice keeps it.
  - `fact.mn12.calm-me`: "Anyone can say Toh-Wo. Calm me with a spell, or put heart in me, and I might believe you."
- Saying the line does: setFlag ['flag.mn12.gaoler-met', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Tsleel-Vaku's knowledge at stage 20:
  - `fact.mn12.closed`: knows
  - `fact.mn12.they-dream`: hides: says it only to someone he will not refuse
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

### (Persuade) I've come a long way. Tell me who is down there. (`topic.mn12-gaoler-persuade`; stages [20, 25, 30]; not essential)
- Intent: Tsleel-Vaku. Tells, if it works: "They sleep, and they dream. That is all they do down there." Then he says no more. Checks: Speech 50. Does: sets flag.mn12.slip.
- May state:
  - `fact.mn12.they-dream`: "They sleep, and they dream. That is all they do down there."
- Saying the line does: setFlag ['flag.mn12.slip', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Tsleel-Vaku's knowledge at stage 20:
  - `fact.mn12.closed`: knows
  - `fact.mn12.they-dream`: hides: says it only to someone he will not refuse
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

### Do you believe me now? (`topic.mn12-gaoler-test`; stages [20, 25, 30]; not essential)
- Intent: Tsleel-Vaku, after the player has cast on him an Illusion spell that takes another person (Courage or Calm). Tells: he does. "They sleep, and they dream. That is all they do down there." The door stays shut all the same. Does: sets flag.mn12.slip.
- May state:
  - `fact.mn12.they-dream`: "They sleep, and they dream. That is all they do down there."
- Saying the line does: setFlag ['flag.mn12.slip', True]
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Speech: persuade (npc.mn.chalkmoth-quartermaster)
  - Lockpicking: pick-a-lock (door.mn12.store)
  - Pickpocket: pickpocket (npc.mn.chalkmoth-quartermaster)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
  - Sneak: sneak-past (the garrison)
  - Speech: persuade (npc.mn.tsleel-vaku)
  - Illusion: calm (npc.mn.tsleel-vaku)
- Tsleel-Vaku's knowledge at stage 20:
  - `fact.mn12.closed`: knows
  - `fact.mn12.they-dream`: hides: says it only to someone he will not refuse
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

### (greeting) (`topic.mn12-gaoler-again`; stages [20, 25, 30]; not essential)
- Intent: Tsleel-Vaku, to a player he has already spoken to. Tells: the cellar is still closed. Does: nothing.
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
- Tsleel-Vaku's knowledge at stage 20:
  - `fact.mn12.closed`: knows
  - `fact.mn12.they-dream`: hides: says it only to someone he will not refuse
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

### (greeting) (`topic.mn12-gaoler-end`; stages [90]; not essential)
- Intent: Tsleel-Vaku, to a player who has tried the door. Tells: he asks them to go back up and let the ones behind it rest. Does: nothing.
- May state:
- Tsleel-Vaku's knowledge at stage 90:
  - `fact.mn12.closed`: knows
  - `fact.mn12.they-dream`: hides: says it only to someone he will not refuse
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

### Who are you? (`topic.mn12-gaoler-who`; stages [20, 25, 30]; not essential)
- Intent: Tsleel-Vaku. Tells: he is a gaoler of the Toh-Reel-Ka, and this door is all he does. Does: nothing.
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
- Tsleel-Vaku's knowledge at stage 20:
  - `fact.mn12.closed`: knows
  - `fact.mn12.they-dream`: hides: says it only to someone he will not refuse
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


## Surroundings
- Not yet built: no measured surroundings. Describe nothing physical beyond the place facts above; the truth pass checks the lines once the quest is built.

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

