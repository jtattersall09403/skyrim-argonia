# A doorway whose floor is solid but not drawn: decisions and findings

The brief is `docs/briefs/cloud-walked-doorway.md`. The kit repository's half is its pull request 20, from the branch
build/walked-doorway. "The kit's check" below is that repository's walk check, and "our check" is
`python -m tools.kits.economy.walked` here.

## Decisions

| Decision | Reason |
| --- | --- |
| The new walk over the solids goes on from the points the drawn walk already reached. It does not start again from the doors. | Started from the doors, it came out behind the shut street doors of three Thorn houses, where nobody can stand, and reported the house's own block as a floor. |
| It is stopped by what is drawn as well as by what is solid. | A person does not walk through a wall they can see. A wall that is drawn and has no solid is another fault. |
| It looks every 10 cm at the tops it reaches. A bare spot counts where it is a foot broad (a look with the four beside it), and a floor is reported from 0.15 square metres. | Ysan's slot was 0.56 m deep, which a half metre grid can step over. The first version asked for three looks by three and 0.25 square metres, and an independent reader showed that it lost most sills of a 0.3 m wall once the house was turned. |
| "Drawn" means drawn from the knee down to 0.45 m under the solid's top. This holds before an export too, where the first fault allows 0.1 m. | At 0.1 m the exports gave rows for fire pits, basins and pools: the floor is plain to see there, a little under the solid's rim. |
| A solid may stand out 0.4 m from its stone, and is reported where a foot's breadth more is bare, so from about 0.6 m. What has the drawn floor on two opposite sides is a gap and is reported at any breadth from a foot's up. | 0.4 m is what the kit's check already allows a hanging solid. Without the second half, a doorway's slot would pass as two rims. |
| A gap up to 0.4 m wide with something drawn within 3 m under it is one between two boards, and is left. | The landing in Coldbrine's mine is laid with open joints, and the floor of the pit is seen through them. |
| The check before an export is given the drawn land to look at. | Without it a footing buried under the land would have stopped the export. The land still carries nobody there, as before. |
| The command on the last export walks its rooms too. | The fault was in a room, and the command walked only the outside. It says which rooms it could not walk and which models are missing, and an export of which nothing could be walked is a fault. |
| Our check looks along the walking mesh, and calls a floor unseen where a kit solid lies within 0.6 m of it and neither a drawn piece nor our land does. | The walking mesh is cut on the solids, so it runs over such a floor. Our check counted those points as open land. 0.6 m is the distance it already allows. Its rules for a rim, for boards and for the smallest floor are the kit's. |
| The rule for builders is in the kit's deriving guide, at the step that runs the walk check, and the skill made from that guide was made again with it. | That step says how a solid is made from what is drawn, and it said nothing of an opening's thickness, which is how the hall came to have a hole and no sill. |

## The three made-up doorways

| Doorway | The kit's check | Our check |
| --- | --- | --- |
| Drawn and solid | nothing | nothing |
| Solid, not drawn | a floor nobody can see, for walls 0.3, 0.6 and 2 m thick, with the house turned four ways at 0.3 m | the same, 0.6 m thick, turned four ways and with its solid shared by the two rooms |
| Drawn, not solid | not solid, for a passage 3 m long | nothing: no walking mesh is cut there, and this is the first fault's |

## Ysan's drowned hall

As exported at 6e0ce25f, before the cure: reported, 90 points of `ARGYsaHallNave` at (-13.8, -2.5, -1.1), the room's own
metres. As exported at ad2e0de8, after it: nothing. Our check gives the same two answers over a strip laid through that
doorway on the same files.

The export on record as made at ba9e75c0, which is older than the cure by its commit, already holds the cured model.

## Every export the kit repository holds

Read on 25 December 2026. Places are in metres from the place's own anchor. Each row was looked at in section through
the drawn faces, the solids and the ground.

