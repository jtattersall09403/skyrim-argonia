# Dialogue brief: Never-Writes-Twice (MN15 The Singing Door)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the order's officer (npc)
- Factions: none
- Wants: unknown
- Fears: unknown

## Who you are to talk to (dialogue-write, "Who a person is")
- situation now: she passes for a raft-pilot of the northern rivers and stands at the back whenever the order has work in Nesh-Deeka's house
- attitude to a stranger: curt
- knows and cares about: her order's work, kept unspoken; the river as a raft-pilot would speak of it
- register: careful; replies sit at the middle to long end of each kind's length (a greeting about 6 words, a topic 26 to 70, directions about 52), in full plain sentences
- tie: Nesh-Deeka: the keeper of the city's runners, whose house she lodges in and whose Runners' Room the order uses for its work
- why: an officer long in the Toh-Reel-Ka, who gives little away

## Voice
- Argonian: 30% (almost all in anger or combat) | 6.2 words | "we" in about 1 of 5 self-references | Others by race name; Argonians as kin; non-Jel speakers are ojel. Earnest, not wry. Full sentences. (dialogue-write/voices.md)
- No stance row for this person: 2.4 composes one before lines are written.

## Others in the quest (the player may be sent to them)
- Thalia Anthemis: the ghost of the chime-master of Kyrenos

## Things lines may name (and only these)
- `thing.mn.seal-stone-vault`: item; the plinth in the Kings' Vault; {'before': 'on the plinth', 'after': 'carried until MN18'}
- `thing.mn15.kings-tablet`: item; beside the kings' tablet, by the stone's plinth; {}
- `thing.mn15.hammer`: item; the far end of the crypt, past the dead players; {}
- `thing.mn15.chime-kynareth`: activator; the frame before the great door; {}
- `thing.mn15.chime-dibella`: activator; the frame before the great door; {}
- `thing.mn15.chime-zen`: activator; the frame before the great door; {}
- `thing.mn15.chime-mara`: activator; the frame before the great door; {}
- `thing.mn15.door`: door; behind the chimes; {'before': 'shut; no key and no lock to pick', 'after': 'open once the hymn has been struck (stage 40)'}
- `thing.mn15.unbound-note`: item; by the Unbound's fire in the royal hall; {}
- `thing.mn15.hoard`: container; the Kings' Vault, past the plinth; {'all': "a Kothringi chief's scimitar, a Kothringi heavy shield and 1,500 gold"}

## Topics
### How do I get to Kyrenos? (`topic.mn15-way`; stages [10]; not essential)
- Intent: Never-Writes-Twice, asked for the way. Tells: the rootworm to Korydon, twenty-five gold, then the boat to Kharaxos for twenty-five more. Leave Kharaxos by the road north-west and take the signpost's arm for Oeneas. It's four bridges to Oeneas, a hamlet under one great copper willow. From there follow the road west, over one more bridge and past the signpost for Nacydes. Kyrenos is two rows of tall columns against the sky, and there are steps down behind the stage. The dead walk among the columns after dark. Does: sets stage 12.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: two long rows of tall stone columns stand against the sky with nothing on top of them but iron arms, taller and taller towards one end.
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn15.city-dead`: knows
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
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priestess before the gate`: Sul-Xeeth, the ghost of a priestess before the gate
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice

### How do I walk to Kyrenos? (`topic.mn15-on-foot`; stages [10, 12]; not essential)
- Intent: Never-Writes-Twice. Tells: the rootworm to Korydon all the same, then the road west from there over the black water. At the first signpost they take the arm for Tydeos, at the second the arm for Kharaxos, and at the third the arm for Oeneas. From Oeneas it's the same road west. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: two long rows of tall stone columns stand against the sky with nothing on top of them but iron arms, taller and taller towards one end.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Korydon; then take the boat from Korydon to Kharaxos; then follow the road north-west from Kharaxos: Ra'tal Den (lilmothiit-ruin) about 246 m off, on the south side of the way; not drafted yet: if named, promise it; then a bridge over a blackwater swamp about 17 m wide; then a fork with a signpost (arms: Tydeos, Oeneas, Kharaxos); then a bridge over a blackwater swamp about 19 m wide; then a fork in the road; then a bridge over a blackwater swamp about 62 m wide; then a bridge over a blackwater swamp about 19 m wide, to Oeneas (hamlet, on the water) (776 m).
  - The way with most walking: take the rootworm from Helstrom to Korydon; then follow the road west from Korydon: a bridge over a blackwater swamp about 62 m wide; then Tydeos (hamlet) about 198 m off, on the west side of the way; not drafted yet: if named, promise it; then the ground rises about 16 m; then a fork with a signpost (arms: Toklea, Korydon, Tydeos); then a fork in the road; then a fork in the road; then a fork with a signpost (arms: Korydon, Kharaxos, Tydeos); then Aunike Crown (peak) about 296 m off, on the north side of the way; not drafted yet: if named, promise it; then a fork in the road; then the ground falls about 16 m; then Kharaxos (town) about 224 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Tydeos, Oeneas, Kharaxos); then a bridge over a blackwater swamp about 19 m wide; then a fork in the road; then a bridge over a blackwater swamp about 62 m wide; then a bridge over a blackwater swamp about 19 m wide, to Oeneas (hamlet, on the water) (1895 m).
  - From Oeneas, what its people tell: follow the road west from Oeneas: a bridge over a blackwater swamp about 33 m wide; then a fork with a signpost (arms: Nacydes, Oeneas), to Kyrenos (kothringi-ruin) (441 m).
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn15.city-dead`: knows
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
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priestess before the gate`: Sul-Xeeth, the ghost of a priestess before the gate
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice

