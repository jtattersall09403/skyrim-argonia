# Dialogue brief: Never-Writes-Twice (MN14 The Thief's Stone)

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
- Corvus Ulvius: gate-captain of Blackrose Prison, one of the Blackguards' heirs, born in it
- Okaz-Teel: raj-kaal, or war-chief, of the Blackguards' heirs in Blackrose Prison
- Ennodius Vanin: a relic-hunter whom people call the Collector

## Things lines may name (and only these)
- `thing.mn.seal-stone-thief`: item; in the Warden's Chest in the warden's vault; {'before': 'in the chest', 'after': 'carried until MN18'}
- `thing.mn14.vault-chest`: container; the warden's vault; {'all': 'in the vault; the stone is all that is in it'}
- `thing.mn14.vault-door`: door; round a corner off the raj-kaal's hall; {'all': 'locked until opened'}
- `thing.mn14.vault-key`: item; on Okaz-Teel; {'all': 'on Okaz-Teel until bought, lifted or taken from his body'}
- `thing.mn14.hall-door`: door; the yard; {}
- `thing.mn14.collector-ring`: item; worn by the Collector; {}

## Topics
### How do I get to Blackrose Prison? (`topic.mn14-way`; stages [10]; not essential)
- Intent: Never-Writes-Twice, asked for the way. Tells: the rootworm to Korydon, twenty-five gold, and then the boat to Blackrose for fifteen. From Blackrose's quay it's on foot, east over the marsh and across one stream. It is one great round drum of dark stone with a broken top, on a mound, with eight thick towers set close round it. The Empire built it as a prison, and the people in it now are the descendants of the prisoners. Do not go up to the walls. Find their gate-captain first, on this side of the prison, and see what he wants. The same boat and the same worm bring them back. Does: sets stage 11.
- May state:
  - `fact.mn14.hostile`: The Blackguards' heirs attack any stranger who comes into the prison without leave.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one great round drum of dark stone with a broken top, on a mound above the marsh, with eight thick towers of different heights set close round it and fires burning along the walls.
- The way, as a walker meets it (the journal of stage 90 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country west from Blackrose Prison: across a lake about 240 m wide; then Sheh-Ara (abandoned-village) about 298 m off, on the south side of the way; not drafted yet: if named, promise it, to Blackrose (city) (277 m); then take the boat from Blackrose to Korydon; then take the rootworm from Korydon to Helstrom.
  - The way with most walking: follow the road north from Blackrose Prison: Blackrose (city) about 277 m off, on the north side of the way; not drafted yet: if named, promise it; then a fork in the road; then Tei-Kur (village) about 203 m off, on the east side of the way; not drafted yet: if named, promise it; then a fork in the road; then Oru-Neel (abandoned-village) about 288 m off, on the east side of the way; not drafted yet: if named, promise it; then a fork in the road; then Myroleon (hamlet) about 230 m off, on the north side of the way; not drafted yet: if named, promise it, to The Open Hands (farm) (679 m); then go across country north-west from The Open Hands: across a blackwater swamp about 62 m wide; then Myroleon (hamlet) about 110 m off, on the north-east side of the way; not drafted yet: if named, promise it; then Orji-Hael (station) about 203 m off, on the south-west side of the way; not drafted yet: if named, promise it; then across a blackwater swamp about 18 m wide, to Korydon (town) (778 m); then take the rootworm from Korydon to Helstrom.
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn14.hostile`: knows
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

### How do I walk to Blackrose Prison? (`topic.mn14-on-foot`; stages [10, 11]; not essential)
- Intent: Never-Writes-Twice. Tells: the rootworm to Korydon all the same, then south over the blackwater swamps, past Orji-Hael, whose people live in three giant mushrooms, until they come to Blackrose. The prison is east over the marsh from its quay. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one great round drum of dark stone with a broken top, on a mound above the marsh, with eight thick towers of different heights set close round it and fires burning along the walls.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Korydon; then take the boat from Korydon to Blackrose; then go across country east from Blackrose: Sheh-Ara (abandoned-village) about 289 m off, on the south side of the way; not drafted yet: if named, promise it; then across a stream about 29 m wide, running south-east, to Blackrose Prison (prison) (277 m).
  - The way with most walking: take the rootworm from Helstrom to Korydon; then go across country south-east from Korydon: across a blackwater swamp about 62 m wide; then across a blackwater swamp about 18 m wide; then Orji-Hael (station) about 203 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Myroleon (hamlet) about 110 m off, on the north-east side of the way; not drafted yet: if named, promise it, to The Open Hands (farm) (778 m); then follow the road south from The Open Hands: Myroleon (hamlet) about 229 m off, on the north side of the way; not drafted yet: if named, promise it; then a fork in the road; then Oru-Neel (abandoned-village) about 287 m off, on the east side of the way; not drafted yet: if named, promise it; then a fork in the road; then Tei-Kur (village) about 204 m off, on the east side of the way; not drafted yet: if named, promise it; then a fork in the road; then Blackrose (city) about 285 m off, on the north side of the way; not drafted yet: if named, promise it, to Blackrose Prison (prison) (679 m).
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn14.hostile`: knows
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


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

