# Owner #111: the story, quests, places and travel after the worldspace split

## The owner's words

"Go through the story and quests as well and see if any issues/conflicts created by this worldspace move or place
moves and reconcile/fix. Think through any other implications for anything else as well."

"Two wrecks may need to move: brindle gull in the east, grey heron in the west. Brindle gull can just come slightly
closer to the coast. The one near Aphon isle - does the player go there in a quest ? Do they go from Aphon isle or the
mainland? If from mainland, move it to somewhere in Topal bay within the mainland worldspace."

## The answer to his question

Yes. The player goes to the Grey Heron in two quests: the pirates' second quest, "The Grey Heron", and the merchants'
second quest, "Iron from the Heron". In both, the player wades out from the jetty at Olvani, a fishing village on the
mainland, and dives (story/design/quests/lines/pirates.md, quest 2; merchants.md, quest 2). Nobody goes there from
Aphon Isle. So the Grey Heron moves into Topal Bay inside the mainland's worldspace, about 210 m south of Olvani, in
30 m of water with water all round it.

## What was decided here

The cells below are in the numbering after the origin moves to (8, -166). The mainland's wall stands 64 cells from the
origin.

- **The Grey Heron** moves to cell (-60.4, -10.5). That is 3.5 cells inside the wall, with 30 m of water at the centre
  and water all round for 60 m.
- **The Brindle Gull** moves to cell (58.7, 29.4) on the Kornakim shoals, closer to the coast. It is 5 cells inside the
  wall and about 160 m off Kornakim, with 24 m of water and water all round for 60 m. It stays a mainland wreck: every
  line puts it on the Kornakim shoals, and its approach is a dive from Arorha.
- **Each move is the research record's `at`.** The database builder now places a map-marked place at its record's
  `at` and keeps its id. The origin move now shifts every research record's `at`, not only those in added.json.