| Export (made at) | Walked | Floors nobody can see |
| --- | --- | --- |
| thorn (4939d1f4) | outside | 7 pieces, below |
| fort-thornmoth (7a2c6ab3) | outside | 8 pieces, below |
| ysan (ad2e0de8) | outside and the drowned hall | 3 pieces outside, below; the hall none. The head hall has nothing placed in it |
| coldbrine (cd1a09fa) | outside and 4 rooms | 1 piece outside, below; the rooms none |
| marshgate (4f749799) | outside | none |
| teel-fen (b5a31c24) | outside and 1 room | none |
| fort-thornmoth-rooms (7a2c6ab3) | 4 rooms | none |
| tsonac-rooms (28836616) | 27 rooms, their door leaves not in the export | none |
| thorn-rooms (ec07f77e) | 87 rooms, all it holds | 1 opening between two rooms, below. Its rooms lie in a layout of their own, so they were walked by a script and not by the command, which says that it walked nothing |
| rocks (3f28446d) | not walked | it has no standing point or door: single rocks in a row |
| gideon-rooms (21b18d49) | not walked | it holds furniture alone, with no floor |

### True findings, for the sessions that own the kits

The first is the fault of this brief. The others are solids made broader or higher than what is drawn, so their cure is the
solid.

| Kit | Piece | Where | What is there |
| --- | --- | --- | --- |
| Thorn, inside | `ARGThoInSaintRorisReturn1_0_0c_Floor` | room SaintRorisReturn1, (-9.3, -0.7, 0.0), 0.26 m2 | the opening between its two rooms has a strip about 0.2 m deep and 2 m long, solid, with nothing drawn at any depth |
| Fort Thornmoth | `ARGFtmCliffToll` | (-192.3, -42.8, 6.7), 7.5 m2 | the cliff's solid stands about 1 m over its drawn rock and over the ground: a person walks on air |
| Fort Thornmoth | `ARGFtmCliffShoreN` | (-202.9, -2.2, 2.6), 7.1 m2 | the solid runs on past the drawn rock, up to 1 m over the shore |
| Fort Thornmoth | `ARGFtmCliffCragN` | (-232.7, -11.1, 10.6), 2.0 m2 | the solid bridges a cleft 1.6 m deep in the drawn rock |
| Fort Thornmoth | `ARGFtmCliffCragNW` | (-252.1, -11.9, 11.9), 1.3 m2 | the solid runs on past the drawn rock |
| Fort Thornmoth | `ARGFtmCliffCragS` | (-250.1, -58.9, 11.1), 0.9 m2 | the solid stands 0.5 to 0.9 m over the drawn rock |
| Fort Thornmoth | `ARGFtmCliffTollS` | (-206.1, -56.5, 8.4), 0.7 m2 | the solid runs on past the drawn rock, 1.2 m over the ground |
| Fort Thornmoth | `ARGFtmBoatShed`, `ARGFtmMending` | (-201.3, -29.1, 2.3), 0.35 m2; (-260.9, -41.9, 10.9), 0.16 m2 | open frames that are solid as one block, 0.6 to 0.8 m over the ground seen through them. Small |
| Thorn | `ARGThoBridge_4`, `ARGThoBridge_0` | (33.5, -97.1, 4.0), 2.5 m2 in all; (-9.6, -97.1, 4.0), 1.5 m2 in all | the solid at the parapets' ends is a ledge half a metre over the drawn stone |
| Thorn | `ARGThoDress_m3_m5c`, `ARGThoDress_m5_m4c`, `ARGThoDress_m3_m4b`, `ARGThoDress_m1_m3`, `ARGThoDress_m1_m3b` | (-67.6, -133.3, 3.0), (-133.2, -90.3, 3.4), (-69.1, -103.9, 2.9), (-27.5, -74.2, 3.0), (-16.0, -64.2, 2.9), 0.4 to 0.7 m2 each | beside the drawn goods, a solid block half a metre high stands on the street with nothing drawn: a person stops at it or steps up on it |
| Ysan | `ARGYsaGiantLegs`, `ARGYsaGiantArm`, `ARGYsaGiantTrunk` | (-44.8, -29.7, 3.5), 1.6 m2; (-59.0, -15.5, 20.5), 0.8 m2; (-65.1, -12.3, 20.5), 0.2 m2 | the solid spans gaps in the giant's foot, 1.1 m over the ground, and stands about 0.9 m over the drawn body higher up |
| Coldbrine | `ARGCbAdit` | (-54.5, 30.1, 4.0), 0.2 m2 | the solid fills a notch in the rock, 0.7 m over the ground |

