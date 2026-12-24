# Dialogue brief: Nesh-Deeka (MN10 Down into Vicrium)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the Toh-Reel-Ka's handler at Helstrom (npc)
- Factions: none
- Wants: the knights' strongbox opened before the Unbound think of it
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
- Never-Writes-Twice: the order's officer
- Ah-Zish: gallery-boss of Vicrium
- Tar-Weska: a miner of Vicrium who works the headframe

## Things lines may name (and only these)
- `thing.mn10.timber-door`: door; the upper galleries' far end; {}
- `thing.mn10.door-key`: item; on Ah-Zish; {}
- `thing.mn10.adit`: door; the creek bank below the headframe; {}
- `thing.mn10.strongbox`: container; past the smugglers in the lower galleries; {}
- `thing.mn.parchment-map`: item; in thing.mn10.strongbox; {}
- `thing.mn10.rapier`: item; new: a copy of New Armoury's Copper-edged Rapier (021294:ArgoniaNewWorld.esm) under our name; {}
- `thing.mn10.staff`: item; new: a copy of New Armoury's Copper-edged Quarterstaff (0212AD:ArgoniaNewWorld.esm) under our name; {}

## Topics
### How do I get to Vicrium? (`topic.mn10-way`; stages [0]; essential: no refusal band)
- Intent: Nesh-Deeka, in the Runners' Room, once the disc's mark is known for Vicrium's (MN09 at 90). Tells: the knights had a strongbox in Vicrium, and she wants whatever is in it. Ah-Zish is the gallery-boss there, so ask him where it is. Go by the way the player already knows, the rootworm to Tsonac and the raft to Thorn, then take a boat from Thorn's quay to Seafalls for thirty-five gold. From Seafalls follow the road inland to the signpost, take the way to Redclay Watch, and go on past the salt pans they call the Weather Pans and past the watch itself. The hillside is cut open in bands of rust and yellow and has a timber headframe over it. Checks: nothing. Does: sets stage 10.
- May state:
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn09.vicrium`: fact.mn09.vicrium
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn; then take the boat from Thorn to Seafalls; then follow the road north-west from Seafalls: Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then The House on the Line (homestead) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 164 m off, on the west side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 7 m off, on the east side of the way; not drafted yet: if named, promise it; then Redclay Watch (outpost) about 129 m off, on the north-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 260 m off, on the north-west side of the way; not drafted yet: if named, promise it, to Vicrium (mine) (516 m).
  - The way with most walking: take the rootworm from Helstrom to Aroxhu; then go across country south from Aroxhu: across a green marsh about 20 m wide; then across a green marsh about 22 m wide; then across a green marsh about 18 m wide, to Alten Corimont (town) (644 m); then go across country east from Alten Corimont: across a green marsh about 58 m wide, to Gaweja (village) (523 m); then follow the road east from Gaweja: a fork with a signpost (arms: Inoja, Xibcan, Gaweja); then Anvadas (velothi-ruin) about 39 m off, on the south side of the way; not drafted yet: if named, promise it; then Xibcan (hamlet) about 232 m off, on the south side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Gaweja, Redclay Watch, Xibcan); then The Weather Pans (farm) about 203 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 291 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 200 m off, on the north-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 149 m off, on the south-west side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (1054 m); then follow the road south-east from Redclay Watch: Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 76 m off, on the south-west side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 269 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 142 m off, on the south-west side of the way; not drafted yet: if named, promise it, to Vicrium (mine) (136 m).
- The way, as a walker meets it (the journal of stage 20 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: follow the road south-east from Vicrium: Redclay Watch (outpost) about 126 m off, on the north-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 240 m off, on the north-west side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 160 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 7 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it, to Seafalls (village, on the water) (516 m); then take the boat from Seafalls to Thorn; then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: follow the road north-west from Vicrium: The Weather Pans (farm) about 76 m off, on the south-west side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 269 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 142 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (136 m); then follow the road west from Redclay Watch: The Weather Pans (farm) about 184 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 266 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 190 m off, on the north-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 126 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Gaweja, Redclay Watch, Xibcan); then Anvadas (velothi-ruin) about 38 m off, on the south side of the way; not drafted yet: if named, promise it; then Xibcan (hamlet) about 232 m off, on the south side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Inoja, Xibcan, Gaweja), to Gaweja (village) (1054 m); then go across country west from Gaweja: across a green marsh about 58 m wide, to Alten Corimont (town) (523 m); then go across country north from Alten Corimont: across a green marsh about 18 m wide; then across a green marsh about 22 m wide; then across a green marsh about 20 m wide, to Aroxhu (city) (644 m); then take the rootworm from Aroxhu to Helstrom.
- Nesh-Deeka's knowledge at stage 0:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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

### How do I walk to Vicrium? (`topic.mn10-on-foot`; stages [10]; not essential)
- Intent: Nesh-Deeka. Tells: the rootworm to Aroxhu, then south over three small green marshes to the town of Alten Corimont. From there east over a wider marsh to Gaweja, where the road begins. The road runs east, past Xibcan and the Weather Pans, to Redclay Watch, and Vicrium is a short way south-east of the watch. Does: nothing.
- May state:
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn; then take the boat from Thorn to Seafalls; then follow the road north-west from Seafalls: Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then The House on the Line (homestead) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 164 m off, on the west side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 7 m off, on the east side of the way; not drafted yet: if named, promise it; then Redclay Watch (outpost) about 129 m off, on the north-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 260 m off, on the north-west side of the way; not drafted yet: if named, promise it, to Vicrium (mine) (516 m).
  - The way with most walking: take the rootworm from Helstrom to Aroxhu; then go across country south from Aroxhu: across a green marsh about 20 m wide; then across a green marsh about 22 m wide; then across a green marsh about 18 m wide, to Alten Corimont (town) (644 m); then go across country east from Alten Corimont: across a green marsh about 58 m wide, to Gaweja (village) (523 m); then follow the road east from Gaweja: a fork with a signpost (arms: Inoja, Xibcan, Gaweja); then Anvadas (velothi-ruin) about 39 m off, on the south side of the way; not drafted yet: if named, promise it; then Xibcan (hamlet) about 232 m off, on the south side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Gaweja, Redclay Watch, Xibcan); then The Weather Pans (farm) about 203 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 291 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 200 m off, on the north-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 149 m off, on the south-west side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (1054 m); then follow the road south-east from Redclay Watch: Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 76 m off, on the south-west side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 269 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 142 m off, on the south-west side of the way; not drafted yet: if named, promise it, to Vicrium (mine) (136 m).
- The way, as a walker meets it (the journal of stage 20 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: follow the road south-east from Vicrium: Redclay Watch (outpost) about 126 m off, on the north-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 240 m off, on the north-west side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 160 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 7 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it, to Seafalls (village, on the water) (516 m); then take the boat from Seafalls to Thorn; then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: follow the road north-west from Vicrium: The Weather Pans (farm) about 76 m off, on the south-west side of the way; not drafted yet: if named, promise it; then the Thirsty Jugs (farm) about 269 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 142 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (136 m); then follow the road west from Redclay Watch: The Weather Pans (farm) about 184 m off, on the south-west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 266 m off, on the south-west side of the way; not drafted yet: if named, promise it; then Renhu (village) about 190 m off, on the north-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 126 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Gaweja, Redclay Watch, Xibcan); then Anvadas (velothi-ruin) about 38 m off, on the south side of the way; not drafted yet: if named, promise it; then Xibcan (hamlet) about 232 m off, on the south side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Inoja, Xibcan, Gaweja), to Gaweja (village) (1054 m); then go across country west from Gaweja: across a green marsh about 58 m wide, to Alten Corimont (town) (523 m); then go across country north from Alten Corimont: across a green marsh about 18 m wide; then across a green marsh about 22 m wide; then across a green marsh about 20 m wide, to Aroxhu (city) (644 m); then take the rootworm from Aroxhu to Helstrom.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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

### (greeting) (`topic.mn10-nesh-early`; stages [10, 15, 16]; not essential)
- Intent: Nesh-Deeka, before the player brings anything from Vicrium. Tells: she asks whether the knights' strongbox has been found. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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

### (greeting) (`topic.mn10-nesh-back`; stages [20]; not essential)
- Intent: Nesh-Deeka, when the player comes back from Vicrium. She leads: she asks what was in the knights' strongbox (its answer is topic.mn10-report). Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 20:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.

### (greeting) (`topic.mn10-nesh-choose`; stages [30]; not essential)
- Intent: Nesh-Deeka, waiting for the choice. Tells: she asks which it will be, the rapier or the quarterstaff. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 30:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.

### (greeting) (`topic.mn10-nesh-after`; stages [40, 41]; not essential)
- Intent: Nesh-Deeka, after the hand-over. Tells: the player should talk to Never-Writes-Twice, who is over at the back desk. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 40:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### The knights' strongbox had this map in it. (`topic.mn10-report`; stages [20]; essential: no refusal band)
- Intent: Nesh-Deeka, shown the map. Tells: seven towers in the sea and a crag like a tooth; reading that is a job for her officer. The Unbound have not been to Vicrium, so the order is ahead for once. She says it as a thing she simply knows. Then she makes the player a Toh-Wo, a Secret-Speaker, the second rank of the Toh-Reel-Ka, gives two hundred gold with it, and offers the order's gift, a rapier or a quarterstaff. Checks: the player has the map. Does: sets stage 30.
- May state:
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.
- Nesh-Deeka's knowledge at stage 20:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.

### I'll take the rapier. (`topic.mn10-rapier`; stages [30]; essential: no refusal band)
- Intent: Nesh-Deeka. Tells: she hands it over. From now on the player reports to her officer, Never-Writes-Twice, at the back desk of this room; show her the map. Does: sets stage 40, whose start gives the rapier.
- May state:
- Nesh-Deeka's knowledge at stage 30:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.

### I'll take the quarterstaff. (`topic.mn10-staff`; stages [30]; essential: no refusal band)
- Intent: Nesh-Deeka. Tells: she hands it over. From now on the player reports to her officer, Never-Writes-Twice, at the back desk of this room; show her the map. Does: sets stage 41, whose start gives the quarterstaff.
- May state:
- Nesh-Deeka's knowledge at stage 30:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.

### What does Toh-Wo mean? (`topic.mn-ranks`; stages [40, 41]; not essential)
- Intent: Nesh-Deeka, her row on the shared topic. Tells: Toh is secret and Wo is speaker, so a Toh-Wo is trusted to speak for the order. The next rank is Reel-Ka, Warrior. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 40:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### How did you know that? (`topic.mn-how-she-knows`; stages [40, 41]; not essential)
- Intent: Nesh-Deeka, asked how she knew where the Unbound have or have not been. Tells: "We listen." She says no more and asks about the player's road. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 40:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### (greeting) (`topic.mn10-nesh-end`; stages [90]; not essential)
- Intent: Nesh-Deeka, once the player works for Never-Writes-Twice. Tells: the player has a new master now, and should not waste her time. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.

### Remind me what we are hunting, and why. (`topic.mn-the-hunt`; stages [10, 15, 16]; not essential)
- Intent: Nesh-Deeka, her row on the shared topic. Tells: the hunt is for the Eye of Argonia, the jewel cut by the old priest-kings from Hist amber (the trees no longer make solid sap); it lies at the Root, the place under the sea where the roots of every Hist meet, behind a gate the last king sealed; used where it sits it can heal every sick tree. The Unbound drain sap for a draught strong enough to kill the beast that guards the Root, so they mean to reach it first; the order's aim is to find the Root before them and have the player use the Eye there. So far: the knight-captain's bronze disc has Vicrium's mark on it, and the knights left a strongbox in that mine. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - Pickpocket: pickpocket (npc.mn.ah-zish)
  - Speech: persuade (npc.mn.ah-zish)
  - Archery: kill-from-range (npc.mn10.crocodiles-1)
  - Sneak: sneak-past (npc.mn10.crocodiles-1)
  - One-Handed: fight (npc.mn10.smugglers-1)
  - Sneak: sneak-past (npc.mn10.smugglers-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a hillside cut open in bands of rust and yellow, with a timber headframe standing over it and a creek at its foot.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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

### How did you know that the Unbound never reached Vicrium? (`topic.mn10-how-she-knew`; stages [90]; not essential)
- Intent: Nesh-Deeka, asked how she knew where the Unbound have or have not been. Tells: "We listen." She says no more and asks about the player's road. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn10.not-yet`: knows
  - `fact.mn10.vicrium-road`: knows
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
  - `fact.mn10.vicrium-road`: Vicrium lies up the road from Seafalls: the way to Redclay Watch at the signpost, past the Weather Pans and Redclay Watch, to a hillside cut in bands of rust and yellow.
  - `fact.mn10.door`: Ah-Zish carries the only key to the lower galleries, and no pick opens the door.
  - `fact.mn10.adit`: An old flooded adit on the creek bank below the headframe also leads into the lower galleries. Crocodiles nest in it, and smugglers came in by it.
  - `fact.mn10.map`: The knights' strongbox had an old parchment map in it, showing seven towers standing in the sea and a crag shaped like a tooth on an island.
  - `fact.mn10.not-yet`: The Unbound have not reached Vicrium.


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

