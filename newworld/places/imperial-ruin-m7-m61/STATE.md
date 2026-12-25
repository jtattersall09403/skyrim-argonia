# Calvian Waystation (imperial-ruin-m7-m61): state

- **What it is**: a roofless Imperial road post with five hostile scavengers camped in it, built custom from the Gideon kit's
  ruin pieces (owner, #131, item 44). Design and reasons: [design.md](design.md).
- **Kit side**: branch `build/calvian` of the kit repository, `cities/calvian` (`ruin.py` the walls, `plinth.py` the plinth,
  `yard.py` the three corners).
- **Done**: walls, arch, tower stump, plinth and eagle; camp, tower corner and lookout furnished; five people with their
  hours; the courier's chest, the leader's box, the scrap sack and the food barrel stocked. The built check is 26 of 26, and
  the chest and the tower corner are reached from the road.
- **None, on purpose**: no room and no door (never designed for one), no talk (always hostile), no service, no law, no banner.
  No quest is set here yet; the Chainbreakers' The Catch-Captain comes when that line is passed by the owner.
- **Owed**: idle markers (0 of 2); promise rows for the sentences of the record and the people that have none
  (`python -m tools.places promises imperial-ruin-m7-m61 --check` lists them); an agent's walk when the owner asks for a walk
  session (new shapes: the plinth's hollow with its chest, the arch).
- **Designed and not yet built**: the list at the end of design.md.
- **Decisions**: the plinth is made (no held piece has a hollow); the eagle is Black Marsh's stone bird; the old road is
  trodden mud; the hollow faces away from the gate.
- **Left at 90 (building work only)**: the arch's stone is darker than the walls' (the kit's own two stones); no place was
  found for a water jar by the lookout.
