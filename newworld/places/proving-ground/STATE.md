# Proving Ground (proving-ground): state

What: the block test's stations (#108 A2) in game cell (2,-113), Valley of Storms, 720 m north of Stormhold, dry
and flat (ground 130 to 216, no water, no world trees, rocks or creatures within 110 m, nearest road about 410 m).
One hut whose room is the hall (`space:hall`); posts 1 to 10 along y -460800, x = 7840 + 400k; posts 11 to 13 in
the hall. People: the stations' keepers only (quest refs); people.jsonl is empty.

Source: King of the Murkmire's Keeba Hollow, Teiba's Hut alone (wholesale --take 700, offset 160, rot 180,
pivot -89640,-137990 -> anchor 10060,-459980); its room carried as space `hall`, named Proving Hall.

Done:
- tools: pin adds a new place's rows (merge_pinned); build names `door:<room>`, `door:<room>-in` and a row's
  `formid_key` (`ref:hist-parent`); a place's own arrival point (arrival.json, read by teleports, a map-stage input);
  the sap stage gives a state's pool its tree's enable parent. Each with its test.
- baseline at the corrected site; banners 01 to 10 (ArgoniaPackBannerIncaendoBanner01..10) hung on wooden poles
  south of the path behind each keeper; young Hist (HistTree04 0D72B8) + dead twin (551538) on LOOK013 (formid_key
  hist-parent), sap pool and lantern on it; states hist-living / hist-dead.
- quest spots: keepers south edge, things north edge; hall spots on the ground floor (z 5868); keepers of
  stations 12/13 flank the hall's steps; bandit/crab 1,800 north; arrival.json just west of post 1 facing east.
- paths: the posts walk (dirt, 160), the hall spur, station 6's trodden way north round the hall.
- promises PASS (36 rows); draft plan PASS.
- record summary: "one reed hut" -> "one domed mud hut" (db + research added.json).

Looked: arrival view (posts and banners read at once), hall door, Hist both states, hall from above and door.

Next: draft check, refresh (record), build + check, probe --mesh, playwalk, survey; then land.
