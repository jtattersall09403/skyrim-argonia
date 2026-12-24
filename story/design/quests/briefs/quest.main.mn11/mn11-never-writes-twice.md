# Dialogue brief: Never-Writes-Twice (MN11 The Grey Tooth)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the order's officer (npc)
- Factions: none
- Wants: no tree, and nobody allied with one, able to make another Umbriel (plot §4)
- Fears: what Cuts-the-Old-Knot knows of the cellar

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
- Tah-Leesh: a young scout of the Unbound, tribeless
- Collector's Hireling: one of the Collector's three hired men

## Things lines may name (and only these)
- `thing.mn.collector-rubbing`: item; on a crate beside the empty niche in the Grey Tooth Cave; {'all': 'in the cave until taken; reading it moves the quest'}
- `thing.mn.marker-stone`: item; in thing.mn.ballast-crate; {'before-90': 'in the crate or carried', 'after-90': 'with Never-Writes-Twice'}
- `thing.mn.ballast-crate`: container; in the Stormwidow's hold, among the other ballast crates, past the scouts' fire; {}
- `thing.mn.seal-recipe`: item; in thing.mn11.scout-pack; {}
- `thing.mn11.scout-scrap`: item; carried by Tah-Leesh; {}
- `thing.mn11.scout-pack`: container; beside the scouts' fire in the Stormwidow's hold; {'all': 'unlocked; three bottles of paralysis poison, imp stool and canis root in it with the recipe'}

## Topics
### How do I reach the Grey Tooth? (`topic.mn11-way`; stages [0]; essential: no refusal band)
- Intent: Never-Writes-Twice, at the back desk of the Runners' Room, once she has recognised the crag (MN10 at 90). Tells: the player goes to the Grey Tooth on Skeith Isle. Ennodius Vanin, the Imperial relic-dealer they call the Collector, wants the Eye as well, and he has men digging in a small cave on the north face of the crag. She wants to know what they found. Fight them or go round them, as the player likes. Go by Tsonac and Thorn, take the boat to Archon, another to Arorha, and a third across to the south-west beach of the isle. The fares come to a hundred and thirty gold. Smugglers camp above the beach and shoot at strangers. The Grey Tooth is the tall crag inland to the east, leaning over like a bad tooth; the Collector's men have a fire at the foot of the goat-path on its south side, and a pirate lookout sits near the top. Part of the way up the goat-path a ledge runs round to the cave, which is high on the north side. Checks: nothing. Does: sets stage 10.
- May state:
  - `fact.mn11.collector-men`: The Collector's hired men camp at the foot of the Grey Tooth's goat-path and dig in the small cave on its north face.
  - `fact.mn11.skeith-road`: Boats run from Thorn to Archon, from Archon to Arorha, and from Arorha to the south-west beach of Skeith Isle. The Grey Tooth stands inland to the east of that beach, and smugglers camp above it.
  - `fact.mn10.grey-tooth`: fact.mn10.grey-tooth
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn; then take the boat from Thorn to Archon; then take the boat from Archon to Arorha.
  - The way with most walking: take the rootworm from Helstrom to Aroxhu; then go across country east from Aroxhu: across a green marsh about 58 m wide; then The Bed Nest (tribal-camp) about 214 m off, on the south side of the way; not drafted yet: if named, promise it; then across a green marsh about 45 m wide, to Tazhul (outpost) (832 m); then go across country east from Tazhul: across a green marsh about 45 m wide; then Joxhi (village) about 299 m off, on the north side of the way; not drafted yet: if named, promise it, to Inoja (town) (417 m); then follow the road east from Inoja: The Weapon Mat (tribal-camp) about 210 m off, on the north-east side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Yina, Arorha, Inoja); then a fork with a signpost (arms: Yuva-Goli, Inoja, Arorha), to Arorha (village, on the water) (744 m).
  - From Arorha, what its people tell: go across country east from Arorha: across a shallow coast about 23 m wide; then Hollow Tide (outlaw-camp) about 188 m off, on the south side of the way; not drafted yet: if named, promise it; then the ground rises about 17 m; then Marque Landing (outlaw-camp) about 188 m off, on the north side of the way; not drafted yet: if named, promise it; then the ground rises about 17 m; then the ground rises about 15 m; then Rainbreaker Keep (keep) about 251 m off, on the north side of the way; not drafted yet: if named, promise it, to The Grey Tooth (peak) (976 m).