## Not done, and why

- Our check has not been run on a built place: that needs the made models and the built plugin, which are on the build
  machine. Its reader of solids was compared with the kit's on Ysan's hall, and they agree. Its running time with the new
  look is not measured, so the skill no longer gives one.
- A doorway that is drawn and not solid is reported by the kit's first fault only from 8 walked points, about 2 square
  metres. The made-up one of ordinary depth, 0.6 m, is not reported. That limit is the first fault's own and stops
  exports, so changing it needs every export looked at again for that fault. It is not part of this brief.
- A sill that ends at a shut leaf, or has drawn floor on one side only, is taken for a rim up to about 0.6 m deep.
- The kit's check does not count floors drawn in the leaf or moss sheets, or in triangles under 6 square centimetres, as
  drawn, because the shared step that reads a piece leaves both out. The reader found no floor lost to it in 750 models.
- The kit's look tool gathers its pieces by itself and leaves the land out, so its check may name a footing buried in the
  land. It is not a file of this brief. No built Gideon atlas is here, so the check before an export is untried on one.
- Two texts of the kit repository still say the walk check finds two faults: its page on a new settlement and the opening
  of its look tool. They are not files of this brief.
- `make land GATE_BASE=origin/main` stops at `tools/tests/test_places_variant.py`, which is red on main for five files that
  this change does not touch. Every step before it is green, and so are this change's own tests.
- `tooling/tests/test_dead_paths.py` is red on this branch for the brief itself, which names a test of the kit repository. It
  wants one line in `tooling/dead_paths_allow.txt`: the brief's path, two colons, then that test's path as the brief writes
  it. Neither file is this brief's to change.

## At the merge, on the build machine (2026-12-25)

Run on four built places, three of them with the plugin built at 02:12Z: Gideon 56 s, outpost-m6-m66 13 s, Giovesse 17 s. Giovesse
has no such floor, and nor has Thorn outdoors in its own lane's build. Each spot below marked "section" was looked at in a section of all the models there: solid, with nothing drawn at that height.
Ysan and outpost-29-m66 are in none of the five plugins looked in, so they are not judged.

| Place | Piece | Square metres | Spot, game units | Section |
| --- | --- | --- | --- | --- |
| Gideon | `ARGGidLaneE6S6` | 4.21 | -232472, -9785, 357 | solid at 5.1 m, nothing drawn within 6 m, our land 1.5 m under it |
| Gideon | `ARGGidLaneE6S7` | 2.13, 2.10, 1.71 | -232424, -10742, 431; -232434, -10829, 438; -232443, -10909, 443 | solid at 6.2 m, nothing drawn within 6 m, our land 7.2 m under it |
| Gideon | `ARGGidPrecinct480000G3` | 0.52 | -242071, -7878, 271 | solid at 3.3 m, drawn at 3.0 m and lower |
| Gideon | `ARGGidFixed23c46ee1a894a171` | 0.32 | -231298, -12519, 467 | not looked at |
| Gideon | `ARGGidLaneE1S1` | 0.15 | -240226, -1228, 792 | solid at 11.4 m, drawn at 10.4 m |
| outpost-m6-m66 | `ARGTeelMouth` | 5.21, 2.09 | -81147, 141838, 247; -80999, 141648, 248 | solid at 4.0 m, drawn at 4.5 m |
