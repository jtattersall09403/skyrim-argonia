# Skyrim's road signposts, measured

Measured 2026-12-04 from Skyrim.esm (the Tamriel worldspace, every cell) with the project's record readers, read
only. Units: 70 game units to the metre. Beside it, Journey to Baan Malur's own posts, because that mod hangs a plain
arm mesh on the very post Black Marsh & Valenwood stands at our junctions.

## The pieces

- The post is one static, `RoadSignPost` (0003AF9D, `clutter\signage\roadsigns\roadsignpost.nif`, 3.7 m tall).
- Each arm is a static of its own, painted with one town's name: five single boards for the capitals
  (`RoadSignWhiterun01` and so on) and eleven left and right pairs for the towns and villages (`RoadSignHelgen01L/R`
  and so on). An arm is about 1.1 m long with its tip at one end.
- No post or arm has a name, so the crosshair shows nothing on them. The painted word is the only label.

## Where a post stands (n = 58 posts)

- Distance from the post to the nearest road piece's centre: median 5 m, p10 2 m, p90 10 m. The ground study found
  all of them within 1 m of the road's edge (median 0.7 to 1.0 m; [ground rules](../../phases/research/nw-02-ground-water-rules.md)).
- 17 of 58 posts (29%) stand where three or more roads meet, 21 where a single road passes, and 20 elsewhere
  (one branch or none within 60 m). Skyrim does not set a post at every fork: only 10% of posts stand on a
  three-way road piece, and most three-way pieces have no post.
- The post itself does not face the road (median 51 degrees off the nearest branch, p90 133 degrees).

## The arms (n = 256 arms)

- Arms per post: 1 arm on 2 posts, 2 on 3, 3 on 18, 4 on 9, 5 on 7, 6 on 11, 7 on 7, 8 on 1. Most posts have 3 to 7.
- An arm hangs on the post itself (0 m out, 22 units at most).
- Height on the post: median 202 units (2.9 m) above the post's foot, p10 137, p90 235, range 66 to 243.
  Neighbouring arms sit a median of 25 units (0.36 m) apart, p90 40.
- Each arm turns freely on the post. It points along a road: the median angle to the nearest road branch is 15
  degrees (p10 3, p90 140), and 73% of arms are within 30 degrees of a branch. The angle to the named town itself is
  wider (median 40 degrees), so an arm points down the road that leads there, not straight at the town.
- Which towns get an arm: not only the capitals. The five capitals have 164 arms (64%): Riften 43, Whiterun 42,
  Windhelm 28, Solitude 26 and Markarth 25. Towns and villages have the other 92: Ivarstead 32, Helgen 18,
  Karthwasten 18, Winterhold 10, Riverwood 4, Dawnstar 3, Dragon Bridge 3, Rorikstead 3, Falkreath 1. No farm, mine,
  fort or ruin is named.
- How far ahead an arm names a place, in a straight line: median 1.0 km, p90 3 km, at most 5 km. Skyrim's map is
  small, so the next settlement down a road is rarely far.
- Height order: in 114 of 192 neighbouring pairs the higher arm names the farther town (59%). It leans that way but
  is not a strict rule.

## Journey to Baan Malur's posts (n = 51 posts, 24 arms)

- Its post (`SOMRSignpost`) is the same mesh as BM&V's `01housedressignpost` (`architecture\phitt\aldredanyia\signpost.nif`):
  a 5.8 m pole whose crossbar hangs a board. Measured from the mesh, the pole stands at x -48 of the model, and its
  foot is 203 units below the model's origin.
- Its arm (`SOMRRoadSign<Town>`, `morrowind\pancake\signs\roadsigncity01.nif`) is one pointed board, 1.15 m long, with
  a clamp at the root. The mesh is shared by every town; each record swaps in a texture painted with that town's
  name. The mesh's own texture is not in the mod, so the bare mesh has no paint.
- Its arms hang on the pole (x -47 to -51 of the post's model), 39 to 70 units above the model's origin, each turned
  to its road.
