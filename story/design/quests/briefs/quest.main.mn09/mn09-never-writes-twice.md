# Dialogue brief: Never-Writes-Twice (MN09 Eurydike's Restless Knights)

Built by quest-write/brief.py from the quest record and the world records. Do not add facts; ask for them.

## What the player can see
- Argonian, female; Outfit: unknown

## What the player cannot see
- Role: the order's officer (npc)
- Factions: none
- Wants: to be left to her work until Nesh-Deeka sends the player over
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
- Nesh-Deeka: the Toh-Reel-Ka's handler at Helstrom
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
### (greeting) (`topic.mn09-nwt-greet`; stages [30]; not essential)
- Intent: Never-Writes-Twice, at the back desk of the Runners' Room, to a player whom she has not been told to deal with. Tells: Nesh-Deeka is the one to report to. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 30:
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

### (greeting) (`topic.mn09-nwt-greet-end`; stages [90]; not essential)
- Intent: Never-Writes-Twice, at the back desk. Tells: she is busy, and Nesh-Deeka has the player's orders. Does: nothing.
- May state:
- Never-Writes-Twice's knowledge at stage 90:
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


## Surroundings (measured from the place's files; the built world is not read back yet)
- Name only these things and the place facts above; say nothing else physical; the truth pass checks the lines once the quest is built.
- near their spot: the Xanmeer (helstrom.TP78Z1NVDQ8JRJP893FR8G52S8): just to the east
- near their spot: the other hut (helstrom.LOOK162FHPLACE): just to the south
- near their spot: the other house (helstrom.LOOK041QGPLACE): just to the south-south-east
- near their spot: the signpost (helstrom.LOOK042QGPLACE): just to the south-south-east

## Already said near you

These people stand in the same place during the same stretch of play, and the player hears them one after another. Each fact below is theirs to say: do not restate it. Say what only you would say, from your own work and stake; where the player needs the fact, point to its owner by name ("ask Wuleen-Sei about the months") in a few words. Do not reuse their wording.

- Nobody else speaks near this person.

