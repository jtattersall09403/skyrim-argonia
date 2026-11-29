# Helstrom: state (current truth)

- Place: the Root-Folk's capital, source BMV Helstrom carried whole; owner issue #90; lane owner #108 rows C12
  (places half), C13, Helstrom's C9 (swap pass) and C4 (interiors). Branch: worktree agent-afedd7a0d7c1faa31
  (origin/main merged twice). Python /home/ubuntu/.argonia/venv/bin/python. Plan of the city: streets.md.
- Lane scratch (uncommitted, deleted at the end): tmp/hs/.

## Done (committed)
- Tools: look --no-plants, along (steps past crowns), land --level; placemap road hub, porches, squares; planview;
  clearance clears squares; rehouse (+ --refit); draft add lays no spur for a walked door; swap rows carry
  swapped_src (lights stay bound); own bases known to catalogue lookups; townplan in the streets check. Tests each.
- Streets: West Road (world road, main) + Hist Road; Market Street (second); East Causeway with KotM rope bridge;
  lanes Heights, Root, Mud, Mound, Dome; outlier walks; door walks cut to spurs. Ways in marked (totems, Xanmeer
  banners, lamp posts) at the Xanmeer Gate, South Gate, road hub; all 5 ways in designed (place map).
- Moves off the road's bed: tower of 32, 28, 60, 16, 27, 44's dirt dome; turns 65, 51; 8 cave rocks and 88 street
  shrubs out. Squares: Hist Square, Market Cave Square real (surfaced, dressed, stalls face in).
- Swap pass: torchbug lanterns, striped stalls, rustic benches, woven rugs for pelts, plain sign; graded fur-free
  beds by wealth, mats for the rest; every house its own plan (16 re-housed or kept), alike: no copies.
- Promises re-keyed to MN05/MN10/MN13-17; check PASS. Fast draft phase PASS (20:0x).
- After build 1 (278 problems): mats on rooms' own floors; 4 households re-housed to homes of six (streets.md);
  stock follows; households restored after `draft streets` scrambled them; jars at the rope's end; Market Street
  and Dome Lane on their walked courses; the trader sleeps in two doubles and two mats.
- Tool fixes (lead's rulings): form ids in parts (formids.py, every reader); interiors check `outside` the shell;
  the streets stage never moves who lives where (rehome keeps households; join refuses); streets laid at most
  twice; a room's entering view faces the arrival's turn. Tests each. origin/main merged (lighter tools, 259b398fc).

## Now
- Full `draft check helstrom` under job_guard (helstrom-draftcheck3, new tools); then seat, check, navexport, placemap,
  hand-over looks by day (ways in, main street, squares, 3 lanes, 4 named + 3 ordinary houses).
- Recipes: place-streets (ways in, streets, lanes, squares, porches), place-plan (plan ways in before the baseline),
  place-rooms (rehouse), place-look (along, --no-plants, land --level). owner-rulings lines. Tick C12/C13/C9/C4.
- Stages a final rebuild must run: place build (land/paint, navmesh of touched cells), Atlas republish (placemap
  code and the place files changed), world LOD for the cells painted.

## Decisions
- Streets painted (a city with no visible street is a plain visible fault); houses on the road moved off it.
- Nesh-Deeka's house keeps the source plan (quest spots); Ruusa-Wan's safe house kept, given a hideout's goods.