### How do I get to Orestheia? (`topic.mn15-way-orestheia`; stages [30]; not essential)
- Intent: Never-Writes-Twice, once the player has the hymn. Tells: out of Helstrom by the East Causeway, then the road south-east, past the warden post at Ixu-Maan, to Gaxu-Reet, three huge cups of woven root on stalks where two rivers meet. There's no road after that. A broken stone causeway runs south through the drowned trees and ends at a gate that is carved all over. The knights' dead walk the streets behind it, and they attack whoever they see. The royal hall is at the top of the city. They shouldn't stop at Gaxu-Reet, because egg-thieves live inside the cups. Does: sets stage 32.
- May state:
  - `fact.mn15.city-dead`: The knights' dead walk the streets of Orestheia and attack whoever they see.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn15.street-dead-1)
  - Archery: kill-from-range (npc.mn15.unbound-rearguard-1)
  - Sneak: sneak-past (npc.mn15.unbound-rearguard-3)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a round hill of fallen domes climbs to one enormous broken dome at the top, with the red trees of the deep forest behind it.
- The way, as a walker meets it (the journal of stage 30 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: follow the road east from Kyrenos: a fork with a signpost (arms: Nacydes, Oeneas); then a bridge over a blackwater swamp about 33 m wide, to Oeneas (hamlet, on the water) (441 m); then follow the road south-east from Oeneas: a bridge over a blackwater swamp about 19 m wide; then a bridge over a blackwater swamp about 62 m wide; then a fork in the road; then a bridge over a blackwater swamp about 19 m wide; then a fork with a signpost (arms: Tydeos, Oeneas, Kharaxos); then a bridge over a blackwater swamp about 17 m wide; then Ra'tal Den (lilmothiit-ruin) about 249 m off, on the south side of the way; not drafted yet: if named, promise it, to Kharaxos (town) (776 m); then take the boat from Kharaxos to Korydon; then take the rootworm from Korydon to Helstrom; then take the boat from Helstrom to Julo.
  - The way with most walking: follow the road east from Kyrenos: a fork with a signpost (arms: Nacydes, Oeneas); then a bridge over a blackwater swamp about 33 m wide, to Oeneas (hamlet, on the water) (441 m); then follow the road north-east from Oeneas: a bridge over a blackwater swamp about 19 m wide; then a bridge over a blackwater swamp about 62 m wide; then a fork in the road; then a bridge over a blackwater swamp about 19 m wide; then Kharaxos (town) about 227 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Tydeos, Oeneas, Kharaxos); then the ground rises about 16 m; then a fork in the road; then a fork with a signpost (arms: Korydon, Kharaxos, Tydeos); then the ground rises about 16 m; then a fork in the road; then the ground falls about 15 m; then Tydeos (hamlet) about 0 m off, on the north-east side of the way; not drafted yet: if named, promise it; then Aunike Crown (peak) about 139 m off, on the north-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Nacydes, Nemeon, Tydeos); then the ground falls about 15 m; then a fork with a signpost (arms: Yalugo, Tydeos, Nemeon), to Nemeon (hamlet, on the water) (1933 m); then go across country north-east from Nemeon: across a green marsh about 43 m wide; then across a lake about 42 m wide; then across a river about 54 m wide, running east, to Julo (hamlet) (610 m).
  - From Julo, what its people tell: go across country west from Julo: across a river about 54 m wide, running east; then across a lake about 20 m wide; then across a green marsh about 42 m wide; then across a green marsh about 26 m wide; then across a green marsh about 18 m wide; then Gaxu-Reet (abandoned-village) about 292 m off, on the north side of the way; not drafted yet: if named, promise it, to Orestheia (kothringi-ruin) (564 m).
- The way, as a walker meets it (the journal of stage 90 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country east from Orestheia: Gaxu-Reet (abandoned-village) about 292 m off, on the north side of the way; not drafted yet: if named, promise it; then across a green marsh about 18 m wide; then across a green marsh about 26 m wide; then across a green marsh about 42 m wide; then across a lake about 20 m wide; then across a river about 54 m wide, running east, to Julo (hamlet) (564 m); then take the boat from Julo to Helstrom.
  - The way with most walking: go across country north from Orestheia: across a river about 54 m wide, running east; then Vesh-Aneel (cave) about 297 m off, on the west side of the way; not drafted yet: if named, promise it; then Gaxu-Reet (abandoned-village) about 220 m off, on the east side of the way; not drafted yet: if named, promise it, to Ixu-Maan (outpost, on the water) (615 m); then follow the road north-west from Ixu-Maan: a fork in the road; then a fork with a signpost (arms: Helstrom, Ixu-Maan); then a bridge over a river about 54 m wide, running east, to Helstrom (city, coming in by the East Causeway, where the Hist is the first thing seen) (781 m).
- Never-Writes-Twice's knowledge at stage 30:
  - `fact.mn15.city-dead`: knows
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
  - `the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl`: the three seal-stones that open the Kings' Gate in Teku-Sul Spire: one in Blackrose Prison, one in Orestheia, one in the deepest hall of Vorannuhl
  - `Sul-Xeeth, the ghost of a priestess before the gate`: Sul-Xeeth, the ghost of a priestess before the gate
  - `the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice`: the rank of Reel-Ka, and that all three stones go to Never-Writes-Twice
  - `fact.mn15.door-sings`: Orestheia's great door has no lock. It opens when the knights' hymn is struck on the four chimes before it, by someone whom Thalia Anthemis has taught. What the knights guarded is in the kings' vault, at the bottom of the halls behind it.
  - `fact.mn15.players`: Thalia's four dead players walk the crypt between her frame and its far end, and attack the living. Her chime-hammer lies at the far end.


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

