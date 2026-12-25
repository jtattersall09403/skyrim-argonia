# A doorway whose floor is solid but not drawn: decisions and findings

The brief is `docs/briefs/cloud-walked-doorway.md`. The kit repository's half is its pull request 20, from the branch
build/walked-doorway. "The kit's check" below is that repository's walk check, and "our check" is
`python -m tools.kits.economy.walked` here.

## Decisions

| Decision | Reason |
| --- | --- |
| The new walk over the solids goes on from the points the drawn walk already reached. It does not start again from the doors. | Started from the doors, it came out behind the shut street doors of three Thorn houses, where nobody can stand, and reported the house's own block as a floor. |
| It is stopped by what is drawn as well as by what is solid. | A person does not walk through a wall they can see. A wall that is drawn and has no solid is another fault. |
| It looks every 10 cm at the tops it reaches. A floor is reported from a foot's breadth (three looks by three) and 0.25 square metres. | Ysan's slot was 0.56 m deep, which a half metre grid can step over. Smaller patches were crevices in rock and joints. |
| "Drawn" means drawn from the knee down to 0.45 m under the solid's top. This holds before an export too, where the first fault allows 0.1 m. | At 0.1 m the exports gave rows for fire pits, basins and pools: the floor is plain to see there, a little under the solid's rim. |
| A solid may stand out 0.4 m from its stone. What has the drawn floor on two opposite sides is a gap and is reported at any breadth from a foot's up. | 0.4 m is what the kit's check already allows a hanging solid. Without the second half, a doorway's slot would pass as two rims. |
| Gaps between boards are left where the floor under them is drawn within 1 m. | The fort's boat shed has an open floor of joists that is solid as one slab. |
| The command on the last export walks its rooms too. | The fault was in a room, and the command walked only the outside. |
| Our check looks along the walking mesh, and calls a floor unseen where a kit solid lies within 0.6 m of it and neither a drawn piece nor our land does. | The walking mesh is cut on the solids, so it runs over such a floor. Our check counted those points as open land. 0.6 m is the distance it already allows. |
| The rule for builders is in the kit's deriving guide, at the step that runs the walk check, and the skill made from that guide was made again with it. | That step says how a solid is made from what is drawn, and it said nothing of an opening's thickness, which is how the hall came to have a hole and no sill. |

## The three made-up doorways

| Doorway | The kit's check | Our check |
| --- | --- | --- |
| Drawn and solid | nothing | nothing |
| Solid, not drawn | a floor nobody can see, for walls 0.3, 0.6 and 2 m thick | the same, 0.6 m thick |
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
| thorn (4939d1f4) | outside | 2 pieces, below |
| fort-thornmoth (7a2c6ab3) | outside | 4 pieces, below |
| ysan (ad2e0de8) | outside and the drowned hall | 1 piece outside, below; the hall none |
| coldbrine (cd1a09fa) | outside and 4 rooms | none |
| marshgate (4f749799) | outside | none |
| teel-fen (b5a31c24) | outside and 1 room | none |
| fort-thornmoth-rooms (7a2c6ab3) | 4 rooms | none |
| tsonac-rooms (28836616) | 27 rooms | none |
| thorn-rooms (ec07f77e) | 87 rooms, all it holds | none. Its rooms lie in a layout of their own, so they were walked by a script and not by the command |
| rocks (3f28446d) | not walked | it has no standing point or door: single rocks in a row |
| gideon-rooms (21b18d49) | not walked | it holds furniture alone, with no floor |

### True findings, for the sessions that own the kits

| Kit | Piece | Where | What is there |
| --- | --- | --- | --- |
| Fort Thornmoth | `ARGFtmCliffToll` | (-192.5, -42.7, 6.7), 6.7 m2 | the cliff's solid stands about 1 m over its drawn rock and over the ground: a person walks on air |
| Fort Thornmoth | `ARGFtmCliffShoreN` | (-204.8, 0.9, 2.6) and (-200.7, -5.3, 2.3), 3.0 m2 | the solid runs on past the drawn rock, up to 1 m over the shore |
| Fort Thornmoth | `ARGFtmCliffCragN` | (-232.6, -11.0, 10.6), 0.7 m2 | the solid bridges a cleft 1.6 m deep in the drawn rock |
| Fort Thornmoth | `ARGFtmCliffTollS` | (-205.9, -56.5, 8.4), 0.4 m2 | the solid runs on past the drawn rock, 1.2 m over the ground |
| Thorn | `ARGThoBridge_4` | (33.5, -97.1, 4.0), (33.5, -90.9, 4.0), (36.2, -97.1, 3.8), (36.2, -90.9, 3.8), 0.5 m2 each | the solid at the parapet's end is a ledge half a metre over the drawn stone |
| Thorn | `ARGThoBridge_0` | (-9.7, -97.1, 4.0) and (-9.7, -90.9, 4.0), 0.5 m2 each | the same |
| Ysan | `ARGYsaGiantLegs` | (-44.8, -29.7, 3.5) and (-44.6, -28.0, 3.5), 0.9 m2 | one solid spans the gaps in the giant's foot, 1.1 m over the ground |

None of these is a doorway. Each is a solid made broader or higher than its stone, so the cure is the solid.

## Not done, and why

- Our check has not been run on a built place: that needs the made models and the built plugin, which are on the build
  machine. Its reader of solids was compared with the kit's on Ysan's hall, and they agree. Its running time with the new
  look is not measured, so the skill no longer gives one.
- A doorway that is drawn and not solid is reported by the kit's first fault only from 8 walked points, about 2 square
  metres. The made-up one of ordinary depth, 0.6 m, is not reported. That limit is the first fault's own and stops
  exports, so changing it needs every export looked at again for that fault. It is not part of this brief.
- Two texts of the kit repository still say the walk check finds two faults: its page on a new settlement and the opening
  of its look tool. They are not files of this brief.
- `make land GATE_BASE=origin/main` stops at `tools/tests/test_places_variant.py`, which is red on main for five files that
  this change does not touch. Every step before it is green, and so are this change's own tests.
- `tooling/tests/test_dead_paths.py` is red on this branch for the brief itself, which names a test of the kit repository. It
  wants one line in `tooling/dead_paths_allow.txt`: the brief's path, two colons, then that test's path as the brief writes
  it. Neither file is this brief's to change.