- **The isles' boats.** Arorha's quay to Skeith Isle's south-west beach below Hollow Tide Camp is a new stop, open from
  the start for the fare. Olvani to Bramman's Watch stays as it was. Each boat's crew comes from the mainland end, not
  from the outlaws. Nobody is protected (the quest form's rule): if the crew die, the boat still takes the player
  across. Arorha's boatmen are now harbour boatmen, because the strait has about 650 m of open water and a raft-master
  takes at most 500 m.

## Places near a border

| Place | Cell | Cells from the wall | Plays there? | Done |
|---|---|---|---|---|
| The Grey Heron (shipwreck-m30-m91) | (-67, -15) | 3 beyond | No: it was beyond the wall, and the player reaches it from Olvani | moved (above) |
| Wreck of the Brindle Gull (shipwreck-35-m71) | (63, 25) | 0 | No: on the wall, with no water on its far side | moved (above) |
| Kornakim | (61, 28) | 2 | Yes: a ruin on land, its front on the near side | nothing to do |
| Mistfall Light (lighthouse-9-m114) | (10, -62) | 2 | Yes: a lighthouse on land, reached by the boat from Lilmoth | nothing to do |
| Olvani | (-61, -7) | 3 | Yes: a village on land, its jetty facing into the bay | nothing to do |
| Wreck of the Stormwidow, Hollow Tide Camp | (65, 3), (65, 6) | 1 and 2 beyond, on Skeith's west shore | Yes, inside Skeith's own worldspace, if Skeith's wall leaves sea to their west | done: Skeith's box takes in 3 cells of sea west of its land (to x 61), so both lie inside its wall with water round them; the mainland's wall stops 3 cells short of Skeith's land, leaving at least 4 cells of open water (docs/design/worldspaces.md) |

## Findings and other implications

| # | What | Where | Why the split changes it | Status |
|---|---|---|---|---|
| 1 | "a swim north from the landing" to the Brindle Gull | pirates.md, quest 10 | Marque Landing is on Skeith; the wreck is on the mainland | fixed: the boat to Arorha, a walk up the coast and a short swim out |
| 2 | Water Walking across the strait to Skeith; swimming without it | pirates.md, quests 6 and 7 | The wall stops walking and swimming | fixed: the boat from Arorha to the beach, then a walk north to Marque Landing; the Water Walking scrolls given for the crossing are dropped |
| 3 | Quest 8's cargo run from Hollow Tide to Ysan | pirates.md, quest 8 | The run starts on the isle and ends on the mainland | fixed: the boat back to Arorha first |
| 4 | Quest 11's choice made on the isle | pirates.md, quest 11 | The player is on the mainland after the wreck | fixed: back to the isle by the boat from Arorha |
| 5 | Arorha "the quay the player walks out from" | pirates.md, stop table | It is now a boat stop | fixed |
| 6 | "Arorha's boatmen row to the isle for nobody else" | merchants.md, quest 6 | The route is open from the start | fixed: they take anyone's fare, and the Company paid this one |
| 7 | "the boats back to Soulrest" from Hollow Tide | merchants.md, quest 7 | The player must cross back first | fixed |
| 8 | The Resolute Crest dived from Seafalls | merchants.md, quest 10 | The wreck is in Skeith's worldspace | fixed: the boat to the isle, then a dive from its east shore |
| 9 | MN11's route, directions, terms, errand topic and the return (Grey Tooth 980 m on foot from Arorha) | mn11.yaml; main-plot.md, the quest table | Reaching the isle on foot is walled off | fixed: the boat across to the south-west beach (Grey Tooth about 300 m, Stormwidow about 180 m from the landing); back by the boat from the isle. Played on paper again (it passes). A fresh review ran in two rounds; round 2 found nothing blocking. It added the Arorha marker, a landing marker for the way back, and Hollow Tide's lookouts in the journal |
| 10 | MN11's markers: Arorha's quay, then the Grey Tooth | mn11.yaml placements | A marker across worldspaces points at the travel door | done, as designed: a move to a marker is not a load door, so the compass cannot lead across; as Bethesda does with the Northern Maiden, the marker points at the near end's boat or operator, then at the target once across (quests-on-a-world.md, "Quests across a worldspace's edge"). The boats are the place layer's (nw-09) |
| 11 | Six Skeith places approached from Arorha on foot or by swimming; the Resolute Crest "a long swim from Arorha" | travel_approach rows (made from network.json) | Arorha is in another worldspace | fixed at source: a Skeith stop, and the Resolute Crest's remote reason rewritten. The db stage remakes the rows |
| 12 | travel.py picks each place's nearest stop, with no idea of worldspaces | tools/newworld/travel.py | It could pick a stop across a wall | done: travel.py takes a place's approach only from a stop in its own worldspace (worldspaces.homes), with a test |
| 13 | A boat whose crew are dead still carries the player | the travel build (build.py plan_travel: travel is the operator's dialogue) | Nobody is protected, and an isle must never strand the player | designed, owed by the place layer: the moored boat at each end is an activator with the operator's crossing script, always offered for the fare (worldspaces.md, travel-network.md; nw-09's owed rows, with its read-back row) |
| 14 | Walk and spot anchors past the wall: the pond in Blackwood, the open sea, the Aphon salt water, the Kotherra stream (1 cell from the wall) | tools/newworld/teleports.py WALK and SPOTS | Their landings would be beyond the wall or on an isle | fixed: each moved to the nearest cell of its water kind 8 cells or more inside. The Aphon salt-water spot stays on Aphon Isle, in the isle's own worldspace: only the two isles' regions hold every creature the walk promises there, and the travel power reaches it by cell name |
| 15 | `coc ANWRainbreakerKeep` in the first walk | docs/phases/nw-02-walk.md:99 | The cell name works across worldspaces | nothing to do |
| 16 | The travel power's place pages for Aphon and Skeith | newworld/sources/travel/menu.json | The power moves by cell name (Debug.CenterOnCell), which crosses worldspaces | nothing to do; the map stage remakes the menu |
| 17 | `ArgoniaBlackMarsh` as the one worldspace name (teleports, LOD keys, map data, place extraction, verify) | tools/newworld/teleports.py:50, world/lodkeys.py, world/mapdata.py, places/extract.py, verify.py | The isles are new worldspaces | done: the mainland keeps the name; teleports, map markers and the read-back read a split file in the mainland's frame; LOD keys, the map and lod.sh take the three names from the plan; place extraction refuses an isle place by name until nw-09 |
| 18 | LOD, the map, regions' music and weather | the world-lod skill (LOD for our one worldspace); region records | A region record names its worldspace; LOD and the map are per worldspace | done: the isles' cells take copies of their regions (music, weather, names) with the isle as WNAM; LOD makes all three worlds in one run, each with its own .lod; each WRLD has its own map box and markers |
| 19 | Ecology at the isles (creatures, critters, harvest) | ecology outputs by cell | The placed rows must go into the isle's worldspace | done: the placed rows move with their cells into the isle's worldspace, ids kept (the relabel's proof counts them) |
| 20 | Mark and Recall across worldspaces | docs/research/magic/PROPOSAL.md | Recall moves the player by reference, which Skyrim allows across worldspaces | nothing to do: Recall past a wall is allowed, as Morrowind's was, and walls only stop walking |
| 21 | Lines saying the mainland or an isle can be seen from somewhere (the Grey Tooth seamark, the Aphon signal fires) | place notes; mn11.yaml | Still true: the land is seen in the distance | nothing to do |
| 22 | People who must be seen crossing between isle and mainland | all lines | None: no follower, escort or pursuit crosses. The Brethren's offstage boats to Bala Karag stay offstage | nothing to do |
| 23 | Saves made before the split | the owner's test saves | A reference that moves worldspace is lost from an old save | nothing to do: test saves are remade by every world build |
| 24 | The Atlas and the story explorer | tools/newworld/atlas_state.py, story_explorer.py | The place records and the story changed | the lead's, after landing and the rebuild's db stage: republish both |
| 25 | Region and province pages: the wrecks' dive lengths, the Skeith approaches | story/design/world/regions/*.md, province.md (generated) | They are made from the database | remade by the db stage; nothing written by hand |

Owed at the next rebuild that makes `place` stale anyway: `tools/newworld/place/texsets.py` takes `tex_key` from `tools/newworld/texkey.py` (a path is read from the last folder named textures, not from one ending in the word, such as gv_textures); until then only the read-back uses that reading.

## Left for the next distant-land change (not noticeable in play)

- The object tool's coverage notes five Creation Club mushroom-tree models it found LOD models of that our list lacks
  (`creationclub\_shared\landscape\trees\mania\thinmushroomtree02`, `03`, `04`, `thinmushroomtreecluster02`, `03`).
  Adding them to `tools/newworld/world/lod_models.json` makes the world's map stage and the tree and object steps
  run again (about 40 minutes) for a difference no player would see, so it rides the next change to the plan.
