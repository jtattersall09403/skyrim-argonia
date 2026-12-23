# Main quest 7 to Thorn: handover

Quest 7, "The Pale Harvest" (`newworld/story/quests/main/mn07.yaml`), is written up to its end. The part to build first runs
from Nesh-Deeka's order in Helstrom to the player's arrival on Thorn's quay (stages 0, 10 and 20). This page lists what the
places must hold, what the owner has to decide and what could not be done without the game files.

The city facts come from the owner's kit plans in `jtattersall09403/codex-city-kit-builder`: branch `codex/tsonac` at
`d5792ec` and branch `codex/thorn` at `0755efd`. Both are plans that still change. They are extrapolation, not lore, and
each point is checked again when the city is taken in. The people come from the place records and gap row QA22
(`story/lore/extrapolation/gap-register.md`).

## The journey, as the player meets it

1. In Helstrom, Nesh-Deeka tells the player about the wreck, the boatman of Thorn and the way there.
2. The rootworm (25 gold) brings the player up in a ring of stone at Tsonac. The raft quay lies just below the ring to the east. Uphill
   to the west are the market stair, the crooked tree and the stepped shrine.
3. The raft (15 gold) goes to the public landing on Thorn's island quay. Ahead is the bridge to the eastern gate. The city wall,
   the palace towers and the domes stand behind it.
4. Faldren Othril, the boatman, sits by the ferry bench there. **The first build ends when the player reaches him.**
5. Later: over the bridge, through the city, out of the southern gate and down the road to Ysan's jetty, then the swim to the wreck.

A player who will not pay for the raft walks, past two posts that take tolls, from Tsonac's watch arch by Thornway Watch, Cutbank Camp and Fort Thornmoth.

## What each place looks like from far off

- **Tsonac:** a broad stepped shrine with twin stairs, one crooked tree on a ring of stone steps beside it, and flat roofs that climb to a
  lone watch arch.
- **Thorn:** a long pale wall with two winged towers above the palace, and three blue domes and a gold one beside them.
- **Ysan:** a pale stone jetty below a smoking white lime kiln.
- **The wreck:** nothing of it is recorded above the surface, so the marker leads to it. Under water it is a dark hull leaning on grey silt.

## What Tsonac must hold

| Kind | What | Record id | In the kit plan |
|---|---|---|---|
| Spot | where the rootworm puts the player down, with the raft quay in plain sight | none (the travel network's) | RootLanding |
| Person | Meesh-Ralai, an Argonian woman, the raft-master. She must be Tsonac's own raft operator, one person and not a second one. | `npc.mn07.raft-master` | Quay, at the boarding lip |
| Spot | where she stands beside the raft, waiting there at stage 10 by day and night | `marker.mn07.raft` | Quay |
| Thing | the raft at its berth | none | the east edge of the Quay |
| Person | the tree-minder's pupil, who calls the rootworm for the ride home | none (the place record's) | RootLanding |
| Way | the watch arch on the road to Thorn, which leads to a road that a player can walk | none | ThornCauseway |

There are no doors in Tsonac that the quest needs.

## What Thorn must hold

| Kind | What | Record id | In the kit plan |
|---|---|---|---|
| Spot | the arrival, on the island quay itself, where a passenger steps off and where a walker comes off the bridge. It must not cover the western gate or the city, or the journal would say "I have come to the quay" too soon. | `zone.mn07.thorn` | Arrival |
| Person | Faldren Othril, a Dunmer man, the boatman. He must be Thorn's own boat operator, one person. | `npc.mn07.boatman` | Arrival |
| Spot | where he sits or stands by the ferry bench, waiting there from stage 10 to stage 50 by day and night | `marker.mn07.ferry-bench` | Arrival |
| Thing | the ferry bench and the fare mark | none | Arrival |
| Way | the bridge from the island to the eastern gate, always open | none | the bridge and the Water Gate |
| Way | on foot from the eastern gate through the city to the southern gate, and from the western gate to the eastern gate, open in every state of the city | none | the south gate and the saltrice fields |

There are no locked doors in Thorn that the quest needs. The boatman, the landing and both ways through the city must be there in every
outcome of the city's own quests.

## What Ysan and the wreck must hold (after the first build)

- **Ysan:** the jetty's shore end as an arrival (`zone.mn07.ysan`), its outer end (`marker.mn07.ysan-jetty`), the diver Tsatva-Ru on the jetty
  (`npc.mn07.ysan-diver`), and the knotted cords beside her.
