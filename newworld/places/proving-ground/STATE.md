# Proving Ground (proving-ground): state

What: the block test's stations (#108 A2) on dry flat ground 12 km west of Stormhold; one hut whose one room is the
hall (`space:hall`), posts 1 to 13 along y -522240 from x -38864 east every 400 (stations.py `_spot`), a young
Hist with its dead twin on one enable parent by post 9. People: the stations' keepers only (quest refs).

Source: King of the Murkmire's Keeba Hollow, Teiba's Hut (KeebaHouseSnailMinder) alone; pinned in sources_match.

Done:
- block-test branch merged; db fixed (symbol icon.homestead -> settlement.minor: the db did not load).
- tools: sources-match --pin adds a place with no rows (merge_pinned + test); build writes `door:<room>` and
  `door:<room>-in` aliases for a room with one way in (door_keys + test).
- ground bundle extracted, ground-check PASS.

Next: draft frame, wholesale --take round Teiba's hut, room as space `hall`, posts, Hist pair, path, spots inside.

Decisions:
- Hist parent: the place's own marker (a later plugin's marker cannot parent place refs); station 12 must name it
  by `ref:proving-ground.STATE.HIST` (told the lead).
