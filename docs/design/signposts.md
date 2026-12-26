# Signposts at road junctions

The owner, 2026-12-04 (#118 item 56): "we need signposts between places at road junctions." Until now the world
stood a bare post at each junction, turned at random, with nothing on it. This page is the rule that replaces it,
copied from Skyrim's ([measurement](../research/skyrim/road-signposts.md)). The rule is built by the `signposts`
stage (`tools/newworld/signposts.py`).

## The rule, and where it differs from Skyrim

| | Skyrim (measured) | Ours |
|---|---|---|
| Which junctions | 29% of its 58 posts stand at a fork; many forks have none, and some posts stand on a plain road | Every junction whose roads lead to two or more different settlements. The owner asked for a post at each junction, so we place them more evenly than Skyrim does |
| Posts the junction rule does not give | Some posts stand on a plain road | A row of `newworld/sources/signpost_patches.jsonl` (`at`, `to`, `why`, `by`) puts a post where the road from one place toward another leaves the first place's built area, 10 m beyond it. It has two arms: one down the road to `to`, one back to `at`. The crosshair names the way on first. This is for a way a quest sends the player along that no junction signs, such as a road that leaves its place among others inside the place, or a through stop |
| Where the post stands | Within 1 m of the road's edge (median 0.7 to 1.0 m) | In the widest gap between the junction's roads, on the gap's middle line, 0.8 m beyond the edge of every road. The crossbar turns away from the roads |
| Arms | 3 to 7 on most posts (1 to 8) | One arm per settlement the roads lead to, at most 7 |
| Which places | Cities, towns and villages; never a farm, mine, fort or ruin | Inhabited or garrisoned cities, towns, villages, hamlets, outposts and ferries. The search passes through any other place and keeps going |
| Which place an arm names | The next settlement down that road; median 1.0 km away, at most 5 km | The first such settlement reached along that road, by road distance. Ours: median 0.51 km, at most 1.78 km. When two roads lead to the same settlement, only the shorter one gets an arm |
| Where an arm points | Down its road (median 15 degrees off) | Along its road's first 50 m |
| Arm height | 2.9 m up (median), 0.36 m between arms | 1.9 to 2.5 m up: the top arm at 2.5 m, each next arm 0.36 m lower, or closer so the lowest stays at 1.9 m or above. Every arm is then within the game's activation reach from the road beside the post |
| Height order | The higher arm names the farther town in 59% of pairs | The farther settlement always higher |
| What the post says | A town's name painted on each board; nothing under the crosshair | The post and each arm are named activators. On the post, at eye height, the crosshair lists the nearest ways that fit in 36 characters: "Hist-Deek Fen east, Jal-Veesa north". On an arm it shows "To Helstrom". The boards themselves are plain wood |

We have to differ on what the arm says. Skyrim's boards have its own towns' names painted on, and Journey to Baan
Malur's have its towns'. Neither can name our places, and a sign in
our world speaks under the crosshair. The owner's ruling sets how our signs speak: "Signs and banners say what they are under the crosshair, as road signs do". So
the post and each arm are named activators with no script, built the same way as the place signs (`tools/places/own_bases.py`
`shown_name`; `Own.cs` `modelactivator`).

## The pieces, by reuse

- **The post:** Black Marsh & Valenwood's own roadside signpost (`01housedressignpost`, `Black Marsh.esm:23298A`,
  `architecture\phitt\aldredanyia\signpost.nif`). It already stood at our junctions. It is a 5.8 m pole with a
  hanging crossbar, built from the Dagon Fel wood textures.
- **The arm:** Journey to Baan Malur's road-sign board (`morrowind\pancake\signs\roadsigncity01.nif`). This is a
  dependency we already hold (`mods/dependencies.json`). It is a 1.15 m pointed board with a clamp, and that mod
  hangs it on this same post mesh. The mod paints a town's name onto it with a texture swap, and its own default
  texture is not shipped. So our arm swaps in the post's own wood instead (`textures\sheogorad\dagon fel\woodpost02.dds`,
  with the board's own normal map). The result is a plain board that matches the post. The grain runs across the
  board, which looks fine at reading distance.