- **The wreck:** a door in the hull named "The Pale Harvest" (`door.mn07.hull`), which must be the wreck's own door, with air behind it. The hold
  has the captain at the far end (`npc.mn07.drowned-captain`) with his back to his strongbox (`thing.mn07.strongbox`), and three Drowned
  Sailors and the Drowned Mate (`npc.mn07.crew-1` to `crew-4`). It needs stacked cargo that a quiet player can stay behind.

## Changes owed to other records

These could not be made here, because another agent is rewriting the places.

- **Helstrom's promises:** `newworld/places/helstrom/promises.jsonl`, row p164, quotes quest 7's old stage 20 and old wording. The report to
  Nesh-Deeka is now stage 50.
- **The branch cannot land yet.** `make land` is red at "places' promises (quest text)": Helstrom's and Tsonac's promise rows do not say the new
  quest text. The cure is `python -m tools.places promises helstrom --fill` and the same for Tsonac, each row then judged by hand by the agent
  that owns the places. The steps of the lane check after that one have not run.
- **New promises:** the tables above become rows at Tsonac, Thorn, Ysan and the wreck. The line about the road also passes Thornway Watch, Cutbank
  Camp, Fort Thornmoth, Coldbrine Mine and Marshgate Watch, and each needs its named feature on the road.
- **The fork after Cutbank Camp** has no signpost. The quest says to go right. A signpost there would help.
- **The road from Fort Thornmoth to Thorn:** the road data stops at the fort, about 160 m short of the city. A walker needs a road or a bridge there.
- **The watch arch at Tsonac:** the kit plan has it at the southern end, while the place's `design.md` and the road data have the Thorn road
  leave from the north-east. The quest gives no compass side for the arch. One of the two has to change.
- **The kit's `game.md` for Thorn** gives 540 m down the coast to Ysan. That is the straight line over tidal creeks. The road is about 840 m.
- **The pupil at Tsonac** both calls the rootworm and sells spells at a stall, in two spots. The rootworm needs somebody at the ring at all hours.
- **Fights in the wreck:** its place row expects foes of about level 20. The quest has a captain of level 14 and a crew of level 9, in line with
  quest 8. The place row should follow the quest.

## Questions for the owner

1. **Which ship is the wreck built from?** It was to be Skyrim's ship Katariah, which is a source place and needs your leave. The other way is a hull
   built from a kit of our own. The record names no ship until you say.
2. **May Ysan use a source place?** Its record also takes its buildings from one (Black Marsh, cell 4, -4), so it needs your leave too, or a kit.
3. **What do the drowned crew look like?** The plan said Skyrim's draugr, which are Nordic. The record now has bare bones, as quest 15's drowned
   knights do. Do you agree?
4. **Should any of the wreck show above the water?** You want every place known by its silhouette, but nothing of this one is recorded above the
   surface. A leaning mast would do it.
5. **Is one strongbox enough for two rewards?** Ysan's boatmen pay a share for the captain's strongbox in Ysan's own story hook. Quest 7 opens the
   same box. Should the boatmen pay the player as part of quest 7, or should that hook go?

## New kinds of block

None. Every step uses a block already in `docs/design/blocks.md`.

## What was checked

- **Reviews:** `story/design/quests/review/main-mn-mn07.md` has the rounds and the runs.
- **Form check:** the only faults left are the 15 spots not yet set and the wreck's door. All of them wait on the places.
- **Stage check:** every stage was reached over two runs, on a copy of the quest with stand-in positions. It has to be run again with the real spots.

## What could not be done without the game files

- Setting the spots, binding the hull's door, and casting the raft-master, the boatman and the diver from their places' own people.
- Checking the form numbers the record uses for the strongbox, the gold, the skeletons and the markers. They are copied from other records of
  ours, not looked up here. The keystone's model was not looked up either.
- Compiling quests 1 and 4, so the quests could not be checked as one set from the start.
- Building the plugin, reading the built quest back, playing the built version on paper, and any walk in the game.
- The dialogue. The briefs are in `story/design/quests/briefs/quest.main.mn07/`. The tool that writes them refuses while the wreck's door is
  unbound, so it was run with that one fault set aside. The briefs must be made again once the door is bound.
- The character sheets of Meesh-Ralai, Faldren Othril and Tsatva-Ru, which the dialogue writer needs. Their briefs say so. They come from the
  places' people once Tsonac, Thorn and Ysan have theirs.
