# Proving Ground (proving-ground): state

What: the block test's stations (#108), game cell (1,-115), Valley of Storms, ~590 m north of Stormhold, 369 m
from outpost-m1-m61; centre 7200,-469700. One hut whose room is the hall; people are the stations' keepers only.

Source: King of the Murkmire's Keeba Hollow, Teiba's Hut alone (take 700, offset 160, rot 180, pivot
-89640,-137990 -> anchor 7020,-468880); its room is space `hall`, named Proving Hall.

formids: space:hall, door:hall, door:hall-in, ref:hist-parent (LOOK013PLACE, formid_key).

Posts (posts.json holds every post as the quest form's `at`, for the stations):
- row 1: posts 1 to 10 at x 4800 + 400k, keepers y -469840 south of the walk (y -469700), things y -469550;
  banners LOOK001..010 (Incaendo 01..10) on SOMRPlatformPole poles at y ~-469992/-470018.
- row 2: posts 21 to 26 at x 5200 + 800(k-21), keepers y -470800 south of their walk (y -470660), things y
  -470510; banners LOOK037..047 odd (Incaendo 11..16), poles LOOK038..048 even. A walk joins the rows at x 5000.
  Laid 1,100 south of row 1, not north: the hut stands where posts 25 and 26 would, and the bandit's ground beyond.
- trigger ground 7200,-470800 (400 east of post 23, clear); brawl ground round post 24 (7600,-470800), 600 open:
  the place's mesh to the cell line at y -471040, the world's own mesh south of it.
- hall posts 15 to 17 (keeper + beside, ~155 apart, on the ground floor's mesh): 15 (7800,-3860)+(7680,-3760),
  16 (7620,-4380)+(7560,-4240), 17 (7320,-4400)+(7480,-4380).
Hist: young HistTree04 + dead twin on LOOK013 by post 9; states hist-living / hist-dead.

Checks (last, after the second row): draft check fast phase PASS; build; check 17/17 green, built check current;
promises PASS (46); probe --mesh: row 2, trigger and brawl ground on the main mesh.
Looked: from the arrival and the second walk's west end (two rows of one ground), from above (canopy cut).

Next: nothing owed. The consistency report's floating piece is outpost-m11-m63's (LOOK045PLACE), not this place.

## Walk 1 (2026-12-04)
- Root tree over the hut cleared from the arrival view; war banners (1, 3, 5, 11-18) to the woven light family (30-40), all hung plumb; steps turned to rise to the hall door, its arrival on the top step (door_reach 0); upper-dome amber window out. Retake 689, 690, 694-698.

## Benches (2026-12-04)
- bench1 and bench2 (plugin b244b10f, tree 9627b9006): every row seen or not-a-fault; doors read "Open Proving Hall" and "Black Marsh (Argonia)" (not a city, so the door-names plugin leaves it); country wildlife 3/3, its fleshfly spawners disabled (the wildlife lane's).
- Next: draft check PASS; land on the lead's word, then drop the place from the populations lane's owed list.

## Block proof (2026-12-05)
- Walk by hand on a new game (walk_ready --new-game --proof, film per sitting), `proven --hand <st> "<did; game showed; stills>"`.
- Order: pg01 pg05 pg08 pg09 pg11 pg18 (+pg02 pg06 by my reader) then pg13; then pg03 pg15 pg20 pg04 pg32 pg33 pg26; then 37/38.
- Fault found and cured: no SEQ for ArgoniaProvingGround.esp in the proof lay, so Keeper 1 said hello and offered no
  topics on a new game (12c1487be, proof_plugin.sh stages it). Keepers sandbox: `setav speedmult 0` to talk.
- Open: recorder refuses pg33/34/35 (a step with no `when`); posts 37/38 place work (mat-38, torchbugs, promises);
  push pg-proof2 after the lane check lands; Ashgate VKJ395 frame look; station 34 not proven.
