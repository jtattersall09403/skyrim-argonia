# Main quest 7: what waits on the places

Quest 7, "The Pale Harvest" (`newworld/story/quests/main/mn07.yaml`), takes the player from Helstrom to Tsonac and Thorn, out of Thorn to Ysan
and the wreck, and home. No other main quest lies between it and the departure from Thorn: quest 8 starts in Helstrom. Its record, reviews,
paper runs and lines are done. This page lists what its game files wait on, place by place. A place's agent sets each spot as it takes its kit in
and strikes its rows here; when the page is empty the quest is compiled, built and read back by the skill quest-build.

Tsonac's spots are set (`newworld/places/tsonac/quests.jsonl`, `people.jsonl`; the way on foot from the quay to the Thorn Gate and the world's
road measured by `places reach`). Kit names below are those of `jtattersall09403/codex-city-kit-builder`, branch `build/thorn-exterior` (8cef859b).

## Thorn

| What | Record id | Kit spot or space |
|---|---|---|
| Faldren Othril, the boatman: Thorn's own boat operator, one person | `npc.mn07.boatman` | |
| his seat and stand by the ferry bench, there by day and night while the quest is at 10 to 50 | `marker.mn07.ferry-bench` | `ferry-landing.sit`, `ferry-landing.stand` |
| where a passenger lands | none | `ferry-landing.arrive` |
| the way he tells, open in every state of the city: bridge, water gate, the grain scales, the market with the tall carved stone, left to the southern gate | none | spaces Bridge, WaterGate, WeighYard, GrainBend, Market, Coldbrine |
| the way in on foot from the west to the quay | none | `fort-road.*` |
| about 160 m of road between Fort Thornmoth and the city's western gate, proved with `places reach` | none | |

## Ysan

Ysan is built from a kit of its own (kit repository, branch `build/ysan`): a stone giant that is being put back together on the beach, its
head beside the jetty. The jetty stands in our files, and the marker at its end and the diver's spot by the knotted cords are rows of
`newworld/places/ysan/quests.jsonl`. Tsatva-Ru's sheet is in the record's cast and moves to Ysan's people file when it has one. The jetty's
shore end is at 224246, 135018, 88, for a record that wants the arrival there. The way from the road to the jetty's end is 154 m on the
walking mesh (`reach ysan`, 24 Dec).

Low land lies 139 to 218 m due east of Ysan, between it and the wreck (measured on the terrain). The lines send the player to swim to it, cross
it and dive off its far shore, so the shore opposite the jetty and the shore above the wreck are left free to climb.

## The wreck (`shipwreck-33-m67`), built from our own kit

| What | Record id |
|---|---|
| its own hull door, named "The Pale Harvest", bound as `shipwreck-33-m67:door:<key>`, with air behind it | `door.mn07.hull` |
| the map marker | `marker.mn07.place` |
| the captain at the far end of the hold with his back to his strongbox | `npc.mn07.drowned-captain`, `thing.mn07.strongbox` |
| four of the crew: three sailors and the mate, bare bones | `npc.mn07.crew-1` to `npc.mn07.crew-4` |
| stacked cargo that a quiet player can stay behind | none |
| one cross-yard above the water, with gulls on it, seen from the island | none |

The ground there is 5 m under the water: the hull is made to lie wholly under it. Its place row expects foes of about level 20; the quest has a
captain of level 14 and a crew of level 9, in line with quest 8, and the row follows the quest.

## On the roads between

- A signpost at the fork after Cutbank Camp, where the player goes right for the fort.
- Thornway Watch, Cutbank Camp, Fort Thornmoth, Coldbrine Mine and Marshgate Watch each beside the road with the feature that tells it, and the
  signpost with the arm for Ysan before the long bridge.

## Then

1. `python3 -m tools.questform compile quest.main.mn07`: no line left.
2. `python3 -m tools.questform.sketch`'s walk and `make questform reach` with the real spots.
3. quest-build sections 2 to 5, with the second paper playtest on the built quest.