- The way, as a walker meets it (the journal of stage 35 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country south-west from Wreck of the Stormwidow: Hollow Tide (outlaw-camp) about 185 m off, on the north-west side of the way; not drafted yet: if named, promise it; then across a green marsh about 56 m wide; then across a shallow coast about 20 m wide; then across a river about 55 m wide, running south-east; then Redclay Watch (outpost) about 205 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 252 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Renhu (village, on the water) (900 m); then follow the road south-west from Renhu: The Weather Pans (farm) about 196 m off, on the south-east side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 270 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 132 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (195 m); then follow the road south-east from Redclay Watch: Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 7 m off, on the west side of the way; not drafted yet: if named, promise it; then The Thirsty Jugs (farm) about 164 m off, on the west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 0 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it, to Seafalls (village, on the water) (652 m); then take the boat from Seafalls to Thorn; then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: go across country north-west from Wreck of the Stormwidow: across a shallow coast about 910 m wide; then Hollow Tide (outlaw-camp) about 143 m off, on the north-east side of the way; not drafted yet: if named, promise it; then across a shallow coast about 23 m wide, to Arorha (village, on the water) (817 m); then follow the road west from Arorha: a fork with a signpost (arms: Yuva-Goli, Inoja, Arorha); then a fork with a signpost (arms: Yina, Arorha, Inoja); then The Weapon Mat (tribal-camp) about 211 m off, on the north-east side of the way; not drafted yet: if named, promise it, to Inoja (town) (744 m); then go across country west from Inoja: across a green marsh about 45 m wide; then Joxhi (village) about 299 m off, on the north side of the way; not drafted yet: if named, promise it; then across a green marsh about 16 m wide, to Tazhul (outpost) (417 m); then go across country west from Tazhul: across a green marsh about 45 m wide; then The Bed Nest (tribal-camp) about 214 m off, on the south side of the way; not drafted yet: if named, promise it; then across a green marsh about 58 m wide, to Aroxhu (city) (832 m); then take the rootworm from Aroxhu to Helstrom.
- The way, as a walker meets it (the journal of stage 40 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country south-west from Wreck of the Stormwidow: Hollow Tide (outlaw-camp) about 185 m off, on the north-west side of the way; not drafted yet: if named, promise it; then across a green marsh about 56 m wide; then across a shallow coast about 20 m wide; then across a river about 55 m wide, running south-east; then Redclay Watch (outpost) about 205 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 252 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Renhu (village, on the water) (900 m); then follow the road south-west from Renhu: The Weather Pans (farm) about 196 m off, on the south-east side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 270 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 132 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (195 m); then follow the road south-east from Redclay Watch: Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 7 m off, on the west side of the way; not drafted yet: if named, promise it; then The Thirsty Jugs (farm) about 164 m off, on the west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 0 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it, to Seafalls (village, on the water) (652 m); then take the boat from Seafalls to Thorn; then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: go across country north-west from Wreck of the Stormwidow: across a shallow coast about 910 m wide; then Hollow Tide (outlaw-camp) about 143 m off, on the north-east side of the way; not drafted yet: if named, promise it; then across a shallow coast about 23 m wide, to Arorha (village, on the water) (817 m); then follow the road west from Arorha: a fork with a signpost (arms: Yuva-Goli, Inoja, Arorha); then a fork with a signpost (arms: Yina, Arorha, Inoja); then The Weapon Mat (tribal-camp) about 211 m off, on the north-east side of the way; not drafted yet: if named, promise it, to Inoja (town) (744 m); then go across country west from Inoja: across a green marsh about 45 m wide; then Joxhi (village) about 299 m off, on the north side of the way; not drafted yet: if named, promise it; then across a green marsh about 16 m wide, to Tazhul (outpost) (417 m); then go across country west from Tazhul: across a green marsh about 45 m wide; then The Bed Nest (tribal-camp) about 214 m off, on the south side of the way; not drafted yet: if named, promise it; then across a green marsh about 58 m wide, to Aroxhu (city) (832 m); then take the rootworm from Aroxhu to Helstrom.
- Never-Writes-Twice's knowledge at stage 0:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### How do I walk to Skeith Isle? (`topic.mn11-on-foot`; stages [10]; not essential)
- Intent: Never-Writes-Twice. Tells: the rootworm to Aroxhu, then east across country, over two green marshes to the outpost of Tazhul and one more to Inoja. The road runs east from Inoja, and at both signposts the player takes the way to Arorha. The isle itself is only reached by the boat from Arorha. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn.vanin-hireling-1)
  - Sneak: sneak-past (npc.mn.vanin-hireling-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one tall grey crag, smooth-sided, leans over the whole isle like a bad tooth. The goat-path climbs its south face from a campfire. The cave is high in the north face, along a ledge from the goat-path.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Tsonac; then take the boat from Tsonac to Thorn; then take the boat from Thorn to Archon; then take the boat from Archon to Arorha.
  - The way with most walking: take the rootworm from Helstrom to Aroxhu; then go across country east from Aroxhu: across a green marsh about 58 m wide; then The Bed Nest (tribal-camp) about 214 m off, on the south side of the way; not drafted yet: if named, promise it; then across a green marsh about 45 m wide, to Tazhul (outpost) (832 m); then go across country east from Tazhul: across a green marsh about 45 m wide; then Joxhi (village) about 299 m off, on the north side of the way; not drafted yet: if named, promise it, to Inoja (town) (417 m); then follow the road east from Inoja: The Weapon Mat (tribal-camp) about 210 m off, on the north-east side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Yina, Arorha, Inoja); then a fork with a signpost (arms: Yuva-Goli, Inoja, Arorha), to Arorha (village, on the water) (744 m).
  - From Arorha, what its people tell: go across country east from Arorha: across a shallow coast about 23 m wide; then Hollow Tide (outlaw-camp) about 188 m off, on the south side of the way; not drafted yet: if named, promise it; then the ground rises about 17 m; then Marque Landing (outlaw-camp) about 188 m off, on the north side of the way; not drafted yet: if named, promise it; then the ground rises about 17 m; then the ground rises about 15 m; then Rainbreaker Keep (keep) about 251 m off, on the north side of the way; not drafted yet: if named, promise it, to The Grey Tooth (peak) (976 m).
- The way, as a walker meets it (the journal of stage 35 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country south-west from Wreck of the Stormwidow: Hollow Tide (outlaw-camp) about 185 m off, on the north-west side of the way; not drafted yet: if named, promise it; then across a green marsh about 56 m wide; then across a shallow coast about 20 m wide; then across a river about 55 m wide, running south-east; then Redclay Watch (outpost) about 205 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 252 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Renhu (village, on the water) (900 m); then follow the road south-west from Renhu: The Weather Pans (farm) about 196 m off, on the south-east side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 270 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 132 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (195 m); then follow the road south-east from Redclay Watch: Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 7 m off, on the west side of the way; not drafted yet: if named, promise it; then The Thirsty Jugs (farm) about 164 m off, on the west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 0 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it, to Seafalls (village, on the water) (652 m); then take the boat from Seafalls to Thorn; then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: go across country north-west from Wreck of the Stormwidow: across a shallow coast about 910 m wide; then Hollow Tide (outlaw-camp) about 143 m off, on the north-east side of the way; not drafted yet: if named, promise it; then across a shallow coast about 23 m wide, to Arorha (village, on the water) (817 m); then follow the road west from Arorha: a fork with a signpost (arms: Yuva-Goli, Inoja, Arorha); then a fork with a signpost (arms: Yina, Arorha, Inoja); then The Weapon Mat (tribal-camp) about 211 m off, on the north-east side of the way; not drafted yet: if named, promise it, to Inoja (town) (744 m); then go across country west from Inoja: across a green marsh about 45 m wide; then Joxhi (village) about 299 m off, on the north side of the way; not drafted yet: if named, promise it; then across a green marsh about 16 m wide, to Tazhul (outpost) (417 m); then go across country west from Tazhul: across a green marsh about 45 m wide; then The Bed Nest (tribal-camp) about 214 m off, on the south side of the way; not drafted yet: if named, promise it; then across a green marsh about 58 m wide, to Aroxhu (city) (832 m); then take the rootworm from Aroxhu to Helstrom.
- The way, as a walker meets it (the journal of stage 40 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country south-west from Wreck of the Stormwidow: Hollow Tide (outlaw-camp) about 185 m off, on the north-west side of the way; not drafted yet: if named, promise it; then across a green marsh about 56 m wide; then across a shallow coast about 20 m wide; then across a river about 55 m wide, running south-east; then Redclay Watch (outpost) about 205 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 252 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Renhu (village, on the water) (900 m); then follow the road south-west from Renhu: The Weather Pans (farm) about 196 m off, on the south-east side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 270 m off, on the south-east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 132 m off, on the south-east side of the way; not drafted yet: if named, promise it, to Redclay Watch (outpost) (195 m); then follow the road south-east from Redclay Watch: Renhu (village) about 190 m off, on the east side of the way; not drafted yet: if named, promise it; then Vicrium (mine) about 0 m off, on the south side of the way; not drafted yet: if named, promise it; then The Weather Pans (farm) about 7 m off, on the west side of the way; not drafted yet: if named, promise it; then The Thirsty Jugs (farm) about 164 m off, on the west side of the way; not drafted yet: if named, promise it; then The House on the Line (homestead) about 0 m off, on the south-west side of the way; not drafted yet: if named, promise it; then a fork with a signpost (arms: Redclay Watch, Seafalls); then Seafalls Lighthouse (lighthouse) about 133 m off, on the east side of the way; not drafted yet: if named, promise it, to Seafalls (village, on the water) (652 m); then take the boat from Seafalls to Thorn; then take the boat from Thorn to Tsonac; then take the rootworm from Tsonac to Helstrom.
  - The way with most walking: go across country north-west from Wreck of the Stormwidow: across a shallow coast about 910 m wide; then Hollow Tide (outlaw-camp) about 143 m off, on the north-east side of the way; not drafted yet: if named, promise it; then across a shallow coast about 23 m wide, to Arorha (village, on the water) (817 m); then follow the road west from Arorha: a fork with a signpost (arms: Yuva-Goli, Inoja, Arorha); then a fork with a signpost (arms: Yina, Arorha, Inoja); then The Weapon Mat (tribal-camp) about 211 m off, on the north-east side of the way; not drafted yet: if named, promise it, to Inoja (town) (744 m); then go across country west from Inoja: across a green marsh about 45 m wide; then Joxhi (village) about 299 m off, on the north side of the way; not drafted yet: if named, promise it; then across a green marsh about 16 m wide, to Tazhul (outpost) (417 m); then go across country west from Tazhul: across a green marsh about 45 m wide; then The Bed Nest (tribal-camp) about 214 m off, on the south side of the way; not drafted yet: if named, promise it; then across a green marsh about 58 m wide, to Aroxhu (city) (832 m); then take the rootworm from Aroxhu to Helstrom.
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### Who is Ennodius Vanin? (`topic.mn11-collector`; stages [10, 20, 30]; not essential)
- Intent: Never-Writes-Twice. Tells: he is an Imperial who buys and sells old things out of a warehouse full of them, and he has wanted the Eye for longer than the Unbound have. He sells whatever he learns to whoever pays. He does his digging with other people's hands. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn.vanin-hireling-1)
  - Sneak: sneak-past (npc.mn.vanin-hireling-1)
  - One-Handed: fight (npc.mn.unbound-scout-1)
  - Sneak: sneak-past (npc.mn.unbound-scout-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one tall grey crag, smooth-sided, leans over the whole isle like a bad tooth. The goat-path climbs its south face from a campfire. The cave is high in the north face, along a ledge from the goat-path.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a ship lies on the beach south of the landing with her hull half buried in grey sand. The door into her hold is in the side of the hull.
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### (greeting) (`topic.mn11-nwt-waiting`; stages [10, 20, 30]; not essential)
- Intent: Never-Writes-Twice, while the player is still on the errand. Tells: she asks what the Collector's men found at the Grey Tooth. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn.vanin-hireling-1)
  - Sneak: sneak-past (npc.mn.vanin-hireling-1)
  - One-Handed: fight (npc.mn.unbound-scout-1)
  - Sneak: sneak-past (npc.mn.unbound-scout-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one tall grey crag, smooth-sided, leans over the whole isle like a bad tooth. The goat-path climbs its south face from a campfire. The cave is high in the north face, along a ledge from the goat-path.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a ship lies on the beach south of the landing with her hull half buried in grey sand. The door into her hold is in the side of the hull.
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### (greeting) (`topic.mn11-nwt-back`; stages [35, 40]; not essential)
- Intent: Never-Writes-Twice, when the player comes back from Skeith Isle. She leads: she can see that the player has something for her (its answer is topic.mn11-give-stone). Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 35:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
- The player already knows at stage 35 (anything else is explained when first named):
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

### I found this stone aboard the Stormwidow. (`topic.mn11-give-stone`; stages [35, 40]; essential: no refusal band)
- Intent: Never-Writes-Twice, given the marker stone. Tells: she knows these towers. They are the drowned spires off Lilmoth, which stood on dry land in the old kings' day. One of them is cut deeper than the rest, with its top cut off short. The player should go to Bell Station, the divers' station east of Lilmoth, because the divers there will know which spire is marked. She pays a hundred gold. Then, as if it hardly matters, she says that she supposes the scouts talked about Fort Chalkmoth, up on the mesa above Noota-Nara, two boats beyond Archon. The Unbound like to say that something moans in the cellar. It's the wind. Fort Chalkmoth is an Archwarden fort like any other. Checks: the player has the stone. Does: sets stage 90, whose start takes the stone and gives the gold.
- May state:
  - `fact.mn11.lilmoth-spires`: The marked tower is one of the drowned spires off Lilmoth, and the divers of Bell Station will know which.
  - `fact.mn11.fort-like-any`: Never-Writes-Twice says that Fort Chalkmoth is a fort like any other, and that what moans in its cellar is the wind.
  - `fact.mn11.marker-stone`: The player can see on the kings' marker stone seven drowned towers, with one of them marked.
- Never-Writes-Twice's knowledge at stage 35:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
- The player already knows at stage 35 (anything else is explained when first named):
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

### What is Fort Chalkmoth? (`topic.mn-fort-chalkmoth`; stages [90]; not essential)
- Intent: Never-Writes-Twice, first speaker of this shared topic. Tells: an old Legion fort on the Chixathe Mesa, just north-west of Noota-Nara, with chalk-white walls. Boats go from Archon to Inoja and from Inoja to Noota-Nara. A walker can take the rootworm to Tsonac and go south over the marsh instead. The Archwardens, the soldiers who man the marsh's old forts and roads for its rulers, have a garrison there and guard the chalk carts. She served there. There is nothing in the cellar but the cold. Does: nothing.
- May state:
  - `fact.mn11.fort-like-any`: Never-Writes-Twice says that Fort Chalkmoth is a fort like any other, and that what moans in its cellar is the wind.
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### What is Bell Station? (`topic.mn11-bell-station`; stages [90]; not essential)
- Intent: Never-Writes-Twice. Tells: a few huts on a bare islet east of Lilmoth, with a boat from the city's quay. The merchants of Lilmoth pay a crew of divers there to bring up bronze and carved stone from the spires. Does: nothing.
- May state:
  - `fact.mn11.lilmoth-spires`: The marked tower is one of the drowned spires off Lilmoth, and the divers of Bell Station will know which.
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### (greeting) (`topic.mn11-nwt-greet`; stages [90]; not essential)
- Intent: Never-Writes-Twice, after the report. Tells: Bell Station, before the Unbound think of it. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 90:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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

### Remind me what we are hunting, and why. (`topic.mn-the-hunt`; stages [10, 20, 30]; not essential)
- Intent: Never-Writes-Twice, her row on the shared topic. Tells: the hunt is for the Eye of Argonia, the jewel cut by the old priest-kings from Hist amber (the trees no longer make solid sap); it lies at the Root, the place under the sea where the roots of every Hist meet, behind a gate the last king sealed; used where it sits it can heal every sick tree. The Unbound drain sap for a draught strong enough to kill the beast that guards the Root, so they mean to reach it first; the order's aim is to find the Root before them and have the player use the Eye there. So far: the knights' map led to the Grey Tooth on Skeith Isle, where a carved stone of the old kings once stood that shows the way to the Root. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn.vanin-hireling-1)
  - Sneak: sneak-past (npc.mn.vanin-hireling-1)
  - One-Handed: fight (npc.mn.unbound-scout-1)
  - Sneak: sneak-past (npc.mn.unbound-scout-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: one tall grey crag, smooth-sided, leans over the whole isle like a bad tooth. The goat-path climbs its south face from a campfire. The cave is high in the north face, along a ledge from the goat-path.
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a ship lies on the beach south of the landing with her hull half buried in grey sand. The door into her hold is in the side of the hull.
- Never-Writes-Twice's knowledge at stage 10:
  - `fact.mn11.lilmoth-spires`: knows
  - `fact.mn11.skeith-road`: knows
  - `fact.mn11.collector-men`: knows
  - `fact.mn11.fort-like-any`: knows
  - `fact.mn11.cellar-words`: hides: the cellar has the order's dreamers in it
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


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

