# Proving Ground (proving-ground): state

What: the block test's stations (#108 A2), game cell (1,-115), Valley of Storms, ~590 m north of Stormhold, 369 m
from outpost-m1-m61; centre 7200,-469700. Moved off cell (2,-113) (margin band: no world navmesh). One hut whose
room is the hall; posts 1 to 10 on y -469700 at x 4800 + 400k; posts 11 to 13 inside. People: keepers only.

Source: King of the Murkmire's Keeba Hollow, Teiba's Hut alone (take 700, offset 160, rot 180, pivot
-89640,-137990 -> anchor 7020,-468880); its room is space `hall`, named Proving Hall.

formids: space:hall, door:hall, door:hall-in, ref:hist-parent (LOOK013PLACE, formid_key).

Stands: banners ArgoniaPackBannerIncaendoBanner01..10 hung on SOMRPlatformPole poles south of the walk; keepers
south edge, station things north edge; keepers of stations 12/13 flank the hall steps; bandit/crab 1,800 north
(trodden way round the hall's east); young Hist HistTree04 + dead twin on LOOK013 by post 9, sap pool, lantern and
its light on the parent; states hist-living / hist-dead; arrival.json at 5000,-469700 facing east.
Cleared: plants and the giant swamp tree off the walks; two bandits and a nix-hound within 170 m.

Checks (last): draft check PASS; build; check 17/17 green (before walk.jsonl join; place_land rebuilds);
promises PASS; draft plan PASS; seat 0; probe --all clean; probe --mesh: doors and 121 street points on main,
Hist joined by walk.jsonl; playwalk tour 201 looks 0 failed, rooms: 0 cannot-be-walked-to; survey --all read.

Viewer note: some far survey tiles draw the Hist's dead twin and a white pool in the default state (landmark far
draw ignores enable state); the at --state views are right.

Tools changed (each with a test): sources_match.merge_pinned; build Ids.alias + named_keys; teleports arrival.json
(+ map/landings stage input); sap pool and light_row take the fixture's enable parent; Write.cs builds a place with
no people; Read.cs marks world actors, Dump.cs reads a cleared world actor as an override, plan_clear marks actors.

Next: land (tooling/place_land.sh). The lead: stations write (forms read formids), Atlas and story explorer.