- **No plain arm exists among our mods.** The piece index has Skyrim's painted arms (16 towns), Nyhus' and
  Wyrmstooth's arms (which reuse Skyrim's painted ones), Journey to Baan Malur's painted boards and two BM&V signs
  painted "Village" and "Mountain pass". The nearest thing to a plain arm is the Baan Malur board under a held wood
  texture. That is not ugly, so we did not need to choose between two poor options.
- The plain wood is one texture-set record in the world file, pointing at textures the player already has: BM&V's
  `woodpost02.dds` and Baan Malur's `citysign01_n.dds`. No texture file is ours.
- Reading the post: the game names a thing under the crosshair only within activation reach (180 units, 2.6 m
  from the eye). A walker on the road meets the pole at eye height, so the post names the ways too. Its name lists
  them in the arms' order (the farthest first, as the arms hang), each with its compass direction, for example
  "Hist-Deek Fen east, Jal-Veesa north". A name is at most 36 characters, the length of the longest name Skyrim.esm
  gives a thing the player looks at (an activator, "Commentaries on the Mysterium Xarxes"; doors reach 24 and
  containers 28). When the ways do not all fit, the nearest are kept. Of the 101 junctions the network signs, 73 posts name two ways and 28 name one.
  The arms name every way.
- Reading an arm: an arm hangs 1.9 to 2.5 m up, so from the road beside the post the crosshair reaches every
  board.
- How it hangs: the arms clamp onto the pole (it stands at x -48 of the post's model, measured from the mesh).
  Each arm turns on the pole to face its road, as on Baan Malur's posts. Because the pole's foot is 2.9 m below the
  model's origin, the post's origin is set 2.9 m above the ground, less 0.17 m of the foot sunk into it.

## How it is built

- The `signposts` layer (`tools/newworld/worldfile.py`) is laid after the single placed things, by a `signpost` edit. It reads the road network (`road`, `road_node`,
  `road_vertex`), the places (`place`, and the fitted ground of each drafted place in `place.json`) and the ground
  (`World` and `Roads` of `tools/newworld/place/place.py`). It writes `out/newworld/plugin/refs/signs/` as a
  producer of its own: shards `cy<+NNN>.jsonl`, `bases.json` (one named post record per junction, one named arm
  record per settlement) and a manifest. It lays objects on the base and never changes the ground.
- The world file's writer (`NewWorld.cs`, `Refs`) makes each named row of `bases.json` into an activator with its
  name and model; an arm also takes the one texture set it shares with every arm (form ids from the registry, block `base`). The
  posts and arms carry no form id of their own: they are numbered in shard order after the mist and the shore.
- The placement stage no longer stands its random bare post at junctions. The post belongs to this stage.
- The check runs straight after the stage (`signposts check`). It confirms that every junction of roads to two or
  more named places has one post, and that every arm points within 20 degrees of its road's first 50 m. It confirms
  that no post stands on a road, in water, on a steep bank, on a place's pad, or inside a place's footprint or
  fitted ground. It confirms that every arm's name is its place record's name and that each post's name lists its
  ways. It also stands at the point 2 m from the pole nearest a road's edge, with the eye 120 units up, and confirms
  that every arm's board lies within the 180-unit reach.
- The Atlas shows each post as a mark at its junction, with the places its arms name.

Each arm's board takes a texture set of ours (the post's own wood as its colour, the board's own normal map). Its paths
are written as Skyrim.esm writes them, under Data\Textures without a leading "textures\": with it, the game looks in
Textures\textures\, finds nothing and draws the board flat purple. The board's own nif names a texture no mod we hold
carries, so the swap is what the board shows. The stage's check fails an arm whose texture path starts with
"textures\" or is in no loose file or archive of the load order.

## What the network gives (2026-12-04)

The network has 114 junctions, and 101 of them lead to two or more settlements. Of those 101, 17 lie inside a
place's pad or built area, or on water: they get no post, because the place's streets carry its signs. The other 84
get a post, carrying 220 arms between them (2 or 3 a post). The check passed with no faults on the province's
ground (`signposts run` and `check`, written to a scratch folder).

The posts stand as they were laid. One is changed by an edit that names it, `tools/newworld/edit.sh signpost`
([world-build](../../.claude/skills/world-build/SKILL.md)), and a road that is moved takes its own posts with it.
