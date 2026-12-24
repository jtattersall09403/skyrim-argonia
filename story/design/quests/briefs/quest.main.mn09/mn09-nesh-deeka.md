# Dialogue brief: Nesh-Deeka (MN09 The Knights' Tomb)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the Toh-Reel-Ka's handler at Helstrom (npc)
- Factions: none
- Wants: the next step before the Unbound have it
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
- Unbound Digger: one of three Unbound who cannot open the tomb
- Restless Knight: one of the five dead knights in the barracks

## Things lines may name (and only these)
- `thing.mn.keystone`: item; carried by the player; {}
- `thing.mn09.packs`: container; behind the Unbound's fire, in a side room of the barracks wing; {'all': 'unlocked'}
- `thing.mn.paralysis-poison`: item; three in thing.mn09.packs; {}
- `thing.mn09.tomb-door`: door; the end wall of the barracks wing; {}
- `thing.mn09.tomb-chest`: container; in the tomb; {'all': 'unlocked'}
- `thing.mn.bronze-disc`: item; in thing.mn09.tomb-chest; {}

## Topics
### How do I find the tomb at Eurydike? (`topic.mn09-way`; stages [0]; essential: no refusal band)
- Intent: Nesh-Deeka, in the Runners' Room, once the keystone is known to open a tomb at Eurydike (MN08 at 90). Tells: open that tomb and bring her whatever the knights buried with their captain. The Unbound will probably be there first, and they will have packs with them: go through those too, because she still wants to know what the grey paste is that they put into a tree's scar. Ride the rootworm to Gideon for twenty-five gold, leave the city over the East Bridge and by the Coach Gate, then go north-east, with the hamlet of Giovesse on the right, over five small streams. Eurydike is a long grey hall with no roof, on the left, with the bones of a giant bird standing up out of the middle. The tomb is at the far end of the barracks behind it. The knights still walk in there and attack anyone they see, so be ready for them. Checks: nothing. Does: sets stage 10.
- May state:
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
- The way, as a walker meets it (the journal of stage 10 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: take the rootworm from Helstrom to Gideon; then go across country north-east from Gideon: leave by the Blackwood Road over the East Bridge to the Coach Gate; then Gideon South Watch (imperial-ruin) about 251 m off, on the south-east side of the way; then Giovesse (hamlet) about 95 m off, on the south-east side of the way; then across a stream about 27 m wide, running south-west; then across a stream about 16 m wide, running south-west; then across a stream about 19 m wide, running south-west; then across a stream about 18 m wide, running south-west; then across a stream about 20 m wide, running west; then Eurydike (kothringi-ruin) about 83 m off, on the north-west side of the way; not drafted yet: if named, promise it; then Sarth-Hul Station (outpost) about 193 m off, on the south-east side of the way; not drafted yet: if named, promise it; then across a stream about 23 m wide, running south-west, to Hixinoag (village) (584 m).
  - From Hixinoag, what its people tell: go across country south-west from Hixinoag: Sarth-Hul Station (outpost) about 208 m off, on the south-east side of the way; not drafted yet: if named, promise it; then across a stream about 18 m wide, running south-west, to Eurydike (kothringi-ruin) (155 m).
- The way, as a walker meets it (the journal of stage 30 writes down what this line tells; tell it from these, by landmarks, in this speaker's own shape):
  - The usual way: go across country south from Eurydike: Hixinoag (village) about 155 m off, on the east side of the way; not drafted yet: if named, promise it; then Sarth-Hul Station (outpost) about 281 m off, on the east side of the way; not drafted yet: if named, promise it; then across a stream about 17 m wide, running south-west; then across a river about 61 m wide, running south-west; then across a stream about 18 m wide, running south-west; then across a stream about 19 m wide, running south-west; then across a stream about 27 m wide, running south-west; then Giovesse (hamlet) about 108 m off, on the east side of the way; then Gideon South Watch (imperial-ruin) about 251 m off, on the east side of the way, to Gideon (city, on the water, coming in by the Blackwood Road over the East Bridge to the Coach Gate, where the Coach Gate at the west end of the East Bridge is the first thing seen) (460 m); then take the rootworm from Gideon to Helstrom.
- Nesh-Deeka's knowledge at stage 0:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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

### How do I deal with the dead knights? (`topic.mn09-dead`; stages [10]; not essential)
- Intent: Nesh-Deeka, asked about the dead knights. Tells: they died of the flu in their own beds and they have never lain down since. Steel will put them down. So will a healer with the full turning spell; the lesser one is no use on them. Gideon sells it. They are slow to notice someone quiet. Their captain was the best of them, and nobody has been in to see whether he lies still. The same goes for the Unbound, apart from the healer. Does: nothing.
- May state:
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn09.dead-1)
  - Destruction: fight (npc.mn09.unbound-1)
  - Restoration: turn-the-dead (npc.mn09.dead-1)
  - Sneak: sneak-past (npc.mn09.dead-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a long grey-white hall with its roof gone and one gable broken, on the left of the way from Gideon. The barracks wing stands at its back.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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

### What do you know about the grey paste? (`topic.mn09-paste`; stages [10]; not essential)
- Intent: Nesh-Deeka. Tells: the Unbound press it into the scar when they have finished with a tree, and the scar closes over it. No one in the order has got hold of a clean bottle. She would like to know what is in it. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn09.dead-1)
  - Destruction: fight (npc.mn09.unbound-1)
  - Restoration: turn-the-dead (npc.mn09.dead-1)
  - Sneak: sneak-past (npc.mn09.dead-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a long grey-white hall with its roof gone and one gable broken, on the left of the way from Gideon. The barracks wing stands at its back.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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

### (greeting) (`topic.mn09-nesh-waiting`; stages [10]; not essential)
- Intent: Nesh-Deeka, while the packs are still unsearched. Tells: she asks what the Unbound had in their packs. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn09.dead-1)
  - Destruction: fight (npc.mn09.unbound-1)
  - Restoration: turn-the-dead (npc.mn09.dead-1)
  - Sneak: sneak-past (npc.mn09.dead-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a long grey-white hall with its roof gone and one gable broken, on the left of the way from Gideon. The barracks wing stands at its back.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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

### (greeting) (`topic.mn09-nesh-back`; stages [30]; not essential)
- Intent: Nesh-Deeka, when the player comes back from Eurydike. She leads: she asks what the knights buried with their captain (its answer is topic.mn09-report). Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 30:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.

### (greeting) (`topic.mn09-nesh-after`; stages [90]; not essential)
- Intent: Nesh-Deeka, once the disc has been read. Tells: she asks if the player is ready to go down a mine. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.
  - `fact.mn09.disc`: The knight-captain was buried with a bronze disc stamped with a mine's mark, a pick crossed with a tower.

### The knight-captain was buried with this disc. And the grey paste is a poison. (`topic.mn09-report`; stages [30]; essential: no refusal band)
- Intent: Nesh-Deeka, shown the bronze disc. Tells: the pick and tower is the mark of Vicrium, an old ochre and alum mine in the clay country behind Seafalls, in the east. The knights must have had a strongbox there. The order knew that the Unbound had got into Eurydike, and it is good that they never got further than the barracks. She says it as a thing she simply knows. Told that the paste is a paralysis poison, she does not know why anyone would drain a tree and then numb the cut. Spite, perhaps, or madness. It does not matter beside the Eye. She pays a hundred gold. Checks: the player has the disc. Does: sets stage 90.
- May state:
  - `fact.mn09.disc`: The knight-captain was buried with a bronze disc stamped with a mine's mark, a pick crossed with a tower.
  - `fact.mn09.vicrium`: The pick and tower is the mark of Vicrium, an old mine in the clay country behind Seafalls. The knights had a strongbox there.
  - `fact.mn09.knew`: Nesh-Deeka already knew the Unbound had been at Eurydike.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.
- Nesh-Deeka's knowledge at stage 30:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.

### Why would they drain a tree and then seal the cut? (`topic.mn09-why-seal`; stages [90]; not essential)
- Intent: Nesh-Deeka, asked again why the Unbound seal the trees. Tells: she has said that she doesn't know. A tree that has been drained is dying whatever they put in the cut. The player should think about the Eye instead. (She answers nothing; the question stays open.) Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.
  - `fact.mn09.disc`: The knight-captain was buried with a bronze disc stamped with a mine's mark, a pick crossed with a tower.

### What is the seal? (`topic.mn-the-seal`; stages [90]; not essential)
- Intent: Nesh-Deeka, a row of her own on the shared topic. Tells: it is what the Unbound call their grey paste. The player's bottles settle what it is: a poison that paralyses, strong enough to shut a tree's scar. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.
  - `fact.mn09.disc`: The knight-captain was buried with a bronze disc stamped with a mine's mark, a pick crossed with a tower.

### How did you know that? (`topic.mn-how-she-knows`; stages [90]; not essential)
- Intent: Nesh-Deeka, asked how she knew where the Unbound have or have not been. Tells: "We listen." She says no more and asks about the player's road. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.
  - `fact.mn09.disc`: The knight-captain was buried with a bronze disc stamped with a mine's mark, a pick crossed with a tower.

### Remind me what we are hunting, and why. (`topic.mn-the-hunt`; stages [10, 20]; not essential)
- Intent: Nesh-Deeka, her row on the shared topic. Tells: the hunt is for the Eye of Argonia, the jewel cut by the old priest-kings from Hist amber (the trees no longer make solid sap); it lies at the Root, the place under the sea where the roots of every Hist meet, behind a gate the last king sealed; used where it sits it can heal every sick tree. The Unbound drain sap for a draught strong enough to kill the beast that guards the Root, so they mean to reach it first; the order's aim is to find the Root before them and have the player use the Eye there. So far: the keystone from the wreck belongs to the tomb at Eurydike, where the last guards of the kings' road to the Root are buried. Does: nothing.
- May state:
- What the player does at these stages (set it up: who, where, what danger, what they need):
  - One-Handed: fight (npc.mn09.dead-1)
  - Destruction: fight (npc.mn09.unbound-1)
  - Restoration: turn-the-dead (npc.mn09.dead-1)
  - Sneak: sneak-past (npc.mn09.dead-1)
- Directions to give (by landmarks and legs as walked; never paces; a compass point only as a broad opening or for something close): From far off: a long grey-white hall with its roof gone and one gable broken, on the left of the way from Gideon. The barracks wing stands at its back.
- Nesh-Deeka's knowledge at stage 10:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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

### What is Vicrium? (`topic.mn09-vicrium`; stages [90]; not essential)
- Intent: Nesh-Deeka. Tells: an ochre and alum mine in the hills behind Seafalls. The dyers of Aroxhu buy from it, and a few miners still work the upper galleries. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 90:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.
  - `fact.mn09.poison`: The grey paste that the Unbound put in a tree's scar is a paralysis poison.
  - `fact.mn09.question`: The Unbound drain a tree's sap and then numb its scar shut with a poison, when they could simply leave it to die. No one can say why.
  - `fact.mn09.disc`: The knight-captain was buried with a bronze disc stamped with a mine's mark, a pick crossed with a tower.

### (greeting) (`topic.mn09-nesh-tomb`; stages [20]; not essential)
- Intent: Nesh-Deeka, while the tomb is still to be searched. Tells: she asks if the player has been into the tomb. Does: nothing.
- May state:
- Nesh-Deeka's knowledge at stage 20:
  - `fact.mn09.vicrium`: knows
  - `fact.mn09.knew`: knows
  - `fact.mn09.eurydike-road`: knows
  - `fact.mn09.dead`: knows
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
  - `fact.mn09.eurydike-road`: Eurydike lies north-east of Gideon, past Giovesse and over five small streams.
  - `fact.mn09.dead`: The knights of Eurydike walk their barracks. A healer's magic turns the walking dead.


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

